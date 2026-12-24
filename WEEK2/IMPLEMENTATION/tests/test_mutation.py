"""Mutation tests. Layout from InnovationTracker(2, 1):
inputs 0, 1 | bias 2 | output 3 | hidden nodes from 4."""
import random

import pytest

from neat.genes import ConnectionGene, NodeGene
from neat.genome import Genome
from neat.innovation import InnovationTracker
from neat.mutation import (
    WEIGHT_RANGE,
    mutate_add_connection,
    mutate_add_node,
    mutate_enable_disable,
    mutate_weights,
)

SEEDS = range(30)


def setup():
    tracker = InnovationTracker(2, 1)
    return tracker, Genome.minimal(tracker, 2, 1)


def add_conn(genome, tracker, a, b, w=0.5, enabled=True):
    i = tracker.get_connection_innovation(a, b)
    genome.connections[i] = ConnectionGene(a, b, w, enabled, i)
    return i


def assert_valid(genome):
    """Structural invariants every genome must keep."""
    pairs = [(c.in_node, c.out_node) for c in genome.connections.values()]
    assert len(pairs) == len(set(pairs)), "duplicate connection"
    for innov, c in genome.connections.items():
        assert innov == c.innovation, "dict key != gene innovation"
        assert c.in_node in genome.nodes and c.out_node in genome.nodes
        assert genome.nodes[c.out_node].type not in ("input", "bias")
        assert genome.nodes[c.in_node].type != "output"
    # no cycles among enabled connections: forward pass must still work
    genome.activate([0.3, -0.7])


# ---------- weights ----------

class TestMutateWeights:
    def test_perturb_only_small_change(self):
        for seed in SEEDS:
            t, g = setup()
            add_conn(g, t, 0, 3, 0.5)
            add_conn(g, t, 1, 3, -1.0)
            before = {i: c.weight for i, c in g.connections.items()}
            mutate_weights(g, random.Random(seed), p_perturb=1.0, step=0.1)
            for i, c in g.connections.items():
                assert abs(c.weight - before[i]) <= 0.1 + 1e-12

    def test_reset_only_in_range(self):
        for seed in SEEDS:
            t, g = setup()
            add_conn(g, t, 0, 3, 50.0)
            mutate_weights(g, random.Random(seed), p_perturb=0.0)
            w = g.connections[0].weight
            assert -WEIGHT_RANGE <= w <= WEIGHT_RANGE

    def test_structure_unchanged(self):
        t, g = setup()
        add_conn(g, t, 0, 3, 0.5)
        add_conn(g, t, 2, 3, 0.5, enabled=False)
        mutate_weights(g, random.Random(0))
        assert set(g.connections) == {0, 1}
        assert g.connections[1].enabled is False
        assert len(g.nodes) == 4


# ---------- add connection ----------

class TestAddConnection:
    def test_adds_one_valid_connection(self):
        for seed in SEEDS:
            t, g = setup()
            assert mutate_add_connection(g, t, random.Random(seed)) is True
            assert len(g.connections) == 1
            c = next(iter(g.connections.values()))
            assert c.enabled
            assert -WEIGHT_RANGE <= c.weight <= WEIGHT_RANGE
            assert c.innovation == t.get_connection_innovation(c.in_node, c.out_node)
            assert_valid(g)

    def test_many_additions_stay_valid(self):
        for seed in SEEDS:
            t, g = setup()
            rng = random.Random(seed)
            g.nodes[4] = NodeGene(4, "hidden")
            g.nodes[5] = NodeGene(5, "hidden")
            t.next_node_id = 6
            for _ in range(30):
                mutate_add_connection(g, t, rng)
                assert_valid(g)

    def test_returns_false_when_full(self):
        t, g = setup()
        for a in (0, 1, 2):
            add_conn(g, t, a, 3)
        before = {i: (c.in_node, c.out_node) for i, c in g.connections.items()}
        assert mutate_add_connection(g, t, random.Random(0)) is False
        assert {i: (c.in_node, c.out_node) for i, c in g.connections.items()} == before

    def test_disabled_pair_counts_as_existing(self):
        t, g = setup()
        add_conn(g, t, 0, 3)
        add_conn(g, t, 1, 3)
        add_conn(g, t, 2, 3, enabled=False)
        assert mutate_add_connection(g, t, random.Random(0)) is False

    def test_never_creates_cycle(self):
        # 0 -> 4 -> 5 -> 3 exists; 5 -> 4 would be a cycle.
        for seed in SEEDS:
            t, g = setup()
            g.nodes[4] = NodeGene(4, "hidden")
            g.nodes[5] = NodeGene(5, "hidden")
            t.next_node_id = 6
            add_conn(g, t, 0, 4)
            add_conn(g, t, 4, 5)
            add_conn(g, t, 5, 3)
            rng = random.Random(seed)
            while mutate_add_connection(g, t, rng):
                assert_valid(g)
            pairs = {(c.in_node, c.out_node) for c in g.connections.values()}
            assert (5, 4) not in pairs
            assert (4, 4) not in pairs

    def test_same_pair_same_innovation_across_genomes(self):
        t = InnovationTracker(1, 1)  # input 0, bias 1, output 2
        g1 = Genome.minimal(t, 1, 1)
        g2 = Genome.minimal(t, 1, 1)
        add_conn(g1, t, 1, 2)  # leave only (0, 2) available in both
        add_conn(g2, t, 1, 2)
        mutate_add_connection(g1, t, random.Random(1))
        mutate_add_connection(g2, t, random.Random(2))
        assert set(g1.connections) == set(g2.connections)


# ---------- add node ----------

class TestAddNode:
    def test_no_enabled_connection_returns_false(self):
        t, g = setup()
        assert mutate_add_node(g, t, random.Random(0)) is False
        add_conn(g, t, 0, 3, enabled=False)
        assert mutate_add_node(g, t, random.Random(0)) is False
        assert len(g.nodes) == 4

    def test_split_structure(self):
        t, g = setup()
        old = add_conn(g, t, 0, 3, w=0.7)
        assert mutate_add_node(g, t, random.Random(0)) is True
        assert g.connections[old].enabled is False
        new_id, i_in, i_out = t.get_split(old, 0, 3)
        assert g.nodes[new_id].type == "hidden"
        a, b = g.connections[i_in], g.connections[i_out]
        assert (a.in_node, a.out_node, a.weight, a.enabled) == (0, new_id, 1.0, True)
        assert (b.in_node, b.out_node, b.weight, b.enabled) == (new_id, 3, 0.7, True)
        assert len(g.connections) == 3
        assert_valid(g)

    def test_only_splits_enabled(self):
        for seed in SEEDS:
            t, g = setup()
            dead = add_conn(g, t, 1, 3, enabled=False)
            add_conn(g, t, 0, 3)
            mutate_add_node(g, t, random.Random(seed))
            ins = {c.in_node for c in g.connections.values() if c.enabled}
            assert 1 not in ins  # the disabled one was never split
            assert g.connections[dead].enabled is False

    def test_same_split_same_ids_across_genomes(self):
        t, g1 = setup()
        g2 = Genome.minimal(t, 2, 1)
        add_conn(g1, t, 0, 3)
        add_conn(g2, t, 0, 3)
        mutate_add_node(g1, t, random.Random(0))
        mutate_add_node(g2, t, random.Random(1))
        assert set(g1.nodes) == set(g2.nodes)
        assert set(g1.connections) == set(g2.connections)

    def test_repeated_splits_stay_valid(self):
        for seed in SEEDS:
            t, g = setup()
            rng = random.Random(seed)
            add_conn(g, t, 0, 3)
            for _ in range(10):
                mutate_add_node(g, t, rng)
                assert_valid(g)
            assert len(g.nodes) == 14


# ---------- enable / disable ----------

class TestEnableDisable:
    def test_disable(self):
        t, g = setup()
        i = add_conn(g, t, 0, 3)
        assert mutate_enable_disable(g, random.Random(0), enable=False) is True
        assert g.connections[i].enabled is False
        assert mutate_enable_disable(g, random.Random(0), enable=False) is False

    def test_enable(self):
        t, g = setup()
        i = add_conn(g, t, 0, 3, enabled=False)
        assert mutate_enable_disable(g, random.Random(0), enable=True) is True
        assert g.connections[i].enabled is True
        assert mutate_enable_disable(g, random.Random(0), enable=True) is False

    def test_enable_refuses_cycle(self):
        # 4 -> 5 enabled, 5 -> 4 disabled: enabling it would make a cycle.
        t, g = setup()
        g.nodes[4] = NodeGene(4, "hidden")
        g.nodes[5] = NodeGene(5, "hidden")
        add_conn(g, t, 4, 5)
        back = add_conn(g, t, 5, 4, enabled=False)
        for seed in SEEDS:
            assert mutate_enable_disable(g, random.Random(seed), enable=True) is False
            assert g.connections[back].enabled is False

    def test_picks_only_from_right_state(self):
        for seed in SEEDS:
            t, g = setup()
            on = add_conn(g, t, 0, 3)
            off = add_conn(g, t, 1, 3, enabled=False)
            mutate_enable_disable(g, random.Random(seed), enable=True)
            assert g.connections[on].enabled and g.connections[off].enabled
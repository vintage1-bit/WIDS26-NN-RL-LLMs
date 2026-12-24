"""Crossover tests. Layout from InnovationTracker(2, 1):
inputs 0, 1 | bias 2 | output 3 | hidden nodes from 4."""
import random

from neat.crossover import crossover
from neat.genes import ConnectionGene, NodeGene
from neat.genome import Genome
from neat.innovation import InnovationTracker

SEEDS = range(40)


def base():
    t = InnovationTracker(2, 1)
    return t, Genome.minimal(t, 2, 1), Genome.minimal(t, 2, 1)


def add(g, innov, a, b, w, enabled=True):
    g.connections[innov] = ConnectionGene(a, b, w, enabled, innov)


def hidden(g, *ids):
    for i in ids:
        g.nodes[i] = NodeGene(i, "hidden")


def assert_valid(child):
    for innov, c in child.connections.items():
        assert innov == c.innovation
        assert c.in_node in child.nodes and c.out_node in child.nodes
    child.activate([0.4, -0.6])  # no cycles among enabled genes


def two_parents():
    """p1 (fitter): genes 0,1,2,4  |  p2: genes 0,1,3,5,6
    matching: 0,1   disjoint: 2 (p1), 3 (p2), 4 (p1)   excess: 5, 6 (p2)"""
    t, p1, p2 = base()
    hidden(p1, 4)
    hidden(p2, 5)
    add(p1, 0, 0, 3, 1.0); add(p2, 0, 0, 3, -1.0)
    add(p1, 1, 1, 3, 2.0); add(p2, 1, 1, 3, -2.0)
    add(p1, 2, 2, 3, 0.5)
    add(p2, 3, 0, 5, 0.5)
    add(p1, 4, 0, 4, 0.5)
    add(p2, 5, 5, 3, 0.5)
    add(p2, 6, 2, 5, 0.5)
    p1.fitness, p2.fitness = 10.0, 3.0
    return p1, p2


class TestGeneSelection:
    def test_child_has_exactly_fitter_parents_innovations(self):
        for seed in SEEDS:
            p1, p2 = two_parents()
            child = crossover(p1, p2, random.Random(seed))
            assert set(child.connections) == {0, 1, 2, 4}
            assert_valid(child)

    def test_order_of_arguments_does_not_matter(self):
        for seed in SEEDS:
            p1, p2 = two_parents()
            child = crossover(p2, p1, random.Random(seed))  # weaker passed first
            assert set(child.connections) == {0, 1, 2, 4}

    def test_other_parent_fitter(self):
        p1, p2 = two_parents()
        p1.fitness, p2.fitness = 1.0, 9.0
        child = crossover(p1, p2, random.Random(0))
        assert set(child.connections) == {0, 1, 3, 5, 6}
        assert set(child.nodes) == set(p2.nodes)
        assert_valid(child)

    def test_tie_takes_genes_from_both(self):
        # Equal fitness (as in the NEAT paper): disjoint/excess genes from both parents.
        for seed in SEEDS:
            p1, p2 = two_parents()
            p1.fitness = p2.fitness = 5.0
            for child in (crossover(p1, p2, random.Random(seed)),
                          crossover(p2, p1, random.Random(seed))):
                assert set(child.connections) == {0, 1, 2, 3, 4, 5, 6}
                assert set(child.nodes) == set(p1.nodes) | set(p2.nodes)
                assert_valid(child)

    def test_tie_never_makes_cycle(self):
        # p1 has 4->5, p2 has 5->4 (both disjoint, both enabled): only one may stay on.
        for seed in SEEDS:
            t, p1, p2 = base()
            hidden(p1, 4, 5)
            hidden(p2, 4, 5)
            add(p1, 0, 4, 5, 1.0)
            add(p2, 1, 5, 4, 1.0)
            p1.fitness = p2.fitness = 1.0
            child = crossover(p1, p2, random.Random(seed))
            assert not (child.connections[0].enabled and child.connections[1].enabled)
            assert_valid(child)

    def test_matching_genes_come_from_both_parents(self):
        seen = set()
        for seed in SEEDS:
            p1, p2 = two_parents()
            child = crossover(p1, p2, random.Random(seed))
            seen.add(child.connections[0].weight)
            assert child.connections[0].weight in (1.0, -1.0)
        assert seen == {1.0, -1.0}

    def test_disjoint_weights_from_fitter(self):
        for seed in SEEDS:
            p1, p2 = two_parents()
            child = crossover(p1, p2, random.Random(seed))
            assert child.connections[2].weight == 0.5
            assert child.connections[4].weight == 0.5


class TestNodesAndCopies:
    def test_child_nodes_are_fitter_nodes(self):
        p1, p2 = two_parents()
        child = crossover(p1, p2, random.Random(0))
        assert set(child.nodes) == set(p1.nodes)
        assert child.nodes[4].type == "hidden"

    def test_child_fitness_is_zero(self):
        p1, p2 = two_parents()
        assert crossover(p1, p2, random.Random(0)).fitness == 0.0

    def test_parents_unchanged(self):
        p1, p2 = two_parents()
        add(p1, 7, 1, 4, 0.3, enabled=False)
        snap = lambda g: {i: (c.in_node, c.out_node, c.weight, c.enabled)
                          for i, c in g.connections.items()}
        b1, b2 = snap(p1), snap(p2)
        n1, n2 = set(p1.nodes), set(p2.nodes)
        for seed in SEEDS:
            crossover(p1, p2, random.Random(seed), p_disable=0.0)
        assert snap(p1) == b1 and snap(p2) == b2
        assert set(p1.nodes) == n1 and set(p2.nodes) == n2

    def test_child_genes_are_copies(self):
        p1, p2 = two_parents()
        child = crossover(p1, p2, random.Random(0))
        for c in child.connections.values():
            c.weight = 99.0
        child.nodes[4].type = "changed"
        assert all(c.weight != 99.0 for c in p1.connections.values())
        assert all(c.weight != 99.0 for c in p2.connections.values())
        assert p1.nodes[4].type == "hidden"


class TestDisabledGenes:
    def setup_disabled(self):
        t, p1, p2 = base()
        add(p1, 0, 0, 3, 1.0, enabled=False); add(p2, 0, 0, 3, 1.0)   # off in fitter
        add(p1, 1, 1, 3, 1.0);                add(p2, 1, 1, 3, 1.0, enabled=False)  # off in weaker
        add(p1, 2, 2, 3, 1.0, enabled=False)                            # disjoint, off
        p1.fitness, p2.fitness = 10.0, 1.0
        return p1, p2

    def test_always_disabled_when_p_is_one(self):
        for seed in SEEDS:
            p1, p2 = self.setup_disabled()
            child = crossover(p1, p2, random.Random(seed), p_disable=1.0)
            assert not any(c.enabled for c in child.connections.values())

    def test_always_enabled_when_p_is_zero(self):
        for seed in SEEDS:
            p1, p2 = self.setup_disabled()
            child = crossover(p1, p2, random.Random(seed), p_disable=0.0)
            assert all(c.enabled for c in child.connections.values())

    def test_enabled_in_both_stays_enabled(self):
        for seed in SEEDS:
            p1, p2 = two_parents()
            child = crossover(p1, p2, random.Random(seed), p_disable=1.0)
            assert child.connections[0].enabled and child.connections[1].enabled

    def test_default_rate_roughly_75_percent(self):
        disabled = 0
        n = 2000
        rng = random.Random(123)
        for _ in range(n):
            p1, p2 = self.setup_disabled()
            child = crossover(p1, p2, rng)
            disabled += not child.connections[2].enabled
        assert 0.70 < disabled / n < 0.80

    def test_reenabling_never_makes_cycle(self):
        # fitter: 0->4->5->3 and 5->4 (disabled). weaker: 4->5 disabled, 5->4 enabled.
        # Enabling both 4->5 and 5->4 would be a cycle.
        for seed in SEEDS:
            t, p1, p2 = base()
            hidden(p1, 4, 5)
            hidden(p2, 4, 5)
            add(p1, 0, 0, 4, 1.0); add(p2, 0, 0, 4, 1.0)
            add(p1, 1, 4, 5, 1.0); add(p2, 1, 4, 5, 1.0, enabled=False)
            add(p1, 2, 5, 3, 1.0); add(p2, 2, 5, 3, 1.0)
            add(p1, 3, 5, 4, 1.0, enabled=False); add(p2, 3, 5, 4, 1.0)
            p1.fitness, p2.fitness = 10.0, 1.0
            child = crossover(p1, p2, random.Random(seed), p_disable=0.0)
            assert not (child.connections[1].enabled and child.connections[3].enabled)
            assert_valid(child)
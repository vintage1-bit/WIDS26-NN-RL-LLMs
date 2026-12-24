"""Speciation tests. Layout from InnovationTracker(2, 1):
inputs 0, 1 | bias 2 | output 3 | hidden nodes from 4."""
import pytest

from neat.genes import ConnectionGene, NodeGene
from neat.genome import Genome
from neat.innovation import InnovationTracker
from neat.species import Species, distance, shared_fitness, speciate


def empty():
    t = InnovationTracker(2, 1)
    return Genome.minimal(t, 2, 1)


def add(g, innov, w=0.5, enabled=True, a=0, b=3):
    g.connections[innov] = ConnectionGene(a, b, w, enabled, innov)


def with_genes(innovs, w=0.5):
    g = empty()
    for i in innovs:
        add(g, i, w)
    return g


def pair():
    """g1: 0,1,2,4  |  g2: 0,1,3,5,6
    matching 0,1 (weight diffs 2 and 4 -> W = 3)
    disjoint: 2, 4 (g1) and 3 (g2) -> D = 3     excess: 5, 6 (g2) -> E = 2"""
    g1, g2 = empty(), empty()
    add(g1, 0, 1.0); add(g2, 0, -1.0)
    add(g1, 1, 2.0); add(g2, 1, -2.0)
    add(g1, 2); add(g1, 4)
    add(g2, 3); add(g2, 5); add(g2, 6)
    return g1, g2


# ---------- distance ----------

class TestDistance:
    def test_identical_is_zero(self):
        g = with_genes([0, 1, 2])
        assert distance(g, g.copy()) == pytest.approx(0.0)

    def test_both_empty_is_zero(self):
        assert distance(empty(), empty()) == pytest.approx(0.0)

    def test_known_value(self):
        g1, g2 = pair()
        # E=2, D=3, W=3, N=1 (small genomes): 2 + 3 + 0.4*3
        assert distance(g1, g2) == pytest.approx(6.2)

    def test_symmetric(self):
        g1, g2 = pair()
        assert distance(g1, g2) == pytest.approx(distance(g2, g1))

    def test_coefficients(self):
        g1, g2 = pair()
        assert distance(g1, g2, c1=2.0, c2=0.5, c3=1.0) == pytest.approx(2*2 + 0.5*3 + 1.0*3)

    def test_excess_vs_disjoint(self):
        # only c1 on: count excess only; only c2 on: count disjoint only
        g1, g2 = pair()
        assert distance(g1, g2, c1=1, c2=0, c3=0) == pytest.approx(2)
        assert distance(g1, g2, c1=0, c2=1, c3=0) == pytest.approx(3)

    def test_one_empty_all_excess(self):
        g = with_genes([0, 1, 2])
        assert distance(g, empty(), c1=1, c2=0, c3=0) == pytest.approx(3)
        assert distance(empty(), g, c1=1, c2=0, c3=0) == pytest.approx(3)

    def test_disabled_genes_count(self):
        g1, g2 = pair()
        before = distance(g1, g2)
        g1.connections[2].enabled = False
        g2.connections[5].enabled = False
        assert distance(g1, g2) == pytest.approx(before)

    def test_no_matching_genes_weight_term_zero(self):
        g1, g2 = with_genes([0, 1]), with_genes([2, 3], w=9.0)
        # g1 genes 0,1 < 3 -> disjoint (2); g2 genes 2,3 > 1 -> excess (2); W = 0
        assert distance(g1, g2) == pytest.approx(4.0)

    def test_large_genomes_normalised(self):
        g1 = with_genes(range(20))
        g2 = with_genes(range(10))
        # E = 10 excess, N = 20 -> 0.5
        assert distance(g1, g2) == pytest.approx(10)

    def test_n_is_one_below_20(self):
        g1 = with_genes(range(19))
        g2 = with_genes(range(9))
        assert distance(g1, g2) == pytest.approx(10.0)


# ---------- speciate ----------

class TestSpeciate:
    def test_identical_genomes_one_species(self):
        base = with_genes([0, 1])
        pop = [base.copy() for _ in range(5)]
        species = speciate(pop, [], threshold=1.0)
        assert len(species) == 1
        assert len(species[0].members) == 5

    def test_far_genome_new_species(self):
        a = with_genes([0, 1])
        b = with_genes([5, 6, 7, 8])
        species = speciate([a, a.copy(), b], [], threshold=1.0)
        assert len(species) == 2
        assert [len(s.members) for s in species] == [2, 1]
        assert species[1].representative is b

    def test_every_genome_in_exactly_one_species(self):
        pop = [with_genes(list(range(k))) for k in range(8)]
        species = speciate(pop, [], threshold=1.5)
        members = [g for s in species for g in s.members]
        assert len(members) == len(pop)
        assert {id(g) for g in members} == {id(g) for g in pop}

    def test_existing_species_reused_and_cleared(self):
        rep = with_genes([0, 1])
        old = Species(rep)
        stale_member = with_genes([9])
        old.members = [stale_member]
        newcomer = with_genes([0, 1])
        species = speciate([newcomer], [old], threshold=1.0)
        assert len(species) == 1
        assert species[0] is old
        assert old.representative is rep
        assert old.members == [newcomer]

    def test_joins_first_matching_species(self):
        s1 = Species(with_genes([0, 1]))
        s2 = Species(with_genes([0, 1]))
        g = with_genes([0, 1])
        species = speciate([g], [s1, s2], threshold=1.0)
        assert s1.members == [g]
        assert species == [s1]  # s2 empty -> dropped

    def test_empty_species_dropped(self):
        far = Species(with_genes([10, 11, 12, 13]))
        g = with_genes([0, 1])
        species = speciate([g], [far], threshold=1.0)
        assert far not in species
        assert len(species) == 1 and species[0].members == [g]

    def test_threshold_is_strict(self):
        a = with_genes([0])
        b = with_genes([0, 1])   # one excess gene -> distance exactly 1.0
        assert distance(a, b) == pytest.approx(1.0)
        species = speciate([a, b], [], threshold=1.0)
        assert len(species) == 2

    def test_later_genomes_join_new_species(self):
        a = with_genes([0, 1])
        b = with_genes([5, 6, 7, 8])
        species = speciate([a, b, b.copy()], [], threshold=1.0)
        assert [len(s.members) for s in species] == [1, 2]

    def test_coeffs_passed_through(self):
        a = with_genes([0])
        b = with_genes([0, 1])
        assert len(speciate([a, b], [], threshold=1.0, c1=0.5)) == 1

    def test_genomes_unchanged(self):
        a, b = pair()
        snap = lambda g: {i: (c.weight, c.enabled) for i, c in g.connections.items()}
        sa, sb = snap(a), snap(b)
        speciate([a, b], [], threshold=1.0)
        assert snap(a) == sa and snap(b) == sb


# ---------- fitness sharing ----------

class TestSharedFitness:
    def make(self, fits):
        s = Species(empty())
        for f in fits:
            g = empty()
            g.fitness = f
            s.members.append(g)
        return s

    def test_single_member(self):
        assert shared_fitness(self.make([7.0])) == pytest.approx(7.0)

    def test_divides_by_species_size(self):
        assert shared_fitness(self.make([10.0, 20.0, 30.0])) == pytest.approx(20.0)

    def test_bigger_species_not_rewarded_for_size(self):
        assert shared_fitness(self.make([10.0] * 2)) == pytest.approx(10.0)
        assert shared_fitness(self.make([10.0] * 50)) == pytest.approx(10.0)

    def test_zero(self):
        assert shared_fitness(self.make([0.0, 0.0])) == pytest.approx(0.0)
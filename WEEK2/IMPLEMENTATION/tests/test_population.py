"""Generation-loop tests. Layout from InnovationTracker(2, 1):
inputs 0, 1 | bias 2 | output 3 | hidden nodes from 4."""
import random

import pytest

from neat.genes import ConnectionGene
from neat.genome import Genome
from neat.innovation import InnovationTracker
from neat.population import (allocate_offspring, breed_species, cut,
                             next_generation, remove_stale)
from neat.species import Species

SEEDS = range(20)


def genome(fitness=0.0, weight=0.5):
    t = InnovationTracker(2, 1)
    g = Genome.minimal(t, 2, 1)
    g.connections[0] = ConnectionGene(0, 3, weight, True, 0)
    g.fitness = fitness
    return g


def species_with(fits):
    s = Species(genome())
    s.members = [genome(f) for f in fits]
    return s


def assert_valid(g):
    for innov, c in g.connections.items():
        assert innov == c.innovation
        assert c.in_node in g.nodes and c.out_node in g.nodes
    g.activate([0.2, -0.4])


# ---------- remove_stale ----------

class TestRemoveStale:
    def test_improvement_resets(self):
        s = species_with([5.0, 3.0])
        s.best_fitness, s.staleness = 4.0, 7
        assert remove_stale([s]) == [s]
        assert s.best_fitness == 5.0 and s.staleness == 0

    def test_no_improvement_increments(self):
        s = species_with([4.0])
        s.best_fitness, s.staleness = 4.0, 2
        remove_stale([s])
        assert s.staleness == 3 and s.best_fitness == 4.0

    def test_stale_species_removed(self):
        good = species_with([10.0])
        stale = species_with([1.0])
        stale.best_fitness, stale.staleness = 5.0, 14
        assert remove_stale([good, stale], stale_limit=15) == [good]

    def test_just_below_limit_kept(self):
        good = species_with([10.0])
        s = species_with([1.0])
        s.best_fitness, s.staleness = 5.0, 13
        assert remove_stale([good, s], stale_limit=15) == [good, s]

    def test_best_species_always_kept(self):
        best = species_with([10.0])
        best.best_fitness, best.staleness = 10.0, 99
        other = species_with([1.0])
        assert remove_stale([best, other], stale_limit=15) == [best, other]


# ---------- allocate_offspring ----------

class TestAllocate:
    def test_worked_example(self):
        a = species_with([10, 8, 6, 4, 2, 0])   # shared 5
        b = species_with([40, 20, 15, 5])        # shared 20
        assert allocate_offspring([a, b], 10) == [2, 8]

    def test_largest_remainder(self):
        a = species_with([1.0])
        b = species_with([2.0])
        assert allocate_offspring([a, b], 10) == [3, 7]   # 3.33 / 6.67

    def test_tie_goes_to_earlier(self):
        ss = [species_with([1.0]) for _ in range(3)]
        assert allocate_offspring(ss, 10) == [4, 3, 3]

    def test_all_zero_equal_split(self):
        ss = [species_with([0.0, 0.0]) for _ in range(3)]
        assert allocate_offspring(ss, 10) == [4, 3, 3]

    def test_zero_species_gets_nothing(self):
        a = species_with([0.0])
        b = species_with([5.0])
        assert allocate_offspring([a, b], 7) == [0, 7]

    def test_always_sums_to_total(self):
        rng = random.Random(0)
        for _ in range(200):
            ss = [species_with([rng.uniform(0, 50) for _ in range(rng.randint(1, 6))])
                  for _ in range(rng.randint(1, 6))]
            total = rng.randint(1, 60)
            counts = allocate_offspring(ss, total)
            assert len(counts) == len(ss)
            assert sum(counts) == total
            assert all(c >= 0 for c in counts)


# ---------- cut ----------

class TestCut:
    def test_keeps_top_half_sorted(self):
        s = species_with([2, 10, 0, 8, 4, 6])
        cut([s])
        assert [g.fitness for g in s.members] == [10, 8, 6]

    def test_rounds_up(self):
        s5, s1 = species_with([1, 2, 3, 4, 5]), species_with([7])
        cut([s5, s1])
        assert [g.fitness for g in s5.members] == [5, 4, 3]
        assert [g.fitness for g in s1.members] == [7]

    def test_each_species_separately(self):
        a, b = species_with([1, 2]), species_with([9, 8, 7, 6])
        cut([a, b])
        assert [g.fitness for g in a.members] == [2]
        assert [g.fitness for g in b.members] == [9, 8]


# ---------- breed_species ----------

class TestBreed:
    def setup(self, fits=(9.0, 5.0, 1.0)):
        t = InnovationTracker(2, 1)
        s = Species(genome())
        s.members = [genome(f, weight=f / 10) for f in fits]
        return t, s

    def test_zero_children(self):
        t, s = self.setup()
        assert breed_species(s, 0, t, random.Random(0)) == []

    def test_exact_count_and_fresh(self):
        for seed in SEEDS:
            t, s = self.setup()
            kids = breed_species(s, 7, t, random.Random(seed))
            assert len(kids) == 7
            for k in kids:
                assert k.fitness == 0.0
                assert all(k is not m for m in s.members)
                assert_valid(k)

    def test_first_child_is_unchanged_champion(self):
        for seed in SEEDS:
            t, s = self.setup()
            champ = s.members[0]
            kid = breed_species(s, 5, t, random.Random(seed))[0]
            assert kid is not champ
            assert {i: (c.in_node, c.out_node, c.weight, c.enabled)
                    for i, c in kid.connections.items()} == \
                   {i: (c.in_node, c.out_node, c.weight, c.enabled)
                    for i, c in champ.connections.items()}
            assert set(kid.nodes) == set(champ.nodes)

    def test_members_unchanged(self):
        t, s = self.setup()
        snap = lambda g: ({i: (c.weight, c.enabled) for i, c in g.connections.items()},
                          set(g.nodes))
        before = [snap(m) for m in s.members]
        for seed in SEEDS:
            breed_species(s, 10, t, random.Random(seed))
        assert [snap(m) for m in s.members] == before

    def test_single_member_species(self):
        t, s = self.setup(fits=(4.0,))
        kids = breed_species(s, 6, t, random.Random(0))
        assert len(kids) == 6
        for k in kids:
            assert_valid(k)

    def test_children_are_mutated(self):
        t, s = self.setup()
        kids = breed_species(s, 30, t, random.Random(1))
        champ = s.members[0]
        changed = [k for k in kids[1:]
                   if any(k.connections.get(i) is None or k.connections[i].weight != c.weight
                          for i, c in champ.connections.items()) or len(k.connections) != 1]
        assert len(changed) > 10


# ---------- next_generation ----------

def score(g):
    """Toy task: make the output as high as possible for input (1, 1)."""
    return g.activate([1.0, 1.0])[0] + 1.0


def fresh_population(n, seed):
    t = InnovationTracker(2, 1)
    rng = random.Random(seed)
    pop = [Genome.minimal(t, 2, 1) for _ in range(n)]
    for g in pop:
        from neat.mutation import mutate_add_connection
        mutate_add_connection(g, t, rng)
    return t, rng, pop


class TestNextGeneration:
    def test_size_and_validity(self):
        for seed in range(5):
            t, rng, pop = fresh_population(20, seed)
            species = []
            for _ in range(5):
                for g in pop:
                    g.fitness = score(g)
                old = pop
                pop, species = next_generation(pop, species, t, rng, threshold=1.0)
                assert len(pop) == 20
                for g in pop:
                    assert g.fitness == 0.0
                    assert all(g is not o for o in old)
                    assert_valid(g)

    def test_reps_come_from_population(self):
        t, rng, pop = fresh_population(15, 3)
        for g in pop:
            g.fitness = score(g)
        ids = {id(g) for g in pop}
        _, species = next_generation(pop, [], t, rng, threshold=1.0)
        assert species
        assert all(id(s.representative) in ids for s in species)

    def test_new_generation_called(self):
        t, rng, pop = fresh_population(10, 0)
        for g in pop:
            g.fitness = score(g)
        t.conn_innovations[(99, 98)] = 12345
        next_generation(pop, [], t, rng, threshold=1.0)
        assert (99, 98) not in t.conn_innovations

    def test_it_learns(self):
        # After 30 generations the best output for (1, 1) should be near the max (2.0).
        wins = 0
        for seed in range(5):
            t, rng, pop = fresh_population(30, seed)
            species = []
            for _ in range(30):
                for g in pop:
                    g.fitness = score(g)
                pop, species = next_generation(pop, species, t, rng, threshold=1.0)
            for g in pop:
                g.fitness = score(g)
            wins += max(g.fitness for g in pop) > 1.9
        assert wins >= 4
"""NEAT generation loop: Cut, Split, Breed, and next_generation() that ties it together.

Order inside next_generation (Run = fitness already set before calling it):
    Group -> pick reps -> Stale -> Share+Split -> Cut -> Breed
"""
import math
import random

from neat.crossover import crossover
from neat.genome import Genome
from neat.innovation import InnovationTracker
from neat.mutation import (mutate_add_connection, mutate_add_node,
                           mutate_enable_disable, mutate_weights)
from neat.species import Species, shared_fitness, speciate

# Probabilities used by mutate() and breed_species().
RATES = {
    "p_weights": 0.8,     # mutate weights
    "p_add_conn": 0.5,    # add a connection
    "p_add_node": 0.2,    # add a node
    "p_enable": 0.2,      # enable a disabled connection
    "p_disable": 0.4,     # disable an enabled connection
    "p_crossover": 0.75,  # child made by crossover (else: copy of one parent)
}


def mutate(genome: Genome, tracker: InnovationTracker, rng: random.Random,
           rates: dict = RATES) -> None:
    """GIVEN (already written). Each mutation happens independently with its probability."""
    if rng.random() < rates["p_weights"]:
        mutate_weights(genome, rng)
    if rng.random() < rates["p_add_conn"]:
        mutate_add_connection(genome, tracker, rng)
    if rng.random() < rates["p_add_node"]:
        mutate_add_node(genome, tracker, rng)
    if rng.random() < rates["p_enable"]:
        mutate_enable_disable(genome, rng, enable=True)
    if rng.random() < rates["p_disable"]:
        mutate_enable_disable(genome, rng, enable=False)


def remove_stale(species_list: list[Species], stale_limit: int = 15) -> list[Species]:
    """Update staleness, return the species that survive.

    For each species: best = highest member fitness.
      - If best > species.best_fitness: set best_fitness = best, staleness = 0.
      - Otherwise: staleness += 1.
    Keep a species if staleness < stale_limit.
    ALWAYS keep the species that holds the best genome of the whole population,
    even if it is stale."""
    # ===== YOUR CODE HERE =====
    

    raise NotImplementedError
    # ==========================


def allocate_offspring(species_list: list[Species], total: int) -> list[int]:
    """Split: how many children each species gets. Returns one int per species,
    in the same order, summing to exactly `total`.

    - Share of species i = total * shared_fitness(i) / sum of all shared fitness.
    - Each species first gets floor(share).
    - The children left over go one each to the species with the largest
      fractional part (share - floor). On a tie, the earlier species wins.
    - If every shared fitness is 0, use equal shares: total / number of species
      (same floor + leftover rule)."""
    # ===== YOUR CODE HERE =====

    
    raise NotImplementedError
    # ==========================


def cut(species_list: list[Species]) -> None:
    """Cut: in every species, sort members by fitness (best first) and keep
    only the top half, rounded UP (6 -> 3, 5 -> 3, 1 -> 1). Changes species in place."""
    # ===== YOUR CODE HERE =====
    
    
    raise NotImplementedError
    # ==========================


def breed_species(species: Species, n: int, tracker: InnovationTracker,
                  rng: random.Random, rates: dict = RATES) -> list[Genome]:
    """Breed: return exactly n new children from species.members
    (members are already cut and sorted best first).

    - If n == 0: return [].
    - Child 1: an unchanged copy of the best member (members[0]). No mutation.
    - Every other child:
        - if there are 2+ members and rng.random() < rates["p_crossover"]:
          crossover of two members picked with rng.choice (they may be the same one);
        - otherwise: a copy of one member picked with rng.choice;
        - then mutate(child, tracker, rng, rates).
    - Children are new genomes with fitness 0. Members must not be changed.
    -this means "every" new child should have fitness 0. Every.
    """
    # ===== YOUR CODE HERE =====

    raise NotImplementedError
    # ==========================


def next_generation(population: list[Genome], species_list: list[Species],
                    tracker: InnovationTracker, rng: random.Random,
                    threshold: float = 3.0, stale_limit: int = 15,
                    rates: dict = RATES) -> tuple[list[Genome], list[Species]]:
    """One full generation step. Every genome in `population` already has its fitness (Run).
    Returns (new_population, species_list). The new population has the same size.

    Steps, in this order:
      1. Group: Which function have we implemented till now that puts genomes into species ?
      2. Reps:  each species' representative = rng.choice(its members)
      3. Stale: What function removes stale speices?
      4. Share + Split: What function does this?
      5. Cut:   
      6. Breed: 

      And, we also read about a "reset" that happens every generation. Where does that fit and how do we do it?

      For all of the above q's : (think.) (answer provided in minimal-hints.md)
    """
    # ===== YOUR CODE HERE =====

   
    raise NotImplementedError
    # ==========================
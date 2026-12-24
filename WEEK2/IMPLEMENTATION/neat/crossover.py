"""NEAT crossover."""
import random

from neat.genes import ConnectionGene, NodeGene
from neat.genome import Genome

def crossover(parent1: Genome, parent2: Genome, rng: random.Random,
              p_disable: float = 0.75) -> Genome:
    """Return a new child genome.

    - Fitter parent (higher .fitness): disjoint/excess genes come only from it.
    - Equal fitness: disjoint/excess genes come from BOTH parents, but never
      copy the same connection (same in -> out) twice. Two parents can hold
      the same connection under different innovation numbers.
    - Matching genes (innovation in both): copy from a random parent.
    - If a gene is disabled in either parent, the child's copy is disabled
      with probability p_disable, otherwise enabled.
    - Never enable a gene if that would create a cycle in the child.
    - Child gets copies of the nodes its genes need; child fitness is 0.
    - Parents must not be changed."""
    # ===== YOUR CODE HERE =====

    raise NotImplementedError
    # ==========================



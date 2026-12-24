"""NEAT speciation: distance (δ), grouping genomes into species, fitness sharing."""
from neat.genome import Genome

 
class Species:
    """A group of similar genomes."""

    def __init__(self, representative: Genome):
        self.representative = representative   # genome new members are compared against
        self.members: list[Genome] = []
        self.best_fitness = 0.0                # used later for stale-species removal
        self.staleness = 0                     # generations without improvement


def distance(g1: Genome, g2: Genome,
             c1: float = 1.0, c2: float = 1.0, c3: float = 0.4) -> float:
    """Compatibility distance δ = c1*E/N + c2*D/N + c3*W.

    E = excess genes, D = disjoint genes (count genes of BOTH genomes;
    disabled genes count too). Excess = innovation higher than the other
    genome's highest innovation (if the other has no genes, all are excess).
    W = mean |weight difference| over matching genes (0 if none match).
    Let X = gene count of the larger genome
    Then use N=X/20 if X>20 else N=1
    (i.e N = max(1.0, N / 20))
    Why? Questions answered when we finally train Mario.
    """
    # ===== YOUR CODE HERE =====

    
    raise NotImplementedError
    # ==========================


def speciate(population: list[Genome], species_list: list[Species],
             threshold: float = 3.0, **coeffs) -> list[Species]:
    """Put every genome into a species and return the new species list.

    - Existing species keep their representative but start with no members.
    - Each genome joins the FIRST species whose representative has
      distance < threshold (pass **coeffs on to distance).
    - If none match, it starts a new species (it is the representative
      and first member). Later genomes can join that new species.
    - Species left with no members are dropped."""
    # ===== YOUR CODE HERE =====

    
    raise NotImplementedError
    # ==========================


def shared_fitness(species: Species) -> float:
    """Total shared fitness of a species: each member's fitness divided by
    the species' size, summed."""
    # ===== YOUR CODE HERE =====
    
    raise NotImplementedError
    # ==========================
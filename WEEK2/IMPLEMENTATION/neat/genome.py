import math

def activation(x: float) -> float:
    return 2 / (1 + math.exp(-4.9 * x)) - 1

from neat.genes import ConnectionGene, NodeGene
from neat.innovation import InnovationTracker
from collections import deque

class Genome:
    def __init__(self):
        self.nodes: dict[int, NodeGene] = {}
        self.connections: dict[int, ConnectionGene] = {}  # keyed by innovation
        self.fitness: float = 0.0

    @classmethod
    def minimal(
        cls, tracker: InnovationTracker, num_inputs: int, num_outputs: int
    ) -> "Genome":
        """Create a genome with only the input, bias and output nodes the
        tracker reserved, and no connections."""
        genome = cls()
        for i in range(num_inputs):
            genome.nodes[i] = NodeGene(i, "input")
        genome.nodes[tracker.bias_id] = NodeGene(tracker.bias_id, "bias")
        for out_id in tracker.output_ids:
            genome.nodes[out_id] = NodeGene(out_id, "output")
        return genome

    def copy(self) -> "Genome":
        """Return a deep copy: new node and connection gene objects, same
        values. Mutating the copy must not affect the original."""
        genome = Genome()
        genome.fitness = self.fitness
        genome.nodes = {
            node_id: NodeGene(node.id, node.type) for node_id, node in self.nodes.items()
        }
        genome.connections = {
            innov: conn.copy() for innov, conn in self.connections.items()
        }
        return genome

    def would_create_cycle(self, in_node: int, out_node: int) -> bool:

        """
            We didnt discuss this function  in the primer.
            But then, why are we discussing this fucntion now?
            Why do we need to check if a cycle doesn't get created in the network?
            (think.) (answer provided in minimal-hints.md)
            Hint for later sections: This function gets called in some functions.
        """

        """Return True if adding a connection in_node -> out_node would create
        a cycle in the network graph. Considers enabled connections only.
        Self-loops (in_node == out_node) count as cycles."""
        # ===== YOUR CODE HERE =====
        
        

        raise NotImplementedError
        # ==========================


    def activate(self, inputs: list[float]) -> list[float]:
        """Run the network on inputs (bias = 1.0 added automatically).
        Return output node values, ordered by output node id.
        Raise ValueError if len(inputs) != number of input nodes."""
        # ===== YOUR CODE HERE =====

        


        raise NotImplementedError
        # ==========================

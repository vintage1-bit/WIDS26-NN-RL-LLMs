from dataclasses import dataclass


@dataclass
class NodeGene:
    id: int
    type: str  # one of "input", "bias", "output", "hidden"


@dataclass
class ConnectionGene:
    in_node: int
    out_node: int
    weight: float
    enabled: bool
    innovation: int

    def copy(self) -> "ConnectionGene":
        return ConnectionGene(
            self.in_node,
            self.out_node,
            self.weight,
            self.enabled,
            self.innovation,
        )

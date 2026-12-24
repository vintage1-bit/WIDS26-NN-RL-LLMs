class InnovationTracker:
    """Shared by the whole population: hands out node ids and innovation numbers."""

    def __init__(self, num_inputs: int, num_outputs: int):
        # Node ids are reserved in this order: inputs, one bias node, outputs.
        self.num_inputs = num_inputs
        self.num_outputs = num_outputs
        self.bias_id = num_inputs
        first_output = num_inputs + 1
        self.output_ids = list(range(first_output, first_output + num_outputs))
        self.next_node_id = first_output + num_outputs  # first hidden id
        self.next_innovation = 0
        # Per-generation caches; cleared by new_generation().
        self.conn_innovations: dict[tuple[int, int], int] = {}
        self.splits: dict[int, tuple[int, int, int]] = {}

    def get_connection_innovation(self, in_node: int, out_node: int) -> int:
        """Return the innovation number for a connection between in_node and out_node.

        Within a generation, the same (in, out) pair always gets the same
        innovation number; a new pair gets the next global number.
        """

        """ rememeber, in a generation, 2 connections A & B are the same if A.in_node==B.in_node && A.out_node==B.out_node"""

        # ===== YOUR CODE HERE =====

        

        raise NotImplementedError
        # ==========================

    def get_split(
        self, conn_innovation: int, old_in: int, old_out: int
    ) -> tuple[int, int, int]:
        """Return (new_node_id, innov_in, innov_out) for splitting a connection.

        Within a generation, splitting the same connection (identified by its
        innovation number) always returns the same triple. innov_in is the
        innovation for old_in -> new_node, innov_out for new_node -> old_out.
        """
        # ===== YOUR CODE HERE =====

        
        raise NotImplementedError
        # ==========================

    def new_generation(self) -> None:
        """Clear the per-generation caches; global counters keep going."""
        # ===== YOUR CODE HERE =====

       

        raise NotImplementedError
        # ==========================

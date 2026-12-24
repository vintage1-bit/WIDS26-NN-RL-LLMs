import pytest

from neat.genome import Genome
from neat.innovation import InnovationTracker

NUM_INPUTS = 3
NUM_OUTPUTS = 2


@pytest.fixture
def tracker():
    return InnovationTracker(NUM_INPUTS, NUM_OUTPUTS)


class TestConnectionInnovations:
    def test_same_pair_same_innovation_within_generation(self, tracker):
        first = tracker.get_connection_innovation(3, 7)
        second = tracker.get_connection_innovation(3, 7)
        assert first == second

    def test_new_pair_gets_next_number(self, tracker):
        first = tracker.get_connection_innovation(3, 7)
        second = tracker.get_connection_innovation(3, 8)
        assert second == first + 1

    def test_new_generation_assigns_new_number(self, tracker):
        before = tracker.get_connection_innovation(3, 7)
        old_next_innovation = tracker.next_innovation
        tracker.new_generation()
        after = tracker.get_connection_innovation(3, 7)
        assert after != before
        assert after >= old_next_innovation
        assert tracker.next_innovation >= old_next_innovation


class TestSplits:
    def test_same_connection_same_triple(self, tracker):
        conn_innov = tracker.get_connection_innovation(0, 5)
        triple1 = tracker.get_split(conn_innov, 0, 5)
        triple2 = tracker.get_split(conn_innov, 0, 5)
        assert triple1 == triple2

    def test_different_connection_new_node_id(self, tracker):
        innov_a = tracker.get_connection_innovation(0, 5)
        innov_b = tracker.get_connection_innovation(1, 5)
        triple_a = tracker.get_split(innov_a, 0, 5)
        triple_b = tracker.get_split(innov_b, 1, 5)
        assert triple_a[0] != triple_b[0]
        assert triple_b[0] == triple_a[0] + 1

    def test_new_generation_new_triple(self, tracker):
        conn_innov = tracker.get_connection_innovation(0, 5)
        before = tracker.get_split(conn_innov, 0, 5)
        old_next_node = tracker.next_node_id
        tracker.new_generation()
        after = tracker.get_split(conn_innov, 0, 5)
        assert after != before
        assert after[0] >= old_next_node


class TestTrackerInit:
    def test_node_id_layout(self, tracker):
        assert tracker.bias_id == NUM_INPUTS
        assert tracker.output_ids == [NUM_INPUTS + 1, NUM_INPUTS + 2]
        assert tracker.next_node_id == NUM_INPUTS + 1 + NUM_OUTPUTS
        assert tracker.next_innovation == 0


class TestMinimalGenome:
    def test_nodes_and_no_connections(self, tracker):
        genome = Genome.minimal(tracker, NUM_INPUTS, NUM_OUTPUTS)
        assert set(genome.nodes.keys()) == {0, 1, 2, 3, 4, 5}
        assert genome.nodes[0].type == "input"
        assert genome.nodes[1].type == "input"
        assert genome.nodes[2].type == "input"
        assert genome.nodes[3].type == "bias"
        assert genome.nodes[4].type == "output"
        assert genome.nodes[5].type == "output"
        assert genome.connections == {}


class TestWouldCreateCycle:
    def _genome_with(self, edges):
        tracker = InnovationTracker(NUM_INPUTS, NUM_OUTPUTS)
        genome = Genome.minimal(tracker, NUM_INPUTS, NUM_OUTPUTS)
        for i, (in_node, out_node, enabled) in enumerate(edges):
            from neat.genes import ConnectionGene

            conn = ConnectionGene(in_node, out_node, 1.0, enabled, i)
            genome.connections[i] = conn
        return tracker, genome

    def test_self_loop(self):
        _, genome = self._genome_with([])
        assert genome.would_create_cycle(4, 4) is True

    def test_direct_back_edge(self):
        # A->B exists (4->5), so B->A (5->4) is refused.
        _, genome = self._genome_with([(4, 5, True)])
        assert genome.would_create_cycle(5, 4) is True

    def test_indirect_cycle(self):
        # 4->5 and 5->6 exist, so 6->4 is refused.
        _, genome = self._genome_with([(4, 5, True), (5, 6, True)])
        assert genome.would_create_cycle(6, 4) is True

    def test_valid_forward_edge_allowed(self):
        # 4->5 exists; adding 4->6 (or 5->6) keeps it a DAG.
        _, genome = self._genome_with([(4, 5, True)])
        assert genome.would_create_cycle(4, 6) is False
        assert genome.would_create_cycle(5, 6) is False

    def test_disabled_connections_ignored(self):
        # 4->5 exists but disabled, so 5->4 must be allowed.
        _, genome = self._genome_with([(4, 5, False)])
        assert genome.would_create_cycle(5, 4) is False


class TestCopyIndependence:
    def test_node_mutation_does_not_affect_original(self, tracker):
        genome = Genome.minimal(tracker, NUM_INPUTS, NUM_OUTPUTS)
        clone = genome.copy()
        clone.nodes[4].type = "hidden"
        clone.nodes[4].id = 999
        assert genome.nodes[4].type == "output"
        assert genome.nodes[4].id == 4

    def test_connection_mutation_does_not_affect_original(self):
        from neat.genes import ConnectionGene

        genome = Genome()
        genome.connections[0] = ConnectionGene(0, 4, 1.5, True, 0)
        clone = genome.copy()
        clone.connections[0].weight = 42.0
        clone.connections[0].enabled = False
        clone.connections[99] = ConnectionGene(1, 5, 0.0, True, 99)
        assert genome.connections[0].weight == 1.5
        assert genome.connections[0].enabled is True
        assert 99 not in genome.connections

"""Forward-pass tests. Layout from InnovationTracker(2, 1):
inputs 0, 1 | bias 2 | output 3 | hidden nodes from 4."""
import pytest

from neat.genes import ConnectionGene, NodeGene
from neat.genome import Genome, activation
from neat.innovation import InnovationTracker


def make_genome():
    tracker = InnovationTracker(2, 1)
    return Genome.minimal(tracker, 2, 1)


def add_conn(genome, innov, in_node, out_node, weight, enabled=True):
    genome.connections[innov] = ConnectionGene(in_node, out_node, weight, enabled, innov)


def add_hidden(genome, node_id):
    genome.nodes[node_id] = NodeGene(node_id, "hidden")


def test_activation_shape():
    assert activation(0) == pytest.approx(0.0)
    assert activation(10) == pytest.approx(1.0, abs=1e-6)
    assert activation(-10) == pytest.approx(-1.0, abs=1e-6)
    assert activation(-0.3) == pytest.approx(-activation(0.3))


def test_no_connections_outputs_zero():
    g = make_genome()
    assert g.activate([0.7, -0.2]) == pytest.approx([0.0])


def test_single_input_to_output():
    g = make_genome()
    add_conn(g, 0, 0, 3, 0.5)
    assert g.activate([1.0, 0.0]) == pytest.approx([activation(0.5)])


def test_bias_is_always_one():
    g = make_genome()
    add_conn(g, 0, 2, 3, 0.8)
    assert g.activate([0.0, 0.0]) == pytest.approx([activation(0.8)])


def test_sum_of_two_inputs():
    g = make_genome()
    add_conn(g, 0, 0, 3, 0.5)
    add_conn(g, 1, 1, 3, -1.0)
    expected = activation(0.5 * 1.0 + -1.0 * 0.4)
    assert g.activate([1.0, 0.4]) == pytest.approx([expected])


def test_hidden_node_chain():
    g = make_genome()
    add_hidden(g, 4)
    add_conn(g, 0, 0, 4, 1.0)
    add_conn(g, 1, 4, 3, 2.0)
    h = activation(1.0 * 0.6)
    assert g.activate([0.6, 0.0]) == pytest.approx([activation(2.0 * h)])


def test_disabled_connection_ignored():
    g = make_genome()
    add_conn(g, 0, 0, 3, 0.5)
    add_conn(g, 1, 1, 3, 5.0, enabled=False)
    assert g.activate([1.0, 1.0]) == pytest.approx([activation(0.5)])


def test_order_follows_topology_not_ids():
    # Path 0 -> 5 -> 4 -> 3: node 5 must be computed before node 4,
    # even though 5 > 4. Connections are also inserted in reverse order.
    g = make_genome()
    add_hidden(g, 4)
    add_hidden(g, 5)
    add_conn(g, 2, 4, 3, 1.5)
    add_conn(g, 1, 5, 4, -2.0)
    add_conn(g, 0, 0, 5, 1.0)
    h5 = activation(1.0 * 0.9)
    h4 = activation(-2.0 * h5)
    assert g.activate([0.9, 0.0]) == pytest.approx([activation(1.5 * h4)])


def test_hidden_with_no_incoming_is_zero():
    # Hidden 4 has no inputs, so its value is activation(0) = 0.
    g = make_genome()
    add_hidden(g, 4)
    add_conn(g, 0, 4, 3, 3.0)
    add_conn(g, 1, 0, 3, 0.5)
    assert g.activate([1.0, 0.0]) == pytest.approx([activation(0.5)])


def test_multiple_outputs_ordered_by_id():
    tracker = InnovationTracker(2, 2)  # inputs 0,1 | bias 2 | outputs 3,4
    g = Genome.minimal(tracker, 2, 2)
    add_conn(g, 0, 0, 4, 1.0)
    add_conn(g, 1, 0, 3, -1.0)
    assert g.activate([0.5, 0.0]) == pytest.approx([activation(-0.5), activation(0.5)])


def test_wrong_input_length_raises():
    g = make_genome()
    with pytest.raises(ValueError):
        g.activate([1.0])
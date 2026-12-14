import unittest

from core.graph import Graph, Node, Edge
from core.routing import evaluate_route


class TestRouting(unittest.TestCase):

    def setUp(self):

        self.graph = Graph()

        nodes = [
            Node("HUB", 0, 0, "hub"),
            Node("D1", 10, 0, "destination"),
            Node("D2", 20, 0, "destination"),
            Node("C1", 15, 5, "charging_station"),
        ]

        for node in nodes:
            self.graph.add_node(node)

        edges = [
            Edge("HUB", "D1", 10, 20, 10),
            Edge("D1", "D2", 10, 20, 10),
            Edge("D2", "HUB", 20, 40, 20),
            Edge("D1", "C1", 8, 16, 8),
            Edge("C1", "D2", 8, 16, 8),
            Edge("D2", "C1", 8, 16, 8),
            Edge("D2", "D1", 10, 20, 10),
            Edge("D1", "HUB", 10, 20, 10),
        ]

        for edge in edges:
            self.graph.add_edge(edge)

    def test_valid_route(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "D2", "HUB"],
            100
        )

        self.assertTrue(result.feasible)

    def test_total_distance(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "D2", "HUB"],
            100
        )

        self.assertEqual(result.distance, 40)

    def test_total_risk(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "D2", "HUB"],
            100
        )

        self.assertEqual(result.risk, 80)

    def test_total_energy(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "D2", "HUB"],
            100
        )

        self.assertEqual(result.energy_consumption, 40)

    def test_missing_destination(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "HUB"],
            100
        )

        self.assertFalse(result.feasible)

    def test_repeated_destination(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "D2", "D1", "HUB"],
            100
        )

        self.assertFalse(result.feasible)

    def test_insufficient_battery(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "D2", "HUB"],
            30
        )

        self.assertFalse(result.feasible)

    def test_route_with_recharge(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "C1", "D2", "HUB"],
            30
        )

        self.assertTrue(result.feasible)
        self.assertEqual(result.recharges, 1)

    def test_invalid_connection(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D2", "D1", "HUB"],
            100
        )

        self.assertFalse(result.feasible)

    def test_invalid_start(self):

        result = evaluate_route(
            self.graph,
            ["D1", "D2", "HUB"],
            100
        )

        self.assertFalse(result.feasible)

    def test_objective_vector(self):

        result = evaluate_route(
            self.graph,
            ["HUB", "D1", "D2", "HUB"],
            100
        )

        self.assertEqual(result.objectives, (40, 80, 0))


if __name__ == "__main__":
    unittest.main()
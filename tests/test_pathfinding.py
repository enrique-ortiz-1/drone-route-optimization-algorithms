import unittest

from core.graph import Graph, Node, Edge
from core.pathfinding import shortest_path


class TestPathfinding(unittest.TestCase):

    def setUp(self):

        self.graph = Graph()

        nodes = [
            Node("A", 0, 0, "hub"),
            Node("B", 5, 0, "waypoint"),
            Node("C", 10, 0, "destination"),
            Node("D", 5, 5, "waypoint"),
            Node("E", 20, 20, "destination"),
        ]

        for node in nodes:
            self.graph.add_node(node)

        edges = [
            Edge("A", "B", 5, 15, 5),
            Edge("B", "C", 5, 15, 5),
            Edge("A", "C", 15, 10, 15),
            Edge("A", "D", 7, 4, 7),
            Edge("D", "C", 7, 4, 7),
        ]

        for edge in edges:
            self.graph.add_edge(edge)

    def test_shortest_distance(self):

        result = shortest_path(
            self.graph,
            "A",
            "C"
        )

        self.assertEqual(result.path, ["A", "B", "C"])
        self.assertEqual(result.distance, 10)

    def test_lowest_risk(self):

        result = shortest_path(
            self.graph,
            "A",
            "C",
            weights=(0.0, 1.0, 0.0)
        )

        self.assertEqual(result.path, ["A", "D", "C"])
        self.assertEqual(result.risk, 8)

    def test_unreachable_destination(self):

        result = shortest_path(
            self.graph,
            "A",
            "E"
        )

        self.assertIsNone(result)

    def test_unknown_node(self):

        self.assertIsNone(
            shortest_path(self.graph, "A", "X")
        )

    def test_directed_graph(self):

        self.assertIsNone(
            shortest_path(self.graph, "C", "A")
        )

    def test_restricted_intermediate_nodes(self):

        result = shortest_path(
            self.graph,
            "A",
            "C",
            allowed_intermediate_nodes=set()
        )

        self.assertEqual(result.path, ["A", "C"])

    def test_energy_consumption(self):

        result = shortest_path(
            self.graph,
            "A",
            "C"
        )

        self.assertEqual(result.energy, 10)

    def test_same_source_and_target(self):

        result = shortest_path(
            self.graph,
            "A",
            "A"
        )

        self.assertEqual(result.path, ["A"])
        self.assertEqual(result.distance, 0)


if __name__ == "__main__":
    unittest.main()
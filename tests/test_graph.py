import unittest

from core.graph import (
    Node,
    Edge,
    Graph,
    build_graph,
)

from core.geometry import is_path_clear
from generate_instances import generate_instance


class TestGraph(unittest.TestCase):

    def setUp(self):
        self.instance = generate_instance(10)
        self.graph = build_graph(self.instance)

    def test_add_node(self):
        graph = Graph()

        graph.add_node(
            Node("A", 0, 0, "destination")
        )

        self.assertEqual(graph.node_count, 1)

    def test_add_edge(self):
        graph = Graph()

        graph.add_node(Node("A", 0, 0, "destination"))
        graph.add_node(Node("B", 3, 4, "destination"))

        graph.add_edge(
            Edge("A", "B", 5.0, 10.0, 5.0)
        )

        self.assertEqual(graph.edge_count, 1)

    def test_get_edge(self):
        graph = Graph()

        graph.add_node(Node("A", 0, 0, "destination"))
        graph.add_node(Node("B", 3, 4, "destination"))

        graph.add_edge(
            Edge("A", "B", 5.0, 10.0, 5.0)
        )

        edge = graph.get_edge("A", "B")

        self.assertAlmostEqual(edge.distance, 5.0)

    def test_directed_edge(self):
        graph = Graph()

        graph.add_node(Node("A", 0, 0, "destination"))
        graph.add_node(Node("B", 3, 4, "destination"))

        graph.add_edge(
            Edge("A", "B", 5.0, 10.0, 5.0)
        )

        self.assertIsNone(graph.get_edge("B", "A"))

    def test_hub_exists(self):
        self.assertIn("HUB", self.graph.nodes)

    def test_destination_count(self):
        destinations = [
            node
            for node in self.graph.nodes.values()
            if node.kind == "destination"
        ]

        self.assertEqual(len(destinations), 10)

    def test_charging_station_count(self):
        stations = [
            node
            for node in self.graph.nodes.values()
            if node.kind == "charging_station"
        ]

        self.assertEqual(len(stations), 4)

    def test_waypoints_exist(self):
        waypoints = [
            node
            for node in self.graph.nodes.values()
            if node.kind == "waypoint"
        ]

        self.assertGreater(len(waypoints), 0)

    def test_no_self_loops(self):
        for node_id in self.graph.nodes:
            self.assertIsNone(
                self.graph.get_edge(node_id, node_id)
            )

    def test_positive_edge_weights(self):
        for node_id in self.graph.nodes:
            for edge in self.graph.neighbors(node_id):

                self.assertGreater(edge.distance, 0)
                self.assertGreater(edge.risk, 0)
                self.assertGreater(edge.energy, 0)

    def test_edges_avoid_restricted_zones(self):
        for node_id in self.graph.nodes:
            for edge in self.graph.neighbors(node_id):

                source = self.graph.nodes[edge.source]
                target = self.graph.nodes[edge.target]

                self.assertTrue(
                    is_path_clear(
                        source.position,
                        target.position,
                        self.instance["no_fly_zones"]
                    )
                )


if __name__ == "__main__":
    unittest.main()
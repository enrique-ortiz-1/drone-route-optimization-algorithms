import unittest

from core.graph import Graph, Node, Edge
from core.route_builder import RouteBuilder


class TestRouteBuilder(unittest.TestCase):

    def setUp(self):

        self.graph = Graph()

        nodes = [
            Node("HUB", 0, 0, "hub"),
            Node("D1", 10, 0, "destination"),
            Node("D2", 20, 0, "destination"),
            Node("C1", 15, 0, "charging_station"),
        ]

        for node in nodes:
            self.graph.add_node(node)

        for source in nodes:
            for target in nodes:

                if source.id == target.id:
                    continue

                distance = abs(source.x - target.x)

                self.graph.add_edge(
                    Edge(
                        source.id,
                        target.id,
                        distance,
                        distance * 2,
                        distance
                    )
                )

    def test_feasible_route(self):

        builder = RouteBuilder(self.graph, 100)

        result = builder.build(["D1", "D2"])

        self.assertTrue(result.feasible)

    def test_route_starts_and_ends_at_hub(self):

        builder = RouteBuilder(self.graph, 100)

        result = builder.build(["D1", "D2"])

        self.assertEqual(result.route[0], "HUB")
        self.assertEqual(result.route[-1], "HUB")

    def test_charging_station_required(self):

        builder = RouteBuilder(self.graph, 30)

        result = builder.build(["D1", "D2"])

        self.assertTrue(result.feasible)
        self.assertGreater(result.recharges, 0)

    def test_missing_destination(self):

        builder = RouteBuilder(self.graph, 100)

        result = builder.build(["D1"])

        self.assertFalse(result.feasible)

    def test_duplicate_destination(self):

        builder = RouteBuilder(self.graph, 100)

        result = builder.build(["D1", "D1"])

        self.assertFalse(result.feasible)

    def test_impossible_battery_capacity(self):

        builder = RouteBuilder(self.graph, 1)

        result = builder.build(["D1", "D2"])

        self.assertFalse(result.feasible)

    def test_path_cache(self):

        builder = RouteBuilder(self.graph, 100)

        builder.get_path("HUB", "D1", (1.0, 0.0, 0.0))

        self.assertEqual(len(builder.path_cache), 1)

        builder.get_path("HUB", "D1", (1.0, 0.0, 0.0))

        self.assertEqual(len(builder.path_cache), 1)


if __name__ == "__main__":
    unittest.main()
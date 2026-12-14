import unittest

from core.graph import Graph, Node, Edge
from core.route_builder import RouteBuilder
from core.pareto import dominates

from geo_heuristic.geometric_heuristic import (
    nearest_neighbor_order,
    solve_geometric,
)


class TestGeometricHeuristic(unittest.TestCase):

    def setUp(self):

        self.graph = Graph()

        nodes = [
            Node("HUB", 0, 0, "hub"),
            Node("D1", 10, 0, "destination"),
            Node("D2", 20, 0, "destination"),
            Node("D3", 30, 0, "destination"),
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

    def test_nearest_neighbor_order(self):

        builder = RouteBuilder(self.graph, 100)

        order = nearest_neighbor_order(
            builder,
            (1.0, 0.0, 0.0)
        )

        self.assertEqual(order, ["D1", "D2", "D3"])

    def test_custom_first_destination(self):

        builder = RouteBuilder(self.graph, 100)

        order = nearest_neighbor_order(
            builder,
            (1.0, 0.0, 0.0),
            first_destination="D3"
        )

        self.assertEqual(order[0], "D3")

    def test_all_destinations_visited(self):

        builder = RouteBuilder(self.graph, 100)

        order = nearest_neighbor_order(
            builder,
            (1.0, 0.0, 0.0)
        )

        self.assertEqual(
            set(order),
            {"D1", "D2", "D3"}
        )

        self.assertEqual(len(order), 3)

    def test_solver_returns_solutions(self):

        solutions = solve_geometric(
            self.graph,
            100
        )

        self.assertGreater(len(solutions), 0)

    def test_all_solutions_are_feasible(self):

        solutions = solve_geometric(
            self.graph,
            100
        )

        for solution in solutions:
            self.assertTrue(solution.feasible)

    def test_routes_start_and_finish_at_hub(self):

        solutions = solve_geometric(
            self.graph,
            100
        )

        for solution in solutions:

            self.assertEqual(solution.route[0], "HUB")
            self.assertEqual(solution.route[-1], "HUB")

    def test_pareto_solutions_are_non_dominated(self):

        solutions = solve_geometric(
            self.graph,
            100
        )

        for first in solutions:
            for second in solutions:

                if first is second:
                    continue

                self.assertFalse(
                    dominates(
                        first.objectives,
                        second.objectives
                    )
                )

    def test_impossible_battery_capacity(self):

        solutions = solve_geometric(
            self.graph,
            1
        )

        self.assertEqual(solutions, [])


if __name__ == "__main__":
    unittest.main()
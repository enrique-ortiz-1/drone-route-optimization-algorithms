import unittest

from core.graph import Graph, Node, Edge
from core.geometry import euclidean_distance
from core.pareto import dominates
from core.routing import evaluate_route

from exact_bb.branch_and_bound import (
    solve_branch_and_bound
)


class TestBranchAndBound(unittest.TestCase):

    def setUp(self):

        self.graph = Graph()

        nodes = [
            Node("HUB", 0, 0, "hub"),
            Node("D1", 10, 0, "destination"),
            Node("D2", 20, 0, "destination"),
            Node("D3", 30, 0, "destination"),
            Node("C1", 15, 5, "charging_station"),
        ]

        for node in nodes:
            self.graph.add_node(node)

        for source in nodes:
            for target in nodes:

                if source.id == target.id:
                    continue

                distance = euclidean_distance(
                    source.position,
                    target.position
                )

                self.graph.add_edge(
                    Edge(
                        source.id,
                        target.id,
                        distance,
                        distance * 2,
                        distance
                    )
                )

    def test_solver_returns_solutions(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        self.assertGreater(len(result.solutions), 0)

    def test_search_completed(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        self.assertTrue(result.completed)

    def test_optimal_distance(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        best_distance = min(
            solution.distance
            for solution in result.solutions
        )

        self.assertAlmostEqual(best_distance, 60.0)

    def test_all_solutions_are_feasible(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        for solution in result.solutions:

            validated = evaluate_route(
                self.graph,
                solution.route,
                100
            )

            self.assertTrue(validated.feasible)

    def test_pareto_front(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        for first in result.solutions:
            for second in result.solutions:

                if first is second:
                    continue

                self.assertFalse(
                    dominates(
                        first.objectives,
                        second.objectives
                    )
                )

    def test_explored_nodes(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        self.assertGreater(result.explored_nodes, 0)

    def test_pruned_nodes(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        self.assertGreater(result.pruned_nodes, 0)

    def test_impossible_battery_capacity(self):

        result = solve_branch_and_bound(
            self.graph,
            1
        )

        self.assertEqual(result.solutions, [])

    def test_execution_time(self):

        result = solve_branch_and_bound(
            self.graph,
            100
        )

        self.assertGreater(result.execution_time, 0)

    def test_invalid_time_limit(self):

        with self.assertRaises(ValueError):

            solve_branch_and_bound(
                self.graph,
                100,
                time_limit=0
            )


if __name__ == "__main__":
    unittest.main()
import random
import unittest

from core.graph import Graph, Node, Edge
from core.geometry import euclidean_distance
from core.routing import RouteResult, evaluate_route
from core.pareto import dominates

from metaheuristic.simulated_annealing import (
    generate_neighbor,
    objective_score,
    accept_neighbor,
    solve_simulated_annealing,
)


class TestSimulatedAnnealing(unittest.TestCase):

    def setUp(self):

        self.graph = Graph()

        nodes = [
            Node("HUB", 0, 0, "hub"),
            Node("D1", 10, 0, "destination"),
            Node("D2", 20, 10, "destination"),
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

    def test_neighbor_preserves_destinations(self):

        order = ["D1", "D2", "D3"]

        neighbor = generate_neighbor(
            order,
            random.Random(42)
        )

        self.assertEqual(
            sorted(order),
            sorted(neighbor)
        )

    def test_neighbor_preserves_length(self):

        order = ["D1", "D2", "D3"]

        neighbor = generate_neighbor(
            order,
            random.Random(42)
        )

        self.assertEqual(len(order), len(neighbor))

    def test_original_order_is_unchanged(self):

        order = ["D1", "D2", "D3"]

        generate_neighbor(
            order,
            random.Random(42)
        )

        self.assertEqual(
            order,
            ["D1", "D2", "D3"]
        )

    def test_single_destination(self):

        neighbor = generate_neighbor(
            ["D1"],
            random.Random(42)
        )

        self.assertEqual(neighbor, ["D1"])

    def test_objective_score(self):

        solution = RouteResult(
            route=[],
            distance=50,
            risk=100,
            recharges=2,
            feasible=True
        )

        score = objective_score(
            solution,
            (0.5, 0.5, 0.0),
            (100, 200, 4)
        )

        self.assertAlmostEqual(score, 0.5)

    def test_accept_better_solution(self):

        self.assertTrue(
            accept_neighbor(
                1.0,
                0.5,
                0.1,
                random.Random(42)
            )
        )

    def test_reject_worse_solution_at_zero_temperature(self):

        self.assertFalse(
            accept_neighbor(
                1.0,
                2.0,
                0.0,
                random.Random(42)
            )
        )

    def test_solver_returns_solutions(self):

        solutions = solve_simulated_annealing(
            self.graph,
            100,
            iterations=50
        )

        self.assertGreater(len(solutions), 0)

    def test_all_solutions_are_feasible(self):

        solutions = solve_simulated_annealing(
            self.graph,
            100,
            iterations=50
        )

        self.assertTrue(solutions)

        for solution in solutions:

            validated = evaluate_route(
                self.graph,
                solution.route,
                100
            )

            self.assertTrue(validated.feasible)

    def test_pareto_front(self):

        solutions = solve_simulated_annealing(
            self.graph,
            100,
            iterations=50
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

    def test_reproducibility(self):

        first = solve_simulated_annealing(
            self.graph,
            100,
            iterations=50,
            seed=42
        )

        second = solve_simulated_annealing(
            self.graph,
            100,
            iterations=50,
            seed=42
        )

        self.assertEqual(
            [solution.objectives for solution in first],
            [solution.objectives for solution in second]
        )

    def test_impossible_battery_capacity(self):

        solutions = solve_simulated_annealing(
            self.graph,
            1,
            iterations=50
        )

        self.assertEqual(solutions, [])

    def test_invalid_iterations(self):

        with self.assertRaises(ValueError):

            solve_simulated_annealing(
                self.graph,
                100,
                iterations=0
            )


if __name__ == "__main__":
    unittest.main()
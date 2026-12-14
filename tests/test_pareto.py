import unittest

from core.routing import RouteResult

from core.pareto import (
    dominates,
    pareto_front,
    add_to_front,
    normalize_objectives,
    hypervolume_2d,
    hypervolume_3d,
    pareto_diversity,
)


def create_solution(distance, risk, recharges, feasible=True):
    """Create a synthetic route result for testing."""

    return RouteResult(
        route=[],
        distance=distance,
        risk=risk,
        recharges=recharges,
        feasible=feasible
    )


class TestPareto(unittest.TestCase):

    def setUp(self):

        self.a = create_solution(100, 200, 1)
        self.b = create_solution(150, 300, 2)
        self.c = create_solution(80, 250, 1)
        self.d = create_solution(120, 150, 0)

    def test_strict_dominance(self):

        self.assertTrue(
            dominates(
                self.a.objectives,
                self.b.objectives
            )
        )

    def test_no_dominance(self):

        self.assertFalse(
            dominates(
                self.a.objectives,
                self.c.objectives
            )
        )

    def test_equal_objectives(self):

        self.assertFalse(
            dominates(
                (100, 200, 1),
                (100, 200, 1)
            )
        )

    def test_pareto_front(self):

        front = pareto_front([
            self.a,
            self.b,
            self.c,
            self.d
        ])

        self.assertEqual(len(front), 3)
        self.assertIn(self.a, front)
        self.assertIn(self.c, front)
        self.assertIn(self.d, front)
        self.assertNotIn(self.b, front)

    def test_infeasible_solution(self):

        invalid = create_solution(
            10, 10, 0,
            feasible=False
        )

        front = pareto_front([
            self.a,
            invalid
        ])

        self.assertEqual(len(front), 1)
        self.assertNotIn(invalid, front)

    def test_add_candidate(self):

        front = [self.a]

        added = add_to_front(front, self.c)

        self.assertTrue(added)
        self.assertEqual(len(front), 2)

    def test_reject_dominated_candidate(self):

        front = [self.a]

        added = add_to_front(front, self.b)

        self.assertFalse(added)
        self.assertEqual(len(front), 1)

    def test_remove_dominated_solution(self):

        front = [self.b]

        add_to_front(front, self.a)

        self.assertEqual(front, [self.a])

    def test_duplicate_solution(self):

        front = [self.a]

        duplicate = create_solution(100, 200, 1)

        self.assertFalse(
            add_to_front(front, duplicate)
        )

    def test_normalization(self):

        result = normalize_objectives(
            (50, 100, 2),
            (100, 200, 4)
        )

        self.assertEqual(
            result,
            (0.5, 0.5, 0.5)
        )

    def test_hypervolume_2d(self):

        volume = hypervolume_2d(
            [(0.5, 0.5)],
            (1.0, 1.0)
        )

        self.assertAlmostEqual(volume, 0.25)

    def test_hypervolume_2d_multiple_points(self):

        volume = hypervolume_2d(
            [(0.2, 0.6), (0.6, 0.2)],
            (1.0, 1.0)
        )

        self.assertAlmostEqual(volume, 0.48)

    def test_hypervolume_3d(self):

        solution = create_solution(50, 50, 5)

        volume = hypervolume_3d(
            [solution],
            (100, 100, 10)
        )

        self.assertAlmostEqual(volume, 0.125)

    def test_empty_hypervolume(self):

        self.assertEqual(
            hypervolume_3d([], (100, 100, 10)),
            0.0
        )

    def test_positive_diversity(self):

        diversity = pareto_diversity(
            [self.a, self.c, self.d],
            (200, 400, 4)
        )

        self.assertGreater(diversity, 0)

    def test_single_solution_diversity(self):

        diversity = pareto_diversity(
            [self.a],
            (200, 400, 4)
        )

        self.assertEqual(diversity, 0.0)


if __name__ == "__main__":
    unittest.main()
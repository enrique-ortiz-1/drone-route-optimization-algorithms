import math
from itertools import combinations


def dominates(a, b):
    """Check whether objective vector a dominates vector b."""

    if len(a) != len(b):
        raise ValueError("Objective vectors must have equal dimensions.")

    no_worse = all(x <= y for x, y in zip(a, b))
    strictly_better = any(x < y for x, y in zip(a, b))

    return no_worse and strictly_better


def pareto_front(solutions):
    """Return feasible and non-dominated solutions."""

    front = []

    for solution in solutions:

        if not solution.feasible:
            continue

        add_to_front(front, solution)

    return front


def add_to_front(front, candidate):
    """Update a Pareto front with a new candidate solution."""

    if not candidate.feasible:
        return False

    for solution in front:

        if solution.objectives == candidate.objectives:
            return False

        if dominates(solution.objectives, candidate.objectives):
            return False

    # Remove solutions dominated by the candidate
    front[:] = [
        solution
        for solution in front
        if not dominates(
            candidate.objectives,
            solution.objectives
        )
    ]

    front.append(candidate)

    return True


def normalize_objectives(objectives, reference_point):
    """Normalize objective values using a common reference point."""

    if len(objectives) != len(reference_point):
        raise ValueError("Invalid reference point dimensions.")

    if any(value <= 0 for value in reference_point):
        raise ValueError("Reference values must be positive.")

    return tuple(
        value / reference
        for value, reference in zip(
            objectives,
            reference_point
        )
    )


def hypervolume_2d(points, reference_point):
    """Calculate the exact dominated hypervolume in two dimensions."""

    ref_x, ref_y = reference_point

    valid_points = sorted(
        set(
            (x, y)
            for x, y in points
            if x < ref_x and y < ref_y
        )
    )

    volume = 0.0
    current_y = ref_y

    for x, y in valid_points:

        if y < current_y:

            volume += (
                (ref_x - x) *
                (current_y - y)
            )

            current_y = y

    return volume


def hypervolume_3d(solutions, reference_point):
    """Calculate the exact dominated hypervolume in three dimensions."""

    points = [
        normalize_objectives(
            solution.objectives,
            reference_point
        )
        for solution in pareto_front(solutions)
    ]

    points = [
        point
        for point in points
        if all(value < 1.0 for value in point)
    ]

    if not points:
        return 0.0

    x_values = sorted(
        set(point[0] for point in points)
    )

    x_values.append(1.0)

    volume = 0.0

    for left, right in zip(x_values, x_values[1:]):

        active_points = [
            (y, z)
            for x, y, z in points
            if x <= left
        ]

        area = hypervolume_2d(
            active_points,
            (1.0, 1.0)
        )

        volume += (right - left) * area

    return volume


def pareto_diversity(solutions, reference_point):
    """Calculate the mean distance between normalized Pareto solutions."""

    front = pareto_front(solutions)

    if len(front) < 2:
        return 0.0

    points = [
        normalize_objectives(
            solution.objectives,
            reference_point
        )
        for solution in front
    ]

    distances = [
        math.dist(a, b)
        for a, b in combinations(points, 2)
    ]

    return sum(distances) / len(distances)
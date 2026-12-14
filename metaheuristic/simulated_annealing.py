import math
import random

from core.route_builder import RouteBuilder
from core.pareto import add_to_front

from geo_heuristic.geometric_heuristic import (
    nearest_neighbor_order
)


DEFAULT_ITERATIONS = 1000
DEFAULT_SEED = 42
INITIAL_TEMPERATURE = 1.0
FINAL_TEMPERATURE = 0.001


# Distance, risk and charging priorities
OBJECTIVE_WEIGHTS = [
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0),
    (0.5, 0.5, 0.0),
    (0.5, 0.0, 0.5),
    (0.0, 0.5, 0.5),
    (0.34, 0.33, 0.33),
]


def generate_neighbor(order, rng):
    """Generate a neighboring delivery sequence."""

    neighbor = list(order)

    if len(neighbor) < 2:
        return neighbor

    i, j = sorted(
        rng.sample(range(len(neighbor)), 2)
    )

    operation = rng.choice([
        "swap",
        "reverse",
        "relocate"
    ])

    if operation == "swap":

        neighbor[i], neighbor[j] = (
            neighbor[j],
            neighbor[i]
        )

    elif operation == "reverse":

        neighbor[i:j + 1] = reversed(
            neighbor[i:j + 1]
        )

    else:

        if rng.random() < 0.5:
            i, j = j, i

        destination = neighbor.pop(i)
        neighbor.insert(j, destination)

    return neighbor


def objective_score(solution, weights, scales):
    """Calculate a normalized weighted objective score."""

    if not solution.feasible:
        return math.inf

    return sum(
        weight * value / scale
        for weight, value, scale in zip(
            weights,
            solution.objectives,
            scales
        )
    )


def accept_neighbor(
    current_score,
    neighbor_score,
    temperature,
    rng
):
    """Apply the simulated annealing acceptance criterion."""

    if not math.isfinite(neighbor_score):
        return False

    if neighbor_score <= current_score:
        return True

    if temperature <= 0:
        return False

    difference = neighbor_score - current_score

    probability = math.exp(
        -difference / temperature
    )

    return rng.random() < probability


def find_initial_solution(builder, path_weights, rng):
    """Find a feasible initial delivery sequence."""

    candidates = [
        None,
        *sorted(builder.destinations)
    ]

    for first_destination in candidates:

        order = nearest_neighbor_order(
            builder,
            path_weights,
            first_destination
        )

        if order is None:
            continue

        result = builder.build(
            order,
            path_weights
        )

        if result.feasible:
            return order, result

    # Randomized fallback
    destinations = sorted(builder.destinations)

    for _ in range(100):

        order = list(destinations)

        rng.shuffle(order)

        result = builder.build(
            order,
            path_weights
        )

        if result.feasible:
            return order, result

    return None, None


def solve_simulated_annealing(
    graph,
    battery_capacity,
    iterations=DEFAULT_ITERATIONS,
    seed=DEFAULT_SEED
):
    """Optimize drone routes using simulated annealing."""

    if iterations <= 0:
        raise ValueError("Iterations must be positive.")

    rng = random.Random(seed)

    builder = RouteBuilder(
        graph,
        battery_capacity
    )

    front = []

    cooling_rate = (
        FINAL_TEMPERATURE / INITIAL_TEMPERATURE
    ) ** (1.0 / max(1, iterations - 1))

    for weights in OBJECTIVE_WEIGHTS:

        # Pathfinding considers distance and risk.
        # Recharge count is evaluated at route level.
        distance_weight = weights[0]
        risk_weight = weights[1]

        total_weight = distance_weight + risk_weight

        if total_weight == 0:

            path_weights = (1.0, 0.0, 0.0)

        else:

            path_weights = (
                distance_weight / total_weight,
                risk_weight / total_weight,
                0.0
            )

        current_order, current_solution = (
            find_initial_solution(
                builder,
                path_weights,
                rng
            )
        )

        if current_solution is None:
            continue

        add_to_front(front, current_solution)

        # Fixed normalization scales for this search
        scales = (
            max(current_solution.distance, 1.0),
            max(current_solution.risk, 1.0),
            max(current_solution.recharges, 1.0)
        )

        current_score = objective_score(
            current_solution,
            weights,
            scales
        )

        temperature = INITIAL_TEMPERATURE

        for _ in range(iterations):

            neighbor_order = generate_neighbor(
                current_order,
                rng
            )

            neighbor_solution = builder.build(
                neighbor_order,
                path_weights
            )

            if neighbor_solution.feasible:

                # Keep every non-dominated feasible solution
                add_to_front(
                    front,
                    neighbor_solution
                )

                neighbor_score = objective_score(
                    neighbor_solution,
                    weights,
                    scales
                )

                if accept_neighbor(
                    current_score,
                    neighbor_score,
                    temperature,
                    rng
                ):

                    current_order = neighbor_order
                    current_solution = neighbor_solution
                    current_score = neighbor_score

            temperature *= cooling_rate

    return sorted(
        front,
        key=lambda solution: solution.objectives
    )
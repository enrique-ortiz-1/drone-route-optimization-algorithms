from core.route_builder import RouteBuilder
from core.pareto import add_to_front


# Different optimization priorities
WEIGHT_CONFIGURATIONS = [
    (1.0, 0.0, 0.0),
    (0.9, 0.1, 0.0),
    (0.7, 0.3, 0.0),
    (0.5, 0.5, 0.0),
    (0.3, 0.7, 0.0),
    (0.1, 0.9, 0.0),
    (0.0, 1.0, 0.0),
]


def nearest_neighbor_order(
    builder,
    weights,
    first_destination=None
):
    """Construct a delivery order using a nearest-neighbor heuristic."""

    unvisited = set(builder.destinations)

    current = builder.hub
    delivery_order = []

    # Optional initial destination
    if first_destination is not None:

        if first_destination not in unvisited:
            return None

        delivery_order.append(first_destination)
        unvisited.remove(first_destination)

        current = first_destination

    while unvisited:

        best_destination = None
        best_cost = float("inf")

        for destination in sorted(unvisited):

            path = builder.get_path(
                current,
                destination,
                weights
            )

            if path is None:
                continue

            if path.cost < best_cost:

                best_cost = path.cost
                best_destination = destination

        if best_destination is None:
            return None

        delivery_order.append(best_destination)
        unvisited.remove(best_destination)

        current = best_destination

    return delivery_order


def solve_geometric(graph, battery_capacity):
    """Generate a Pareto front using geometric routing heuristics."""

    builder = RouteBuilder(
        graph,
        battery_capacity
    )

    front = []

    initial_destinations = [
        None,
        *sorted(builder.destinations)
    ]

    for weights in WEIGHT_CONFIGURATIONS:

        for first_destination in initial_destinations:

            delivery_order = nearest_neighbor_order(
                builder,
                weights,
                first_destination
            )

            if delivery_order is None:
                continue

            result = builder.build(
                delivery_order,
                weights
            )

            if result.feasible:
                add_to_front(front, result)

    return sorted(
        front,
        key=lambda solution: solution.objectives
    )
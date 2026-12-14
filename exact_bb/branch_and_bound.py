import time
from dataclasses import dataclass, field

from core.geometry import euclidean_distance
from core.routing import evaluate_route
from core.pareto import dominates, add_to_front


EPSILON = 1e-9
DEFAULT_TIME_LIMIT = 10.0


@dataclass
class BranchAndBoundResult:
    """Store solutions and search statistics."""

    solutions: list = field(default_factory=list)
    explored_nodes: int = 0
    pruned_nodes: int = 0
    execution_time: float = 0.0
    completed: bool = True


def solve_branch_and_bound(
    graph,
    battery_capacity,
    time_limit=DEFAULT_TIME_LIMIT,
    initial_solutions=None
):
    """Solve the routing problem using multi-objective branch and bound."""

    if battery_capacity <= 0:
        raise ValueError("Battery capacity must be positive.")

    if time_limit <= 0:
        raise ValueError("Time limit must be positive.")

    start_time = time.perf_counter()

    result = BranchAndBoundResult()

    hub = next(
        node.id
        for node in graph.nodes.values()
        if node.kind == "hub"
    )

    destinations = {
        node.id
        for node in graph.nodes.values()
        if node.kind == "destination"
    }

    stations = {
        node.id
        for node in graph.nodes.values()
        if node.kind == "charging_station"
    }

    if initial_solutions:
        for solution in initial_solutions:

            validated = evaluate_route(
                graph,
                solution.route,
                battery_capacity
            )

            add_to_front(result.solutions, validated)

    # Precompute straight-line distances
    distances = {}

    for source in graph.nodes.values():
        for target in graph.nodes.values():

            distances[source.id, target.id] = (
                euclidean_distance(
                    source.position,
                    target.position
                )
            )

    def lower_bound(current, unvisited):
        """Estimate the minimum remaining flight distance."""

        if not unvisited:
            return distances[current, hub]

        # A valid lower bound based on mandatory outgoing connections
        current_bound = min(
            distances[current, target]
            for target in unvisited
        )

        remaining_bound = 0.0

        for source in unvisited:

            possible_targets = (
                unvisited - {source}
            ) | {hub}

            remaining_bound += min(
                distances[source, target]
                for target in possible_targets
            )

        return current_bound + remaining_bound

    def search(
        current,
        unvisited,
        route,
        battery,
        distance,
        risk,
        recharges,
        segment_nodes
    ):
        """Explore the search tree recursively."""

        if time.perf_counter() - start_time >= time_limit:

            result.completed = False
            return

        result.explored_nodes += 1

        # Calculate optimistic objective bounds
        remaining_distance = lower_bound(
            current,
            unvisited
        )

        optimistic_objectives = (
            distance + remaining_distance,
            risk,
            recharges
        )

        # Prune branches dominated by an existing solution
        for solution in result.solutions:

            if dominates(
                solution.objectives,
                optimistic_objectives
            ):

                result.pruned_nodes += 1
                return

        # Explore outgoing connections
        edges = sorted(
            graph.neighbors(current),
            key=lambda edge: edge.distance
        )

        for edge in edges:

            if not result.completed:
                return

            target = edge.target

            # Check battery availability
            if edge.energy > battery + EPSILON:

                result.pruned_nodes += 1
                continue

            new_battery = max(
                0.0,
                battery - edge.energy
            )

            new_distance = distance + edge.distance
            new_risk = risk + edge.risk
            new_recharges = recharges

            # Return to the hub only after completing all deliveries
            if target == hub:

                if unvisited:
                    continue

                final_route = route + [hub]

                solution = evaluate_route(
                    graph,
                    final_route,
                    battery_capacity
                )

                add_to_front(
                    result.solutions,
                    solution
                )

                continue

            # Prevent repeated destinations
            if target in destinations:

                if target not in unvisited:
                    continue

                new_unvisited = unvisited - {target}

                new_segment_nodes = frozenset({target})

            elif target in stations:

                # Avoid redundant cycles between recharge points
                if target in segment_nodes:
                    continue

                if new_battery < battery_capacity - EPSILON:
                    new_recharges += 1

                new_battery = battery_capacity
                new_unvisited = unvisited

                new_segment_nodes = frozenset({target})

            else:

                # Prevent cycles without useful progress
                if target in segment_nodes:
                    continue

                new_unvisited = unvisited

                new_segment_nodes = (
                    segment_nodes | {target}
                )

            search(
                current=target,
                unvisited=new_unvisited,
                route=route + [target],
                battery=new_battery,
                distance=new_distance,
                risk=new_risk,
                recharges=new_recharges,
                segment_nodes=new_segment_nodes
            )

    # Memoization is used to prevent repeated or dominated states
    original_search = search
    visited_states = {}

    def search(
        current,
        unvisited,
        route,
        battery,
        distance,
        risk,
        recharges,
        segment_nodes
    ):

        if time.perf_counter() - start_time >= time_limit:

            result.completed = False
            return

        state = (
            current,
            frozenset(unvisited),
            segment_nodes
        )

        labels = visited_states.setdefault(state, [])

        candidate = (
            distance,
            risk,
            recharges,
            -battery
        )

        for label in labels:

            if label == candidate or dominates(label, candidate):

                result.pruned_nodes += 1
                return

        labels[:] = [
            label
            for label in labels
            if not dominates(candidate, label)
        ]

        labels.append(candidate)

        original_search(
            current,
            unvisited,
            route,
            battery,
            distance,
            risk,
            recharges,
            segment_nodes
        )

    search(
        current=hub,
        unvisited=frozenset(destinations),
        route=[hub],
        battery=battery_capacity,
        distance=0.0,
        risk=0.0,
        recharges=0,
        segment_nodes=frozenset({hub})
    )

    result.execution_time = (
        time.perf_counter() - start_time
    )

    result.solutions.sort(
        key=lambda solution: solution.objectives
    )

    return result
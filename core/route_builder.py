import heapq
from itertools import count

from core.pathfinding import shortest_path
from core.routing import evaluate_route, RouteResult


EPSILON = 1e-9


class RouteBuilder:
    """Construct feasible routes from delivery sequences."""

    def __init__(self, graph, battery_capacity):

        self.graph = graph
        self.battery_capacity = battery_capacity
        self.path_cache = {}

        self.waypoints = {
            node.id
            for node in graph.nodes.values()
            if node.kind == "waypoint"
        }

        self.stations = [
            node.id
            for node in graph.nodes.values()
            if node.kind == "charging_station"
        ]

        self.hub = next(
            node.id
            for node in graph.nodes.values()
            if node.kind == "hub"
        )

        self.destinations = {
            node.id
            for node in graph.nodes.values()
            if node.kind == "destination"
        }

    def get_path(self, source, target, weights):
        """Return a cached path between two service nodes."""

        key = (source, target, tuple(weights))

        if key not in self.path_cache:

            self.path_cache[key] = shortest_path(
                self.graph,
                source,
                target,
                weights,
                allowed_intermediate_nodes=self.waypoints
            )

        return self.path_cache[key]

    def find_connection(
        self,
        source,
        target,
        remaining_battery,
        weights,
        required_reserve=0.0,
    ):
        """Find a connection, using charging stations if necessary."""

        queue = []
        sequence = count()

        heapq.heappush(
            queue,
            (
                0.0,
                next(sequence),
                source,
                remaining_battery,
                [source],
                frozenset()
            )
        )

        while queue:

            (
                cost,
                _,
                current,
                battery,
                route,
                visited_stations
            ) = heapq.heappop(queue)

            if current == target:
                return route, battery

            candidates = [target] + self.stations

            for candidate in candidates:

                if candidate == current:
                    continue

                if candidate in visited_stations:
                    continue

                path = self.get_path(
                    current,
                    candidate,
                    weights
                )

                if path is None:
                    continue

                if path.energy > battery + EPSILON:
                    continue

                new_battery = max(
                    0.0,
                    battery - path.energy
                )

                new_visited = visited_stations

                if candidate == target:

                    if new_battery + EPSILON < required_reserve:
                        continue

                elif candidate in self.stations:

                    new_battery = self.battery_capacity

                    new_visited = (
                        visited_stations | {candidate}
                    )

                new_route = route + path.path[1:]

                heapq.heappush(
                    queue,
                    (
                        cost + path.cost,
                        next(sequence),
                        candidate,
                        new_battery,
                        new_route,
                        new_visited
                    )
                )

        return None

    def minimum_escape_energy(self, source, allow_hub=False):
        """Estimate the energy needed to reach a recharge point."""

        targets = list(self.stations)

        if allow_hub:
            targets.append(self.hub)

        energies = []

        for target in targets:

            path = self.get_path(
                source,
                target,
                (0.0, 0.0, 1.0)
            )

            if path is not None:
                energies.append(path.energy)

        return min(energies, default=float("inf"))

    def build(self, delivery_order, weights=(1.0, 0.0, 0.0)):
        """Build and evaluate a complete delivery route."""

        delivery_order = list(delivery_order)

        if (
            len(delivery_order) != len(self.destinations)
            or set(delivery_order) != self.destinations
        ):
            return RouteResult(
                route=[],
                reason="Invalid delivery sequence."
            )

        complete_route = [self.hub]
        current = self.hub
        remaining_battery = self.battery_capacity

        targets = delivery_order + [self.hub]

        for index, target in enumerate(targets):

            required_reserve = 0.0

            if target != self.hub:

                last_delivery = (
                    index == len(delivery_order) - 1
                )

                required_reserve = self.minimum_escape_energy(
                    target,
                    allow_hub=last_delivery
                )

            connection = self.find_connection(
                current,
                target,
                remaining_battery,
                weights,
                required_reserve
            )

            if connection is None:

                return RouteResult(
                    route=complete_route,
                    reason=f"No feasible connection to {target}."
                )

            path, remaining_battery = connection

            complete_route.extend(path[1:])
            current = target

        return evaluate_route(
            self.graph,
            complete_route,
            self.battery_capacity
        )
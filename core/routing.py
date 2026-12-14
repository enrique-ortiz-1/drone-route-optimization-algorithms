from dataclasses import dataclass

from core.battery import Battery


@dataclass
class RouteResult:
    """Store the evaluation results of a drone route."""

    route: list[str]
    distance: float = 0.0
    risk: float = 0.0
    energy_consumption: float = 0.0
    recharges: int = 0
    remaining_battery: float = 0.0
    feasible: bool = False
    reason: str = ""

    @property
    def objectives(self):
        """Return the multi-objective optimization vector."""

        return (
            self.distance,
            self.risk,
            self.recharges
        )


def evaluate_route(graph, route, battery_capacity):
    """Evaluate the feasibility and cost of a complete route."""

    result = RouteResult(route=list(route))

    if len(route) < 2:
        result.reason = "Route is too short."
        return result

    # Check that all nodes exist
    for node_id in route:
        if node_id not in graph.nodes:
            result.reason = f"Unknown node: {node_id}"
            return result

    # Identify the central hub
    hubs = [
        node.id
        for node in graph.nodes.values()
        if node.kind == "hub"
    ]

    if len(hubs) != 1:
        result.reason = "The graph must contain exactly one hub."
        return result

    hub_id = hubs[0]

    # Validate the start and end of the route
    if route[0] != hub_id or route[-1] != hub_id:
        result.reason = "Route must start and finish at the hub."
        return result

    if hub_id in route[1:-1]:
        result.reason = "Intermediate hub visits are not allowed."
        return result

    # Identify mandatory destinations
    required_destinations = {
        node.id
        for node in graph.nodes.values()
        if node.kind == "destination"
    }

    visited_destinations = [
        node_id
        for node_id in route
        if graph.nodes[node_id].kind == "destination"
    ]

    # Check repeated destinations
    if len(visited_destinations) != len(set(visited_destinations)):
        result.reason = "A destination was visited more than once."
        return result

    # Check missing destinations
    if set(visited_destinations) != required_destinations:
        result.reason = "Some delivery destinations are missing."
        return result

    battery = Battery(battery_capacity)

    # Evaluate each flight segment
    for source, target in zip(route, route[1:]):

        edge = graph.get_edge(source, target)

        if edge is None:
            result.reason = f"Invalid connection: {source} -> {target}"
            return result

        # Check available battery
        if not battery.consume(edge.energy):
            result.reason = (
                f"Insufficient battery: {source} -> {target}"
            )
            return result

        # Accumulate route costs
        result.distance += edge.distance
        result.risk += edge.risk
        result.energy_consumption += edge.energy

        # Recharge when reaching a charging station
        if graph.nodes[target].kind == "charging_station":
            battery.recharge()

        result.recharges = battery.recharge_count
        result.remaining_battery = battery.remaining

    result.feasible = True
    result.reason = "Valid route."

    return result
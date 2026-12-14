import heapq
import math
from dataclasses import dataclass


@dataclass
class PathResult:
    """Store the result of a pathfinding operation."""

    path: list[str]
    distance: float
    risk: float
    energy: float
    cost: float


def shortest_path(
    graph,
    source,
    target,
    weights=(1.0, 0.0, 0.0),
    allowed_intermediate_nodes=None,
):
    """Find a minimum-cost path using Dijkstra's algorithm."""

    if source not in graph.nodes or target not in graph.nodes:
        return None

    if len(weights) != 3 or any(weight < 0 for weight in weights):
        raise ValueError("Invalid pathfinding weights.")

    queue = [(0.0, source)]

    distances = {
        node_id: math.inf
        for node_id in graph.nodes
    }

    distances[source] = 0.0
    previous = {}

    while queue:

        current_cost, current = heapq.heappop(queue)

        if current_cost > distances[current]:
            continue

        if current == target:
            break

        for edge in graph.neighbors(current):

            neighbor = edge.target

            if (
                allowed_intermediate_nodes is not None
                and neighbor != target
                and neighbor not in allowed_intermediate_nodes
            ):
                continue

            edge_cost = (
                weights[0] * edge.distance
                + weights[1] * edge.risk
                + weights[2] * edge.energy
            )

            new_cost = current_cost + edge_cost

            if new_cost < distances[neighbor]:

                distances[neighbor] = new_cost
                previous[neighbor] = current

                heapq.heappush(
                    queue,
                    (new_cost, neighbor)
                )

    if distances[target] == math.inf:
        return None

    # Reconstruct the path
    path = [target]

    while path[-1] != source:
        path.append(previous[path[-1]])

    path.reverse()

    distance = 0.0
    risk = 0.0
    energy = 0.0

    for start, end in zip(path, path[1:]):

        edge = graph.get_edge(start, end)

        distance += edge.distance
        risk += edge.risk
        energy += edge.energy

    return PathResult(
        path=path,
        distance=distance,
        risk=risk,
        energy=energy,
        cost=distances[target]
    )
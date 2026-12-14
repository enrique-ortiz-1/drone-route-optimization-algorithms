from dataclasses import dataclass

from core.geometry import (
    euclidean_distance,
    is_path_clear,
    point_in_polygon,
)


WAYPOINT_MARGIN = 1.0


@dataclass(frozen=True)
class Node:
    """Represent a node in the urban routing graph."""

    id: str
    x: float
    y: float
    kind: str

    @property
    def position(self):
        return self.x, self.y


@dataclass(frozen=True)
class Edge:
    """Represent a directed edge with multiple weights."""

    source: str
    target: str
    distance: float
    risk: float
    energy: float


class Graph:
    """Represent a directed weighted graph."""

    def __init__(self):
        self.nodes = {}
        self.adjacency = {}

    def add_node(self, node):
        """Add a node to the graph."""

        self.nodes[node.id] = node
        self.adjacency[node.id] = {}

    def add_edge(self, edge):
        """Add a directed edge to the graph."""

        self.adjacency[edge.source][edge.target] = edge

    def get_edge(self, source, target):
        """Return an edge if it exists."""

        return self.adjacency.get(source, {}).get(target)

    def neighbors(self, node_id):
        """Return the outgoing edges of a node."""

        return self.adjacency[node_id].values()

    @property
    def node_count(self):
        return len(self.nodes)

    @property
    def edge_count(self):
        return sum(
            len(edges)
            for edges in self.adjacency.values()
        )


def generate_waypoints(no_fly_zones, map_size):
    """Generate navigation points around rectangular obstacles."""

    waypoints = []

    for index, polygon in enumerate(no_fly_zones, start=1):

        xs = [point[0] for point in polygon]
        ys = [point[1] for point in polygon]

        left = min(xs) - WAYPOINT_MARGIN
        right = max(xs) + WAYPOINT_MARGIN
        bottom = min(ys) - WAYPOINT_MARGIN
        top = max(ys) + WAYPOINT_MARGIN

        candidates = [
            (left, bottom),
            (right, bottom),
            (right, top),
            (left, top),
        ]

        for corner, position in enumerate(candidates, start=1):

            x, y = position

            if not (0 <= x <= map_size and 0 <= y <= map_size):
                continue

            if any(
                point_in_polygon(position, zone)
                for zone in no_fly_zones
            ):
                continue

            waypoints.append(
                Node(
                    id=f"W{index}_{corner}",
                    x=x,
                    y=y,
                    kind="waypoint"
                )
            )

    return waypoints


def calculate_risk(source, target, distance, map_size):
    """Estimate route risk using a simplified urban density model."""

    center = (map_size / 2, map_size / 2)

    midpoint = (
        (source.x + target.x) / 2,
        (source.y + target.y) / 2,
    )

    center_distance = euclidean_distance(midpoint, center)

    max_distance = euclidean_distance(
        (0, 0),
        center
    )

    density = max(
        0.0,
        1.0 - center_distance / max_distance
    )

    risk_factor = 1.0 + 2.0 * density

    return distance * risk_factor


def build_graph(instance):
    """Build a weighted visibility graph from a routing instance."""

    graph = Graph()

    map_size = instance["map_size"]
    no_fly_zones = instance["no_fly_zones"]
    energy_per_unit = instance["energy_per_unit"]

    # Add central hub
    hub = instance["hub"]

    graph.add_node(
        Node(hub["id"], hub["x"], hub["y"], "hub")
    )

    # Add delivery destinations
    for destination in instance["destinations"]:
        graph.add_node(
            Node(
                destination["id"],
                destination["x"],
                destination["y"],
                "destination"
            )
        )

    # Add charging stations
    for station in instance["charging_stations"]:
        graph.add_node(
            Node(
                station["id"],
                station["x"],
                station["y"],
                "charging_station"
            )
        )

    # Add auxiliary navigation points
    for waypoint in generate_waypoints(no_fly_zones, map_size):
        graph.add_node(waypoint)

    # Build directed visibility edges
    nodes = list(graph.nodes.values())

    for source in nodes:
        for target in nodes:

            if source.id == target.id:
                continue

            if not is_path_clear(
                source.position,
                target.position,
                no_fly_zones
            ):
                continue

            distance = euclidean_distance(
                source.position,
                target.position
            )

            risk = calculate_risk(
                source,
                target,
                distance,
                map_size
            )

            energy = distance * energy_per_unit

            graph.add_edge(
                Edge(
                    source=source.id,
                    target=target.id,
                    distance=distance,
                    risk=risk,
                    energy=energy
                )
            )

    return graph
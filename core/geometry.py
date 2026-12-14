import math


EPSILON = 1e-9


def euclidean_distance(p1, p2):
    """Calculate the Euclidean distance between two points."""
    return math.hypot(
        p2[0] - p1[0],
        p2[1] - p1[1]
    )


def orientation(p1, p2, p3):
    """Determine the orientation of three points."""

    value = (
        (p2[0] - p1[0]) * (p3[1] - p1[1])
        - (p2[1] - p1[1]) * (p3[0] - p1[0])
    )

    if abs(value) < EPSILON:
        return 0

    return 1 if value > 0 else -1


def on_segment(p1, p2, p3):
    """Check whether p2 lies on the segment p1-p3."""

    return (
        orientation(p1, p2, p3) == 0
        and min(p1[0], p3[0]) - EPSILON
        <= p2[0]
        <= max(p1[0], p3[0]) + EPSILON
        and min(p1[1], p3[1]) - EPSILON
        <= p2[1]
        <= max(p1[1], p3[1]) + EPSILON
    )


def segments_intersect(p1, p2, p3, p4):
    """Check whether two line segments intersect."""

    o1 = orientation(p1, p2, p3)
    o2 = orientation(p1, p2, p4)
    o3 = orientation(p3, p4, p1)
    o4 = orientation(p3, p4, p2)

    # Proper intersection
    if o1 * o2 < 0 and o3 * o4 < 0:
        return True

    # Collinear and boundary cases
    if o1 == 0 and on_segment(p1, p3, p2):
        return True

    if o2 == 0 and on_segment(p1, p4, p2):
        return True

    if o3 == 0 and on_segment(p3, p1, p4):
        return True

    if o4 == 0 and on_segment(p3, p2, p4):
        return True

    return False


def point_in_polygon(point, polygon):
    """Check whether a point is inside or on a polygon."""

    x, y = point
    inside = False

    for i in range(len(polygon)):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % len(polygon)]

        # Check polygon boundary
        if on_segment(p1, point, p2):
            return True

        x1, y1 = p1
        x2, y2 = p2

        # Ray-casting algorithm
        if (y1 > y) != (y2 > y):
            intersection_x = (
                x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            )

            if x < intersection_x:
                inside = not inside

    return inside


def segment_intersects_polygon(p1, p2, polygon):
    """Check whether a segment intersects a polygon."""

    if point_in_polygon(p1, polygon):
        return True

    if point_in_polygon(p2, polygon):
        return True

    for i in range(len(polygon)):
        edge_start = polygon[i]
        edge_end = polygon[(i + 1) % len(polygon)]

        if segments_intersect(p1, p2, edge_start, edge_end):
            return True

    return False


def is_path_clear(p1, p2, no_fly_zones):
    """Check whether a direct flight path avoids restricted zones."""

    for polygon in no_fly_zones:
        if segment_intersects_polygon(p1, p2, polygon):
            return False

    return True
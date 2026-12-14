import unittest

from core.geometry import (
    euclidean_distance,
    orientation,
    on_segment,
    segments_intersect,
    point_in_polygon,
    segment_intersects_polygon,
    is_path_clear,
)


class TestGeometry(unittest.TestCase):

    def setUp(self):
        self.polygon = [
            (20, 20),
            (40, 20),
            (40, 40),
            (20, 40),
        ]

    def test_euclidean_distance(self):
        self.assertAlmostEqual(
            euclidean_distance((0, 0), (3, 4)),
            5.0
        )

    def test_counterclockwise_orientation(self):
        self.assertEqual(
            orientation((0, 0), (5, 0), (5, 5)),
            1
        )

    def test_clockwise_orientation(self):
        self.assertEqual(
            orientation((0, 0), (5, 5), (5, 0)),
            -1
        )

    def test_collinear_orientation(self):
        self.assertEqual(
            orientation((0, 0), (5, 5), (10, 10)),
            0
        )

    def test_point_on_segment(self):
        self.assertTrue(
            on_segment((0, 0), (5, 5), (10, 10))
        )

    def test_point_not_on_segment(self):
        self.assertFalse(
            on_segment((0, 0), (5, 6), (10, 10))
        )

    def test_intersecting_segments(self):
        self.assertTrue(
            segments_intersect(
                (0, 0), (10, 10),
                (0, 10), (10, 0)
            )
        )

    def test_non_intersecting_segments(self):
        self.assertFalse(
            segments_intersect(
                (0, 0), (10, 0),
                (0, 5), (10, 5)
            )
        )

    def test_collinear_overlapping_segments(self):
        self.assertTrue(
            segments_intersect(
                (0, 0), (10, 0),
                (5, 0), (15, 0)
            )
        )

    def test_point_inside_polygon(self):
        self.assertTrue(
            point_in_polygon((30, 30), self.polygon)
        )

    def test_point_outside_polygon(self):
        self.assertFalse(
            point_in_polygon((10, 10), self.polygon)
        )

    def test_point_on_polygon_boundary(self):
        self.assertTrue(
            point_in_polygon((20, 30), self.polygon)
        )

    def test_segment_crossing_polygon(self):
        self.assertTrue(
            segment_intersects_polygon(
                (10, 30), (50, 30), self.polygon
            )
        )

    def test_segment_outside_polygon(self):
        self.assertFalse(
            segment_intersects_polygon(
                (0, 0), (10, 10), self.polygon
            )
        )

    def test_clear_path(self):
        self.assertTrue(
            is_path_clear(
                (0, 0), (10, 10), [self.polygon]
            )
        )

    def test_blocked_path(self):
        self.assertFalse(
            is_path_clear(
                (10, 30), (50, 30), [self.polygon]
            )
        )


if __name__ == "__main__":
    unittest.main()
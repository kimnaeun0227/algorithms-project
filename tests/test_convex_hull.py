import unittest

from src.convex_hull import (
    andrew_monotone_chain,
    graham_scan,
    jarvis_march,
)

ALGORITHMS = (jarvis_march, graham_scan, andrew_monotone_chain)


class ConvexHullTests(unittest.TestCase):
    def assert_all_hulls(self, points, expected):
        expected_set = set(expected)
        results = [algorithm(points) for algorithm in ALGORITHMS]
        for result in results:
            self.assertEqual(set(result.hull), expected_set)
            self.assertEqual(len(result.hull), len(expected_set))
            self.assertGreaterEqual(result.cross_products, 0)
        self.assertEqual(
            set(results[0].hull),
            set(results[1].hull),
        )
        self.assertEqual(
            set(results[0].hull),
            set(results[2].hull),
        )

    def test_empty_and_small_inputs(self):
        self.assert_all_hulls([], [])
        self.assert_all_hulls([(2, 3)], [(2, 3)])
        self.assert_all_hulls([(2, 3), (0, 1)], [(0, 1), (2, 3)])

    def test_duplicate_points_are_removed(self):
        self.assert_all_hulls(
            [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0), (1, 0)],
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    def test_collinear_points_keep_only_extreme_endpoints(self):
        self.assert_all_hulls(
            [(3, 3), (0, 0), (1, 1), (2, 2), (-1, -1)],
            [(-1, -1), (3, 3)],
        )

    def test_triangle_and_square(self):
        self.assert_all_hulls(
            [(0, 0), (2, 0), (1, 2), (1, 1)],
            [(0, 0), (2, 0), (1, 2)],
        )
        self.assert_all_hulls(
            [(0, 0), (2, 0), (2, 2), (0, 2), (1, 1)],
            [(0, 0), (2, 0), (2, 2), (0, 2)],
        )

    def test_all_algorithms_agree_on_non_degenerate_cloud(self):
        points = [
            (-4, 1), (-2, -3), (0, 0), (3, -2), (5, 1),
            (4, 5), (1, 6), (-3, 4), (0, 3), (2, 1),
        ]
        results = [algorithm(points) for algorithm in ALGORITHMS]
        self.assertEqual(
            [set(result.hull) for result in results],
            [set(results[0].hull)] * len(ALGORITHMS),
        )
        self.assertEqual(len(results[0].hull), 7)


if __name__ == "__main__":
    unittest.main()

import unittest

from src.data_generator import DISTRIBUTIONS, generate_points


class DataGeneratorTests(unittest.TestCase):
    def test_generators_are_reproducible_and_return_requested_size(self):
        for distribution in DISTRIBUTIONS:
            with self.subTest(distribution=distribution):
                first = generate_points(distribution, 25, seed=12345)
                second = generate_points(distribution, 25, seed=12345)
                self.assertEqual(first, second)
                self.assertEqual(len(first), 25)

    def test_unknown_distribution_and_negative_size_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_points("unknown", 1, seed=0)
        with self.assertRaises(ValueError):
            generate_points("grid", -1, seed=0)


if __name__ == "__main__":
    unittest.main()

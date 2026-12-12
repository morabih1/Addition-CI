"""Tests for the vector operations."""
import math
import unittest

import vector


class TestVector(unittest.TestCase):
    def setUp(self):
        self.a = [1, 2, 3]
        self.b = [4, 5, 6]

    def test_add_and_subtract(self):
        self.assertEqual(vector.add(self.a, self.b), [5, 7, 9])
        self.assertEqual(vector.subtract(self.a, self.b), [-3, -3, -3])

    def test_dot(self):
        self.assertEqual(vector.dot(self.a, self.b), 32)
        self.assertEqual(vector.dot([1, 0], [0, 1]), 0)

    def test_cross(self):
        self.assertEqual(vector.cross(self.a, self.b), [-3, 6, -3])
        self.assertEqual(vector.cross([1, 0, 0], [0, 1, 0]), [0, 0, 1])

    def test_cross_is_at_right_angles_to_both(self):
        result = vector.cross(self.a, self.b)
        self.assertEqual(vector.dot(result, self.a), 0)
        self.assertEqual(vector.dot(result, self.b), 0)

    def test_magnitude_and_unit(self):
        self.assertEqual(vector.magnitude([3, 4]), 5)
        self.assertEqual(vector.unit([3, 4]), [0.6, 0.8])

    def test_angle(self):
        cases = [([1, 0], [0, 1], 90), ([1, 0], [1, 1], 45), ([1, 2, 3], [2, 4, 6], 0), ([1, 1], [-1, -1], 180)]
        for a, b, degrees in cases:
            with self.subTest(a=a, b=b):
                self.assertAlmostEqual(math.degrees(vector.angle(a, b)), degrees, places=5)

    def test_errors(self):
        with self.assertRaisesRegex(ValueError, "needs vectors with 3 components"):
            vector.cross([1, 2], [3, 4])
        with self.assertRaisesRegex(ValueError, "The zero vector has no direction"):
            vector.angle([0, 0], [1, 1])


if __name__ == "__main__":
    unittest.main()

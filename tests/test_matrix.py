"""Tests for the matrix operations."""
import unittest
from fractions import Fraction

import matrix
from calculator import exact, read_number


class TestMatrix(unittest.TestCase):
    def setUp(self):
        self.a = [[1, 2], [3, 4]]
        self.b = [[5, 6], [7, 8]]

    def fractions(self, rows):
        return [[exact(number) for number in row] for row in rows]

    def test_add_and_subtract(self):
        self.assertEqual(matrix.add(self.a, self.b), [[6, 8], [10, 12]])
        self.assertEqual(matrix.subtract(self.b, self.a), [[4, 4], [4, 4]])

    def test_multiply(self):
        self.assertEqual(matrix.multiply(self.a, self.b), [[19, 22], [43, 50]])
        self.assertEqual(matrix.multiply([[1, 2, 3]], [[4], [5], [6]]), [[32]])

    def test_transpose(self):
        self.assertEqual(matrix.transpose([[1, 2, 3], [4, 5, 6]]), [[1, 4], [2, 5], [3, 6]])

    def test_determinant(self):
        cases = [
            ([[5]], 5),
            ([[1, 2], [3, 4]], -2),
            ([[0, 1], [1, 0]], -1),
            ([[2, 0, 1], [1, 3, 2], [1, 1, 1]], 0),
            ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], 0),
            ([[6, 1, 1], [4, -2, 5], [2, 8, 7]], -306),
            ([[2, 0, 0, 0], [0, 3, 0, 0], [0, 0, 4, 0], [0, 0, 0, 5]], 120),
        ]
        for rows, expected in cases:
            with self.subTest(rows=rows):
                self.assertEqual(matrix.determinant(self.fractions(rows)), expected)

    def test_decimals_are_exact(self):
        self.assertEqual(matrix.determinant(self.fractions([[0.1, 0.3], [0.3, 0.9]])), 0)
        self.assertEqual(matrix.determinant(self.fractions([[1 / 3, 1], [1, 3]])), 0)

    def test_inverse(self):
        half = Fraction(1, 2)
        self.assertEqual(matrix.inverse(self.fractions(self.a)), [[-2, 1], [3 * half, -half]])

    def test_a_matrix_times_its_inverse_is_the_identity(self):
        a = self.fractions([[0, 2, 1], [1, 0, 3], [4, 1, 0]])
        self.assertEqual(matrix.multiply(a, matrix.inverse(a)), matrix.identity(3))

    def test_rank(self):
        self.assertEqual(matrix.rank(self.fractions([[1, 2], [2, 4]])), 1)
        self.assertEqual(matrix.rank(self.fractions([[1, 2, 3], [4, 5, 6]])), 2)
        self.assertEqual(matrix.rank(self.fractions([[0, 0], [0, 0]])), 0)

    def test_errors(self):
        wide = [[1, 2, 3], [4, 5, 6]]
        cases = [
            (lambda: matrix.add(self.a, wide), "A and B must have the same size"),
            (lambda: matrix.multiply(wide, self.a), "The columns of the first matrix"),
            (lambda: matrix.determinant(wide), "The matrix must be square"),
            (lambda: matrix.inverse(wide), "The matrix must be square"),
            (lambda: matrix.inverse(self.fractions([[1, 2], [2, 4]])), "This matrix has no inverse"),
        ]
        for operation, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    operation()

    def test_boxes_accept_expressions(self):
        self.assertEqual(read_number("1 / 3"), Fraction(1, 3))
        self.assertEqual(read_number("  "), 0)


if __name__ == "__main__":
    unittest.main()

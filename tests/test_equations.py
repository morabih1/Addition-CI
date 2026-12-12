"""Tests for the equation solver."""
import unittest
from fractions import Fraction

from calculator import exact
from equations import format_solution, solve_cubic, solve_quadratic, solve_system


class TestPolynomials(unittest.TestCase):
    def check(self, solve, cases):
        for coefficients, expected in cases:
            with self.subTest(coefficients=coefficients):
                solutions = solve(*(exact(number) for number in coefficients))
                self.assertEqual([format_solution(number) for number in solutions], expected)

    def test_quadratic(self):
        self.check(solve_quadratic, [
            ((1, -5, 6), ["2", "3"]),
            ((1, 2, 1), ["-1", "-1"]),
            ((1, 0, 0), ["0", "0"]),
            ((1, 0, -2), ["-1.4142135623731", "1.4142135623731"]),
            ((1, 0, 1), ["i", "-i"]),
            ((1, -2, 5), ["1 + 2i", "1 - 2i"]),
            ((-1, 5, -6), ["2", "3"]),
            ((1, -0.3, 0.02), ["0.1", "0.2"]),
        ])

    def test_quadratic_keeps_a_very_small_solution(self):
        small, large = solve_quadratic(1, -100000000, 1)
        self.assertAlmostEqual(small * 1e8, 1)
        self.assertAlmostEqual(large / 1e8, 1)

    def test_cubic(self):
        self.check(solve_cubic, [
            ((1, -6, 11, -6), ["1", "2", "3"]),
            ((1, -3, 3, -1), ["1", "1", "1"]),
            ((1, 0, 0, 0), ["0", "0", "0"]),
            ((2, -4, -22, 24), ["-3", "1", "4"]),
            ((1, 0, 0, -1), ["1", "-0.5 + 0.86602540378444i", "-0.5 - 0.86602540378444i"]),
            ((-3, 1, 0, 0), ["0", "0", "0.33333333333333"]),
            ((1, 0, -2, 0), ["-1.4142135623731", "0", "1.4142135623731"]),
        ])

    def test_first_coefficient_must_not_be_zero(self):
        for solve, coefficients in ((solve_quadratic, (0, 1, 2)), (solve_cubic, (0, 1, 2, 3))):
            with self.subTest(solve=solve.__name__):
                with self.assertRaisesRegex(ValueError, "a must not be 0"):
                    solve(*coefficients)


class TestSystems(unittest.TestCase):
    def solve(self, rows):
        return solve_system([[Fraction(number) for number in row] for row in rows])

    def test_systems(self):
        self.assertEqual(self.solve([[2, 1, 5], [1, -1, 1]]), [2, 1])
        self.assertEqual(self.solve([[0, 1, 3], [1, 0, 2]]), [2, 3])
        self.assertEqual(self.solve([[1, 1, 1, 6], [0, 2, 5, -4], [2, 5, -1, 27]]), [5, 3, -2])

    def test_no_solution(self):
        with self.assertRaisesRegex(ValueError, "These equations have no solution"):
            self.solve([[1, 1, 2], [1, 1, 3]])

    def test_infinitely_many_solutions(self):
        with self.assertRaisesRegex(ValueError, "infinitely many solutions"):
            self.solve([[1, 1, 2], [2, 2, 4]])

    def test_equations_must_match_unknowns(self):
        with self.assertRaisesRegex(ValueError, "must equal the number of unknowns"):
            self.solve([[1, 1, 2]])


if __name__ == "__main__":
    unittest.main()

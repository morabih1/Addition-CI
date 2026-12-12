"""Tests for the steps of the solutions."""
import unittest

import equations
import matrix
from calculator import exact, show_exact


def fractions(rows):
    return [[exact(number) for number in row] for row in rows]


def texts(steps):
    return [step["text"] for step in steps]


class TestMatrixSteps(unittest.TestCase):
    def test_determinant_of_two_rows_uses_the_formula(self):
        steps = []
        matrix.determinant(fractions([[1, 2], [-3, 4]]), steps)
        self.assertEqual(texts(steps), ["det A = ad - bc = 1 × 4 - 2 × (-3) = 10"])

    def test_determinant_of_three_rows(self):
        steps = []
        result = matrix.determinant(fractions([[0, 2, 0], [1, 0, 0], [0, 0, 3]]), steps)
        self.assertEqual(result, -6)
        self.assertEqual(steps[0]["text"], "Swap row 1 and row 2.")
        self.assertEqual(steps[0]["matrix"], [["1", "0", "0"], ["0", "2", "0"], ["0", "0", "3"]])
        self.assertTrue(steps[-1]["text"].endswith("(-1) × 1 × 2 × 3 = -6"))

    def test_determinant_zero_is_explained(self):
        steps = []
        matrix.determinant(fractions([[1, 2, 3], [4, 5, 6], [7, 8, 9]]), steps)
        self.assertEqual(steps[-1]["text"], "A row is all zeros, so det A = 0.")

    def test_inverse(self):
        steps = []
        matrix.inverse(fractions([[2, 0], [1, 1]]), steps)
        self.assertEqual(texts(steps), [
            "Write the identity matrix next to A.",
            "Divide row 1 by 2.",
            "Make the rest of column 1 zero: row 2 - 1 × row 1.",
            "The left side is now the identity, so the right side is the inverse.",
        ])
        self.assertEqual(steps[2]["matrix"], [["1", "0", "1/2", "0"], ["0", "1", "-1/2", "1"]])

    def test_rank(self):
        steps = []
        matrix.rank(fractions([[1, 2], [2, 4]]), steps)
        self.assertEqual(steps[-1]["text"], "Rows that are not all zeros: 1. This is the rank.")


class TestEquationSteps(unittest.TestCase):
    def test_quadratic(self):
        steps = []
        equations.solve_quadratic(*fractions([[1, -5, 6]])[0], steps)
        self.assertEqual(texts(steps), [
            "Solve x² - 5x + 6 = 0: a = 1, b = -5, c = 6",
            "Discriminant = b² - 4ac = (-5)² - 4 × 1 × 6 = 1. It is above 0, so there are two real solutions.",
            "x = (-b ± √discriminant) / 2a = (5 ± √1) / 2",
            "x₁ = 2, x₂ = 3",
        ])

    def test_quadratic_names_the_kind_of_solutions(self):
        cases = {(1, 2, 1): "both solutions are equal", (1, 0, 1): "the solutions are complex"}
        for coefficients, text in cases.items():
            with self.subTest(coefficients=coefficients):
                steps = []
                equations.solve_quadratic(*coefficients, steps)
                self.assertIn(text, steps[1]["text"])

    def test_cubic(self):
        steps = []
        equations.solve_cubic(*fractions([[2, -12, 22, -12]])[0], steps)
        self.assertEqual(steps[0]["text"], "Divide the equation by a: x³ - 6x² + 11x - 6 = 0")
        self.assertRegex(steps[1]["text"], r"x = [123]$")
        self.assertRegex(steps[2]["text"], r"^Divide by \(x - [123]\)\. What is left is x² - ")
        self.assertEqual(len(steps), 7)

    def test_system(self):
        steps = []
        equations.solve_system(fractions([[2, 1, 5], [1, -1, 1]]), steps)
        self.assertEqual(steps[0]["matrix"], [["2", "1", "5"], ["1", "-1", "1"]])
        self.assertEqual(steps[-2]["matrix"], [["1", "0", "2"], ["0", "1", "1"]])
        self.assertEqual({step.get("split", 2) for step in steps}, {2})

    def test_steps_do_not_change_the_result(self):
        cases = [(equations.solve_quadratic, (2, 3, -7)), (equations.solve_cubic, (1, 0, 0, -2))]
        for solve, coefficients in cases:
            with self.subTest(solve=solve.__name__):
                self.assertEqual(solve(*coefficients), solve(*coefficients, []))

    def test_writing_an_equation(self):
        cases = {
            (1, 0, -4): "x² - 4 = 0",
            (-1, 1, 0): "-x² + x = 0",
            (0.5, -2, 1): "(1/2)x² - 2x + 1 = 0",
        }
        for coefficients, text in cases.items():
            with self.subTest(text=text):
                self.assertEqual(equations.polynomial(*fractions([coefficients])[0]), text)

    def test_long_fractions_are_shown_as_decimals(self):
        self.assertEqual(show_exact(exact(1 / 3)), "1/3")
        self.assertEqual(show_exact(exact(2 ** 0.5)), "1.4142135623731")


if __name__ == "__main__":
    unittest.main()

"""Tests for expressions with several operations and brackets."""
import unittest

from calculator import Calculator, evaluate_expression


class TestMultiOperations(unittest.TestCase):
    def check(self, cases):
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                self.assertAlmostEqual(evaluate_expression(expression), expected)

    def test_several_operations(self):
        self.check({"2 * 3 / 2 + 5 - 1": 7, "1 + 2 + 3 + 4": 10, "2*3+4*5": 26})

    def test_multiply_and_divide_come_before_add_and_subtract(self):
        self.check({"2 + 3 * 4": 14, "20 - 10 / 5": 18, "1 + 10 % 4": 3})

    def test_same_priority_goes_from_left_to_right(self):
        self.check({"10 - 3 - 2": 5, "100 / 10 / 2": 5, "8 / 4 * 2": 4})

    def test_power_comes_first_and_goes_from_right_to_left(self):
        self.check({"2 * 3 ^ 2": 18, "2 ^ 3 ^ 2": 512, "2 ^ -1 * 4": 2})

    def test_brackets(self):
        self.check({
            "(2 + 3) * 4": 20,
            "2 * (3 + (4 - 1)) ^ 2": 72,
            "((7))": 7,
            "-(2 + 3)": -5,
        })

    def test_signs(self):
        self.check({"2 - -3": 5, "2 * -3": -6, "-2 ^ 2": 4, "0 - 2 ^ 2": -4})

    def test_square_root_inside_an_expression(self):
        self.check({"sqrt 9 + 1": 4, "2 * sqrt 16": 8, "sqrt(9 + 16)": 5, "sqrt sqrt 16": 2})

    def test_invalid_expressions(self):
        for expression in (
            "", "2 + 3 *", "* 2 + 3", "(2 + 3", "2 + 3)", "()", "2 3", "2 (3)", "2 + * 3", "1.2.3", "2 + x",
        ):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ValueError, "Invalid expression. Example: 2 \\+ 3"):
                    evaluate_expression(expression)

    def test_errors_inside_a_longer_expression(self):
        cases = {
            "1 + 5 / (3 - 3)": "Cannot divide by zero",
            "2 * sqrt(1 - 5)": "Cannot calculate square root of a negative number",
            "1 / 10 ^ 400": "Number is too large",
            "1 + (0 - 8) ^ 0.5": "Result is not a real number",
            "(" * 100000: "Expression is too long",
        }
        for expression, message in cases.items():
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    evaluate_expression(expression)

    def test_history_holds_the_whole_expression_once(self):
        calc = Calculator()
        evaluate_expression("2 * 3 / 2 + 5 - 1", calc)
        self.assertEqual(calc.history, [("2 * 3 / 2 + 5 - 1", 7)])


if __name__ == "__main__":
    unittest.main()

"""Unit tests for calculator expression input."""
import unittest

from calculator import evaluate_expression


class TestEvaluateExpression(unittest.TestCase):
    def test_supports_all_four_operations(self):
        examples = {
            "2 + 3": 5,
            "8 - 3": 5,
            "4 * 3": 12,
            "10 / 4": 2.5,
        }

        for expression, expected in examples.items():
            with self.subTest(expression=expression):
                self.assertEqual(evaluate_expression(expression), expected)

    def test_accepts_spaces_and_negative_numbers(self):
        self.assertEqual(evaluate_expression("  -2 + 5  "), 3)

    def test_rejects_invalid_expressions_with_clear_error(self):
        for expression in ("2 +", "hello", "2 ** 3", "nan + 1", "inf / 2"):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ValueError, "Invalid expression"):
                    evaluate_expression(expression)

    def test_reports_division_by_zero(self):
        with self.assertRaisesRegex(ValueError, "Cannot divide by zero"):
            evaluate_expression("5 / 0")

    def test_rejects_numbers_too_large(self):
        with self.assertRaisesRegex(ValueError, "Number is too large"):
            evaluate_expression("9" * 400 + " * 1")
    def test_power_zero_to_negative_exponent(self):
        with self.assertRaisesRegex(ValueError, "Cannot divide by zero"):
            evaluate_expression("0 ^ -1")

    def test_power_negative_base_fractional_exponent(self):
        with self.assertRaisesRegex(ValueError, "Result is not a real number"):
            evaluate_expression("-8 ^ 0.5")

    def test_power_result_too_large(self):
        with self.assertRaisesRegex(ValueError, "Number is too large"):
            evaluate_expression("10 ^ 400")

    def test_supports_power_operation(self):
        examples = {
            "2 ^ 3": 8,
            "5 ^ 0": 1,
            "2 ^ -2": 0.25,
        }

        for expression, expected in examples.items():
                with self.subTest(expression=expression):
                    self.assertEqual(evaluate_expression(expression), expected)


    def test_supports_square_root(self):
        examples = {
            "sqrt 9": 3,
            "sqrt 16": 4,
            "sqrt 0": 0,
        }

        for expression, expected in examples.items():
            with self.subTest(expression=expression):
                self.assertEqual(evaluate_expression(expression), expected)

    def test_rejects_negative_square_root(self):
        with self.assertRaisesRegex(ValueError, "Cannot calculate square root of a negative number"):
            evaluate_expression("sqrt -4")

    def test_missing_square_root_operand_shows_sqrt_example(self):
        for expression in ("sqrt", "  sqrt  "):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ValueError, "Example: sqrt 9"):
                    evaluate_expression(expression)


if __name__ == "__main__":
    unittest.main()

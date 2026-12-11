"""Unit tests for Calculator.modulo and the % expression (issue #18)."""
import unittest

from calculator import Calculator, evaluate_expression, format_number


class TestModulo(unittest.TestCase):
    def setUp(self):
        self.calc = Calculator()

    def test_modulo_gives_remainder(self):
        # Test case from the issue: 10 % 3 -> 1
        self.assertEqual(self.calc.modulo(10, 3), 1)

    def test_modulo_with_no_remainder(self):
        self.assertEqual(self.calc.modulo(9, 3), 0)

    def test_modulo_smaller_number_than_divisor(self):
        self.assertEqual(self.calc.modulo(2, 5), 2)

    def test_modulo_negative_number(self):
        # Python keeps the sign of the divisor: -10 % 3 -> 2
        self.assertEqual(self.calc.modulo(-10, 3), 2)

    def test_modulo_decimals(self):
        self.assertAlmostEqual(self.calc.modulo(5.5, 2), 1.5)

    def test_modulo_by_zero_raises_value_error(self):
        # Test case from the issue: % 0 must show a clear error
        with self.assertRaises(ValueError) as context:
            self.calc.modulo(10, 0)
        self.assertEqual(str(context.exception), "Cannot divide by zero")

    def test_modulo_invalid_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.calc.modulo("10", 3)


class TestModuloExpression(unittest.TestCase):
    def test_expression_uses_percent_sign(self):
        self.assertEqual(evaluate_expression("10 % 3"), 1)

    def test_expression_works_without_spaces(self):
        self.assertEqual(evaluate_expression("10%3"), 1)

    def test_expression_accepts_negative_numbers(self):
        self.assertEqual(evaluate_expression("  -10 % 3  "), 2)

    def test_expression_reports_modulo_by_zero(self):
        with self.assertRaisesRegex(ValueError, "Cannot divide by zero"):
            evaluate_expression("10 % 0")

    def test_expression_result_shows_without_trailing_zero(self):
        self.assertEqual(format_number(evaluate_expression("10 % 3")), "1")


if __name__ == "__main__":
    unittest.main()

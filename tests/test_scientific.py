"""Tests for the scientific functions, the constants and the angle units."""
import math
import unittest

from calculator import Calculator, evaluate_expression, format_number, main


def show(expression, angle_unit="deg"):
    """Return the result as the user sees it."""
    return format_number(evaluate_expression(expression, Calculator(angle_unit)))


class TestScientificFunctions(unittest.TestCase):
    def check(self, cases, angle_unit="deg"):
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                self.assertEqual(show(expression, angle_unit), expected)

    def test_trigonometry_in_degrees(self):
        self.check({
            "sin 30": "0.5", "sin 180": "0", "cos 60": "0.5", "cos 90": "0",
            "tan 45": "1", "tan 180": "0", "sin(-90)": "-1",
        })

    def test_trigonometry_in_radians(self):
        self.check({"sin(pi / 6)": "0.5", "cos pi": "-1", "tan(pi / 4)": "1", "sin pi": "0"}, "rad")

    def test_inverse_trigonometry(self):
        self.check({"asin 0.5": "30", "acos 0.5": "60", "atan 1": "45", "acos(-1)": "180"})
        self.check({"asin 1 / pi": "0.5", "atan 1 * 4 / pi": "1"}, "rad")

    def test_hyperbolic_functions(self):
        self.check({"sinh 0": "0", "cosh 0": "1", "tanh 0": "0"})
        self.assertAlmostEqual(evaluate_expression("cosh 2 ^ 2 - sinh 2 ^ 2"), 1)

    def test_logarithms_and_exponential(self):
        self.check({"log 1000": "3", "ln e": "1", "ln(e ^ 5)": "5", "exp 0": "1", "ln(exp 3)": "3"})

    def test_factorial(self):
        self.check({"5!": "120", "0!": "1", "3! + 1": "7", "3!!": "720", "2 ^ 3!": "64", "-3!": "-6"})

    def test_roots_and_absolute_value(self):
        self.check({"cbrt 27": "3", "cbrt(-8)": "-2", "abs(3 - 10)": "7", "sqrt(9)!": "6"})

    def test_constants(self):
        self.assertEqual(evaluate_expression("pi"), math.pi)
        self.assertEqual(evaluate_expression("2 * e"), 2 * math.e)

    def test_functions_mix_with_operations(self):
        self.check({"2 * sin 30 + 5": "6", "sin 30 ^ 2": "0.25", "sin(asin 1)": "1", "SIN 30": "0.5"})

    def test_errors(self):
        cases = {
            "tan 90": "Tangent is not defined for this angle",
            "tan 270": "Tangent is not defined for this angle",
            "asin 2": "Inverse sine needs a number from -1 to 1",
            "acos(-2)": "Inverse cosine needs a number from -1 to 1",
            "log 0": "Logarithm needs a number above zero",
            "ln(-1)": "Logarithm needs a number above zero",
            "2.5!": "Factorial needs a whole number of 0 or more",
            "(-3)!": "Factorial needs a whole number of 0 or more",
            "171!": "Number is too large",
            "exp 1000": "Number is too large",
            "sinh 1000": "Number is too large",
            "sin": "Invalid expression. Example: 2 + 3",
            "sin()": "Invalid expression. Example: 2 + 3",
            "!5": "Invalid expression. Example: 2 + 3",
            "2 pi": "Invalid expression. Example: 2 + 3",
            "2e5": "Invalid expression. Example: 2 + 3",
            "sinx": "Invalid expression. Example: 2 + 3",
        }
        for expression, message in cases.items():
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError) as caught:
                    evaluate_expression(expression)
                self.assertEqual(str(caught.exception), message)

    def test_functions_reject_text(self):
        calc = Calculator()
        functions = (
            calc.cube_root, calc.sine, calc.cosine, calc.tangent, calc.arcsine, calc.arccosine,
            calc.arctangent, calc.hyperbolic_sine, calc.hyperbolic_cosine, calc.hyperbolic_tangent,
            calc.logarithm, calc.natural_logarithm, calc.exponential, calc.absolute, calc.factorial,
        )
        for function in functions:
            with self.subTest(function=function.__name__):
                with self.assertRaises(TypeError):
                    function("1")


class TestDisplay(unittest.TestCase):
    def test_small_computer_errors_are_hidden(self):
        cases = {"0.1 + 0.2": "0.3", "1 / 3": "0.33333333333333", "2 / 3 * 3": "2", "1.1 * 3": "3.3"}
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                self.assertEqual(show(expression), expected)

    def test_command_line_changes_the_angle_unit(self):
        answers = iter(["sin 90", "rad", "sin(pi / 2)", "deg", "cos 180", "q"])
        printed = []
        main(input_func=lambda prompt: next(answers), output=printed.append)
        output = "\n".join(printed)
        for line in ("sin 90 = 1", "now in radians", "sin(pi / 2) = 1", "now in degrees", "cos 180 = -1"):
            with self.subTest(line=line):
                self.assertIn(line, output)


if __name__ == "__main__":
    unittest.main()

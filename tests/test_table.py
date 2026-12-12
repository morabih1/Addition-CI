"""Tests for the table of values of a function."""
import unittest

from calculator import Calculator, function_table


class TestFunctionTable(unittest.TestCase):
    def test_one_function(self):
        self.assertEqual(function_table(["x ^ 2"], 0, 3, 1), [[0, 0], [1, 1], [2, 4], [3, 9]])

    def test_two_functions(self):
        self.assertEqual(function_table(["x", "2 * x"], 1, 2, 1), [[1, 1, 2], [2, 2, 4]])

    def test_decimal_step_reaches_the_end(self):
        rows = function_table(["x"], 0, 0.3, 0.1)
        self.assertEqual([x for x, _ in rows], [0, 0.1, 0.2, 0.3])

    def test_end_between_two_steps_is_not_passed(self):
        self.assertEqual([x for x, _ in function_table(["x"], 0, 5, 2)], [0, 2, 4])

    def test_angle_unit(self):
        self.assertEqual(function_table(["sin(x)"], 90, 90, 1, Calculator("deg")), [[90, 1]])

    def test_no_value_is_none(self):
        self.assertEqual(function_table(["ln(x)"], 0, 1, 1), [[0, None], [1, 0]])

    def test_errors(self):
        cases = [
            (0, 5, 0, "The step must be above zero"),
            (0, 5, -1, "The step must be above zero"),
            (5, 0, 1, "The start must not be after the end"),
            (0, 1000, 1, "The table can have 200 rows at most"),
        ]
        for start, end, step, message in cases:
            with self.subTest(start=start, end=end, step=step):
                with self.assertRaisesRegex(ValueError, message):
                    function_table(["x"], start, end, step)
        with self.assertRaisesRegex(ValueError, "Invalid expression"):
            function_table(["x +"], 0, 1, 1)


if __name__ == "__main__":
    unittest.main()

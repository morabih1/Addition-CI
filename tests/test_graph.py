"""Tests for the points of a function graph."""
import unittest

from calculator import Calculator, evaluate_expression, graph_points


class TestGraphPoints(unittest.TestCase):
    def test_points_of_a_function(self):
        points = graph_points("x ^ 2 + 1", -2, 2, count=5)
        self.assertEqual(points, [(-2, 5), (-1, 2), (0, 1), (1, 2), (2, 5)])

    def test_angle_unit(self):
        self.assertEqual(graph_points("sin(x)", 0, 180, count=3), [(0, 0), (90, 1), (180, 0)])
        _, y = graph_points("cos(x)", 0, 1, Calculator("rad"), count=2)[0]
        self.assertEqual(y, 1)

    def test_constant_function(self):
        self.assertEqual(graph_points("5", 0, 1, count=2), [(0, 5), (1, 5)])

    def test_no_value_is_none(self):
        self.assertEqual(graph_points("1 / x", -1, 1, count=3), [(-1, -1), (0, None), (1, 1)])
        self.assertEqual(graph_points("sqrt(x)", -4, 4, count=3), [(-4, None), (0, 0), (4, 2)])

    def test_invalid_functions(self):
        for expression in ("", "x +", "2 x", "y", "x x", "hello", "1 / x +"):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ValueError, r"Invalid expression. Example: sin\(x\)"):
                    graph_points(expression, -1, 1)

    def test_too_many_brackets(self):
        with self.assertRaisesRegex(ValueError, "Expression is too long"):
            graph_points("(" * 100000, -1, 1)

    def test_graphs_are_not_added_to_the_history(self):
        calc = Calculator()
        graph_points("x", 0, 1, calc)
        self.assertEqual(calc.history, [])

    def test_x_is_only_for_graphs(self):
        with self.assertRaisesRegex(ValueError, "Invalid expression"):
            evaluate_expression("x + 1")


if __name__ == "__main__":
    unittest.main()

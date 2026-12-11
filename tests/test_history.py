"""Unit tests for the calculation history and the h command (issue #7)."""
import unittest

from calculator import Calculator, evaluate_expression, format_history, main


def run_scenario(inputs):
    """Run the calculator with the given inputs and return everything it printed."""
    answers = iter(inputs)
    printed = []
    main(input_func=lambda prompt: next(answers), output=printed.append)
    return "\n".join(printed)


class TestHistory(unittest.TestCase):
    def setUp(self):
        self.calc = Calculator()

    def test_history_starts_empty(self):
        self.assertEqual(self.calc.history, [])

    def test_calculation_is_recorded(self):
        evaluate_expression("2 + 3", self.calc)
        self.assertEqual(self.calc.history, [("2 + 3", 5)])

    def test_history_keeps_every_calculation_in_order(self):
        for expression in ("2 + 3", "3 * 4", "8 - 10"):
            evaluate_expression(expression, self.calc)
        self.assertEqual(
            self.calc.history,
            [("2 + 3", 5), ("3 * 4", 12), ("8 - 10", -2)],
        )

    def test_failed_calculation_is_not_recorded(self):
        for expression in ("5 / 0", "hello", "2 +"):
            with self.assertRaises(ValueError):
                evaluate_expression(expression, self.calc)
        self.assertEqual(self.calc.history, [])


class TestFormatHistory(unittest.TestCase):
    def test_empty_history(self):
        self.assertEqual(format_history([]), "No calculations yet.")

    def test_entries_are_numbered(self):
        text = format_history([("2 + 3", 5), ("10 % 3", 1)])
        self.assertEqual(text, "History:\n1. 2 + 3 = 5\n2. 10 % 3 = 1")

    def test_decimal_result_is_shown_as_typed_by_the_user(self):
        text = format_history([("10 / 4", 2.5)])
        self.assertEqual(text, "History:\n1. 10 / 4 = 2.5")


class TestHistoryInMenu(unittest.TestCase):
    def test_h_shows_previous_results(self):
        output = run_scenario(["2 + 3", "3 * 4", "h", "q"])
        self.assertIn("1. 2 + 3 = 5", output)
        self.assertIn("2. 3 * 4 = 12", output)

    def test_uppercase_h_works_too(self):
        output = run_scenario(["2 + 3", "H", "q"])
        self.assertIn("1. 2 + 3 = 5", output)

    def test_h_with_no_calculations_yet(self):
        output = run_scenario(["h", "q"])
        self.assertIn("No calculations yet.", output)

    def test_calculator_keeps_running_after_h(self):
        output = run_scenario(["2 + 3", "h", "4 * 4", "q"])
        self.assertIn("Result: 4 * 4 = 16", output)
        self.assertIn("Goodbye!", output)


if __name__ == "__main__":
    unittest.main()

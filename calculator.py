"""Simple Calculator - CSCI313 Software Engineering project.

The Calculator class performs the arithmetic operations, and the
ExpressionParser class calculates expressions with several operations.
Run this file to use the calculator from the command line:

    python calculator.py
"""
import re
import math


class Calculator:
    """Performs basic arithmetic on two numbers."""

    def __init__(self):
        """Start with an empty list of past calculations (issue #7)."""
        self.history = []

    def _validate(self, a, b):
        """Raise TypeError if a or b is not an int or a float."""
        if type(a) not in (int, float) or type(b) not in (int, float):
            raise TypeError("Both operands must be numbers")

    def add(self, a, b):
        """Return a + b."""
        self._validate(a, b)
        return a + b

    def subtract(self, a, b):
        """Return a - b."""
        self._validate(a, b)
        return a - b

    def multiply(self, a, b):
        """Return a * b."""
        self._validate(a, b)
        return a * b

    def divide(self, a, b):
        """Return a / b. Raise ValueError if b is zero."""
        self._validate(a, b)
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b

    def modulo(self, a, b):
        """Return the remainder of a divided by b. Raise ValueError if b is zero."""
        self._validate(a, b)
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a % b

    def square_root(self, a):
        """Return the square root of a."""
        if type(a) not in (int, float):
            raise TypeError("Operand must be a number")
        if a < 0:
            raise ValueError("Cannot calculate square root of a negative number")
        return math.sqrt(a)

    def power(self, a, b):
        """Return a raised to the power of b."""
        self._validate(a, b)
        return a ** b


def format_number(value):
    """Show whole numbers without a trailing .0 (8.0 -> 8)."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def format_history(history):
    """Return the past calculations as one printable block (issue #7)."""
    if not history:
        return "No calculations yet."

    lines = ["History:"]
    for number, (expression, result) in enumerate(history, start=1):
        lines.append(f"{number}. {expression} = {format_number(result)}")
    return "\n".join(lines)


# One piece of an expression: a number, the word sqrt, an operator or a bracket.
TOKEN = re.compile(r"\s*(\d+(?:\.\d*)?|\.\d+|sqrt\b|[-+*/%^()])")


def split_tokens(expression):
    """Split '2 * (3 + 4)' into ['2', '*', '(', '3', '+', '4', ')']."""
    expression = expression.strip()
    tokens = []
    position = 0
    while position < len(expression):
        match = TOKEN.match(expression, position)
        if not match:
            raise ValueError("Invalid expression")
        tokens.append(match.group(1))
        position = match.end()
    return tokens


class ExpressionParser:
    """Calculates an expression with several operations, in the right order.

    Each method handles one level of priority and asks the next method for
    the stronger level first:

        add_subtract -> multiply_divide -> power -> operand
    """

    def __init__(self, tokens, calc):
        self.tokens = tokens
        self.position = 0
        self.calc = calc

    def peek(self):
        """Return the next token without using it, or None at the end."""
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def take(self):
        """Return the next token and move past it."""
        token = self.peek()
        self.position += 1
        return token

    def apply(self, operation, *numbers):
        """Run one Calculator operation and check that its result is usable."""
        try:
            result = operation(*numbers)
        except ZeroDivisionError:
            raise ValueError("Cannot divide by zero")
        except OverflowError:
            raise ValueError("Number is too large")
        if isinstance(result, complex):
            raise ValueError("Result is not a real number")
        if not math.isfinite(result):
            raise ValueError("Number is too large")
        return result

    def parse(self):
        """Calculate the whole expression."""
        result = self.add_subtract()
        if self.peek() is not None:
            raise ValueError("Invalid expression")
        return result

    def add_subtract(self):
        """Handle + and -, from left to right."""
        operations = {"+": self.calc.add, "-": self.calc.subtract}
        result = self.multiply_divide()
        while self.peek() in operations:
            operation = operations[self.take()]
            result = self.apply(operation, result, self.multiply_divide())
        return result

    def multiply_divide(self):
        """Handle *, / and %, from left to right."""
        operations = {"*": self.calc.multiply, "/": self.calc.divide, "%": self.calc.modulo}
        result = self.power()
        while self.peek() in operations:
            operation = operations[self.take()]
            result = self.apply(operation, result, self.power())
        return result

    def power(self):
        """Handle ^, from right to left: 2 ^ 3 ^ 2 is 2 ^ (3 ^ 2)."""
        base = self.operand()
        if self.peek() == "^":
            self.take()
            return self.apply(self.calc.power, base, self.power())
        return base

    def operand(self):
        """Read one value. A sign belongs to the value after it, so -2 ^ 2 is 4."""
        if self.peek() in ("+", "-"):
            sign = self.take()
            value = self.unsigned_operand()
            return -value if sign == "-" else value
        return self.unsigned_operand()

    def unsigned_operand(self):
        """Read a number, a square root, or an expression in brackets."""
        token = self.take()
        if token == "sqrt":
            return self.apply(self.calc.square_root, self.operand())
        if token == "(":
            result = self.add_subtract()
            if self.take() != ")":
                raise ValueError("Invalid expression")
            return result
        if token is None or token in "+-*/%^)":
            raise ValueError("Invalid expression")
        return self.apply(float, token)


def evaluate_expression(expression, calc=None):
    """Evaluate an expression such as '2 + 3' or '2 * (3 + 4) - sqrt 9'."""
    calc = calc or Calculator()
    try:
        result = ExpressionParser(split_tokens(expression), calc).parse()
    except RecursionError:
        raise ValueError("Expression is too long")
    except ValueError as error:
        if str(error) != "Invalid expression":
            raise
        example = "sqrt 9" if re.match(r"\s*sqrt\b", expression) else "2 + 3"
        raise ValueError(f"Invalid expression. Example: {example}")

    calc.history.append((expression.strip(), result))
    return result


def main(input_func=input, output=print):
    """Run the calculator until the user chooses to quit."""
    calc = Calculator()
    output("=== Simple Calculator ===")

    while True:
        expression = input_func("Enter expression (or h for history, q to quit): ").strip()

        if expression.lower() == "q":
            output("Goodbye!")
            return

        if expression.lower() == "h":
            output(format_history(calc.history))
            continue

        try:
            result = evaluate_expression(expression, calc)
        except ValueError as error:
            output(f"Error: {error}")
            continue

        output(f"Result: {expression} = {format_number(result)}")

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")


"""Simple Calculator - CSCI313 Software Engineering project.

The Calculator class performs the arithmetic and scientific operations, and the
ExpressionParser class calculates expressions with several operations.
Run this file to use the calculator from the command line:

    python calculator.py
"""
import math
import re
from fractions import Fraction


class Calculator:
    """Performs arithmetic and scientific operations."""

    def __init__(self, angle_unit="deg"):
        """Start with no past calculations (issue #7) and angles in degrees."""
        self.history = []
        self.angle_unit = angle_unit  # "deg" or "rad"

    def _validate(self, a, b):
        """Raise TypeError if a or b is not an int or a float."""
        if type(a) not in (int, float) or type(b) not in (int, float):
            raise TypeError("Both operands must be numbers")

    def _validate_one(self, a):
        """Raise TypeError if a is not an int or a float."""
        if type(a) not in (int, float):
            raise TypeError("Operand must be a number")

    def _to_radians(self, angle):
        """Python's trigonometry works in radians, so convert degrees first."""
        return math.radians(angle) if self.angle_unit == "deg" else angle

    def _from_radians(self, angle):
        """Return an angle in the unit the user chose."""
        return math.degrees(angle) if self.angle_unit == "deg" else angle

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

    def cube_root(self, a):
        """Return the cube root of a. It also works for negative numbers."""
        self._validate_one(a)
        root = math.copysign(abs(a) ** (1 / 3), a)
        nearest = round(root)
        return float(nearest) if nearest ** 3 == a else root

    # Trigonometry. Results are rounded to 15 places, because pi is not exact
    # in a computer: without it, sin 180 would be 0.00000000000000012, not 0.

    def sine(self, a):
        """Return the sine of the angle a."""
        self._validate_one(a)
        return round(math.sin(self._to_radians(a)), 15)

    def cosine(self, a):
        """Return the cosine of the angle a."""
        self._validate_one(a)
        return round(math.cos(self._to_radians(a)), 15)

    def tangent(self, a):
        """Return the tangent of the angle a. Raise ValueError at 90 degrees."""
        if self.cosine(a) == 0:
            raise ValueError("Tangent is not defined for this angle")
        return round(math.tan(self._to_radians(a)), 14)

    def arcsine(self, a):
        """Return the angle whose sine is a."""
        self._validate_one(a)
        if not -1 <= a <= 1:
            raise ValueError("Inverse sine needs a number from -1 to 1")
        return self._from_radians(math.asin(a))

    def arccosine(self, a):
        """Return the angle whose cosine is a."""
        self._validate_one(a)
        if not -1 <= a <= 1:
            raise ValueError("Inverse cosine needs a number from -1 to 1")
        return self._from_radians(math.acos(a))

    def arctangent(self, a):
        """Return the angle whose tangent is a."""
        self._validate_one(a)
        return self._from_radians(math.atan(a))

    def hyperbolic_sine(self, a):
        """Return the hyperbolic sine of a."""
        self._validate_one(a)
        return math.sinh(a)

    def hyperbolic_cosine(self, a):
        """Return the hyperbolic cosine of a."""
        self._validate_one(a)
        return math.cosh(a)

    def hyperbolic_tangent(self, a):
        """Return the hyperbolic tangent of a."""
        self._validate_one(a)
        return math.tanh(a)

    def logarithm(self, a):
        """Return the logarithm of a to base 10."""
        self._validate_one(a)
        if a <= 0:
            raise ValueError("Logarithm needs a number above zero")
        return math.log10(a)

    def natural_logarithm(self, a):
        """Return the logarithm of a to base e."""
        self._validate_one(a)
        if a <= 0:
            raise ValueError("Logarithm needs a number above zero")
        return math.log(a)

    def exponential(self, a):
        """Return e raised to the power of a."""
        self._validate_one(a)
        return math.exp(a)

    def absolute(self, a):
        """Return a without its sign."""
        self._validate_one(a)
        return abs(a)

    def factorial(self, a):
        """Return a! = 1 * 2 * ... * a, for a whole number of 0 or more."""
        self._validate_one(a)
        if a < 0 or a != int(a):
            raise ValueError("Factorial needs a whole number of 0 or more")
        if a > 170:
            raise OverflowError("171! is too large for a float")
        return float(math.factorial(int(a)))


def format_number(value):
    """Show whole numbers without a trailing .0 (8.0 -> 8).

    Other numbers are shown with 14 digits, which hides the small errors of
    computer arithmetic: 0.1 + 0.2 is shown as 0.3, not 0.30000000000000004.
    """
    if isinstance(value, float) and not value.is_integer():
        value = float(f"{value:.14g}")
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


# The functions and constants an expression can use.
FUNCTIONS = {
    "sqrt": Calculator.square_root,
    "cbrt": Calculator.cube_root,
    "sin": Calculator.sine,
    "cos": Calculator.cosine,
    "tan": Calculator.tangent,
    "asin": Calculator.arcsine,
    "acos": Calculator.arccosine,
    "atan": Calculator.arctangent,
    "sinh": Calculator.hyperbolic_sine,
    "cosh": Calculator.hyperbolic_cosine,
    "tanh": Calculator.hyperbolic_tangent,
    "log": Calculator.logarithm,
    "ln": Calculator.natural_logarithm,
    "exp": Calculator.exponential,
    "abs": Calculator.absolute,
}
CONSTANTS = {"pi": math.pi, "e": math.e}

MAX_TABLE_ROWS = 200

# One piece of an expression: a number, a name, an operator or a bracket.
NAMES = "|".join([*FUNCTIONS, *CONSTANTS, "x"])
TOKEN = re.compile(rf"\s*(\d+(?:\.\d*)?|\.\d+|(?:{NAMES})\b|[-+*/%^!()])", re.IGNORECASE)


def split_tokens(expression):
    """Split '2 * (3 + 4)' into ['2', '*', '(', '3', '+', '4', ')']."""
    expression = expression.strip()
    tokens = []
    position = 0
    while position < len(expression):
        match = TOKEN.match(expression, position)
        if not match:
            raise ValueError("Invalid expression")
        tokens.append(match.group(1).lower())
        position = match.end()
    return tokens


class ExpressionParser:
    """Calculates an expression with several operations, in the right order.

    Each method handles one level of priority and asks the next method for
    the stronger level first:

        add_subtract -> multiply_divide -> power -> operand -> factorials -> value
    """

    def __init__(self, tokens, calc, x=None):
        self.tokens = tokens
        self.position = 0
        self.calc = calc
        self.x = x  # the value of x when drawing a graph, otherwise None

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
            raise ValueError("Cannot divide by zero") from None
        except OverflowError:
            raise ValueError("Number is too large") from None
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
            value = self.factorials()
            return -value if sign == "-" else value
        return self.factorials()

    def factorials(self):
        """Read a value and any ! after it, such as 5! or (2 + 1)!"""
        value = self.value()
        while self.peek() == "!":
            self.take()
            value = self.apply(self.calc.factorial, value)
        return value

    def value(self):
        """Read a number, a constant, a function, or an expression in brackets."""
        token = self.peek()
        if token == "(":
            return self.brackets()
        self.take()
        if token in FUNCTIONS:
            # With brackets, only the brackets belong to the function: sqrt(9)! is 6.
            argument = self.brackets() if self.peek() == "(" else self.operand()
            return self.apply(FUNCTIONS[token], self.calc, argument)
        if token in CONSTANTS:
            return CONSTANTS[token]
        if token == "x" and self.x is not None:
            return self.x
        if token is None or token == "x" or token in "+-*/%^!)":
            raise ValueError("Invalid expression")
        return self.apply(float, token)

    def brackets(self):
        """Calculate an expression in brackets."""
        self.take()
        result = self.add_subtract()
        if self.take() != ")":
            raise ValueError("Invalid expression")
        return result


def evaluate_expression(expression, calc=None):
    """Evaluate an expression such as '2 + 3' or '2 * sin(30) + 5!'."""
    calc = calc or Calculator()
    try:
        result = ExpressionParser(split_tokens(expression), calc).parse()
    except RecursionError:
        raise ValueError("Expression is too long") from None
    except ValueError as error:
        if str(error) != "Invalid expression":
            raise
        example = "sqrt 9" if re.match(r"\s*sqrt\b", expression) else "2 + 3"
        raise ValueError(f"Invalid expression. Example: {example}") from None

    calc.history.append((expression.strip(), result))
    return result


def function_values(expression, xs, calc=None):
    """Calculate a function of x, such as sin(x), for every x in the list xs.

    The value is None where the function has none, such as 1 / x at x = 0.
    """
    calc = calc or Calculator()
    try:
        tokens = split_tokens(expression)
        values = []
        for x in xs:
            try:
                value = ExpressionParser(tokens, calc, x).parse()
            except ValueError as error:
                if str(error) == "Invalid expression":
                    raise
                value = None
            values.append(value)
    except RecursionError:
        raise ValueError("Expression is too long") from None
    except ValueError:
        raise ValueError("Invalid expression. Example: sin(x)") from None
    return values


def tidy(number):
    """Remove the small errors of computer arithmetic: 0.30000000000000004 -> 0.3."""
    return float(f"{number:.12g}")


def exact(number):
    """Return the fraction a float stands for: 0.1 -> 1/10 and 0.3333333333333333 -> 1/3.

    Matrices and equations use fractions, because floats have small errors that
    can turn a zero determinant into 0.0000000000000001.
    """
    simple = Fraction(number).limit_denominator(10000)
    return simple if float(simple) == number else Fraction(str(number))


def read_number(text):
    """Return the exact value of a box the user filled, such as 3, 1/2 or sqrt 2. Empty is 0."""
    return exact(evaluate_expression(text)) if text.strip() else Fraction(0)


def format_exact(number):
    """Show a fraction the way the calculator shows every result."""
    try:
        return format_number(float(number))
    except OverflowError:
        raise ValueError("Number is too large") from None


def show_exact(number):
    """Show a number inside the steps of a solution: 1/3 stays 1/3, not 0.33333333333333."""
    number = Fraction(number)
    return str(number) if number.denominator <= 10000 else format_exact(number)


def graph_points(expression, start, end, calc=None, count=601):
    """Return many points (x, y) between start and end, to draw a graph."""
    xs = [tidy(start + (end - start) * step / (count - 1)) for step in range(count)]
    return list(zip(xs, function_values(expression, xs, calc)))


def function_table(expressions, start, end, step, calc=None):
    """Return rows [x, f(x), g(x), ...] for x = start, start + step, ... up to end."""
    if step <= 0:
        raise ValueError("The step must be above zero")
    if end < start:
        raise ValueError("The start must not be after the end")
    count = math.floor(tidy((end - start) / step)) + 1
    if count > MAX_TABLE_ROWS:
        raise ValueError(f"The table can have {MAX_TABLE_ROWS} rows at most")
    xs = [tidy(start + step * row) for row in range(count)]
    columns = [function_values(expression, xs, calc) for expression in expressions]
    return [list(row) for row in zip(xs, *columns)]


def main(input_func=input, output=print):
    """Run the calculator until the user chooses to quit."""
    calc = Calculator()
    output("=== Simple Calculator ===")
    output("Angles are in degrees. Type rad or deg to change.")

    while True:
        expression = input_func("Enter expression (or h for history, q to quit): ").strip()

        if expression.lower() == "q":
            output("Goodbye!")
            return

        if expression.lower() == "h":
            output(format_history(calc.history))
            continue

        if expression.lower() in ("deg", "rad"):
            calc.angle_unit = expression.lower()
            output("Angles are now in " + ("degrees." if calc.angle_unit == "deg" else "radians."))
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


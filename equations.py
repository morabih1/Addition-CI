"""Equation mode: quadratic and cubic equations, and systems of linear equations.

The coefficients are fractions, so simple answers are exact.
"""
import cmath
import math
from fractions import Fraction

from calculator import format_number, show_exact
from matrix import bracket, reduce_rows


def polynomial(*coefficients):
    """Write an equation: 1, -5, 6 becomes x² - 5x + 6 = 0."""
    powers = ["", "x", "x²", "x³"][:len(coefficients)][::-1]
    text = ""
    for number, power in zip(coefficients, powers):
        if number == 0:
            continue
        size = show_exact(abs(number))
        if power and size == "1":
            size = ""
        elif power and "/" in size:
            size = f"({size})"
        if text:
            text += " - " if number < 0 else " + "
        elif number < 0:
            text = "-"
        text += size + power
    return f"{text} = 0"


def quadratic_steps(a, b, c, discriminant, solutions):
    """Explain the quadratic formula with the numbers of this equation."""
    if discriminant > 0:
        meaning = "It is above 0, so there are two real solutions."
    elif discriminant == 0:
        meaning = "It is 0, so both solutions are equal."
    else:
        meaning = "It is below 0, so the solutions are complex."
    formula = f"{bracket(b)}² - 4 × {bracket(a)} × {bracket(c)}"
    top = f"{show_exact(-b)} ± √{bracket(discriminant)}"
    names = ", ".join(f"x{mark} = {format_solution(x)}" for mark, x in zip("₁₂", solutions))
    return [{"text": text} for text in (
        f"Solve {polynomial(a, b, c)}: a = {show_exact(a)}, b = {show_exact(b)}, c = {show_exact(c)}",
        f"Discriminant = b² - 4ac = {formula} = {show_exact(discriminant)}. {meaning}",
        f"x = (-b ± √discriminant) / 2a = ({top}) / {bracket(2 * a)}",
        names,
    )]


def solve_quadratic(a, b, c, steps=None):
    """Return the two solutions of ax^2 + bx + c = 0. They can be complex.

    If steps is a list, the steps of the solution are added to it.
    """
    if a == 0:
        raise ValueError("a must not be 0")
    discriminant = b * b - 4 * a * c
    # Ignore a discriminant that is only a rounding error.
    if abs(discriminant) < 1e-13 * float(b * b + abs(4 * a * c)):
        discriminant = 0
    root = cmath.sqrt(float(discriminant))
    # Add numbers with the same sign, because subtracting close numbers loses digits.
    q = -(float(b) + math.copysign(root.real, b)) / 2
    if root.imag:
        solutions = [(-float(b) + root) / float(2 * a), (-float(b) - root) / float(2 * a)]
    elif q == 0:
        solutions = [0.0, 0.0]
    else:
        solutions = sorted([q / float(a), float(c) / q])
    if steps is not None:
        steps += quadratic_steps(a, b, c, discriminant, solutions)
    return solutions


def solve_cubic(a, b, c, d, steps=None):
    """Return the three solutions of ax^3 + bx^2 + cx + d = 0."""
    if a == 0:
        raise ValueError("a must not be 0")
    b, c, d = Fraction(b) / a, Fraction(c) / a, Fraction(d) / a  # now x^3 + bx^2 + cx + d = 0

    def value(x):
        return ((x + b) * x + c) * x + d

    # A cubic always crosses zero. Halve a range around the crossing until it is tiny.
    high = float(1 + max(abs(b), abs(c), abs(d)))
    low = -high
    while low < (middle := (low + high) / 2) < high:
        if value(Fraction(middle)) < 0:
            low = middle
        else:
            high = middle
    first = Fraction(high)

    def rest(x):
        """Divide the cubic by its solution x, and solve the quadratic that is left."""
        return solve_quadratic(1, b + x, c + x * (b + x))

    others = rest(first)
    # If a solution is a simple number, such as 2 or 1/3, start from its exact value.
    for solution in (high, *others):
        if not isinstance(solution, complex):
            simple = Fraction(solution).limit_denominator(1000)
            if value(simple) == 0:
                first, others = simple, rest(simple)
                break
    if steps is not None:
        factor = f"x {'-' if first >= 0 else '+'} {show_exact(abs(first))}" if first else "x"
        steps.append({"text": f"Divide the equation by a: {polynomial(1, b, c, d)}"})
        steps.append({"text": "A cubic equation always has a real solution. Halve a range around it until it is found: "
                              f"x = {show_exact(first)}"})
        left = (1, b + first, c + first * (b + first))
        steps.append({"text": f"Divide by ({factor}). What is left is {polynomial(*left)}"})
        solve_quadratic(*left, steps)
    solutions = [float(first), *others]
    return solutions if isinstance(others[0], complex) else sorted(solutions)


def solve_system(rows, steps=None):
    """Solve linear equations. Each row holds the coefficients, then the right side."""
    unknowns = len(rows[0]) - 1
    if len(rows) != unknowns:
        raise ValueError("The number of equations must equal the number of unknowns")
    if steps is not None:
        steps.append({"text": "Write the numbers of the equations as a matrix, with the right side after the line.",
                      "matrix": [[show_exact(x) for x in row] for row in rows], "split": unknowns})
    reduced, leading, _ = reduce_rows(rows, unknowns, steps)
    # A row such as 0 = 5 can never be true.
    if any(row[-1] != 0 and not any(row[:-1]) for row in reduced):
        raise ValueError("These equations have no solution")
    if len(leading) < unknowns:
        raise ValueError("These equations have infinitely many solutions")
    if steps is not None:
        steps.append({"text": "Each row now has one unknown, so the numbers after the line are the solutions."})
    return [row[-1] for row in reduced]


def format_solution(number):
    """Show a solution. A complex one looks like 1 + 2i."""
    if not isinstance(number, complex):
        return format_number(number)
    real, imaginary = format_number(number.real), format_number(abs(number.imag))
    imaginary = "i" if imaginary == "1" else f"{imaginary}i"
    if real == "0":
        return imaginary if number.imag > 0 else f"-{imaginary}"
    return f"{real} {'+' if number.imag > 0 else '-'} {imaginary}"

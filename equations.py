"""Equation mode: quadratic and cubic equations, and systems of linear equations.

The coefficients are fractions, so simple answers are exact.
"""
import cmath
import math
from fractions import Fraction

from calculator import format_number
from matrix import reduce_rows


def solve_quadratic(a, b, c):
    """Return the two solutions of ax^2 + bx + c = 0. They can be complex."""
    if a == 0:
        raise ValueError("a must not be 0")
    discriminant = b * b - 4 * a * c
    # Ignore a discriminant that is only a rounding error.
    if abs(discriminant) < 1e-13 * float(b * b + abs(4 * a * c)):
        discriminant = 0
    root = cmath.sqrt(float(discriminant))
    if root.imag:
        return [(-float(b) + root) / float(2 * a), (-float(b) - root) / float(2 * a)]
    # Add numbers with the same sign, because subtracting close numbers loses digits.
    q = -(float(b) + math.copysign(root.real, b)) / 2
    if q == 0:
        return [0.0, 0.0]
    return sorted([q / float(a), float(c) / q])


def solve_cubic(a, b, c, d):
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
    solutions = [float(first), *others]
    return solutions if isinstance(others[0], complex) else sorted(solutions)


def solve_system(rows):
    """Solve linear equations. Each row holds the coefficients, then the right side."""
    unknowns = len(rows[0]) - 1
    if len(rows) != unknowns:
        raise ValueError("The number of equations must equal the number of unknowns")
    reduced, leading, _ = reduce_rows(rows, unknowns)
    # A row such as 0 = 5 can never be true.
    if any(row[-1] != 0 and not any(row[:-1]) for row in reduced):
        raise ValueError("These equations have no solution")
    if len(leading) < unknowns:
        raise ValueError("These equations have infinitely many solutions")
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

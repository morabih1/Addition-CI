"""Matrix mode: operations on matrices, such as the determinant and the inverse.

A matrix is a list of rows. [[1, 2], [3, 4]] has the rows 1 2 and 3 4.
The numbers are fractions, so the results are exact.

Some functions accept a list called steps. They add the steps of the solution to
it: each step is a dictionary with a text, and sometimes a matrix.
"""
import math

from calculator import show_exact


def bracket(number):
    """Show a number in a product. A negative one needs brackets: 2 x (-3)."""
    text = show_exact(number)
    return f"({text})" if text.startswith("-") else text


def shape(a):
    """Return (number of rows, number of columns)."""
    return len(a), len(a[0])


def add(a, b):
    """Return a + b."""
    if shape(a) != shape(b):
        raise ValueError("A and B must have the same size")
    return [[x + y for x, y in zip(row_a, row_b)] for row_a, row_b in zip(a, b)]


def subtract(a, b):
    """Return a - b."""
    return add(a, [[-x for x in row] for row in b])


def multiply(a, b):
    """Return a * b: every row of a times every column of b."""
    if len(a[0]) != len(b):
        raise ValueError("The columns of the first matrix must equal the rows of the second")
    return [[sum(x * y for x, y in zip(row, column)) for column in zip(*b)] for row in a]


def transpose(a):
    """Return a with its rows as columns."""
    return [list(column) for column in zip(*a)]


def identity(size):
    """Return the matrix with 1 on the diagonal and 0 elsewhere."""
    return [[int(row == column) for column in range(size)] for row in range(size)]


def reduce_rows(a, columns, steps=None):
    """Use Gauss-Jordan elimination on the first columns of a.

    Return the reduced matrix, the columns that have a leading 1, and the
    factors of the determinant: every number a row was divided by, and -1 for
    every swap. If steps is a list, each step is added to it.
    """
    a = [list(row) for row in a]
    leading = []
    factors = []

    def record(text):
        if steps is not None:
            steps.append({"text": text, "matrix": [[show_exact(x) for x in row] for row in a], "split": columns})

    for column in range(columns):
        top = len(leading)
        # Find a row with a number other than zero in this column.
        pivot = next((row for row in range(top, len(a)) if a[row][column] != 0), None)
        if pivot is None:
            continue
        if pivot != top:
            a[top], a[pivot] = a[pivot], a[top]
            factors.append(-1)
            record(f"Swap row {top + 1} and row {pivot + 1}.")
        divisor = a[top][column]
        factors.append(divisor)
        if divisor != 1:
            a[top] = [x / divisor for x in a[top]]
            record(f"Divide row {top + 1} by {show_exact(divisor)}.")
        # Make the rest of the column zero.
        changes = []
        for row in range(len(a)):
            times = a[row][column]
            if row != top and times != 0:
                a[row] = [x - times * y for x, y in zip(a[row], a[top])]
                sign, size = ("-", times) if times > 0 else ("+", -times)
                changes.append(f"row {row + 1} {sign} {show_exact(size)} × row {top + 1}")
        if changes:
            record(f"Make the rest of column {column + 1} zero: {', '.join(changes)}.")
        leading.append(column)
        if len(leading) == len(a):
            break
    return a, leading, factors


def check_square(a):
    """Raise ValueError if a does not have as many rows as columns."""
    if len(a) != len(a[0]):
        raise ValueError("The matrix must be square")


def determinant(a, steps=None):
    """Return the determinant of a square matrix."""
    check_square(a)
    _, leading, factors = reduce_rows(a, len(a), steps if len(a) > 2 else None)
    result = math.prod(factors) if len(leading) == len(a) else 0
    if steps is not None:
        if len(a) == 1:
            steps.append({"text": "The determinant of one number is the number itself."})
        elif len(a) == 2:
            (p, q), (r, s) = [[bracket(x) for x in row] for row in a]
            steps.append({"text": f"det A = ad - bc = {p} × {s} - {q} × {r} = {show_exact(result)}"})
        elif len(leading) < len(a):
            steps.append({"text": "A row is all zeros, so det A = 0."})
        else:
            product = " × ".join(bracket(x) for x in factors)
            steps.append({"text": "det A is the product of the numbers the rows were divided by, "
                                  f"and -1 for each swap: {product} = {show_exact(result)}"})
    return result


def inverse(a, steps=None):
    """Return the inverse: put the identity next to a, then reduce a to the identity."""
    check_square(a)
    size = len(a)
    wide = [list(row) + extra for row, extra in zip(a, identity(size))]
    if steps is not None:
        steps.append({"text": "Write the identity matrix next to A.", "split": size,
                      "matrix": [[show_exact(x) for x in row] for row in wide]})
    reduced, leading, _ = reduce_rows(wide, size, steps)
    if len(leading) < size:
        raise ValueError("This matrix has no inverse, because its determinant is 0")
    if steps is not None:
        steps.append({"text": "The left side is now the identity, so the right side is the inverse."})
    return [row[size:] for row in reduced]


def rank(a, steps=None):
    """Return the number of independent rows."""
    leading = reduce_rows(a, len(a[0]), steps)[1]
    if steps is not None:
        steps.append({"text": f"Rows that are not all zeros: {len(leading)}. This is the rank."})
    return len(leading)

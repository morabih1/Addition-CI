"""Matrix mode: operations on matrices, such as the determinant and the inverse.

A matrix is a list of rows. [[1, 2], [3, 4]] has the rows 1 2 and 3 4.
The numbers are fractions, so the results are exact.
"""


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


def reduce_rows(a, columns):
    """Use Gauss-Jordan elimination on the first columns of a.

    Return the reduced matrix, the columns that have a leading 1, and the
    number that the determinant was divided by on the way.
    """
    a = [list(row) for row in a]
    leading = []
    factor = 1
    for column in range(columns):
        top = len(leading)
        # Find a row with a number other than zero in this column.
        pivot = next((row for row in range(top, len(a)) if a[row][column] != 0), None)
        if pivot is None:
            continue
        if pivot != top:
            a[top], a[pivot] = a[pivot], a[top]
            factor = -factor
        factor *= a[top][column]
        a[top] = [x / a[top][column] for x in a[top]]
        # Make the rest of the column zero.
        for row in range(len(a)):
            if row != top:
                times = a[row][column]
                a[row] = [x - times * y for x, y in zip(a[row], a[top])]
        leading.append(column)
        if len(leading) == len(a):
            break
    return a, leading, factor


def check_square(a):
    """Raise ValueError if a does not have as many rows as columns."""
    if len(a) != len(a[0]):
        raise ValueError("The matrix must be square")


def determinant(a):
    """Return the determinant of a square matrix."""
    check_square(a)
    _, leading, factor = reduce_rows(a, len(a))
    return factor if len(leading) == len(a) else 0


def inverse(a):
    """Return the inverse: put the identity next to a, then reduce a to the identity."""
    check_square(a)
    size = len(a)
    wide = [list(row) + extra for row, extra in zip(a, identity(size))]
    reduced, leading, _ = reduce_rows(wide, size)
    if len(leading) < size:
        raise ValueError("This matrix has no inverse, because its determinant is 0")
    return [row[size:] for row in reduced]


def rank(a):
    """Return the number of independent rows."""
    return len(reduce_rows(a, len(a[0]))[1])

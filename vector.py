"""Vector mode: operations on vectors with 2 or 3 components.

A vector is a list of numbers. The numbers are fractions, so sums and
products are exact. Lengths and angles need square roots, so they are floats.
"""
import math


def add(a, b):
    """Return a + b."""
    return [x + y for x, y in zip(a, b)]


def subtract(a, b):
    """Return a - b."""
    return [x - y for x, y in zip(a, b)]


def dot(a, b):
    """Return the dot product of a and b, which is a number."""
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    """Return the cross product: a vector at right angles to a and b."""
    if len(a) != 3 or len(b) != 3:
        raise ValueError("The cross product needs vectors with 3 components")
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]


def magnitude(a):
    """Return the length of a."""
    return math.hypot(*(float(x) for x in a))


def unit(a):
    """Return the vector of length 1 in the direction of a."""
    length = magnitude(a)
    if length == 0:
        raise ValueError("The zero vector has no direction")
    return [float(x) / length for x in a]


def angle(a, b):
    """Return the angle between a and b in radians."""
    # Rounding errors can give 1.0000000000000002, which acos does not accept.
    cosine = math.fsum(x * y for x, y in zip(unit(a), unit(b)))
    return math.acos(max(-1.0, min(1.0, cosine)))

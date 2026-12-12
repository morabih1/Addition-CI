"""Back end of the calculator website. Uses only the standard library.

It sends the front end (the files in static/) to the browser, and answers the
calculator API. The front end sends JSON to one address for each mode, such as

    POST /api/calculate with {"expression": "sin 30", "angle": "deg"}

and receives JSON, such as {"result": "0.5"}, or {"error": "..."} with status 400.

Run this file, then open http://127.0.0.1:8000 in a browser:

    python web.py
"""
import json
import math
import re
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server

import equations
import matrix
import vector
from calculator import (
    Calculator,
    evaluate_expression,
    format_exact,
    format_number,
    function_table,
    graph_points,
    read_number,
)

MAX_EXPRESSION_LENGTH = 100
MAX_BODY_BYTES = 4000
MAX_X = 1_000_000
MAX_MATRIX_SIZE = 4

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".webmanifest": "application/manifest+json",
    ".png": "image/png",
}
# Only the files in static/ can be downloaded from the website.
STATIC = Path(__file__).parent / "static"
FRONT_END = {f"/{file.name}": file for file in STATIC.iterdir() if file.suffix in CONTENT_TYPES}
FRONT_END["/"] = STATIC / "index.html"


# Reading the request. Each function checks one part of the JSON.

def read_json(environ):
    """Read the JSON object that the front end sent."""
    length = environ.get("CONTENT_LENGTH") or ""
    if not length.isdecimal() or int(length) > MAX_BODY_BYTES:
        raise ValueError("Expression is too long")
    try:
        data = json.loads(environ["wsgi.input"].read(int(length)))
    except (ValueError, RecursionError):
        raise ValueError("Invalid request") from None
    if not isinstance(data, dict):
        raise ValueError("Invalid request")
    return data


def read_expression(data, name="expression"):
    """Return an expression the user typed."""
    expression = data.get(name)
    if not isinstance(expression, str):
        raise ValueError("Invalid request")
    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression is too long")
    return expression


def read_calculator(data):
    """Return a calculator that uses the angle unit of the request."""
    angle = data.get("angle", "deg")
    if angle not in ("deg", "rad"):
        raise ValueError("Invalid request")
    return Calculator(angle)


def read_x(data, name):
    """Return a value of x, such as the start of a graph."""
    number = data.get(name)
    if type(number) not in (int, float) or not math.isfinite(number):
        raise ValueError("Invalid request")
    if abs(number) > MAX_X:
        raise ValueError("The range of x is too large")
    return number


def read_matrix(data, name):
    """Return a matrix. Each box can hold an expression, such as 1/2."""
    rows = data.get(name)
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_MATRIX_SIZE:
        raise ValueError("Invalid request")
    for row in rows:
        if not isinstance(row, list) or not 1 <= len(row) <= MAX_MATRIX_SIZE + 1 or len(row) != len(rows[0]):
            raise ValueError("Invalid request")
        if not all(isinstance(text, str) for text in row):
            raise ValueError("Invalid request")
    result = []
    for r, row in enumerate(rows, start=1):
        result.append([])
        for c, text in enumerate(row, start=1):
            try:
                result[-1].append(read_number(text))
            except ValueError as error:
                raise ValueError(f"{name.upper()}, row {r}, column {c}: {error}") from None
    return result


def read_vector(data, name):
    """Return a vector of 2 or 3 numbers, sent as a matrix with one row."""
    rows = read_matrix(data, name)
    if len(rows) != 1 or len(rows[0]) not in (2, 3):
        raise ValueError("Invalid request")
    return rows[0]


# The API: one function for each mode of the calculator.

def api_calculate(data):
    """Calculate one expression."""
    result = evaluate_expression(read_expression(data), read_calculator(data))
    return {"result": format_number(result)}


def api_base_n(data):
    """Convert an integer without passing it through floating-point arithmetic."""
    base = data.get("base")
    digits = {"2": "01", "10": "0-9", "16": "0-9a-fA-F"}
    if not isinstance(base, str) or base not in digits:
        raise ValueError("Choose binary, decimal or hexadecimal")
    value = read_expression(data, "value").strip()
    if not re.fullmatch(rf"[+-]?[{digits[base]}]+", value):
        raise ValueError(f"Enter a base-{base} integer without a prefix")
    number = int(value, int(base))
    return {"binary": format(number, "b"), "decimal": str(number), "hex": format(number, "X")}


def api_graph(data):
    """Return the points of a graph."""
    start, end = read_x(data, "start"), read_x(data, "end")
    if end - start < 0.001:
        raise ValueError("The range of x must start before it ends")
    return {"points": graph_points(read_expression(data), start, end, read_calculator(data))}


def api_table(data):
    """Return the rows of a table for f(x), and for g(x) if there is one."""
    functions = [read_expression(data, "f")]
    if read_expression(data, "g").strip():
        functions.append(read_expression(data, "g"))
    start, end, step = (read_x(data, name) for name in ("start", "end", "step"))
    rows = function_table(functions, start, end, step, read_calculator(data))
    return {"rows": [[None if value is None else format_number(value) for value in row] for row in rows]}


def api_matrix(data):
    """Do one matrix operation. The result is a matrix or a number."""
    two_matrices = {"add": matrix.add, "subtract": matrix.subtract, "multiply": matrix.multiply}
    one_matrix = {
        "transpose": matrix.transpose,
        "inverse": matrix.inverse,
        "determinant": matrix.determinant,
        "rank": matrix.rank,
    }
    explained = {"inverse", "determinant", "rank"}
    steps = []
    operation = str(data.get("operation"))
    if operation in two_matrices:
        result = two_matrices[operation](read_matrix(data, "a"), read_matrix(data, "b"))
    elif operation in one_matrix:
        a = read_matrix(data, "a")
        result = one_matrix[operation](a, steps) if operation in explained else one_matrix[operation](a)
    else:
        raise ValueError("Invalid request")
    if isinstance(result, list):
        return {"matrix": [[format_exact(number) for number in row] for row in result], "steps": steps}
    return {"number": format_exact(result), "steps": steps}


def api_vector(data):
    """Do one vector operation. The result is a vector, a number or an angle."""
    a, b = read_vector(data, "a"), read_vector(data, "b")
    if len(a) != len(b):
        raise ValueError("Invalid request")
    operations = {
        "add": lambda: vector.add(a, b),
        "subtract": lambda: vector.subtract(a, b),
        "dot": lambda: vector.dot(a, b),
        "cross": lambda: vector.cross(a, b),
        "magnitude": lambda: vector.magnitude(a),
        "unit": lambda: vector.unit(a),
        "angle": lambda: vector.angle(a, b),
    }
    operation = str(data.get("operation"))
    if operation not in operations:
        raise ValueError("Invalid request")
    try:
        result = operations[operation]()
    except OverflowError:
        raise ValueError("Number is too large") from None
    if operation == "angle":
        return {"degrees": format_number(math.degrees(result)), "radians": format_number(result)}
    if isinstance(result, list):
        return {"vector": [format_exact(number) for number in result]}
    return {"number": format_exact(result)}


def api_equation(data):
    """Solve a quadratic or cubic equation, or a system of linear equations."""
    rows = read_matrix(data, "a")
    steps = []
    try:
        if data.get("type") == "system":
            names = ["x", "y", "z", "t"]
            solutions = [format_exact(number) for number in equations.solve_system(rows, steps)]
        elif data.get("type") == "polynomial" and len(rows) == 1 and len(rows[0]) in (3, 4):
            names = ["x\u2081", "x\u2082", "x\u2083"]
            solve = equations.solve_quadratic if len(rows[0]) == 3 else equations.solve_cubic
            solutions = [equations.format_solution(number) for number in solve(*rows[0], steps)]
        else:
            raise ValueError("Invalid request")
    except OverflowError:
        raise ValueError("Number is too large") from None
    return {"solutions": list(zip(names, solutions)), "steps": steps}


API = {
    "/api/calculate": api_calculate,
    "/api/base-n": api_base_n,
    "/api/graph": api_graph,
    "/api/table": api_table,
    "/api/matrix": api_matrix,
    "/api/vector": api_vector,
    "/api/equation": api_equation,
}


def application(environ, start_response):
    """Answer one request from the browser.

    This is a WSGI function: the standard way for any Python web server, on this
    computer or on PythonAnywhere, to call a Python website (issue #9).
    """
    method = environ["REQUEST_METHOD"]
    path = environ.get("PATH_INFO") or "/"
    status = "200 OK"
    content_type = "application/json"

    if method == "GET" and path in FRONT_END:
        content_type = CONTENT_TYPES[FRONT_END[path].suffix]
        content = FRONT_END[path].read_bytes()
    else:
        if method == "POST" and path in API:
            try:
                answer = API[path](read_json(environ))
            except ValueError as error:
                status, answer = "400 Bad Request", {"error": str(error)}
        else:
            status, answer = "404 Not Found", {"error": "Page not found"}
        content = json.dumps(answer).encode("utf-8")

    start_response(status, [
        ("Content-Type", content_type),
        ("Content-Length", str(len(content))),
        ("Cache-Control", "no-cache"),
    ])
    return [content]


class ThreadingServer(ThreadingMixIn, WSGIServer):
    """A local web server that can answer several browsers at once."""

    daemon_threads = True


def main():
    """Start the web server on this computer."""
    print("Calculator page: http://127.0.0.1:8000 (Ctrl+C to stop)", flush=True)
    make_server("127.0.0.1", 8000, application, ThreadingServer).serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!")

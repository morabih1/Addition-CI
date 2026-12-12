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
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server

from calculator import Calculator, evaluate_expression, format_number, function_table, graph_points

MAX_EXPRESSION_LENGTH = 100
MAX_BODY_BYTES = 4000
MAX_X = 1_000_000

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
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
        raise ValueError("Invalid request")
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


# The API: one function for each mode of the calculator.

def api_calculate(data):
    """Calculate one expression."""
    result = evaluate_expression(read_expression(data), read_calculator(data))
    return {"result": format_number(result)}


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


API = {
    "/api/calculate": api_calculate,
    "/api/graph": api_graph,
    "/api/table": api_table,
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

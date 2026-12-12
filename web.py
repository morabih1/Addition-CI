"""Back end of the calculator website. Uses only the standard library.

It sends the front end (static/index.html, style.css and app.js) to the browser,
and answers the calculator API that app.js calls:

    POST /api/calculate with {"expression": "sin 30", "angle": "deg"}
    returns {"result": "0.5"}. The angle is "deg" (the default) or "rad".

    POST /api/graph with {"expression": "x ^ 2", "start": -10, "end": 10}
    returns {"points": [[-10, 100], ...]}, with null where there is no value.

Run this file, then open http://127.0.0.1:8000 in a browser:

    python web.py
"""
import json
import math
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server

from calculator import Calculator, evaluate_expression, format_number, graph_points

MAX_EXPRESSION_LENGTH = 100
MAX_BODY_BYTES = 2000
MAX_GRAPH_X = 1_000_000

STATIC = Path(__file__).parent / "static"
# Only these files can be downloaded from the website.
FRONT_END = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/graph.js": ("graph.js", "text/javascript; charset=utf-8"),
}


def read_request(environ):
    """Read the JSON that app.js sent. Check the expression and the angle unit."""
    length = environ.get("CONTENT_LENGTH") or ""
    if not length.isdecimal() or int(length) > MAX_BODY_BYTES:
        raise ValueError("Expression is too long")
    try:
        data = json.loads(environ["wsgi.input"].read(int(length)))
    except (ValueError, RecursionError):
        raise ValueError("Invalid request")
    if not isinstance(data, dict) or not isinstance(data.get("expression"), str):
        raise ValueError("Invalid request")
    data.setdefault("angle", "deg")
    if data["angle"] not in ("deg", "rad"):
        raise ValueError("Invalid request")
    if len(data["expression"]) > MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression is too long")
    return data


def read_range(data):
    """Return the first and last x of a graph."""
    start, end = data.get("start"), data.get("end")
    for number in (start, end):
        if type(number) not in (int, float) or not math.isfinite(number):
            raise ValueError("Invalid request")
    if abs(start) > MAX_GRAPH_X or abs(end) > MAX_GRAPH_X:
        raise ValueError("The range of x is too large")
    if end - start < 0.001:
        raise ValueError("The range of x must start before it ends")
    return start, end


def application(environ, start_response):
    """Answer one request from the browser.

    This is a WSGI function: the standard way for any Python web server, on this
    computer or on PythonAnywhere, to call a Python website (issue #9).
    """

    def send(status, content, content_type):
        """Send a file or an answer to the browser."""
        start_response(status, [
            ("Content-Type", content_type),
            ("Content-Length", str(len(content))),
            ("Cache-Control", "no-cache"),
        ])
        return [content]

    def send_json(status, data):
        """Send an answer of the API."""
        return send(status, json.dumps(data).encode("utf-8"), "application/json")

    method = environ["REQUEST_METHOD"]
    path = environ.get("PATH_INFO") or "/"

    if method == "GET" and path in FRONT_END:
        name, content_type = FRONT_END[path]
        return send("200 OK", (STATIC / name).read_bytes(), content_type)

    if method == "POST" and path == "/api/calculate":
        try:
            data = read_request(environ)
            result = evaluate_expression(data["expression"], Calculator(data["angle"]))
        except ValueError as error:
            return send_json("400 Bad Request", {"error": str(error)})
        return send_json("200 OK", {"result": format_number(result)})

    if method == "POST" and path == "/api/graph":
        try:
            data = read_request(environ)
            start, end = read_range(data)
            points = graph_points(data["expression"], start, end, Calculator(data["angle"]))
        except ValueError as error:
            return send_json("400 Bad Request", {"error": str(error)})
        return send_json("200 OK", {"points": points})

    return send_json("404 Not Found", {"error": "Page not found"})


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

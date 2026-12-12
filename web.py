"""Back end of the calculator website. Uses only the standard library.

It sends the front end (static/index.html, style.css and app.js) to the browser,
and answers the calculator API that app.js calls:

    POST /api/calculate with {"expression": "sin 30", "angle": "deg"}
    returns {"result": "0.5"}. The angle is "deg" (the default) or "rad".

Run this file, then open http://127.0.0.1:8000 in a browser:

    python web.py
"""
import json
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server

from calculator import Calculator, evaluate_expression, format_number

MAX_EXPRESSION_LENGTH = 100
MAX_BODY_BYTES = 2000

STATIC = Path(__file__).parent / "static"
# Only these files can be downloaded from the website.
FRONT_END = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}


def read_request(environ):
    """Read the expression and the angle unit from the JSON that app.js sent."""
    length = environ.get("CONTENT_LENGTH") or ""
    if not length.isdecimal() or int(length) > MAX_BODY_BYTES:
        raise ValueError("Expression is too long")
    try:
        data = json.loads(environ["wsgi.input"].read(int(length)))
    except (ValueError, RecursionError):
        raise ValueError("Invalid request")
    if not isinstance(data, dict) or not isinstance(data.get("expression"), str):
        raise ValueError("Invalid request")
    angle = data.get("angle", "deg")
    if angle not in ("deg", "rad"):
        raise ValueError("Invalid request")
    if len(data["expression"]) > MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression is too long")
    return data["expression"], angle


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
            expression, angle = read_request(environ)
            result = evaluate_expression(expression, Calculator(angle))
        except ValueError as error:
            return send_json("400 Bad Request", {"error": str(error)})
        return send_json("200 OK", {"result": format_number(result)})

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

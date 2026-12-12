"""Web page for the calculator (issue #8). Uses only the standard library.

Run this file, then open http://127.0.0.1:8000 in a browser:

    python web.py
"""
from html import escape
from http.cookies import CookieError, SimpleCookie
from pathlib import Path
from socketserver import ThreadingMixIn
from string import Template
from urllib.parse import parse_qs, quote, unquote
from wsgiref.simple_server import WSGIServer, make_server

from calculator import Calculator, evaluate_expression, format_number

MAX_EXPRESSION_LENGTH = 50
MAX_HISTORY = 10
MAX_FORM_BYTES = 2000

PAGE = Template((Path(__file__).parent / "page.html").read_text(encoding="utf-8"))


def calculate(expression, calc):
    """Evaluate one expression, after checking that it is not too long."""
    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression is too long")
    return evaluate_expression(expression, calc)


def load_history(cookie_header):
    """Rebuild a visitor's history by recalculating the expressions in their cookie."""
    calc = Calculator()
    try:
        cookie = SimpleCookie(cookie_header)
    except CookieError:
        return calc
    if "history" in cookie:
        for expression in unquote(cookie["history"].value).split("\n")[-MAX_HISTORY:]:
            try:
                calculate(expression, calc)
            except ValueError:
                pass  # the cookie was edited by hand, so skip the bad line
    return calc


def history_cookie(history):
    """Return the cookie that stores the visitor's latest expressions."""
    text = "\n".join(expression for expression, _ in history[-MAX_HISTORY:])
    return f"history={quote(text, safe='')}; Path=/; HttpOnly; SameSite=Lax"


def render_page(history, expression="", message=""):
    """Fill in page.html. escape() stops typed text from being read as HTML."""
    items = "".join(
        f"<li>{escape(text)} = {format_number(result)}</li>"
        for text, result in history[-MAX_HISTORY:]
    )
    return PAGE.substitute(
        expression=escape(expression),
        message=message,
        history=items or "<li>No calculations yet.</li>",
    )


def application(environ, start_response):
    """Answer one request from the browser.

    This is a WSGI function: the standard way for any Python web server, on this
    computer or on PythonAnywhere, to call a Python web page (issue #9).
    """

    def send(status, page, cookie=None):
        """Send the HTML, and the history cookie if there is one."""
        content = page.encode("utf-8")
        headers = [
            ("Content-Type", "text/html; charset=utf-8"),
            ("Content-Length", str(len(content))),
        ]
        if cookie is not None:
            headers.append(("Set-Cookie", cookie))
        start_response(status, headers)
        return [content]

    method = environ["REQUEST_METHOD"]
    path = environ.get("PATH_INFO") or "/"
    calc = load_history(environ.get("HTTP_COOKIE", ""))

    if method == "GET" and path == "/":
        return send("200 OK", render_page(calc.history))

    if method == "POST" and path == "/clear":
        return send("200 OK", render_page([]), history_cookie([]))

    if method == "POST" and path == "/":
        length = environ.get("CONTENT_LENGTH") or ""
        if not length.isdecimal() or int(length) > MAX_FORM_BYTES:
            return send("400 Bad Request", "Bad request")
        body = environ["wsgi.input"].read(int(length)).decode("utf-8", errors="replace")
        expression = parse_qs(body).get("expression", [""])[0].strip()
        try:
            answer = format_number(calculate(expression, calc))
            message = f'<p class="result">{escape(expression)} = <strong>{answer}</strong></p>'
        except ValueError as error:
            message = f'<p class="error">Error: {escape(str(error))}</p>'
        page = render_page(calc.history, expression, message)
        return send("200 OK", page, history_cookie(calc.history))

    return send("404 Not Found", "Page not found")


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

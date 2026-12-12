"""Web page for the calculator (issue #8). Uses only the standard library.

Run this file, then open http://127.0.0.1:8000 in a browser:

    python web.py
"""
import os
from html import escape
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, quote, unquote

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


class CalculatorPage(BaseHTTPRequestHandler):
    """Answers the browser's requests."""

    timeout = 10  # seconds to wait for a slow browser

    def do_GET(self):
        """Show the page."""
        if self.path != "/":
            self.send_error(404)
            return
        calc = load_history(self.headers.get("Cookie", ""))
        self.send_page(render_page(calc.history))

    def do_POST(self):
        """Calculate the expression from the form, or clear the history."""
        length = self.headers.get("Content-Length", "")
        if not length.isdecimal() or int(length) > MAX_FORM_BYTES:
            self.send_error(400)
            return
        body = self.rfile.read(int(length)).decode("utf-8", errors="replace")

        if self.path == "/clear":
            self.send_page(render_page([]), history_cookie([]))
            return
        if self.path != "/":
            self.send_error(404)
            return

        calc = load_history(self.headers.get("Cookie", ""))
        expression = parse_qs(body).get("expression", [""])[0].strip()
        try:
            answer = format_number(calculate(expression, calc))
            message = f'<p class="result">{escape(expression)} = <strong>{answer}</strong></p>'
        except ValueError as error:
            message = f'<p class="error">Error: {escape(str(error))}</p>'
        self.send_page(render_page(calc.history, expression, message), history_cookie(calc.history))

    def send_page(self, page, cookie=None):
        """Send the HTML, and the history cookie if there is one."""
        content = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(content)


def main():
    """Start the web server. A hosting service sets HOST and PORT itself."""
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    print(f"Calculator page: http://{host}:{port} (Ctrl+C to stop)", flush=True)
    ThreadingHTTPServer((host, port), CalculatorPage).serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!")

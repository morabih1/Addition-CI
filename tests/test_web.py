"""Tests for the calculator web page (issue #8).

A real server runs on a free port, and each test visits it like a browser would.
"""
import threading
import unittest
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener
from wsgiref.simple_server import WSGIRequestHandler, make_server

from web import MAX_HISTORY, ThreadingServer, application


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        """Do not print every request while the tests run."""


class Visitor:
    """A small fake browser that remembers its own cookies."""

    def __init__(self, address):
        self.address = address
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))

    def get(self, path="/"):
        with self.opener.open(self.address + path, timeout=5) as response:
            return response.read().decode("utf-8")

    def post(self, path="/", **form):
        data = urlencode(form).encode("utf-8")
        with self.opener.open(self.address + path, data=data, timeout=5) as response:
            return response.read().decode("utf-8")


class TestWebPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server("127.0.0.1", 0, application, ThreadingServer, QuietHandler)
        cls.address = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.visitor = Visitor(self.address)

    def calculate(self, expression):
        """Send the form and return the page as text."""
        return self.visitor.post(expression=expression)

    def test_page_opens(self):
        page = self.visitor.get()
        self.assertIn("Simple Calculator", page)
        self.assertIn("No calculations yet.", page)

    def test_unknown_page_is_not_found(self):
        with self.assertRaises(HTTPError) as caught:
            self.visitor.get("/missing")
        self.assertEqual(caught.exception.code, 404)
        caught.exception.close()

    def test_too_large_form_is_refused(self):
        with self.assertRaises(HTTPError) as caught:
            self.calculate("1" * 3000)
        self.assertEqual(caught.exception.code, 400)
        caught.exception.close()

    def test_every_operation(self):
        cases = {
            "2 + 3": "5",
            "5 - 8": "-3",
            "6 * 7": "42",
            "10 / 4": "2.5",
            "10 % 3": "1",
            "2 ^ 3": "8",
            "sqrt 9": "3",
        }
        for expression, answer in cases.items():
            with self.subTest(expression=expression):
                self.assertIn(f"{expression} = <strong>{answer}</strong>", self.calculate(expression))

    def test_errors_are_shown(self):
        cases = {
            "4 / 0": "Cannot divide by zero",
            "sqrt -1": "Cannot calculate square root of a negative number",
            "hello": "Invalid expression",
            "": "Invalid expression",
            "1" * 60 + " + 1": "Expression is too long",
        }
        for expression, message in cases.items():
            with self.subTest(expression=expression):
                self.assertIn(f"Error: {message}", self.calculate(expression))

    def test_history_is_kept_without_failed_expressions(self):
        self.calculate("2 + 3")
        self.calculate("4 / 0")
        page = self.visitor.get()
        self.assertIn("<li>2 + 3 = 5</li>", page)
        self.assertNotIn("4 / 0", page)

    def test_history_keeps_only_the_latest(self):
        for number in range(MAX_HISTORY + 1):
            self.calculate(f"{number} + 100")
        page = self.visitor.get()
        self.assertEqual(page.count("<li>"), MAX_HISTORY)
        self.assertNotIn("<li>0 + 100 = 100</li>", page)

    def test_clear_history(self):
        self.calculate("2 + 3")
        page = self.visitor.post("/clear")
        self.assertNotIn("2 + 3 = 5", page)
        self.assertNotIn("2 + 3 = 5", self.visitor.get())

    def test_visitors_do_not_share_history(self):
        self.calculate("2 + 3")
        other_page = Visitor(self.address).get()
        self.assertNotIn("2 + 3 = 5", other_page)

    def test_html_in_input_is_escaped(self):
        self.assertNotIn("<script>", self.calculate("<script>alert(1)</script>"))


if __name__ == "__main__":
    unittest.main()

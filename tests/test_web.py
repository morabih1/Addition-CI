"""Tests for the calculator website: the front end files and the API.

A real server runs on a free port, and each test visits it like a browser would.
"""
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from wsgiref.simple_server import WSGIRequestHandler, make_server

from web import ThreadingServer, application


class QuietHandler(WSGIRequestHandler):
    def log_message(self, *args):
        """Do not print every request while the tests run."""


class TestWebsite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server("127.0.0.1", 0, application, ThreadingServer, QuietHandler)
        cls.address = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def send(self, method, path, body=None):
        """Send one request. Return the status, the content type and the text."""
        request = Request(self.address + path, data=body, method=method)
        try:
            response = urlopen(request, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.headers["Content-Type"], response.read().decode("utf-8")

    def calculate(self, expression):
        """Ask the API to calculate. Return the status and the answer."""
        body = json.dumps({"expression": expression}).encode("utf-8")
        status, _, text = self.send("POST", "/api/calculate", body)
        return status, json.loads(text)

    def test_front_end_files(self):
        files = {
            "/": ("text/html", "Scientific Calculator"),
            "/style.css": ("text/css", ".calculator"),
            "/app.js": ("text/javascript", "/api/calculate"),
            "/modes.js": ("text/javascript", "callApi"),
            "/graph.js": ("text/javascript", "/api/graph"),
            "/table.js": ("text/javascript", "/api/table"),
        }
        for path, (content_type, text) in files.items():
            with self.subTest(path=path):
                status, sent_type, content = self.send("GET", path)
                self.assertEqual(status, 200)
                self.assertIn(content_type, sent_type)
                self.assertIn(text, content)

    def test_other_files_cannot_be_downloaded(self):
        for path in ("/missing", "/web.py", "/static/../web.py", "/%2e%2e/web.py"):
            with self.subTest(path=path):
                self.assertEqual(self.send("GET", path)[0], 404)

    def test_every_operation(self):
        cases = {
            "2 + 3": "5",
            "5 - 8": "-3",
            "6 * 7": "42",
            "10 / 4": "2.5",
            "10 % 3": "1",
            "2 ^ 3": "8",
            "sqrt 9": "3",
            "2 * 3 / 2 + 5 - 1": "7",
            "2 * (3 + 4)": "14",
        }
        for expression, result in cases.items():
            with self.subTest(expression=expression):
                status, answer = self.calculate(expression)
                self.assertEqual((status, answer), (200, {"result": result}))

    def test_angle_unit(self):
        for angle, result in (("deg", "1"), ("rad", "0.89399666360056")):
            with self.subTest(angle=angle):
                body = json.dumps({"expression": "sin 90", "angle": angle}).encode("utf-8")
                _, _, text = self.send("POST", "/api/calculate", body)
                self.assertEqual(json.loads(text), {"result": result})

    def test_errors(self):
        cases = {
            "4 / 0": "Cannot divide by zero",
            "sqrt -1": "Cannot calculate square root of a negative number",
            "hello": "Invalid expression. Example: 2 + 3",
            "": "Invalid expression. Example: 2 + 3",
            "1" * 120 + " + 1": "Expression is too long",
            "1" * 5000: "Expression is too long",
        }
        for expression, message in cases.items():
            with self.subTest(expression=expression[:20]):
                self.assertEqual(self.calculate(expression), (400, {"error": message}))

    def ask(self, mode, **request):
        """Send a request to one mode of the API. Return the status and the answer."""
        status, _, text = self.send("POST", f"/api/{mode}", json.dumps(request).encode("utf-8"))
        return status, json.loads(text)

    def test_graph(self):
        status, answer = self.ask("graph", expression="x ^ 2", start=-10, end=10)
        self.assertEqual(status, 200)
        self.assertEqual(answer["points"][0], [-10, 100])
        self.assertEqual(answer["points"][-1], [10, 100])

    def test_graph_errors(self):
        wrong_range = "The range of x must start before it ends"
        cases = [
            ("x +", -1, 1, "Invalid expression. Example: sin(x)"),
            ("x", 5, 5, wrong_range),
            ("x", 5, 1, wrong_range),
            ("x", 0, 10 ** 9, "The range of x is too large"),
            ("x", "a", 1, "Invalid request"),
            ("x", None, 1, "Invalid request"),
            ("x", float("nan"), 1, "Invalid request"),
        ]
        for expression, start, end, message in cases:
            with self.subTest(expression=expression, start=start, end=end):
                answer = self.ask("graph", expression=expression, start=start, end=end)
                self.assertEqual(answer, (400, {"error": message}))

    def test_table(self):
        answer = self.ask("table", f="1 / x", g="", start=0, end=1, step=0.5)
        self.assertEqual(answer, (200, {"rows": [["0", None], ["0.5", "2"], ["1", "1"]]}))
        _, answer = self.ask("table", f="x", g="x ^ 2", start=3, end=3, step=1)
        self.assertEqual(answer, {"rows": [["3", "3", "9"]]})

    def test_table_errors(self):
        status, answer = self.ask("table", f="x", g="", start=0, end=1, step=0)
        self.assertEqual((status, answer), (400, {"error": "The step must be above zero"}))

    def test_wrong_requests_are_refused(self):
        for body in (b"not json", b"[]", b"{}", b'{"expression": 5}', b"\xff",
                     b'{"expression": "1", "angle": "x"}', b'{"expression": "1", "angle": []}'):
            with self.subTest(body=body):
                status, _, text = self.send("POST", "/api/calculate", body)
                self.assertEqual((status, json.loads(text)), (400, {"error": "Invalid request"}))


if __name__ == "__main__":
    unittest.main()

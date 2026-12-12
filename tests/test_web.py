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
            "/sw.js": ("text/javascript", "caches"),
            "/base-n.js": ("text/javascript", "/api/base-n"),
            "/graph.js": ("text/javascript", "/api/graph"),
            "/table.js": ("text/javascript", "/api/table"),
            "/matrix.js": ("text/javascript", "/api/matrix"),
            "/vector.js": ("text/javascript", "/api/vector"),
            "/equation.js": ("text/javascript", "/api/equation"),
        }
        for path, (content_type, text) in files.items():
            with self.subTest(path=path):
                status, sent_type, content = self.send("GET", path)
                self.assertEqual(status, 200)
                self.assertIn(content_type, sent_type)
                self.assertIn(text, content)

    def test_the_website_can_be_installed(self):
        status, content_type, text = self.send("GET", "/manifest.webmanifest")
        self.assertEqual((status, content_type), (200, "application/manifest+json"))
        manifest = json.loads(text)
        self.assertEqual(manifest["display"], "standalone")
        for icon in manifest["icons"]:
            with self.subTest(icon=icon["src"]):
                with urlopen(self.address + icon["src"], timeout=5) as response:
                    self.assertEqual(response.headers["Content-Type"], "image/png")
                    self.assertTrue(response.read().startswith(b"\x89PNG"))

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

    def test_base_n(self):
        for base, value in (("2", "11111111"), ("10", " +0255 "), ("16", "fF")):
            with self.subTest(base=base):
                self.assertEqual(self.ask("base-n", base=base, value=value),
                                 (200, {"binary": "11111111", "decimal": "255", "hex": "FF"}))

    def test_base_n_sign_and_precision(self):
        self.assertEqual(self.ask("base-n", base="16", value="-A")[1]["binary"], "-1010")
        self.assertEqual(self.ask("base-n", base="2", value="-0")[1]["hex"], "0")
        self.assertEqual(self.ask("base-n", base="16", value="20000000000001")[1]["decimal"], "9007199254740993")

    def test_base_n_invalid(self):
        for base, value in (("2", "102"), ("10", "1.5"), ("16", "0xFF"), ("8", "7"), ("2", ""),
                            ("10", "1_2"), ("10", "9" * 101), ("16", None), ([], "1")):
            with self.subTest(base=base, value=value):
                status, answer = self.ask("base-n", base=base, value=value)
                self.assertEqual(status, 400)
                self.assertIn("error", answer)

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

    def test_matrix(self):
        a, b = [["1", "2"], ["3", "4"]], [["1/2", ""], ["0", "1"]]
        cases = {
            "multiply": {"matrix": [["0.5", "2"], ["1.5", "4"]]},
            "inverse": {"matrix": [["-2", "1"], ["1.5", "-0.5"]]},
            "determinant": {"number": "-2"},
            "rank": {"number": "2"},
        }
        for operation, expected in cases.items():
            with self.subTest(operation=operation):
                status, answer = self.ask("matrix", operation=operation, a=a, b=b)
                steps = answer.pop("steps")
                self.assertEqual((status, answer), (200, expected))
                self.assertEqual(bool(steps), operation != "multiply")

    def test_matrix_errors(self):
        cases = [
            ("determinant", [["1", "x"], ["3", "4"]], "A, row 1, column 2: Invalid expression. Example: 2 + 3"),
            ("determinant", [["1", "2"]], "The matrix must be square"),
            ("determinant", [["10 ^ 300", "0"], ["0", "10 ^ 300"]], "Number is too large"),
            ("determinant", [["1", "2"], ["3"]], "Invalid request"),
            ("determinant", [[1]], "Invalid request"),
            ("determinant", [], "Invalid request"),
            ("determinant", [["1"]] * 5, "Invalid request"),
            ("explode", [["1"]], "Invalid request"),
            ([], [["1"]], "Invalid request"),
        ]
        for operation, a, message in cases:
            with self.subTest(operation=operation, a=a):
                self.assertEqual(self.ask("matrix", operation=operation, a=a), (400, {"error": message}))

    def test_vector(self):
        cases = {
            "add": {"vector": ["1", "1"]},
            "subtract": {"vector": ["1", "-1"]},
            "dot": {"number": "0"},
            "magnitude": {"number": "1"},
            "unit": {"vector": ["1", "0"]},
            "angle": {"degrees": "90", "radians": "1.5707963267949"},
        }
        for operation, expected in cases.items():
            with self.subTest(operation=operation):
                answer = self.ask("vector", operation=operation, a=[["1", "0"]], b=[["0", "1"]])
                self.assertEqual(answer, (200, expected))

    def test_vector_errors(self):
        cases = [
            ("cross", [["1", "2"]], [["1", "2"]], "The cross product needs vectors with 3 components"),
            ("unit", [["0", "0"]], [["1", "2"]], "The zero vector has no direction"),
            ("dot", [["1", "2"]], [["1", "2", "3"]], "Invalid request"),
            ("dot", [["1"]], [["1"]], "Invalid request"),
            ("jump", [["1", "2"]], [["1", "2"]], "Invalid request"),
        ]
        for operation, a, b, message in cases:
            with self.subTest(operation=operation, a=a, b=b):
                self.assertEqual(self.ask("vector", operation=operation, a=a, b=b), (400, {"error": message}))

    def ask_without_steps(self, **request):
        """Solve an equation, check that the steps were sent, and leave them out."""
        status, answer = self.ask("equation", **request)
        self.assertTrue(answer.pop("steps"))
        return status, answer

    def test_equation(self):
        answer = self.ask_without_steps(type="polynomial", a=[["1", "-5", "6"]])
        self.assertEqual(answer, (200, {"solutions": [["x\u2081", "2"], ["x\u2082", "3"]]}))
        answer = self.ask_without_steps(type="system", a=[["2", "1", "5"], ["1", "-1", "1"]])
        self.assertEqual(answer, (200, {"solutions": [["x", "2"], ["y", "1"]]}))

    def test_equation_errors(self):
        cases = [
            ("polynomial", [["0", "1", "2"]], "a must not be 0"),
            ("polynomial", [["1", "2"]], "Invalid request"),
            ("polynomial", [["1", "10 ^ 200", "1"]], "Number is too large"),
            ("system", [["1", "1", "2"], ["1", "1", "3"]], "These equations have no solution"),
            ("riddle", [["1", "2", "3"]], "Invalid request"),
        ]
        for kind, a, message in cases:
            with self.subTest(kind=kind, a=a):
                self.assertEqual(self.ask("equation", type=kind, a=a), (400, {"error": message}))

    def test_wrong_requests_are_refused(self):
        for body in (b"not json", b"[]", b"{}", b'{"expression": 5}', b"\xff",
                     b'{"expression": "1", "angle": "x"}', b'{"expression": "1", "angle": []}'):
            with self.subTest(body=body):
                status, _, text = self.send("POST", "/api/calculate", body)
                self.assertEqual((status, json.loads(text)), (400, {"error": "Invalid request"}))


if __name__ == "__main__":
    unittest.main()

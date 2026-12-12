# Technical documentation

This document explains how the calculator is built. The [SRS](SRS.md) says what it must do, and the [UML diagrams](uml/) show its structure.

## Architecture

```text
Command line                     Website
python calculator.py             static/  (HTML, CSS, JavaScript in the browser)
      |                              |  JSON over HTTP
      |                          web.py   (one API function for each mode)
      |                              |
      +-------------+----------------+-----------+-------------+
                    |                |           |             |
              calculator.py      matrix.py   vector.py   equations.py
```

| File | What it does |
| --- | --- |
| `calculator.py` | `Calculator` has one method for each operation. `ExpressionParser` calculates an expression in the right order. The file also has the functions for graphs, tables and the command line. |
| `matrix.py` | Matrix operations |
| `vector.py` | Vector operations |
| `equations.py` | Quadratic and cubic equations, and systems of linear equations |
| `web.py` | The back end: sends the front end files and answers the API |
| `static/` | The front end: `index.html` (structure), `style.css` (design), and one JavaScript file for each mode |

All the mathematics is in Python, so the command line and the website give the same results. JavaScript only adds to the memory (M+ and M-), draws and shows.

The project uses only the Python standard library, so nothing has to be installed to run it.

## How an expression is calculated

Example: `2 * sin(30) + 5!`

1. `split_tokens()` cuts the text into pieces: `2`, `*`, `sin`, `(`, `30`, `)`, `+`, `5`, `!`. Anything it does not know is an error.
2. `ExpressionParser` reads the pieces from left to right. It has one method for each level of priority, and each method asks the next one for the stronger level first:

   `add_subtract` -> `multiply_divide` -> `power` -> `operand` -> `factorials` -> `value`

3. When a method has its two numbers, it calls the method of `Calculator`, such as `add` or `sine`. `apply()` checks the result: it must be a real number that is not too large.
4. `format_number()` prepares the result for the user.

This way of reading is called a *recursive descent parser*. It is used instead of Python's `eval()`, because `eval()` would run any code that a visitor types.

Two choices to know:

- A sign belongs to the value after it, so `-2 ^ 2` is `4`. `0 - 2 ^ 2` is `-4`.
- `^` goes from right to left, so `2 ^ 3 ^ 2` is `2 ^ 9`.

## Algorithms

| Feature | Method |
| --- | --- |
| Determinant, inverse, rank, linear systems | Gauss-Jordan elimination in `matrix.reduce_rows()` |
| Quadratic equations | The quadratic formula, in a form that does not lose digits when one solution is very small |
| Cubic equations | Halve a range around one solution until it is tiny, divide the cubic by it, then solve the quadratic that is left |
| Steps of a solution | The same functions that solve also explain: they add each step to a list called `steps`, so the steps always match the result |
| Graph | Calculate 601 points, then join them. The line is broken where there is no value. |

Computers store decimals with small errors. `0.1 + 0.2` is really `0.30000000000000004`. The calculator handles this in three ways:

- Matrices and linear systems use exact fractions (`Fraction`), so a determinant of 0 is exactly 0.
- `sin`, `cos` and `tan` are rounded to 15 and 14 places, so `sin 180` is 0.
- `format_number()` displays 14 digits.

## API

The front end sends a `POST` request with JSON. The answer is JSON with status 200, or `{"error": "..."}` with status 400.

| Address | Request | Answer |
| --- | --- | --- |
| `/api/calculate` | `{"expression": "sin 30", "angle": "deg"}` | `{"result": "0.5"}` |
| `/api/graph` | `{"expression": "x ^ 2", "start": -10, "end": 10, "angle": "deg"}` | `{"points": [[-10, 100], ...]}`, with `null` where there is no value |
| `/api/table` | `{"f": "x ^ 2", "g": "", "start": 0, "end": 2, "step": 1, "angle": "deg"}` | `{"rows": [["0", "0"], ["1", "1"], ["2", "4"]]}` |
| `/api/matrix` | `{"operation": "inverse", "a": [["1", "2"], ["3", "4"]]}` | `{"matrix": [["-2", "1"], ["1.5", "-0.5"]], "steps": [...]}` or `{"number": "-2", "steps": [...]}` |
| `/api/vector` | `{"operation": "dot", "a": [["1", "2"]], "b": [["3", "4"]]}` | `{"number": "11"}`, `{"vector": [...]}`, or `{"degrees": "...", "radians": "..."}` |
| `/api/equation` | `{"type": "polynomial", "a": [["1", "-5", "6"]]}` or `{"type": "system", "a": [...]}` | `{"solutions": [["x₁", "2"], ["x₂", "3"]], "steps": [...]}` |

Operations: `add`, `subtract`, `multiply`, `determinant`, `inverse`, `transpose`, `rank` for matrices (`determinant`, `inverse` and `rank` also send their steps), and `add`, `subtract`, `dot`, `cross`, `magnitude`, `unit`, `angle` for vectors.

`web.py` is a WSGI application: one function, `application(environ, start_response)`, that any Python web server can call.

Security: the server reads at most 4000 bytes, an expression has at most 100 characters, only the files in `static/` can be downloaded, and the front end shows text with `textContent`, so typed HTML does not run.

A step is `{"text": "Divide row 1 by 2.", "matrix": [...], "split": 2}`. `matrix` is sent only when there is one to show, and `split` is the column where the line is drawn.

## Front end

| File | What it does |
| --- | --- |
| `modes.js` | Shows the mode named in the address, such as `#matrix`, and holds what the modes share, such as `callApi()` |
| `app.js` | The keys, the keyboard, the memory, the history and the theme |
| `graph.js`, `table.js`, `matrix.js`, `vector.js`, `equation.js` | One file for each mode |
| `sw.js`, `manifest.webmanifest` | Make the website installable. `sw.js` uses the newest files when there is a connection, and its saved copy when there is none. |

The history is kept in the browser tab (`sessionStorage`), and the theme is kept in the browser (`localStorage`). The server stores nothing about visitors.

## Tests

```bash
python -m unittest discover -s tests -v
```

There is one test file for each operation or mode. `tests/test_web.py` starts a real server on a free port and calls the API like a browser.

To measure the coverage, install the tool and run:

```bash
python -m pip install coverage
coverage run -m unittest discover -s tests
coverage report
```

## CI/CD

`.github/workflows/ci.yml` runs on every push and pull request.

| Job | When | What it does |
| --- | --- | --- |
| `test` | always | Runs the tests and measures the coverage. Fails below 90%. |
| `lint` | always | Checks the Python style with Ruff and the JavaScript syntax |
| `demo` | after `test` | Runs the command line with sample input |
| `badge` | on `main`, after `test` | Saves the coverage number for the README badge in the `badges` branch |
| `deploy` | on `main`, after `test`, `lint` and `demo` | Uploads the files to PythonAnywhere, restarts the website, and checks that the live page calculates |

The website runs on a free PythonAnywhere account at https://amrrabie.pythonanywhere.com. The `deploy` job uses the PythonAnywhere API. Its token is the repository secret `PYTHONANYWHERE_TOKEN`, so it is never in the code. A free website must be renewed every month with a button on the PythonAnywhere **Web** page.

## How to add a function

Example: the secant.

1. Add a method `secant` to `Calculator`.
2. Add `"sec": Calculator.secant` to `FUNCTIONS` in `calculator.py`. The command line, the graphs and the tables now understand `sec`.
3. Add its tests to `tests/test_scientific.py`.
4. Add a key with `data-insert="sec("` to `static/index.html`.

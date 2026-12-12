# Python Calculator

[![Calculator CI](https://github.com/morabih1/Addition-CI/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/morabih1/Addition-CI/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/morabih1/Addition-CI/badges/coverage.json)](https://github.com/morabih1/Addition-CI/actions/workflows/ci.yml)
[![Website](https://img.shields.io/website?url=https%3A%2F%2Famrrabie.pythonanywhere.com&label=live%20website)](https://amrrabie.pythonanywhere.com)

A scientific and engineering calculator for the command line and the browser, built for the CSCI313 Software Engineering project (Phases 1 and 2).

**Live website:** https://amrrabie.pythonanywhere.com

## Features

- A `Calculator` class with `add()`, `subtract()`, `multiply()`, `divide()`, `modulo()`, `power()` and `square_root()`
- Type a full expression such as `2 + 3`, `10 / 4`, `6 * 7`, `10 % 3`, `2 ^ 3` or `sqrt 9`
- Put several operations in one expression, with brackets: `2 * 3 / 2 + 5 - 1` or `2 * (3 + 4)`
- Scientific functions, with angles in degrees or radians: `2 * sin(30) + 5!`
- Draws the graph of a function such as `sin(x)` on the website, with zoom
- Makes a table of values of one or two functions
- Calculates with matrices: add, subtract, multiply, determinant, inverse, transpose and rank
- Calculates with vectors: add, subtract, dot product, cross product, magnitude, unit vector and angle
- Base-N converts signed integers between binary, decimal and hexadecimal. Select the input base and enter up to 100 characters without a prefix. For example, hex `FF` gives decimal `255` and binary `11111111`.
- Solves quadratic and cubic equations, and systems of up to 4 linear equations
- Can be installed as an app on a phone or a computer
- Shows the steps of the solution of equations, determinants and inverses
- Supports `+`, `-`, `*`, `/`, `%`, `^` and `sqrt`; invalid expressions and invalid calculations show clear errors
- Keeps a history of the calculations you have made: type **h** to see them
- Keeps running until you choose **q** to quit
- A web page with the same operations, error messages and history, calculator and function keys, memory keys, keyboard input, a light and a dark theme, and a layout for phones
- Unit tests for every operation, expression input and the web page, run automatically by GitHub Actions

## Requirements

Python 3.10 or newer. No extra packages are needed.

## Run the calculator

```bash
python calculator.py
```

Example session:

```
=== Simple Calculator ===
Angles are in degrees. Type rad or deg to change.

Enter expression (or h for history, q to quit): 2 + 3
Result: 2 + 3 = 5
Enter expression (or h for history, q to quit): 10 % 3
Result: 10 % 3 = 1
Enter expression (or h for history, q to quit): 2 ^ 3
Result: 2 ^ 3 = 8
Enter expression (or h for history, q to quit): sqrt 9
Result: sqrt 9 = 3
Enter expression (or h for history, q to quit): h
History:
1. 2 + 3 = 5
2. 10 % 3 = 1
3. 2 ^ 3 = 8
4. sqrt 9 = 3
Enter expression (or h for history, q to quit): q
Goodbye!
```

Only successful calculations are added to the history, so a failed expression does not appear in it.

### Order of operations

1. Brackets
2. Functions such as `sqrt` and `sin`, then `!`
3. `^`, from right to left
4. `*`, `/` and `%`, from left to right
5. `+` and `-`, from left to right

A sign belongs to the value after it, so `-2 ^ 2` is `4`. The expression is read by the `ExpressionParser` class, one method for each level. The functions themselves are methods of the `Calculator` class. The parser does not use Python's `eval()`, so typed text can never run as code.

### Functions and constants

| Write | Meaning |
| --- | --- |
| `sin`, `cos`, `tan` | Trigonometry |
| `asin`, `acos`, `atan` | Inverse trigonometry |
| `sinh`, `cosh`, `tanh` | Hyperbolic functions |
| `log`, `ln`, `exp` | Logarithm to base 10, logarithm to base e, e raised to a power |
| `sqrt`, `cbrt`, `abs` | Square root, cube root, absolute value |
| `5!` | Factorial |
| `pi`, `e` | Constants |

Angles are in degrees. On the command line type `rad` or `deg` to change, on the website use the RAD and DEG buttons.

## Run the web page

```bash
python web.py
```

Then open http://127.0.0.1:8000 in a browser.

| Key | What it does |
| --- | --- |
| `Enter` or `=` | Calculates the expression |
| `Esc` | Clears the screen |
| An operator after a result | Continues from that result |

Click a calculation in the history to use it again.

### Install it as an app

Open the live website. On Android choose **Install app** or **Add to Home screen** in the menu of Chrome. On an iPhone use **Share**, then **Add to Home Screen** in Safari. On a computer use the install button in the address bar. The app opens without a connection, but calculations need one.

### Front end and back end

The front end is HTML, CSS and JavaScript in `static/`. It runs in the browser and shows the calculator. The back end is Python in `web.py`. It does every calculation with the same `evaluate_expression()` as the command line. They talk in JSON:

| Request | What it does |
| --- | --- |
| `POST /api/calculate` with `{"expression": "sin 30", "angle": "deg"}` | Returns `{"result": "0.5"}`, or `{"error": "..."}` with status 400 |
| `POST /api/graph` with `{"expression": "x ^ 2", "start": -10, "end": 10}` | Returns the points to draw |
| `POST /api/table` with `{"f": "x ^ 2", "g": "", "start": 0, "end": 5, "step": 1}` | Returns the rows of the table |
| `POST /api/matrix` with `{"operation": "inverse", "a": [["1", "2"], ["3", "4"]]}` | Returns a matrix or a number |
| `POST /api/vector` with `{"operation": "dot", "a": [["1", "2"]], "b": [["3", "4"]]}` | Returns a vector, a number or an angle |
| `POST /api/base-n` with `{"base": "16", "value": "FF"}` | Returns binary, decimal and hex as exact strings |
| `POST /api/equation` with `{"type": "polynomial", "a": [["1", "-5", "6"]]}` | Returns the solutions |

The history of the website is kept in the browser tab (`sessionStorage`), so each visitor has their own.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Project structure

| Path | What it contains |
| --- | --- |
| `calculator.py` | The `Calculator` class, the `ExpressionParser` class and the command line |
| `matrix.py` | The matrix operations, with exact fractions |
| `vector.py` | The vector operations |
| `equations.py` | The equation solver |
| `web.py` | The back end of the website: sends the front end files and answers the calculator API |
| `static/index.html` | Front end: the structure of the page (HTML) |
| `static/style.css` | Front end: the design, the themes and the phone layout (CSS) |
| `static/modes.js` | Front end: changes between the modes, and holds what they share (JavaScript) |
| `static/manifest.webmanifest`, `static/sw.js` | Make the website installable as an app |
| `static/base-n.js` | Base-N conversion form and results |
| `static/equation.js` | Front end: the Equation mode (JavaScript) |
| `static/vector.js` | Front end: the Vector mode (JavaScript) |
| `static/matrix.js` | Front end: the Matrix mode (JavaScript) |
| `static/table.js` | Front end: the Table mode (JavaScript) |
| `static/graph.js` | Front end: draws function graphs on a canvas (JavaScript) |
| `static/app.js` | Front end: the keys, the keyboard, and the calls to the API (JavaScript) |
| `tests/test_add.py` | Tests for `add` |
| `tests/test_subtract.py` | Tests for `subtract` |
| `tests/test_multiply.py` | Tests for `multiply` |
| `tests/test_divide.py` | Tests for `divide`, including divide by zero |
| `tests/test_modulo.py` | Tests for `modulo`, including modulo by zero |
| `tests/test_history.py` | Tests for the calculation history and the **h** command |
| `tests/test_cli.py` | Scenario tests for expression input (system / use-case testing) |
| `tests/test_expression.py` | Tests for expression parsing, including invalid and too-large numbers |
| `tests/test_multi_operations.py` | Tests for several operations, their order, and brackets |
| `tests/test_scientific.py` | Tests for the functions, the constants, the angle units and the display |
| `tests/test_graph.py` | Tests for the points of a graph |
| `tests/test_table.py` | Tests for the table of values |
| `tests/test_matrix.py` | Tests for the matrix operations |
| `tests/test_vector.py` | Tests for the vector operations |
| `tests/test_equations.py` | Tests for the equation solver |
| `tests/test_steps.py` | Tests for the steps of the solutions |
| `tests/test_web.py` | Tests for the website: the front end files and the API |
| `docs/SRS.md` | Software Requirements Specification for the calculator |
| `docs/` | The documents listed below and the UML diagrams |
| `ruff.toml`, `.coveragerc` | Settings of the code checks |
| `.github/workflows/ci.yml` | GitHub Actions workflow that tests, checks and deploys |

## Documentation

The [Software Requirements Specification](docs/SRS.md) describes what the calculator must do, the requirements of each feature (FR-01 to FR-37), and the traceability between the requirements, the issues and the tests.

| Document | What it contains |
| --- | --- |
| [SRS](docs/SRS.md) | What the calculator must do |
| [Technical documentation](docs/TECHNICAL.md) | How it is built: architecture, algorithms, API, tests and deployment |
| [UML diagrams](docs/uml/) | Use cases, sequences and classes |
| [Milestones](docs/MILESTONES.md) | The goals, tasks and owners of each phase |
| [Sprint log](docs/SPRINT_LOG.md) | What was finished in each sprint, and the problems found |

### UML diagrams

Editable Draw.io sources and PNG previews are stored in [`docs/uml/`](docs/uml/).
The diagrams cover the command line, the website with all its modes, the history, and error handling.

#### Use-case diagram

[Edit in Draw.io](docs/uml/use-case.drawio)

![Calculator use-case diagram](docs/uml/use-case.png)

#### Sequence diagram

[Edit the three pages in Draw.io](docs/uml/sequence.drawio)

Expression evaluation:

![Expression evaluation sequence](docs/uml/sequence.png)

Session, history, and exit:

![Session and history sequence](docs/uml/sequence-history.png)

Website request:

![Website request sequence](docs/uml/sequence-web.png)

#### Class diagram

[Edit in Draw.io](docs/uml/class.drawio)

![Calculator class and module structure](docs/uml/class.png)

## Continuous integration

Every push and every pull request triggers the **Calculator CI** workflow (`.github/workflows/ci.yml`). It has five jobs:

1. **test** sets up Python 3.12 and runs all unit tests. It also measures the coverage, which is how much of the code the tests run, and fails below 90%.
2. **lint** checks the Python code with Ruff (rules in `ruff.toml`) and the syntax of the JavaScript.
3. **demo** runs only if `test` passes, and runs the calculator with sample input to show it works end to end.
4. **badge** runs only on `main`, and saves the coverage number for the badge at the top of this page.
5. **deploy** runs only on `main`, after `test`, `lint` and `demo` pass, and publishes the web page to PythonAnywhere, then checks that the live page works.

Because all tests run again on every change, this also acts as regression testing. A pull request should only be merged when `test`, `lint` and `demo` are green.

## Team workflow

1. Pick an issue from the project board and move it to **In Progress**.
2. Create a branch for it: `feature/<short-name>` for new features (e.g. `feature/multiply`), `bugfix/<short-name>` for bugs (e.g. `bugfix/divide-by-zero`).
3. Make small commits with clear messages, then open a pull request with a clear title and `Closes #<issue number>` in the description.
4. A teammate reviews the PR. Merge after approval and a green CI run, then move the card to **Done**.


## Run and test on Windows

1. Open Command Prompt in the project folder.
2. Run the calculator:

```
py calculator.py
```

3. Run the tests:

```
py -m unittest discover -s tests -v
```

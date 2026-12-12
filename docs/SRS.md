# Software Requirements Specification

## Scientific and Engineering Calculator (Python command line and website)

| | |
| --- | --- |
| Course | CSCI313 - Software Engineering |
| Document | Software Requirements Specification (SRS) |
| Version | 2.0 |
| Repository | `morabih1/Addition-CI` |

---

## 1. Introduction

### 1.1 Purpose

This document specifies the requirements of the calculator built by the team for the CSCI313 Software Engineering project. It describes what the calculator must do, the environment it runs in, the interfaces it exposes to the user, and how each requirement is verified. It is written for the team, the teaching assistant, and anyone who has to maintain or test the calculator later.

### 1.2 Scope

The product is a calculator for students. In its first phase it ran in the terminal and calculated one operation at a time. In its second phase it became a scientific and engineering calculator: expressions with several operations, scientific functions, a history, and a website with graphs, tables, matrices, vectors and equations, which is deployed automatically.

In scope:

- A `Calculator` class that performs the arithmetic operations.
- A command line that reads one expression at a time, prints the result, and keeps running until the user quits.
- Expressions with several operations and brackets, calculated in the standard order of priority.
- Scientific functions: trigonometry in degrees or radians, logarithms, roots, factorial, and the constants pi and e.
- Clear error messages instead of crashes for bad input.
- A calculation history that the user can display.
- A website with a front end in HTML, CSS and JavaScript, deployed automatically by CI. It has six modes: Calculate, Graph, Table, Matrix, Vector and Equation.
- Installing the website as an app on a phone or a computer.
- Unit, integration and scenario tests, run automatically by GitHub Actions on every push and pull request.

Out of scope for this version:

- Storing history between sessions, or saving results to a file or database.
- User accounts, login, or personal data of any kind.
- Arithmetic with complex numbers. They only appear as solutions of equations.
- Variables in expressions, except `x` in a graph or a table.

### 1.3 Definitions and abbreviations

| Term | Meaning |
| --- | --- |
| Expression | One line the user types, with one or more operations, for example `2 + 3` or `2 * (3 + 4) - 1`. |
| Operand | A value that an operator works on: a number, a square root, or an expression in brackets. |
| Operator | One of `+`, `-`, `*`, `/`, `%`, `^` and `!`. |
| Mode | One part of the website, such as Matrix or Graph. |
| API | The addresses of `web.py` that the front end calls, such as `/api/calculate`. |
| History | The list of calculations that succeeded during the current session. |
| CI | Continuous Integration: GitHub Actions running the test suite on every push and pull request. |
| PR | Pull request. |
| SRS | Software Requirements Specification (this document). |
| ERD | Entity Relationship Diagram. |

### 1.4 References

- Repository and project board: `https://github.com/morabih1/Addition-CI`
- Issue #1 - Build Calculator class with unit tests and CI
- Issue #2 - Allow typing expressions like `2 + 3`
- Issue #3 - Calculator accepts `nan` and `inf` as numbers
- Issue #4 - Add Windows run instructions to README
- Issue #5 - Add power operation (x^y)
- Issue #6 - Add square root with error for negative numbers
- Issue #7 - Add calculation history
- Issue #8 - Build a simple web page for the calculator
- Issue #9 - Deploy the calculator live with GitHub Actions
- Issue #10 - Draw UML diagrams (use case, sequence, class)
- Issue #11 - Write the software requirements specification
- Issue #17 - CI demo still sends old menu numbers
- Issue #21 - Add modulo operator (%)
- Issue #28 - Calculate several operations in one expression
- Issue #29 - Build a full front end with HTML, CSS and JavaScript
- Issue #30 - Add scientific functions
- Issue #31 - Draw the graph of a function
- Issue #32 - Add a table of values
- Issue #33 - Add matrix operations
- Issue #34 - Add vector operations
- Issue #35 - Solve equations
- Issue #36 - Check the code style in GitHub Actions
- Issue #37 - Measure test coverage and show it in the README
- Issue #38 - Update the UML diagrams for the new features
- Issue #49 - Install the website as an app
- Issue #50 - Write the technical documentation and the sprint log
- Issue #54 - Show the steps of a solution
- Technical documentation: `docs/TECHNICAL.md`. UML diagrams: `docs/uml/`.

### 1.5 Overview

Section 2 gives the overall picture of the product and the constraints it works under. Section 3 lists the functional requirements. Section 4 lists the non-functional requirements. Section 5 defines the external interfaces, including the exact error messages. Section 6 describes the use cases. Section 7 maps every requirement to the issue that asked for it and to the test that verifies it. Section 8 explains how the requirements are verified.

---

## 2. Overall description

### 2.1 Product perspective

The calculator is a stand-alone product, not part of a larger system. It has these parts:

1. **Core logic** - `calculator.py` holds the `Calculator` class (one method per operation), the `ExpressionParser` class (the order of operations), and the functions that use them. `matrix.py`, `vector.py` and `equations.py` hold the operations of their modes.
2. **Command-line interface** - `main()` in the same file reads expressions in a loop and prints results.
3. **Website (Phase 2)** - the front end in `static/` runs in the browser. The back end in `web.py` answers it in JSON. A GitHub Actions workflow publishes both.

Because the core logic is separate from the interfaces, the same operations serve the command line and the website, and are tested once.

### 2.2 Product functions

| ID | Function | Phase |
| --- | --- | --- |
| F1 | Add, subtract, multiply and divide two numbers | 1 |
| F2 | Read a full expression such as `2 + 3` instead of a numbered menu | 1 |
| F3 | Reject invalid input with a clear message and keep running | 1 |
| F4 | Reject results that overflow to infinity | 1 |
| F5 | Keep a history of past calculations and show it on `h` | 2 |
| F6 | Calculate the remainder of a division with `%`, and reject `% 0` | 2 |
| F7 | Raise a number to a power with `^` | 2 |
| F8 | Calculate a square root, with an error for negative numbers | 2 |
| F9 | Use the calculator from a web page | 2 |
| F10 | Deploy the web page live from CI | 2 |
| F11 | Calculate expressions with several operations and brackets | 2 |
| F12 | Calculate scientific functions, with angles in degrees or radians | 2 |
| F13 | Use the web page with calculator keys, the keyboard, a memory and a history, on a computer or a phone | 2 |
| F14 | Draw the graph of a function of `x` on the web page | 2 |
| F15 | Make a table of values of one or two functions of `x` | 2 |
| F16 | Calculate with matrices up to 4 x 4 | 2 |
| F17 | Calculate with vectors in 2 or 3 dimensions | 2 |
| F18 | Solve quadratic and cubic equations, and systems of linear equations | 2 |
| F19 | Install the website as an app on a phone or a computer | 2 |
| F20 | Show the steps of the solution of equations and matrices | 2 |

### 2.3 User characteristics

The user is a student, for example of engineering, or anyone who wants a quick result. No training is needed: the calculator shows its prompt and the accepted form of input, and every error message states what went wrong and gives an example. The user is not expected to know Python, the command line beyond starting the program, or any Git workflow.

A second kind of user is the developer: a team member who runs the tests, reviews a pull request, or explains the code in the discussion.

### 2.4 Operating environment

- Python 3.10 or newer; the CI workflow runs Python 3.12 on `ubuntu-latest`.
- Any operating system with a Python interpreter: Windows 10/11, Linux, macOS.
- No third-party packages; the standard library only.
- Terminal size of at least 80x24; the interface is plain text.
- The web interface needs a current browser (Chrome, Edge, Firefox, Safari).

### 2.5 Constraints

- **C1** - One command to start. `python calculator.py` starts the command line and `python web.py` starts the website. The command line needs only `calculator.py`.
- **C2** - Standard library only. No package installation is allowed, so the project runs on a university lab machine without setup. The tools that check the code in GitHub Actions are not needed to run or test the project.
- **C3** - The test suite must pass with `python -m unittest discover -s tests` on Python 3.10 and newer.
- **C4** - Every change reaches `main` through a branch, a pull request with `Closes #<issue>`, a teammate review, and a green CI run.
- **C5** - Each team member writes and commits their own code from their own GitHub account, because each member explains their own work in the discussion.

### 2.6 Assumptions and dependencies

- **A1** - The user has Python installed and can open a terminal (Command Prompt on Windows).
- **A2** - Numbers are typed in plain decimal form; scientific notation such as `1e5` is not accepted.
- **A3** - The history only has to survive while the program is running, or on the website while the browser tab is open.
- **A4** - The calculator uses Python's `float`. A result that is not a whole number is displayed with 14 digits. This hides the small errors of computer arithmetic, so `0.1 + 0.2` is shown as `0.3`.
- **A5** - GitHub Actions remains available for CI and for the live deployment.

---

## 3. Functional requirements

Priorities follow MoSCoW: **M** must have, **S** should have, **C** could have.

### 3.1 Arithmetic operations

| ID | Requirement | Priority | Source |
| --- | --- | --- | --- |
| FR-01 | The system shall add two numbers: `add(2, 3)` returns `5`. | M | Issue #1 |
| FR-02 | The system shall subtract two numbers: `subtract(5, 8)` returns `-3`. | M | Issue #1 |
| FR-03 | The system shall multiply two numbers: `multiply(6, 7)` returns `42`. | M | Issue #1 |
| FR-04 | The system shall divide two numbers: `divide(10, 2)` returns `5.0`. | M | Issue #1 |
| FR-05 | The system shall reject a divisor of zero in division with the message `Cannot divide by zero`. | M | Issue #1 |
| FR-06 | The system shall calculate the remainder of a division: `10 % 3` returns `1`. | S | Issue #21 |
| FR-07 | The system shall reject a modulo by zero with the message `Cannot divide by zero`. | S | Issue #21 |
| FR-08 | The system shall raise a number to a power: `2 ^ 3` returns `8`. | S | Issue #5 |
| FR-09 | The system shall calculate a square root: `sqrt 9` returns `3`, and shall show a clear error for a negative number. | S | Issue #6 |

Notes:

- **FR-06/FR-07**: the modulo follows Python's definition, so the result has the sign of the divisor (`-10 % 3` is `2`, not `-1`).

### 3.2 Input and parsing

| ID | Requirement | Priority | Source |
| --- | --- | --- | --- |
| FR-10 | The system shall accept an expression with one or more operations, brackets and `sqrt`, following the grammar in section 5.1, with optional spaces, for example `2 + 3`, `10%3`, `2 * 3 / 2 + 5 - 1`, `(2 + 3) * 4`. | M | Issue #2 |
| FR-11 | The system shall accept a sign on any operand and decimal numbers, for example `-2 + 5` and `0.5 * 4`. | M | Issue #2 |
| FR-12 | The system shall reject any input that does not match that grammar with `Invalid expression. Example: 2 + 3`, and shall keep running. | M | Issue #2 |
| FR-13 | The system shall reject operands that are not numbers, such as `nan` or `inf`, as invalid expressions. | M | Issue #3 |
| FR-14 | The system shall reject a result that overflows to infinity with `Number is too large`. | M | Issue #3 |
| FR-26 | The system shall calculate brackets first, then functions such as `sqrt` and `sin`, then `!`, then `^` (from right to left), then `*`, `/` and `%` (from left to right), then `+` and `-` (from left to right): `2 * 3 / 2 + 5 - 1` returns `7`. A sign belongs to the value after it, so `-2 ^ 2` returns `4`. | S | Issue #28 |
| FR-27 | The system shall calculate `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sinh`, `cosh`, `tanh`, `log` (base 10), `ln`, `exp`, `abs`, `cbrt` and the factorial `!`, and shall accept the constants `pi` and `e`: `2 * sin(30) + 5!` returns `121`. | S | Issue #30 |
| FR-28 | The system shall use degrees at the start, and shall let the user change between degrees and radians for `sin`, `cos`, `tan` and their inverses. | S | Issue #30 |
| FR-29 | The system shall show a clear error when a function has no result for a number, such as `tan 90`, `log 0`, `asin 2` or `2.5!`. | S | Issue #30 |

### 3.3 Command-line behaviour

| ID | Requirement | Priority | Source |
| --- | --- | --- | --- |
| FR-15 | When started, the system shall print the title `=== Simple Calculator ===` and the angle unit, and then a prompt that names the commands available. | M | Issue #1 |
| FR-16 | After each successful expression the system shall print `Result: <expression> = <value>`, using the expression exactly as the user typed it. | M | Issue #2 |
| FR-17 | The system shall print an error as `Error: <message>` and continue with the next expression instead of stopping. | M | Issue #1 |
| FR-18 | The system shall keep a history of every calculation that succeeded, in the order it happened, holding the expression and the result. A calculation that failed is not added to the history. | S | Issue #7 |
| FR-19 | When the user types `h` (or `H`), the system shall print the history as a numbered list, one line per calculation in the form `<n>. <expression> = <result>`, and continue. | S | Issue #7 |
| FR-20 | When the history is empty and the user types `h`, the system shall print `No calculations yet.` | S | Issue #7 |
| FR-21 | When the user types `q` (or `Q`), the system shall print `Goodbye!` and exit with status 0. | M | Issue #1 |
| FR-22 | The system shall exit cleanly on `Ctrl+C` or end of input, printing a closing message instead of a traceback. | M | Issue #1 |

### 3.4 Website (Phase 2)

| ID | Requirement | Priority | Source |
| --- | --- | --- | --- |
| FR-23 | The system shall provide a web page where a user can type an expression and see the result without installing Python. | C | Issue #8 |
| FR-24 | The web page shall apply the same rules and error messages as the command line. | C | Issue #8 |
| FR-25 | The web page shall be published automatically by a GitHub Actions workflow on every merge to `main`, and its link shall be in the README. | C | Issue #9 |
| FR-30 | The web page shall draw the graph of a function of `x`, such as `sin(x)`, for a range of `x` that the user chooses. Where the function has no value, such as `1 / x` at `x = 0`, the curve shall have a gap. | C | Issue #31 |
| FR-31 | The web page shall make a table of `f(x)`, and of `g(x)` if the user gives it, from a start to an end with a step, with 200 rows at most. | C | Issue #32 |
| FR-32 | The web page shall add, subtract and multiply two matrices of up to 4 rows and 4 columns, and shall find the determinant, inverse, transpose and rank of a matrix. It shall show a clear error when the sizes do not fit or when there is no inverse. | C | Issue #33 |
| FR-33 | The web page shall add and subtract two vectors with 2 or 3 components, and shall find their dot product, cross product and angle, and the magnitude and unit vector of a vector. | C | Issue #34 |
| FR-34 | The web page shall solve quadratic and cubic equations, with complex solutions, and systems of 2, 3 or 4 linear equations. It shall say when a system has no solution or infinitely many. | C | Issue #35 |
| FR-35 | The user shall be able to install the website as an app. The app shall open without a connection, and shall say that a calculation needs the server. | C | Issue #49 |
| FR-36 | The website shall have a front end in separate HTML, CSS and JavaScript files, with calculator keys, keyboard input, a light and a dark theme, and a layout for phones. | S | Issue #29 |
| FR-37 | The website shall show the steps of the solution of an equation, a system, a determinant, an inverse and a rank, when the user asks for them. | C | Issue #54 |

---

## 4. Non-functional requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| NFR-01 | **Usability** - a new user can calculate an expression without reading documentation: the prompt names the available commands and every error message says what to type instead. | M |
| NFR-02 | **Reliability** - no input from the keyboard may crash the program; every bad input produces an error message and the loop continues. | M |
| NFR-03 | **Responsiveness** - one calculation returns its result in well under one second on a normal laptop. | M |
| NFR-04 | **Testability** - every functional requirement has at least one automated test, and the whole suite runs in under five seconds. | M |
| NFR-05 | **Maintainability** - each operation is one short method on `Calculator`, so a new function means one method, one entry in the `FUNCTIONS` table, and its tests. Each mode of the website has its own JavaScript file and its own function in `web.py`. | M |
| NFR-06 | **Portability** - the code runs unchanged on Windows, Linux and macOS, and uses no path or shell specific syntax. | M |
| NFR-07 | **Traceability** - every change is traceable from issue to branch to pull request to merge commit, with `Closes #<issue>` in the pull request description. | M |
| NFR-08 | **Code style** - PEP 8 naming and layout, a docstring on every public function and class, and no line longer than 120 characters. The `lint` job checks the style of every pull request. | S |
| NFR-09 | **Security** - typed text never runs as code. The parser accepts only known names and symbols, Python `eval()` is not used, and the front end shows text with `textContent`. | M |
| NFR-10 | **Test coverage** - the tests run at least 90% of the Python code. The `test` job fails below that. | S |

---

## 5. External interface requirements

### 5.1 Command-line interface

The program is started with `python calculator.py` (or `py calculator.py` on Windows).

| Item | Specification |
| --- | --- |
| Title line | `=== Simple Calculator ===`, then `Angles are in degrees. Type rad or deg to change.` |
| Prompt | `Enter expression (or h for history, q to quit): ` |
| Result line | `Result: 2 + 3 = 5` |
| Error line | `Error: Cannot divide by zero` |
| History block | `History:` followed by numbered lines, or `No calculations yet.` |
| Exit line | `Goodbye!` |

Input grammar:

```
line       = expression | history | angle | quit ;
expression = term , { ( "+" | "-" ) , term } ;
term       = power , { ( "*" | "/" | "%" ) , power } ;
power      = operand , [ "^" , power ] ;
operand    = [ "+" | "-" ] , value , { "!" } ;
value      = number | constant | brackets | function , ( brackets | operand ) ;
brackets   = "(" , expression , ")" ;
constant   = "pi" | "e" ;
function   = "sqrt" | "cbrt" | "sin" | "cos" | "tan" | "asin" | "acos" | "atan"
           | "sinh" | "cosh" | "tanh" | "log" | "ln" | "exp" | "abs" ;
number     = digit , { digit } , [ "." , { digit } ] | "." , digit , { digit } ;
history    = "h" | "H" ;
angle      = "deg" | "rad" ;
quit       = "q" | "Q" ;
```

### 5.2 Error messages

| Situation | Message | Requirement |
| --- | --- | --- |
| Input does not match the grammar | `Invalid expression. Example: 2 + 3` (or `Example: sqrt 9` when it starts with `sqrt`) | FR-12 |
| Too many brackets inside each other | `Expression is too long` | FR-12 |
| Division by zero | `Cannot divide by zero` | FR-05 |
| Modulo by zero | `Cannot divide by zero` | FR-07 |
| Result overflows to infinity | `Number is too large` | FR-14 |
| An operand is not a number (programmatic use) | `Both operands must be numbers` (raises `TypeError`) | FR-01..FR-09 |
| Square root of a negative number | `Cannot calculate square root of a negative number` | FR-09 |
| Tangent of 90 degrees, 270 degrees, and so on | `Tangent is not defined for this angle` | FR-29 |
| Inverse sine or cosine outside -1 to 1 | `Inverse sine needs a number from -1 to 1` (or `Inverse cosine`) | FR-29 |
| Logarithm of zero or a negative number | `Logarithm needs a number above zero` | FR-29 |
| Factorial of a negative number or a fraction | `Factorial needs a whole number of 0 or more` | FR-29 |
| Wrong function in a graph or a table | `Invalid expression. Example: sin(x)` | FR-30, FR-31 |
| Table with a step of 0 or less | `The step must be above zero` | FR-31 |
| Matrices whose sizes do not fit | `A and B must have the same size`, or `The columns of the first matrix must equal the rows of the second` | FR-32 |
| Determinant or inverse of a matrix that is not square | `The matrix must be square` | FR-32 |
| Inverse when the determinant is 0 | `This matrix has no inverse, because its determinant is 0` | FR-32 |
| Cross product of vectors with 2 components | `The cross product needs vectors with 3 components` | FR-33 |
| Direction of the zero vector | `The zero vector has no direction` | FR-33 |
| First coefficient of an equation is 0 | `a must not be 0` | FR-34 |
| System without one solution | `These equations have no solution`, or `These equations have infinitely many solutions` | FR-34 |

### 5.3 Web interface

The web page looks like a calculator: a screen with the expression and the result or the error, keys for every digit, operator, bracket and function, memory keys, a switch between degrees and radians, and a list of the latest calculations. A bar at the top changes between the modes of the calculator. In the Graph mode the user can draw a function, zoom, and read the value of any point. In the Table mode the user sees the values of a function in rows. In the Matrix and Vector modes the user fills two matrices or vectors and chooses an operation. In the Equation mode the user chooses a kind of equation and fills its numbers. Every box accepts an expression such as `1/2`. The user can press the keys or type on the keyboard. Pressing an operator after a result continues from that result. The page has a light and a dark theme and fits phone screens. The front end is HTML, CSS and JavaScript (`static/`). It sends each expression to the Python back end (`web.py`) as JSON, and the back end does every calculation. It uses the same messages as section 5.2. The address is in the README, and `docs/TECHNICAL.md` describes the API.

---

## 6. Use cases

### UC-01 Calculate an expression

- **Actor**: user.
- **Precondition**: the program is running and shows the prompt.
- **Main success scenario**: the user types `10 % 3`; the system checks the input, computes the remainder, prints `Result: 10 % 3 = 1`, adds the calculation to the history, and shows the prompt again.
- **Alternate 1 - invalid input**: the user types `hello`; the system prints `Error: Invalid expression. Example: 2 + 3` and shows the prompt again. Nothing is added to the history.
- **Alternate 2 - division or modulo by zero**: the user types `5 / 0`; the system prints `Error: Cannot divide by zero` and continues. Nothing is added to the history.
- **Alternate 3 - result too large**: the operands are so large that the result overflows; the system prints `Error: Number is too large` and continues.
- **Postcondition**: the history holds every calculation that succeeded, in order.

### UC-02 Show the history

- **Actor**: user.
- **Precondition**: the program is running.
- **Main success scenario**: the user types `h`; the system prints `History:` and the numbered list of past calculations and shows the prompt again.
- **Alternate 1 - empty history**: the user types `h` before any calculation; the system prints `No calculations yet.` and continues.
- **Postcondition**: the history is unchanged and the calculator is still running.

### UC-03 Change the angle unit

- **Actor**: user.
- **Main success scenario**: the user types `rad` on the command line, or presses RAD on the website; `sin`, `cos`, `tan` and their inverses then use radians.
- **Alternate 1**: `deg` or DEG changes back to degrees.
- **Postcondition**: the history is unchanged.

### UC-04 Draw a graph

- **Actor**: user.
- **Precondition**: the Graph mode of the website is open.
- **Main success scenario**: the user types `sin(x)`, chooses the range of `x` and presses Draw; the system shows the curve. The user points at the curve and reads `x` and `y`, or zooms.
- **Alternate 1 - invalid function**: the user types `x +`; the system shows `Error: Invalid expression. Example: sin(x)`.
- **Alternate 2 - no value**: the user draws `1 / x`; the curve has a gap at `x = 0`.

### UC-05 Make a table of values

- **Actor**: user.
- **Main success scenario**: the user types `f(x)`, and `g(x)` if needed, then the start, the end and the step; the system shows one row for each `x`.
- **Alternate 1 - wrong step**: the step is 0; the system shows `Error: The step must be above zero`.

### UC-06 Calculate with matrices or vectors

- **Actor**: user.
- **Main success scenario**: the user fills A and B and presses an operation, such as `A x B`; the system shows the result.
- **Alternate 1 - no result**: the user asks for the inverse of a matrix whose determinant is 0; the system says that there is no inverse.
- **Alternate 2 - wrong box**: a box holds `1 +`; the system names the matrix, the row and the column of the error.

### UC-07 Solve an equation

- **Actor**: user.
- **Main success scenario**: the user chooses a quadratic equation, fills `1`, `-5`, `6` and presses Solve; the system shows 2 and 3. The user opens **Show the steps** and reads the discriminant and the formula.
- **Alternate 1 - complex solutions**: `x^2 + 1 = 0` shows `i` and `-i`.
- **Alternate 2 - no single solution**: a system of equations has no solution, or infinitely many; the system says which.

### UC-08 Install the app

- **Actor**: user.
- **Main success scenario**: the user opens the live website on a phone and chooses Install app; the calculator gets its own icon and opens without the address bar.
- **Alternate 1 - no connection**: the app opens, and says that it cannot reach the server when the user calculates.

### UC-09 Quit the command line

- **Actor**: user.
- **Main success scenario**: the user types `q`; the system prints `Goodbye!` and exits with status 0.
- **Postcondition**: the process ends; the history is discarded.

---

## 7. Traceability matrix

| Requirement | Issue | Verified by |
| --- | --- | --- |
| FR-01 | #1 | `tests/test_add.py` |
| FR-02 | #1 | `tests/test_subtract.py` |
| FR-03 | #1 | `tests/test_multiply.py` |
| FR-04, FR-05 | #1 | `tests/test_divide.py`, `tests/test_expression.py` |
| FR-06, FR-07 | #21 | `tests/test_modulo.py` |
| FR-08 | #5 | `tests/test_expression.py` |
| FR-09 | #6 | `tests/test_expression.py` |
| FR-10, FR-11, FR-12 | #2 | `tests/test_expression.py`, `tests/test_cli.py` |
| FR-13, FR-14 | #3 | `tests/test_expression.py` |
| FR-15, FR-17, FR-21, FR-22 | #1 | `tests/test_cli.py` |
| FR-16 | #2 | `tests/test_cli.py` |
| FR-18, FR-19, FR-20 | #7 | `tests/test_history.py` |
| FR-23, FR-24 | #8 | `tests/test_web.py` |
| FR-25 | #9 | the `deploy` job, which checks the live page |
| FR-26 | #28 | `tests/test_multi_operations.py` |
| FR-27, FR-28, FR-29 | #30 | `tests/test_scientific.py`, `tests/test_web.py` |
| FR-30 | #31 | `tests/test_graph.py`, `tests/test_web.py` |
| FR-31 | #32 | `tests/test_table.py`, `tests/test_web.py` |
| FR-32 | #33 | `tests/test_matrix.py`, `tests/test_web.py` |
| FR-33 | #34 | `tests/test_vector.py`, `tests/test_web.py` |
| FR-34 | #35 | `tests/test_equations.py`, `tests/test_web.py` |
| FR-35 | #49 | `tests/test_web.py`, manual test on a phone |
| FR-36 | #29 | `tests/test_web.py`, manual test on a computer and a phone screen |
| FR-37 | #54 | `tests/test_steps.py`, `tests/test_web.py` |
| NFR-02 | #1, #3 | `tests/test_cli.py` (every scenario ends with the calculator still running) |
| NFR-04 | all | `.github/workflows/ci.yml` (job `test`) |
| NFR-08 | #36 | `.github/workflows/ci.yml` (job `lint`) |
| NFR-09 | #28, #29 | `tests/test_multi_operations.py`, `tests/test_web.py` |
| NFR-10 | #37 | `.github/workflows/ci.yml` (job `test`) |
| NFR-07 | all | pull requests on GitHub, each with `Closes #<issue>` |

---

## 8. Verification

Requirements are verified in four layers:

1. **Unit tests** - one file per operation or mode (such as `tests/test_add.py`, `tests/test_scientific.py`, `tests/test_matrix.py`, `tests/test_vector.py`, `tests/test_equations.py`). Each covers normal values, negative numbers, decimals, zero, and the error case where one exists.
2. **Integration tests** - `tests/test_expression.py` and `tests/test_multi_operations.py` run full expressions through `evaluate_expression()`, including invalid input and the overflow guard. `tests/test_history.py` covers the history list and its formatting. `tests/test_web.py` starts the web server and calls the API like a browser.
3. **Scenario tests** - `tests/test_cli.py` and `tests/test_history.py` drive `main()` with scripted keyboard input and check what the user would actually see, which is the use-case level of testing.
4. **Continuous integration** - `.github/workflows/ci.yml` runs the whole suite on Python 3.12 for every push and pull request and measures the coverage (job `test`), checks the code style (job `lint`), and runs the calculator end to end with sample input (job `demo`). A pull request is only merged when these jobs are green. After a merge the `deploy` job publishes the website and checks it.

All tests run with:

```bash
python -m unittest discover -s tests -v
```

---

## 9. Open points and future work

| # | Point | Owner |
| --- | --- | --- |
| 1 | A future version could keep the history between sessions by writing it to a file. It is out of scope now. | Whole team |
| 2 | Scientific notation (`1e5`) is out of scope; a future version could add it. | Whole team |
| 3 | A future version could add statistics, number bases and arithmetic with complex numbers. | Whole team |

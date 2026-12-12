# Sprint log

What the team finished in each sprint, and the problems it found. Every line comes from the issues, pull requests and reviews on GitHub. Dates are in Egypt time.

## Sprint 1: working demo (24 to 27 November 2026)

| Date | Done | By | Reviewed by |
| --- | --- | --- | --- |
| 24 November | Calculator class, menu, unit tests and CI (#12) | morabih1 | LoaayAhmed, anader2324 |
| 26 November | Typing full expressions such as `2 + 3` (#13) | anader2324 | morabih1 |
| 26 November | Windows instructions in the README (#14) | LoaayAhmed | anader2324 |
| 27 November | Numbers that overflow are refused (#15) | LoaayAhmed | anader2324 |
| 27 November | CI demo uses the new input (#16) | morabih1 | anader2324 |

Problems found and fixed:

- The calculator accepted `nan` and `inf` as numbers (issue #3).
- After the menu was replaced by expressions, the CI demo still sent the old menu numbers (issue #17).

## Sprint 2: more features and live deployment (11 to 17 December 2026)

| Date | Done | By | Reviewed by |
| --- | --- | --- | --- |
| 11 December | Software requirements specification (#20) | LoaayAhmed | anader2324 |
| 11 December | Calculation history (#19) | LoaayAhmed | anader2324 |
| 11 December | Modulo (#18) | LoaayAhmed | anader2324 |
| 12 December | README for the new features (#22) | LoaayAhmed | anader2324 |
| 12 December | Power (#23) | anader2324 | morabih1 |
| 12 December | Square root (#24) | anader2324 | LoaayAhmed |
| 12 December | UML diagrams (#25) | anader2324 | LoaayAhmed |
| 12 December | Web page (#26) | morabih1 | LoaayAhmed |
| 12 December | Live deployment with GitHub Actions (#27) | morabih1 | LoaayAhmed |
| from 12 December | Scientific and engineering features, full front end, code checks and documentation (issues #28 to #38, #49, #50 and #54) | morabih1 | LoaayAhmed, anader2324 |

Problems found and fixed:

- Only one operation was accepted in an expression. The new parser accepts several operations and brackets (issue #28).
- Two planned hosting services did not work for the team: one asked for a bank card, and one refused the student account. The website was deployed to PythonAnywhere.

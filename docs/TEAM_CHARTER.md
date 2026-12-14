# Team Charter: Mini-SCW Interpreter (ECCS 4431 Project 3)



## Members
| Name | Email | Initial responsibilities (everyone reviews the whole design) |

| Rod Piton | r-piton@onu.edu | whole project






## Lexer selection
- Selected: Rod's Project 2 lexer (`scw_lexer.py`, now `scw/lexer.py`).
- Why:
  - It always takes the longest possible token (maximal munch), so a word like `IFX` is one identifier, not the keyword `IF` followed by `X`.
  - Every token records its line and column, so the parser and interpreter can say exactly where an error is.
  - It already sorted bad input into clear error categories (invalid character, illegal number format, invalid operator).
  - Its regular expressions had been checked against its DFAs by `dfa_check.py` (0 mismatches), so we trusted the token definitions.

## Working agreements
- Version control: https://github.com/RPiton0814/mini-scw-interpreter; one branch per feature; commit messages say what changed and why.
- Definition of done: `python3 run_tests.py` passes, and a teammate has reviewed the change.
- If someone is blocked for more than [24 h], they post in docs*************disagreements are settled at the next check-in.

## Contribution / change history
Contribution evidence comes from the commit history at https://github.com/RPiton0814/mini-scw-interpreter. If you are not using git,
keep a dated log here: date, member, what changed (files/tests), and who reviewed it.

| Date | Who | Change | Reviewed by |
|---|---|---|---|
| 2026-12-14 | Claude (AI assistant), committed by Rod | Added the initial project: Project 2 lexer integration (`lex()`), recursive-descent parser, interpreter, 22 tests and test runner, team report, parse-tree diagrams (commit `9d299eb`) | [team members] |
| 2026-12-14 | Claude (AI assistant), committed by Rod | Added the original Project 2 lexer submission in `project2/` with a README describing it and how Project 3 reused it | [team members] |

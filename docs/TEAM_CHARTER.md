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
- Changes for Project 3: added `lex()` (drops comments, appends EOF, raises `LexicalError` with every error).
  Token regexes unchanged. See report section 2.1.

## Working agreements
- Version control: [GitHub repo URL]; one branch per feature; commit messages say what changed and why.
- Definition of done: `python3 run_tests.py` passes, and a teammate has reviewed the change.
- If someone is blocked for more than [24 h], they post in [channel]; disagreements are settled at the next check-in.

## Contribution / change history
Contribution evidence comes from the commit history at [repo URL]. If you are not using git,
keep a dated log here: date, member, what changed (files/tests), and who reviewed it.

| Date | Member | Change | Reviewed by |
|---|---|---|---|
| | | | |

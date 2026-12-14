# Demo Video Outline (about 5 minutes)

Record your screen with the terminal and editor visible, and explain the output as you go. The assignment asks for explanation, not just running the program.

## 1. Intro (30 s)
- Your name, and that the lexer is written in Python 3 and reads SCW from a file.
- Open `scw_lexer.py` and scroll to `TOKEN_SPEC`.

## 2. How it works (90 s)
- Each entry is a named regex for one token class. They are joined into one `MASTER_RE`, and `finditer` walks through the file.
- **Order = maximal munch:** `//` comes before `/`, `==` before `=`, and `=<` (an error) before `=`. Point at each one in the list.
- `WORD` matches the identifier DFA, and the keyword set decides whether the word is a Keyword or an Identifier. That is why `IFX` is an identifier.
- `NUMBER` grabs a number-like run, then `classify_number()` checks it with `[0-9]+` and `[0-9]+\.[0-9]+`. Show `diagrams/2_number.png`: q2 is not accepting, which is why `12.` is an error.

## 3. Demo 1: `tests/2_token_coverage.scw` (60 s)
```
python3 scw_lexer.py tests/2_token_coverage.scw
```
- Point out `<=` on line 8 as ONE relational token, `&` and `!` as Boolean, and `||` on line 10.
- The inline comment is recognized but left out of the total.
- Go through the summary: total, the counts per type, and the breakdown per keyword and per operator kind.

## 4. Demo 2: `tests/4_error.scw` (60 s)
```
python3 scw_lexer.py tests/4_error.scw
```
- Each error shows its line, column, category, and the bad lexeme.
- Scanning continues after an error, giving 18 errors in total.
- `=<` is reported as an invalid operator rather than `=` followed by `<`.

## 5. Optional: stress test and DFA check (45 s)
```
python3 scw_lexer.py tests/5_stress.scw | grep -E "ERROR|line 13"
python3 dfa_check.py
```
- Line 13 is the "break your lexer" case: `5..5` and `2.f` each give exactly one error.
- `dfa_check.py` shows 0 mismatches between the DFAs and the regexes, plus the trace q0→q1→q1→q2→q3→q3 for `45.67`.

## 6. Wrap-up (15 s)
- One limitation: `café` splits into `caf` and an invalid `é`.

# Project 2: SCW Mini Lexical Analyzer (original submission)

This folder is the **original Project 2 submission**, kept unchanged so the reuse in
Project 3 can be checked. Project 3's `scw/lexer.py` started as a copy of `scw_lexer.py` here.

## What Project 2 was
ECCS 4431 Project 2, "Building a Mini Lexical Analyzer", asked for a lexer for
**SCW (Simple Code called Wizard)**, a small made-up language. The lexer reads an SCW source
file and splits it into tokens using regular expressions. Each token type is also designed as a
DFA/NFA, so the connection *token definition → regular expression → finite automaton*
is shown explicitly.

### SCW tokens
| Token class | Members / pattern |
|---|---|
| Keywords | `IF ELSE WHILE PRINT INTEGER FLOAT GET` (case-sensitive) |
| Arithmetic operators | `+ - * /` |
| Assignment | `=` |
| Relational operators | `== != < > <= >=` |
| Boolean operators | `&` (and), `\|\|` (or), `!` (not) |
| Identifiers | `[A-Za-z][A-Za-z0-9_]*` (a letter, then letters, digits or `_`) |
| Integers / floats | `[0-9]+` and `[0-9]+\.[0-9]+` |
| Symbols | `( ) { } ;` |
| Comments | `//` to the end of the line (recognized, not counted) |

### How the lexer works
- **One master regular expression:** all token regexes are joined into one alternation of named groups. Python's `re.finditer` walks the file, and the group that matched gives the token type.
- **Order gives maximal munch:** `//` comes before `/`, two-character operators before one-character ones, and invalid sequences like `=<` before valid operators. That way the longest possible token always wins.
- **Keywords are looked up after matching:** identifiers and keywords share one DFA, and the keyword table decides which a word is. This is why `IFX` is an identifier.
- **Numbers:** the lexer reads the whole number-like run (e.g. `2.f`), then checks it against the integer and float regexes. A bad number is reported as **one** error rather than several fragments.
- **Errors** are reported by category, with line and column: invalid character, illegal number format (with the reason), invalid identifier, and invalid operator.
- **Token count summary:** a total, plus counts for each type and subtype. Comments are listed but not counted.

## Files
| Path | Contents |
|---|---|
| `scw_lexer.py` | The lexical analyzer |
| `dfa_check.py` | The DFAs as transition tables, checked against the regexes on about 35,000 strings (0 mismatches) |
| `tests/1_basic.scw` | Basic test: the example program from the SCW handout |
| `tests/2_token_coverage.scw` | Every keyword, operator, symbol and number type |
| `tests/3_boundary.scw` | Valid edge cases: no whitespace, keyword prefixes, case sensitivity, huge numbers |
| `tests/4_error.scw` | Every error category (18 errors) |
| `tests/5_stress.scw` | Programmer's choice / stress test: tries to break the lexer |
| `sample_output/` | Saved output of every test, plus the DFA check |
| `diagrams/` | DFA diagrams: identifier/keyword, number, operators, symbols and comments, combined scanner (PNG, SVG, Graphviz source) |
| `Project2_Report.docx` | Project 2 report (technical overview and reflection prompts) |
| `video_script.md` | Outline for the Project 2 demo video |

## How to run (Python 3.8+, no dependencies)
Run these from this `project2/` folder:
```
python3 scw_lexer.py tests/1_basic.scw          # tokens + summary
python3 scw_lexer.py tests/*.scw                # all five tests
python3 scw_lexer.py --quiet tests/4_error.scw  # errors + summary only
python3 dfa_check.py                            # DFA vs. regex cross-check
```

## How Project 3 reused it
| | Project 2 (`project2/scw_lexer.py`) | Project 3 (`scw/lexer.py`) |
|---|---|---|
| Token regexes (`TOKEN_SPEC`) | Original | **Unchanged** |
| Output | Prints a token listing and count summary | Adds `lex()`, which returns a token stream for the parser |
| Comments | Listed, not counted | Removed before parsing |
| End of input | No marker | Adds an `EOF` token so the parser can report "missing `}`" at the end of the file |
| Errors | Reported, and scanning continues | Collected, then `LexicalError` is raised, so the program never runs |
| Unsupported SCW tokens (`FLOAT`, `GET`, `&`, …) | Recognized | Still recognized; the Project 3 parser rejects them with a clear message |

The changes can be listed with:
```
diff project2/scw_lexer.py scw/lexer.py
```

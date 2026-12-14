# Mini-SCW Interpreter: ECCS 4431 Project 3 (The Wizard's Workshop)

This interpreter reads a Mini-SCW source file, checks it, and runs it. It has three stages:

```
source.scw ─► lexer (Project 2 regex/DFA lexer) ─► tokens
           ─► recursive-descent parser (our CFG) ─► syntax tree
           ─► tree-walking interpreter (global symbol table) ─► output
```

## Background: Project 2
Project 3 builds on **Project 2, "Building a Mini Lexical Analyzer"**. That project was a
regex/DFA lexer for SCW (Simple Code called Wizard), which splits source code into keywords,
operators, identifiers, numbers, symbols and comments, and reports invalid tokens by category.
The original Project 2 submission is kept unchanged in [`project2/`](project2/README.md): the lexer,
its DFA cross-check, five test files and their output, the DFA diagrams, and the report. Project 3's
`scw/lexer.py` is that lexer with the **same token regexes**, plus a `lex()` function that feeds
the parser. [`project2/README.md`](project2/README.md#how-project-3-reused-it) lists every change.

## Requirements
- Python 3.8 or newer. It uses only the standard library, so there is nothing to install or compile.
- Optional: Graphviz (`dot`), only needed to turn `--tree` output into images.

On Windows, use `python` or `py` instead of `python3`.

## Run a program
```
python3 scw_run.py tests/02_example_a_precedence.scw
python3 scw_run.py --tokens tests/01_basic_execution.scw         # also show the token stream
python3 scw_run.py --ast    tests/04_arithmetic.scw              # also show the syntax tree
python3 scw_run.py --tree tree.dot examples/parse_tree_expr.scw  # write the BNF parse tree
dot -Tpng tree.dot -o tree.png
python3 scw_run.py --max-steps 0 program.scw                    # turn off the safety step limit
```

| Exit code | Meaning |
|---|---|
| 0 | Success |
| 1 | Lexical error: the program does not run |
| 2 | Syntax error: the program does not run |
| 3 | Runtime/semantic error: output printed before the error is kept |
| 4 | Safety step limit (default 1,000,000 steps) or implementation limit (nesting too deep) |
| 5 | The file could not be read |
| 6 | Internal interpreter error: a bug in the interpreter, not in the SCW program |

## Run the tests
```
python3 run_tests.py
```
This runs every `tests/*.scw` file and checks it against the expectations in the file's
header comments (`EXPECT-EXIT`, `EXPECT-STDOUT`, `EXPECT-ERROR`). It prints PASS/FAIL for each test and
writes `test_results.md`, which lists the purpose, prediction, expected result, actual result and pass/fail for every test.

## Files
| Path | Contents |
|---|---|
| `scw_run.py` | Command-line driver: runs the pipeline and reports errors by category |
| `scw/lexer.py` | Project 2 lexer (token regexes unchanged), plus the `lex()` entry point for the parser |
| `scw/parser.py` | CFG (in the docstring), AST classes, recursive-descent parser |
| `scw/interpreter.py` | Symbol table, statement execution, expression evaluation |
| `scw/errors.py` | Error classes, one per stage |
| `scw/tree.py` | Rebuilds the BNF parse tree from the AST and writes Graphviz DOT |
| `run_tests.py` | Test runner |
| `tests/` | 22 test programs |
| `examples/` | Programs used for the parse-tree figures |
| `docs/` | Team report, parse trees, charter, templates, video outline and script |
| `project2/` | Original Project 2 lexer submission (code, tests, outputs, DFA diagrams, report) |

## Mini-SCW summary
- Statements: `INTEGER x = expr;`, `x = expr;`, `PRINT expr;`, and `IF (cond) { ... } ELSE { ... }` (ELSE is required).
- Expressions: integers, variables, `+ - * /` (`*` and `/` first, all left-associative), and parentheses.
- Conditions: `expr relop expr`, where relop is one of `== != < > <= >=`.
- Semantics: one global scope; variables must be declared before use; redeclaring a variable is an error. Division truncates toward zero, and dividing by zero is a runtime error. Integers have no size limit (Python `int`).
- Extensions beyond the core subset: `WHILE (cond) { ... }`, unary minus (`-x`), and an optional execution-step safety limit.

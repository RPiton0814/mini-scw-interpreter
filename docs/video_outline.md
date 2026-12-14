# Demo Video Outline (5–7 minutes, presented by Rod Piton)

Solo project, so Rod presents every section. Run every command from the `Project3/` folder.
Explain what each line of output means. Don't just run the commands.

| Time | Section | What to say | Command |
|---|---|---|---|
| 0:00–0:30 | Intro | Name, course, project. One sentence on the pipeline: source → lexer → tokens → parser → syntax tree → interpreter → output. Mention that this was a solo project built with AI assistance (see the report's AI disclosure). | (title slide or README) |
| 0:30–1:15 | Lexer reuse | Show that the lexer is my Project 2 lexer with the same token regexes. The only additions are `lex()`, comment removal, an EOF token, and stopping on lexical errors. Point out the line/column on each token. | `diff project2/scw_lexer.py scw/lexer.py` then `python3 scw_run.py --tokens tests/01_basic_execution.scw` |
| 1:15–2:30 | CFG and precedence | The grammar's layers (`expr` → `term` → `factor`) make `*` and `/` bind tighter than `+` and `-`. Left recursion makes them left-associative, and the parser turns that into a loop. Show the parse-tree figure and the `parse_expr` loop in `scw/parser.py`. | `python3 scw_run.py tests/02_example_a_precedence.scw` (prints 13), then `python3 scw_run.py tests/04_arithmetic.scw`; show `docs/diagrams/parse_tree_expr.png` |
| 2:30–3:30 | Control flow and symbol table | IF/ELSE (ELSE is required) and nested conditions. Everything shares one global symbol table: variables must be declared before use, and redeclaring is an error. | `python3 scw_run.py tests/05_control_flow.scw`, then `python3 scw_run.py tests/22_nested_control_flow.scw` |
| 3:30–4:30 | Errors 1 and 2: lexical and syntax | A lexical error (exit 1) or a syntax error (exit 2) means nothing runs. Read out the line/column in the message and explain which stage caught it and why. | `python3 scw_run.py tests/07_lexical_malformed_number.scw`, then `python3 scw_run.py tests/08_syntax_missing_semicolon.scw` |
| 4:30–5:30 | Error 3: runtime | Division by zero is caught while the program runs (exit 3), and output printed before the error is kept. No grammar can catch this, because it depends on values, not structure. Mention the conditional-declaration case. | `python3 scw_run.py tests/14_runtime_div_zero.scw`, then `python3 scw_run.py tests/19_conditional_declaration.scw` |
| 5:30–6:30 | Testing, a bug, and halting | Run the full test suite (22/22 pass). Tell one real bug from the debugging log: printing very large numbers crashed, and `set_int_max_str_digits(0)` fixed it (test 16). The step limit is a safety stop, not a proof that the program never halts. | `python3 run_tests.py`, `python3 scw_run.py tests/16_boundary_big_integers.scw`, `python3 scw_run.py tests/18_safety_step_limit.scw` |
| 6:30–7:00 | Wrap-up | One limitation (e.g. no functions or local scopes, and Python's recursion limit on very deep nesting). One thing I learned. | — |

## Checklist before recording
- [ ] Terminal font is large enough to read in the video.
- [ ] `python3 run_tests.py` shows 22/22 on this machine.
- [ ] `docs/diagrams/parse_tree_expr.png` and `scw/parser.py` are open and ready to show.
- [ ] Total time is 5–7 minutes; do a timed practice run.

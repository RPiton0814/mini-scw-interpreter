# Demo Video Outline (5–7 minutes, every member speaks)

| Time | Speaker | Content | Command |
|---|---|---|---|
| 0:00–0:45 | [Member 1] | The pipeline (lexer → parser → interpreter) and which Project 2 lexer we reused and changed | `python3 scw_run.py --tokens tests/01_basic_execution.scw` |
| 0:45–2:15 | [Member 2] | The CFG: how precedence and associativity come from the grammar. Show Figure 2 and the `parse_expr` loop | `python3 scw_run.py tests/02_example_a_precedence.scw` (prints 13), `tests/04_arithmetic.scw` |
| 2:15–3:15 | [Member 3] | IF/ELSE, nested conditions, the global symbol table | `tests/05_control_flow.scw`, `tests/22_nested_control_flow.scw` |
| 3:15–4:45 | [Member 1] | Error case 1 (lexical) and error case 2 (syntax): nothing runs | `tests/07_lexical_malformed_number.scw`, `tests/08_syntax_missing_semicolon.scw` |
| 4:45–5:45 | [Member 2] | Error case 3 (runtime): output before the error is kept. Mention the conditional-declaration case | `tests/14_runtime_div_zero.scw`, `tests/19_conditional_declaration.scw` |
| 5:45–6:45 | [Member 3] | Test runner (22/22), one bug from the debugging log, and the step limit as a safety limit (not a halting proof) | `python3 run_tests.py`, `tests/18_safety_step_limit.scw` |

Tip: explain what each line of output means. Don't just run the commands.

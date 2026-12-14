# Individual FCAR: Algorithm Behavior Analysis (worksheet)

**Write the analysis yourself.** The assignment requires these answers to be your own
work, graded separately from the team project. This worksheet only collects the
**evidence** (the inputs and the actual results the interpreter gave) so you can
write the analysis. Feel free to pick different tests. Ideally each teammate analyzes
different cases.

For each case, write in your own words:
1. **Input characteristic / condition / assumption changed:** what is different about this input compared with a normal program?
2. **Predicted result:** what you expected *before* running it, and why.
3. **Actual result:** what happened (evidence below).
4. **Responsible stage/algorithm and why:** lexer (regex/DFA, maximal munch), parser (CFG, recursive descent, lookahead), or interpreter (symbol table, evaluation order, truncating division). Explain *why that stage* is the one that reacts.
5. **What it shows about the limits or assumptions:** what the implementation assumes, and where it would behave differently.

Useful options for collecting evidence: `--tokens` (lexer output), `--ast` (parser output), `--tree` (parse tree).

---

## Case 1: a successful program
Suggested: `tests/01_basic_execution.scw` (or 02 / 04)
```
INTEGER a = 5;
INTEGER b = a;
PRINT a;
a = 12;
PRINT a;
PRINT a + b;
```
Actual result: prints `5`, `12`, `17`; exit 0.

- Characteristic changed:
- Predicted result:
- Responsible stage and why:
- Limits/assumptions shown:

## Case 2: a lexical or syntax error
Suggested: `tests/07_lexical_malformed_number.scw` (or 08 / 09 / 20)
```
INTEGER pi = 3.14.15;
INTEGER cat = 9lives;
```
Actual result:
```
LEXICAL ERROR (2 found; program not run):
  line 6, col 14: Illegal number format (multiple decimal points): '3.14.15'
  line 7, col 15: Illegal number format (letters attached to number): '9lives'
```
Exit 1.

- Characteristic changed:
- Predicted result:
- Responsible stage and why:
- Limits/assumptions shown:

## Case 3: a semantic/runtime error
Suggested: `tests/14_runtime_div_zero.scw` (or 12 / 13 / 19)
```
INTEGER a = 100;
INTEGER b = a - 2 * 50;
PRINT a / 2;
PRINT a / b;
PRINT 999;
```
Actual result: prints `50`, then `RUNTIME ERROR: line 10, col 9: division by zero`; exit 3; `PRINT 999` never runs.

- Characteristic changed:
- Predicted result:
- Responsible stage and why:
- Limits/assumptions shown:

## Case 4: control flow or nested expressions
Suggested: `tests/22_nested_control_flow.scw` (or 04 / 05 / 21)
```
INTEGER i = 1;
WHILE (i <= 6) {
    IF (i - (i / 6) * 6 == 0) {
        PRINT 600;
    } ELSE {
        IF ((i - (i / 2) * 2) == 0) {
            PRINT 200;
        } ELSE {
            IF (i - ((i / 3) * 3) == 0) { PRINT 300; } ELSE { PRINT i; }
        }
    }
    i = i + 1;
}
```
Actual result: prints `1`, `200`, `300`, `200`, `5`, `600`; exit 0.

- Characteristic changed:
- Predicted result:
- Responsible stage and why:
- Limits/assumptions shown:

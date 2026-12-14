Individual FCAR: Algorithm Behavior Analysis (Worksheet)

## Case 1: a successful program
Input (`tests/01_basic_execution.scw`):
INTEGER a = 5;
INTEGER b = a;
PRINT a;
a = 12;
PRINT a;
PRINT a + b;

Actual result: prints `5`, `12`, `17`; exit 0.

- **Characteristic changed:** Baseline valid program testing sequential execution, variable initialization from another variable (`INTEGER b = a;`), state mutation via reassignment (`a = 12;`), and arithmetic addition (`a + b`) with no lexical, syntax, or runtime violations.
- **Predicted result:** Before running, I expected the program to print `5`, `12`, and `17` on separate lines and exit with status `0`. Initializing `b` from `a` copies the integer value `5` into `b`, so reassigning `a` to `12` afterward updates `a` independently while keeping `b` equal to `5` (`12 + 5 = 17`).
- **Responsible stage and why:** All three stages succeed in order, with the **Interpreter (symbol table and sequential statement evaluator)** producing the final behavior. The lexer converts the source text into valid tokens, the recursive-descent parser confirms the statement sequence matches the CFG, and the interpreter walks the statements top-to-bottom—storing `a -> 5` and `b -> 5` in the global symbol table, overwriting `a -> 12` on reassignment, and evaluating `a + b` by looking up both current values.
- **Limits/assumptions shown:** Demonstrates pass-by-value variable semantics within a single global scope. The implementation assumes variables hold independent signed integers rather than references to other variables, and that statements execute strictly top-to-bottom.

---

## Case 2: a lexical or syntax error
Input (`tests/07_lexical_malformed_number.scw`):
INTEGER pi = 3.14.15;
INTEGER cat = 9lives;

Actual result:
LEXICAL ERROR (2 found; program not run):
line 6, col 14: Illegal number format (multiple decimal points): '3.14.15'
line 7, col 15: Illegal number format (letters attached to number): '9lives'

Exit 1.

- **Characteristic changed:** Replaces valid integer literals with malformed numeric sequences: a number containing multiple decimal points (`3.14.15`) and a digit sequence immediately attached to letters (`9lives`).
- **Predicted result:** I predicted the program would be rejected during lexical analysis before reaching the parser or interpreter, reporting two lexical errors with line and column numbers and exiting with code `1`.
- **Responsible stage and why:** The **Lexer (DFA / maximal munch scanner)** is responsible. Using maximal munch, the lexer scans the full contiguous invalid sequences (`3.14.15` and `9lives`) rather than splitting them into partial valid tokens, matches them against its illegal-number error categories, records both errors with exact line/column metadata, and aborts the pipeline prior to parsing.
- **Limits/assumptions shown:** Shows that Mini-SCW supports integer literals only (rejecting decimals/floats) and forbids identifiers starting with digits. Because the lexer explicitly catches malformed numbers instead of splitting `9lives` into `9` and `lives`, errors are caught accurately at the character level rather than cascading into misleading parser syntax errors.

---

## Case 3: a semantic/runtime error
Input (`tests/14_runtime_div_zero.scw`):
INTEGER a = 100;
INTEGER b = a - 2 * 50;
PRINT a / 2;
PRINT a / b;
PRINT 999;

Actual result: prints `50`, then `RUNTIME ERROR: line 10, col 9: division by zero`; exit 3; `PRINT 999` never runs.

- **Characteristic changed:** The zero divisor in `PRINT a / b;` is not a literal `0`, but a variable (`b`) whose runtime value evaluates to `0` (`100 - 2 * 50`) due to operator precedence (`*` evaluated before `-`).
- **Predicted result:** I expected `PRINT a / 2;` to execute and print `50`, followed immediately by a runtime division-by-zero error on `PRINT a / b;` that halts execution with exit code `3` before `PRINT 999;` can execute.
- **Responsible stage and why:** The **Interpreter (expression evaluator and operator precedence execution)** is responsible. Both `a / 2` and `a / b` are lexically valid tokens and syntactically valid `Term / Factor` productions in the CFG, so the parser accepts the entire program. During execution, the interpreter evaluates `2 * 50` before subtracting from `a`, storing `b = 0` in the symbol table; when `PRINT a / b` evaluates its divisor to `0`, the interpreter catches the zero denominator before performing division.
- **Limits/assumptions shown:** Illustrates the separation between static syntax validation and dynamic runtime semantics: the parser checks grammatical structure (`expression / expression`), not variable values. It also demonstrates fail-fast sequential execution—outputs prior to the error (`50`) still occur, while statements after the fault (`PRINT 999;`) never run.

---

## Case 4: control flow or nested expressions
Input (`tests/22_nested_control_flow.scw`):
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

Actual result: prints `1`, `200`, `300`, `200`, `5`, `600`; exit 0.

- **Characteristic changed:** Combines a `WHILE` loop, three levels of nested `IF`/`ELSE` branches, and nested integer-division expressions (`i - (i / k) * k`) to simulate modulo divisibility checks (`i % k == 0`) without a built-in modulo operator.
- **Predicted result:** Across iterations `i = 1` through `6`, I expected the cascading `IF`/`ELSE` checks to print `1` (not divisible by 6, 2, or 3), `200` (divisible by 2), `300` (divisible by 3), `200` (divisible by 2), `5` (not divisible by 6, 2, or 3), and `600` (matches the outermost `i % 6 == 0` condition first and skips the `ELSE` branches for 2 and 3), exiting with code `0`.
- **Responsible stage and why:** Both the **Recursive-Descent Parser (recursive grammar rules for blocks and parenthesized expressions)** and the **Interpreter (truncating integer division and conditional branching)** are responsible. The parser handles arbitrarily nested `{ ... }` blocks and parenthesized sub-expressions through mutual recursion in the CFG. At runtime, integer division truncates toward zero (e.g., for `i = 5`, `5 / 2` evaluates to `2`, making `5 - 2 * 2 = 1 != 0`), and the interpreter executes only the selected branch of each `IF`/`ELSE` while updating `i` in the global symbol table.
- **Limits/assumptions shown:** Demonstrates how truncating integer division enables remainder arithmetic (`i - (i / k) * k`) and how recursive descent supports arbitrary block/expression nesting depth (limited only by host call-stack depth). Because all variables share one global scope, updates inside nested blocks (`i = i + 1`) directly mutate the outer loop variable, and any loop whose condition never becomes false would run indefinitely unless stopped by an optional step-count safety cutoff[cite: 1].
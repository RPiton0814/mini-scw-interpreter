# Demo Video Script (Rod Piton, about 6½ minutes)

How to use this: the **Say** text is what you speak. Read it naturally and put it in your own words.
Copy each **Run** line into the terminal. **You'll see** shows the expected output so nothing
surprises you. Start in the `Project3/` folder:

```bash
cd ~/Claude/Project3
clear
```

The scripts are executable, so `./scw_run.py` works directly. If you ever get "Permission denied",
run `chmod +x scw_run.py run_tests.py` once, or put `python3` in front (`python3 scw_run.py ...`).

---

## 1. Intro (0:00–0:30)

**Say:**
"Hi, I'm Rod Piton, and this is my Project 3 for ECCS 4431, a Mini-SCW interpreter. I worked on it
solo, with AI assistance that's disclosed in the report. The interpreter has three stages. The lexer
turns source text into tokens. The parser checks those tokens against a context-free grammar and
builds a syntax tree. The interpreter walks that tree and runs the program."

---

## 2. Reusing the Project 2 lexer (0:30–1:15)

**Run:**
```bash
diff project2/scw_lexer.py scw/lexer.py | head -40
```
**You'll see:** only the comment at the top changes, plus new code at the bottom (`LexicalError` and `lex()`).

**Say:**
"The lexer is my Project 2 lexer. This diff compares the original with the Project 3 version. The token
regular expressions didn't change at all. I only added a `lex()` function. It removes comments, adds an
end-of-file token, and stops the program if there's any lexical error."

**Run:**
```bash
./scw_run.py --tokens tests/01_basic_execution.scw
```
**You'll see:** a token list (`INTEGER Keyword [line 7, col 1]`, …), then `5`, `12`, `17`.

**Say:**
"With `--tokens` you can see the token stream the parser gets. Every token has a type and its line and
column, which is how the error messages later can point to the exact spot. The program prints 5,
then 12 after `a` is reassigned, then 17, because `a + b` is 12 plus 5."

---

## 3. Grammar and precedence (1:15–2:30)

**Run:**
```bash
cat tests/02_example_a_precedence.scw
./scw_run.py tests/02_example_a_precedence.scw
```
**You'll see:** `13`

**Say:**
"This is Example A from the handout: `x + 3 * (y + 1)` with x = 4 and y = 2. It prints 13, so the
multiplication happened before the addition. The interpreter doesn't have a precedence table. The grammar
creates the precedence. An *expr* is terms joined by plus or minus, a *term* is factors joined by times or
divide, and a *factor* is a number, a variable, or a parenthesized expression. Times and divide sit lower
in the parse tree, so they're evaluated first."

*(Show `docs/diagrams/parse_tree_expr.png`, then `parse_expr` in `scw/parser.py`.)*

**Say:**
"The grammar rules are left-recursive, which makes the operators left-associative. A recursive-descent
parser can't call itself on the left forever, so `parse_expr` turns that rule into a loop that builds
the tree from left to right."

**Run:**
```bash
./scw_run.py tests/04_arithmetic.scw
```
**You'll see:** `11 3 2 10 -7 3 -3 -3 3 0 -6 21` (one per line)

**Say:**
"This test checks that. The second line is 8 minus 3 minus 2, which gives 3, so it was grouped from the
left; grouping from the right would give 7. Division truncates toward zero, so negative 7 divided by 2
gives negative 3, not negative 4."

---

## 4. Control flow and the symbol table (2:30–3:30)

**Run:**
```bash
./scw_run.py tests/05_control_flow.scw
```
**You'll see:** `1 20 300 1 1 1 1 1 1 99`

**Say:**
"This test covers IF and ELSE. ELSE is required in my grammar. It runs true and false branches, a nested
IF three levels deep, and all six comparison operators. The last line prints 99 from a variable that was
declared *inside* an IF block. That works because Mini-SCW has one global symbol table, so the variable
is still visible after the block."

**Run:**
```bash
./scw_run.py tests/22_nested_control_flow.scw
```
**You'll see:** `1 200 300 200 5 600`

**Say:**
"This one puts IF-ELSE three levels deep inside a WHILE loop and classifies the numbers 1 through 6.
WHILE is an extension beyond the required subset."

---

## 5. Lexical and syntax errors (3:30–4:30)

**Run:**
```bash
./scw_run.py tests/07_lexical_malformed_number.scw; echo "exit code: $?"
```
**You'll see:**
```
LEXICAL ERROR (2 found; program not run):
  line 6, col 14: Illegal number format (multiple decimal points): '3.14.15'
  line 7, col 15: Illegal number format (letters attached to number): '9lives'
exit code: 1
```

**Say:**
"First, a lexical error. `3.14.15` and `9lives` aren't valid number tokens. Because of maximal munch,
the lexer reads each one as a single bad token instead of splitting it up, so it reports both with their
line and column. The program never reaches the parser, and the exit code is 1."

**Run:**
```bash
./scw_run.py tests/08_syntax_missing_semicolon.scw; echo "exit code: $?"
```
**You'll see:** `SYNTAX ERROR (program not run): line 6, col 15: missing ';' at the end of the declaration (found 'PRINT' instead)`, and `exit code: 2`

**Say:**
"Second, a syntax error. Every token here is valid, so the lexer accepts the file. But the grammar says a
declaration ends with a semicolon, so the parser rejects it. It points to the end of line 6 where the
semicolon is missing, not to the PRINT on the next line. Nothing runs, and the exit code is 2."

---

## 6. Runtime errors (4:30–5:30)

**Run:**
```bash
cat tests/14_runtime_div_zero.scw
./scw_run.py tests/14_runtime_div_zero.scw; echo "exit code: $?"
```
**You'll see:** `50`, then `RUNTIME ERROR: line 10, col 9: division by zero`, then `exit code: 3`

**Say:**
"Third, a runtime error. `b` is 100 minus 2 times 50, which is zero, so `a / b` divides by zero. No
grammar can catch this, because it depends on a value, not on the program's structure. The parser accepts
it and the interpreter catches it while running. Notice the 50 printed before the error is kept, and the
PRINT 999 after it never runs."

**Run:**
```bash
./scw_run.py tests/19_conditional_declaration.scw; echo "exit code: $?"
```
**You'll see:** `0`, then `RUNTIME ERROR: line 11, col 7: use of undeclared variable 'bonus'`

**Say:**
"A trickier case. `bonus` is only declared inside the IF branch, but that branch doesn't run, so `bonus`
never exists. Whether a variable is declared depends on which branch runs, so it's checked at runtime."

---

## 7. Testing, a real bug, and halting (5:30–6:15)

**Run:**
```bash
./run_tests.py
```
**You'll see:** a PASS line for each test, ending with `22 of 22 tests passed`

**Say:**
"The test runner runs all 22 tests. Each test file states its prediction and expected output in its header,
and the runner compares them with the real output. Every result is recorded in `test_results.md`."

"One real bug I hit: Python refuses to print integers with more than 4300 digits, so printing a huge
number crashed. The crash also exited with code 1, so it looked like a lexical error, which was misleading.
I fixed it with `sys.set_int_max_str_digits(0)` and added a catch-all, so internal bugs exit with code 6.
Test 16 checks this."

**Run:**
```bash
./scw_run.py --max-steps 1000 tests/18_safety_step_limit.scw; echo "exit code: $?"
```
**You'll see:** `SAFETY LIMIT: … execution stopped after 1000 steps (safety limit, NOT a proof that the program never halts …)` and `exit code: 4`

**Say:**
"Last, an infinite loop. With WHILE, a program can run forever, and by the halting problem no
interpreter can decide that in general. So this is a safety limit: it stops after a set number of steps.
It isn't proof that the program would never halt, which the message says."

---

## 8. Wrap-up (6:15–6:40)

**Say:**
"Two limitations. There are no functions or local scopes. And because the parser is recursive, extremely
deep nesting, around 320 levels of parentheses, hits Python's recursion limit. The interpreter reports
that as an implementation limit instead of crashing. The biggest thing I learned is how each stage can
only reject what it has information about: the lexer sees characters, the parser sees structure, and
only the interpreter sees values. Thanks for watching."

---

### Before recording
- Make the terminal font large, and run `clear` between sections if the screen gets crowded.
- Have `docs/diagrams/parse_tree_expr.png` and `scw/parser.py` (at `parse_expr`) open in another window.
- Do one timed practice run. The target is 5–7 minutes.

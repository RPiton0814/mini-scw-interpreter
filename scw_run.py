#!/usr/bin/env python3
"""
Mini-SCW interpreter - ECCS 4431 Project 3 (The Wizard's Workshop)

Usage:
    python3 scw_run.py program.scw                 run a program
    python3 scw_run.py --tokens program.scw        also show the token stream
    python3 scw_run.py --ast program.scw           also show the syntax tree
    python3 scw_run.py --tree out.dot program.scw  write the BNF parse tree (Graphviz)
    python3 scw_run.py --max-steps N program.scw   safety limit (default 1000000, 0 = off)

Pipeline:  source file -> lexer (regex/DFA) -> token stream
                       -> recursive-descent parser (CFG) -> syntax tree
                       -> interpreter (symbol table) -> output

Exit status: 0 success, 1 lexical error, 2 syntax error, 3 runtime error,
             4 safety step limit or implementation limit reached,
             5 could not read the file,
             6 internal interpreter error (a bug in this program, not in yours).
"""

import argparse
import pprint
import sys
import traceback

from scw.lexer import lex, LexicalError
from scw.parser import parse
from scw.interpreter import Interpreter
from scw.errors import SCWSyntaxError, SCWRuntimeError, StepLimitExceeded
from scw import tree


# Python 3.11+ refuses to turn integers with more than 4300 digits into text
# (a guard against slow conversions).  SCW integers are unbounded, so PRINT must
# be able to show any value the program computes.  See test 16 / debugging log.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run a Mini-SCW program.")
    ap.add_argument("file")
    ap.add_argument("--tokens", action="store_true", help="print the token stream")
    ap.add_argument("--ast", action="store_true", help="print the syntax tree")
    ap.add_argument("--tree", metavar="DOT_FILE", help="write the BNF parse tree as Graphviz DOT")
    ap.add_argument("--max-steps", type=int, default=1_000_000,
                    help="safety limit on executed steps (0 disables it)")
    args = ap.parse_args(argv)

    try:
        with open(args.file, encoding="utf-8") as f:
            source = f.read()
    except OSError as e:
        print(f"Cannot read '{args.file}': {e}", file=sys.stderr)
        return 5

    stage = "lexical analysis"
    try:
        tokens = lex(source)
        if args.tokens:
            print("--- tokens ---")
            for t in tokens:
                sub = f" ({t.subtype})" if t.subtype and t.type != "Keyword" else ""
                print(f"  {t.lexeme:<12} {t.type}{sub}  [line {t.line}, col {t.col}]")
            print("--- end tokens ---")

        stage = "parsing"
        program = parse(tokens)
        if args.ast:
            print("--- syntax tree ---")
            pprint.pprint(program, width=100)
            print("--- end syntax tree ---")
        if args.tree:
            with open(args.tree, "w", encoding="utf-8") as f:
                f.write(tree.to_dot(tree.program_tree(program), title=args.file))

        stage = "execution"
        Interpreter(out=print, max_steps=args.max_steps).run(program)
        return 0

    except LexicalError as e:
        print(f"LEXICAL ERROR ({len(e.errors)} found; program not run):", file=sys.stderr)
        for line in str(e).splitlines():
            print("  " + line, file=sys.stderr)
        return 1
    except SCWSyntaxError as e:
        print(f"SYNTAX ERROR (program not run): {e}", file=sys.stderr)
        return 2
    except SCWRuntimeError as e:
        print(f"RUNTIME ERROR: {e}", file=sys.stderr)
        return 3
    except StepLimitExceeded as e:
        print(f"SAFETY LIMIT: {e}", file=sys.stderr)
        return 4
    except RecursionError:
        # The parser and interpreter are recursive (one Python call per grammar
        # level), so extremely deep nesting exhausts Python's call stack.
        print(f"IMPLEMENTATION LIMIT during {stage}: the program is nested too deeply "
              f"for this interpreter (Python recursion limit {sys.getrecursionlimit()}; "
              f"roughly 320 levels of parentheses). The program may still be valid "
              f"Mini-SCW.", file=sys.stderr)
        return 4
    except Exception:
        # Never let an interpreter bug look like an error in the SCW program.
        print(f"INTERNAL ERROR during {stage} (a bug in the interpreter):", file=sys.stderr)
        traceback.print_exc()
        return 6


if __name__ == "__main__":
    sys.exit(main())

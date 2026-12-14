#!/usr/bin/env python3
"""
DFA cross-check for the SCW lexer ("Do these represent the same language?").

The DFAs drawn in diagrams/ are encoded here as explicit transition tables and
simulated character by character.  For each token type we compare the DFA
against the regular expression used in scw_lexer.py on:
  1. hand-picked test strings (including tricky ones), and
  2. EVERY string up to length 5 over a small alphabet (exhaustive check).
If the two representations ever disagree, the mismatching string is printed.

Usage:  python3 dfa_check.py
"""

import itertools
import re

# Character classes used as DFA input symbols
def cclass(c):
    if c.isascii() and c.isalpha():
        return "letter"
    if c.isascii() and c.isdigit():
        return "digit"
    if c == "_":
        return "underscore"
    if c == ".":
        return "dot"
    return c  # operators/symbols are their own input symbol


class DFA:
    def __init__(self, name, start, accept, delta):
        self.name, self.start, self.accept, self.delta = name, start, accept, delta

    def run(self, s, trace=False):
        q = self.start
        path = [q]
        for c in s:
            q = self.delta.get((q, cclass(c)))
            if q is None:           # missing transition = implicit dead state
                path.append("dead")
                if trace:
                    print("   ", " -> ".join(path))
                return False, None
            path.append(q)
        if trace:
            print("   ", " -> ".join(path))
        return q in self.accept, self.accept.get(q)


# --- Identifier:  [A-Za-z][A-Za-z0-9_]* -------------------------------------
IDENT = DFA("Identifier", "q0", {"q1": "Identifier"}, {
    ("q0", "letter"): "q1",
    ("q1", "letter"): "q1",
    ("q1", "digit"): "q1",
    ("q1", "underscore"): "q1",
})

# --- Number:  [0-9]+  (Integer)  |  [0-9]+\.[0-9]+  (Float) ------------------
NUMBER = DFA("Number", "q0", {"q1": "Integer", "q3": "Float"}, {
    ("q0", "digit"): "q1",
    ("q1", "digit"): "q1",
    ("q1", "dot"): "q2",      # q2 = saw "digits." -- NOT accepting
    ("q2", "digit"): "q3",
    ("q3", "digit"): "q3",
})

# --- Operators: + - * / = == != < > <= >= & || ! ------------------------------
OPERATOR = DFA("Operator", "q0", {
    "qArith": "Arithmetic", "qEq": "Assignment", "qEqEq": "Relational",
    "qLt": "Relational", "qGt": "Relational", "qLe": "Relational",
    "qGe": "Relational", "qNot": "Boolean", "qNe": "Relational",
    "qAnd": "Boolean", "qOr": "Boolean",
}, {
    ("q0", "+"): "qArith", ("q0", "-"): "qArith",
    ("q0", "*"): "qArith", ("q0", "/"): "qArith",
    ("q0", "="): "qEq",  ("qEq", "="): "qEqEq",
    ("q0", "<"): "qLt",  ("qLt", "="): "qLe",
    ("q0", ">"): "qGt",  ("qGt", "="): "qGe",
    ("q0", "!"): "qNot", ("qNot", "="): "qNe",
    ("q0", "&"): "qAnd",
    ("q0", "|"): "qBar", ("qBar", "|"): "qOr",   # qBar (lone |) NOT accepting
})

# --- Symbols ------------------------------------------------------------------
SYMBOL = DFA("Symbol", "q0", {"q1": "Symbol"},
             {("q0", c): "q1" for c in "(){};"})

# --- Comment:  //[^\n]*  ------------------------------------------------------
class CommentDFA(DFA):
    def run(self, s, trace=False):
        q = "q0"
        for c in s:
            if q == "q0" and c == "/": q = "q1"
            elif q == "q1" and c == "/": q = "q2"
            elif q == "q2" and c != "\n": q = "q2"
            else: return False, None
        return q == "q2", ("Comment" if q == "q2" else None)

COMMENT = CommentDFA("Comment", "q0", {"q2": "Comment"}, {})

# Regexes copied from scw_lexer.TOKEN_SPEC (anchored with fullmatch)
REGEXES = {
    "Identifier": re.compile(r"[A-Za-z][A-Za-z0-9_]*"),
    "Number":     re.compile(r"[0-9]+\.[0-9]+|[0-9]+"),
    "Operator":   re.compile(r"==|!=|<=|>=|<|>|\|\||&|!|=|[+\-*/]"),
    "Symbol":     re.compile(r"[(){};]"),
    "Comment":    re.compile(r"//[^\n]*"),
}

CASES = {
    IDENT:    ["x", "y1", "total_sum", "counter", "a_", "_a", "1x", "x.y", "", "Z9_9"],
    NUMBER:   ["10", "45.67", "0", "0.0", "12.", ".5", "1.2.3", "007", "3.x", ""],
    OPERATOR: ["==", "<=", ">=", "!=", "||", "=<", "=>", "|", "&&", "!", "+", "==="],
    SYMBOL:   ["(", ")", "{", "}", ";", "[", "()"],
    COMMENT:  ["//", "// hi", "//x // y", "/", "/ /", "//a\nb"],
}

ALPHABETS = {
    IDENT:    "aZ0_.",
    NUMBER:   "09.a",
    OPERATOR: "=<>!|&+",
    SYMBOL:   "(){};[",
    COMMENT:  "/ a\n",
}


def main():
    total_mismatch = 0
    for dfa, cases in CASES.items():
        rx = REGEXES[dfa.name]
        print(f"\n=== {dfa.name}   regex: {rx.pattern}")
        for s in cases:
            d_ok, d_kind = dfa.run(s)
            r_ok = rx.fullmatch(s) is not None
            flag = "agree" if d_ok == r_ok else "MISMATCH"
            label = f"accept ({d_kind})" if d_ok else "reject"
            print(f"  {s!r:<12} DFA: {label:<24} regex: {'accept' if r_ok else 'reject':<7} {flag}")
            if d_ok != r_ok:
                total_mismatch += 1

        # exhaustive check: every string of length 0..5 over a small alphabet
        checked = 0
        for n in range(6):
            for tup in itertools.product(ALPHABETS[dfa], repeat=n):
                s = "".join(tup)
                checked += 1
                if dfa.run(s)[0] != (rx.fullmatch(s) is not None):
                    print(f"  MISMATCH on exhaustive string {s!r}")
                    total_mismatch += 1
        print(f"  exhaustive check: {checked} strings over {ALPHABETS[dfa]!r}, length <= 5")

    print("\nSample state trace for NUMBER on '45.67':")
    NUMBER.run("45.67", trace=True)
    print("Sample state trace for NUMBER on '12.' (rejected, ends in non-accepting q2):")
    NUMBER.run("12.", trace=True)

    print(f"\nTOTAL MISMATCHES: {total_mismatch}")
    return 1 if total_mismatch else 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
SCW (Simple Code called Wizard) Lexical Analyzer
ECCS 4431 - Theory of Computation - Project 2, reused in Project 3

Project 3 changes (the token regexes in TOKEN_SPEC are unchanged):
  * lex() is the entry point for the parser.  It drops comments, appends an
    EOF token, and raises LexicalError listing EVERY lexical error, so a
    program with a bad token never reaches the parser or the interpreter.
  * The Project 2 command-line tool still works:
        python3 -m scw.lexer <source_file.scw>

The lexer reads SCW source code from a file, splits it into tokens using one
"master" regular expression built from the individual token regexes, and
prints every token with its type, line, and column.  Lexical errors are
reported with a broad category, and a token-count summary is printed at the end.
"""

import re
import sys
from collections import Counter, namedtuple

Token = namedtuple("Token", "type subtype lexeme line col")

KEYWORDS = {"IF", "ELSE", "WHILE", "PRINT", "INTEGER", "FLOAT", "GET"}

# ---------------------------------------------------------------------------
# Token specification.
#
# Each entry is (group_name, regex).  They are combined into ONE regex using
# alternation, so ORDER MATTERS: Python's regex engine tries alternatives left
# to right and takes the first one that matches at the current position.  To
# get "maximal munch" (longest match) behaviour we therefore list:
#   * comments before the '/' operator           ( //  before  / )
#   * numbers before the catch-all invalid character ( .5 is a bad number,
#     not an invalid '.' followed by 5 )
#   * two-character operators before one-char    ( == <= >= != || before = < > ! )
#   * known-bad operator sequences before good   ( =< => before = )
# ---------------------------------------------------------------------------
TOKEN_SPEC = [
    # Single-line comment: // through end of line (not counted as a token)
    ("COMMENT",       r"//[^\n]*"),

    # ---- Numbers -----------------------------------------------------------
    # The scanner first grabs the longest "number-like" run: anything that
    # starts with a digit (or a '.' followed by a digit) and continues with
    # digits, dots, letters or underscores.  The run is then checked against
    # the real number regexes in classify_number():
    #     Integer:  [0-9]+          Float:  [0-9]+\.[0-9]+
    # If neither matches the WHOLE run, it is an illegal number.  This keeps
    # "1.5.5", "5..5" or "2.f" as ONE error instead of several fragments.
    ("NUMBER",        r"\.?[0-9][0-9A-Za-z_.]*"),

    # ---- Identifiers / keywords -------------------------------------------
    # Grammar: starts with a letter, followed by letters, digits, underscores.
    ("WORD",          r"[A-Za-z][A-Za-z0-9_]*"),
    # Identifier that starts with an underscore is not allowed in SCW
    ("ERR_IDENT",     r"_[A-Za-z0-9_]*"),

    # ---- Operator errors (must come before valid operators) ---------------
    # =< and => are "backwards" relational operators; && and a lone | are
    # C-style boolean operators that SCW does not define.
    ("ERR_OP",        r"=<|=>|&&|\|(?!\|)"),

    # ---- Operators (two-character first) ----------------------------------
    ("RELATIONAL",    r"==|!=|<=|>=|<|>"),
    ("BOOLEAN",       r"\|\||&|!"),
    ("ASSIGNMENT",    r"="),
    ("ARITHMETIC",    r"[+\-*/]"),

    # ---- Symbols ------------------------------------------------------------
    ("SYMBOL",        r"[(){};]"),

    # ---- Layout / catch-all ----------------------------------------------
    ("NEWLINE",       r"\n"),
    ("WHITESPACE",    r"[ \t\r]+"),
    ("ERR_CHAR",      r"."),     # anything else is an invalid character
]

MASTER_RE = re.compile("|".join(f"(?P<{name}>{rx})" for name, rx in TOKEN_SPEC))

# group name -> (token type, subtype)
TYPE_MAP = {
    "COMMENT":          ("Comment",    "Single-line"),
    "RELATIONAL":       ("Operator",   "Relational"),
    "BOOLEAN":          ("Operator",   "Boolean"),
    "ASSIGNMENT":       ("Operator",   "Assignment"),
    "ARITHMETIC":       ("Operator",   "Arithmetic"),
    "SYMBOL":           ("Symbol",     None),          # filled in below
    "ERR_IDENT":        ("Error", "Invalid identifier (must start with a letter)"),
    "ERR_OP":           ("Error", "Invalid operator"),
    "ERR_CHAR":         ("Error", "Invalid character"),
}

SYMBOL_NAMES = {
    "(": "Left parenthesis", ")": "Right parenthesis",
    "{": "Left brace",       "}": "Right brace",
    ";": "Semicolon",
}


INTEGER_RE = re.compile(r"[0-9]+")
FLOAT_RE = re.compile(r"[0-9]+\.[0-9]+")


def classify_number(lexeme):
    """Return (type, subtype) for a number-like run of characters."""
    if INTEGER_RE.fullmatch(lexeme):
        return "Number", "Integer"
    if FLOAT_RE.fullmatch(lexeme):
        return "Number", "Float"
    if lexeme.count(".") > 1:
        reason = "multiple decimal points"
    elif re.search(r"[A-Za-z_]", lexeme):
        reason = "letters attached to number"
    elif lexeme.startswith("."):
        reason = "no digits before decimal point"
    else:
        reason = "no digits after decimal point"
    return "Error", f"Illegal number format ({reason})"


def tokenize(source):
    """Turn SCW source text into a list of Token tuples (comments and errors
    included, whitespace and newlines discarded)."""
    tokens = []
    line, line_start = 1, 0
    for m in MASTER_RE.finditer(source):
        kind, lexeme = m.lastgroup, m.group()
        col = m.start() - line_start + 1

        if kind == "NEWLINE":
            line += 1
            line_start = m.end()
            continue
        if kind == "WHITESPACE":
            continue

        if kind == "WORD":
            # Keywords are reserved words that also match the identifier
            # pattern, so we look them up after matching (case-sensitive).
            if lexeme in KEYWORDS:
                tokens.append(Token("Keyword", lexeme, lexeme, line, col))
            else:
                tokens.append(Token("Identifier", None, lexeme, line, col))
            continue

        if kind == "NUMBER":
            ttype, subtype = classify_number(lexeme)
            tokens.append(Token(ttype, subtype, lexeme, line, col))
            continue

        ttype, subtype = TYPE_MAP[kind]
        if kind == "SYMBOL":
            subtype = SYMBOL_NAMES[lexeme]
        tokens.append(Token(ttype, subtype, lexeme, line, col))
    return tokens


class LexicalError(Exception):
    """Raised by lex() when the source contains one or more invalid tokens."""

    def __init__(self, errors):
        self.errors = errors
        lines = [f"line {t.line}, col {t.col}: {t.subtype}: '{t.lexeme}'" for t in errors]
        super().__init__("\n".join(lines))


def lex(source):
    """Token stream for the parser: comments removed, EOF token appended.
    Raises LexicalError if any token is invalid."""
    tokens = tokenize(source)
    errors = [t for t in tokens if t.type == "Error"]
    if errors:
        raise LexicalError(errors)
    stream = [t for t in tokens if t.type != "Comment"]
    last_line = source.count("\n") + 1
    stream.append(Token("EOF", None, "<end of file>", last_line, 1))
    return stream


def format_token(tok):
    if tok.type == "Error":
        return (f"  ** LEXICAL ERROR ** line {tok.line}, col {tok.col}: "
                f"{tok.subtype}: '{tok.lexeme}'")
    sub = f" ({tok.subtype})" if tok.subtype and tok.type != "Keyword" else ""
    return (f"  Token: {tok.lexeme:<14} Type: {tok.type + sub:<30} "
            f"[line {tok.line}, col {tok.col}]")


def summarize(tokens):
    """Return printable summary lines.  Comments are reported but not counted
    in the total, as the SCW spec allows."""
    counted = [t for t in tokens if t.type != "Comment"]
    by_type = Counter(t.type for t in counted)
    by_sub = Counter((t.type, t.subtype) for t in counted
                     if t.type in ("Operator", "Number", "Error"))
    by_kw = Counter(t.lexeme for t in counted if t.type == "Keyword")
    n_comments = sum(1 for t in tokens if t.type == "Comment")

    out = ["", "=" * 60, "TOKEN COUNT SUMMARY", "=" * 60,
           f"Total Tokens: {len(counted)}  (comments not counted)"]
    for ttype in ("Keyword", "Identifier", "Operator", "Number", "Symbol", "Error"):
        out.append(f"  {ttype + 's:':<13} {by_type.get(ttype, 0)}")
        if ttype == "Keyword":
            for kw in sorted(by_kw):
                out.append(f"      {kw:<30} {by_kw[kw]}")
        for (t, sub), n in sorted(by_sub.items(), key=lambda kv: str(kv[0])):
            if t == ttype:
                out.append(f"      {sub:<30} {n}")
    out.append(f"  {'Comments:':<13} {n_comments}  (recognized, excluded from total)")
    return out


def analyze_file(path, quiet=False):
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()
    tokens = tokenize(source)

    print("=" * 60)
    print(f"SCW Lexical Analysis of: {path}")
    print("=" * 60)
    if not quiet:
        for tok in tokens:
            print(format_token(tok))
    for line in summarize(tokens):
        print(line)
    n_err = sum(1 for t in tokens if t.type == "Error")
    print("RESULT:", "no lexical errors" if n_err == 0 else f"{n_err} lexical error(s) found")
    print()
    return n_err


def main(argv):
    quiet = "--quiet" in argv
    files = [a for a in argv[1:] if a != "--quiet"]
    if not files:
        print(__doc__)
        return 2
    total_errors = 0
    for path in files:
        try:
            total_errors += analyze_file(path, quiet)
        except OSError as e:
            print(f"Cannot read '{path}': {e}", file=sys.stderr)
            return 2
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

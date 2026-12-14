"""Recursive-descent parser for Mini-SCW.

Grammar (BNF).  Terminals are in quotes; NUMBER and ID come from the lexer.

    program    -> stmt_list
    stmt_list  -> stmt stmt_list | ε
    stmt       -> decl | assign | print | if_stmt | while_stmt
    decl       -> "INTEGER" ID "=" expr ";"
    assign     -> ID "=" expr ";"
    print      -> "PRINT" expr ";"
    if_stmt    -> "IF" "(" cond ")" block "ELSE" block
    while_stmt -> "WHILE" "(" cond ")" block            (extension)
    block      -> "{" stmt_list "}"
    cond       -> expr relop expr
    relop      -> "==" | "!=" | "<" | ">" | "<=" | ">="
    expr       -> expr "+" term | expr "-" term | term
    term       -> term "*" factor | term "/" factor | factor
    factor     -> "(" expr ")" | NUMBER | ID | "-" factor   ("-" factor is an extension)

Each nonterminal has one parse_* method.  expr and term are LEFT-recursive in
the grammar (that is what makes + - * / left-associative).  A recursive-descent
parser cannot call parse_expr() first thing inside parse_expr() - it would
recurse forever without consuming input - so the left recursion is rewritten
as the equivalent loop
    expr -> term { ("+" | "-") term }
and each loop iteration wraps the tree built so far as the LEFT child, which
keeps the left-associative shape:  8 - 3 - 2  =>  (8 - 3) - 2.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from .errors import SCWSyntaxError


# ---------------------------------------------------------------------------
# AST nodes.  Every node keeps the line/col of its first token for messages.
# ---------------------------------------------------------------------------
@dataclass
class Num:
    value: int
    line: int
    col: int

@dataclass
class Var:
    name: str
    line: int
    col: int

@dataclass
class Group:            # "(" expr ")"  - kept so the parse tree can show it
    inner: object
    line: int
    col: int

@dataclass
class Neg:              # "-" factor
    operand: object
    line: int
    col: int

@dataclass
class BinOp:
    op: str
    left: object
    right: object
    line: int
    col: int

@dataclass
class Cond:
    op: str
    left: object
    right: object
    line: int
    col: int

@dataclass
class Decl:
    name: str
    expr: object
    line: int
    col: int

@dataclass
class Assign:
    name: str
    expr: object
    line: int
    col: int

@dataclass
class Print:
    expr: object
    line: int
    col: int

@dataclass
class If:
    cond: Cond
    then_body: List[object]
    else_body: List[object]
    line: int
    col: int

@dataclass
class While:
    cond: Cond
    body: List[object]
    line: int
    col: int

@dataclass
class Program:
    body: List[object] = field(default_factory=list)


RELOPS = {"==", "!=", "<", ">", "<=", ">="}


def describe(tok):
    """Human-readable name of a token for error messages."""
    if tok.type == "EOF":
        return "end of file"
    return f"'{tok.lexeme}'"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # ---- token helpers -------------------------------------------------
    @property
    def tok(self):
        return self.tokens[self.pos]

    def prev(self):
        return self.tokens[self.pos - 1] if self.pos else self.tokens[0]

    def at(self, lexeme):
        return self.tok.lexeme == lexeme and self.tok.type in ("Keyword", "Operator", "Symbol")

    def advance(self):
        t = self.tok
        if t.type != "EOF":
            self.pos += 1
        return t

    def error(self, message, tok=None):
        tok = tok or self.tok
        raise SCWSyntaxError(message, tok.line, tok.col)

    def expect(self, lexeme, context):
        if self.at(lexeme):
            return self.advance()
        if lexeme == ";":
            # Point at the end of the statement, not at the next line's token.
            p = self.prev()
            raise SCWSyntaxError(
                f"missing ';' {context} (found {describe(self.tok)} instead)",
                p.line, p.col + len(p.lexeme))
        self.error(f"expected '{lexeme}' {context}, found {describe(self.tok)}")

    def expect_ident(self, context):
        if self.tok.type == "Identifier":
            return self.advance()
        if self.tok.type == "Keyword":
            self.error(f"expected a variable name {context}, found keyword "
                       f"'{self.tok.lexeme}' (keywords are reserved)")
        self.error(f"expected a variable name {context}, found {describe(self.tok)}")

    # ---- program / statements -----------------------------------------
    def parse_program(self):
        body = self.parse_stmt_list(top_level=True)
        if self.tok.type != "EOF":           # pragma: no cover - defensive
            self.error(f"unexpected {describe(self.tok)}")
        return Program(body)

    def parse_stmt_list(self, top_level=False, opener=None):
        # stmt_list -> stmt stmt_list | ε
        # The ε choice is taken when the next token cannot start a statement:
        # '}' inside a block, EOF at top level.
        stmts = []
        while True:
            if self.tok.type == "EOF":
                if not top_level:
                    self.error(f"missing '}}' to close the block opened at "
                               f"line {opener.line}, col {opener.col}")
                return stmts
            if self.at("}"):
                if top_level:
                    self.error("unexpected '}' with no matching '{'")
                return stmts
            stmts.append(self.parse_stmt())

    def parse_stmt(self):
        t = self.tok
        if t.type == "Keyword":
            if t.lexeme == "INTEGER":
                return self.parse_decl()
            if t.lexeme == "PRINT":
                return self.parse_print()
            if t.lexeme == "IF":
                return self.parse_if()
            if t.lexeme == "WHILE":
                return self.parse_while()
            if t.lexeme == "ELSE":
                self.error("'ELSE' without a matching 'IF'")
            if t.lexeme == "FLOAT":
                self.error("FLOAT declarations are not part of Mini-SCW (integer values only)")
            self.error(f"'{t.lexeme}' statements are not part of Mini-SCW")
        if t.type == "Identifier":
            return self.parse_assign()
        self.error(f"a statement cannot start with {describe(t)}")

    def parse_decl(self):
        kw = self.advance()                                   # INTEGER
        name = self.expect_ident("after 'INTEGER'")
        self.expect("=", f"after 'INTEGER {name.lexeme}' (declarations must be initialized)")
        e = self.parse_expr()
        self.expect(";", "at the end of the declaration")
        return Decl(name.lexeme, e, kw.line, kw.col)

    def parse_assign(self):
        name = self.advance()
        self.expect("=", f"after '{name.lexeme}' in an assignment")
        e = self.parse_expr()
        self.expect(";", "at the end of the assignment")
        return Assign(name.lexeme, e, name.line, name.col)

    def parse_print(self):
        kw = self.advance()
        e = self.parse_expr()
        self.expect(";", "at the end of the PRINT statement")
        return Print(e, kw.line, kw.col)

    def parse_if(self):
        kw = self.advance()
        self.expect("(", "after 'IF'")
        c = self.parse_cond()
        self.expect(")", "to close the IF condition")
        then_body = self.parse_block("IF")
        if not self.at("ELSE"):
            self.error(f"expected 'ELSE' after the IF block, found {describe(self.tok)} "
                       f"(ELSE is required in Mini-SCW)")
        self.advance()
        else_body = self.parse_block("ELSE")
        return If(c, then_body, else_body, kw.line, kw.col)

    def parse_while(self):
        kw = self.advance()
        self.expect("(", "after 'WHILE'")
        c = self.parse_cond()
        self.expect(")", "to close the WHILE condition")
        body = self.parse_block("WHILE")
        return While(c, body, kw.line, kw.col)

    def parse_block(self, owner):
        opener = self.tok
        self.expect("{", f"to start the {owner} block")
        body = self.parse_stmt_list(opener=opener)
        self.advance()                                         # the '}'
        return body

    # ---- conditions and expressions -------------------------------------
    def parse_cond(self):
        left = self.parse_expr()
        t = self.tok
        if t.type == "Operator" and t.lexeme in RELOPS:
            self.advance()
        elif t.lexeme == "=":
            self.error("'=' is assignment; use '==' to compare")
        else:
            self.error(f"expected a comparison operator (== != < > <= >=), found {describe(t)}")
        right = self.parse_expr()
        return Cond(t.lexeme, left, right, left.line, left.col)

    def parse_expr(self):
        # expr -> term { ("+" | "-") term }     (left recursion as a loop)
        node = self.parse_term()
        while self.tok.lexeme in ("+", "-") and self.tok.type == "Operator":
            op = self.advance()
            right = self.parse_term()
            node = BinOp(op.lexeme, node, right, op.line, op.col)
        return node

    def parse_term(self):
        # term -> factor { ("*" | "/") factor }
        node = self.parse_factor()
        while self.tok.lexeme in ("*", "/") and self.tok.type == "Operator":
            op = self.advance()
            right = self.parse_factor()
            node = BinOp(op.lexeme, node, right, op.line, op.col)
        return node

    def parse_factor(self):
        t = self.tok
        if t.type == "Number":
            self.advance()
            if t.subtype == "Float":
                self.error(f"floating-point literal {t.lexeme} is not allowed "
                           f"(Mini-SCW uses integers only)", t)
            return Num(int(t.lexeme), t.line, t.col)
        if t.type == "Identifier":
            self.advance()
            return Var(t.lexeme, t.line, t.col)
        if self.at("("):
            self.advance()
            inner = self.parse_expr()
            if not self.at(")"):
                self.error(f"missing ')' to match '(' at line {t.line}, col {t.col} "
                           f"(found {describe(self.tok)})")
            self.advance()
            return Group(inner, t.line, t.col)
        if self.at("-"):
            self.advance()
            return Neg(self.parse_factor(), t.line, t.col)
        if t.type == "Keyword":
            self.error(f"expected an expression, found keyword '{t.lexeme}'")
        self.error(f"expected an expression (number, variable or '('), found {describe(t)}")


def parse(tokens):
    return Parser(tokens).parse_program()

"""Tree-walking interpreter for Mini-SCW.

State is a single global symbol table (dict: name -> int).  Declarations inside
blocks also go into this one table, as the project's semantics require.

Declaredness is checked when a statement RUNS, not ahead of time: because all
variables are global, whether a variable exists can depend on which IF branch
ran earlier.
"""

from . import parser as P
from .errors import SCWRuntimeError, StepLimitExceeded


def trunc_div(a, b):
    """Integer division truncating toward zero (Python's // rounds down)."""
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


class Interpreter:
    def __init__(self, out, max_steps=1_000_000):
        self.vars = {}
        self.out = out                  # a callable taking one string
        self.max_steps = max_steps      # 0 or None = no limit
        self.steps = 0

    def tick(self, node):
        self.steps += 1
        if self.max_steps and self.steps > self.max_steps:
            raise StepLimitExceeded(self.max_steps, node.line, node.col)

    # ---- statements ----------------------------------------------------
    def run(self, program):
        self.exec_block(program.body)

    def exec_block(self, stmts):
        for s in stmts:
            self.exec_stmt(s)

    def exec_stmt(self, s):
        self.tick(s)
        if isinstance(s, P.Decl):
            if s.name in self.vars:
                raise SCWRuntimeError(f"redeclaration of variable '{s.name}' "
                                      f"(it already exists)", s.line, s.col)
            value = self.eval(s.expr)       # evaluate first: INTEGER x = x; is an error
            self.vars[s.name] = value
        elif isinstance(s, P.Assign):
            if s.name not in self.vars:
                raise SCWRuntimeError(f"assignment to undeclared variable '{s.name}' "
                                      f"(declare it with INTEGER first)", s.line, s.col)
            self.vars[s.name] = self.eval(s.expr)
        elif isinstance(s, P.Print):
            self.out(str(self.eval(s.expr)))
        elif isinstance(s, P.If):
            if self.test(s.cond):
                self.exec_block(s.then_body)
            else:
                self.exec_block(s.else_body)
        elif isinstance(s, P.While):
            while self.test(s.cond):
                self.exec_block(s.body)
                self.tick(s)
        else:                                               # pragma: no cover
            raise TypeError(f"unknown statement {s!r}")

    # ---- expressions -----------------------------------------------------
    def test(self, c):
        a, b = self.eval(c.left), self.eval(c.right)
        return {"==": a == b, "!=": a != b, "<": a < b,
                ">": a > b, "<=": a <= b, ">=": a >= b}[c.op]

    def eval(self, e):
        if isinstance(e, P.Num):
            return e.value
        if isinstance(e, P.Var):
            if e.name not in self.vars:
                raise SCWRuntimeError(f"use of undeclared variable '{e.name}'", e.line, e.col)
            return self.vars[e.name]
        if isinstance(e, P.Group):
            return self.eval(e.inner)
        if isinstance(e, P.Neg):
            return -self.eval(e.operand)
        if isinstance(e, P.BinOp):
            a, b = self.eval(e.left), self.eval(e.right)
            if e.op == "+":
                return a + b
            if e.op == "-":
                return a - b
            if e.op == "*":
                return a * b
            if b == 0:
                raise SCWRuntimeError("division by zero", e.line, e.col)
            return trunc_div(a, b)
        raise TypeError(f"unknown expression {e!r}")              # pragma: no cover

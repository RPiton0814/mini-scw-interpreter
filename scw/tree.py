"""Draw the BNF parse tree of a program as Graphviz DOT.

The parser builds an AST using loops, but the AST's shape is exactly the
left-recursive BNF in parser.py, so the BNF parse tree can be rebuilt from it:
    a + b + c   is   BinOp(+, BinOp(+, a, b), c)
    which is         expr -> expr "+" term,  with that inner expr -> expr "+" term
"""

from . import parser as P


class Node:
    def __init__(self, label, children=(), leaf=False):
        self.label, self.children, self.leaf = label, list(children), leaf


def L(text):
    return Node(text, leaf=True)


def program_tree(prog):
    return Node("program", [stmt_list_tree(prog.body)])


def stmt_list_tree(stmts):
    # stmt_list -> stmt stmt_list | ε   (right recursive)
    if not stmts:
        return Node("stmt_list", [L("ε")])
    return Node("stmt_list", [Node("stmt", [stmt_tree(stmts[0])]), stmt_list_tree(stmts[1:])])


def block_tree(stmts):
    return Node("block", [L("{"), stmt_list_tree(stmts), L("}")])


def stmt_tree(s):
    if isinstance(s, P.Decl):
        return Node("decl", [L("INTEGER"), L(f"ID\\n{s.name}"), L("="), expr_tree(s.expr), L(";")])
    if isinstance(s, P.Assign):
        return Node("assign", [L(f"ID\\n{s.name}"), L("="), expr_tree(s.expr), L(";")])
    if isinstance(s, P.Print):
        return Node("print", [L("PRINT"), expr_tree(s.expr), L(";")])
    if isinstance(s, P.If):
        return Node("if_stmt", [L("IF"), L("("), cond_tree(s.cond), L(")"),
                                block_tree(s.then_body), L("ELSE"), block_tree(s.else_body)])
    if isinstance(s, P.While):
        return Node("while_stmt", [L("WHILE"), L("("), cond_tree(s.cond), L(")"), block_tree(s.body)])
    raise TypeError(s)


def cond_tree(c):
    return Node("cond", [expr_tree(c.left), Node("relop", [L(c.op)]), expr_tree(c.right)])


def expr_tree(e):
    if isinstance(e, P.BinOp) and e.op in "+-":
        return Node("expr", [expr_tree(e.left), L(e.op), term_tree(e.right)])
    return Node("expr", [term_tree(e)])


def term_tree(e):
    if isinstance(e, P.BinOp) and e.op in "*/":
        return Node("term", [term_tree(e.left), L(e.op), factor_tree(e.right)])
    return Node("term", [factor_tree(e)])


def factor_tree(e):
    if isinstance(e, P.Num):
        return Node("factor", [L(f"NUMBER\\n{e.value}")])
    if isinstance(e, P.Var):
        return Node("factor", [L(f"ID\\n{e.name}")])
    if isinstance(e, P.Group):
        return Node("factor", [L("("), expr_tree(e.inner), L(")")])
    if isinstance(e, P.Neg):
        return Node("factor", [L("-"), factor_tree(e.operand)])
    raise TypeError(e)


def to_dot(root, title=""):
    lines = ['digraph parse_tree {', '  node [fontname="Helvetica"];',
             '  edge [arrowhead=none];', '  ordering=out;']
    if title:
        lines.append(f'  labelloc=t; fontname="Helvetica"; fontsize=16; label="{title}";')
    counter = [0]

    def walk(n):
        i = counter[0]
        counter[0] += 1
        if n.leaf:
            lines.append(f'  n{i} [label="{n.label}" shape=box style="rounded,filled" fillcolor="#E8F0FE"];')
        else:
            lines.append(f'  n{i} [label="{n.label}" shape=plaintext fontcolor="#1F3864"];')
        for c in n.children:
            j = walk(c)
            lines.append(f"  n{i} -> n{j};")
        return i

    walk(root)
    lines.append("}")
    return "\n".join(lines)

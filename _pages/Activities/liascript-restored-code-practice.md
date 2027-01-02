<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-restored-code-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Restored Code Practice: Examples Cut from CS374 Pages

These code blocks were removed from their pages by earlier concision passes.  They are copied word for word from the repository history and grouped by the page they came from.  Links on each page point here.

## Project Language Guide

### # Two syntax variants of the same tiny language.

```python
# Two syntax variants of the same tiny language.
# Variant A: Python-style (keyword blocks, colon, indentation)
# Variant B: C-style (brace blocks, semicolons, no colon)
# Both run the same semantics; only the surface differs.
# Team exercise: evaluate each variant on readability/writability/learnability.

PROGRAM_A = """
let x = 10
let y = 20
if x < y:
    print "x is smaller"
else:
    print "y is not larger"
while x > 0:
    x = x - 3
print x
"""

PROGRAM_B = """
let x = 10;
let y = 20;
if (x < y) {
    print "x is smaller";
} else {
    print "y is not larger";
}
while (x > 0) {
    x = x - 3;
}
print x;
"""

import re

def tokenize_simple(source, style):
    """Minimal tokenizer for the two-variant demo."""
    tokens = []
    patterns = [
        ("KW",   r'\b(?:let|if|else|while|print)\b'),
        ("ID",   r'[A-Za-z_]\w*'),
        ("NUM",  r'\d+'),
        ("STR",  r'"[^"]*"'),
        ("OP",   r'[<>!=]=|[<>=+\-*/]'),
        ("PUNC", r'[(){}\[\]:;,]'),
        ("NL",   r'\n'),
        ("WS",   r'[ \t]+'),
    ]
    master = re.compile("|".join(f"(?P<{n}>{p})" for n, p in patterns))
    for m in master.finditer(source):
        kind = m.lastgroup
        val = m.group()
        if kind not in ("WS",):
            tokens.append((kind, val))
    return tokens

toks_a = tokenize_simple(PROGRAM_A, "A")
toks_b = tokenize_simple(PROGRAM_B, "B")

print("=== Variant A token stream (Python-style) ===")
print("  " + " ".join(v for k, v in toks_a if k != "NL"))
print()
print("=== Variant B token stream (C-style) ===")
print("  " + " ".join(v for k, v in toks_b if k != "NL" and v != ";"))
print()

# Count syntactic overhead: punctuation tokens vs keyword tokens
def syntax_overhead(tokens):
    puncs = sum(1 for k, v in tokens if k == "PUNC")
    kws   = sum(1 for k, v in tokens if k == "KW")
    ids   = sum(1 for k, v in tokens if k == "ID")
    return {"punctuation": puncs, "keywords": kws, "identifiers": ids}

oa = syntax_overhead(toks_a)
ob = syntax_overhead(toks_b)
print("=== Syntactic overhead comparison ===")
print(f"  {'Metric':<15} {'A (Python)':<15} {'B (C-style)':<15}")
print(f"  {'-'*15} {'-'*15} {'-'*15}")
for key in oa:
    print(f"  {key:<15} {oa[key]:<15} {ob[key]:<15}")

print()
print("=== Niche-driven design question ===")
print("  If your niche is 'beginner scripting for middle schoolers':")
print("    -> Variant A: fewer symbols to type, English-like")
print("    -> Variant B: matches C/Java they will encounter next, prepares them")
print()
print("  If your niche is 'scripting for existing C++ developers':")
print("    -> Variant B: familiar, zero learning overhead on syntax")
print()
print("  The right answer depends on the niche. Name your niche first.")
```

### VARIANTS = {

```python
VARIANTS = {
    "Python-style": """
def max(a, b):
    if a > b:
        return a
    else:
        return b
""".strip(),

    "C-style": """
fn max(a, b) {
    if (a > b) {
        return a;
    } else {
        return b;
    }
}
""".strip(),

    # TODO 1: add a third variant of YOUR team's design. Lisp-style?
    #         ML-style with `let ... in`? Ruby-style with `end`?
}

PUNCT = set("(){}[];:,.")

def measure(src):
    return (len(src),
            src.count("\n") + 1,
            sum(1 for c in src if c in PUNCT),
            len(src.replace("(", " ").replace(")", " ").split()))

print("  " + "variant".ljust(16) + "chars  lines  punct  tokens")
for name, src in VARIANTS.items():
    c, l, p, w = measure(src)
    print("  " + name.ljust(16) + str(c).rjust(5) + str(l).rjust(7)
          + str(p).rjust(7) + str(w).rjust(8))

# TODO 2: which variant carries the most punctuation per line? Which would
#         a student who has seen neither find easier to read aloud? Those
#         are two different questions and may have different answers;
#         that gap IS the readability/writability trade.

# TODO 3: count is not taste. Vote in your team on which variant you would
#         rather WRITE and which you would rather READ six weeks from now,
#         and record the split. If the two votes disagree, say which one
#         your language should serve.
```

### # Node inventory generator: produces a Markdown table from a node spec

```python
# Node inventory generator: produces a Markdown table from a node spec.
# Fill in your team's nodes, then commit this script as 'node_inventory.py'.

# Format: (NodeClass, fields, grammar_rule, evaluator_method)
# Leave evaluator_method as "TODO" until it is implemented.
NODE_INVENTORY = [
    # -- Literals --------------------------------------------------------------
    ("NumLit",     ["value: float"],                   "primary -> NUMBER",           "eval_numlit"),
    ("StrLit",     ["value: str"],                     "primary -> STRING",           "eval_strlit"),
    ("BoolLit",    ["value: bool"],                    "primary -> 'true'|'false'",   "eval_boollit"),

    # -- Expressions ----------------------------------------------------------
    ("BinOp",      ["op: str", "left: Node", "right: Node"],
                                                       "add_expr / mul_expr / compare", "eval_binop"),
    ("UnaryOp",    ["op: str", "operand: Node"],       "unary",                      "eval_unaryop"),
    ("LogicOp",    ["op: str", "left: Node", "right: Node"],
                                                       "or_expr / and_expr",         "eval_logicop"),
    ("NotOp",      ["operand: Node"],                  "not_expr",                   "eval_notop"),
    ("VarRef",     ["name: str"],                      "primary -> IDENT",            "eval_varref"),
    ("Assign",     ["name: str", "value: Node"],       "let_stmt / assign_stmt",     "eval_assign"),
    ("Call",       ["callee: str", "args: list[Node]"],"primary -> IDENT '(' ... ')'", "eval_call"),

    # -- Statements -----------------------------------------------------------
    ("LetStmt",    ["name: str", "init: Node"],        "let_stmt",                   "eval_letstmt"),
    ("IfStmt",     ["cond: Node", "then_: Block", "else_: Block|None"],
                                                       "if_stmt",                    "eval_ifstmt"),
    ("WhileStmt",  ["cond: Node", "body: Block"],      "while_stmt",                 "eval_whilestmt"),
    ("Block",      ["stmts: list[Node]"],              "block",                      "eval_block"),
    ("PrintStmt",  ["value: Node"],                    "print_stmt",                 "eval_printstmt"),
    ("ReturnStmt", ["value: Node|None"],               "return_stmt",                "eval_returnstmt"),
    ("FunDecl",    ["name: str", "params: list[str]", "body: Block"],
                                                       "fun_decl",                   "eval_fundecl"),
    # -- Add your niche feature node here -------------------------------------
    ("NicheNode",  ["(your fields here)"],             "(your grammar rule)",        "TODO"),
]

# Render as Markdown table
col_widths = [20, 40, 35, 22]
header = ["Node Class", "Fields", "Grammar Rule", "Evaluator Method"]
separator = ["-" * w for w in col_widths]

def row(cells):
    return "| " + " | ".join(str(c).ljust(col_widths[i]) for i, c in enumerate(cells)) + " |"

print(row(header))
print(row(separator))
for node_class, fields, grammar_rule, eval_method in NODE_INVENTORY:
    field_str = ", ".join(fields)
    status = "OK" if eval_method != "TODO" else "TODO"
    print(row([node_class, field_str[:38], grammar_rule[:33], f"{eval_method} {status}"]))

print()
todo_count = sum(1 for _, _, _, m in NODE_INVENTORY if m == "TODO")
done_count = len(NODE_INVENTORY) - todo_count
print(f"  Implemented: {done_count}/{len(NODE_INVENTORY)} nodes")
print(f"  TODO:        {todo_count}/{len(NODE_INVENTORY)} nodes  <- these are your sprint backlog")
print()
print("  Sprint 1 goal: zero TODOs for core nodes (Lit, BinOp, VarRef, Assign, If, While)")
print("  Sprint 2 goal: zero TODOs for functions and your niche feature")
```

### # (NodeClass, fields, grammar_rule, evaluator_method)

```python
# (NodeClass, fields, grammar_rule, evaluator_method)
# TODO: replace every row with YOUR team's nodes. Leave evaluator_method
#       as "TODO" for anything not yet implemented; that is the point.
NODES = [
    ("Num",   "value: float",           "primary -> NUMBER",             "eval_num"),
    ("Var",   "name: str",              "primary -> IDENT",              "eval_var"),
    ("BinOp", "op: str, left, right",   "expr -> expr OP term",          "eval_binop"),
    ("Let",   "name: str, value, body", "stmt -> 'let' IDENT '=' expr",  "TODO"),
    ("If",    "cond, then_, else_",     "stmt -> 'if' expr block",       "TODO"),
    ("While", "cond, body",             "stmt -> 'while' expr block",    "TODO"),
    ("Call",  "fn, args",               "primary -> IDENT '(' args ')'", "TODO"),
]

HEADER = ("Node", "Fields", "Grammar rule", "Evaluator")
widths = [max(len(str(r[i])) for r in list(NODES) + [HEADER]) for i in range(4)]

def line(row):
    return "| " + " | ".join(str(c).ljust(widths[i]) for i, c in enumerate(row)) + " |"

print(line(HEADER))
print("|" + "|".join("-" * (w + 2) for w in widths) + "|")
for row in NODES:
    print(line(row))

todo = [n for n in NODES if n[3] == "TODO"]
print("\n  " + str(len(NODES) - len(todo)) + " of " + str(len(NODES))
      + " nodes are wired end to end.")
if todo:
    print("  Still to implement: " + ", ".join(n[0] for n in todo))

# TODO 1: commit this as node_inventory.py and regenerate it at the end of
#         every sprint. The TODO count is your burndown chart.

# TODO 2: add a column for "example program exercising this node". Any node
#         with no example is a node you have never actually tested.

# TODO 3: is there a node with NO grammar rule? Nothing in your parser can
#         ever build it. Delete the node or write the rule.
```

### # Risk pre-mortem template.

```python
# Risk pre-mortem template.
# Fill in your team's top five risks; run to see the priority matrix.

RISKS = [
    # (description,                          probability 1-5, impact 1-5, mitigation_experiment)
    ("Merge conflict: two members' parsers clash",    4, 5, "designate one parser 'canon' on Day 1"),
    ("Niche feature too hard to parse",               3, 4, "prototype niche parser rule this week"),
    ("Evaluator semantics underdocumented",           4, 3, "complete SEMANTICS.md before any eval code"),
    ("Tests written after code (no red-green cycle)", 3, 3, "write 3 failing tests before any sprint"),
    ("Demo Day: sample programs not ready",           2, 5, "1 sample program per sprint, not all in Sprint 3"),
]

# Compute risk score = probability × impact
print("=== Risk Pre-Mortem Matrix ===")
print()
print(f"  {'Score':<6} {'P':<3} {'I':<3} {'Risk':<45} {'First Experiment'}")
print(f"  {'-'*6} {'-'*3} {'-'*3} {'-'*45} {'-'*30}")

sorted_risks = sorted(RISKS, key=lambda r: r[1]*r[2], reverse=True)
for desc, prob, impact, mitigation in sorted_risks:
    score = prob * impact
    bar = "#" * score + "." * (25 - score)
    print(f"  {score:<6} {prob:<3} {impact:<3} {desc[:43]:<45} {mitigation[:28]}")

print()
top_risk = sorted_risks[0]
print(f"  Highest-priority risk: {top_risk[0]}")
print(f"  Mitigation this week:  {top_risk[3]}")
print()
print("  Rule: the team must retire the top risk before writing any Sprint 1 code.")
print("  A 'retirement experiment' is the smallest proof that the risk does not materialize.")
print()
print("=== Sprint 1 Commitment ===")
sprint1_goals = [
    "All members' lexers tokenize the same 10-line test program identically",
    "Designated parser handles: let, if/else, while, +/-/*//, comparisons",
    "Evaluator runs the 3 provided sample programs without crashing",
    "SEMANTICS.md covers: scoping, truthiness, division, string behavior",
    "Node inventory has zero TODOs for core nodes",
]
for i, goal in enumerate(sprint1_goals, 1):
    print(f"  {i}. {goal}")
```

### import sys

```python
import sys

# Represent AST nodes as named tuples for clean pattern matching
from collections import namedtuple

Num   = namedtuple('Num',   ['value'])
BinOp = namedtuple('BinOp', ['op', 'left', 'right'])
Var   = namedtuple('Var',   ['name'])
Let   = namedtuple('Let',   ['name', 'value', 'body'])
If    = namedtuple('If',    ['cond', 'then', 'else_'])

def evaluate(node, env=None):
    """Tree-walking evaluator using match/case."""
    if env is None:
        env = {}
    match node:
        case Num(value=n):
            return n
        case Var(name=name):
            if name not in env:
                raise NameError(f"Unbound variable: {name}")
            return env[name]
        case BinOp(op='+', left=l, right=r):
            return evaluate(l, env) + evaluate(r, env)
        case BinOp(op='-', left=l, right=r):
            return evaluate(l, env) - evaluate(r, env)
        case BinOp(op='*', left=l, right=r):
            return evaluate(l, env) * evaluate(r, env)
        case BinOp(op='/', left=l, right=r):
            denom = evaluate(r, env)
            if denom == 0:
                raise ZeroDivisionError("division by zero in AST")
            return evaluate(l, env) / denom
        case Let(name=name, value=val, body=body):
            new_env = {**env, name: evaluate(val, env)}
            return evaluate(body, new_env)
        case If(cond=c, then=t, else_=e):
            return evaluate(t, env) if evaluate(c, env) else evaluate(e, env)
        case _:
            raise TypeError(f"Unknown node type: {type(node).__name__}")

# Test: (let x = 5 in x * x + 2)
ast1 = Let('x', Num(5), BinOp('+', BinOp('*', Var('x'), Var('x')), Num(2)))
print("let x=5 in x*x+2 =", evaluate(ast1))

# Test: if 0 then 1 else 42  (0 is falsy)
ast2 = If(Num(0), Num(1), Num(42))
print("if 0 then 1 else 42 =", evaluate(ast2))

# Test: 2 + 3 * 4  (precedence encoded in AST structure)
ast3 = BinOp('+', Num(2), BinOp('*', Num(3), Num(4)))
print("2 + (3 * 4) =", evaluate(ast3))

print()
print("--- Demonstrating exhaustiveness gap ---")
# Add a new node type NOT handled by match
Call = namedtuple('Call', ['func', 'arg'])
ast4 = Call('f', Num(1))
try:
    result = evaluate(ast4)
except TypeError as e:
    print(f"Caught: {e}")
    print("A match with no wildcard arm would be a silent no-op in Python.")
    print("ML compilers warn at compile time - Python warns only at runtime.")

print()
print("--- Guard patterns (match + if) ---")
def categorize(n):
    match n:
        case x if x < 0:
            return f"{x} is negative"
        case 0:
            return "zero"
        case x if x % 2 == 0:
            return f"{x} is positive even"
        case x:
            return f"{x} is positive odd"

for val in [-3, 0, 4, 7]:
    print(f"  categorize({val}) = {categorize(val)}")
```

### from dataclasses import dataclass

```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:   value: float
@dataclass
class Var:   name: str
@dataclass
class BinOp: op: str; left: Any; right: Any
@dataclass
class Neg:   expr: Any

def evaluate_ifchain(node, env):
    if isinstance(node, Num): return node.value
    if isinstance(node, Var): return env[node.name]
    if isinstance(node, BinOp):
        l, r = evaluate_ifchain(node.left, env), evaluate_ifchain(node.right, env)
        return {"+": lambda: l+r, "-": lambda: l-r,
                "*": lambda: l*r, "/": lambda: l/r}[node.op]()
    if isinstance(node, Neg): return -evaluate_ifchain(node.expr, env)
    raise ValueError(f"unknown node {type(node).__name__}")

def evaluate_match(node, env):
    match node:
        case Num(value=v):
            return v
        case Var(name=n):
            return env[n]
        case BinOp(op="+", left=l, right=r):
            return evaluate_match(l, env) + evaluate_match(r, env)
        case BinOp(op="*", left=l, right=r):
            return evaluate_match(l, env) * evaluate_match(r, env)
        # TODO 1: add the cases for "-" and "/". Note that you now write
        #         one case per operator, where the if-chain used a dict.
        #         Which reads better? Which would you rather EXTEND?
        # TODO 2: add the Neg case.
        case _:
            raise ValueError(f"unhandled: {node!r}")

env = {"x": 3.0}
tests = [("2 + 3",     BinOp("+", Num(2), Num(3))),
         ("2 * x",     BinOp("*", Num(2), Var("x"))),
         ("10 - 4",    BinOp("-", Num(10), Num(4))),
         ("-x",        Neg(Var("x")))]

for label, tree in tests:
    got_if = evaluate_ifchain(tree, env)
    try:
        got_match = evaluate_match(tree, env)
    except ValueError as e:
        got_match = f"ERROR: {e}"
    flag = "same" if got_if == got_match else "DIFFERENT"
    print(f"  {label:8} if-chain={got_if!r:8} match={got_match!r:40} {flag}")

# TODO 3: count the lines of each version once both are complete, and say
#         which one makes it harder to FORGET a case. That is the real
#         argument for match, and it is about the checker, not the syntax.
```

### class Owned:

```python
class Owned:
    """A value with exactly one owner. Moving invalidates the source."""
    def __init__(self, value):
        self.value = value
        self.alive  = True          # False once moved out of
        self.shared = 0             # count of outstanding & borrows
        self.mutably_borrowed = False

    def move(self):
        if not self.alive:
            raise RuntimeError("use after move: this value was already moved")
        if self.shared or self.mutably_borrowed:
            raise RuntimeError("cannot move while borrowed")
        self.alive = False
        return Owned(self.value)

    def borrow(self):               # &T : many readers allowed
        if not self.alive:
            raise RuntimeError("use after move")
        if self.mutably_borrowed:
            raise RuntimeError("cannot borrow while mutably borrowed")
        self.shared += 1
        return self.value

    def borrow_mut(self):           # &mut T : exactly one writer, no readers
        if not self.alive:
            raise RuntimeError("use after move")
        if self.shared or self.mutably_borrowed:
            raise RuntimeError("cannot mutably borrow while already borrowed")
        self.mutably_borrowed = True
        return self.value

    def release(self):
        self.shared = max(0, self.shared - 1)
        self.mutably_borrowed = False

def attempt(label, fn):
    try:
        print(f"  {label:44} -> ok, {fn()!r}")
    except RuntimeError as e:
        print(f"  {label:44} -> REJECTED: {e}")

print("=== What the rules allow ===")
a = Owned("hello")
attempt("borrow twice (two readers)",  lambda: (a.borrow(), a.borrow())[1])
a.release(); a.release()

b = Owned("world")
attempt("move, then use the NEW owner", lambda: b.move().borrow())

print("\n=== What the rules reject ===")
c = Owned("data")
c.move()
attempt("use after move",               lambda: c.borrow())

d = Owned("shared")
d.borrow()
attempt("mutable borrow while shared",  lambda: d.borrow_mut())

e = Owned("locked")
e.borrow_mut()
attempt("second mutable borrow",        lambda: e.borrow_mut())

f = Owned("pinned")
f.borrow()
attempt("move while borrowed",          lambda: f.move())

print("\nRust does all four of these checks at COMPILE time, so none of")
print("these programs would ever run. Here they raise at run time, which")
print("is precisely the binding-time difference the theory section names.")
```

### import asyncio, time

```python
import asyncio, time

async def fetch(name, delay):
    print(f"    {name} starts")
    await asyncio.sleep(delay)          # yields control here
    print(f"    {name} done after {delay}s")
    return f"{name}-result"

async def sequential():
    t0 = time.monotonic()
    a = await fetch("A", 0.3)
    b = await fetch("B", 0.3)
    return time.monotonic() - t0, [a, b]

async def concurrent():
    t0 = time.monotonic()
    results = await asyncio.gather(fetch("A", 0.3), fetch("B", 0.3))
    return time.monotonic() - t0, results

async def main():
    print("=== Awaiting one after the other ===")
    elapsed, results = await sequential()
    print(f"  elapsed {elapsed:.2f}s  {results}")

    print("\n=== Awaiting both together ===")
    elapsed, results = await concurrent()
    print(f"  elapsed {elapsed:.2f}s  {results}")

    print("\nOne thread, two tasks. The second run is not faster because")
    print("it used two CPUs; it is faster because A's WAIT overlapped B's.")

asyncio.run(main())
```

### from dataclasses import dataclass, field

```python
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Token:
    kind: str
    value: str
    line: int = 0
    col:  int = 0

    def __post_init__(self):
        # Invariant: kind must be one of the recognized types
        valid_kinds = {'NUM', 'ID', 'OP', 'LPAREN', 'RPAREN', 'EOF'}
        if self.kind not in valid_kinds:
            raise ValueError(f"Invalid token kind {self.kind!r}; expected one of {valid_kinds}")
        # Normalize: strip whitespace from value
        self.value = self.value.strip()

@dataclass
class ASTNode:
    """Base node, not instantiated directly."""
    pass

@dataclass
class NumNode(ASTNode):
    value: float

    def __post_init__(self):
        self.value = float(self.value)   # coerce int input to float

@dataclass
class BinOpNode(ASTNode):
    op:    str
    left:  ASTNode
    right: ASTNode

    def __post_init__(self):
        if self.op not in {'+', '-', '*', '/'}:
            raise ValueError(f"Unknown operator: {self.op!r}")

@dataclass(frozen=True)   # immutable: __hash__ is auto-generated
class Symbol:
    """An interned symbol, useful as a dict key."""
    name: str

    def __post_init__(self):
        if not self.name.isidentifier():
            raise ValueError(f"{self.name!r} is not a valid identifier")

# Demonstrate auto-generated methods
t1 = Token('NUM', '  42  ', line=3, col=7)
t2 = Token('ID',  'x',      line=3, col=10)
t3 = Token('OP',  '+',      line=3, col=12)

print("Token repr:", t1)           # __repr__ auto-generated
print("Tokens equal?", t1 == t2)   # __eq__  auto-generated
print("Value after strip:", repr(t1.value))  # __post_init__ stripped spaces

print()
ast = BinOpNode('+', NumNode(2), NumNode(3))
print("AST node:", ast)
print("Left operand:", ast.left)

print()
s1 = Symbol('x')
s2 = Symbol('x')
print("Symbol('x') == Symbol('x'):", s1 == s2)
print("Same hash (frozen=True enables this):", hash(s1) == hash(s2))
print("Can use as dict key:", {s1: 'the variable x'}[s2])

print()
print("--- Invariant violation ---")
try:
    bad = Token('UNKNOWN', 'oops')
except ValueError as e:
    print(f"Caught ValueError: {e}")

try:
    bad2 = Symbol('not-valid!')
except ValueError as e:
    print(f"Caught ValueError: {e}")

print()
print("Key insight: __post_init__ moves invariant checks to object construction,")
print("ensuring no Token or ASTNode can exist in an invalid state.")
```

### from typing import Iterator, Generator, List, Optional, TypeVar

```python
from typing import Iterator, Generator, List, Optional, TypeVar
from contextlib import contextmanager
import time

T = TypeVar('T')

# -- Type annotations --------------------------------------------------------
# Annotations do not change runtime behavior in Python, but they document
# intent and enable type-checker tools (mypy, pyright) to catch errors early.

def tokenize(source: str) -> List[tuple[str, str]]:
    """Return a flat list of (kind, value) pairs."""
    tokens: List[tuple[str, str]] = []
    i = 0
    while i < len(source):
        if source[i].isspace():
            i += 1
        elif source[i].isdigit():
            j = i
            while j < len(source) and source[j].isdigit():
                j += 1
            tokens.append(('NUM', source[i:j]))
            i = j
        elif source[i].isalpha():
            j = i
            while j < len(source) and source[j].isalnum():
                j += 1
            tokens.append(('ID', source[i:j]))
            i = j
        elif source[i] in '+-*/()':
            tokens.append(('OP', source[i]))
            i += 1
        else:
            tokens.append(('UNKNOWN', source[i]))
            i += 1
    tokens.append(('EOF', ''))
    return tokens

tokens = tokenize("2 + foo * 3")
print("Tokenize result:", tokens)
print()

# -- Generators ---------------------------------------------------------------
# A generator function uses 'yield' instead of 'return'.
# It produces values lazily - only when the caller asks for the next one.
# This is ideal for token streams: no need to materialise the whole list.

def tokenize_lazy(source: str) -> Generator[tuple[str, str], None, None]:
    """Yield tokens one at a time - O(1) memory, regardless of source length."""
    i = 0
    while i < len(source):
        if source[i].isspace():
            i += 1
            continue
        elif source[i].isdigit():
            j = i
            while j < len(source) and source[j].isdigit():
                j += 1
            yield ('NUM', source[i:j])
            i = j
        elif source[i].isalpha():
            j = i
            while j < len(source) and source[j].isalnum():
                j += 1
            yield ('ID', source[i:j])
            i = j
        elif source[i] in '+-*/()':
            yield ('OP', source[i])
            i += 1
        else:
            yield ('UNKNOWN', source[i])
            i += 1
    yield ('EOF', '')

print("Lazy tokenizer (consuming one at a time):")
gen = tokenize_lazy("x + 42")
for tok in gen:
    print(f"  next token: {tok}")
print()

# Generator as infinite stream - only possible with lazy evaluation
def integers_from(n: int) -> Generator[int, None, None]:
    while True:
        yield n
        n += 1

def take(n: int, it) -> List:
    return [next(it) for _ in range(n)]

print("First 5 integers from 10:", take(5, integers_from(10)))
print()

# -- Context managers ---------------------------------------------------------
# 'with' guarantees cleanup (the __exit__ method) even if an exception occurs.
# @contextmanager lets you write a generator-based context manager.

@contextmanager
def parse_session(source: str):
    """
    A context manager that sets up and tears down a parse session.
    Guarantees: the token stream is always closed on exit.
    """
    print(f"[session] Opening parse session for: {source!r}")
    tokens = list(tokenize_lazy(source))
    session = {'tokens': tokens, 'pos': 0, 'errors': []}
    try:
        yield session
    except Exception as e:
        session['errors'].append(str(e))
        print(f"[session] Error during parse: {e}")
    finally:
        print(f"[session] Closing session. Errors: {session['errors'] or 'none'}")
        print(f"[session] Tokens consumed: {session['pos']}/{len(tokens)}")

with parse_session("2 + 3") as s:
    print("Inside session, tokens:", s['tokens'])
    s['pos'] = len(s['tokens'])   # simulate consuming all tokens

print()
with parse_session("bad $ input") as s:
    print("Inside session with bad input")
    raise ValueError("unexpected token at position 4")
```

## Advanced C++ Tutorial

### import ctypes

```python
import ctypes
import sys

# ctypes gives us direct access to the C standard library
# without writing any C code ourselves

# Load the C standard library
if sys.platform == "linux":
    libc = ctypes.CDLL("libc.so.6")
elif sys.platform == "darwin":
    libc = ctypes.CDLL("libc.dylib")
else:
    libc = ctypes.msvcrt   # Windows fallback

print("=== Calling C's strlen via ctypes ===")
# strlen(const char *s) -> size_t
libc.strlen.restype  = ctypes.c_size_t
libc.strlen.argtypes = [ctypes.c_char_p]

s = b"Hello, world!"   # bytes, not str - C expects null-terminated bytes
length = libc.strlen(s)
print(f"  strlen({s!r}) = {length}")
print(f"  Python: len({s!r}) = {len(s)}")
print(f"  Same? {length == len(s)}")

print()
print("=== Calling C's abs and labs ===")
libc.abs.restype  = ctypes.c_int
libc.abs.argtypes = [ctypes.c_int]
libc.labs.restype  = ctypes.c_long
libc.labs.argtypes = [ctypes.c_long]

for v in [-42, 0, 100, -32768]:
    print(f"  abs({v:6d}) = {libc.abs(v)}")

print()
print("=== C data types and their Python equivalents ===")
type_map = [
    ("c_int",    ctypes.c_int,    42),
    ("c_long",   ctypes.c_long,   42),
    ("c_float",  ctypes.c_float,  3.14),
    ("c_double", ctypes.c_double, 3.14),
    ("c_char_p", ctypes.c_char_p, b"hello"),
    ("c_void_p", ctypes.c_void_p, None),
]
for name, ctype, example in type_map:
    obj = ctype(example) if example is not None else ctype()
    print(f"  ctypes.{name:<12} value={obj.value!r:<15} "
          f"sizeof={ctypes.sizeof(ctype)} bytes")
```

### import ctypes

```python
import ctypes

# Define a C-compatible struct in Python
class Point(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_double),
        ("y", ctypes.c_double),
    ]

class Rect(ctypes.Structure):
    _fields_ = [
        ("top_left",     Point),
        ("bottom_right", Point),
    ]

print("=== C struct layout ===")
p = Point(3.0, 4.0)
print(f"  Point({p.x}, {p.y})")
print(f"  sizeof(Point) = {ctypes.sizeof(Point)} bytes")
print(f"  offset(x) = {Point.x.offset}, offset(y) = {Point.y.offset}")

r = Rect(Point(0.0, 0.0), Point(10.0, 5.0))
print(f"\n  Rect: ({r.top_left.x},{r.top_left.y}) -> ({r.bottom_right.x},{r.bottom_right.y})")
print(f"  sizeof(Rect) = {ctypes.sizeof(Rect)} bytes")

print()
print("=== Struct with alignment padding ===")
class Padded(ctypes.Structure):
    _fields_ = [
        ("flag",  ctypes.c_uint8),    # 1 byte
        ("value", ctypes.c_uint32),   # 4 bytes - but likely padded to 4-byte boundary
        ("extra", ctypes.c_uint16),   # 2 bytes
    ]

print(f"  Padded: flag@{Padded.flag.offset}, value@{Padded.value.offset}, "
      f"extra@{Padded.extra.offset}")
print(f"  sizeof(Padded) = {ctypes.sizeof(Padded)} bytes  "
      f"(vs naive 1+4+2=7 bytes)")

print()
print("=== Passing structs by pointer ===")
class Vec2(ctypes.Structure):
    _fields_ = [("x", ctypes.c_float), ("y", ctypes.c_float)]

def magnitude_python(v: Vec2) -> float:
    import math
    return math.sqrt(v.x**2 + v.y**2)

# Simulate how an FFI would call a C function that takes a Vec2*
v = Vec2(3.0, 4.0)
ptr = ctypes.byref(v)    # byref creates a pointer to v without copying
print(f"  Vec2(3, 4) at address {id(v):#x}")
print(f"  magnitude = {magnitude_python(v):.4f}")

print()
print("=== C arrays ===")
IntArray5 = ctypes.c_int * 5
arr = IntArray5(10, 20, 30, 40, 50)
print(f"  C array of 5 ints: {list(arr)}")
print(f"  sizeof = {ctypes.sizeof(arr)} bytes ({ctypes.sizeof(ctypes.c_int)} × 5)")
```

### import ctypes

```python
import ctypes

# Define a C-compatible function type for a callback
# int (*comparator)(const void*, const void*)  -- used by qsort
COMPARATOR = ctypes.CFUNCTYPE(
    ctypes.c_int,         # return type
    ctypes.c_void_p,      # arg 1: const void*
    ctypes.c_void_p,      # arg 2: const void*
)

# Load libc for qsort
import sys
libc = ctypes.CDLL("libc.so.6" if sys.platform == "linux" else "libc.dylib")
libc.qsort.argtypes = [
    ctypes.c_void_p,   # base: pointer to array
    ctypes.c_size_t,   # nmemb: number of elements
    ctypes.c_size_t,   # size: size of each element
    COMPARATOR,        # compar: the callback
]
libc.qsort.restype = None

print("=== Python callback called by C's qsort ===")

call_count = [0]

def python_compare(a_ptr, b_ptr):
    """C calls this function with pointers to two ints."""
    call_count[0] += 1
    a = ctypes.cast(a_ptr, ctypes.POINTER(ctypes.c_int)).contents.value
    b = ctypes.cast(b_ptr, ctypes.POINTER(ctypes.c_int)).contents.value
    return (a > b) - (a < b)   # -1, 0, or 1

c_compare = COMPARATOR(python_compare)   # wrap Python fn in C function type

IntArray = ctypes.c_int * 8
data = IntArray(64, 12, 99, 3, 47, 28, 7, 55)
print(f"  Before sort: {list(data)}")

libc.qsort(data, len(data), ctypes.sizeof(ctypes.c_int), c_compare)
print(f"  After sort:  {list(data)}")
print(f"  Comparator called {call_count[0]} times")

print()
print("=== Callback memory management pitfall ===")
# CRITICAL: the C library holds a raw function pointer.
# If the Python callback object is garbage collected, the pointer becomes dangling.
# You MUST keep a reference to c_compare alive as long as C might call it.
print("  Danger: if c_compare is not kept alive, the function pointer is dangling!")
print("  Safe: store callbacks in a list that outlives the C call.")
callbacks = [c_compare]   # this reference keeps the callback alive

print()
print("=== Type-safe callback wrapper ===")
# A safer pattern: wrap in a class that manages the lifetime
class SafeCallback:
    def __init__(self, fn, c_type):
        self._fn = fn
        self._c_fn = c_type(fn)
    @property
    def c_ptr(self):
        return self._c_fn
    def __del__(self):
        print(f"  SafeCallback destroyed: {self._fn.__name__}")

def my_handler(x: int, y: int) -> int:
    return x - y

HANDLER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_int)
cb = SafeCallback(my_handler, HANDLER)
print(f"  Direct test of callback: my_handler(10, 3) = {cb.c_ptr(10, 3)}")
```

### import ctypes

```python
import ctypes
import ctypes.util
import sys

print("=== Finding shared library paths ===")
math_lib_name = ctypes.util.find_library("m")
c_lib_name    = ctypes.util.find_library("c")
print(f"  libm path: {math_lib_name}")
print(f"  libc path: {c_lib_name}")

print()
print("=== Dynamic symbol lookup ===")
if sys.platform != "win32":
    # RTLD_DEFAULT looks up symbols in all loaded libraries
    libc = ctypes.CDLL(None)    # None = look in all currently loaded libraries
    
    # Manually look up a symbol by name
    try:
        printf_ptr = ctypes.cast(
            ctypes.c_void_p.in_dll(libc, "printf") if hasattr(ctypes.c_void_p, 'in_dll')
            else None,
            ctypes.c_void_p
        )
        print(f"  printf found in libc")
    except (OSError, AttributeError):
        print("  (symbol inspection not available on this platform)")

print()
print("=== Python's own C API via ctypes ===")
# CPython exports its C API as a shared library (libpython)
# We can call internal Python C API functions - carefully!
py = ctypes.pythonapi

# PyList_New(Py_ssize_t len) -> PyObject*
py.PyList_New.restype = ctypes.py_object
py.PyList_New.argtypes = [ctypes.c_ssize_t]
new_list = py.PyList_New(0)
print(f"  PyList_New(0) via C API: {new_list!r}  type={type(new_list).__name__}")

# Py_GetVersion() -> const char*
py.Py_GetVersion.restype = ctypes.c_char_p
version_str = py.Py_GetVersion()
print(f"  Py_GetVersion(): {version_str.decode()[:50]}...")

print()
print("=== What C++ name mangling looks like ===")
# C++ compilers mangle function names to encode their full type signatures.
# 'void MyClass::foo(int, double)' might become '_ZN7MyClass3fooEid'
# Tools like 'c++filt' unmangle them.
# In Python, you can see this pattern by simulating it:
def mangle_simple(class_name: str, method_name: str, param_types: list) -> str:
    """Simplified Itanium ABI mangling (GNU/Clang style)."""
    type_codes = {"int": "i", "double": "d", "float": "f", "bool": "b",
                  "char": "c", "void": "v", "long": "l"}
    params = "".join(type_codes.get(t, "?") for t in param_types)
    n = len(class_name)
    m = len(method_name)
    return f"_ZN{n}{class_name}{m}{method_name}E{params}"

examples = [
    ("MyClass", "foo",    ["int", "double"]),
    ("Vector",  "push",   ["int"]),
    ("Matrix",  "mult",   ["double", "double"]),
]
print("  C++ name mangling (simplified):")
for cls, fn, params in examples:
    mangled = mangle_simple(cls, fn, params)
    print(f"    {cls}::{fn}({', '.join(params)}) -> {mangled}")
```

### from dataclasses import dataclass, field

```python
from dataclasses import dataclass, field
from typing import Any, Dict, Callable, List, Optional
import ctypes
import sys

@dataclass
class FfiCall:
    """AST node: call a foreign function by name with given arguments."""
    lib_name: str
    func_name: str
    arg_types: List[str]   # e.g., ["int", "int"]
    ret_type: str           # e.g., "int"
    args: List[Any]        # evaluated argument AST nodes

@dataclass
class Num:
    value: float

@dataclass
class Str_:
    value: str

class FFIRegistry:
    """Manages loaded libraries and their function signatures."""
    CTYPES_MAP = {
        "int":    ctypes.c_int,
        "long":   ctypes.c_long,
        "double": ctypes.c_double,
        "float":  ctypes.c_float,
        "str":    ctypes.c_char_p,
        "void":   None,
    }

    def __init__(self):
        self._libs: Dict[str, Any] = {}
        self._python_fns: Dict[str, Callable] = {}
        # Pre-load safe Python built-ins as "python" library
        self._python_fns.update({
            "abs":   abs,
            "len":   len,
            "str":   str,
            "int":   int,
            "float": float,
            "max":   max,
            "min":   min,
        })

    def load_lib(self, name: str, path: str):
        self._libs[name] = ctypes.CDLL(path)

    def call(self, lib_name: str, func_name: str,
             arg_types: List[str], ret_type: str, args: List[Any]) -> Any:
        if lib_name == "python":
            fn = self._python_fns.get(func_name)
            if fn is None:
                raise NameError(f"python.{func_name} not in FFI registry")
            return fn(*args)
        
        lib = self._libs.get(lib_name)
        if lib is None:
            raise ImportError(f"Library {lib_name!r} not loaded")
        
        fn = getattr(lib, func_name)
        fn.argtypes = [self.CTYPES_MAP[t] for t in arg_types]
        fn.restype  = self.CTYPES_MAP.get(ret_type, ctypes.c_int)
        
        # Convert Python values to C values
        c_args = []
        for val, t in zip(args, arg_types):
            if t == "str":
                c_args.append(val.encode() if isinstance(val, str) else val)
            else:
                c_args.append(val)
        
        result = fn(*c_args)
        if isinstance(result, bytes):
            return result.decode()
        return result

def eval_node(node, env, ffi: FFIRegistry):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Str_):
        return node.value
    if isinstance(node, FfiCall):
        evaluated_args = [eval_node(a, env, ffi) for a in node.args]
        return ffi.call(node.lib_name, node.func_name,
                        node.arg_types, node.ret_type, evaluated_args)
    raise ValueError(f"unknown node: {node!r}")

ffi = FFIRegistry()

# Load libc for math operations
if sys.platform == "linux":
    ffi.load_lib("libc", "libc.so.6")
    ffi.load_lib("libm", "libm.so.6")
elif sys.platform == "darwin":
    ffi.load_lib("libc", "libc.dylib")
    ffi.load_lib("libm", "libm.dylib")

print("=== Mini interpreter FFI calls ===")

env = {}

# call python.abs(-42) -> int
call_abs = FfiCall("python", "abs", ["int"], "int", [Num(-42)])
print(f"  python.abs(-42) = {eval_node(call_abs, env, ffi)}")

# call python.max(3, 7) -> int
call_max = FfiCall("python", "max", ["int", "int"], "int", [Num(3), Num(7)])
print(f"  python.max(3, 7) = {eval_node(call_max, env, ffi)}")

# call libc.strlen("hello") -> int (only on Linux/Mac)
if sys.platform in ("linux", "darwin"):
    call_strlen = FfiCall("libc", "strlen", ["str"], "int", [Str_("hello world")])
    print(f"  libc.strlen('hello world') = {eval_node(call_strlen, env, ffi)}")
    
    call_sqrt = FfiCall("libm" if sys.platform == "linux" else "libc",
                        "sqrt", ["double"], "double", [Num(9.0)])
    try:
        print(f"  sqrt(9.0) = {eval_node(call_sqrt, env, ffi)}")
    except Exception as e:
        print(f"  (sqrt not available: {e})")

print()
print("=== FFI in language syntax (hypothetical) ===")
print("  Your language could expose FFI as a built-in statement:")
print("  ffi load 'libc.so.6' as libc;")
print("  let n = ffi call libc.strlen(str: 'hello');")
print("  print n;   # 5")
```

### import ctypes

```python
import ctypes
import sys

if sys.platform not in ("linux", "darwin"):
    print("Skipping: not Linux/macOS")
else:
    libc = ctypes.CDLL("libc.so.6" if sys.platform == "linux" else "libc.dylib")
    
    # qsort signature: void qsort(void *base, size_t nmemb, size_t size,
    #                             int (*compar)(const void *, const void *))
    COMP = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)
    
    words = ["banana", "kiwi", "apple", "fig", "cherry", "date"]
    
    # To qsort strings, we'll sort indices and use Python for the comparison
    indices = list(range(len(words)))
    IdxArray = ctypes.c_int * len(indices)
    c_indices = IdxArray(*indices)
    
    def compare_by_length(a_ptr, b_ptr):
        a_idx = ctypes.cast(a_ptr, ctypes.POINTER(ctypes.c_int)).contents.value
        b_idx = ctypes.cast(b_ptr, ctypes.POINTER(ctypes.c_int)).contents.value
        wa, wb = words[a_idx], words[b_idx]
        if len(wa) != len(wb):
            return len(wa) - len(wb)
        return (wa > wb) - (wa < wb)
    
    comp_fn = COMP(compare_by_length)
    libc.qsort.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                           ctypes.c_size_t, COMP]
    libc.qsort.restype = None
    libc.qsort(c_indices, len(c_indices), ctypes.sizeof(ctypes.c_int), comp_fn)
    
    sorted_words = [words[c_indices[i]] for i in range(len(c_indices))]
    print(f"Sorted by length: {sorted_words}")
```

### import ctypes

```python
import ctypes
import sys

class SafeFFIRegistry:
    CTYPES_MAP = {
        "int":    ctypes.c_int,
        "double": ctypes.c_double,
        "str":    ctypes.c_char_p,
    }
    PYTHON_TYPES = {
        "int":    (int, float),
        "double": (int, float),
        "str":    (str, bytes),
    }
    
    def __init__(self):
        self._python_fns = {
            "abs": abs, "max": max, "min": min,
            "len": len, "str": str, "int": int,
        }

    def validate_and_coerce(self, val, expected_type: str):
        if expected_type not in self.PYTHON_TYPES:
            raise TypeError(f"Unknown FFI type: {expected_type!r}")
        allowed = self.PYTHON_TYPES[expected_type]
        if not isinstance(val, allowed):
            raise TypeError(
                f"FFI type mismatch: expected {expected_type} "
                f"(Python {allowed}), got {type(val).__name__}"
            )
        if expected_type == "str" and isinstance(val, str):
            return val.encode()
        if expected_type == "int" and isinstance(val, float):
            if val != int(val):
                raise ValueError(f"Cannot coerce {val} to int without precision loss")
            return int(val)
        return val

    def call_python(self, func_name: str, arg_types: list, args: list):
        fn = self._python_fns.get(func_name)
        if fn is None:
            raise NameError(f"python.{func_name} not registered")
        coerced = [self.validate_and_coerce(v, t) for v, t in zip(args, arg_types)]
        return fn(*coerced)

ffi = SafeFFIRegistry()

print("=== Safe FFI with type validation ===")

# Valid calls
for fn, types, args in [
    ("abs",   ["int"],        [-42]),
    ("max",   ["int", "int"], [3, 7]),
    ("len",   ["str"],        ["hello"]),
]:
    result = ffi.call_python(fn, types, args)
    print(f"  python.{fn}({args}) = {result}")

# Invalid calls (should produce clear errors)
bad_calls = [
    ("abs",   ["int"],  ["not_a_number"]),
    ("max",   ["int", "int"], [3.5, 7]),
]
for fn, types, args in bad_calls:
    try:
        ffi.call_python(fn, types, args)
    except (TypeError, ValueError) as e:
        print(f"  python.{fn}({args}) -> {type(e).__name__}: {e}")
```

### import math

```python
import math
import re
from dataclasses import dataclass
from typing import Any, List

@dataclass
class FfiExpr:
    module: str
    func_name: str
    args: List[Any]

SAFE_MODULES = {
    "math": math,
    "os.path": __import__("os.path"),
}

def eval_ffi(node: FfiExpr):
    mod = SAFE_MODULES.get(node.module)
    if mod is None:
        raise ImportError(f"Module {node.module!r} not in FFI allowlist")
    fn = getattr(mod, node.func_name, None)
    if fn is None:
        raise AttributeError(f"{node.module}.{node.func_name} not found")
    return fn(*node.args)

# Simulate parsing 'ffi("math", "sqrt", 9.0)'
def parse_ffi_call(src: str) -> FfiExpr:
    m = re.match(r'ffi\("([^"]+)",\s*"([^"]+)"((?:,\s*[\d.]+)*)\)', src)
    if not m:
        raise SyntaxError(f"Invalid ffi call: {src!r}")
    module, fn_name = m.group(1), m.group(2)
    args_str = m.group(3)
    args = [float(a.strip()) for a in args_str.split(",") if a.strip()]
    return FfiExpr(module, fn_name, args)

test_calls = [
    'ffi("math", "sqrt", 25.0)',
    'ffi("math", "floor", 3.7)',
    'ffi("math", "pow", 2.0, 10.0)',
]

print("=== Safe FFI for math module ===")
for src in test_calls:
    node = parse_ffi_call(src)
    result = eval_ffi(node)
    print(f"  {src} = {result}")

# Security: try to call an unsafe module
try:
    bad = FfiExpr("os", "system", ["rm -rf /"])
    eval_ffi(bad)
except ImportError as e:
    print(f"\n  Security block: {e}")
```

## LR Construction Tutorial

### [0]                 x, state 0: s3, push x and 3

```text
[0]                 x, state 0: s3, push x and 3
[0 x 3]             y, state 3: s4, push y and 4
[0 x 3 y 4]         y, state 4: r3, X -> y, pop 2 and push X
[0 x 3 X]           state 3 on X: goto 6, push 6
[0 x 3 X 6]         y, state 6: r2, X -> x X, pop 4 and push X
[0 X]               state 0 on X: goto 2, push 2
[0 X 2]             y, state 2: s5, push y and 5
[0 X 2 y 5]         x, state 5: s7, push x and 7
[0 X 2 y 5 x 7]     $, state 7: r1, S -> X y x, pop 6 and push S
[0 S]               state 0 on S: goto 1, push 1
[0 S 1]             $, state 1: accept
```

### 1: Sums     -> Sums + Products

```text
1: Sums     -> Sums + Products
2: Sums     -> Products
3: Products -> Products * Value
4: Products -> Value
5: Value    -> int
6: Value    -> id
```

### [0]                            A, state 0: s9

```text
[0]                            A, state 0: s9
[0 A 9]                        *, state 9: r6, Value -> id          Value = 5
[0 Value 7]                    *, state 7: r4, Products -> Value    Products = 5
[0 Products 4]                 *, state 4: s5
[0 Products 4 * 5]             2, state 5: s8
[0 Products 4 * 5 '2' 8]       +, state 8: r5, Value -> int         Value = 2
[0 Products 4 * 5 Value 6]     +, state 6: r3, Products -> Products * Value    Products = 5 * 2 = 10
[0 Products 4]                 +, state 4: r2, Sums -> Products     Sums = 10
[0 Sums 1]                     +, state 1: s2
[0 Sums 1 + 2]                 1, state 2: s8
[0 Sums 1 + 2 '1' 8]           $, state 8: r5, Value -> int         Value = 1
[0 Sums 1 + 2 Value 7]         $, state 7: r4, Products -> Value    Products = 1
[0 Sums 1 + 2 Products 3]      $, state 3: r1, Sums -> Sums + Products    Sums = 10 + 1 = 11
[0 Sums 1]                     $, state 1: accept, and the answer is 11
```

### State 6

```text
State 6

    1 e: e . '+' e
    1  | e '+' e .
    2  | e . '*' e

    '+'  shift, and go to state 4
    '*'  shift, and go to state 5

    '+'       [reduce using rule 1 (e)]
    '*'       [reduce using rule 1 (e)]
    $default  reduce using rule 1 (e)
```

### State 1

```text
State 1

    3 a: ID .
    5 c: ID .

    ID        reduce using rule 3 (a)
    ID        [reduce using rule 5 (c)]
    $default  reduce using rule 3 (a)
```

### State 7

```text
State 7

    1 s: IF COND THEN s .
    2  | IF COND THEN s . ELSE s

    ELSE  shift, and go to state 8

    ELSE      [reduce using rule 1 (s)]
    $default  reduce using rule 1 (s)
```

## Lab: Automata

### def check_start_and_accept(machine, states):

```python
def check_start_and_accept(machine, states):
    """Return a list of error sentences about the start and accept states (empty if none)."""
    # Step 1: Start an empty list, errors.
    # Step 2: If the start state is not in states (the set of declared states),
    #         append an error that names it.
    # Step 3: For each accept state that is not in states, append an error
    #         that names it.
    # Step 4: Return errors.
    ...
```

### def check_dfa_delta(machine, states, alphabet):

```python
def check_dfa_delta(machine, states, alphabet):
    """Return a list of error sentences about a DFA's delta (empty if none)."""
    # Step 1: Start an empty list, errors.
    # Step 2: For every declared state and every alphabet symbol, the pair must
    #         appear in delta, and its target must be a declared state.  A
    #         missing pair and an undeclared target are two different errors.
    # Step 3: Return errors.
    ...
```

### def check_nfa_delta(machine, states, alphabet):

```python
def check_nfa_delta(machine, states, alphabet):
    """Return a list of error sentences about an NFA's delta (empty if none)."""
    # Step 1: Start an empty list, errors.
    # Step 2: Check every "state,symbol" key.  Its state half must be declared.
    #         Its symbol half must be in the alphabet or be the word "eps".
    #         Every target in its list must be declared.
    # Step 3: Return errors.
    ...
```

### def load_machine(path):

```python
def load_machine(path):
    """Read the JSON machine at path, check it, and return it as a dict.

    Raise one MachineError that lists every problem, one per line.
    """
    # Step 1: Open the file at path and parse it into a dictionary, machine.
    # Step 2: Build a set of the declared states and a set of the alphabet
    #         symbols, so each check is a quick membership test.
    # Step 3: Start the list errors with what check_start_and_accept returns.
    # Step 4: If is_nfa(machine) is true, add what check_nfa_delta returns.
    #         Otherwise the machine is a DFA: add what check_dfa_delta returns.
    # Step 5: If errors is not empty, raise one MachineError whose message is
    #         every error joined into one string, one per line.  Otherwise,
    #         return machine.
    ...
```

### import json, import sys

```text
import json, import sys
class MachineError          (Step 1.2.1)
def is_nfa                  (Step 1.2.1)
def check_start_and_accept  (Step 1.2.2)
def check_dfa_delta         (Step 1.2.3)
def check_nfa_delta         (Step 1.2.4)
def load_machine            (Step 1.2.5)
def run_dfa                 (Steps 1.3.1 to 1.3.3)
def main                    (Step 1.3.4)
if __name__ == "__main__"   (Step 1.3.4, always last)
```

### move(active, symbol):

```text
move(active, symbol):
    moved = empty set
    for each state q in active:
        moved = moved ∪ delta(q, symbol)      # no arrow adds nothing
    return moved
```

### def nfa_move(machine, active, symbol):

```python
def nfa_move(machine, active, symbol):
    """Return every state reachable from active on one symbol."""
    moved = set()
    for state in active:
        # TODO: build this state's key, as in "q0,b".
        # TODO: look up its targets in machine["delta"], with [] if the key is missing.
        # TODO: add every target to moved.
    return moved
```

### run(s):

```text
run(s):
    active = { start }
    for each symbol in s:
        active = move(active, symbol)
    accept if any state in active is an accepting state
```

### closure(states):

```text
closure(states):
    closure = states                     # zero moves count
    frontier = states                    # states whose ε-arrows we have not followed
    while frontier is not empty:
        q = take one state off frontier
        for each target r of an ε-arrow out of q:
            if r is not in closure:      # this check is what stops a cycle
                add r to closure
                add r to frontier
    return closure
```

### def eps_closure(machine, states):

```python
def eps_closure(machine, states):
    """Return every state reachable from states by ε-moves alone, as a frozenset."""
    closure = set(states)
    frontier = list(states)
    while frontier:
        state = frontier.pop()
        # TODO: look up this state's ε-targets, with [] if the key is missing.
        # TODO: for each target not in closure, add it to closure and append it to frontier.
    return frozenset(closure)
```

## Assignment: Lexer

### TOKEN_SPEC = [

```python
TOKEN_SPEC = [
    # Skipped tokens.  tokenize drops these after counting their newlines.
    ("COMMENT",    r"#[^\n]*"),                 # "# note", through the end of the line
    ("WHITESPACE", r"[ \t\n]+"),                # spaces, tabs, and newlines

    # Literals.
    # TODO: STRING   "hello".  A double quote, any run of characters that are neither a
    #                double quote nor a newline, and a double quote.  Step 2c adds escapes.
    # TODO: FLOAT    3.14, 0.5.  Digits, a dot, digits.  Escape the dot, because a bare .
    #                matches any character.
    # TODO: INT      42, 0.  Digits only, and after FLOAT so that 3.14 is not cut off at 3.
    #                There is no sign, because the parser handles unary minus.

    # Keywords, all before IDENT.  (?!\w) means "not followed by a letter, digit, or
    # underscore," so iffy fails this rule and falls through to IDENT.
    ("IF",         r"if(?!\w)"),
    # TODO: ELSE, WHILE, LET, PRINT, TRUE, FALSE, in the same form as IF.
    # TODO: AND, OR, NOT.
    # TODO: FUN.  Function definitions use this.

    ("IDENT",      r"[a-zA-Z_][a-zA-Z0-9_]*"),  # foo, my_var, x1

    # Two-character operators, each above the one-character operator it starts with.
    ("LE",         r"<="),
    # TODO: GE >=, EQEQ ==, NEQ !=, and ARROW ->, the return-type annotation.

    # One-character operators and punctuation.  Six of them mean something in a regex and
    # need a backslash: + * ( ) { }.  The others need none.
    ("LT",         r"<"),
    ("PLUS",       r"\+"),
    # TODO: GT >, EQ =, BANG ! (logical negation), MINUS -, STAR *, SLASH /
    # TODO: LPAREN (, RPAREN ), LBRACE {, RBRACE }
    # TODO: SEMICOLON ;, COLON : (as in let x: Num = 42;), COMMA , (parameter and argument lists)
]
```

### def advance_position(text: str, line: int, col: int) -> tuple[int, int

```python
def advance_position(text: str, line: int, col: int) -> tuple[int, int]:
    """Return the (line, col) just past text, given that text starts at (line, col)."""
    # Step 1: count the newlines in text.
    # Step 2: with no newline, the line stays the same and the column grows by the length of text.
    # Step 3: with one or more, the line grows by that count, and the column is the number of
    #         characters after the LAST newline, plus one.
    ...
```

### import re

```python
import re
from typing import Iterator

class LexError(Exception):
    """A lexical error.  Part 3 adds line, col, and the offending text.  An empty body is enough for now."""

# COMPILED_SPEC: one (name, compiled pattern) pair per TOKEN_SPEC rule, in the same order.

def match_rule(spec, source: str, pos: int):
    """Return (name, match) for the FIRST rule in spec that matches at pos, or None if none does."""
    # Step 1: try each (name, compiled pattern) pair in spec, in order, at pos.
    # Step 2: on the FIRST rule that matches, return its name and the match object.
    # Step 3: if no rule matched, return None.
    ...
```

### def tokenize(source: str) -> Iterator[Token]:

```python
def tokenize(source: str) -> Iterator[Token]:
    """Yield one Token per lexeme in source, skipping WHITESPACE and COMMENT, then one EOF token."""
    # Step 1: start at position 0, on line 1, in column 1.
    pos, line, col = 0, 1, 1
    # Step 2: repeat while the position is still inside source.
    while pos < len(source):
        # Step 3: ask match_rule for the first rule that matches here.
        found = match_rule(COMPILED_SPEC, source, pos)
        # Step 4: if no rule matched, raise LexError naming the unexpected character.
        #         TODO (Part 3): pass the line and col as well.
        if found is None:
            ...  # TODO
        name, m = found
        text = m.group()
        # Step 5: unless the rule is WHITESPACE or COMMENT, yield a Token built from the
        #         rule name, the text, and the current line and col.
        if ...:  # TODO: the rule is not one of the two skipped names
            yield Token(name, text, line, col)
        # Step 6: move pos past the match, and update line and col with advance_position.
        ...  # TODO
    # Step 7: after the loop, yield the EOF token at the current line and col.
    yield Token("EOF", "", line, col)
```

### class Lexer:

```python
class Lexer:
    def __init__(self, source: str, config_path: str = None): ...
    def _fill(self) -> None: ...
    def peek(self) -> Token: ...
    def advance(self) -> Token: ...
    def expect(self, token_type: str) -> Token: ...
```

## Types Activity

### from typing import get_type_hints

```python
from typing import get_type_hints

def total(items: list[int]) -> int:
    return sum(items)

print("annotations, read back at runtime:")
print(f"  {get_type_hints(total)}")

print("\nnow call it with the wrong thing anyway:")
try:
    print(total(["a", "b"]))
except TypeError as e:
    print(f"  TypeError: {e}")
    print("  Note where that came from: sum(), not the annotation.")
    print("  The annotation was visible the whole time and stopped nothing.")
```

### /* report.c */

```c
/* report.c */
#include <stdio.h>

extern int gravity;

int main(void) {
    printf("gravity as int: %d\n", gravity);
    return 0;
}
```

### import struct

```python
import struct

# --- What physics.c actually put in memory -----------------------------------
raw = struct.pack("<f", 9.81)          # 'float gravity = 9.81f;'  -> 4 bytes

print("physics.c:  float gravity = 9.81f;")
print("   bytes in memory:  " + " ".join("%02x" % b for b in raw))
print()

# --- What report.c believes those same bytes are ----------------------------
print("report.c:   extern int gravity;   printf(\"%d\", gravity);")
print("   same bytes, read as int:  " + str(struct.unpack("<i", raw)[0]))
print()
print("Neither file is wrong on its own, and neither tool objected.")
print()

# --- Why no tool objected ----------------------------------------------------
# An ELF symbol entry is roughly this much, and no more:
physics_o = ("gravity", 4, "GLOBAL", "OBJECT")
report_o  = ("gravity", 4, "GLOBAL", "OBJECT")

print("What the linker compares:")
print("   physics.o defines:  name=" + physics_o[0] + "  size=" + str(physics_o[1])
      + "  bind=" + physics_o[2] + "  kind=" + physics_o[3])
print("   report.o  uses:     name=" + report_o[0] + "  size=" + str(report_o[1])
      + "  bind=" + report_o[2] + "  kind=" + report_o[3])
print("   names match, sizes match  ->  linked, no diagnostic")
print()
print("There is no field in that entry for 'float' or 'int'. There is nowhere")
print("to put one. The compiler knew, and threw it away.")
print()

# --- The milder variant, where a size check WOULD have a chance --------------
wide = struct.pack("<d", 9.81)         # 'double gravity = 9.81;'  -> 8 bytes
print("Contrast, if physics.c had used a double instead:")
print("   double is " + str(len(wide)) + " bytes, int is " + str(len(struct.pack("<i", 0))) + " bytes")
print("   low 4 bytes read as int:  " + str(struct.unpack("<i", wide[:4])[0]))
print("   a size-comparing linker could at least warn here -- 8 != 4.")
print("   float vs int gives it nothing to notice: 4 == 4.")
```

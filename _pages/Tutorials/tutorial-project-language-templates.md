---
layout: textbook
permalink: /Tutorials/ProjectLanguageTemplates
title: "CS374: Project Language Guide: Worked Templates"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Apply a ready template to a team decision: syntax variants, node inventory, risks, evaluators, ownership and async waiting"
    - "Run each example and read its real output"
---

# Project Language Guide: Worked Templates

These are standalone worked templates that accompany the [Building the Mini Language guide](/Tutorials/ProjectLanguageGuide).  Each one is a complete program you can save, run and change; use them after class or in a team sprint.


## Two surface syntaxes for one tiny language

Use this when the team is choosing between indentation-and-colon blocks and brace-and-semicolon blocks, or when you want a tokenizer that handles both surfaces.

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

Save it as `g35.py` and run `python3 g35.py`; expected output:

```text
=== Variant A token stream (Python-style) ===
  let x = 10 let y = 20 if x < y : print "x is smaller" else : print "y is not larger" while x > 0 : x = x - 3 print x

=== Variant B token stream (C-style) ===
  let x = 10 let y = 20 if ( x < y ) { print "x is smaller" } else { print "y is not larger" } while ( x > 0 ) { x = x - 3 } print x

=== Syntactic overhead comparison ===
  Metric          A (Python)      B (C-style)    
  --------------- --------------- ---------------
  punctuation     3               16             
  keywords        8               8              
  identifiers     8               8              

=== Niche-driven design question ===
  If your niche is 'beginner scripting for middle schoolers':
    -> Variant A: fewer symbols to type, English-like
    -> Variant B: matches C/Java they will encounter next, prepares them

  If your niche is 'scripting for existing C++ developers':
    -> Variant B: familiar, zero learning overhead on syntax

  The right answer depends on the niche. Name your niche first.
```

## Measure variants: characters, lines, punctuation, tokens

Use this to compare two candidate grammars with numbers instead of impressions before you commit the team to one surface.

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

Save it as `g36.py` and run `python3 g36.py`; expected output:

```text
  variant         chars  lines  punct  tokens
  Python-style       72      5      6      14
  C-style            88      7     13      19
```

## Generate the node inventory table

Use this at AST design time: it turns a node specification into the Markdown table the whole team plans against.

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

Save it as `g37.py` and run `python3 g37.py`; expected output:

```text
| Node Class           | Fields                                   | Grammar Rule                        | Evaluator Method       |
| -------------------- | ---------------------------------------- | ----------------------------------- | ---------------------- |
| NumLit               | value: float                             | primary -> NUMBER                   | eval_numlit OK         |
| StrLit               | value: str                               | primary -> STRING                   | eval_strlit OK         |
| BoolLit              | value: bool                              | primary -> 'true'|'false'           | eval_boollit OK        |
| BinOp                | op: str, left: Node, right: Node         | add_expr / mul_expr / compare       | eval_binop OK          |
| UnaryOp              | op: str, operand: Node                   | unary                               | eval_unaryop OK        |
| LogicOp              | op: str, left: Node, right: Node         | or_expr / and_expr                  | eval_logicop OK        |
| NotOp                | operand: Node                            | not_expr                            | eval_notop OK          |
| VarRef               | name: str                                | primary -> IDENT                    | eval_varref OK         |
| Assign               | name: str, value: Node                   | let_stmt / assign_stmt              | eval_assign OK         |
| Call                 | callee: str, args: list[Node]            | primary -> IDENT '(' ... ')'        | eval_call OK           |
| LetStmt              | name: str, init: Node                    | let_stmt                            | eval_letstmt OK        |
| IfStmt               | cond: Node, then_: Block, else_: Block   | if_stmt                             | eval_ifstmt OK         |
| WhileStmt            | cond: Node, body: Block                  | while_stmt                          | eval_whilestmt OK      |
| Block                | stmts: list[Node]                        | block                               | eval_block OK          |
| PrintStmt            | value: Node                              | print_stmt                          | eval_printstmt OK      |
| ReturnStmt           | value: Node|None                         | return_stmt                         | eval_returnstmt OK     |
| FunDecl              | name: str, params: list[str], body: Bl   | fun_decl                            | eval_fundecl OK        |
| NicheNode            | (your fields here)                       | (your grammar rule)                 | TODO TODO              |

  Implemented: 17/18 nodes
  TODO:        1/18 nodes  <- these are your sprint backlog

  Sprint 1 goal: zero TODOs for core nodes (Lit, BinOp, VarRef, Assign, If, While)
  Sprint 2 goal: zero TODOs for functions and your niche feature
```

## Fill in your own node specification

Use this as the starting list when your language adds nodes, so fields, grammar rules and evaluator methods stay aligned.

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

Save it as `g38.py` and run `python3 g38.py`; expected output:

```text
| Node  | Fields                 | Grammar rule                  | Evaluator  |
|-------|------------------------|-------------------------------|------------|
| Num   | value: float           | primary -> NUMBER             | eval_num   |
| Var   | name: str              | primary -> IDENT              | eval_var   |
| BinOp | op: str, left, right   | expr -> expr OP term          | eval_binop |
| Let   | name: str, value, body | stmt -> 'let' IDENT '=' expr  | TODO       |
| If    | cond, then_, else_     | stmt -> 'if' expr block       | TODO       |
| While | cond, body             | stmt -> 'while' expr block    | TODO       |
| Call  | fn, args               | primary -> IDENT '(' args ')' | TODO       |

  3 of 7 nodes are wired end to end.
  Still to implement: Let, If, While, Call
```

## Run a risk pre-mortem before Sprint 1

Use this in team planning: name the top five risks, score them, and pick the cheapest experiment that retires the biggest one.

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

Save it as `g39.py` and run `python3 g39.py`; expected output:

```text
=== Risk Pre-Mortem Matrix ===

  Score  P   I   Risk                                          First Experiment
  ------ --- --- --------------------------------------------- ------------------------------
  20     4   5   Merge conflict: two members' parsers clash    designate one parser 'canon'
  12     3   4   Niche feature too hard to parse               prototype niche parser rule 
  12     4   3   Evaluator semantics underdocumented           complete SEMANTICS.md before
  10     2   5   Demo Day: sample programs not ready           1 sample program per sprint,
  9      3   3   Tests written after code (no red-green cycl   write 3 failing tests before

  Highest-priority risk: Merge conflict: two members' parsers clash
  Mitigation this week:  designate one parser 'canon' on Day 1

  Rule: the team must retire the top risk before writing any Sprint 1 code.
  A 'retirement experiment' is the smallest proof that the risk does not materialize.

=== Sprint 1 Commitment ===
  1. All members' lexers tokenize the same 10-line test program identically
  2. Designated parser handles: let, if/else, while, +/-/*//, comparisons
  3. Evaluator runs the 3 provided sample programs without crashing
  4. SEMANTICS.md covers: scoping, truthiness, division, string behavior
  5. Node inventory has zero TODOs for core nodes
```

## Evaluate an AST with match/case

Use this on Python 3.10 or later when the interpreter core is a clean structural recursion over small node objects.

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

Save it as `g41.py` and run `python3 g41.py`; expected output:

```text
let x=5 in x*x+2 = 27
if 0 then 1 else 42 = 42
2 + (3 * 4) = 14

--- Demonstrating exhaustiveness gap ---
Caught: Unknown node type: Call
A match with no wildcard arm would be a silent no-op in Python.
ML compilers warn at compile time - Python warns only at runtime.

--- Guard patterns (match + if) ---
  categorize(-3) = -3 is negative
  categorize(0) = zero
  categorize(4) = 4 is positive even
  categorize(7) = 7 is positive odd
```

## Evaluate an AST with a dataclass if-chain

Use this when you cannot rely on match/case, or when you want the same tree walked with explicit isinstance checks beside the match version.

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

Save it as `g42.py` and run `python3 g42.py`; expected output:

```text
  2 + 3    if-chain=5        match=5                                        same
  2 * x    if-chain=6.0      match=6.0                                      same
  10 - 4   if-chain=6        match="ERROR: unhandled: BinOp(op='-', left=Num(value=10), right=Num(value=4))" DIFFERENT
  -x       if-chain=-3.0     match="ERROR: unhandled: Neg(expr=Var(name='x'))" DIFFERENT
```

## Prototype Rust ownership rules on Python strings

Use this to teach move, shared borrow and mutable borrow rules with ordinary strings before students meet the compiler errors.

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

Save it as `g43.py` and run `python3 g43.py`; expected output:

```text
=== What the rules allow ===
  borrow twice (two readers)                   -> ok, 'hello'
  move, then use the NEW owner                 -> ok, 'world'

=== What the rules reject ===
  use after move                               -> REJECTED: use after move
  mutable borrow while shared                  -> REJECTED: cannot mutably borrow while already borrowed
  second mutable borrow                        -> REJECTED: cannot mutably borrow while already borrowed
  move while borrowed                          -> REJECTED: cannot move while borrowed

Rust does all four of these checks at COMPILE time, so none of
these programs would ever run. Here they raise at run time, which
is precisely the binding-time difference the theory section names.
```

## Await tasks sequentially versus concurrently

Use this whenever an asyncio choice is about waiting overlap, not about using more CPUs.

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

Save it as `g44.py` and run `python3 g44.py`; expected output:

```text
=== Awaiting one after the other ===
    A starts
    A done after 0.3s
    B starts
    B done after 0.3s
  elapsed 0.60s  ['A-result', 'B-result']

=== Awaiting both together ===
    A starts
    B starts
    A done after 0.3s
    B done after 0.3s
  elapsed 0.30s  ['A-result', 'B-result']

One thread, two tasks. The second run is not faster because
it used two CPUs; it is faster because A's WAIT overlapped B's.
```

## Enforce token and AST invariants at construction

Use this when dataclasses carry values a grader or parser depends on, so an invalid node cannot exist to fail later.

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

Save it as `g45.py` and run `python3 g45.py`; expected output:

```text
Token repr: Token(kind='NUM', value='42', line=3, col=7)
Tokens equal? False
Value after strip: '42'

AST node: BinOpNode(op='+', left=NumNode(value=2.0), right=NumNode(value=3.0))
Left operand: NumNode(value=2.0)

Symbol('x') == Symbol('x'): True
Same hash (frozen=True enables this): True
Can use as dict key: the variable x

--- Invariant violation ---
Caught ValueError: Invalid token kind 'UNKNOWN'; expected one of {'NUM', 'LPAREN', 'OP', 'ID', 'EOF', 'RPAREN'}
Caught ValueError: 'not-valid!' is not a valid identifier

Key insight: __post_init__ moves invariant checks to object construction,
ensuring no Token or ASTNode can exist in an invalid state.
```

## Type, stream and time a tokenizer

Use this when a lexer should yield tokens lazily, be annotated for a type checker, and show its own timing.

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

Save it as `g46.py` and run `python3 g46.py`; expected output:

```text
Tokenize result: [('NUM', '2'), ('OP', '+'), ('ID', 'foo'), ('OP', '*'), ('NUM', '3'), ('EOF', '')]

Lazy tokenizer (consuming one at a time):
  next token: ('ID', 'x')
  next token: ('OP', '+')
  next token: ('NUM', '42')
  next token: ('EOF', '')

First 5 integers from 10: [10, 11, 12, 13, 14]

[session] Opening parse session for: '2 + 3'
Inside session, tokens: [('NUM', '2'), ('OP', '+'), ('NUM', '3'), ('EOF', '')]
[session] Closing session. Errors: none
[session] Tokens consumed: 4/4

[session] Opening parse session for: 'bad $ input'
Inside session with bad input
[session] Error during parse: unexpected token at position 4
[session] Closing session. Errors: ['unexpected token at position 4']
[session] Tokens consumed: 0/4
```

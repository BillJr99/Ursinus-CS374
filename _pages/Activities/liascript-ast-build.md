<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast-build.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Abstract Syntax Trees: Build It, Stage 1

This deck goes with the in-class [Abstract Syntax Trees](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast.md) slides.  Work through it after class, at your own pace: the typed, one-step-at-a-time build of `ast_nodes.py`, `pretty`, and the test suite, followed by the Stage 1 blanks, questions and answers.  Attempt the steps before the Recursive Descent and Parsing Expressions activities, which import `ast_nodes.py`.

# Part VI: Build It, Stage 1 (at home)

## The Build: Your Own Parser, Typed One Step at a Time

Part VI starts a build that runs across three activities.  When it ends, your `cs374-parser/` folder holds a complete parser, AST, pretty-printer, and unparser that you typed yourself.  The build continues the models you have already run: each step takes one idea from a model and turns it into a few lines of a permanent file.

| Stage | Activity | Build Steps | What you have at the end |
|---|---|---|---|
| 1 | *Abstract Syntax Trees*, Stage 1 build (this page) | 1 to 9 | every node class and `pretty` in `ast_nodes.py` |
| 2 | [Recursive Descent](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-recursivedescent.md), Part IV | 10 to 22 | `ParseError`, `expect`, and every statement in `parser.py`, plus `test_parser.py` |
| 3 | [Parsing Expressions](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-parsingexpressions.md), Part III | 23 to 32 | the whole expression ladder |
| 4 | [*Abstract Syntax Trees*, Stage 4 unparse](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast-unparse.md) | 33 to 40 | `unparse`, the round-trip tests, and a finished suite |

Each step is one slide with one small addition, one check, and one question or small piece for you to write.  Type each fragment rather than pasting it, because the point of the build is to notice what each line does.  A fragment's first comment names its step, its file, and where the lines go.

- `____A1____` marks a blank for you to fill in.  The blanks and your written pieces are answered in the **Answer Key** at the end of the activity that holds the step.
- Run every check from inside `cs374-parser/` on your own machine, not in the browser, because the checks import your `lexer.py`.
- If you add a step's lines and the check's output differs from what the slide shows, fix that before you go on.  Each later step assumes the earlier ones work.

The in-class Model 1 kept its node classes short.  Your permanent classes carry both a `line` and a `col`, because an evaluator needs them for error messages, and `==` ignores both:

| Model 1 | Your `ast_nodes.py` |
|---|---|
| `Bool(value)` | `BoolLit(value)` |
| `Assign(name, expr)` | `Assign(name, value)` |
| `Print(expr)` | `Print(value)` |
| `Block(statements)` | `Block(stmts)` |
| `If(cond, then_, otherwise)` | `If(condition, then_branch, else_branch)` |
| `While(cond, body)` | `While(condition, body)` |

---

## Build Step 1: Confirm Your Lexer

The parser imports the lexer you built in the *Tokens and Scanning* activity, and it uses only three methods: `peek()`, `advance()`, and `expect()`.  Before you add anything, make sure the contract holds.  If your lexer is not finished, the at-home part of *Tokens and Scanning* builds one; its step numbers are separate from these.  Create `cs374-parser/` and copy `lexer.py`, `token_spec.json`, and `token_spec_alt.json` into it, along with `tokens.py` if your lexer has one.  Every token carries `type`, `value`, `line`, and `col`, and a `STRING` token also carries `decoded`.

Run this check:

```bash
python3 -c "from lexer import Lexer; lx = Lexer('let x'); print(lx.peek()); print(lx.peek().value, lx.advance().value, lx.peek().value)"
```

You should see this.  Your own `Token` may print its fields differently, but its type must be `LET`:

```text
Token(type='LET', value='let', line=1, col=1, decoded=None)
let let x
```

> **CTQ B1** The second line prints `let let x`, although `peek` ran twice before anything moved.  Which single call in that line consumed a token, and why does a parser need `peek` to be free of side effects?

---

## Build Step 2: Leaves with Positions That `==` Skips

The leaves of the tree come first because they have no children, so you can test them alone.  Each one records where it came from, so that errors can name a line and column.  A test, however, writes `Num(8)` with no position while the parser builds `Num(8, 1, 7)`, and the two must still compare equal.  A helper declares the position fields so that they print but `==` skips them.

```python
# Step 2, ast_nodes.py
from dataclasses import dataclass, field
from typing import Any, List


def _pos():
    """Declare a source-position field: it prints, but == skips it."""
    return field(default=0, ____A1____)


@dataclass
class Num:
    value: Any            # the numeric value, already parsed (int or float)
    line: int = _pos()    # 1-indexed source line (0 if built by hand)
    col: int = _pos()     # 1-indexed source column (0 if built by hand)
```

**You write:** three more classes on the same pattern.  `Var` holds `name`, the variable's name.  `Str` holds `value`, the decoded string.  `BoolLit` holds `value`, `True` or `False`.  Give each one a `line` and a `col`.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(Num(8)); print(Num(8) == Num(8, 3, 5), Num(8) == Num(9)); print(Var('x'), Str('hi'), BoolLit(True))"
```

You should see:

```text
Num(value=8, line=0, col=0)
True False
Var(name='x', line=0, col=0) Str(value='hi', line=0, col=0) BoolLit(value=True, line=0, col=0)
```

> **CTQ B2** What would `Num(8) == Num(8, 3, 5)` print if `line` were declared as plain `line: int = 0`?  Name one kind of test that would then fail on a correct parser.

---

## Build Step 3: Operator Nodes

Three nodes combine values.  `BinOp` and `UnaryOp` match the classes in Model 1 and add positions: a type error later needs to point at the operator.  The third, `LogicOp`, looks like `BinOp`, but it holds only `and` and `or`.

```python
# Step 3, ast_nodes.py
@dataclass
class BinOp:
    op: str               # one of: + - * / < <= > >= == !=
    left: Any             # left operand expression
    right: Any            # right operand expression
    line: int = _pos()
    col: int = _pos()


@dataclass
class UnaryOp:
    op: str               # "-" or "not"
    operand: Any          # the operand expression
    line: int = _pos()
    col: int = _pos()
```

**You write:** `LogicOp`, with the same five fields as `BinOp`.  Its comment on `right` should say that this operand may never be evaluated.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(BinOp('-', Num(8), UnaryOp('-', Var('x')))); print(LogicOp('or', Var('a'), Var('b')) == LogicOp('or', Var('a'), Var('b'), 4, 2))"
```

You should see:

```text
BinOp(op='-', left=Num(value=8, line=0, col=0), right=UnaryOp(op='-', operand=Var(name='x', line=0, col=0), line=0, col=0), line=0, col=0)
True
```

> **CTQ B3** `LogicOp` has the same fields as `BinOp`, so why give it a class of its own?  Think about what an evaluator must do with the right operand of `true or (1 / 0)`.

---

## Build Step 4: Statements That Name a Value

Statements run for their effect.  `Let` defines a new name, `Print` evaluates and prints, and `Break` carries only its line, so that a later error can say where a stray `break` was.  `Print`, `Break`, and `Continue` keep a `line` and no `col`.

```python
# Step 4, ast_nodes.py
@dataclass
class Let:
    name: str             # variable name being defined (new binding)
    value: Any            # initializer expression
    line: int = _pos()
    col: int = _pos()


@dataclass
class Print:
    value: Any            # expression to evaluate and print
    line: int = _pos()


@dataclass
class Break:
    line: int = _pos()    # source line, for "break outside loop" errors
```

**You write:** `Assign`, with the same four fields as `Let`, and `Continue`, with the one field that `Break` has.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(Let('x', Num(1))); print(Assign('x', Num(2))); print(Print(Var('x')), Break(), Continue())"
```

You should see:

```text
Let(name='x', value=Num(value=1, line=0, col=0), line=0, col=0)
Assign(name='x', value=Num(value=2, line=0, col=0), line=0, col=0)
Print(value=Var(name='x', line=0, col=0), line=0) Break(line=0) Continue(line=0)
```

> **CTQ B4** `Let` and `Assign` have identical fields.  What is the difference between `let x = 1;` and `x = 1;` that justifies two classes?  What should each one do if `x` does not exist yet?

---

## Build Step 5: Nodes That Hold Other Statements

`Block` and `Program` hold lists, and `If` and `While` hold blocks.  Python refuses a plain `= []` as a dataclass default, because every object would share one list, so `stmts` asks for a fresh list per object.  `else_branch` is `None` when there is no `else`, a `Block` for a plain `else`, and another `If` for an `else if`.

```python
# Step 5, ast_nodes.py
@dataclass
class Block:
    stmts: List[Any] = field(____A2____)  # statements, in order
    line: int = _pos()


@dataclass
class If:
    condition: Any           # test expression
    then_branch: Any         # always a Block
    else_branch: Any = None  # Block, If (else-if chain), or None
    line: int = _pos()


@dataclass
class While:
    condition: Any        # test expression, re-evaluated each iteration
    body: Any = None      # always a Block
    line: int = _pos()
```

**You write:** `Program`, the root of the tree, with one field, `stmts`, declared the way `Block` declares it.  It needs no position.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(Program([While(Var('x'), Block([Break()]))])); print(If(Var('x'), Block())); print(Block().stmts is Block().stmts)"
```

You should see:

```text
Program(stmts=[While(condition=Var(name='x', line=0, col=0), body=Block(stmts=[Break(line=0)], line=0), line=0)])
If(condition=Var(name='x', line=0, col=0), then_branch=Block(stmts=[], line=0), else_branch=None, line=0)
False
```

> **CTQ B5** The last line prints `False`.  What goes wrong in a parser if it prints `True`?  Describe what two separate blocks would then hold.

---

## Build Step 6: `pretty` Starts with the Leaves

Model 1's `pretty` printed as it walked.  Yours returns a string, because a test can compare a string and a printout can only be read.  The walk is the same one: one case per node class, and a recursive call per child.  The last line also differs on purpose.  Model 1 fell through to `Unknown:`, and *Try It Yourself* showed a whole subtree vanishing that way.  This one raises an error that names the missing class.

```python
# Step 6, ast_nodes.py
def _bool_text(value: bool) -> str:
    return "true" if value else "false"


def pretty(node, indent: int = 0) -> str:
    """Return an indented view of the tree, two spaces per level."""
    pad = "  " * indent
    nxt = indent + 1
    if isinstance(node, Num):
        return pad + f"Num({node.value})"
    if isinstance(node, Var):
        return pad + f"Var({node.name})"
    raise TypeError(f"pretty: no case for {type(node).__name__}")
```

**You write:** the two remaining leaf cases, above the `raise`.  `Str` prints as `Str('hi')`, which is what `!r` gives you inside an f-string.  `BoolLit` prints as `BoolLit(true)`, in lowercase, using `_bool_text`.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(pretty(Num(10))); print(pretty(Var('x'), 2)); print(pretty(Str('hi'))); print(pretty(BoolLit(True)))"
```

You should see:

```text
Num(10)
    Var(x)
Str('hi')
BoolLit(true)
```

> **CTQ B6** Call `pretty(Break())` now.  What happens, and how is that better than Model 1's `Unknown:` line while you are still adding cases?

---

## Build Step 7: `pretty` for Operators

An operator prints a header line at its own indent, then each operand one level deeper.  Each recursive call returns a finished block of text, so joining the pieces with newlines is all the parent has to do.  That is why the contract says the string has no newline at its start or end.

```python
# Step 7, ast_nodes.py: add above the final raise in pretty
    if isinstance(node, BinOp):
        return "\n".join([pad + f"BinOp({node.op})",
                          ____A3____, pretty(node.right, nxt)])
    if isinstance(node, UnaryOp):
        return "\n".join([pad + f"UnaryOp({node.op})",
                          pretty(node.operand, nxt)])
```

**You write:** the `LogicOp` case, which prints `LogicOp(or)` and then both operands.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(pretty(BinOp('+', Num(2), BinOp('*', Num(3), UnaryOp('-', Var('x')))))); print(pretty(LogicOp('or', Var('a'), Var('b'))))"
```

You should see:

```text
BinOp(+)
  Num(2)
  BinOp(*)
    Num(3)
    UnaryOp(-)
      Var(x)
LogicOp(or)
  Var(a)
  Var(b)
```

> **CTQ B7** Every recursive call here passes `nxt`.  If one passed `indent` instead, what would you see in the first tree, and how would that mislead you about its shape?

---

## Build Step 8: `pretty` for Simple Statements

`Let` and `Assign` put the name on the header line and the value below it.  `Print` has no name to show.  `Break` and `Continue` have no children, so each is one line.

```python
# Step 8, ast_nodes.py: add above the final raise in pretty
    if isinstance(node, Let):
        return "\n".join([pad + f"Let {node.name}", pretty(node.value, nxt)])
    if isinstance(node, Print):
        return "\n".join([pad + "Print", pretty(node.value, nxt)])
    if isinstance(node, Break):
        return pad + "Break"
```

**You write:** the `Assign` case, which prints `Assign x` and then the value, and the `Continue` case.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(pretty(Let('x', Num(1)))); print(pretty(Assign('x', Num(2)))); print(pretty(Print(Var('x')))); print(pretty(Continue()))"
```

You should see:

```text
Let x
  Num(1)
Assign x
  Num(2)
Print
  Var(x)
Continue
```

> **CTQ B8** `Let` and `Assign` print differently although they hold the same fields.  Suppose you printed both as `Bind x`.  Which bug in a parser could you then no longer see in the output?

---

## Build Step 9: `pretty` for Blocks and Control Flow

This step finishes the printer.  `Program` and `Block` print the same way, so one case handles both, and `type(node).__name__` supplies the header.  An `else` branch gets an `Else` line one level below the `If`, and the branch goes one level below that.  `Else` is not a node; it is only a label, so that a reader can tell the else branch from the then-branch.

```python
# Step 9, ast_nodes.py: add above the final raise in pretty
    if isinstance(node, (Program, Block)):
        lines = [pad + type(node).__name__]
        lines += [pretty(s, nxt) for s in node.stmts]
        return "\n".join(lines)
    if isinstance(node, While):
        return "\n".join([pad + "While", pretty(node.condition, nxt),
                          pretty(node.body, nxt)])
    if isinstance(node, If):
        lines = [pad + "If", pretty(node.condition, nxt),
                 pretty(node.then_branch, nxt)]
        if node.else_branch is not None:
            lines.append(pad + "  Else")
            lines.append(pretty(node.else_branch, ____A4____))
        return "\n".join(lines)
```

This check builds the tree for a small `while` program by hand, because you have no parser yet.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(pretty(Program([Let('x', Num(10)), While(BinOp('>', Var('x'), Num(0)), Block([Print(Var('x')), Assign('x', BinOp('-', Var('x'), Num(1)))]))])))"
```

You should see:

```text
Program
  Let x
    Num(10)
  While
    BinOp(>)
      Var(x)
      Num(0)
    Block
      Print
        Var(x)
      Assign x
        BinOp(-)
          Var(x)
          Num(1)
```

> **CTQ B9** On paper, write the output of `pretty` for `If(Var('a'), Block(), Block())`.  Then run it and compare.  Which line in the `If` case produces the only line that has no node behind it?

**Stage 1 is done.**  You can now represent and print every construct, but only for trees you build by hand.  Stage 2 makes the parser build them: go on to Part IV of [Recursive Descent](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-recursivedescent.md), Build Step 10.  Then open the [Stage 4 unparse deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast-unparse.md) after Stage 3.

---

# Answer Key

Try each blank and each piece marked **You write** before you read these.  Reading an answer first turns the step into transcription.  The checks on the slides tell you whether your own version works, so a different version that passes is fine.

### Stage 1, Build Steps 1 to 9: Blanks and Pieces You Write

- **A1** (Step 2): `compare=False`
- **A2** (Step 5): `default_factory=list`
- **A3** (Step 7): `pretty(node.left, nxt)`
- **A4** (Step 9): `indent + 2`

**Step 2.**

```python
# Step 2 answer, ast_nodes.py
@dataclass
class Var:
    name: str             # variable name as it appears in source
    line: int = _pos()
    col: int = _pos()

@dataclass
class Str:
    value: str            # decoded string value (escapes resolved)
    line: int = _pos()
    col: int = _pos()

@dataclass
class BoolLit:
    value: bool           # True or False
    line: int = _pos()
    col: int = _pos()
```

**Step 3.**

```python
# Step 3 answer, ast_nodes.py
@dataclass
class LogicOp:
    op: str               # "and" or "or", separate from BinOp for short-circuit
    left: Any             # left operand expression
    right: Any            # right operand expression (may never be evaluated)
    line: int = _pos()
    col: int = _pos()
```

**Step 4.**

```python
# Step 4 answer, ast_nodes.py
@dataclass
class Assign:
    name: str             # variable name being updated (must already exist)
    value: Any            # new value expression
    line: int = _pos()
    col: int = _pos()


@dataclass
class Continue:
    line: int = _pos()
```

**Step 5.**

```python
# Step 5 answer, ast_nodes.py
@dataclass
class Program:
    stmts: List[Any] = field(default_factory=list)  # top-level statements
```

**Step 6.**

```python
# Step 6 answer, ast_nodes.py: add above the final raise in pretty
    if isinstance(node, Str):
        return pad + f"Str({node.value!r})"
    if isinstance(node, BoolLit):
        return pad + f"BoolLit({_bool_text(node.value)})"
```

**Step 7.**

```python
# Step 7 answer, ast_nodes.py: add above the final raise in pretty
    if isinstance(node, LogicOp):
        return "\n".join([pad + f"LogicOp({node.op})",
                          pretty(node.left, nxt), pretty(node.right, nxt)])
```

**Step 8.**

```python
# Step 8 answer, ast_nodes.py: add above the final raise in pretty
    if isinstance(node, Assign):
        return "\n".join([pad + f"Assign {node.name}", pretty(node.value, nxt)])
    if isinstance(node, Continue):
        return pad + "Continue"
```

### Stage 1: The Questions

**CTQ B1.**  `advance()` is the only call that consumes.  A parser peeks to decide which rule applies, and the rule it picks must still find that token waiting, so a peek must change nothing.

**CTQ B2.**  It would print `False`.  Every tree-shape test would then fail on a correct parser, because the test writes nodes with no position and the parser fills positions in.

**CTQ B3.**  An evaluator must not evaluate the right operand of `true or (1 / 0)`.  A `BinOp` evaluates both operands before it applies the operator, so a separate class gives the evaluator one place to skip the right one.

**CTQ B4.**  `let` creates a new name and `=` updates one that already exists.  With no `x` defined, `let x = 1;` is fine and `x = 1;` is an error, so the evaluator must be able to tell them apart.

**CTQ B5.**  Every block would hold the same list.  A statement added to one block would appear in every other block, and in `Program` too if it shared the declaration.

**CTQ B6.**  It raises `TypeError: pretty: no case for Break`.  The failure stops the run and names the class you still have to write, where `Unknown:` keeps going and hides the subtree.

**CTQ B7.**  The children would line up with their parent, so the output would look like a flat list and the nesting would be invisible.

**CTQ B8.**  A parser that built an `Assign` for `let x = 1;`, or a `Let` for `x = 1;`, would look correct in the output.

**CTQ B9.**  The output has `If`, `  Var(a)`, `  Block`, `  Else`, and `    Block`.  The line `lines.append(pad + "  Else")` produces the one label with no node behind it.

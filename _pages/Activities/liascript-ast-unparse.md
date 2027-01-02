<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast-unparse.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Abstract Syntax Trees: Build It, Stage 4, the Unparser

This deck goes with the in-class [Abstract Syntax Trees](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast.md) slides.  Work through it after class, at your own pace: `unparse`, parentheses only where the tree needs them, the round-trip tests, random trees, and the Stage 4 blanks, questions and answers.  Finish Stage 1 in the [Stage 1 build deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast-build.md) first.

# Part VI: Build It, Stage 4 (at home)

## Build Stage 4: From the Tree Back to Source

Come here after [Parsing Expressions](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-parsingexpressions.md), Part III.  Your parser now reads every construct, so the last stage goes the other way, as Part III's `unparse` did, and then checks both directions against each other.

Part III's cell handled four node types and passed a precedence number down the tree.  Your version handles every node and puts the decision in one helper, `unparse_child`, where the two extra rules this language needs are easy to find: comparisons do not chain, and `not` is a word.  It goes in `ast_nodes.py`, below `pretty`.

---

## Build Step 33: A Number for Every Operator

Parentheses disappeared when the parser built the tree, so `unparse` must decide where to put them back, and that decision compares how tightly two nodes bind.  The table mirrors the ladder from Parsing Expressions: a larger number binds tighter.  Only the order of the numbers matters.

```python
# Step 33, ast_nodes.py
PRECEDENCE = {"or": 1, "and": 2, "not": 3,
              "<": 4, "<=": 4, ">": 4, ">=": 4, "==": 4, "!=": 4,
              "+": 5, "-": 5, "*": ____A5____, "/": ____A5____}
COMPARISON_PREC = 4
UNARY_MINUS_PREC = 7      # above every binary operator
ATOM_PREC = 100           # a literal or a variable never needs parentheses


def prec(node) -> int:
    """Return how tightly a node binds; a larger number binds tighter."""
    if isinstance(node, (BinOp, LogicOp)):
        return PRECEDENCE[node.op]
    if isinstance(node, UnaryOp):
        return PRECEDENCE["not"] if node.op == "not" else UNARY_MINUS_PREC
    return ATOM_PREC
```

Run this check:

```bash
python3 -c "from ast_nodes import *; print(prec(LogicOp('or', Var('a'), Var('b'))), prec(UnaryOp('not', Var('a'))), prec(BinOp('<', Var('a'), Var('b'))), prec(BinOp('*', Var('a'), Var('b'))), prec(UnaryOp('-', Var('a'))), prec(Var('a')))"
```

You should see:

```text
1 3 4 6 7 100
```

> **CTQ B33** `not` has a smaller number than `<`, while unary minus has a larger one than `*`.  Using `not a < b` and `-a * b`, say what tree each source line builds and how the table records it.

---

## Build Step 34: `unparse` Starts with the Leaves

A number comes back through `repr`, so `3` stays `3` and `3.14` stays `3.14`.  A string needs its quotes and its escapes back, because the parser stored the decoded text.  The signature takes an `indent`, which only statements use, in units of four spaces, as the assignment asks.

```python
# Step 34, ast_nodes.py
def escape(value: str) -> str:
    """Turn decoded text back into source text, with its escapes."""
    return (value.replace("\\", "\\\\").replace('"', '\\"')
                 .replace("\n", "\\n").replace("\t", "\\t"))


def unparse(node, indent: int = 0) -> str:
    """Regenerate source text that parses back to the same tree."""
    pad = "    " * indent
    if isinstance(node, Num):
        return repr(node.value)
    if isinstance(node, Str):
        return f'"{escape(node.value)}"'
    raise TypeError(f"unparse: no case for {type(node).__name__}")
```

```python
# Step 34, test_parser.py: add above the main block
def test_unparse_string_escapes():
    assert unparse(Str('quote " tab \t nl \n')) == r'"quote \" tab \t nl \n"'
```

**You write:** the `BoolLit` case, which returns `true` or `false` through `_bool_text`, and the `Var` case, above the `raise`.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(unparse(Num(3)), unparse(Num(3.14)), unparse(Var('x')), unparse(BoolLit(False))); print(unparse(Str('a\tb')))"
```

You should see:

```text
3 3.14 x false
"a\tb"
```

> **CTQ B34** `escape` replaces the backslash first.  Work through the text `a"b`, doing the backslash replacement last instead.  What comes out, and what would it parse back to?

---

## Build Step 35: Parentheses Only Where the Tree Needs Them

A child needs parentheses in three cases.  It binds looser than its parent.  Or it sits at the parent's level and is the right operand, because every binary tier folds left.  Or it sits at the comparison level on either side, because comparisons do not chain.  `(a < b) < c` without its parentheses does not parse at all.

```python
# Step 35, ast_nodes.py
def unparse_child(child, parent_prec: int, is_right: bool) -> str:
    """Unparse an operand, adding parentheses only when the tree needs them."""
    text = unparse(child)
    child_prec = prec(child)
    needs = ____A6____                     # the child binds looser
    if child_prec == parent_prec:
        if parent_prec == COMPARISON_PREC:
            needs = True                   # comparisons never chain bare
        elif ____A7____:
            needs = True                   # right child of a left-fold
    return f"({text})" if needs else text
```

```python
# Step 35, ast_nodes.py: add above the final raise in unparse
    if isinstance(node, (BinOp, LogicOp)):
        p = PRECEDENCE[node.op]
        left = unparse_child(node.left, p, False)
        return f"{left} {node.op} {unparse_child(node.right, p, True)}"
```

**You write:** three tests, above the main block of `test_parser.py`, one for each of the first three lines this check prints.  Each one asserts that `unparse` of a hand-built tree equals the string.  The third one also asserts that `parse_expression` of the string gives the tree back.

Run this check:

```bash
python3 -c "from ast_nodes import *; a, b, c = Var('a'), Var('b'), Var('c'); print(unparse(BinOp('+', Num(2), BinOp('*', Num(3), Num(4))))); print(unparse(BinOp('*', Num(2), BinOp('+', Num(3), Num(4))))); print(unparse(BinOp('-', Num(8), BinOp('-', Num(3), Num(2))))); print(unparse(BinOp('<', BinOp('<', a, b), c))); print(unparse(LogicOp('or', a, LogicOp('and', b, c))))"
```

You should see:

```text
2 + 3 * 4
2 * (3 + 4)
8 - (3 - 2)
(a < b) < c
a or b and c
```

> **CTQ B35** Predict what `unparse(BinOp("-", BinOp("-", Num(8), Num(3)), Num(2)))` prints.  Which line of `unparse_child` decides it, and how does that line treat the same tree with the subtraction on the right?

---

## Build Step 36: Unary Operators

A unary operator has one operand and no left or right to weigh, so it needs only the first rule.  The output differs between the two operators: `-x` has no space, and `not x` must have one, because `notx` lexes as a single identifier.

```python
# Step 36, ast_nodes.py: add above the final raise in unparse
    if isinstance(node, UnaryOp):
        operand = unparse(node.operand)
        if prec(node.operand) < prec(node):
            operand = f"({operand})"
        return ____A8____ if node.op == "not" else f"-{operand}"
```

Run this check:

```bash
python3 -c "from ast_nodes import *; a, b = Var('a'), Var('b'); print(unparse(UnaryOp('-', BinOp('+', a, Num(1))))); print(unparse(UnaryOp('-', UnaryOp('-', a)))); print(unparse(UnaryOp('not', BinOp('<', a, b)))); print(unparse(UnaryOp('not', LogicOp('and', a, b))))"
```

You should see:

```text
-(a + 1)
--a
not a < b
not (a and b)
```

> **CTQ B36** The third line has no parentheses and the fourth does.  Parse each printed line in your head, and say why removing the fourth line's parentheses would change the tree.

---

## Build Step 37: Simple Statements

A statement starts with `pad`, its indent, and ends with its own semicolon.  The expressions inside it never receive `indent`, because an expression does not start a line.

```python
# Step 37, ast_nodes.py: add above the final raise in unparse
    if isinstance(node, Let):
        return f"{pad}let {node.name} = {unparse(node.value)};"
    if isinstance(node, Print):
        return f"{pad}print {unparse(node.value)};"
    if isinstance(node, Break):
        return f"{pad}break;"
```

**You write:** the `Assign` case, which gives `x = 2;`, and the `Continue` case.

Run this check:

```bash
python3 -c "from ast_nodes import *; print(unparse(Let('x', BinOp('+', Num(1), Num(2))))); print(unparse(Assign('x', Num(2)), 1)); print(unparse(Print(Var('x')), 2)); print(unparse(Continue()))"
```

You should see:

```text
let x = 1 + 2;
    x = 2;
        print x;
continue;
```

> **CTQ B37** Compare the second and third lines of the output.  The next step's `Block` will call `unparse(s, indent + 1)` on each statement inside it.  What would a block's statements look like if it called `unparse(s, indent)` instead?

---

## Build Step 38: Blocks and Control Flow

A block opens at the end of the line that introduces it, so `while` and `if` strip the block's leading indent with `lstrip`.  Each statement inside a block goes one level deeper, and the closing brace returns to the outer indent.  This step completes `unparse`.

```python
# Step 38, ast_nodes.py: add above the final raise in unparse
    if isinstance(node, Block):
        inner = "".join(unparse(s, indent + 1) + "\n" for s in node.stmts)
        return pad + "{" + "\n" + inner + pad + "}"
    if isinstance(node, While):
        body = unparse(node.body, indent).lstrip()
        return f"{pad}while {unparse(node.condition)} {body}"
    if isinstance(node, If):
        then = unparse(node.then_branch, indent).lstrip()
        head = f"{pad}if {unparse(node.condition)} {then}"
        if node.else_branch is None:
            return head
        return f"{head} else " + ____A9____
    if isinstance(node, Program):
        return "\n".join(unparse(s) for s in node.stmts)
```

Run this check:

```bash
python3 -c "from parser import parse; from ast_nodes import unparse; print(unparse(parse('let x = 10; while x > 0 { print x; x = x - 1; }'))); print(unparse(parse('if a { print 1; } else if b { } else { print 3; }')))"
```

You should see:

```text
let x = 10;
while x > 0 {
    print x;
    x = x - 1;
}
if a {
    print 1;
} else if b {
} else {
    print 3;
}
```

> **CTQ B38** An `else if` prints as `} else if b {`, although the tree holds an `If` inside `else_branch`.  Which call produces that `if`, and why does `lstrip` make it land on the same line as the closing brace?

---

## Build Step 39: The Round Trip on Fixed Programs

Part III named the law: parse a program, unparse the tree, parse the text again, and the two trees must match.  `==` can test that directly, because Build Step 2 made positions invisible to it, and the unparsed text puts nodes in different columns.  Each program in the list tests the parser and the unparser against each other.

```python
# Step 39, test_parser.py: add above the main block
PROGRAMS = [
    "let x = 1;", "print 8 - (3 - 2);", "print --x;",
    "if a { print 1; } else if b { print 2; } else { print -(x); }",
    "let x = 10;\nwhile x > 0 {\n    print x;\n    x = x - 1;\n}",
    "print not a and b or c;", "print not (a and b);",
    "print -x * 3;", "print true or 1 / 0;",
    "print a < b;\nprint c == true;",
    'let s = "tab\\there \\"quoted\\" back\\\\slash";\nprint s + "!";',
]


def test_round_trip_fixed():
    for source in PROGRAMS:
        tree = parse(source)
        assert parse(unparse(tree)) == tree, f"Round-trip failed on: {source}"
```

**You write:** seven more programs for the list, one each for: precedence with `2 + 3 * 4 - 1`, parentheses with `(2 + 3) * 4`, left association with `8 / 4 / 2`, a block that shadows a name, a `while` holding an `if` with `break` and `continue`, an `if` whose condition uses `>=`, and a float.  Also add a line to the loop that asserts the two trees pretty-print to the same text.

Run this check:

```bash
python3 -c "import test_parser as t; t.test_round_trip_fixed(); print(len(t.PROGRAMS), 'programs round-trip')"
```

You should see:

```text
18 programs round-trip
```

> **CTQ B39** Delete the `is_right` case from `unparse_child` for a moment and rerun the check.  Which program fails first, and what does the assertion message show?  Put the case back.

---

## Build Step 40: Random Trees and the Whole Suite

Your fixed list checks only the programs you thought of.  A generator makes trees you did not think of, with operators nested in combinations no one would write by hand.  This version uses the standard library so that it runs anywhere, and a fixed seed so that every run is the same.  Comparison children are allowed here on purpose: `unparse` has to add the parentheses that make them legal.

```python
# Step 40, test_parser.py: add above the main block
def random_expr(rng, depth):
    """Build one random expression tree at most depth levels deep."""
    if depth == 0 or rng.random() < 0.3:
        return rng.choice([Num(rng.randint(0, 99)), Var(rng.choice("xyz")),
                           Num(round(rng.uniform(0, 9), 2)),
                           BoolLit(rng.random() < 0.5)])
    kind, left = rng.random(), random_expr(rng, depth - 1)
    if kind < 0.1:
        return UnaryOp(rng.choice(["-", "not"]), left)
    right = random_expr(rng, depth - 1)
    if kind < 0.3:
        return LogicOp(rng.choice(["and", "or"]), left, right)
    ops = ["+", "-", "*", "/", "<", "<=", ">", ">=", "==", "!="]
    return BinOp(rng.choice(ops), left, right)
```

```python
# Step 40, test_parser.py: add above the main block
def test_random_expression_round_trip():
    rng = random.Random(374)
    for _ in range(300):
        tree = random_expr(rng, 4)
        text = unparse(tree)
        assert parse_expression(text) == tree, f"round-trip failed: {text!r}"
```

```python
# Step 40, test_parser.py: add at the top
import random
```

Now run the whole suite and read every name in the output.  This is the file you started in Build Step 17.

Run this check:

```bash
python3 test_parser.py
```

You should see this.  If you added tests of your own, your list is longer and the last line counts them:

```text
PASS test_let_shape
PASS test_missing_semicolon
PASS test_bare_equals
PASS test_nested_blocks_shape
PASS test_else_if_chain
PASS test_dangling_else_attaches_to_nearest_if
PASS test_break_continue
PASS test_unclosed_block
PASS test_error_position_on_later_line
PASS test_literals
PASS test_unary_minus_nests
PASS test_left_associativity_division
PASS test_precedence_mul_over_add
PASS test_left_associativity_subtraction
PASS test_parentheses_override_precedence
PASS test_comparison_does_not_chain
PASS test_not_binds_looser_than_comparison
PASS test_or_over_and
PASS test_worked_while_example
PASS test_positions_recorded
PASS test_pretty_worked_example
PASS test_bad_operator
PASS test_mismatched_paren
PASS test_unparse_string_escapes
PASS test_unparse_no_needless_parens
PASS test_unparse_required_parens
PASS test_unparse_right_child_same_precedence
PASS test_round_trip_fixed
PASS test_random_expression_round_trip
29 passed, 0 failed
```

> **CTQ B40** A fixed seed makes this test repeat exactly.  What does that cost you compared with a fresh seed on every run, and which tool in the Property-Based Testing tutorial deals with that cost and also makes a failing tree small?

**The build is complete.**  You typed `ast_nodes.py`, `parser.py`, and `test_parser.py`.  The Parser assignment still asks for things this build does not give you: the Part 1 steps 1.1 to 1.8 on the Parser 1 page, which build the LR(1) tables by hand, Parts 2 and 3 on the Parser 2 page, and the `calculator.py` and `notes.md` deliverables with your hand trace.

---

Next comes a second AST session by hand, then the *Recursive Descent Parsing* activity builds the machine that constructs these trees from tokens.  The Parser assignment later builds the table-driven kind.

### Stage 4, Build Steps 33 to 40: Blanks and Pieces You Write

- **A5** (Step 33): `6`
- **A6** (Step 35): `child_prec < parent_prec`
- **A7** (Step 35): `is_right`
- **A8** (Step 36): `f"not {operand}"`
- **A9** (Step 38): `unparse(node.else_branch, indent).lstrip()`

**Step 34.**

```python
# Step 34 answer, ast_nodes.py: add above the final raise in unparse
    if isinstance(node, BoolLit):
        return _bool_text(node.value)
    if isinstance(node, Var):
        return node.name
```

**Step 35.**

```python
# Step 35 answer, test_parser.py: add above the main block
def test_unparse_no_needless_parens():
    tree = BinOp("+", Num(2), BinOp("*", Num(3), Num(4)))
    assert unparse(tree) == "2 + 3 * 4"


def test_unparse_required_parens():
    tree = BinOp("*", Num(2), BinOp("+", Num(3), Num(4)))
    assert unparse(tree) == "2 * (3 + 4)"


def test_unparse_right_child_same_precedence():
    tree = BinOp("-", Num(8), BinOp("-", Num(3), Num(2)))
    assert unparse(tree) == "8 - (3 - 2)"
    assert parse_expression(unparse(tree)) == tree
```

**Step 37.**

```python
# Step 37 answer, ast_nodes.py: add above the final raise in unparse
    if isinstance(node, Assign):
        return f"{pad}{node.name} = {unparse(node.value)};"
    if isinstance(node, Continue):
        return f"{pad}continue;"
```

**Step 39.**  You may instead type these programs inside the list.

```python
# Step 39 answer, test_parser.py: add above the main block
PROGRAMS += [
    "let x = 2 + 3 * 4 - 1;", "print (2 + 3) * 4;", "print 8 / 4 / 2;",
    "let x = 2;\n{\n    let x = 51;\n    print x;\n}\nprint x;",
    "while x > 0 {\n    x = x - 1;\n    if x == 2 { break; } else { continue; }\n}",
    "if x >= 10 { print x * (x + 1); }", "print 3.14 * r * r;",
]
```

```python
# Step 39 answer, test_parser.py: replace test_round_trip_fixed
def test_round_trip_fixed():
    for source in PROGRAMS:
        tree = parse(source)
        again = parse(unparse(tree))
        assert again == tree, f"Round-trip failed on: {source}"
        assert pretty(again) == pretty(tree), f"Round-trip failed on: {source}"
```

### Stage 4: The Questions

**CTQ B33.**  `not a < b` builds `not (a < b)`, so `not` sits above the comparison and has the smaller number.  `-a * b` builds `(-a) * b`, so the minus sits below the `*` and has the larger number.

**CTQ B34.**  `a"b` becomes `a\"b` after the quote step, and a backslash step done last doubles that new backslash, giving `a\\"b`.  That text reads as a backslash and then a closing quote, so the string ends too early.

**CTQ B35.**  It prints `8 - 3 - 2`.  The `elif is_right` line decides it: the child is on the left, so it gets no parentheses.  With the same subtraction on the right, the same line adds them, giving `8 - (3 - 2)`.

**CTQ B36.**  The third line parses as `not (a < b)` with or without parentheses, because `not` sits above comparison.  Without its parentheses the fourth line parses as `(not a) and b`, a different tree.

**CTQ B37.**  The statements inside a block would line up with its braces instead of sitting one level deeper.  The program would still parse, because the indent means nothing to the lexer, but the text would not match the format that Step 3b asks for.

**CTQ B38.**  `unparse(node.else_branch, indent)` produces the inner `if`, with the indent in front of it.  `lstrip` removes that indent, so the text continues the line that holds `} else `.

**CTQ B39.**  `print 8 - (3 - 2);` fails first, with the message `Round-trip failed on: print 8 - (3 - 2);`.  Unparsed without parentheses, it comes back as `(8 - 3) - 2`.

**CTQ B40.**  A fixed seed tests the same 300 trees forever, so it never finds a new bug.  Hypothesis, in the Property-Based Testing tutorial, varies its inputs and shrinks a failing tree to a small one.  That test, its strategies, and the counterexample you report are yours to write.

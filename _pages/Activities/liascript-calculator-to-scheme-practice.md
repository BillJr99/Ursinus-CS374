<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# From Calculator to Scheme: When Evaluation Fails

This deck goes with the in-class [From Calculator to Scheme](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme.md) slides.  Work through it after class, at your own pace: when evaluation fails, why evaluators use post-order traversal, and the AST-evaluator check questions and exercises.  These are the self-paced extensions that follow the in-class evaluator.

# Extension: When Evaluation Fails (self-paced)

## 2.  Theory: An Error Is a Result Too

Model 1 quietly assumed every tree it received made sense.  Real input does not.  A `Var` node can name something the environment has never heard of.  A `/` node can be handed a zero.  An operator can arrive that the evaluator does not implement.  Each of those is a decision your language has to make *on purpose*, and the decision belongs in `SEMANTICS.md`.

There are three separate questions, and they are easy to run together:

- What counts as an error?  Is `1 / 0` an error, or is it infinity?  Is an unbound variable an error, or does it default to zero?  Different languages answer differently, and both answers are defensible.
- When is it detected?  Your evaluator finds these *while running*, which is the dynamic checking of the *Type Systems* session.  A static checker would find the unbound variable before the program started.
- What does the user see?  An error that says `KeyError: 'prise'` is a bug report about your interpreter.  An error that says `undefined variable 'prise' at line 3, column 12` is a bug report about the user's program.  Only the second is useful, and the difference is entirely in what you chose to carry through the recursion.

The practical consequence: error handling is not an afterthought bolted onto a finished evaluator.  It changes what every branch returns.  Deciding it now is much cheaper than retrofitting it during the project sprints.

## Examples: Three Failures, by Hand

For each tree below, say what your evaluator *should* do, before looking at what Model 3 does.  Write down the message you would want a student in CS174 to see.

| Tree | What is wrong | Your language's answer |
|------|---------------|------------------------|
| `BinOp("/", Num(1), Num(0))` | division by zero | ? |
| `Var("prise")` with `env = {"price": 3}` | a typo: no such name | ? |
| `BinOp("%", Num(7), Num(2))` | operator not implemented | ? |

Look at the middle row.  A helpful interpreter can notice that `prise` is one character away from `price` and say so, which costs about four lines of code.

## Model 3: Errors That Name the Program, Not the Interpreter

This evaluator carries a line and column number on every node, and it raises its own error type when the user's program is at fault:

<!-- run: id=cs374-liascript-calculator-to-scheme-10 viz=env -->
```python
from dataclasses import dataclass
from typing import Any
import difflib

@dataclass
class Num:   value: float; line: int = 0; col: int = 0
@dataclass
class Var:   name: str;    line: int = 0; col: int = 0
@dataclass
class BinOp: op: str; left: Any; right: Any; line: int = 0; col: int = 0

class LangError(Exception):
    """An error in the USER'S program, not in our interpreter."""
    def __init__(self, msg, node):
        super().__init__(f"{msg} (line {node.line}, column {node.col})")

def evaluate(node, env):
    if isinstance(node, Num):
        return node.value

    if isinstance(node, Var):
        if node.name in env:
            return env[node.name]
        near = difflib.get_close_matches(node.name, list(env), n=1, cutoff=0.6)
        hint = f"; did you mean {near[0]!r}?" if near else ""
        raise LangError(f"undefined variable {node.name!r}{hint}", node)

    if isinstance(node, BinOp):
        left  = evaluate(node.left, env)
        right = evaluate(node.right, env)
        if node.op == "/" and right == 0:
            raise LangError("division by zero", node)
        ops = {"+": lambda: left + right, "-": lambda: left - right,
               "*": lambda: left * right, "/": lambda: left / right}
        if node.op not in ops:
            raise LangError(f"operator {node.op!r} is not supported", node)
        return ops[node.op]()

    raise LangError(f"cannot evaluate a {type(node).__name__} node", node)

env = {"price": 3.0, "qty": 4.0}

print("=== Programs that work ===")
for label, tree in [
    ("price * qty", BinOp("*", Var("price", 1, 1), Var("qty", 1, 9), 1, 7)),
    ("price + 1",   BinOp("+", Var("price", 2, 1), Num(1, 2, 9), 2, 7)),
]:
    print(f"  {label:16} = {evaluate(tree, env)}")

print("\n=== Programs that fail, each blaming the right line ===")
failures = [
    ("1 / 0",       BinOp("/", Num(1, 3, 1), Num(0, 3, 5), 3, 3)),
    ("prise + 1",   BinOp("+", Var("prise", 4, 1), Num(1, 4, 9), 4, 7)),
    ("qtyy * 2",    BinOp("*", Var("qtyy", 5, 1), Num(2, 5, 8), 5, 6)),
    ("7 % 2",       BinOp("%", Num(7, 6, 1), Num(2, 6, 5), 6, 3)),
]
for label, tree in failures:
    try:
        evaluate(tree, env)
    except LangError as e:
        print(f"  {label:16} -> {e}")

print("\nCompare with what an unguarded evaluator would have printed:")
print("  KeyError: 'prise'")
print("That is a bug report about the interpreter. The messages above are")
print("bug reports about the user's program, which is the whole difference.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-10) <!-- code-viz link -->

### Reading the Code

- Every node now carries `line` and `col`.  The parser fills these in; the evaluator only has to *pass them along* to the error.  That is why deciding on errors early matters: adding these fields later means touching every node class and every place a node is built.
- `LangError` is a separate class from Python's built-in exceptions on purpose.  When you catch `LangError` in your REPL, you know it is the user's mistake.  When a bare `KeyError` escapes, that is *your* bug, and it should crash loudly.
- The `difflib.get_close_matches` call is the entire "did you mean" feature.  Four lines, and it is what students will remember about your language.
- The `/` check happens *before* the `ops` dictionary is consulted, because `1 / 0` must produce your message rather than Python's `ZeroDivisionError`.
- The final `raise` is a real safety net.  An evaluator that silently returns `None` for an unknown node type produces a wrong answer somewhere far away instead of an error here.

> **Watch out!**  It is tempting to make the evaluator return a sentinel (a placeholder value such as `None` or `-1`) on error instead of raising.  Do not.  A sentinel propagates: `None + 1` fails somewhere else entirely, and the reported line number belongs to innocent code.  Raise at the point of discovery, where you still know which node was to blame.

### Critical Thinking Questions

8.  Model 3 raises on an unbound variable.  Name a real language that instead gives unbound names a default value, and describe one bug that choice makes easy to write and hard to find.
9.  The `line`/`col` fields are threaded through the AST, but the evaluator never *reads* them except when raising.  What would it cost, in lines changed, to add them to a language that did not have them from the start?
10. `LangError` is caught by the caller, not by `evaluate`.  Where should your REPL catch it, and what should it do afterward: exit, or print and continue reading?  What does Python's REPL do?

### Try It Yourself

Give your language a policy for one more failure, and make the message earn its keep.

<!-- run: id=cs374-liascript-calculator-to-scheme-11 viz=env -->
```python
from dataclasses import dataclass
from typing import Any
import difflib

@dataclass
class Num:   value: float; line: int = 0; col: int = 0
@dataclass
class Var:   name: str;    line: int = 0; col: int = 0
@dataclass
class BinOp: op: str; left: Any; right: Any; line: int = 0; col: int = 0

class LangError(Exception):
    def __init__(self, msg, node):
        super().__init__(f"{msg} (line {node.line}, column {node.col})")

def evaluate(node, env):
    if isinstance(node, Num):  return node.value
    if isinstance(node, Var):
        if node.name in env: return env[node.name]
        near = difflib.get_close_matches(node.name, list(env), n=1, cutoff=0.6)
        hint = f"; did you mean {near[0]!r}?" if near else ""
        raise LangError(f"undefined variable {node.name!r}{hint}", node)
    if isinstance(node, BinOp):
        left, right = evaluate(node.left, env), evaluate(node.right, env)

        # TODO 1: decide what "/" by zero does in YOUR language. Pick one and
        #         implement it: raise, return float('inf'), or return 0.
        # TODO 2: add "%" (remainder). What does it do when right is 0?
        #         Your answer should be consistent with your TODO 1 choice.

        ops = {"+": lambda: left + right, "-": lambda: left - right,
               "*": lambda: left * right, "/": lambda: left / right}
        if node.op not in ops:
            raise LangError(f"operator {node.op!r} is not supported", node)
        return ops[node.op]()
    raise LangError(f"cannot evaluate a {type(node).__name__} node", node)

for label, tree in [("7 % 2", BinOp("%", Num(7,1,1), Num(2,1,5), 1, 3)),
                    ("7 % 0", BinOp("%", Num(7,2,1), Num(0,2,5), 2, 3)),
                    ("1 / 0", BinOp("/", Num(1,3,1), Num(0,3,5), 3, 3))]:
    try:
        print(f"  {label:8} = {evaluate(tree, {})}")
    except LangError as e:
        print(f"  {label:8} -> {e}")
    except ZeroDivisionError as e:
        # Catching this separately is itself the lesson: until you decide,
        # Python decides for you, and its message names no line of the
        # user's program.
        print(f"  {label:8} -> raw Python {type(e).__name__}: {e}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-11) <!-- code-viz link -->

Expected output as written: the first two report that `%` is unsupported, and the third divides by zero.  Once your TODOs are in, write the three resulting behaviors into `SEMANTICS.md` as one sentence each.  Your Team Language Project's `SEMANTICS.md` records rules like these.

---

# Extension: Tree Traversal, Why Post-Order, Not Breadth-First (self-paced)

## Model 4: BFS vs DFS, Why Evaluators Use Post-Order

When you evaluate an AST, you always use *depth-first, post-order* traversal: left child first, right child next, then the current node.  Depth-first search (DFS) follows one branch all the way down before it moves to the next branch.  Breadth-first search (BFS) visits the tree level by level instead: the root, then all of its children, then all of their children.  BFS looks simpler, so why not use it?  This model runs both traversals on the same tree and makes the answer concrete.  Evaluating a node requires its children's *values*, and those exist only after the children have been fully evaluated.  BFS visits a node before any of its children, so it can never satisfy the "children before parent" requirement of evaluation.

> *Adapted from [`bfs.py`](https://github.com/chuckallison/foundations-of-computing/blob/main/code/bfs.py) in *Foundations of Computing* by Chuck Allison (Fresh Sources, Inc.), used under the [MIT License](https://github.com/chuckallison/foundations-of-computing/blob/main/LICENSE).*

<!-- run: id=cs374-liascript-calculator-to-scheme-12 viz=env -->
```python
from dataclasses import dataclass, field
from typing import Optional, Any
from collections import deque

@dataclass
class TreeNode:
    label: str
    children: list = field(default_factory=list)

def bfs_traversal(root: TreeNode) -> list[str]:
    """Breadth-first (level-by-level) traversal."""
    if root is None:
        return []
    result = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        result.append(node.label)
        for child in node.children:
            queue.append(child)
    return result

def dfs_postorder(root: TreeNode) -> list[str]:
    """Depth-first, post-order traversal: children before parent."""
    if root is None:
        return []
    result = []
    for child in root.children:
        result.extend(dfs_postorder(child))
    result.append(root.label)   # parent LAST
    return result

def dfs_preorder(root: TreeNode) -> list[str]:
    """Depth-first, pre-order traversal: parent before children."""
    if root is None:
        return []
    result = [root.label]       # parent FIRST
    for child in root.children:
        result.extend(dfs_preorder(child))
    return result

# Expression tree for  (1 + 2) * 3
#       *
#      / \
#     +   3
#    / \
#   1   2
# Represented as a general tree (each internal node has a list of children):
expr_tree = TreeNode('*', [
    TreeNode('+', [
        TreeNode('1'),
        TreeNode('2'),
    ]),
    TreeNode('3'),
])

bfs_order   = bfs_traversal(expr_tree)
post_order  = dfs_postorder(expr_tree)
pre_order   = dfs_preorder(expr_tree)

print("=== (1 + 2) * 3 ===")
print(f"  BFS order:       {' '.join(bfs_order)}")
print(f"  DFS pre-order:   {' '.join(pre_order)}")
print(f"  DFS post-order:  {' '.join(post_order)}")

print()
print("Why post-order works for evaluation:")
print("  Post-order visits '1' then '2' then '+', so when we")
print("  process '+' both operand values are already known.")
print()
print("Why BFS does NOT work for evaluation:")
print("  BFS visits '*' before '+' (at level 0 before level 1),")
print("  but to evaluate '*' we need the VALUE of '+' first.")

# Simulate evaluation with post-order
def eval_postorder(root: TreeNode) -> float:
    """Evaluate an expression tree using post-order recursion."""
    if not root.children:            # leaf node
        return float(root.label)
    child_vals = [eval_postorder(c) for c in root.children]
    a, b = child_vals                # lambdas, as in Model 2: only the selected operator runs
    ops = {'+': lambda: a + b, '-': lambda: a - b,
           '*': lambda: a * b, '/': lambda: a / b}
    return ops[root.label]()

print(f"\nEvaluated result: {eval_postorder(expr_tree)}  (expected 9.0)")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-12) <!-- code-viz link -->

**CTQ M4.1** The BFS order for `(1 + 2) * 3` is `* + 3 1 2`.  Explain exactly why you *cannot* evaluate the tree by processing nodes in this order.  Which node in the BFS order is visited before its children's values are available?

**CTQ M4.2** Post-order guarantees that every node is processed *after all its descendants*.  Is this property true of DFS pre-order as well?  Give a concrete example of a case where pre-order evaluation fails for the same reason BFS fails.

**CTQ M4.3** The `eval_postorder` function uses recursion, so the call stack is implicit.  Rewrite it iteratively using an explicit stack, producing the same result.  What is the relationship between the recursive call stack and the explicit stack you used?

---

## Check Your Understanding: The AST Evaluator

An evaluator that processes an AST uses which traversal order?

[( )] Breadth-first (level by level)
[( )] Pre-order (root before children)
[(X)] Post-order (children before root)
[( )] In-order (left child, root, right child)

A pretty-printer that prints operators *between* their operands uses which traversal?

[( )] Post-order
[( )] Pre-order
[(X)] In-order (with parentheses)
[( )] Breadth-first

The BFS traversal of the tree for `(1 + 2) * 3` visits nodes in order:

[( )] `1 2 + 3 *`: that is post-order, the evaluation order
[(X)] `* + 3 1 2`: the root first, then level 1, then the leaves
[( )] `* + 1 2 3`: BFS does not skip the `3` at level 1
[( )] `1 + 2 * 3`: that is in-order, what a pretty-printer uses

---

In Model 3, why does `evaluate` raise at the node where the problem is found rather than returning a sentinel value?

[(X)] A sentinel propagates, so the failure surfaces far from its cause and blames the wrong line
[( )] Python does not allow a function to return `None`
[( )] Raising is faster than returning
[( )] The parser cannot attach line numbers unless an exception is raised

---

## Exercises: The AST Evaluator

1.  *Three traversals.*  Build the expression tree for `a * b + c * d` (where `+` is the root).  Write out all three traversal orders by hand, then verify with code.

2.  *BFS on a program AST.* Consider the AST for:
   ```
   while (x > 0) {
       x = x - 1;
       print x;
   }
   ```
   Draw the tree.  Then list the nodes in BFS order and in post-order.  Explain why the evaluator *must* use post-order for the body and cannot use BFS.

3.  *Iterative post-order.*  Rewrite `eval_postorder` using an explicit stack (no recursion).  Test it on the tree from Model 4 (above), on your tree from Exercise 1, and on an AST from the *Abstract Syntax Trees* activity.

4.  *Tree statistics.*  Write `max_depth(root)` and `node_count(root)` as tree walks.  For the BFS traversal of a complete binary tree of depth 4, how many nodes are at level 3?  Verify with code.

5.  *Interpreter extension.*  In your interpreter's `evaluate` function, add a `depth` counter that increments on each recursive call and prints the current depth at each node.  Run it on a deeply nested expression like `((((1 + 2) + 3) + 4) + 5)`.  What is the maximum depth, and how does it relate to the number of operators?

---

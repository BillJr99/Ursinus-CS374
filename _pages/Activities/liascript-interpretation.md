<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-interpretation.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Tree-Walking Interpretation with Control Flow

The lexer turned characters into tokens and the parser turned tokens into a tree.  Today the evaluator turns that tree into values, and it is the part that runs your program.  One meeting covers both halves: expressions, which produce a value, and statements, which change what runs next.  You will trace the evaluator by hand before you run it, so the code is a check on your prediction rather than a surprise.

> **Before You Begin:** This activity follows *Calculator with Variables*.  The symbol table and its two operations, assignment and lookup, are already yours from that deck.  Here we keep the same table and add the parent link an interpreter needs once a block opens its own scope.

## Learning Goals

By the end of this activity, you will be able to:

- Evaluate an arithmetic, boolean, or comparison expression by walking its abstract syntax tree in post-order
- Explain what an assignment changes and what a print outputs, using the environment
- State the rule for `if` (evaluate the condition, then exactly one branch) and for `while` (repeat while the condition holds)
- Trace a small program by hand and compare it with the evaluator's output

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Trace each model on paper before you run it, then compare.  The Recorder posts your answers to the Class Activity Questions discussion board, and the Presenter reports where your group disagreed.  After class, answer the reflection prompt in your notebook.

## Key Concepts

| Term | Plain-English Definition | Example |
|------|--------------------------|---------|
| Expression | A piece of code that computes a value. | `3 + price * 2` |
| Value | The finished result of an expression. | `13.0` |
| Abstract syntax tree (AST) | The tree the parser builds; each node is one construct. | `+` with children `3` and `*` |
| Environment | The symbol table from *Calculator with Variables*, given a parent link so a block can hold its own names. | `price` maps to `5.0` |
| Statement | A piece of code that does something rather than computes a value. | `x = x + 1;` |
| Post-order | Visit every child before the node that combines them. | evaluate `3`, then `price * 2`, then `+` |
| Truthiness | Which values a condition accepts as true. | `0` is false, other numbers true |

## Today's Plan

1. Part I, expressions: the evaluator as a fold over the tree (Models 1 and 2)
2. Part II, statements and control flow: assignment, print, `if`, and `while` (Models 3 and 4)
3. Two practice tasks, a troubleshooting table, and the reflection prompt

---

# Part I: Evaluating Expressions

## Model 1: The Evaluator Is a Fold

The evaluator computes the value of a node from the values of its children, and it uses the same rule at every node.  Because it visits the children first, the order is *post-order*: the deepest nodes settle before the node that combines them.

Here is the tree for `3 + price * 2`, with `price` bound to `5.0`:

```text
      +
     / \
    3   *
       / \
   price  2
```

Trace it:

```text
eval(+)          = eval(3) + eval(*)
eval(3)          = 3
eval(*)          = eval(price) * eval(2)
eval(price)      = 5.0      (look up price in the environment)
eval(2)          = 2
eval(*)          = 5.0 * 2 = 10.0
eval(+)          = 3 + 10.0 = 13.0
```

The tree already encodes precedence: `*` is deeper than `+`, so it settles first.  The evaluator never needs a separate precedence rule; it just walks the tree.

> **Predict, then run.**  What does the evaluator return for `-(price + 1)` when `price` is `5.0`?  Write the post-order steps before you check them.

## Model 2: Statements Change the Environment

Expressions produce values; statements do things.  The two statements you need today are `assign` and `print`.  `assign` updates the nearest binding of a name in the environment, and `print` writes a value and returns nothing.

Here is a small evaluator for expressions and the two statements.  It builds on the symbol table from *Calculator with Variables*: the same `define`, `lookup`, and `assign`, with one added `_parent` link so a block opens its own scope.

<!-- run: id=cs374-liascript-interpretation-1 viz=env -->
```python
class LangNameError(Exception):
    pass

class Environment:
    def __init__(self, parent=None):
        self._bindings = {}
        self._parent = parent

    def define(self, name, value):
        self._bindings[name] = value

    def lookup(self, name):
        if name in self._bindings:
            return self._bindings[name]
        if self._parent is not None:
            return self._parent.lookup(name)
        raise LangNameError(f"Undefined variable '{name}'")

    def assign(self, name, value):
        if name in self._bindings:
            self._bindings[name] = value
        elif self._parent is not None:
            self._parent.assign(name, value)
        else:
            raise LangNameError(f"Undefined variable '{name}'")

def eval_expr(node, env):
    kind = node[0]
    if kind == "num":
        return float(node[1])
    if kind == "var":
        return env.lookup(node[1])
    if kind == "+":
        return eval_expr(node[1], env) + eval_expr(node[2], env)
    if kind == "-":
        return eval_expr(node[1], env) - eval_expr(node[2], env)
    if kind == "*":
        return eval_expr(node[1], env) * eval_expr(node[2], env)
    raise ValueError(f"no rule for {kind}")

def eval_stmt(node, env):
    kind = node[0]
    if kind == "assign":
        env.assign(node[1], eval_expr(node[2], env))
        return None
    if kind == "print":
        print(eval_expr(node[1], env))
        return None
    raise ValueError(f"no rule for {kind}")

env = Environment()
env.define("price", 5.0)
env.define("qty", 2)
tree = ("+", ("num", 3), ("*", ("var", "price"), ("var", "qty")))
print("3 + price * qty =", eval_expr(tree, env))
eval_stmt(("assign", "qty", ("num", 5)), env)
print("after qty = 5:", eval_expr(("var", "qty"), env))
```

@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

> **You should see.**  `3 + price * qty = 13.0`, then `after qty = 5: 5.0`.  The assignment changed the binding `qty` in the environment, and the next lookup saw the new value.

---

# Part II: Control Flow

## Model 3: `if` Evaluates Exactly One Branch

An `if` node has three children: a condition and two branches.  The rule is **non-strict**: evaluate the condition, then evaluate *only* the branch that the condition selects.  The other branch is never touched.

This matters because a branch can fail.  In `if c then 1 else 1/0`, a strict evaluator would evaluate `1/0` and crash even when `c` is true.  A non-strict one evaluates `1` and returns it.

Truthiness decides which branch runs.  This evaluator uses one policy: `0` is false and every other number is true, and a boolean is itself.  A language can choose another policy (booleans only, or C-style), and the choice changes which programs run.

> **Predict, then run.**  What does `if 0 then 1 else 2` return?  What about `if 3 then 1 else 1/0`?

## Model 4: `while` Repeats While the Condition Holds

A `while` node has a condition and a body.  The rule is: evaluate the condition; if it is true, evaluate the body and repeat; if it is false, stop and return nothing.  The environment persists across iterations, so the body can change the condition.

Trace this program by hand, with `x` starting at `3`:

```text
while x > 0:
    print x
    x = x - 1
```

```text
x = 3   x > 0 is true    print 3    x = 2
x = 2   x > 0 is true    print 2    x = 1
x = 1   x > 0 is true    print 1    x = 0
x = 0   x > 0 is false   stop
```

The output is `3 2 1`.  The loop ends because the body changed `x`; a body that never changes the condition runs forever.

> **Predict, then run.**  What does the loop print if `x` starts at `0`?  What if the body is `print x` with no assignment?

---

## Practice

**Task 1.**  Add a `neg` node for unary minus to `eval_expr`, then evaluate `-(price + 1)` with `price` bound to `5.0`.

You've succeeded when the cell prints `-6.0` and your hand trace matches it.

**Task 2.**  Add an `if` node to `eval_stmt` with the truthiness policy above, then run `if 3 then 1 else 1/0`.

You've succeeded when the cell prints `1.0` and does not raise `ZeroDivisionError`.

## Troubleshooting

| Symptom | What it means | What to try |
|---------|---------------|-------------|
| `no rule for while` | The evaluator reached a node it does not handle. | Add the `while` branch, or check the node's tag. |
| `Undefined variable 'x'` | A lookup walked the whole chain and found no binding. | Define `x` before the statement that reads it. |
| `1/0` raised even when the condition was true | The evaluator is strict: it evaluated both branches. | Evaluate only the selected branch. |
| The loop never ends | The body never makes the condition false. | Change the variable the condition reads. |
| `3 + price * qty` gives `16.0` | The tree was read as `(3 + price) * qty`. | Check the tree's shape; `*` must be deeper than `+`. |

## Reflection

- Where does the post-order rule show up in your own trace of `3 + price * 2`?
- A language accepts any nonzero number as true; another accepts only `true` and `false`.  Which is easier to reason about, and what does the other buy?
- What is one thing the evaluator cannot do yet that your Team Language Project will need?

## Extensions (self-paced, no points)

- Add a `and` / `or` node that short-circuits: `1/0 or true` returns `true` without evaluating `1/0`.
- Add a `begin` node that evaluates a list of statements in order and returns the last value.

<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# From Calculator to Scheme

In *Calculator with Variables* we gave the calculator names, and then we got stuck: it computes as it reads, so it cannot skip a branch or run anything twice.  Today you turn it into a language you have already written programs in, Scheme, in five steps.  Each step adds one idea, and you can run the code after each one.

```text
calculator          computes while it reads
 + variables        a symbol table
 Step 1: read       text becomes nested lists, and nothing is computed yet
 Step 2: evaluate   a recursive walk over those lists
 Step 3: define     the symbol table comes back
 Step 4: if         the first thing that must not evaluate all of its parts
 Step 5: quote      lists as data, because code and data are the same lists
```

## Learning Goals

By the end of this activity, you will be able to:

- Explain why a language with conditionals must separate reading a program from evaluating it
- Read an S-expression into nested lists with a small recursive reader
- Write a recursive evaluator, and trace its children-first order on a small expression
- Add definitions and lookups with a symbol table
- Explain why `if` must be a special form rather than a primitive
- Use `quote` to treat a list as data, and explain what it means for code and data to be the same structure

> **Before You Begin:** You need *Calculator with Variables*, and the Scheme you learned at the start of the term.

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Think each model and question through on your own first, then talk it over with your group.

---

## How Today Runs

| Segment | What your team does |
|---------|---------------------|
| Why the calculator stops working | Answer CTQ 0.1 from what you found in *Calculator with Variables* |
| Steps 1 and 2: Read, Then Evaluate | Run both cells, trace `(+ 1 (* 2 3))`, and answer CTQs 1.1-2.2 |
| Step 3: Define | Run the cell, and answer CTQ 3.1 |
| Step 4: If | Predict first, run the cell, and answer CTQs 4.1 and 4.2 |
| Where this goes | Read the Interpreter connection, and name what is still missing |
| Mock technical interview (last 25 minutes) | Pair with someone from another team, and use the question bank in the [Demo Day Guide](https://www.billmongan.com/Ursinus-CS374/Tutorials/DemoDayGuide) |
| After class: Step 5, Quote | Run the cell, and answer CTQs 5.1 and 5.2 on your own |

---

# Why the Calculator Stops Working

The calculator's `F` computes a value the moment it reads a number.  That is fine for arithmetic.  Now suppose a program says this:

```text
if x = 0 then 1 / x else x
```

A parser that computes as it reads would divide by zero on a branch that was never meant to run.  A function body is worse, because it has to run again on every call, long after it was read.

The fix is to stop computing during the parse: reading produces a structure, and a separate step walks that structure.  Parsers usually build a tree of node objects for this, which is what the *Abstract Syntax Trees* activity showed.  Scheme can be simpler, because its programs are already written as nested lists, so the structure is a list.

> **CTQ 0.1** Name two things a compute-while-reading calculator can never do, and say why.

---

# Step 1: Read

The grammar has one choice to make, and one token decides it, so this is the smallest LL(1) parser you have seen:

```text
datum -> NUMBER | SYMBOL | ( datum* )
```

<!-- run: id=cs374-liascript-calculator-to-scheme-1 viz=env -->
```python
# Step 1: read the text into nested Python lists, and compute nothing yet.
def tokenize(text):
    return text.replace("(", " ( ").replace(")", " ) ").split()

def read(tokens):
    token = tokens.pop(0)
    if token == "(":
        items = []
        while tokens[0] != ")":
            items.append(read(tokens))
        tokens.pop(0)                      # the closing )
        return items
    try:
        return int(token)
    except ValueError:
        return token                       # a symbol, kept as a string


print(tokenize("(+ 1 (* 2 3))"))
print(read(tokenize("(+ 1 (* 2 3))")))
print(read(tokenize("7")))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-1) <!-- code-viz link -->

> **CTQ 1.1** Where is the recursion, and which grammar rule does it match?

> **CTQ 1.2** What does the reader do with the meaning of `+`?  Why is that a good thing?

---

# Step 2: Evaluate

Evaluation is recursion over that list: evaluate the parts, and combine them.

<!-- run: id=cs374-liascript-calculator-to-scheme-2 viz=env -->
```python
def tokenize(text):
    return text.replace("(", " ( ").replace(")", " ) ").split()

def read(tokens):
    token = tokens.pop(0)
    if token == "(":
        items = []
        while tokens[0] != ")":
            items.append(read(tokens))
        tokens.pop(0)                      # the closing )
        return items
    try:
        return int(token)
    except ValueError:
        return token                       # a symbol, kept as a string


# Step 2: evaluate.  A number is itself.  A list is an operator and its operands.
def evaluate(x):
    if isinstance(x, int):
        return x
    op, *args = x
    values = [evaluate(a) for a in args]   # post-order: children first
    if op == "+":
        return sum(values)
    if op == "*":
        result = 1
        for v in values:
            result *= v
        return result
    if op == "-":
        return values[0] - values[1]
    raise NameError(f"unknown operator {op}")


def run(text):
    return evaluate(read(tokenize(text)))


print(run("(+ 1 (* 2 3))"))
print(run("(- 10 (+ 1 2))"))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-2) <!-- code-viz link -->

```text
evaluate(['+', 1, ['*', 2, 3]])
  evaluate(1)                  -> 1
  evaluate(['*', 2, 3])
    evaluate(2)                -> 2
    evaluate(3)                -> 3
                               -> 6
                               -> 7
```

The children finish before the parent can combine them.  That order is called post-order.

> **CTQ 2.1** Compare this with the board calculator's `E`.  Where does each one do the addition, and when?

> **CTQ 2.2** Add `/` to `evaluate`.  What did it take?

---

# Step 3: Define

The symbol table comes back here.  A symbol evaluates by lookup, and `define` writes to the table.  The operators moved into the same table, so `+` is a name whose value is a function.

<!-- run: id=cs374-liascript-calculator-to-scheme-3 viz=env -->
```python
def tokenize(text):
    return text.replace("(", " ( ").replace(")", " ) ").split()

def read(tokens):
    token = tokens.pop(0)
    if token == "(":
        items = []
        while tokens[0] != ")":
            items.append(read(tokens))
        tokens.pop(0)                      # the closing )
        return items
    try:
        return int(token)
    except ValueError:
        return token                       # a symbol, kept as a string


# Step 3: a symbol table, the same dictionary as the calculator with variables.
PRIMITIVES = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "=": lambda a, b: a == b,
    "<": lambda a, b: a < b,
}
symbols = dict(PRIMITIVES)

def evaluate(x):
    if isinstance(x, int):
        return x
    if isinstance(x, str):
        if x not in symbols:
            raise NameError(f"undefined name {x}")
        return symbols[x]                   # lookup
    if x[0] == "define":
        symbols[x[1]] = evaluate(x[2])      # assignment
        return None
    function, *args = [evaluate(part) for part in x]
    return function(*args)


def run(text):
    tokens = tokenize(text)
    while tokens:
        result = evaluate(read(tokens))
        if result is not None:
            print(result)


run("""
(define x 3)
(define y (+ (* x 2) 1))
y
(* x y)
""")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-3) <!-- code-viz link -->

> **CTQ 3.1** Why does `define` need its own check, ahead of the general call at the end of `evaluate`?  What would go wrong if `define` were treated as a call?

---

# Step 4: If

Predict before you run: what should `(if (= x 0) (/ 1 0) x)` do when `x` is 3?  This Scheme has no `/`, so evaluating that branch would be an error you can see.

<!-- run: id=cs374-liascript-calculator-to-scheme-4 viz=env -->
```python
def tokenize(text):
    return text.replace("(", " ( ").replace(")", " ) ").split()

def read(tokens):
    token = tokens.pop(0)
    if token == "(":
        items = []
        while tokens[0] != ")":
            items.append(read(tokens))
        tokens.pop(0)                      # the closing )
        return items
    try:
        return int(token)
    except ValueError:
        return token                       # a symbol, kept as a string


# Step 4: if, which must not evaluate all of its parts.
PRIMITIVES = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "=": lambda a, b: a == b,
    "<": lambda a, b: a < b,
}
symbols = dict(PRIMITIVES)

def evaluate(x):
    if isinstance(x, int):
        return x
    if isinstance(x, str):
        if x not in symbols:
            raise NameError(f"undefined name {x}")
        return symbols[x]                   # lookup
    if x[0] == "define":
        symbols[x[1]] = evaluate(x[2])      # assignment
        return None
    if x[0] == "if":                        # a special form: evaluate only one branch
        test, yes, no = x[1:]
        return evaluate(yes if evaluate(test) else no)
    function, *args = [evaluate(part) for part in x]
    return function(*args)


def run(text):
    tokens = tokenize(text)
    while tokens:
        result = evaluate(read(tokens))
        if result is not None:
            print(result)


run("""
(define x 3)
(if (< x 5) 100 200)
(if (= x 0) (/ 1 0) x)
""")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-4) <!-- code-viz link -->

The general call at the end of `evaluate` evaluates every part first.  `if` cannot go through there, or both branches would run.  A form that decides for itself what to evaluate is called a **special form**, and `define` was one too.

> **CTQ 4.1** Move the `if` check below the line that evaluates all the parts.  What happens on the program above, and why?

> **CTQ 4.2** `and` should stop at the first false value.  Should it be a primitive or a special form?  Add it to the cell, and test `(and (= x 0) (/ 1 0))`.

---

# Step 5: Quote

> **After class:** Do this step on your own.  In class, go on to *Where This Goes*, and then to the mock technical interview.

`(1 2 3)` looks like a call to a function named `1`.  To talk about a list instead of running it, you need a form that hands back its operand unevaluated.

<!-- run: id=cs374-liascript-calculator-to-scheme-5 viz=env -->
```python
def tokenize(text):
    return text.replace("(", " ( ").replace(")", " ) ").split()

def read(tokens):
    token = tokens.pop(0)
    if token == "(":
        items = []
        while tokens[0] != ")":
            items.append(read(tokens))
        tokens.pop(0)                      # the closing )
        return items
    try:
        return int(token)
    except ValueError:
        return token                       # a symbol, kept as a string


# Step 5: quote and lists.  Code and data are now the same nested lists.
PRIMITIVES = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "=": lambda a, b: a == b,
    "<": lambda a, b: a < b,
    "car": lambda p: p[0],
    "cdr": lambda p: p[1:],
    "cons": lambda a, p: [a] + p,
    "null?": lambda p: p == [],
}
symbols = dict(PRIMITIVES)

def evaluate(x):
    if isinstance(x, int):
        return x
    if isinstance(x, str):
        if x not in symbols:
            raise NameError(f"undefined name {x}")
        return symbols[x]                   # lookup
    if x[0] == "define":
        symbols[x[1]] = evaluate(x[2])      # assignment
        return None
    if x[0] == "quote":                     # data: hand back the list, unevaluated
        return x[1]
    if x[0] == "if":                        # a special form: evaluate only one branch
        test, yes, no = x[1:]
        return evaluate(yes if evaluate(test) else no)
    function, *args = [evaluate(part) for part in x]
    return function(*args)


def run(text):
    tokens = tokenize(text)
    while tokens:
        result = evaluate(read(tokens))
        if result is not None:
            print(result)


run("""
(define nums (quote (1 2 3)))
(car nums)
(cdr nums)
(cons 0 nums)
(null? (quote ()))
(quote (+ 1 2))
""")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-5) <!-- code-viz link -->

Look at the last line of output: `(+ 1 2)` is a program, and with `quote` it is also three pieces of data.

> **CTQ 5.1** Why must `quote` be a special form?

> **CTQ 5.2** Trace `(car (cdr (quote (1 2 3))))` through `evaluate`.  Which parts are evaluated, and which are not?

---

# Where This Goes

With Step 5, you have numbers, names, conditionals, and lists in about fifty lines.  Three things are missing:

- **Functions.**  `lambda` needs somewhere for its parameters to live.  One dictionary will not do, for the same reason it could not hold two `x`s.  *Scope Chains and Closures* adds it, to this same code.
- **A real parser.**  The Team Language Project's Interpreter starter has the same shape in C, with Flex and Bison doing the reading: its `items` rule builds these same lists.
- **Better errors.**  [Error Handling](https://www.billmongan.com/Ursinus-CS374/Tutorials/ErrorHandling) covers errors that name the program instead of the interpreter.

---

**In-class work on this activity stops here.**  The last 25 minutes of class are the mock technical interview, in the [Demo Day Guide](https://www.billmongan.com/Ursinus-CS374/Tutorials/DemoDayGuide).  Finish Step 5 after class.  Everything below is self-paced.  It is the same evaluator built with explicit AST node classes in place of lists, with control flow, statements, and a REPL, for a language with ordinary syntax.

# Extension: Evaluation Is a Fold over an AST (self-paced)

## 0.  Interpreters and Compilers: When Does Translation Happen?

Before you write the evaluator, place it on the map.  There are two ways to make source text run, and the difference is *when* the translation work happens.  An interpreter reads the AST and computes values now.  A compiler translates the AST into another language, such as machine code or bytecode, that runs later.

| | **Interpreter** (what you build in this course) | **Compiler** |
|---|---|---|
| What it does with the AST | Walks it and computes values *now* | Translates it into another language (machine code, bytecode) to run *later* |
| When errors like `1 + "hello"` surface | While the program runs, at that expression | Possibly before the program runs at all |
| Cost model | Pays a small translation tax on every execution of every node | Pays translation once, then runs at full speed |
| Change the source? | Run it again | Recompile first |

The pipeline you have built so far (lexer -> parser -> AST) is the same for both.  They part ways only at this step.  A compiler for your class language would take the very same AST your parser produces and emit instructions instead of values.  (The compile-link-load extension of *Parsing Expressions and Table-Driven Parsing* and the *Build a Bytecode VM* tutorial walk that path.)  Everything you learn today about evaluation order and environments (the store of variable values) applies to both.

Quick check: a tree-walking interpreter and a compiler for the same language both receive the AST for `x * (y + 1)`.  What does each produce from it?

- [( )] Both produce the numeric answer
- [(X)] The interpreter produces the numeric answer; the compiler produces code that will compute it when run
- [( )] The interpreter produces machine code; the compiler produces the answer
- [( )] Both produce new source text in a different language

**The value of any expression is computed entirely from the values of its sub-expressions.**  A number node is its own value.  An addition node evaluates both children and adds the results.  This recursive definition is both the formal meaning of the language and the literal shape of the code you will write.

## 1.  The Recursive Definition of Meaning

The value of a node is defined in terms of the values of its children.  Written as rules, the definition looks like this:

$$
\mathcal{E}[\![\text{Num}(n)]\!] = n \qquad
\mathcal{E}[\![\text{BinOp}(+, l, r)]\!] = \mathcal{E}[\![l]\!] + \mathcal{E}[\![r]\!]
$$

Read $\mathcal{E}$ as "the value of."  The first rule says the value of a number node is the number itself.  The second says the value of an addition node is the value of its left child plus the value of its right child.  There is one such rule for every node class.  To apply them, evaluate the children first (post-order, exactly as Model 2 of the AST module predicted), then combine the results with the node's operation.  Functional programmers call this pattern a fold: one function walks the whole structure and combines each node's children into a single result.  Where the pretty-printer printed, the evaluator returns.  The recursion structure is identical, which is why "tree walk" is the most accurate possible name.

---

**Model 1 preview:** This model is the smallest complete core of a tree-walking evaluator.  It handles numbers, variables, unary negation, and the four arithmetic operators.  Every case follows the same pattern: inspect the node type, evaluate any children recursively, then combine.  The environment, `env`, is a Python dictionary that maps each variable name to its current value.  It is passed into every call so that a variable lookup always sees the current state.

## Model 1: The Evaluator, Build it from Scratch

This is the complete evaluator.  Every line matters.  Read it, trace it, then run it:

<!-- run: id=cs374-liascript-calculator-to-scheme-6 viz=env -->
```python
from dataclasses import dataclass, field
from typing import Any, Optional

# --- AST Node Definitions ---------------------------------------------------
@dataclass
class Num:
    value: float

@dataclass
class Var:
    name: str

@dataclass
class UnaryOp:
    op: str
    operand: Any

@dataclass
class BinOp:
    op: str
    left: Any
    right: Any

# --- The Evaluator ----------------------------------------------------------
def evaluate(node, env):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Var):
        if node.name not in env:
            raise NameError(f"undefined variable {node.name!r}")
        return env[node.name]
    if isinstance(node, UnaryOp):
        val = evaluate(node.operand, env)
        return -val if node.op == "-" else val
    if isinstance(node, BinOp):
        left  = evaluate(node.left, env)   # children first: post-order
        right = evaluate(node.right, env)
        if node.op == "+": return left + right
        if node.op == "-": return left - right
        if node.op == "*": return left * right
        if node.op == "/":
            if right == 0:
                raise ZeroDivisionError("division by zero in your language")
            return left / right
        if node.op == "**": return left ** right
        raise ValueError(f"unknown operator {node.op!r}")
    raise TypeError(f"cannot evaluate {node!r}")

# --- Test --------------------------------------------------------------------
env = {"price": 5.0, "qty": 3}

# 3 + price * 2   (tree encodes precedence: * is deeper)
tree = BinOp("+", Num(3), BinOp("*", Var("price"), Num(2)))
print(f"3 + price*2 = {evaluate(tree, env)}")   # 13.0

# price * qty - 1
tree2 = BinOp("-", BinOp("*", Var("price"), Var("qty")), Num(1))
print(f"price*qty-1 = {evaluate(tree2, env)}")  # 14.0

# -(price + 1)
tree3 = UnaryOp("-", BinOp("+", Var("price"), Num(1)))
print(f"-(price+1) = {evaluate(tree3, env)}")   # -6.0
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-6) <!-- code-viz link -->

**Step-by-step worked example, tracing `(+ 1 (* 2 3))`**

Suppose the AST is `BinOp("+", Num(1), BinOp("*", Num(2), Num(3)))` and `env = {}` (no variables yet).

```
evaluate( BinOp("+", Num(1), BinOp("*", Num(2), Num(3))), env )
  | It's a BinOp("+"), so evaluate children first (post-order):
  |- evaluate( Num(1), env )
  |    It's a Num -> return 1                              <- left = 1
  `- evaluate( BinOp("*", Num(2), Num(3)), env )
       | It's a BinOp("*"), evaluate children:
       |- evaluate( Num(2), env ) -> return 2             <- left = 2
       `- evaluate( Num(3), env ) -> return 3             <- right = 3
       2 * 3 = 6 -> return 6                              <- right = 6
  1 + 6 = 7 -> return 7
```

Three things to notice.  First, multiplication finishes entirely before addition sees any result.  Second, the environment is passed through every call but never consulted for `Num` nodes.  Third, the parser *already encoded* operator precedence in the tree's shape; the evaluator never re-derives it.

### Reading the Code

- The whole evaluator is one `if isinstance(...)` chain.  Each branch matches one line of the recursive definition of meaning in section 1, so the code reads like the definition.
- The `Num` and `Var` branches are the base cases; they return without recursing.  Every other branch recurses first and combines afterward.  A recursive function over a tree always has this shape.
- `env` is passed to every call, including calls that cannot use it.  That uniformity lets you later swap the flat dictionary for a chained environment without touching any other branch.
- Nothing in the file mentions precedence, parentheses, or the grammar.  The parser did that work, and the tree that arrives here already records the answer in its shape.

> **Watch out!**  Students often try to evaluate the operator before the children (pre-order) by writing `result = node.op` and then recursing.  That fails: you need the children's *values* before you can apply the operator.  Evaluation of an expression is always post-order.

### Try It Yourself

Add a node type to the evaluator without touching any branch that already works.  This is the "new consumer of the AST" recipe from Critical Thinking Question (CTQ) 4, run in the other direction: a new *producer*.

<!-- run: id=cs374-liascript-calculator-to-scheme-7 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:   value: float
@dataclass
class BinOp: op: str; left: Any; right: Any
@dataclass
class Min:   left: Any; right: Any     # NEW: min(a, b)

def evaluate(node, env):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, BinOp):
        l, r = evaluate(node.left, env), evaluate(node.right, env)
        return {"+": lambda: l + r, "-": lambda: l - r,
                "*": lambda: l * r, "/": lambda: l / r}[node.op]()

    # TODO 1: add the Min branch. Evaluate BOTH children, then return the
    #         smaller. Notice you cannot decide which child to return until
    #         both have been evaluated: that is post-order again.

    raise ValueError(f"unknown node: {type(node).__name__}")

tests = [
    ("min(3, 5)",          Min(Num(3), Num(5))),
    ("min(2 + 4, 3 * 2)",  Min(BinOp("+", Num(2), Num(4)), BinOp("*", Num(3), Num(2)))),
    ("min(1, 2) + 10",     BinOp("+", Min(Num(1), Num(2)), Num(10))),
]
for label, tree in tests:
    try:
        print(f"  {label:20} = {evaluate(tree, {})}")
    except ValueError as e:
        print(f"  {label:20} -> {e}")

# TODO 2: now add Max the same way, and note how many existing lines you had
#         to change to do it. That number is the architecture lesson.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-7) <!-- code-viz link -->

Expected output once `Min` is in place: `3`, `6`, and `11`.  Before you write it, predict how many *existing* lines you will have to modify.

### Critical Thinking Questions

1.  Trace `evaluate` on `3 + price * 2`.  Write every call with its arguments and return value, in order.  Where in your trace does the multiplication happen relative to the addition, and which week's design decision (which module) put it there?
2.  The evaluator never consults precedence, parentheses, or the grammar.  State exactly where precedence "went," and explain why the pipeline separates these concerns.
3.  We chose to make division by zero raise an error with a custom message.  List two other behaviors your team could have chosen (return infinity, return zero) and one language that makes each choice.  Record your project's decision.
4.  Compare `evaluate` and a tree pretty-printer line by line.  Write the general recipe: to add a new *consumer* of the AST (a type checker, an optimizer, a compiler), what do you write, and what do you never touch?

---

**Model 2 preview:** Model 1 was correct but silent.  This model adds tracing so you can *see* the call tree printed as `evaluate` runs.  It is the same recursion wearing a lab coat: each call announces itself before recursing and reports its result when it returns.  Study this output to build the mental picture you need before you write evaluators for richer node types.

## Model 2: Tracing Evaluation Step by Step

This instrumented evaluator prints the call tree as it runs:

<!-- run: id=cs374-liascript-calculator-to-scheme-8 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:
    value: float
@dataclass
class Var:
    name: str
@dataclass
class BinOp:
    op: str
    left: Any
    right: Any

_depth = 0

def evaluate_traced(node, env):
    global _depth
    indent = "  " * _depth
    _depth += 1
    result = _eval_inner(node, env, indent)
    _depth -= 1
    return result

def _eval_inner(node, env, indent):
    if isinstance(node, Num):
        print(f"{indent}Num({node.value}) -> {node.value}")
        return node.value
    if isinstance(node, Var):
        val = env[node.name]
        print(f"{indent}Var({node.name!r}) -> {val}  [lookup in env]")
        return val
    if isinstance(node, BinOp):
        print(f"{indent}BinOp({node.op!r}) - evaluating children...")
        left  = evaluate_traced(node.left, env)
        right = evaluate_traced(node.right, env)
        ops = {"+": lambda a,b: a+b, "-": lambda a,b: a-b,
               "*": lambda a,b: a*b, "/": lambda a,b: a/b}
        result = ops[node.op](left, right)
        print(f"{indent}BinOp({node.op!r}): {left} {node.op} {right} = {result}")
        return result

env = {"x": 4.0}
# 2 * x + 1
tree = BinOp("+", BinOp("*", Num(2), Var("x")), Num(1))
print("Evaluating: 2 * x + 1  where x=4")
print()
result = evaluate_traced(tree, env)
print(f"\nFinal result: {result}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-8) <!-- code-viz link -->

### Reading the Code

- `evaluate_traced` is a thin wrapper that only manages indentation.  `_eval_inner` is Model 1's evaluator with `print` statements added.  The recursion is unchanged, so the trace shows what the evaluator really does.
- Each `BinOp` prints twice: once *before* recursing ("evaluating children...") and once *after* ("`2 * 4 = 8`").  The lines between those two are exactly the subtree's evaluation.
- Indentation depth equals call-stack depth.  Read the output as a picture of the stack: every indent is a frame that has not returned yet.
- `ops` is a dictionary of lambdas, so only the selected operator runs.  If it were a dictionary of computed values, every entry would run, and a division by zero anywhere in the tree would surface at the wrong node.

### Try It Yourself

Make the tracer answer CTQ 6 for you: print the depth alongside the indentation.  Then guard it against the failure the "Watch out!" note below describes.

<!-- run: id=cs374-liascript-calculator-to-scheme-9 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:   value: float
@dataclass
class Var:   name: str
@dataclass
class BinOp: op: str; left: Any; right: Any

_depth = 0

def evaluate_traced(node, env):
    global _depth
    indent = "  " * _depth
    _depth += 1
    # TODO 1: wrap this in try/finally so _depth is restored even when a
    #         child raises. Then run the division-by-zero tree below TWICE
    #         and confirm the second trace is still indented correctly.
    result = _eval_inner(node, env, indent)
    _depth -= 1
    return result

def _eval_inner(node, env, indent):
    # TODO 2: print the numeric depth as well as the indentation, e.g.
    #         "[d=2]   Num(3.0) -> 3.0"
    if isinstance(node, Num):
        print(f"{indent}Num({node.value}) -> {node.value}")
        return node.value
    if isinstance(node, Var):
        val = env[node.name]
        print(f"{indent}Var({node.name!r}) -> {val}")
        return val
    if isinstance(node, BinOp):
        print(f"{indent}BinOp({node.op!r}) - evaluating children...")
        left  = evaluate_traced(node.left, env)
        right = evaluate_traced(node.right, env)
        ops = {"+": lambda: left+right, "-": lambda: left-right,
               "*": lambda: left*right, "/": lambda: left/right}
        result = ops[node.op]()
        print(f"{indent}BinOp({node.op!r}): {left} {node.op} {right} = {result}")
        return result

boom = BinOp("+", Num(1), BinOp("/", Num(3), Num(0)))
for attempt in (1, 2):
    print(f"--- attempt {attempt} ---")
    try:
        evaluate_traced(boom, {})
    except ZeroDivisionError as e:
        print(f"  ZeroDivisionError: {e}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-9) <!-- code-viz link -->

Expected output as written: the second trace is indented *wrongly*, because `_depth` was never decremented when the exception unwound the stack.  Fix TODO 1 and the two traces become identical.

### Critical Thinking Questions

5.  The trace shows post-order evaluation: both children are evaluated *before* the parent combines them.  Name one language feature that would break this order (hint: short-circuit evaluation of `and`/`or`).
6.  How would you modify the tracer to also print the *depth* of recursion?  What would that depth correspond to in terms of the tree's structure?
7.  If a `BinOp` node is at depth 3 in the trace, how deep is the tree at that point?  Does depth in the call stack correspond exactly to depth in the AST?

> **Watch out!**  The global `_depth` counter works here because Python is single-threaded and evaluation is deterministic.  But it is fragile: if `evaluate_traced` ever raises an exception mid-recursion, `_depth` is left wrong and all later indentation is off.  In production tracing code, use a `try/finally` block so that `_depth -= 1` always runs.

---


## Going Further (self-paced)

The dropped extensions live in three practice decks: [When Evaluation Fails](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-practice.md), [Truth, Short-Circuit and Iteration](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-truth.md), and [Statements, State and the REPL](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-repl.md).  The tutorials go further: [Build an Interpreter](https://www.billmongan.com/Ursinus-CS374/Tutorials/BuildAnInterpreter) for statements, state and the REPL; [Error Handling](https://www.billmongan.com/Ursinus-CS374/Tutorials/ErrorHandling) for errors that name the program; [Environments and Extensions](https://www.billmongan.com/Ursinus-CS374/Tutorials/EnvironmentsExtensions) for scope and bindings; and [AST to Code](https://www.billmongan.com/Ursinus-CS374/Tutorials/ASTToCode) for transpiling the same tree.

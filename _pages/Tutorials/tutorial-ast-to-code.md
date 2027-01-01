---
layout: textbook
permalink: /Tutorials/ASTToCode
title: "CS374: From AST to Code: Visitors and Transpilers"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false

tags:
  - ast
  - codegen
  - visitor

---
# Tutorial: From AST to Code: Visitors and Transpilers

An AST is more than the parser's output, it is a value your programs can analyze, rewrite, and translate.  This tutorial has two halves.  **Part 1** studies *expression-oriented* language design: what changes when `if`, `let`, and sequencing are expressions that produce values rather than statements that perform actions.  **Part 2** builds on that foundation to cross the interpreter-to-compiler bridge: the **Visitor pattern** for AST traversals, three working **transpilers** (to Python, JavaScript, and Haskell), and **source maps** that connect generated code back to its source.  **Prerequisites:** the *Abstract Syntax Trees* activity (node classes, `pretty`, constant folding); comfort writing Python classes.  The stack-machine/bytecode branch of the same bridge lives in the companion tutorial [Build a Bytecode VM](https://www.billmongan.com/Ursinus-CS374/Tutorials/BytecodeVM).

---

## Part 1: Expressions as Values: Conditionals, `let`, and Sequencing

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain&tour=walkthrough#cs374-tutorial-ast-to-code-1) <!-- code-viz walkthrough link -->

> **Think about city zoning for a moment.**  A well-planned city separates residential neighborhoods from industrial districts from commercial zones.  It does that not because mixing them is physically impossible, but because keeping related things together prevents conflicts and makes the city easier to navigate.  Programming languages do the same thing with *modules*, *namespaces*, and *packages*.  The way a language carves up code into named, bounded units reflects its philosophy about separation of concerns: who owns what, what is visible to whom, and how names from different places coexist without colliding.  In this part of the tutorial, you will explore how expression structure (the building blocks *inside* those units) is designed in functional languages.

### Learning Goals

By the end of Part 1 you can distinguish expressions from statements, treat `if` and `let` as expressions, build a small evaluator for them, and explain strict versus short-circuit evaluation.  Prerequisites: the *Abstract Syntax Trees* activity, comfort with Python functions, lambdas, dataclasses, and the idea of scope.  Reference: PLAI Ch. 7.

### Model 1: Expressions vs Statements

*Intuition:* A vending machine takes money and a button press and produces a snack; that is an expression.  A light switch performs an action and hands you nothing; that is a statement.  Functional languages lean toward the vending-machine model: nearly everything returns a value.

> **Watch out!**  Python's `if` is a *statement*; the ternary `5 if cond else 10` is the expression form.  Haskell and Scheme unify them into one `if`-expression.

An **expression** evaluates to a value (`3 + 4` is `7`); a **statement** performs an action (`print(...)`, assignment).  In Haskell, Scheme and ML, `if` is an expression; in Python it is a statement, with the ternary and the walrus operator (`:=`) as limited expression forms.

<!-- run: id=cs374-tutorial-ast-to-code-1 viz=env -->
```python
# Python: if-expression (ternary)
x = 10
label = "positive" if x > 0 else "non-positive"
print(f"x={x}, label={label}")

# Demonstrate: assignment is a statement (not an expression)
# In Python 3.8+, the walrus operator := creates assignment expressions
import re
text = "Hello, world! My number is 42."
if m := re.search(r'\d+', text):
    print(f"Found number: {m.group()}")
else:
    print("No number found")

# In a pure expression language, everything has a value
# Simulate: evaluate a conditional as an expression
def iif(cond, then_val, else_val):
    """Strict if-expression (both branches always evaluated)."""
    return then_val if cond else else_val

result = iif(5 > 3, "yes", "no")
print(f"iif result: {result}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-1) <!-- code-viz link -->

#### Critical Thinking Questions

1.  What is the difference between an expression and a statement?  Give one example of each from the code above.

2.  Could every statement be rewritten as an expression?  Consider an assignment statement like `x = 5`.  What would it mean to treat that as an expression (what value would it produce)?  What language does exactly this?

3.  What are the tradeoffs of treating `if` as an expression (as in Haskell) versus treating it as a statement (as in Java)?  Think about code clarity, composability, and how `if` can be nested inside other expressions.

4.  The `iif` function above is called a *strict* if-expression.  What does "evaluation order" mean in this context, and how does `iif` differ from Python's built-in ternary `x if cond else y` in terms of when each branch is evaluated?

---

### Model 2: Let Expressions and Local Binding

*Intuition:* "Let x = 5.  Then x + 3 = 8."  The name `x` is meaningful only for the lines that follow.  Functional `let` binds a name for one sub-expression and nowhere else, unlike Python assignment, which drops the name into the surrounding scope.

> **Watch out!**  The simulation passes a `lambda` as the body, so the lambda's parameters are the bound variables, not ordinary arguments: `let({"x": 5}, lambda x: x + 1)` means "where x = 5, evaluate x + 1".

Scheme's `(let ((x 5) (y 3)) (+ x y))` evaluates to `8`.  Python has no `let` expression, so the simulation uses a higher-order function.  `let` evaluates its binding values in the outer environment; `letrec` lets the bindings refer to each other, which mutually recursive definitions need.

<!-- run: id=cs374-tutorial-ast-to-code-2 viz=env -->
```python
# In Scheme: (let ((x 5) (y 3)) (+ x y))
# Python doesn't have let as an expression, but we can simulate it:

def let(bindings, body):
    """Simulate a let expression: evaluate body with given bindings."""
    return body(**bindings)

result = let(
    {"x": 5, "y": 3},
    lambda x, y: x + y
)
print(f"let x=5, y=3 in x+y = {result}")

# Nested let:
result2 = let(
    {"a": 10},
    lambda a: let(
        {"b": a * 2},
        lambda b: b + 1
    )
)
print(f"let a=10 in let b=a*2 in b+1 = {result2}")

# Python's walrus operator as a limited let-expression:
# (Python 3.8+)
data = [1, 5, 3, 8, 2, 9, 4]
result3 = [y for x in data if (y := x * 2) > 8]
print(f"doubled values > 8: {result3}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-2) <!-- code-viz link -->

#### Critical Thinking Questions

1.  Why is `let` useful as an expression rather than a statement?  How does treating `let` as an expression affect composability, can you nest `let` inside another expression?

2.  How does the `let` simulation above capture the semantics of `let` in functional languages?  What role does the `body` lambda play?  What is the environment in which `body` is evaluated?

3.  What is the difference between `let` (non-recursive) and `letrec` (recursive)?  Give an example of a definition that requires `letrec` but cannot be expressed with plain `let`.  Hint: think about a recursive function.

4.  How does Python's variable scoping (function-local scope, closures) differ from Scheme's `let` scoping?  In Python, does a variable defined inside a function leak out?  How does this compare to a `let` binding in Scheme?

---

### Model 3: Sequencing and Begin

*Intuition:* A recipe says "first preheat the oven, then mix the batter, then bake."  The *order* matters, even if each step has no meaningful return value on its own.  In a pure expression language, "doing things in order" requires an explicit construct because expressions do not inherently sequence; they just produce values.  Scheme's `begin` is that explicit sequencing construct: it evaluates expressions one after another and hands back whatever the last one produces.

In purely functional languages, there are no statements and no side effects; every construct is an expression.  But even functional languages need to do things in *order*, particularly when dealing with I/O or mutable state.

The `begin` form in Scheme sequences expressions and returns the value of the *last* one:

```
(begin
  (display "step 1")
  (display "step 2")
  42)   ; returns 42
```

Python's sequence of statements is the natural analog, but it is not an expression; you can't embed a sequence of statements inside a larger expression.  The Python `begin` simulation below models Scheme's behavior explicitly.

<!-- run: id=cs374-tutorial-ast-to-code-3 viz=env -->
```python
# Simulate Scheme's (begin e1 e2 ... en); returns last value
def begin(*exprs):
    """Evaluate expressions in order, return the last value."""
    result = None
    for expr in exprs:
        result = expr() if callable(expr) else expr
    return result

counter = [0]

def increment():
    counter[0] += 1
    return counter[0]

value = begin(
    lambda: print("step 1: incrementing"),
    increment,
    lambda: print(f"step 2: counter is now {counter[0]}"),
    increment,
    lambda: print(f"step 3: counter is now {counter[0]}"),
    increment,
)
print(f"Final value: {value}")

# Python's sequence of statements IS sequencing, but not as an expression
# Show that list comprehensions are essentially sequenced expressions:
squares = [x**2 for x in range(1, 6)]
print(f"Squares: {squares}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-3) <!-- code-viz link -->

#### Critical Thinking Questions

1.  What does "sequencing" mean in a programming language?  Why do we need it even in a language that is primarily expression-based?

2.  Why does `begin` return the *last* value rather than the first?  In what situations might it be useful to have a form that sequences expressions but discards all values except the last?

3.  In Python, how is sequencing expressed differently from a functional language like Scheme?  Is Python's sequencing (a block of statements) usable inside an expression?  Give an example of where this limitation is noticeable.

4.  What would happen if a language had no sequencing at all, only pure expressions with no side effects?  What kinds of programs would be impossible or very difficult to write?  What kinds of programs might actually be *easier* to reason about?

---

### Model 4: Building an Expression Evaluator

*Intuition:* An evaluator reads a tree of expression nodes and collapses it to a value, the way a calculator reduces `(3 + 4) * 2` to `14`.  The environment maps names to values; a `Var` looks its name up, and a `LetExpr` extends the environment for its body.

> **Watch out!**  `If` evaluates its condition and then **only the chosen branch**, while `BinOp` evaluates both operands first.  Keep that asymmetry in mind.

This evaluator gives the same results as the substitution model, but a `LetExpr` extends the environment instead of replacing each name in the body by its value.  `If` evaluates one branch, which is lazy conditional evaluation.

<!-- run: id=cs374-tutorial-ast-to-code-4 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:
    value: float

@dataclass
class Bool:
    value: bool

@dataclass
class BinOp:
    op: str    # '+', '-', '*', '/', '<', '>', '==', 'and', 'or'
    left: Any
    right: Any

@dataclass
class If:
    cond: Any
    then_expr: Any
    else_expr: Any

@dataclass
class LetExpr:
    name: str
    value_expr: Any
    body_expr: Any

@dataclass
class Var:
    name: str

def eval_expr(expr, env: dict) -> Any:
    if isinstance(expr, Num):
        return expr.value
    if isinstance(expr, Bool):
        return expr.value
    if isinstance(expr, Var):
        if expr.name not in env:
            raise NameError(f"Undefined variable: {expr.name}")
        return env[expr.name]
    if isinstance(expr, BinOp):
        l = eval_expr(expr.left, env)
        r = eval_expr(expr.right, env)
        ops = {
            '+': l + r, '-': l - r, '*': l * r,
            '/': l / r if r != 0 else (_ for _ in ()).throw(ZeroDivisionError()),
            '<': l < r, '>': l > r, '==': l == r,
            'and': l and r, 'or': l or r,
        }
        return ops[expr.op]
    if isinstance(expr, If):
        cond_val = eval_expr(expr.cond, env)
        if cond_val:
            return eval_expr(expr.then_expr, env)
        else:
            return eval_expr(expr.else_expr, env)
    if isinstance(expr, LetExpr):
        val = eval_expr(expr.value_expr, env)
        new_env = {**env, expr.name: val}  # extend env
        return eval_expr(expr.body_expr, new_env)
    raise ValueError(f"Unknown expression type: {type(expr)}")

# Test: if x > 5 then x * 2 else x + 1
# with x = 7
program = If(
    BinOp('>', Var('x'), Num(5)),
    BinOp('*', Var('x'), Num(2)),
    BinOp('+', Var('x'), Num(1))
)
env = {"x": 7}
result = eval_expr(program, env)
print(f"if x>5 then x*2 else x+1 where x=7 = {result}")

# Test: let y = x * 2 in if y > 10 then y else 0
program2 = LetExpr(
    "y",
    BinOp('*', Var('x'), Num(2)),
    If(BinOp('>', Var('y'), Num(10)), Var('y'), Num(0))
)
print(f"let y=x*2 in if y>10 then y else 0 where x=7: {eval_expr(program2, env)}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-4) <!-- code-viz link -->

#### Critical Thinking Questions

1.  Why does the `If` node in `eval_expr` only evaluate *one* of `then_expr` or `else_expr`?  What would go wrong if both branches were always evaluated?  Give a concrete example involving a side effect or an error.

2.  What is "short-circuit evaluation"?  How does it relate to the behavior of `If` in this evaluator?  Is the `BinOp` for `'and'` in this evaluator short-circuit or strict?  How can you tell?

3.  In `LetExpr`, we create a new env dict with `{**env, expr.name: val}` rather than modifying the existing one.  Why is this important?  What problem would arise if we wrote `env[expr.name] = val` instead, especially in the presence of nested let expressions?

4.  What would happen if both branches of `If` were always evaluated (strict semantics)?  This is called *strict conditional evaluation*.  Name one advantage and one disadvantage of strict evaluation compared to lazy conditional evaluation.

---

### Model 5: Short-Circuit Evaluation and Lazy Conditionals

*Intuition:* A security guard who sees a visitor is ten years old does not ask for the badge.  Python's `and`/`or` stop as soon as the result is certain: `A and B` skips `B` when `A` is false, and `A or B` skips `B` when `A` is true.  This is short-circuit evaluation, and it is what makes `x is not None and x.value > 0` safe.

The code demonstrates short-circuit evaluation against strict evaluation, then builds a lazy conditional from thunks (zero-argument functions that delay evaluation).

<!-- run: id=cs374-tutorial-ast-to-code-5 viz=env -->
```python
# Short-circuit evaluation
def safe_divide(a, b):
    return a / b if b != 0 else None

# Without short-circuit, this would call safe_divide(10, 0) even when False
x = 0
# Python's 'and' is short-circuit: doesn't evaluate right side if left is False
result1 = x != 0 and (10 / x > 1)
print(f"x!=0 and 10/x>1 = {result1}")  # False, no ZeroDivisionError

# Python's 'or' is short-circuit too
def expensive_computation():
    print("  (expensive computation called)")
    return 42

cached = None
value = cached or expensive_computation()
print(f"cached or expensive: {value}")

# Simulate strict vs lazy evaluation in our evaluator
import time

def make_lazy(thunk):
    """Wrap a computation to be lazy (only evaluate when called)."""
    computed = [False]
    result = [None]
    def force():
        if not computed[0]:
            result[0] = thunk()
            computed[0] = True
        return result[0]
    return force

def lazy_if(cond, then_thunk, else_thunk):
    """Lazy conditional: only evaluates the chosen branch."""
    return then_thunk() if cond else else_thunk()

# Demonstrate: lazy if avoids computing both branches
print("\nLazy if demonstration:")
answer = lazy_if(
    True,
    lambda: (print("  evaluating THEN"), 42)[1],
    lambda: (print("  evaluating ELSE"), 0)[1]
)
print(f"Result: {answer}")  # Only prints "evaluating THEN"
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-5) <!-- code-viz link -->

#### Critical Thinking Questions

1.  What is short-circuit evaluation and why is it important?  Give an example from the code above where short-circuit evaluation prevents a runtime error that strict evaluation would cause.

2.  Give an original example (not from the code above) where short-circuit evaluation of `or` is useful for avoiding an expensive computation.  Describe what the "expensive" part would be and why it is safe to skip.

3.  What is the difference between "lazy" and "strict" conditional evaluation?  In `lazy_if`, how do lambda expressions (thunks) delay evaluation until the branch is chosen?  What is the overhead cost of using thunks?

4.  How does Python's `and`/`or` short-circuiting relate to the `If` node in the evaluator from Model 4?  Are they handling laziness in the same way?  What is the key difference in how Python implements short-circuiting versus how `lazy_if` implements it above?

---

### Exercises

**Exercise 1: While Loop as an Expression**

Add a `While` loop to the evaluator from Model 4.  Define a `WhileExpr(cond, body)` dataclass; the evaluator runs `body` while `cond` is true and returns the number of iterations.  *Hint:* the environment must be updatable during the loop, so reconsider its immutability.

**Exercise 2: Not and Cond**

Add `NotExpr(expr)` and `CondExpr(clauses, else_expr)` to the evaluator.  `CondExpr` evaluates each `(condition, result)` pair in order and returns the first truthy result, or `else_expr`.  Test it by classifying a number as negative, zero, or positive.

### Reflection Prompt

In Python, `if` is a statement; in Haskell, it is an expression.  What practical difference does this make when writing code?  Write 3-4 sentences on where you can place an `if`, how it affects composability, and which form leads to clearer code.

### Further Reading

- **PLAI Ch. 7**: Conditionals and Bindings, the primary reference for this part.
- **PEP 572**, Assignment Expressions: the design rationale for the walrus operator.

## Part 2: From Interpreter to Compiler: the Visitor Pattern and Transpilers

Your tree-walking interpreter already does the hard work, it understands the meaning of every AST node.  A compiler does the same traversal but instead of computing a value, it writes down instructions for someone else to execute later.  The difference is not intelligence but timing: an interpreter acts now, a compiler acts once so that execution can happen many times fast.  This tutorial builds transpiler backends on top of the same AST your interpreter already handles, making that timing difference concrete.

### Learning Goals

By the end of Part 2 you can explain the difference between a tree-walking interpreter, a transpiler and a bytecode compiler, implement a Visitor traversal that emits Python and JavaScript, and run an equivalence test against the interpreter.  Prerequisites: the AST node types, a Python class with type dispatch, and the call stack.  The bytecode half is the [Build a Bytecode VM](https://www.billmongan.com/Ursinus-CS374/Tutorials/BytecodeVM) tutorial.

#### 0.  Setup

<!-- run: id=cs374-tutorial-ast-to-code-6 viz=env -->
```python
# We assume the mini-language interpreter from the course pipeline.
# This module builds on top of the AST defined there.
# Define a minimal AST for illustration:

class Num:
    def __init__(self, value): self.value = value
class BinOp:
    def __init__(self, op, left, right): self.op = op; self.left = left; self.right = right
class Var:
    def __init__(self, name): self.name = name
class Let:
    def __init__(self, name, value, body): self.name = name; self.value = value; self.body = body
class IfExpr:
    def __init__(self, cond, then_, else_): self.cond = cond; self.then_ = then_; self.else_ = else_
class FuncDef:
    def __init__(self, param, body): self.param = param; self.body = body
class Call:
    def __init__(self, func, arg): self.func = func; self.arg = arg

print("AST nodes loaded.")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-6) <!-- code-viz link -->

---

### The Visitor Pattern

#### 1.  Why We Need the Visitor

Imagine adding a type-checker, an optimizer and a pretty-printer, all traversing the same AST.  Without the Visitor pattern you maintain three copies of the same `if isinstance(...)` dispatch, and every new node type means updating all three.  The Visitor makes the traversal one place and each operation a swappable object: the AST node calls back into the visitor, and a new operation is a new visitor class, not a change to the AST.

The interpreter below is a visitor; the transpilers in the next sections are two more.

<!-- run: id=cs374-tutorial-ast-to-code-7 viz=env -->
```python
class Num:
    def __init__(self, value): self.value = value
class BinOp:
    def __init__(self, op, left, right): self.op = op; self.left = left; self.right = right
class Var:
    def __init__(self, name): self.name = name
class Let:
    def __init__(self, name, value, body): self.name = name; self.value = value; self.body = body
class IfExpr:
    def __init__(self, cond, then_, else_): self.cond = cond; self.then_ = then_; self.else_ = else_
class FuncDef:
    def __init__(self, param, body): self.param = param; self.body = body
class Call:
    def __init__(self, func, arg): self.func = func; self.arg = arg

# Visitor base class
class Visitor:
    def visit(self, node):
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node):
        raise NotImplementedError(f"No visitor for {type(node).__name__}")

# Interpreter as a Visitor
class Interpreter(Visitor):
    def __init__(self):
        self.env = {}

    def visit_Num(self, node):
        return node.value

    def visit_BinOp(self, node):
        left  = self.visit(node.left)
        right = self.visit(node.right)
        ops   = {'+': lambda a, b: a + b,
                 '-': lambda a, b: a - b,
                 '*': lambda a, b: a * b,
                 '/': lambda a, b: a / b if b != 0 else (_ for _ in ()).throw(ZeroDivisionError("div by zero"))}
        return ops[node.op](left, right)

    def visit_Var(self, node):
        if node.name not in self.env:
            raise NameError(f"[interp] Undefined variable: {node.name}")
        return self.env[node.name]

    def visit_Let(self, node):
        val = self.visit(node.value)
        old_env = dict(self.env)
        self.env[node.name] = val
        result = self.visit(node.body)
        self.env = old_env
        return result

    def visit_IfExpr(self, node):
        cond = self.visit(node.cond)
        return self.visit(node.then_) if cond else self.visit(node.else_)

# Test
interp = Interpreter()
# let x = 3 in x * 2 + 1
ast = Let("x", Num(3), BinOp("+", BinOp("*", Var("x"), Num(2)), Num(1)))
print("Interpreter result:", interp.visit(ast))   # 7
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-7) <!-- code-viz link -->

> **Watch out!** `getattr(self, method_name, self.generic_visit)` dispatches to a method named `visit_ClassName`.  This means the method name is determined by the Python class name of the AST node, not by any tag you set.  If you rename `BinOp` to `BinaryOperation`, the dispatch will break silently, `generic_visit` will be called instead, likely raising a confusing error.  Always keep AST class names stable once you build visitors over them.

---

### Three Transpilers: Python, JavaScript, Haskell

#### 2.  The Python Transpiler

A transpiler is a visitor that **returns strings** instead of values.  Every `visit_*` method returns a fragment of source code, here a Python expression string, and the fragments compose exactly the way the original AST composes.  The result of visiting the root is a complete Python expression (or program).  This is why a well-structured AST produces readable transpiled output: the structure of the tree maps directly onto the structure of the emitted code.

<!-- run: id=cs374-tutorial-ast-to-code-8 viz=env -->
```python
class Num:
    def __init__(self, value): self.value = value
class BinOp:
    def __init__(self, op, left, right): self.op = op; self.left = left; self.right = right
class Var:
    def __init__(self, name): self.name = name
class Let:
    def __init__(self, name, value, body): self.name = name; self.value = value; self.body = body
class IfExpr:
    def __init__(self, cond, then_, else_): self.cond = cond; self.then_ = then_; self.else_ = else_
class FuncDef:
    def __init__(self, param, body): self.param = param; self.body = body
class Call:
    def __init__(self, func, arg): self.func = func; self.arg = arg

class Visitor:
    def visit(self, node):
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)
    def generic_visit(self, node):
        raise NotImplementedError(f"No visitor for {type(node).__name__}")

ast = Let("x", Num(3), BinOp("+", BinOp("*", Var("x"), Num(2)), Num(1)))

class PythonTranspiler(Visitor):
    """Transpiles our mini-language AST to Python source code."""

    def __init__(self):
        self._indent = 0

    def visit_Num(self, node):
        return str(node.value)

    def visit_BinOp(self, node):
        left  = self.visit(node.left)
        right = self.visit(node.right)
        return f"({left} {node.op} {right})"

    def visit_Var(self, node):
        return node.name

    def visit_Let(self, node):
        # let x = e in body  ->  (lambda x: body)(e)
        val  = self.visit(node.value)
        body = self.visit(node.body)
        return f"(lambda {node.name}: {body})({val})"

    def visit_IfExpr(self, node):
        cond  = self.visit(node.cond)
        then_ = self.visit(node.then_)
        else_ = self.visit(node.else_)
        return f"({then_} if {cond} else {else_})"

    def visit_FuncDef(self, node):
        body = self.visit(node.body)
        return f"(lambda {node.param}: {body})"

    def visit_Call(self, node):
        func = self.visit(node.func)
        arg  = self.visit(node.arg)
        return f"{func}({arg})"

# Transpile and execute
py_trans = PythonTranspiler()
py_code  = py_trans.visit(ast)
print("Python code:", py_code)
result   = eval(py_code)
print("Evaluated: ", result)   # should be 7
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-8) <!-- code-viz link -->

---

#### 3.  The JavaScript Transpiler

The JavaScript transpiler shows that the AST structure is language-neutral, but target-language quirks (like JavaScript's ternary operator `?:` for `if` expressions, or the need for `Math.trunc` for integer division) must be encoded per-target.  Each new target language is a new visitor: no changes to the AST or the frontend.

> **Watch out!**  JavaScript's `/` operator always returns a floating-point result, unlike Python's `//` (integer division).  Our `Let` node uses `(lambda x: body)(value)` in Python but `((x) => body)(value)` in JavaScript.  These look similar but behave differently for closures in edge cases, always test transpiler output with the target language's actual runtime.

The same AST, same visitor structure, different target language:

<!-- run: id=cs374-tutorial-ast-to-code-9 viz=env -->
```python
class Num:
    def __init__(self, value): self.value = value
class BinOp:
    def __init__(self, op, left, right): self.op = op; self.left = left; self.right = right
class Var:
    def __init__(self, name): self.name = name
class Let:
    def __init__(self, name, value, body): self.name = name; self.value = value; self.body = body
class IfExpr:
    def __init__(self, cond, then_, else_): self.cond = cond; self.then_ = then_; self.else_ = else_
class FuncDef:
    def __init__(self, param, body): self.param = param; self.body = body
class Call:
    def __init__(self, func, arg): self.func = func; self.arg = arg

class Visitor:
    def visit(self, node):
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)
    def generic_visit(self, node):
        raise NotImplementedError(f"No visitor for {type(node).__name__}")

ast = Let("x", Num(3), BinOp("+", BinOp("*", Var("x"), Num(2)), Num(1)))

class JavaScriptTranspiler(Visitor):
    """Transpiles our mini-language AST to JavaScript source code."""

    def visit_Num(self, node):
        return str(node.value)

    def visit_BinOp(self, node):
        left  = self.visit(node.left)
        right = self.visit(node.right)
        # JS division is floating point; add Math.trunc for integer div if needed
        if node.op == '/':
            return f"Math.trunc({left} / {right})"
        return f"({left} {node.op} {right})"

    def visit_Var(self, node):
        return node.name

    def visit_Let(self, node):
        # let x = e in body  ->  ((x) => body)(e)
        val  = self.visit(node.value)
        body = self.visit(node.body)
        return f"(({node.name}) => {body})({val})"

    def visit_IfExpr(self, node):
        cond  = self.visit(node.cond)
        then_ = self.visit(node.then_)
        else_ = self.visit(node.else_)
        return f"({cond} ? {then_} : {else_})"

    def visit_FuncDef(self, node):
        body = self.visit(node.body)
        return f"(({node.param}) => {body})"

    def visit_Call(self, node):
        func = self.visit(node.func)
        arg  = self.visit(node.arg)
        return f"{func}({arg})"

js_trans = JavaScriptTranspiler()
js_code  = js_trans.visit(ast)
print("JavaScript code:", js_code)
# Output: ((x) => ((x * 2) + 1))(3)
# Paste into browser console to verify: returns 7
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-9) <!-- code-viz link -->

---

#### 4.  The Haskell Transpiler

Haskell uses `let ... in ...` naturally for our `Let` node, and lambda syntax for `FuncDef`.  The transpiler produces valid Haskell expressions:

<!-- run: id=cs374-tutorial-ast-to-code-10 viz=env -->
```python
class Num:
    def __init__(self, value): self.value = value
class BinOp:
    def __init__(self, op, left, right): self.op = op; self.left = left; self.right = right
class Var:
    def __init__(self, name): self.name = name
class Let:
    def __init__(self, name, value, body): self.name = name; self.value = value; self.body = body
class IfExpr:
    def __init__(self, cond, then_, else_): self.cond = cond; self.then_ = then_; self.else_ = else_
class FuncDef:
    def __init__(self, param, body): self.param = param; self.body = body
class Call:
    def __init__(self, func, arg): self.func = func; self.arg = arg

class Visitor:
    def visit(self, node):
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)
    def generic_visit(self, node):
        raise NotImplementedError(f"No visitor for {type(node).__name__}")

ast = Let("x", Num(3), BinOp("+", BinOp("*", Var("x"), Num(2)), Num(1)))

class HaskellTranspiler(Visitor):
    """Transpiles our mini-language AST to Haskell expressions."""

    def visit_Num(self, node):
        return str(node.value)

    def visit_BinOp(self, node):
        left  = self.visit(node.left)
        right = self.visit(node.right)
        if node.op == '/':
            return f"(div {left} {right})"    # integer division in Haskell
        return f"({left} {node.op} {right})"

    def visit_Var(self, node):
        return node.name

    def visit_Let(self, node):
        val  = self.visit(node.value)
        body = self.visit(node.body)
        return f"(let {node.name} = {val} in {body})"

    def visit_IfExpr(self, node):
        cond  = self.visit(node.cond)
        then_ = self.visit(node.then_)
        else_ = self.visit(node.else_)
        return f"(if {cond} then {then_} else {else_})"

    def visit_FuncDef(self, node):
        body = self.visit(node.body)
        return f"(\\{node.param} -> {body})"

    def visit_Call(self, node):
        func = self.visit(node.func)
        arg  = self.visit(node.arg)
        return f"({func} {arg})"

hs_trans = HaskellTranspiler()
hs_code  = hs_trans.visit(ast)
print("Haskell expression:", hs_code)
# Output: (let x = 3 in ((x * 2) + 1))
# Load in GHCi to verify: returns 7
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-10) <!-- code-viz link -->

---

A transpiler differs from an interpreter in which fundamental way?

- A transpiler emits code in a target language rather than executing the program; both traverse the same AST but produce different output from each node.
- A transpiler performs type-checking at compile time while an interpreter does not.
- A transpiler uses a bottom-up (LR) parser while an interpreter uses a top-down (LL) parser.
- A transpiler is always faster to execute than an interpreter because it generates native code.

<details><summary>Answer</summary>

A transpiler emits code in a target language rather than executing the program; both traverse the same AST but produce different output from each node.

</details>

---


---

> **The third backend; a bytecode compiler and virtual stack machine, ** is developed step by step in the companion tutorial [Build a Bytecode VM](https://www.billmongan.com/Ursinus-CS374/Tutorials/BytecodeVM).  The source-map section below uses a small, self-contained bytecode compiler for concreteness; you do not need the full VM tutorial to follow it.

---

### Source Maps and Debugging

#### 5.  Source Maps: Connecting Output Back to Input

A **source map** connects positions in the generated code back to positions in the source.  This is why browser developer tools can show you a TypeScript error on the TypeScript line, even though the browser runs JavaScript.  For our bytecode, a source map is a list of `(instruction_index, source_line)` pairs.

<!-- run: id=cs374-tutorial-ast-to-code-11 viz=env -->
```python
class Num:
    def __init__(self, value): self.value = value
class BinOp:
    def __init__(self, op, left, right): self.op = op; self.left = left; self.right = right
class Var:
    def __init__(self, name): self.name = name
class Let:
    def __init__(self, name, value, body): self.name = name; self.value = value; self.body = body
class IfExpr:
    def __init__(self, cond, then_, else_): self.cond = cond; self.then_ = then_; self.else_ = else_

class Visitor:
    def visit(self, node):
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)
    def generic_visit(self, node):
        raise NotImplementedError(f"No visitor for {type(node).__name__}")

class Bytecode:
    def __init__(self, op, *args):
        self.op   = op
        self.args = args
    def __repr__(self):
        return f"{self.op} {' '.join(str(a) for a in self.args)}".strip()

class BytecodeCompiler(Visitor):
    def __init__(self):
        self.instructions = []
        self._label_count = 0
    def fresh_label(self, prefix="L"):
        self._label_count += 1
        return f"{prefix}{self._label_count}"
    def emit(self, op, *args):
        self.instructions.append(Bytecode(op, *args))
    def visit_Num(self, node):
        self.emit("PUSH", node.value)
    def visit_Var(self, node):
        self.emit("LOAD", node.name)
    def visit_BinOp(self, node):
        self.visit(node.left)
        self.visit(node.right)
        ops = {'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV'}
        self.emit(ops[node.op])
    def visit_Let(self, node):
        self.visit(node.value)
        self.emit("STORE", node.name)
        self.visit(node.body)
    def visit_IfExpr(self, node):
        else_lbl = self.fresh_label("ELSE")
        end_lbl  = self.fresh_label("END")
        self.visit(node.cond)
        self.emit("JMP_IF_FALSE", else_lbl)
        self.visit(node.then_)
        self.emit("JMP", end_lbl)
        self.emit("LABEL", else_lbl)
        self.visit(node.else_)
        self.emit("LABEL", end_lbl)

ast = Let("x", Num(3), BinOp("+", BinOp("*", Var("x"), Num(2)), Num(1)))

class TracingCompiler(BytecodeCompiler):
    """Extends BytecodeCompiler to emit source map entries."""

    def __init__(self):
        super().__init__()
        self.source_map = []   # (instruction_index, node_type)

    def emit(self, op, *args):
        self.source_map.append((len(self.instructions), op))
        super().emit(op, *args)

    def visit_BinOp(self, node):
        start_pc = len(self.instructions)
        super().visit_BinOp(node)
        end_pc = len(self.instructions)
        print(f"  BinOp '{node.op}' -> instructions {start_pc}..{end_pc-1}")

tc = TracingCompiler()
tc.visit(ast)
print("\nSource map excerpt (instruction index -> operation):")
for idx, op in tc.source_map[:8]:
    print(f"  {idx}: {op}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-11) <!-- code-viz link -->

---

### Exercises and Further Reading

1.  **Extend the transpilers.**  Add `FuncDef` and `Call` to all three transpilers and test `(lambda x: x * x)(5)`, which should evaluate to 25 in each target language.
2.  **Optimizer: constant folding.**  Write a `ConstantFolder` visitor that turns `BinOp("+", Num(2), Num(3))` into `Num(5)` before code generation, and verify the emitted code is shorter.

**Further reading:** Nystrom, *Crafting Interpreters*, Part III (bytecode compilation); Gamma et al., *Design Patterns*, the Visitor chapter; Thain, *Introduction to Compilers and Language Design*, Chapters 8-10.

## Model 3: Tree Transformations: Your First Optimizer

Constant folding is the first optimizer most people write, and it is a tree transformation: a function that takes a node and returns a simpler equivalent node, recursing on children.  If both children of a `BinOp` are `Num` nodes, there is no reason to wait until runtime to compute the result.  The same pattern underlies dead-code elimination, inlining, and most compiler optimizations.

<!-- run: id=cs374-tutorial-ast-to-code-12 viz=env -->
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
    op: str; left: Any; right: Any

@dataclass
class UnaryOp:
    op: str; operand: Any

def constant_fold(node):
    """Simplify constant sub-expressions: 2+3 -> 5, 1*x -> x, etc."""
    match node:
        case Num() | Var():
            return node

        case UnaryOp(op='-', operand=Num(value=v)):
            return Num(-v)   # -5 -> Num(-5)

        case UnaryOp(op=op, operand=o):
            return UnaryOp(op, constant_fold(o))

        case BinOp(op=op, left=left, right=right):
            l = constant_fold(left)
            r = constant_fold(right)
            # Both constant: compute now
            if isinstance(l, Num) and isinstance(r, Num):
                match op:
                    case '+': return Num(l.value + r.value)
                    case '-': return Num(l.value - r.value)
                    case '*': return Num(l.value * r.value)
                    case '/' if r.value != 0: return Num(l.value / r.value)
            # Algebraic identities: x * 1 -> x, x + 0 -> x, etc.
            if isinstance(r, Num):
                if r.value == 0 and op == '+': return l
                if r.value == 0 and op == '-': return l
                if r.value == 1 and op == '*': return l
                if r.value == 1 and op == '/': return l
            if isinstance(l, Num):
                if l.value == 0 and op == '+': return r
                if l.value == 1 and op == '*': return r
                if l.value == 0 and op == '*': return Num(0)
            return BinOp(op, l, r)

def pretty(node):
    match node:
        case Num(value=v):           return str(v)
        case Var(name=n):            return n
        case BinOp(op=o, left=l, right=r): return f"({pretty(l)} {o} {pretty(r)})"
        case UnaryOp(op=o, operand=x):     return f"(-{pretty(x)})"

# Test constant folding
tests = [
    BinOp('+', Num(2), Num(3)),                          # 2+3 -> 5
    BinOp('*', Num(1), Var('x')),                         # 1*x -> x
    BinOp('+', Var('x'), Num(0)),                         # x+0 -> x
    BinOp('*', Num(2), BinOp('+', Num(3), Num(4))),       # 2*(3+4) -> 2*7 -> 14
    BinOp('+', BinOp('*', Num(2), Num(3)), Var('y')),     # (2*3)+y -> 6+y
    UnaryOp('-', Num(5)),                                  # -5 -> Num(-5)
]

for t in tests:
    folded = constant_fold(t)
    print(f"{pretty(t):30} -> {pretty(folded)}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ast-to-code-12) <!-- code-viz link -->

> **Watch out!**  Constant folding is only safe for *pure* sub-expressions.  Folding `f() + 0` to `f()` is correct for the arithmetic but changes the program if `f()` prints or mutates a global.  Only fold sub-trees made entirely of `Num`, `Bool`, and `Str` nodes with no `Call` or `Var` inside.

> **CTQ 4.1** Why is folding `f() + 0` to `f()` unsafe when `f` has side effects?
>
> **CTQ 4.2** The rule `x * 0 -> 0` needs the type check `l.value == 0`, not just `isinstance(l, Num)`.  Why does the type check matter?
>
> **CTQ 4.3** Dead code elimination turns `if true { body1 } else { body2 }` into `body1`.  How would you extend `constant_fold` to do it?

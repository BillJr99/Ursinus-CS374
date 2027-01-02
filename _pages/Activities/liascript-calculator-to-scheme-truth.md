<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-truth.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# From Calculator to Scheme: Truth, Short-Circuit and Iteration

This deck goes with the in-class [From Calculator to Scheme](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme.md) slides and the [error handling deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-practice.md).  Work through it after class, at your own pace: selection and truth, short-circuit evaluation, and iteration.

# Extension: Selection and Truth (self-paced)

An `if` statement evaluates the condition, then runs exactly one of its two branches.  That rule makes guarded divisions safe, it forces you to define what counts as true, and it separates `if` from every ordinary function call in your language.

## 1.  The Semantics of If

Selection evaluates the condition, then exactly one branch.  The words "exactly one" matter.  In `if (x != 0) { print 10 / x; } else { print 0; }`, evaluating the untaken branch would divide by zero.  Your executor already respects this rule, because the Python `if` inside `execute` chooses which subtree to walk.  The rule deserves a name: `if` is your first **non-strict** construct.  A non-strict construct deliberately leaves some of its parts unevaluated.

Truthiness is the rule that says which values may stand as a condition.  Three policies are common.  (a) Booleans only (Java): `if (count)` is a type error.  (b) Everything has a truth value (Python): zero, the empty string, and empty collections are falsy, and everything else is truthy.  (c) A designated set (C): zero is false, and any nonzero number is true.  The policy interacts with your type system.  A booleans-only language catches accidents like `if (x = 5)` that permissive languages run without complaint.

> **Watch out!**  The string `"false"` is truthy in Python because it is a non-empty string.  Its content plays no part in the truthiness test.  This surprises many beginners who expect the meaning of a value to decide its truth.  If your language adopts Python-style universal truthiness, spell this out in your documentation.

---

## Model 1: Which Values Count as True?

Every language designer must answer one question: which values are allowed to appear as a condition?  Python accepts almost anything: zero and empty collections are false, and everything else is true.  Java accepts only actual booleans.  C treats zero as false and any nonzero number as true.  None of these is the one right answer.  Each trades convenience against catching bugs at compile time.  In this model you run all three policies side by side so the differences become concrete.

The condition values: `0`, `1`, `-3`, `""`, `"false"`, an empty list, the boolean `false`.

Run the Python truthiness table:

<!-- run: id=cs374-liascript-calculator-to-scheme-13 viz=env -->
```python
test_values = [0, 1, -3, "", "false", [], False, True, None, 0.0, 0.1]

print(f"{'Value':<12} {'Python bool()':<16} {'C-style (!=0)':<16} {'Java (bool only)'}")
print("-" * 60)
for v in test_values:
    python_result = bool(v)
    # C-style: only numbers treated as truthy/falsy
    try:
        c_style = bool(v) if isinstance(v, (int, float)) else "TYPE ERROR"
    except:
        c_style = "TYPE ERROR"
    # Java-style: only booleans allowed
    java_style = bool(v) if isinstance(v, bool) else "TYPE ERROR"
    print(f"{str(v):<12} {str(python_result):<16} {str(c_style):<16} {str(java_style)}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-13) <!-- code-viz link -->

### Critical Thinking Questions

1.  For each value, rule its truth under policies (a), (b), and (c) (write "error" where the policy rejects it).  Where do the policies disagree most surprisingly?  (`"false"` deserves the team's attention; it is a non-empty string, so it is truthy in Python even though it looks false.)
2.  The classic C bug `if (x = 5)` (assignment, not comparison) runs and is always true.  Which policy, and separately which grammar decision (is assignment an expression?), each independently prevents it?  Your language gets two chances to stop this bug; choose at least one.
3.  Decide your project's truthiness policy and write the `truthy(value)` specification in `SEMANTICS.md` language: exhaustive, no "etc."

---

## Model 2: If Is Non-Strict

Saying "the untaken branch is not evaluated" is one thing.  Proving it is another.  In this model a special `Bomb` node plays the role of a branch that would crash the program if it were ever executed.  If the interpreter is non-strict, the bomb never goes off, and that silence is the evidence.  Watch the single line that makes this work: a Python ternary that chooses which recursive call to make, rather than making both.

Prove that `if` does not evaluate the untaken branch:

<!-- run: id=cs374-liascript-calculator-to-scheme-14 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:       value: float
@dataclass
class BinOp:     op: str; left: Any; right: Any
@dataclass
class Cond:      cond: Any; then_: Any; else_: Any
@dataclass
class Bomb:
    pass  # evaluating this should explode

def truthy(v):
    if isinstance(v, bool): return v
    if isinstance(v, (int, float)): return v != 0
    return v is not None

def evaluate(node, env):
    if isinstance(node, Num):   return node.value
    if isinstance(node, bool):  return node
    if isinstance(node, Bomb):  raise RuntimeError("untaken branch was evaluated!")
    if isinstance(node, Cond):
        cond_val = evaluate(node.cond, env)
        # Non-strict: only evaluate the TAKEN branch
        return evaluate(node.then_ if truthy(cond_val) else node.else_, env)
    if isinstance(node, BinOp):
        L, R = evaluate(node.left, env), evaluate(node.right, env)
        return {"+": lambda: L+R,
                "-": lambda: L-R,
                "*": lambda: L*R,
                "/": lambda: L/R}[node.op]()
    raise TypeError(f"unknown: {node!r}")

# Test 1: false condition, else branch evaluated, then_ (Bomb) skipped
result1 = evaluate(Cond(False, Bomb(), Num(42)), {})
print(f"false -> else: {result1}")  # 42

# Test 2: true condition, then_ evaluated, else_ (Bomb) skipped
result2 = evaluate(Cond(True, Num(99), Bomb()), {})
print(f"true -> then: {result2}")   # 99

# Test 3: both branches safe
result3 = evaluate(Cond(Num(0), Num(1), Num(2)), {})
print(f"0 -> else: {result3}")  # 2 (0 is falsy)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-14) <!-- code-viz link -->

### Critical Thinking Questions

4.  The Bomb proves non-evaluation by absence of explosion.  Why is this a better test than inspecting return values, and what general testing idea (observing side effects to detect evaluation) did you just use?
5.  In the `evaluate` function for `Cond`, the key line is `evaluate(node.then_ if truthy(cond_val) else node.else_, env)`.  This is a Python ternary that chooses which recursive call to make.  Why does this implement non-strictness, while `evaluate(node.then_, env) + evaluate(node.else_, env)` would not?

---

### Reading the Code

- `Bomb` is a node whose evaluation always raises.  Putting one in a branch is how you prove the branch was skipped.  If the program prints an answer instead of exploding, the evaluator never went there.
- The `Cond` case evaluates the condition, then evaluates exactly one of `then_` and `else_`.  Compare that with the `BinOp` case, which always evaluates both children.  That difference is the definition of non-strict.
- This is why `if` cannot be a function in a strict language.  A function call evaluates its arguments first, so `my_if(cond, a, b)` would evaluate both `a` and `b` before `my_if` ever ran, and the Bomb would go off.

### Try It Yourself

Write `if` as an ordinary function, watch it fail, then fix it the way real languages do.  The fix uses a thunk: a function that takes no arguments and wraps an expression so the expression is not evaluated until someone calls the function.

<!-- run: id=cs374-liascript-calculator-to-scheme-15 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

def boom():
    raise ZeroDivisionError("this branch should never have run")

print("=== 1. if as a FUNCTION: both arguments are evaluated first ===")
def my_if(cond, then_val, else_val):
    return then_val if cond else else_val

try:
    print(f"  my_if(True, 42, boom()) = {my_if(True, 42, boom())}")
except ZeroDivisionError as e:
    print(f"  my_if(True, 42, boom()) -> {type(e).__name__}: {e}")
    print("  The else branch ran even though the condition was True.")

print("\n=== 2. Python's own if: non-strict ===")
print(f"  42 if True else boom() = {42 if True else boom()}")

print("\n=== 3. The fix real languages use: pass THUNKS ===")
def my_if_lazy(cond, then_thunk, else_thunk):
    return then_thunk() if cond else else_thunk()

print(f"  my_if_lazy(True, lambda: 42, lambda: boom()) = "
      f"{my_if_lazy(True, lambda: 42, lambda: boom())}")

# TODO 1: explain in one sentence why wrapping in `lambda:` fixes it.
#         What did the lambda delay, and until when?

# TODO 2: Haskell needs no thunks here, because it is lazy by default.
#         What does that buy, and what does it cost? Name one thing that
#         becomes harder to reason about.

# TODO 3: your language's `if` is a NODE, not a function. Write the one
#         sentence for SEMANTICS.md stating that it evaluates its condition
#         and then exactly one branch.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-15) <!-- code-viz link -->

Expected output: the first call raises, the second prints `42`, the third prints `42`.  That progression is why `if` is built into the grammar rather than shipped as a library function.

Remember two things from the extensions above.  `if` evaluates its condition and then exactly one branch, which makes it non-strict.  Your truthiness policy decides which values may serve as that condition, and you must write the policy down.

# Extension: Short-Circuit Evaluation (self-paced)

You have seen that `if` skips one whole branch.  Now look inside the condition itself.  Does evaluating `a and b` always look at both `a` and `b`?  In most languages the answer is no.  That "no" is not a performance trick.  It is a guarantee, and programs are written to depend on it.  This part examines when `and` and `or` may stop early, and why your interpreter must treat them differently from ordinary binary operators.

## 2.  And/Or That Stop Early

Short-circuit operators evaluate left to right and stop as soon as the answer is known.  `false and X` never evaluates `X`.  `true or X` never evaluates `X`.  This is a semantic guarantee rather than an optimization.  The test `if (i < len(a) and a[i] > 0)` is only safe because the bounds check guards the access.  To implement this guarantee, `and` and `or` cannot be ordinary `BinOp`s, because your `BinOp` case evaluates both children first (post-order).  They need their own node and their own evaluation rule.

$$
\mathcal{E}[\![l \text{ and } r]\!] = \begin{cases} \mathcal{E}[\![l]\!] & \text{if } \mathcal{E}[\![l]\!] \text{ is falsy} \\ \mathcal{E}[\![r]\!] & \text{otherwise} \end{cases}
$$

(Note the Python-style refinement: returning the deciding operand rather than a normalized boolean is itself a design choice.  Java normalizes; Python does not.)

> **Watch out!**  Short-circuit evaluation is not universal.  Some languages do not promise it: standard Pascal (ISO 7185) leaves the order of evaluation of the operands of `and`/`or` to the implementation, and they may not both be evaluated; Fortran likewise lets the compiler skip an operand of `.and.`/`.or.` when the result is already known, without requiring it to.  Visual Basic's `And`/`Or` always evaluate both operands (VB.NET adds `AndAlso`/`OrElse` for short-circuiting).  If you port code that relies on short-circuiting as a guard, check the target language's specification.  You cannot assume the right operand is skipped.

---

## Model 3: Short-Circuit in Action

`and` and `or` cannot simply be added to your existing `BinOp` evaluator, because `BinOp` always evaluates both children before doing anything with them.  Logical operators need their own node type with their own evaluation rule, one that reaches for the right child only after deciding whether it is needed.  The Bomb test makes this difference visible.  If the right side were always evaluated, the bomb would explode.

<!-- run: id=cs374-liascript-calculator-to-scheme-16 viz=env -->
```python
# Short-circuit logic as its own node type: the right child is evaluated
# conditionally, unlike every BinOp. Demonstrated with a guard idiom.

class LogicOp:
    def __init__(self, op, left, right):
        self.op, self.left, self.right = op, left, right

def truthy(v):
    return bool(v)

def eval_logic(node, env, evaluate):
    left = evaluate(node.left, env)
    if node.op == "and":
        return evaluate(node.right, env) if truthy(left) else left
    if node.op == "or":
        return left if truthy(left) else evaluate(node.right, env)
    raise ValueError(f"unknown logical operator {node.op!r}")

# Proof that the right side is skipped: a right child that would explode.
class Bomb:
    pass

def evaluate_demo(node, env):
    if isinstance(node, (bool, int)):  return node
    if isinstance(node, Bomb):         raise RuntimeError("the right side was evaluated!")
    if isinstance(node, LogicOp):      return eval_logic(node, env, evaluate_demo)
    raise TypeError(f"unknown node {node!r}")

print(evaluate_demo(LogicOp("and", False, Bomb()), {}))   # False, no explosion
print(evaluate_demo(LogicOp("or",  True,  Bomb()), {}))   # True, no explosion

try:
    evaluate_demo(LogicOp("and", True, Bomb()), {})        # True: must look right
except RuntimeError as e:
    print("as expected:", e)

# Real use: Python-style short-circuit
items = [10, 20, 30]
i = 5   # out of bounds

# Safe guard using Python's short-circuit:
result = i < len(items) and items[i] > 0
print(f"Safe guard result: {result}")   # False (never indexes out of bounds)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-16) <!-- code-viz link -->

The guarantee that `i < n and items[i] > 0` never indexes out of bounds depends on:

[( )] The parser checking array lengths
[( )] Operator precedence placing and below comparison
[(X)] The semantic rule that and does not evaluate its right operand when the left is falsy
[( )] The type checker proving i is a number

In Python, `x or "default"` returns `"default"` when `x` is falsy.  This behavior (returning the operand rather than normalizing to `True`/`False`) is called:

[( )] Type coercion
[( )] Lazy evaluation
[(X)] Short-circuit evaluation with value-preserving semantics
[( )] Boolean normalization

### Critical Thinking Questions

6.  Trace why `LogicOp` cannot be folded into your `BinOp` case: quote the one line of the BinOp evaluator that makes it impossible.
7.  Your parser must give `and`/`or` a precedence tier.  Should `a == b and c == d` parse as `(a == b) and (c == d)`?  Place the new tier in your precedence ladder (looser or tighter than comparison?) and justify with that example.
8.  Python's `and`/`or` return one of their operands, not necessarily a boolean.  So `"hello" and "world"` returns `"world"`, and `"" or "default"` returns `"default"`.  Is this surprising?  Name one production use of this behavior.

---

## Model 4: Language Comparison

You now know that `and`/`or` short-circuit.  A second, independent question remains: what do they return?  Python returns the operand that decided the outcome, not a normalized boolean.  That choice allows short idioms like `name or "Anonymous"`.  Java always returns `true` or `false`.  Both choices are internally consistent.  This model shows their practical consequences side by side before you commit to one in your own language.

<!-- run: id=cs374-liascript-calculator-to-scheme-17 viz=env -->
```python
# Python's short-circuit with value-preserving semantics
print("Python 'and' returns operand:")
print(f"  True and 'hello'  -> {True and 'hello'!r}")
print(f"  False and 'hello' -> {False and 'hello'!r}")
print(f"  0 and 'hello'     -> {0 and 'hello'!r}")

print("\nPython 'or' returns operand:")
print(f"  '' or 'default'   -> {('' or 'default')!r}")
print(f"  0 or 42           -> {(0 or 42)!r}")
print(f"  'x' or 'default'  -> {('x' or 'default')!r}")

print("\nCommon Python idiom: default values")
name = ""
display = name or "Anonymous"
print(f"  display = {display!r}")

print("\nCommon Python idiom: conditional assignment")
config = None
timeout = config or 30
print(f"  timeout = {timeout}")

print("\nNote: Java 'and'/'or' always return boolean:")
# In Java: boolean b = true && false;  // always true or false
# Python allows: x = True and "hello"  // returns "hello"
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-17) <!-- code-viz link -->

### Critical Thinking Questions

9.  The Python idiom `name = input_name or "Anonymous"` relies on short-circuit value-preserving semantics.  Rewrite this as an explicit `if` statement.  Which version do you prefer, and why?
10.  Should your project language's `and`/`or` return the deciding operand (Python style) or always return a boolean (Java style)?  Write a program whose output differs between the two choices.

---

### Reading the Code

- Python's `and`/`or` return an operand, not a boolean.  `True and "hello"` is `"hello"`.  Java's `&&` is defined to produce a `boolean`, so the same expression would not type-check there.
- Your language must make two independent decisions.  Does `and` stop early (short-circuit)?  Does it return a boolean or one of its operands (value-preserving)?  A language can pick either answer to each.
- The value-preserving choice is what makes the idiom `name = user_input or "anonymous"` work.  It is also what makes `0 or "default"` return `"default"`, which surprises people, because `0` is falsy.

### Try It Yourself

Decide both questions for your language, and find the case where the two choices disagree.

<!-- run: id=cs374-liascript-calculator-to-scheme-18 viz=env -->
```python
print("=== Python: and/or return an OPERAND ===")
cases = [
    ('True and "hello"',  True and "hello"),
    ('False and "hello"', False and "hello"),
    ('"" or "fallback"',  "" or "fallback"),
    ('0 or "fallback"',   0 or "fallback"),
    ('"a" or "b"',        "a" or "b"),
]
for label, value in cases:
    print(f"  {label:22} -> {value!r:12} (type {type(value).__name__})")

print("\n=== A boolean-only language would give ===")
for label, value in cases:
    print(f"  {label:22} -> {bool(value)!r}")

# TODO 1: find the line where the two columns disagree in a way that
#         MATTERS, not just in type. Hint: look at the fallback idiom.

# TODO 2: your language has two independent decisions:
#           (a) does `and` evaluate its right operand when the left is false?
#           (b) does `and` return a boolean, or one of its operands?
#         Write both answers into SEMANTICS.md. Name a language for each
#         of the four combinations, or argue that one combination is silly.

# TODO 3: implement `default(value, fallback)` as a FUNCTION and show it
#         behaves differently from `value or fallback` for at least one
#         input. Which behaviour do you want in your language?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-18) <!-- code-viz link -->

Expected output: `0 or "fallback"` gives `"fallback"` in the first column and `True` in the second.  If your language ever means "use the default only when the value is missing", that row is the bug waiting to happen.

Remember two things from the extensions above.  `and` and `or` stop as soon as the left operand decides the answer, so they need their own node and rule instead of the `BinOp` case.  Whether they return a boolean or the deciding operand is a separate choice, and you must document both.

# Extension: Iteration (self-paced)

A `while` loop runs its body as long as the condition holds, and a loop that never ends is its most dangerous failure.  You need to decide when the condition is re-checked, whether the body gets a fresh environment each time, and what it means to exit the loop early, because these details decide which programs your language runs correctly.

## 3.  While, and the Questions It Raises

Your `While` executor re-evaluates the condition before each pass.  The semantics are definite and easy to implement, and they raise three design questions your team must answer in `SEMANTICS.md`:

1.  Does the body create a fresh scope per iteration?
2.  Do you provide `break`/`continue`, and if so, how?
3.  Will you offer a counting `for`, and is it core syntax or syntactic sugar?

The break/continue trick: use exception classes.  A `break` statement raises a `BreakSignal`, and the `While` executor catches it and leaves the loop.  `continue` works the same way with a `ContinueSignal`.

> **Watch out!** `break` and `continue` behave differently across languages.  In Python, `break` inside a `for`/`while` exits only the innermost loop; a `break` nested three loops deep does not escape all three.  Some languages (Java, Kotlin) offer labeled breaks to exit an outer loop directly.  When you implement these statements in your interpreter, decide up front how deeply nested `break` can reach, and document it.  The choice affects which programs are expressible and how much state the interpreter must track.

<!-- run: id=cs374-liascript-calculator-to-scheme-19 viz=env -->
```python
from dataclasses import dataclass
from typing import Any, List

@dataclass
class Num:    value: float
@dataclass
class Var:    name: str
@dataclass
class BinOp:  op: str; left: Any; right: Any
@dataclass
class While:  cond: Any; body: Any
@dataclass
class Block:  stmts: List[Any]
@dataclass
class Assign: name: str; expr: Any
@dataclass
class Print:  expr: Any
@dataclass
class Break:  pass
@dataclass
class Continue: pass

class BreakSignal(Exception):    pass
class ContinueSignal(Exception): pass

def truthy(v):
    return v != 0 if isinstance(v, (int, float)) else bool(v)

def evaluate(node, env):
    if isinstance(node, Num):   return node.value
    if isinstance(node, Var):   return env.get(node.name, 0)
    if isinstance(node, BinOp):
        L, R = evaluate(node.left, env), evaluate(node.right, env)
        return {"+":  lambda: L+R,
                "-":  lambda: L-R,
                "*":  lambda: L*R,
                "/":  lambda: L/R,
                ">":  lambda: float(L>R),
                "<":  lambda: float(L<R),
                ">=": lambda: float(L>=R),
                "<=": lambda: float(L<=R),
                "==": lambda: float(L==R),
                "!=": lambda: float(L!=R)}[node.op]()

def execute(stmt, env):
    if isinstance(stmt, Assign):
        env[stmt.name] = evaluate(stmt.expr, env)
    elif isinstance(stmt, Print):
        print(evaluate(stmt.expr, env))
    elif isinstance(stmt, Block):
        for s in stmt.stmts:
            execute(s, env)
    elif isinstance(stmt, Break):
        raise BreakSignal()
    elif isinstance(stmt, Continue):
        raise ContinueSignal()
    elif isinstance(stmt, While):
        while truthy(evaluate(stmt.cond, env)):
            try:
                execute(stmt.body, env)
            except ContinueSignal:
                continue   # re-evaluate condition
            except BreakSignal:
                break      # exit loop
    else:
        raise TypeError(f"unknown stmt: {stmt!r}")

# Print the first multiple of 7, then break out while n <= 50 is still true.
# There is no If node yet, so the break is unconditional:
# n = 7; while n <= 50: print n; n = n + 7; break
env = {}
program = Block([
    Assign("n", Num(7)),
    While(BinOp("<=", Var("n"), Num(50)),
        Block([
            Print(Var("n")),
            Assign("n", BinOp("+", Var("n"), Num(7))),
            Break(),   # only print the first one
        ])),
])
print("First multiple of 7:")
execute(program, env)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-19) <!-- code-viz link -->

### Critical Thinking Questions

11.  The `BreakSignal` and `ContinueSignal` exception classes contain no data.  Why use custom exception classes rather than a boolean flag variable?
12.  When `ContinueSignal` is caught by the `While` executor's `except ContinueSignal: continue`, what Python statement does the bare `continue` refer to?  Trace the control flow carefully.
13.  **Desugaring.**  Implement `for (let i = 0; i < n; i = i + 1) { body }` as a parser transformation that produces the abstract syntax tree (AST) of `{ let i = 0; while (i < n) { body; i = i + 1; } }`.  What is this called, and why does it mean you get `for` loops for free with no new evaluator code?

---

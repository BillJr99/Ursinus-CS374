---
layout: textbook
permalink: /Tutorials/EnvironmentsExtensions
title: "CS374: Optional Extensions to the Environments and Scope Lab"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Trace lexical and dynamic scope by hand on the same program"
    - "Work through models of runtime type checking, type inference, and a type-error postmortem"
    - "Extend the tutorial's checker with the remaining type rules, and run it on real source files"

tags:
  - scope
  - types
  - tutorial

---

Everything here is optional and earns no points.  These sections go deeper than [Environments and Scope]({{ site.baseurl }}/Assignments/EnvironmentsLab): paper traces of lexical and dynamic scope, and worked models of type systems from the *Type Systems* activity.

### Extension A: Trace Binding and Scope on Paper

Do this on paper; you may do it alone even if you did the rest of the lab with a partner.  Put your answers in `notes.md` under this section's name (a photo of the paper is fine).  Two terms first.  Under lexical scope, a name refers to the binding in the enclosing text of the program.  Under dynamic scope, a name refers to the most recent binding made by any caller that is still running.

#### A.1: Trace the Shadowing Expression

Evaluate `let x = 2 in let x = x + 1 in x * x` by hand, drawing the environment at each step.  The inner `x` shadows the outer one.  Write the lexical trace table and the final value in `notes.md`; no code.

| Step | Expression being evaluated | Environment chain (lexical) | Result |
|------|----------------------------|-----------------------------|--------|
| 1 | `let x = 2 in ...` binds the outer `x` | `E1{x=2} -> E0{}` | scope `E1` entered |
| 2 | `x + 1`, evaluated inside `E1` | | |
| 3 | `let x = <step 2 result> in ...` binds the inner `x` | | |
| 4 | `x * x`, evaluated inside the inner scope | | |
| 5 | the inner `let` ends, then the outer `let` ends | | |

#### A.2: Predict It Under Dynamic Scope

Copy the same table under "Environment chain (dynamic)" and fill it in under the dynamic rule: a name refers to the most recent binding made by any caller still running.  Mark the exact step where the two tables first differ, or say what a program would need before they could.

#### A.3: Decide the Unbound-Variable Behavior

Write a two-line expression that uses an unbound variable, trace it, and decide what error the evaluator should raise and at what moment: when the program is read, when the enclosing `let` is entered, or when the lookup runs.  The class raises `LangNameError`; the moment is the real decision.  Write the error and moment as one sentence in `notes.md`.

#### A.4: Write Two Probe Programs for the Mystery Scoping Language

A probe program's output differs under lexical and dynamic scope, so it can reveal a hidden rule.  The shape: a function reads a name it did not bind, and it is called from a place that rebinds that name.  Write two probes and four predictions (one per program per rule) in `notes.md`.  If both predictions match, the probe cannot tell the rules apart; change it.  Run them against the Mystery Scoping Language interpreter in Part II of the *Binding and Scope* activity.

### Extension B: The Full Trace Table

Step 1.4 asked only for the six printed values.  This extension traces the same program one row per step, and then runs it by hand through your class.

#### B.1: Fill In the Trace Table Before You Run Anything

**You write (in `notes.md` under B.1):** the 20-row trace table.  No code.

> **Do this.**
> 1. Copy the table below into `notes.md`, one row per numbered step, and fill in every row from the rules, not by running code.  Step 1 is done for you as a model.
> 2. Draw each chain innermost-first, as in the trace output, naming the scopes `top`, `A`, `B`, and `C`.  In the Result column write the value printed (for a `print` step), the binding created or changed and in which scope (for a `let` or assignment step), or "enter" and "leave" for the braces.
> 
| Step | Line | Environment chain | Result |
|------|------|-------------------|--------|
| 1 | `let x = 1;` | `top{x=1}` | `x=1` created in `top` |
| 2 | `let y = 10;` | | |
| ... | one row per step, through step 20 `print y;` | | |

#### B.2: Run the Program Through Your Class and Compare

Translate each step into a call on your class; this previews the `Let`, `Assign`, `Block` and `Var` cases of a Python interpreter.  Write `trace_run.py` next to `scope_lab.py`: one line per step 1-20, except the three "leave block" steps, each ending with a comment holding the step number and the original line.  Import `Environment` with `from scope_lab import Environment`; name each scope's variable after it (`top`, `a`, `b`, `c`), and call the method on the innermost open scope.  Run `python3 trace_run.py` and compare the six printed values with `python3 test_scope_lab.py --trace`.

| Kind of step | How to think about it |
|---|---|
| `{` (enter a block) | Make a new `Environment` whose parent is the current block's variable, named for the new block. |
| `let name = value;` (define) | A `let` defines on the current scope, never an outer one.  Read another variable first with a `lookup`. |
| `name = expression;` (assign) | Build the value from `lookup` calls, then call `assign` on the current scope and let it walk the chain. |
| `print name;` | Print a `lookup` on the innermost open scope. |
| `}` (leave a block) | No call.  Use the parent's variable for every line after it. |

> **You should see.** Six integers, in the order of steps 12, 14, 15, 17, 19 and 20, matching the last six lines of `--trace`.
>
> **If it fails.** `NameError: name 'b' is not defined` means a line uses a block variable before its `(enter)` line.  `LangNameError: ... 'z'` means a line after step 13 used a scope outside block B.  A value disagreement means a `define` where the program has no `let`, or a call on the wrong block's variable.

### Extension C: Worked Models of Type Systems

This extension opens with a short paper exercise, then four worked models: a runtime checker for the interpreter you are building, a trace of it on compound expressions, inference by hand, and a type-error postmortem.  Each model has a script you can run and questions to talk through (with your partner, if you have one).  They go further than the lab into what a type system buys and costs.

#### Type Systems on Paper

Write a small program and annotate each subexpression with its type.  Find one expression a static checker would reject but a dynamic language would run, and say which behavior you prefer.  State one guarantee a type system gives and one program it forbids that you wish it allowed.

#### Model 1: A Dynamically, Strongly Typed Core

Your interpreter already evaluates `3.0 + 4.0`.  This model adds a gatekeeper: before touching the operands, it checks whether the combination makes sense and raises an error naming both types if not.  The language checks at runtime and refuses silent coercion, the choice Python makes.  Coercion is a conversion the language performs on its own; refusing it makes the typing *strong*, and checking while the program runs makes it *dynamic*.

**You write:** `model1_strong.py` - the script below, pasted as is.  It is not submitted.
**You run:** `python3 model1_strong.py`

<!-- run: id=cs374-tutorial-environments-extensions-1 viz=env -->
```python
# Adding strong dynamic typing to the BinOp evaluator: check, then compute.

def type_name(v):
    return {bool: "bool", float: "number", str: "string"}.get(type(v), type(v).__name__)

def eval_binop(op, left, right):
    """Strong typing: refuse undefined mixtures with a located, specific error."""
    if op in ("+", "-", "*", "/"):
        if op == "+" and isinstance(left, str) and isinstance(right, str):
            return left + right                   # string concatenation: licensed
        if isinstance(left, bool) or isinstance(right, bool):
            raise TypeError(f"arithmetic on bool is not defined: "
                            f"{type_name(left)} {op} {type_name(right)}")
        if isinstance(left, float) and isinstance(right, float):
            if op == "+": return left + right
            if op == "-": return left - right
            if op == "*": return left * right
            if op == "/":
                if right == 0: raise ZeroDivisionError("division by zero")
                return left / right
        raise TypeError(f"operator {op!r} not defined for "
                        f"{type_name(left)} and {type_name(right)}")
    if op in ("<", "<=", ">", ">=", "==", "!="):
        if type(left) is not type(right):
            raise TypeError(f"cannot compare {type_name(left)} with {type_name(right)}")
        return {"<": left < right, "<=": left <= right, ">": left > right,
                ">=": left >= right, "==": left == right, "!=": left != right}[op]
    raise ValueError(f"unknown operator {op!r}")

print("=== Type Checking Results ===")
for l, op, r in [(3.0, "+", 4.0), ("ab", "+", "cd"), (3.0, "+", "cd"),
                 (True, "*", 2.0), (3.0, "<", "cd"), (3.0, "/", 0.0)]:
    try:
        result = eval_binop(op, l, r)
        print(f"  {l!r} {op} {r!r} = {result!r}")
    except (TypeError, ZeroDivisionError) as e:
        print(f"  {l!r} {op} {r!r} -> {type(e).__name__}: {e}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-environments-extensions-1) <!-- code-viz link -->

> **You should see.**  Three passes and three refusals, each refusal naming both operand types.

```text
=== Type Checking Results ===
  3.0 + 4.0 = 7.0
  'ab' + 'cd' = 'abcd'
  3.0 + 'cd' -> TypeError: operator '+' not defined for number and string
  True * 2.0 -> TypeError: arithmetic on bool is not defined: bool * number
  3.0 < 'cd' -> TypeError: cannot compare number with string
  3.0 / 0.0 -> ZeroDivisionError: division by zero
```

A static checker produces the same kind of message, with two differences: it names a line and column, and it fires before the program runs rather than while it runs.

`type_name` turns a Python type into the name the error messages print.  The first `if` in `eval_binop` handles arithmetic: it allows string concatenation, refuses booleans, computes on two floats, and refuses everything else.  The second `if` handles comparisons, which require both sides to have the same type.

##### Critical Thinking Questions

1.  Identify the lines that make this typing *strong* (refusals) versus the line that would make it *weak* if you replaced a refusal with `float(...)` coercion.  Make the weak version mentally: what does `3.0 + "cd"` return, and what bug class did you just legalize?
2.  We licensed `+` for two strings but not `*` for string and number.  Python licenses `"ab" * 3`.  Debate and record your project's policy on string repetition, and add it to `SEMANTICS.md` (your team language's semantics document).
3.  Where would a *static* checker for your language live in the pipeline (between which two existing stages), and what would it walk?  You already own every data structure it needs; name them.

#### Model 2: Tracing the Runtime Checker on a Compound Expression

A dynamically typed interpreter never checks in advance; every check rides along with evaluation.  Values form at the literals and meet at each operator, where the gatekeeper checks the pair before combining them.  For `(3.0 + 4.0) < ("total: " + 12.0)`, step 1 completes, step 2 fails, and the `<` never runs.  Checks are interleaved with execution, so an error stops the program in flight rather than before takeoff.

**You write:** `model2_trace.py` - the script below, pasted as is.  It is not submitted.
**You run:** `python3 model2_trace.py`

<!-- run: id=cs374-tutorial-environments-extensions-2 viz=env -->
```python
def type_name(v):
    return {bool: "bool", float: "number", str: "string"}.get(type(v), type(v).__name__)

STEP = 0

def evaluate(node):
    """Evaluate a tuple-AST bottom-up, narrating every type check."""
    global STEP
    kind = node[0]
    if kind == "lit":
        return node[1]
    op, left_node, right_node = node
    left  = evaluate(left_node)     # innermost first:
    right = evaluate(right_node)    # children are fully evaluated before we check
    STEP += 1
    print(f"  step {STEP}: {left!r} {op} {right!r}  "
          f"[{type_name(left)} {op} {type_name(right)}]", end="  ")
    if op in "+-*/":
        if isinstance(left, float) and isinstance(right, float):
            result = {"+": left + right, "-": left - right,
                      "*": left * right, "/": left / right}[op]
            print(f"check OK -> {result!r}")
            return result
        if op == "+" and isinstance(left, str) and isinstance(right, str):
            print(f"check OK -> {(left + right)!r}")
            return left + right
        print("check FAILS")
        raise TypeError(f"operator {op!r} not defined for "
                        f"{type_name(left)} and {type_name(right)}")
    if op == "<":
        if type(left) is not type(right):
            print("check FAILS")
            raise TypeError(f"cannot compare {type_name(left)} with {type_name(right)}")
        print(f"check OK -> {left < right}")
        return left < right
    raise ValueError(f"unknown operator {op!r}")

good = ("<", ("+", ("lit", 3.0), ("lit", 4.0)),
             ("*", ("lit", 2.0), ("lit", 6.0)))
bad  = ("<", ("+", ("lit", 3.0), ("lit", 4.0)),
             ("+", ("lit", "total: "), ("lit", 12.0)))

print("=== (3.0 + 4.0) < (2.0 * 6.0) ===")
print("final value:", evaluate(good))

print("\n=== (3.0 + 4.0) < ('total: ' + 12.0) ===")
STEP = 0
try:
    evaluate(bad)
except TypeError as e:
    print(f"stopped by TypeError: {e}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-environments-extensions-2) <!-- code-viz link -->

> **You should see.**  Both traces, one step per line.  The first prints three `check OK` lines (`7.0`, `12.0`, `True`) and then `final value: True`.  The second prints `step 1: 3.0 + 4.0  [number + number]  check OK -> 7.0`, then `step 2: 'total: ' + 12.0  [string + number]  check FAILS`, then `stopped by TypeError: operator '+' not defined for string and number`.  Step 1 prints its result before step 2 fails.

```text
=== (3.0 + 4.0) < (2.0 * 6.0) ===
  step 1: 3.0 + 4.0  [number + number]  check OK -> 7.0
  step 2: 2.0 * 6.0  [number * number]  check OK -> 12.0
  step 3: 7.0 < 12.0  [number < number]  check OK -> True
final value: True

=== (3.0 + 4.0) < ('total: ' + 12.0) ===
  step 1: 3.0 + 4.0  [number + number]  check OK -> 7.0
  step 2: 'total: ' + 12.0  [string + number]  check FAILS
stopped by TypeError: operator '+' not defined for string and number
```

An interpreter with dynamic (runtime) checking evaluates `(3.0 + 4.0) < ("a" + 1.0)`.  When is the type error for `"a" + 1.0` detected: before execution begins, when the `<` comparison runs, at the moment the `+` on `"a"` and `1.0` is evaluated (after `3.0 + 4.0` has already computed), or never, because dynamic languages coerce automatically?

> **Answer.**  At the moment the `+` on `"a"` and `1.0` is evaluated, after `3.0 + 4.0` has already computed.

##### Critical Thinking Questions

{:start="4"}
4.  The trace shows the checks firing in steps 1, 2, 3, the same order as evaluation.  State the general rule: in a dynamically typed interpreter, when does the check for an operator fire, relative to the evaluation of that operator's operands?
5.  In the failing trace, step 1 finished before the TypeError at step 2.  Suppose step 1 had been `print("charging card...")` instead of an addition.  What does this tell you about *where in a program's lifetime* you would prefer type errors to fire, and which typing discipline delivers that?
6.  Redo the failing trace as a *static* checker would perform it, before execution: rewrite the table with types only, no values.  Which columns disappear, and which check still fails?
{: start="4"}

#### Model 3: Type Inference by Hand

Type inference works out each variable's type from context alone: `let a = 2` gives `a: int` with no annotation.  The script is a bottom-up walk: visit each node, compute the type it must produce, and pass it upward.  When two branches disagree, the checker reports the error at that node, which can be far from the mistake.  It is not full Hindley-Milner (no type variables or unification), but it walks the same way and keeps the same kind of environment.

**You write:** `model3_infer.py` - the script below, pasted as is.  It is not submitted.
**You run:** `python3 model3_infer.py`

<!-- run: id=cs374-tutorial-environments-extensions-3 viz=env -->
```python
# Mini type inference: propagate types through a simple expression AST

class TInt:   pass
class TFloat: pass
class TStr:   pass
class TBool:  pass

def type_str(t):
    return {TInt: "int", TFloat: "float", TStr: "str", TBool: "bool"}[type(t)]

def infer(expr, env):
    """Infer the type of an expression given a type environment (name -> type)."""
    kind, *args = expr
    if kind == "int":     return TInt()
    if kind == "float":   return TFloat()
    if kind == "str":     return TStr()
    if kind == "bool":    return TBool()
    if kind == "var":
        name = args[0]
        if name in env:   return env[name]
        raise TypeError(f"undefined variable {name!r}")
    if kind == "let":
        name, val_expr, body_expr = args
        val_type = infer(val_expr, env)
        new_env = dict(env, **{name: val_type})
        print(f"  let {name}: {type_str(val_type)}")
        return infer(body_expr, new_env)
    if kind == "add":
        lt = infer(args[0], env)
        rt = infer(args[1], env)
        if type(lt) == type(rt) and isinstance(lt, (TInt, TFloat)):
            return lt
        if isinstance(lt, TStr) and isinstance(rt, TStr):
            return TStr()
        raise TypeError(f"cannot add {type_str(lt)} and {type_str(rt)}")
    if kind == "lt":
        lt = infer(args[0], env)
        rt = infer(args[1], env)
        if type(lt) != type(rt):
            raise TypeError(f"cannot compare {type_str(lt)} with {type_str(rt)}")
        return TBool()
    raise ValueError(f"unknown expression kind {kind!r}")

# let a = 2; let b = a + 3; let c = b < 10; in c
program = ("let", "a", ("int",), ("let", "b", ("add", ("var", "a"), ("int",)),
           ("let", "c", ("lt", ("var", "b"), ("int",)), ("var", "c"))))
# let a = 2; a + "hello"        (a type error)
bad_program = ("let", "a", ("int",), ("add", ("var", "a"), ("str",)))

for title, prog in [("Type Inference Trace", program), ("Type Error Program", bad_program)]:
    print(f"=== {title} ===")
    try:
        print(f"Result type: {type_str(infer(prog, {}))}")
    except TypeError as e:
        print(f"Type error: {e}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-environments-extensions-3) <!-- code-viz link -->

> **You should see.**  Under `=== Type Inference Trace ===`, the lines `let a: int`, `let b: int`, `let c: bool`, and `Result type: bool`.  Under `=== Type Error Program ===`, one line `let a: int` and then `Type error: cannot add int and str`.  No value is ever computed; only types move.

```text
=== Type Inference Trace ===
  let a: int
  let b: int
  let c: bool
Result type: bool
=== Type Error Program ===
  let a: int
Type error: cannot add int and str
```

Follow the environment through the good program.  It starts empty; `let a = 2` binds `a: TInt`; `let b = a + 3` looks up `a`, types the literal, applies `TInt + TInt -> TInt`, and binds `b: TInt`; `let c = b < 10` binds `c: TBool`; the body `("var", "c")` looks up `TBool`.  In the error program, the environment holds `{a: TInt}` when `add` finds `TInt + TStr` and raises.  The error is reported at the `add` node, but the root cause is the choice made at the first `let`.  That distance between the error location and the root cause is a recurring problem in type inference, and the reason good inference error messages are hard to write.

##### Critical Thinking Questions

{:start="7"}
7.  The inference trace shows `let a: int`, `let b: int`, `let c: bool`.  These are determined entirely from the *values* (literals), with no type annotations written.  Is this static or dynamic typing?  Explain.
8.  When inference encounters `a + "hello"`, it reports the error at the `add` expression.  But the *root cause* is that `a` was given an int value.  How far is the reported error from the root cause, and what does this say about inference error message quality?
9.  What would need to change to support `let a = 2; let b = a + 3.0;`?  (Hint: numeric type widening, `int + float -> float`.)  Modify the `infer` function to allow this.
{: start="7"}

#### Model 4: A Type-Error Postmortem

Weak typing is dangerous because the program does not crash.  When a language coerces instead of refusing, a type mistake flows onward as a plausible-looking value, and the first symptom appears far from the cause.  A checkout system reads `subtotal = "19.99"` (a string from a form) and `shipping = 5.00`; the weak language adds shipping and then 6% tax, computing `("19.99" + 5.00) * 1.06` as `"19.995" * 1.06 = 21.1947`, charging $21.19 instead of $26.49 with no error anywhere.  The strong version stops at step 2 with a `TypeError`.

**You write:** `model4_postmortem.py` - the script below, pasted as is.  It is not submitted.
**You run:** `python3 model4_postmortem.py`

<!-- run: id=cs374-tutorial-environments-extensions-4 viz=env -->
```python
# Simulate both typing disciplines on the same buggy program.

def to_js_str(v):
    if isinstance(v, float) and v == int(v):
        return str(int(v))          # 5.0 renders as "5", as in JavaScript
    return str(v)

def weak_add(a, b):
    """JavaScript-style +: if either side is a string, concatenate."""
    if isinstance(a, str) or isinstance(b, str):
        return to_js_str(a) + to_js_str(b)
    return a + b

def weak_mul(a, b):
    """JavaScript-style *: coerce both sides toward number."""
    return float(a) * float(b)

def strong_add(a, b):
    if type(a) is not type(b):
        raise TypeError(f"cannot add {type(a).__name__} and {type(b).__name__}")
    return a + b

subtotal = "19.99"       # the latent mistake: a string from the form
shipping = 5.00

print("=== Weak mode: no errors, wrong money ===")
step2 = weak_add(subtotal, shipping)
print(f"  step 2: {subtotal!r} + {shipping!r} -> {step2!r}")
step3 = weak_mul(step2, 1.06)
print(f"  step 3: {step2!r} * 1.06 -> {step3!r}")
print(f"  charged: ${step3:.2f}   (intended: ${(19.99 + 5.00) * 1.06:.2f})")

print("\n=== Strong mode: stops at the mistake ===")
try:
    strong_add(subtotal, shipping)
except TypeError as e:
    print(f"  step 2: TypeError: {e}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-environments-extensions-4) <!-- code-viz link -->

> **You should see.**  The weak run prints `step 2: '19.99' + 5.0 -> '19.995'`, `step 3: '19.995' * 1.06 -> 21.1947`, and `charged: $21.19   (intended: $26.49)`, with no error anywhere.  The strong run prints one line, `step 2: TypeError: cannot add str and float`, and stops.

```text
=== Weak mode: no errors, wrong money ===
  step 2: '19.99' + 5.0 -> '19.995'
  step 3: '19.995' * 1.06 -> 21.1947
  charged: $21.19   (intended: $26.49)

=== Strong mode: stops at the mistake ===
  step 2: TypeError: cannot add str and float
```

In a weakly typed language, `"19.99" + 5.0` yields `"19.995"` and `"19.995" * 1.06` yields `21.1947`.  Is the deepest design problem this postmortem illustrates floating-point rounding error, the slowness of string operations, silent coercion letting a type mistake flow through the program as plausible-looking wrong values instead of stopping with an error, or the inability of strings to represent decimal numbers?

> **Answer.**  Silent coercion lets a type mistake flow through the program as plausible-looking wrong values instead of stopping with an error.

##### Critical Thinking Questions

{:start="10"}
10.  Walk the postmortem table: at which step did the *type* first go wrong, and at which step did the *money* first go wrong?  Why is it significant that these are different steps?
11.  Step 2 coerced number -> string, but step 3 coerced string -> number.  Write the coercion rule a language designer would have to publish to justify both choices at once.  Does the result sound principled or accidental?
12.  The weak-mode run produces no error at any point; the bug would surface only as customer complaints.  Name two other places in the software pipeline (besides the language's type system) where this bug could have been caught, and what each catch would cost compared to a step-2 TypeError.
13.  For your project language: which, if any, of these coercions will you allow?  Record the decision in `SEMANTICS.md`, citing this postmortem as evidence for or against.
{: start="10"}

### Extension D: The Remaining Type Rules

The class language has three more constructs: `Assign`, `LogicOp`, and `UnaryOp`.  `check_stmt` and `check_expr` currently raise `NotImplementedError` for them.  Each rule follows the same unknown-type rule: when a type it compares is `None`, skip the check.

**`Assign` in `check_stmt`.**  Look up the declared type through the chain (catching `LangNameError`), type the new value, and if both are known and differ, raise `'<name>' declared <declared>, but assigned a value of type <actual>` at the node's line and column.  An assignment changes a value, never a type.

**`LogicOp` in `check_expr`.**  Type both operands; if both are known and either is not `Bool`, raise naming the operator and both types.  Return `Bool`.

**`UnaryOp` in `check_expr`.**  Type the operand, work out the wanted type (`not` wants `Bool`, `-` wants `Num`), and if the operand's type is known and differs, raise naming the operator, the wanted type and the actual type.  Return the wanted type.

### Extension E: Run the Checker on Real Source Files

The *Type Systems* activity checked trees built by hand.  This extension connects the checker to your own lexer and parser, so it can read a program from a file.  Copy your AST, parser, and lexer files into `cs374-scopes`.  Then replace the AST section of `scope_lab.py` with `from ast_nodes import *`, so the checker sees your parser's node classes.  Finish Extension D first, because two of the twelve programs use `Assign` and unary minus.

Add this file driver to the bottom of `scope_lab.py`, adjusting the import names if your parser's differ:

<!-- run: id=cs374-tutorial-environments-extensions-5 viz=show -->
```python
if __name__ == "__main__":
    import sys
    from parser import parse, ParseError
    from lexer import LexError
    source = open(sys.argv[1]).read()
    try:
        check(parse(source))
    except (LangTypeError, ParseError, LexError) as err:
        print(err)
        sys.exit(1)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-environments-extensions-5) <!-- code-viz link -->

#### Carry the annotation from the source to the `Let` node

`let x: Num = 42;` must survive three stages: the lexer emits a `COLON` token, `parse_let_stmt` reads the colon and a type name, and the `Let` node holds the name.  If your lexer and parser already do all three, skip to the twelve programs and read `node.annotation` under whatever name your field has.

Add a `COLON` entry to `TOKEN_SPEC` (copy the `SEMICOLON` shape), add an `annotation` field to `Let` as the last field with `Optional[str] = None`, and change `parse_let_stmt` to peek for a `COLON`, consume it and the following `IDENT`, and pass the text by keyword.

> **You should see.** `Program(stmts=[Let(name='x', value=Num(value=42, line=1, col=14), line=1, col=1, annotation='Num')])`
>
> **If it fails.** `unexpected character ':'` means the `COLON` entry is missing.  `expected EQ, found COLON` means the parser does not consume the colon yet.  `unexpected keyword argument 'annotation'` means the field is missing.  `non-default argument 'annotation' follows default argument 'col'` means the field needs `= None`.

#### Run the twelve provided programs

Copy the [twelve programs]({{ site.baseurl }}/files/starters/typechecker/programs/) into `programs/` (keep your own tests in `mytests/`), then run the driver over all of them and save the log:

```bash
for f in programs/*.ml; do echo "== $f"; python3 scope_lab.py "$f"; done | tee runlog.txt
```

Seven programs pass silently; five print exactly one `Type error at line L, col C: ...` naming two types.  Each of the five breaks a different rule, so five identical messages means a branch is catching too much.

> **If it fails.** `06-shadowing.ml` reports an error on line 9: the inner `let x: Str` leaked into the outer scope.  `12-bad-shadow-escapes.ml` is silent: after the block, `x` must look up as `Num` again.  A `ParseError` or `LexError` means the annotation work above is incomplete.

### Extension F: Theory Questions

**Scope.**  Quote the line of your class that makes the language lexically scoped, and say what it would have to become for dynamic scope.  Re-predict the trace program's final output under dynamic scope and name the first diverging step, or say why it never diverges.

**Types.**  Place Python, C, Haskell and JavaScript on the static/dynamic x strong/weak quadrant with one sentence each.  Your checker is gradually typed in spirit; state one benefit and one risk of that middle ground.

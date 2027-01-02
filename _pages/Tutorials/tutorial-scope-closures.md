---
layout: textbook
permalink: /Tutorials/ScopeClosures
title: "CS374: Closures, a Worked Tutorial"
info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Define a closure as a pair of code and its defining environment, and explain why a language with first-class functions and static scope needs it"
    - "Trace environment diagrams for closure creation and invocation, identifying captured variable bindings and parent environment pointers"
    - "Add `lambda` to a small Scheme, using a scope chain for its parameters"
tags:
  - scope
  - closures
  - tutorial
---

# Tutorial: Closures, Worked (Part 2 of 2)

## Learning Goals

This is part 2 of the worked companion to the [Scope Chains and Closures activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scope-chains.md), covering closures, functions in the Scheme, and the two mechanisms for self-reference. The three front-matter objectives are its learning goals.

## How to Use This Tutorial

Work Parts III through V of the activity in class, then read the matched section here when a model feels thin.  The environment chain and blocks are in [Part 1: Scope Chains]({{ site.baseurl }}/Tutorials/ScopeChains).

---

# Part III: Closures, the Problem and the Mechanism

A language has **first-class functions** when a function is an ordinary value. It has static scope when a name refers to the variable declared where the function was written. A function can then escape its birth scope and carries that scope with it: code plus captured environment is a closure.

## 3.1 Key Concepts

| Term | Plain-English meaning | Why it matters |
|------|-----------------------|----------------|
| **Closure** | A function bundled with the environment where it was defined | Lets a function read variables after their scope ends |
| **First-class function** | A function treated as an ordinary value | Without this, closures never arise |
| **Defining environment** | The scope chain in effect when a function is created | What the closure captures, never the caller's environment |
| **Captured variable** | A variable from an enclosing scope that an inner function reads | The closure keeps it alive after its scope returns |
| **Capture by reference** | The closure holds a pointer to the binding, not a snapshot | Explains later changes and the loop-variable trap |
| **Lexical (static) scope** | Names resolve where the function was written | The rule Python, JavaScript and Scheme use |
| **Dynamic scope** | Names resolve in whoever called the function | The historical alternative |
| **Environment diagram** | Boxes for scopes, arrows for parent and capture | Makes every closure question answerable |
| **Loop-variable trap** | Closures made in a loop share one binding | The most common closure bug |
| **Factory function** | Each call creates a fresh scope and returns a closure | The standard fix for the trap |
| **Mutable cell / `nonlocal`** | How an inner function assigns into a captured binding | How closures hold changing state |

## 3.2 A Function Outlives Its Scope

A function defined inside another function keeps reading its birth environment after the enclosing function returns; a closure carries a live link, not a memory.

Run the `make_adder` cell. By the lifetime rules the local scope should die at `return`, yet `add5` still finds `n = 5`. A function value is a **closure**, a pair of `(code, defining_environment)`: Python captured the environment where `n` was bound, and it survives because the closure points to it. Lifetime follows reachability.

Calling a closure creates a fresh environment for the parameter whose parent is the closure's captured environment, not the caller's. That parent choice is static scoping enforced at runtime.

> **CTQ 5.2** After `add5 = make_adder(5)` and `add10 = make_adder(10)`, how many `make_adder` environments exist at once?  What does each captured pointer tell you about whether closures copy or reference?
>
> **CTQ 5.3** In the lambda calculus, `(λn. λx. x + n) 5` reduces by substitution.  Closures are an implementation strategy for what substitution specifies.  Why might an interpreter prefer environments over literal substitution for large bodies?

## 3.3 Closures Capture, Not Copy

A closure holds a live reference to a binding; any change after creation is visible through it. A security camera, not a photograph: a closure can also write through `nonlocal` or a mutable cell.

> **Watch out!**  A closure does not copy the value at creation; it captures a reference to the binding.  If the variable changes, the closure sees the new value.

Run the capture cell in the activity (CTQ 5.4).  Then:

> **CTQ 5.5** `make_counter` has two closures (`increment` and `reset`) sharing one captured environment.  Draw the diagram.  Which arrow makes them share state?

### Reading the Code

- The first block reassigns the captured variable after the closure is built, and the closure reports the new value: capture by reference.
- `get_x_snapshot(val=x)` evaluates `x` once at definition and stores it in `val`; it is not a closure over `x`.
- Two functions closing over one binding is how you get an object with two methods.

# Part IV: Functions in Our Scheme

Here is the Scheme from *From Calculator to Scheme* again: `symbols` became `Env`, `evaluate` takes the environment, and `lambda` makes a `Closure` that a call turns into a new scope.

Run the Scheme cell in the activity, then read the trace:

```text
evaluate(add3)     finds a Closure in the global scope: params (b), and env = the scope from (adder 3)
call_env           [ b: 4 ] -> [ a: 3 ] -> [ global ]
evaluate (+ a b)   + walks all the way out to global; a is one link out; b is right here    -> 7
```

The Team Language Project's `scheme.c` does the same.

# Part V: Two Ways to Get What the Calculus Lacks

In *Lambda Calculus II* you derived **Z** and **Y** and used **Z** to make a function call itself without a name in the term, with no capture and no mutation.

A closure is the opposite: it gets its power from holding a *binding*, and `set!` from writing to it. The two mechanisms are unrelated, yet both buy the same missing thing: the combinator gives self-reference without names, and the closure gives names that persist without a global.

When `Fun` runs, its own name is not in `env` yet, so a closure cannot capture it; the fix is to point the name at the closure afterward, called *tying the knot*. It is the mutation-based answer to what **Y** solves without mutation.

## Model 7: Choose Your Mechanism

> **CTQ 7.1** Scheme ships both mechanisms.  Write `factorial` twice, once with `define` and a self-reference, once with **Z** and a generator.  Which would you hand a first-year student, and which would you rather implement?
>
> **CTQ 7.2** Tying the knot creates a cycle: an environment holds a closure whose captured environment is that same environment.  **Z** creates no cycle.  What does that difference cost a garbage collector?
>
> **CTQ 7.3** A memoized function keeps a cache in a captured binding, so it mutates on every miss.  Could you memoize a **Z**-built function without mutation?  If not, what would have to change?

---

# Self-Paced Extensions: Closures

Nothing in class assumes these; each is a model you run on your own.

# Extension: Closures in an AST Interpreter (self-paced)

## 7.  Theory: One Field, One Line

Part III used Python to show you *its* closures.  Now you build your own.  It takes very little: a closure is a three-field record, and the entire static-versus-dynamic decision is one word in one line.

When the evaluator meets a function expression, it does **not** evaluate the body.  It packages three things and returns them:

```
Closure(param, body, env)
```

The `param` and `body` come straight off the abstract syntax tree (AST).  The third field, `env`, is the environment at the moment the function was created.  This is the function's lexical environment: the scope chain in force where the function appears in the source.  The record exists to capture that environment.

When the evaluator later meets a call, it evaluates the function, evaluates the argument, and then evaluates the body in

```
closure.env.extend(closure.param, argument)
```

Read that line carefully, because the session turns on it.  The body runs in a child of the closure's captured environment, not a child of the environment where the call sits.  Change `closure.env` to the caller's `env` on that one line and you have written a dynamically scoped language.  Nothing else has to change.

## Examples: Which Environment Wins, by Hand

Take this program and work out both answers before running anything:

```
let x = 10 in
let f = fun y -> x + y in
let x = 99 in
  f(1)
```

Fill in the table.  The only question that matters is which `x` the body of `f` sees.

| Rule | Which `x` does `f`'s body find | Result |
|------|-------------------------------|--------|
| Lexical: body runs in a child of `closure.env` | the `x` in scope where `fun` was written | ? |
| Dynamic: body runs in a child of the caller's `env` | the `x` in scope where `f(1)` was written | ? |

Now say which line of code you would change to move from one row to the other.  There is exactly one.

## Model 6: Build the Closure, Then Flip the Switch

This is a complete evaluator for a language with first-class functions.  The `LEXICAL` flag at the top selects which environment a call body runs in, and the *same* program runs under both settings.

<!-- run: id=cs374-liascript-scope-chains-14 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:  value: float
@dataclass
class Var:  name: str
@dataclass
class Add:  left: Any; right: Any
@dataclass
class Fun:  param: str; body: Any
@dataclass
class Call: fn: Any; arg: Any
@dataclass
class Let:  name: str; val: Any; body: Any

class Env:
    def __init__(self, bindings=None, parent=None):
        self.bindings = bindings or {}
        self.parent = parent
    def lookup(self, name):
        env = self
        while env is not None:
            if name in env.bindings:
                return env.bindings[name]
            env = env.parent
        raise NameError(f"undefined: {name!r}")
    def extend(self, name, value):
        return Env({name: value}, self)

@dataclass
class Closure:
    param: str
    body:  Any
    env:   Any          # <-- THE capture. Everything else is bookkeeping.

def interp(e, env, lexical):
    if isinstance(e, Num): return e.value
    if isinstance(e, Var): return env.lookup(e.name)
    if isinstance(e, Add): return interp(e.left, env, lexical) + interp(e.right, env, lexical)

    if isinstance(e, Fun):
        return Closure(e.param, e.body, env)        # capture the DEFINING env

    if isinstance(e, Let):
        v = interp(e.val, env, lexical)
        return interp(e.body, env.extend(e.name, v), lexical)

    if isinstance(e, Call):
        fn  = interp(e.fn,  env, lexical)
        arg = interp(e.arg, env, lexical)
        if not isinstance(fn, Closure):
            raise TypeError(f"not a function: {fn!r}")
        # ------------------------------------------------------------------
        # THE ONE LINE. fn.env is lexical scope; env is dynamic scope.
        base = fn.env if lexical else env
        # ------------------------------------------------------------------
        return interp(fn.body, base.extend(fn.param, arg), lexical)

    raise ValueError(f"unknown node: {type(e).__name__}")

#   let x = 10 in let f = fun y -> x + y in let x = 99 in f(1)
program = Let("x", Num(10),
          Let("f", Fun("y", Add(Var("x"), Var("y"))),
          Let("x", Num(99),
          Call(Var("f"), Num(1)))))

print("=== The same program, the same evaluator, one line different ===")
for lexical in (True, False):
    label = "lexical (fn.env)" if lexical else "dynamic (env)"
    print(f"  {label:20} -> {interp(program, Env(), lexical)}")

print("\n  11 means the body found the x that was in scope where 'fun' was")
print("     written. 100 means it found the x in scope at the call.")

# A second program, to show this is not a fluke of that one shape.
#   let n = 1 in
#   let bump = fun k -> n + k in
#   let n = 500 in bump(bump(0))
program2 = Let("n", Num(1),
           Let("bump", Fun("k", Add(Var("n"), Var("k"))),
           Let("n", Num(500),
           Call(Var("bump"), Call(Var("bump"), Num(0))))))

print("\n=== Nested calls, same switch ===")
for lexical in (True, False):
    label = "lexical" if lexical else "dynamic"
    print(f"  {label:20} -> {interp(program2, Env(), lexical)}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-14) <!-- code-viz link -->

### Reading the Code

- The `Fun` branch is three words long and never touches the body.  A function value is *not* a running thing.  It is a suspended thing plus the environment it was suspended in.
- `Closure.env` is the single field that implements static scope.  The evaluator fills it in at `Fun`, reads it at `Call`, and never modifies it.
- `base = fn.env if lexical else env` is the entire scoping discipline of the language, on one line.  Every hard question about scope reduces to which of those two names you write there.
- `extend` returns a *new* `Env` rather than mutating.  That is what lets two calls to the same closure run without seeing each other's arguments, and it is why recursion works at all.
- `Call` evaluates `fn` and `arg` in the *current* `env` under both settings.  Only the body's environment changes.  Getting that wrong gives a language where even the argument expression resolves strangely.

> **Watch out!**  It is tempting to store the *values* of the free variables in the closure instead of the environment: capture `x = 10` rather than a pointer to the frame holding `x`.  That works until something reassigns `x`.  Then your closure reads a stale copy while Python's would see the update.  Part 1's Model 5 already showed the difference; this is where you either preserve it or lose it.

Remember two things from this part.  `Fun` captures the defining environment and evaluates nothing.  `Call` extends that captured environment, and swapping it for the caller's environment turns lexical scope into dynamic scope.

### Critical Thinking Questions

> **CTQ 6.1** Run the model and record all four numbers.  For the first program, which result is 11 and which is 100?  Explain each in one sentence using the words "defining" and "calling."

> **CTQ 6.2** `Closure` holds `env`, but `Env.extend` never copies bindings.  If some later statement reassigns `x` in the captured frame, does the closure see the new value or the old one?  Which of the two capture strategies from Part 1's Model 5 does that make this?

> **CTQ 6.3** Recursion is not implemented anywhere in this evaluator, yet `bump(bump(0))` works.  What would you have to add for a function to call *itself* by name, and why is that harder than it looks?  (Hint: at the moment `Fun` runs, is the function's own name in `env` yet?)

> **CTQ 6.4** Write down what your team's language does, and put it in `SEMANTICS.md` as one sentence naming the environment a call body runs in.

### Try It Yourself

Add recursion, which is the one thing the model above cannot do.

<!-- run: id=cs374-liascript-scope-chains-15 viz=env -->
```python
from dataclasses import dataclass
from typing import Any

@dataclass
class Num:  value: float
@dataclass
class Var:  name: str
@dataclass
class Add:  left: Any; right: Any
@dataclass
class Mul:  left: Any; right: Any
@dataclass
class If0:  test: Any; then_e: Any; else_e: Any
@dataclass
class Fun:  param: str; body: Any
@dataclass
class Call: fn: Any; arg: Any
@dataclass
class Let:  name: str; val: Any; body: Any

class Env:
    def __init__(self, bindings=None, parent=None):
        self.bindings = bindings or {}
        self.parent = parent
    def lookup(self, name):
        env = self
        while env is not None:
            if name in env.bindings: return env.bindings[name]
            env = env.parent
        raise NameError(f"undefined: {name!r}")
    def extend(self, name, value):
        return Env({name: value}, self)

@dataclass
class Closure:
    param: str; body: Any; env: Any

def interp(e, env):
    if isinstance(e, Num): return e.value
    if isinstance(e, Var): return env.lookup(e.name)
    if isinstance(e, Add): return interp(e.left, env) + interp(e.right, env)
    if isinstance(e, Mul): return interp(e.left, env) * interp(e.right, env)
    if isinstance(e, If0):
        return interp(e.then_e, env) if interp(e.test, env) == 0 else interp(e.else_e, env)
    if isinstance(e, Fun):  return Closure(e.param, e.body, env)
    if isinstance(e, Let):
        v = interp(e.val, env)
        return interp(e.body, env.extend(e.name, v))
    if isinstance(e, Call):
        fn, arg = interp(e.fn, env), interp(e.arg, env)
        return interp(fn.body, fn.env.extend(fn.param, arg))
    raise ValueError(type(e).__name__)

#   let fact = fun n -> if0 n then 1 else n * fact(n - 1) in fact(5)
fact_body = If0(Var("n"),
                Num(1),
                Mul(Var("n"), Call(Var("fact"), Add(Var("n"), Num(-1)))))
program = Let("fact", Fun("n", fact_body), Call(Var("fact"), Num(5)))

try:
    print(f"  fact(5) = {interp(program, Env())}")
except NameError as err:
    print(f"  fact(5) -> NameError: {err}")
    print("  The closure captured env BEFORE 'fact' was bound into it,")
    print("  so the body cannot see its own name.")

# TODO 1: fix it. The trick has a name: tie the knot. After building the
#         Closure for fact, reach into the closure's captured environment
#         and define "fact" to point at the closure itself.
#         Two lines, and fact(5) prints 120.
#
# TODO 2: having done that, draw the environment. It now contains a
#         pointer to a closure whose env is that same environment. What
#         is that structure called, and what does it mean for the garbage
#         collector?
#
# TODO 3: most real languages give recursion its own form (letrec, or a
#         'def' statement) rather than making the programmer tie the knot.
#         Which does your language do, and why?
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-15) <!-- code-viz link -->

Expected output as written: a `NameError` naming `fact`, with the explanation.  Once TODO 1 is in, `fact(5) = 120`.  Those two lines are why `letrec` exists at all.

---

---

# Extension: The Loop-Variable Trap (self-paced)

> Nothing in class assumes it.  You met the trap in Part III of *Binding and Scope*; this extension draws it as boxes.

The loop-variable trap is one of the most common beginner bugs in Python and JavaScript alike.  It happens when every closure created in a loop captures the same variable binding instead of its own private copy.  One analogy: every worker on a factory floor shares one whiteboard for the current job number.  By the time any worker reads the board, the number has moved on to the last job.  The analogy stops at the sharing, because the fix in code is to give each closure its own board, which a factory cannot do by rewriting one line.

> **Watch out!**  When you write `[lambda: i for i in range(3)]`, all three lambdas capture *one* variable `i`, the same loop variable.  By the time any of them is called, the loop has finished and `i` is `2`.  This is not a bug in Python.  It is the correct behavior of reference capture.  The two fixes shown (default argument and factory function) both work by creating a separate binding per iteration.

## 13.  The Famous Python Bug

<!-- run: id=cs374-liascript-scope-chains-16 viz=env -->
```python
# The loop-variable trap, every Python programmer falls into this once
fns = [lambda: i for i in range(3)]
print("Results:", [f() for f in fns])     # [2, 2, 2], not [0, 1, 2]!

# Why? All three lambdas captured the SAME binding of 'i'.
# By the time they're called, i == 2.
print("i after loop:", end=" ")
try:
    print(i)  # i still exists after the loop! (Python scoping quirk)
except NameError:
    print("not available")

# Fix 1: default argument captures VALUE at definition time
fns_fixed1 = [lambda i=i: i for i in range(3)]
print("Fix 1 (default arg):", [f() for f in fns_fixed1])   # [0, 1, 2]

# Fix 2: factory function creates a new scope per iteration
def make_fn(i):
    return lambda: i

fns_fixed2 = [make_fn(i) for i in range(3)]
print("Fix 2 (factory):", [f() for f in fns_fixed2])   # [0, 1, 2]

# The lesson: each iteration needs its OWN binding, not a shared one
# JavaScript's 'let' fixed this at the ecosystem scale (was 'var' before)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-16) <!-- code-viz link -->

> **CTQ 10.1** All three lambdas captured the same `i` binding.  After the loop, what is `i`?  Why do all three lambdas return 2?

> **CTQ 10.2** Fix 1 uses `lambda i=i: i`.  Python evaluates the outer `i` (the default argument value) at *definition time*, which captures the current value.  Why does this work, while the capture in the original version does not?

> **CTQ 10.3** Fix 2 uses a factory function `make_fn(i)` that creates a new scope.  Draw the environment diagram showing why each returned lambda has a *different* captured environment.

> **CTQ 10.4** JavaScript's historic `var` scoping caused the same bug; `let` was introduced to fix it.  How does `let` create "per-iteration" scope?  Why can't `var` do this?

---

The code above showed the trap and two fixes.  The notes below explain the code, the Try It Yourself asks you to predict five variants, and Model 10 then draws the trap as boxes.  The broken and fixed versions differ by exactly one thing (how many environment boxes exist), and the box diagram makes the bug visible at a glance.

### Reading the Code

- `[lambda: i for i in range(3)]` builds three functions that all close over the *same* `i`.  That is capture-by-reference, the behavior Part 1's Model 5 demonstrated, rather than a bug in Python.
- The two fixes attack different halves.  The default argument stops closing over `i` at all, so there is nothing to share.  The factory function makes a new binding per iteration, so there are three `i`s to close over instead of one.
- JavaScript's `var` had this exact shape, and `let` changed it by giving loop bodies per-iteration bindings.  You made the same decision in the Model 6 Try It Yourself in Part 1; JavaScript made it at ecosystem scale.

### Try It Yourself

Predict, then check, which of these five loops has the trap.

<!-- run: id=cs374-liascript-scope-chains-17 viz=env -->
```python
def factory(v):
    return lambda: v

print("=== Five loops. Which give [0, 1, 2]? ===")

a = [lambda: i for i in range(3)]
b = [lambda i=i: i for i in range(3)]
c = [factory(i) for i in range(3)]
d = []
for i in range(3):
    d.append(lambda: i)
e = []
for i in range(3):
    e.append(factory(i))

# TODO: predict all five BEFORE running. Write your predictions down.
for name, fns in [("a  comprehension, bare lambda", a),
                  ("b  comprehension, default arg", b),
                  ("c  comprehension, factory    ", c),
                  ("d  for-loop, bare lambda     ", d),
                  ("e  for-loop, factory         ", e)]:
    print(f"  {name} -> {[f() for f in fns]}")

print("\nTwo of these share one binding and three do not.")
print("For each, say WHERE the per-iteration binding comes from,")
print("or why there isn't one.")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-17) <!-- code-viz link -->

Expected output: `a` and `d` give `[2, 2, 2]`; `b`, `c`, and `e` give `[0, 1, 2]`.  If you predicted the comprehension and the for-loop would differ, note that they do not.  The comprehension's scope is not what saves you.

## Model 10: The Loop Trap, Drawn as Boxes

**Broken:** `fns = [lambda: i for i in range(3)]` runs in a single scope, with one box holding `i` and every lambda's arrow pointing at it:

```
        +----------------------------+
        | comprehension scope        |
        |   i = 2   (final value)    |
        +----------------------------+
             ^         ^         ^
             |         |         |
           lam0      lam1      lam2
   three closures, ONE shared box: all see i = 2 at call time
```

**Fixed (factory):** `fns = [make_fn(i) for i in range(3)]`.  Each *call* to `make_fn` creates a fresh box, and each lambda captures its own:

```
   +-----------+   +-----------+   +-----------+
   | E0: i = 0 |   | E1: i = 1 |   | E2: i = 2 |
   +-----------+   +-----------+   +-----------+
        ^               ^               ^
        |               |               |
      lam0            lam1            lam2
   three closures, three boxes: one binding per closure
```

The broken version's timeline shows the timing bug: capture is by reference, and the calls happen after the last write.

| Loop step | Shared box's `i` | Closures created so far | What each would return *if called now* |
|-----------|------------------|-------------------------|----------------------------------------|
| iteration 0 | 0 | lam0 | lam0 -> 0 |
| iteration 1 | 1 | lam0, lam1 | both -> 1 |
| iteration 2 | 2 | lam0, lam1, lam2 | all -> 2 |
| after the loop (calls happen here) | 2 | all three | **all -> 2** |

<!-- run: id=cs374-liascript-scope-chains-18 viz=env -->
```python
# Evidence for the diagrams: inspect the closure cells directly
broken = [lambda: i for i in range(3)]
print("broken results:", [f() for f in broken])
print("one shared box?",
      broken[0].__closure__[0] is broken[1].__closure__[0] is broken[2].__closure__[0])

def make_fn(i):
    return lambda: i

fixed = [make_fn(i) for i in range(3)]
print("\nfixed results:", [f() for f in fixed])
print("distinct boxes?",
      fixed[0].__closure__[0] is not fixed[1].__closure__[0])
print("each box's contents:", [f.__closure__[0].cell_contents for f in fixed])

# Fix 1 (default argument) is different again: no closure at all
fix1 = [lambda i=i: i for i in range(3)]
print("\nfix1 results:", [f() for f in fix1])
print("fix1 closures:", [f.__closure__ for f in fix1])   # [None, None, None]
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-18) <!-- code-viz link -->

`fns = [lambda: i for i in range(3)]` yields functions that all return 2, and `fns[0].__closure__[0] is fns[1].__closure__[0]` prints `True`.  Together these show:

a) The lambdas were compiled to the same code object, which forces one result
b) All three closures captured the very same binding (cell) for `i`, whose final value is 2
c) Python evaluates lambda bodies eagerly at definition time
d) The list comprehension copied the last lambda three times

<details markdown="1">
<summary>Answer</summary>

**b)** All three closures captured the very same binding (cell) for `i`, whose final value is 2.

The `is` comparison prints `True`: the three lambdas close over one shared cell holding the loop variable's final value, 2.
</details>

Closures made in one scope share one binding and see its final value; a factory call makes a fresh scope, so each closure gets its own.

**Critical Thinking Questions (CTQs)**

> **CTQ 10.5** Which single line of the cell's output is direct evidence for the "three arrows, one box" picture?  Which line is evidence for "three boxes"?

> **CTQ 10.6** In the fixed diagram, what act creates each new box: the `lambda` *definition*, or the *call* to `make_fn`?  Justify your answer with the environment-creation rule from Part III (a call builds a new environment).

> **CTQ 10.7** Fix 1's lambdas report `__closure__ = None`; they are not closures at all.  Where does each one's `i` live instead, and why does that location make capture unnecessary?

---

Two closures created by separate calls to `make_adder(5)` and `make_adder(3)` return different results for the same input because:

a) The function body's code differs between them
b) Each closure captured a different defining environment in which `n` is bound to a different value
c) Python caches the most recent return value
d) Closures copy the global environment at call time

<details markdown="1">
<summary>Answer</summary>

**b)** Each closure captured a different defining environment in which `n` is bound to a different value.

Each call to `make_adder` builds a new environment for `n`; the returned closure keeps that environment, so `make_adder(5)` and `make_adder(3)` close over different bindings.
</details>

---

# Extension: Closures vs. Objects (self-paced)

> Nothing in class assumes it.  Read it before your team decides whether its language gets objects, closures, or both.

Objects and closures both bundle state with behavior; this model builds a counter both ways.

> **Watch out!** Closures are not limited to functional languages: Python, JavaScript, Ruby, and Java all have them.

## 14.  Closures and Objects Are Two Views of One Idea

As the saying goes, "Closures are a poor man's objects; objects are a poor man's closures." They are dual.

<!-- run: id=cs374-liascript-scope-chains-19 viz=env -->
```python
# Objects approach: counter using a class
class Counter:
    def __init__(self, start=0):
        self._count = start
    def increment(self):
        self._count += 1
        return self._count
    def reset(self):
        self._count = 0
    def value(self):
        return self._count

# Closures approach: counter using closures (no class!)
def make_counter(start=0):
    count = [start]   # mutable cell
    return {
        'increment': lambda: (count.__setitem__(0, count[0] + 1), count[0])[1],
        'reset':     lambda: count.__setitem__(0, 0),
        'value':     lambda: count[0],
    }

obj_counter = Counter(0)
clo_counter = make_counter(0)

obj_counter.increment(); obj_counter.increment()
print(f"Object counter: {obj_counter.value()}")

clo_counter['increment'](); clo_counter['increment']()
print(f"Closure counter: {clo_counter['value']()}")

# Both share mutable state via different mechanisms:
# Object: self._count (field in object's dictionary)
# Closure: count (binding in captured environment)
# They are structurally dual.
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-19) <!-- code-viz link -->

> **CTQ 11.1** In the closure-based counter, `count` is a shared mutable cell.  In the object-based counter, `self._count` is a field.  What is the structural difference?  What is the conceptual difference?

> **CTQ 11.2** The closure counter uses a list `[start]` to work around Python's scoping rules for `nonlocal`.  Rewrite it using `nonlocal count` (Python 3) instead of a list.  Why is `nonlocal` cleaner?

> **CTQ 11.3** Languages like OCaml and Haskell have closures but no classes.  Java before version 8 had classes but no lambdas; its nearest thing to a closure was an anonymous inner class, an object that could capture only `final` local variables.  From what you now know about the implementation of each, argue: which is more fundamental?

---

## Extension Exercises

1.  *Instrumented environment.*  Add a `lookup_count` counter to `Environment` that accumulates across the chain and resets at each top-level `execute` call; print it after Part 1's Model 9 trace program.  Then make `lookup` cache the most recent successful lookup per name, and benchmark (`time.perf_counter`) the speedup on a tight loop that reads the same variable 10,000 times.

2.  *Trap tour (15 min).*  Reproduce the loop-variable trap in your language (or Python), apply both fixes, and explain each fix's mechanism with environment diagrams.

3.  *Scope flip experiment (20 min).*  Apply the one-line change from Model 6 (`base = fn.env` becomes `base = env`) to make your interpreter dynamically scoped.  Rerun the `show`/`demo` program from Model 2 of the *Binding and Scope* activity in your language.  Report the output difference and explain with a diagram which environment chain the dynamically scoped version follows.

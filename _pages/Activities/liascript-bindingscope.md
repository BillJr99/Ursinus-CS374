<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-bindingscope.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Binding and Scope

A program is full of names: `x`, `count`, `add`, `config`.  The language decides what each name means and where that meaning is visible.  A **binding** attaches a name to a meaning.  A **scope** is the region of the program where that binding applies - like the rooms at a party: you can speak to people in your own room or in any outer room you walked through, but not to people in a room you never entered.  The rooms are fixed by the text, not by where you wander.  Once you know these rules, you can predict what a name means by reading the code.

## Learning Goals

By the end of this activity, you will be able to:

- Classify a name's binding time (language design time, compile time, load time, or run time) and justify the classification for examples in Python and Java
- Distinguish static (lexical) scope from dynamic scope by tracing name resolution under each rule for a program with nested function calls
- Define binding, declaration, use, shadowing, and lifetime, and apply each term correctly to code examples
- Explain the difference between where a name is visible and how long its value lives
- Specify the scoping and binding rules for a new language design, and defend the chosen rules in terms of predictability, flexibility, and implementation complexity

Your Scheme from *From Calculator to Scheme* stores every name in one flat dictionary.  That breaks as soon as two parts of a program use the same name for different things.  Today you build the vocabulary to say exactly what should happen.  *Scope Chains and Closures* then builds the machine.

> **Before You Begin:** This activity assumes you can:
> - Write and call Python functions, including nested (inner) functions
> - Explain what a variable assignment does in Python
> - Read and write basic Python dictionaries and classes
> - Describe what a compiler or interpreter does when it meets a name in source code

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Think each model through on your own first, then talk it over with your group.

---

## How Today Runs

| Segment | What your team does |
|---------|---------------------|
| Roles and the flat-dictionary problem | Rotate roles; the Manager states, in one sentence, what goes wrong when a block reuses an outer variable's name in the Scheme from last time |
| Part I: Binding | Fill the Model 1 table, run its first cell, and answer CTQs 1-4 |
| Part II: Scope | Run both resolvers in Model 2, answer CTQs 5-8, and commit to a prediction for Probe 1 of the Mystery Scoping Language before running it |
| Part III: Lifetime, and Your Language | Run `make_adder` and the loop-variable trap, and answer CTQs 23-25 |

If the period runs short, the Try It Yourself blocks (other than Probe 1) move to homework.

---

# Part I: Binding

## 1.  When Does a Name Get Its Meaning?

The central question about a binding is when it happens - its **binding time**.  The classical binding times, from earliest to latest: language design time (`+` means addition), compile time (a static type), load time (a global's address), and run time (a variable's current value).  Earlier binding buys efficiency and checkability.  Later binding buys flexibility.  A language is, in large part, a schedule of binding times.

A **declaration** creates a binding: `let x = 5;` binds `x`.  Every later mention is a **use**, and the language must resolve each use to some binding.  When the same name is declared in nested regions, the inner declaration **shadows** the outer one: both bindings exist, but the inner one wins inside its own region.

## Model 1: Binding Time Sort

| Fact | Bound when? |
|------|-------------|
| The meaning of the `*` symbol in your language | ? |
| The type of `count` in Java's `int count;` | ? |
| The type of `count` in Python after `count = 3` | ? |
| The value of `count` during a loop | ? |

Run this cell to watch Python bind types at run time:

<!-- run: id=cs374-liascript-bindingscope-1 viz=env -->
```python
# Python binds types at runtime, not compile time
x = 42
print(f"x = {x!r}, type = {type(x).__name__}")

x = "now a string"   # rebind: Python allows type change
print(f"x = {x!r}, type = {type(x).__name__}")

x = [1, 2, 3]        # rebind again
print(f"x = {x!r}, type = {type(x).__name__}")

# Compare: in Java, `int x = 42; x = "hello";` is a COMPILE ERROR
# In Python, the name 'x' is bound to a NEW object each time
# The object's type is fixed; the binding is flexible

# id() shows the object's identity (address in CPython)
a = 100
b = a
print(f"\na is b? {a is b}  (same object: {id(a) == id(b)})")
a = 200   # rebind a to a new object; b still points to 100
print(f"After a = 200: a={a}, b={b}  (b unchanged)")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-1) <!-- code-viz link -->

### Reading the Code

- Each assignment to `x` points the name at a new object.  That is why `type(x)` changes while no integer ever turns into a string.
- `a is b` tests identity, not equality.  After `a = 200`, `a` points to a new object; `b` still points to the old one.

### Try It Yourself

Find the binding time of each fact below by experiment.

<!-- run: id=cs374-liascript-bindingscope-2 viz=env -->
```python
# For each probe: predict FIRST, in writing, then run.

print("=== 1. When is the meaning of '*' decided? ===")
print(f"  3 * 4       = {3 * 4}")
print(f"  'ab' * 3    = {'ab' * 3!r}")
print(f"  [1, 2] * 2  = {[1, 2] * 2}")
# TODO: '*' clearly does different things. Was that decided when Python was
#       designed, when this file was compiled, or when the line ran?
#       Add a probe that distinguishes your answer from the alternatives.

print("\n=== 2. When is a function's default argument bound? ===")
def append_to(item, target=[]):        # the classic
    target.append(item)
    return target

print(f"  append_to(1) -> {append_to(1)}")
print(f"  append_to(2) -> {append_to(2)}")
# TODO: explain the second line. At what moment was the empty list created,
#       and how many times? Name the binding time.

print("\n=== 3. When is a global's value bound? ===")
LIMIT = 10
def show_limit():
    print(f"  inside show_limit, LIMIT = {LIMIT}")
show_limit()
LIMIT = 99
show_limit()
# TODO: the function body never changed. Which binding time does this
#       demonstrate, and how would a compiled language differ?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-2) <!-- code-viz link -->

Expected output: probe 2 prints `[1]` and then `[1, 2]`, not `[1]` twice.  That surprise is a binding-time fact.  Naming it correctly is the exercise.

> **Watch out!**  A common mistake is to say "Python is dynamically typed, so Python has no binding times."  Every language has binding times.  Python moves the type binding from compile time to run time, and that is the only difference.  An object's type is fixed once the object exists.  When you run `x = 42` and then `x = "hello"`, Python does not turn the number `42` into a string.  It rebinds the name `x` to a different object.

### Critical Thinking Questions

1.  Complete the binding time table above.  Justify each answer in a clause.
2.  Java binds the type of `count` earlier than Python does.  Restate the static-versus-dynamic-typing debate as a binding-time decision: what does each choice buy, and what does it cost?
3.  Your project language must decide: may a variable hold a number and later a string?  State your team's provisional answer in binding-time terms.
4.  When Python executes `a = 200`, does it change the object that `100` refers to, or does it change what the name `a` refers to?  What does this imply about Python's mutation model?

---

# Part II: Scope

## 2.  Where Does a Binding Reach?

A scope rule says which binding a use of a name reaches.  Two rules matter.

**Static (lexical) scope** resolves names by the program's text.  A use of `x` refers to the declaration in the innermost region that textually encloses the use.  You can do this by reading the code, without running it.  That is why it is called static, and almost every modern language uses it.

**Dynamic scope** resolves names by the call history.  A use of `x` refers to the most recent declaration of `x` in the chain of active calls.  The behavior is sometimes convenient and often surprising, because a function's meaning depends on who called it.

The two rules disagree only about **free variables** - names a function uses but does not declare.  In the program below, `x` is free in `show`:

```
let x = 10;
function show() { print x; }
function demo() { let x = 99; show(); }
demo();
```

Static scope prints 10 (the `x` textually enclosing `show`).  Dynamic scope prints 99 (the `x` most recently on the call stack).

The interesting differences today are not static versus dynamic - almost every language you will use is statically scoped - but about **what counts as a scope**:

| Language | What creates a scope | The signature surprise |
|---|---|---|
| **Python** | Functions, classes, modules, comprehensions.  **Not** `if`, `for`, or `while` | A name assigned *anywhere* in a function is local *everywhere* in it, including lines above the assignment |
| **C** | Every `{ ... }` block, plus a file-wide scope | A `for` loop's index can shadow an outer variable of the same name silently |
| **Java** | Every block, but shadowing a local with a local is a **compile error** | A field and a local may share a name; `this.x` versus `x` decides which one you meant |
| **JavaScript** | `let`/`const` are block-scoped; `var` is **function**-scoped and hoisted | A `var` is readable before its declaration line, as `undefined`; `let` throws instead |
| **Scheme** | `let`, `let*`, `letrec`, and lambda bodies | `let` binds all names *simultaneously*; a right-hand side cannot see its siblings |
| **Your language** | You decide, this term | Whatever you choose, write it down before you implement it |

---

## Model 2: Be Both Resolvers

Python is statically scoped.  Verify it:

<!-- run: id=cs374-liascript-bindingscope-3 viz=env -->
```python
# Static scope in action: Python resolves print(x) inside show() textually.

x = 10

def show():
    print("show sees x =", x)       # resolves to the GLOBAL x: textual nesting

def demo():
    x = 99                          # a NEW binding, shadowing locally
    show()                          # does NOT affect what show sees

demo()
print("after demo, global x =", x)

# Shadowing in nested regions:
def outer():
    y = "outer"
    def inner():
        y = "inner"                 # shadows outer's y inside inner only
        return y
    return inner(), y

print(outer())                      # ('inner', 'outer')
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-3) <!-- code-viz link -->

> **Watch out!**  Students often confuse shadowing with assignment.  When `demo()` writes `x = 99`, it does not change the global `x`.  It creates a new local binding that happens to share the same name.  The global `x` still equals `10` after `demo()` returns.  Shadowing creates a second binding in an inner region.  Assignment updates an existing binding.

The lookup trace under static scope for the `demo()` -> `show()` call:

1. `demo()` creates a local frame; `x = 99` binds `x` in that frame only.
2. `show()` creates its own local frame with no `x`.
3. `show` uses `x`: Python walks textual regions - `show`'s locals (no `x`), then module scope (`x = 10`).  Found.
4. Python never looks at `demo`'s frame because `demo` does not textually enclose `show`.

Now simulate dynamic scope:

<!-- run: id=cs374-liascript-bindingscope-4 viz=env -->
```python
# Dynamic scope simulation using a stack
scope_stack = [{"x": 10}]   # global frame

def lookup_dynamic(name):
    # Walk the stack from top (most recent) to bottom (oldest)
    for frame in reversed(scope_stack):
        if name in frame:
            return frame[name]
    raise NameError(f"undefined: {name!r}")

def show_dynamic():
    print("show (dynamic) sees x =", lookup_dynamic("x"))

def demo_dynamic():
    scope_stack.append({"x": 99})   # push new frame
    show_dynamic()
    scope_stack.pop()               # pop frame

demo_dynamic()          # dynamic: show sees 99 (most recent x on stack)
show_dynamic()          # static simulation: show sees 10 (global)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-4) <!-- code-viz link -->

### Reading the Code

- `lookup_dynamic` walks the stack with `reversed(...)`, newest frame first.  That single line is dynamic scope.
- Compare it with Python above: Python walked the textual regions; this code walks the call history.  Same program, same names, different answer.
- Forgetting `pop()` is the classic dynamic-scope bug: the binding leaks into every function called afterwards.

### Try It Yourself: The Mystery Scoping Language

Below is an interpreter for a tiny language.  Its scoping rule is hidden inside `RULE`.  Do not try to reason it out from the source.  Deduce it by experiment.

Write a program in the mini-language whose output differs depending on the rule.  Run it, and use the answer to identify `RULE`.  Then predict what your own interpreter's `Environment` will do with the same program.

<!-- run: id=cs374-liascript-bindingscope-5 viz=env -->
```python
from dataclasses import dataclass
from typing import Any
import hashlib

# --- The mystery: one of "lexical" or "dynamic". No peeking. ----------------
RULE = hashlib.sha256(b"cs374").hexdigest()[0]
RULE = "lexical" if int(RULE, 16) % 2 == 0 else "dynamic"

@dataclass
class Num:  value: float
@dataclass
class Var:  name: str
@dataclass
class Add:  left: Any; right: Any
@dataclass
class Fun:  param: str; body: Any        # a one-argument function
@dataclass
class Call: fn: Any; arg: Any
@dataclass
class Let:  name: str; val: Any; body: Any

class Closure:
    def __init__(self, param, body, env):
        self.param, self.body, self.env = param, body, env

def interp(e, env, stack):
    if isinstance(e, Num):  return e.value
    if isinstance(e, Var):
        if RULE == "lexical":
            scope = env
        else:
            scope = {}                       # newest frame wins
            for frame in stack:
                scope.update(frame)
        if e.name not in scope:
            raise NameError(f"undefined: {e.name}")
        return scope[e.name]
    if isinstance(e, Add):
        return interp(e.left, env, stack) + interp(e.right, env, stack)
    if isinstance(e, Fun):
        return Closure(e.param, e.body, dict(env))
    if isinstance(e, Let):
        v = interp(e.val, env, stack)
        return interp(e.body, {**env, e.name: v}, stack + [{e.name: v}])
    if isinstance(e, Call):
        f = interp(e.fn, env, stack)
        a = interp(e.arg, env, stack)
        return interp(f.body, {**f.env, f.param: a}, stack + [{f.param: a}])
    raise ValueError(e)

def run(program, label):
    try:
        print(f"  {label:44} -> {interp(program, {}, [{}])}")
    except NameError as err:
        print(f"  {label:44} -> NameError: {err}")

# --- Probe 1: the classic. Does f see the x where it was DEFINED, or the
# --- x that happens to be in scope where it was CALLED?
#   let x = 10 in
#   let f = fun _ -> x in
#   let x = 99 in f(0)
probe1 = Let("x", Num(10),
         Let("f", Fun("_", Var("x")),
         Let("x", Num(99),
         Call(Var("f"), Num(0)))))
run(probe1, "let x=10; f=fun _ -> x; let x=99; f(0)")

# TODO 1: before running, predict BOTH answers. Which number means lexical?
#         Which means dynamic? Write it down, then run.

# TODO 2: write a SECOND probe that distinguishes the two rules a different
#         way, so you are not trusting a single experiment.

# TODO 3: state the rule you deduced, and say what your own interpreter's
#         Environment (with its parent chain) would print for probe1.

print(f"\n  ...and the answer, once you have committed: RULE = {RULE!r}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-5) <!-- code-viz link -->

Expected output: one number for probe 1, then the rule revealed.  The exercise is worthless if you read the last line first.  Cover it, predict, and only then run.

---

Under static scoping, the binding that a variable use refers to can be determined:

[( )] Only by running the program and inspecting the call stack
[(X)] By reading the program text and finding the innermost enclosing declaration
[( )] By checking which function was called most recently
[( )] By the order of declarations in the global region only

A function `f` uses a variable `config` that it does not declare.  Under **dynamic** scope, `config` resolves to:

[( )] The global `config` from when `f` was defined
[(X)] The most recent `config` on the call stack when `f` executes
[( )] An error, undefined variables are always errors
[( )] The `config` in `f`'s textual enclosing scope

### Critical Thinking Questions

5.  Trace the program under each rule.  Write out the chain each resolver follows (textual nesting versus call stack), and confirm the 10 versus 99 split.
6.  Argue each side in one sentence: what is convenient about dynamic scope (think of configuration that functions silently inherit), and what makes it hard to read?
7.  Which rule lets a compiler resolve every name before the program runs?  Connect your answer to the binding-time framework.
8.  Python is statically scoped.  Why can Python not implement dynamic scope without changing the language?

---

# Part III: Lifetime, and Your Language

## 5.  Scope Is Space; Lifetime Is Time

**Scope is the region of text where a binding is visible; lifetime is the span of execution during which its storage exists.**  The two usually line up: a local lives while its block runs.  But they can diverge.  Closures are the big exception: when an inner function escapes its enclosing scope, it carries its enclosing bindings with it and keeps them alive.

> **Watch out!**  C uses the keyword `static` for two unrelated jobs.  Inside a function, it changes lifetime: the variable survives from call to call while its scope stays the same small block.  At file scope, it changes linkage: the name becomes private to that file (internal linkage).  One keyword, two axes.

Closures keep bindings alive after their scope ends:

<!-- run: id=cs374-liascript-bindingscope-6 viz=env -->
```python
def make_adder(n):
    # n's SCOPE: the body of make_adder
    # n's LIFETIME: as long as the returned closure exists!
    def adder(x):
        return x + n   # n is still alive, captured by closure
    return adder

add5 = make_adder(5)
add10 = make_adder(10)

# make_adder has returned; its scope is gone, but n lives on
print(add5(3))    # 8, n=5 is still alive
print(add10(3))   # 13, n=10 is still alive

# Python's closure mechanism: check what's captured
print(add5.__closure__[0].cell_contents)   # 5
print(add10.__closure__[0].cell_contents)  # 10
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-6) <!-- code-viz link -->

> **Watch out!**  The loop variable trap catches nearly every Python programmer eventually.  When a closure captures a name from an enclosing scope, it captures the name, not the value the name held when the closure was created.  By the time the loop finishes, `i` equals `4`, and every closure refers to that same `i`.  This is not a bug in Python - it is the correct behavior of late binding.  The fix is to force value capture at creation time, either with a default argument (`i=i`) or with a factory function that creates a fresh scope.

The loop variable trap, scope versus lifetime:

<!-- run: id=cs374-liascript-bindingscope-7 viz=env -->
```python
# Classic bug: all closures share the SAME variable
adders_broken = []
for i in range(5):
    adders_broken.append(lambda x: x + i)   # i is captured by reference

print("Broken:", [f(0) for f in adders_broken])  # [4,4,4,4,4], all see final i=4

# Fix 1: default argument captures VALUE at creation time
adders_fixed1 = []
for i in range(5):
    adders_fixed1.append(lambda x, i=i: x + i)

print("Fixed1:", [f(0) for f in adders_fixed1])   # [0,1,2,3,4]

# Fix 2: factory function creates a new scope each iteration
def make_adder(n):
    return lambda x: x + n

adders_fixed2 = [make_adder(i) for i in range(5)]
print("Fixed2:", [f(0) for f in adders_fixed2])   # [0,1,2,3,4]
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-7) <!-- code-viz link -->

### Reading the Code

- `make_adder` returns and its frame disappears, yet `n` is still readable.  Scope (where a name is visible) ended.  Lifetime (how long the value survives) did not.
- The late-binding loop bug is not a scoping bug.  Every lambda correctly refers to the same `i`.  The lifetime of `i` outlasts each iteration, so every lambda reads its final value.
- The two fixes attack the two halves: the default argument copies the value at creation time; the factory function creates a fresh scope per iteration.

### Try It Yourself

<!-- run: id=cs374-liascript-bindingscope-8 viz=env -->
```python
def make_counter():
    count = 0
    def bump():
        nonlocal count
        count += 1
        return count
    return bump

c1, c2 = make_counter(), make_counter()
print("=== Two counters from the same factory ===")
print(f"  c1: {c1()}, {c1()}, {c1()}")
print(f"  c2: {c2()}")
# TODO 1: c2 restarted at 1. How many `count` variables exist right now,
#         and where does each one live? Neither is reachable by name from
#         out here, so what is keeping them alive?

print("\n=== The loop again, three ways ===")
late  = [lambda: i for i in range(3)]
early = [lambda i=i: i for i in range(3)]
# TODO 2: add a third list using a factory function, then print all three.
print(f"  late-bound : {[f() for f in late]}")
print(f"  default-arg: {[f() for f in early]}")

print("\n=== The decision for YOUR language ===")
# TODO 3: does a loop body in your language get a FRESH scope per iteration
#         (so closures capture different variables) or ONE scope for the
#         whole loop (so they share)? Write the one-sentence rule for
#         SEMANTICS.md, and name a language that made each choice.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-8) <!-- code-viz link -->

Expected output: `1, 2, 3` then `1`, and `[2, 2, 2]` against `[0, 1, 2]`.

### Critical Thinking Questions

23.  In the loop variable trap, all five closures capture the same `i`.  Why?  What is the difference between capturing a name and capturing a value?
24.  The `i=i` default-argument trick works because Python evaluates default arguments once, at function definition.  Describe how your project interpreter should handle the analogous case with proper closure semantics.
25.  A C `static` local variable has function scope but program lifetime.  Name one use case where this combination is deliberately useful.

---

**In-class work stops here.**  Everything below is homework and going-deeper material.  Attempt the exercises before you start the environment work in your Team Language Project interpreter.

---

# Check Your Understanding

A name is bound to a type at compile time in Java and at run time in Python.  This difference is best described as:

[(X)] A binding-time decision, trading early checkability for later flexibility
[( )] Java having types and Python not having them
[( )] A scoping difference between the two languages
[( )] A difference in how long each language's values stay alive

---

In the Mystery Scoping Language probe, `f` is defined where `x` is 10 and called where `x` is 99.  Printing 99 tells you the language is:

[(X)] Dynamically scoped: names resolve against the call history
[( )] Lexically scoped: names resolve against the program text
[( )] Weakly typed
[( )] Using late binding of the function's body

---

Inside a Python function, writing `x = 1` anywhere makes `x` local for the whole function, including lines above the assignment.  That rule exists because:

[(X)] Python decides each name's scope once for the entire function body, before executing any of it
[( )] Python executes function bodies out of order
[( )] Assignment always creates a global unless declared otherwise
[( )] The interpreter cannot see the assignment until it runs

---

`static int n;` appears twice in a C program: once inside a function, once at file scope outside every function.  What do the two occurrences have in common?

[(X)] Only the spelling: inside a function it changes lifetime, at file scope it changes visibility to other files
[( )] Both make the variable read-only after initialization
[( )] Both give the variable program-long lifetime, which it would not otherwise have
[( )] Both restrict the variable to the block it is written in

---

`make_adder(5)` returns, and its frame is gone, but the returned function still reads `n`.  This shows that:

[(X)] Lifetime and scope are different: `n` is no longer *visible* by name, but its value is still *alive*
[( )] Python leaks memory when functions return
[( )] `n` was actually a global all along
[( )] The returned function re-runs `make_adder` on each call

---

# Exercises

1.  *Scope archaeology.*  Run a three-level nested function experiment in Python (global, enclosing, and local each binding `v`).  Report which binding each level's `print` resolves to.  Then state Python's resolution order (LEGB) in your own words.
2.  *Design memo.*  Write your project language's scoping rules in five sentences or fewer: static or dynamic; whether blocks create scopes; whether shadowing is legal; what happens on use of an undeclared name; whether loop bodies create a scope.  Add it to `SEMANTICS.md`.
3.  *Closure inspector.*  Write a Python function that takes any closure (a function whose `__closure__` is not None) and prints a table of each captured name and its current value.  Test it on `make_adder(7)` and on a counter closure.

---

## Reflection Prompt

In your notebook, answer two prompts.  First: shadowing lets inner code reuse a name without consulting outer code.  That is both modularity and a trap.  When you reuse a word with a private meaning in your own notes or conversation, what keeps you from confusing yourself, and is there a language-design lesson in your answer?  Now that you understand the loop-variable trap, how will it change the way you write closures in production Python code?  Second: the environment chain makes "context" an explicit object you can inspect.  You can print the whole chain at any moment.  Where in your own debugging or thinking would it help to print the chain of contexts you are currently inside?

---

## 6.  Further Reading

- Douglas Thain.  *Introduction to Compilers and Language Design*, Chapter 7.
- Robert Nystrom.  *Crafting Interpreters*, "Statements and State," "Functions," and "Closures" (online): environments, then closures over them.
- Robert Sebesta.  *Concepts of Programming Languages*, the names/binding/scope chapter (any edition).
- Abelson and Sussman.  *Structure and Interpretation of Computer Programs*, section 3.2, the environment model, beautifully drawn.
- Python docs: [Execution model: naming and binding](https://docs.python.org/3/reference/executionmodel.html)

---

# Extension: Python's LEGB Rule (self-paced)

> Nothing in class assumes it.  Read it before you write Python closures that assign to an enclosing variable, and before Exercise 1.

Python resolves names in this order: **L**ocal -> **E**nclosing -> **G**lobal -> **B**uilt-in.

## Model 7: Python's LEGB Rule

<!-- run: id=cs374-liascript-bindingscope-9 viz=env -->
```python
# LEGB Rule in action
x = "global"              # G: global scope

def outer():
    x = "enclosing"       # E: enclosing scope

    def inner():
        x = "local"       # L: local scope
        print("inner sees:", x)     # L wins

    def inner_no_local():
        print("inner_no_local:", x) # E wins (no local x)

    def inner_global():
        global x
        print("inner_global:", x)   # G (via global keyword)

    inner()
    inner_no_local()
    inner_global()

outer()
print("global x:", x)

# Built-in scope: len, print, range live there
print(f"Built-in 'len' found: {type(len)}")
import builtins
print(f"All built-ins: {len(dir(builtins))} names")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-9) <!-- code-viz link -->

> **Watch out!**  Python scopes are function-level, not block-level.  A variable introduced inside an `if` body or `for` loop belongs to the enclosing function, not the block.  Python's `global` keyword says "when I write this name, find it in the module scope, not here."

The `nonlocal` keyword fixes the counter bug:

<!-- run: id=cs374-liascript-bindingscope-10 viz=env -->
```python
# Classic bug: cannot assign to enclosing scope without 'nonlocal'
def make_counter_broken():
    count = 0
    def inc():
        count = count + 1   # UnboundLocalError! Python sees count as local
        return count
    return inc

def make_counter_fixed():
    count = 0
    def inc():
        nonlocal count      # tells Python: count is in the ENCLOSING scope
        count = count + 1
        return count
    return inc

try:
    c = make_counter_broken()
    print(c())
except UnboundLocalError as e:
    print(f"Broken counter: {e}")

c = make_counter_fixed()
print(c(), c(), c())        # 1 2 3
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-bindingscope-10) <!-- code-viz link -->

### Critical Thinking Questions

26.  In `make_counter_broken`, why does Python raise `UnboundLocalError`?  What rule does Python apply when it sees an assignment inside a function?
27.  The `nonlocal` keyword names the enclosing scope explicitly.  Why might language designers prefer `nonlocal` (explicit) over always allowing silent mutation of the enclosing scope?
28.  Scheme uses `set!` to mutate a binding and `define` to create one.  How would you design your interpreter to distinguish "create a new binding" from "update an existing binding"?

---

**Up next:** *Scope Chains and Closures* builds the machine that enforces today's rules.

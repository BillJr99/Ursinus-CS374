<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-scope-chains.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Scope Chains and Closures

*Binding and Scope* said what a name should mean.  Today you build the machine that makes it happen, and it is a small one: a linked list of dictionaries.  Then you add it to the Scheme you built, and functions finally work.


## Learning Goals

By the end of this activity, you will be able to:

- Implement an `Environment` class as a chain of dictionaries linked by parent pointers, and explain why a flat dictionary cannot model nested scope
- Trace the four environment operations (`define`, `lookup`, `assign`, and scope entry/exit) on a program with nested blocks, and predict the value printed at each point in a program with shadowed names
- Define a closure as a pair of code and its defining environment, and explain why a language with first-class functions and static scope needs it
- Trace environment diagrams for closure creation and invocation, identifying captured variable bindings and parent environment pointers
- Add `lambda` to a small Scheme, using a scope chain for its parameters

> **Before You Begin:** You need *Binding and Scope*, *Tree-Walking Interpretation with Control Flow*, and Python classes with instance variables.

> **Go deeper:** This deck is the in-class sequence. The matched [Scope Chains and Closures tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains) carries every full explanation, the line-by-line readings, and the self-paced extensions. Read the matched section when a model feels thin.

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Think each model and question through on your own first, then talk it over with your group.

---

## How Today Runs

| Segment | What your team does |

|---------|---------------------|

| Part I: The Environment Chain | Run the paper machine by hand (CTQs 9-12), check it against the Model 3 cell, and answer CTQs 13-15 |

| Part II: Define, Assign, and Blocks | Run Model 5 (CTQs 16-18), Model 6 (CTQs 19-22), and the linked-list calculator (CTQs 38-40) |

| Part III: Closures | Run `make_adder` (CTQ 5.1) and the capture cell (CTQ 5.4) |

| Part IV: Functions in Our Scheme | Run the cell and trace `(add3 4)` |

| Part V: Two Ways to Get What the Calculus Lacks | Read the section and answer CTQ 7.1 |

If the period runs short, Part V and the Try It Yourself blocks move to homework. The full explanations and the self-paced extensions are in the [tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains).

---

# Part I: The Environment Chain

One dictionary per scope, each with a pointer to its parent: that is the whole data structure. The [tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains) walks the lookup rule, the sticky-note picture, and the class line by line.

## Model 3: Paper Machine

A paper machine is a trace you run by hand: you play the interpreter and draw each environment as a box. The program (block braces create scopes):

```
let a = 1;
let b = 2;
{
    let b = 20;
    let c = 30;
    print a + b + c;     # line P1
}
print b;                 # line P2
```

### Critical Thinking Questions

9.  Draw the environment picture at line P1: two boxes (global and block), their contents, and the parent arrow.  The Recorder keeps the drawing.
10.  Resolve each of `a`, `b`, and `c` at P1 by walking the chain.  Report the length of each walk and the printed value.
11.  At P2, the block environment is gone.  What does `print b` produce, and what happened to the binding `c`?  Which concept ended for `c` at that moment: its scope, its lifetime, or both?
12.  Predict what `print c` at P2 would do, and say which line of the lookup definition fires.

---

## Model 3 Code Cell: The Paper Machine, Executed

Run this cell to check your answers to questions 9 through 12. The canonical `Environment` class is here once; later cells repeat it so each cell runs on its own. Read it line by line in the [tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains).

<!-- run: id=cs374-liascript-scope-chains-1 viz=env -->
```python
class Environment:
    """A chain of scopes: each environment holds bindings and a parent link."""
    def __init__(self, parent=None, name="?"):
        self.vars = {}
        self.parent = parent
        self.name = name   # label used in drawings and traces

    def define(self, name, value):
        """Create a NEW binding in THIS scope (a declaration: let)."""
        self.vars[name] = value

    def lookup(self, name, trace=False):
        """Resolve a name by walking outward: static scope, executable."""
        env = self
        depth = 0
        while env is not None:
            if name in env.vars:
                if trace:
                    print(f"    lookup({name!r}): found in [{env.name}] "
                          f"after {depth+1} hop(s) -> {env.vars[name]}")
                return env.vars[name]
            if trace:
                print(f"    lookup({name!r}): not in [{env.name}], trying parent...")
            env = env.parent
            depth += 1
        raise NameError(f"undefined variable {name!r}")

    def assign(self, name, value):
        """Update an EXISTING binding wherever it lives (an assignment: x = ...)."""
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        raise NameError(f"cannot assign to undefined variable {name!r}")

    def __repr__(self):
        parts = [f"{self.name}:{self.vars}"]
        if self.parent:
            parts.append(repr(self.parent))
        return " -> ".join(parts)

# The paper machine, executed:
glob = Environment(name="global")
glob.define("a", 1)
glob.define("b", 2)

block = Environment(parent=glob, name="block")   # entering the block: push a child
block.define("b", 20)                 # shadows global b
block.define("c", 30)
print("P1:", block.lookup("a") + block.lookup("b") + block.lookup("c"))   # 51

# leaving the block: we simply stop using `block`
print("P2:", glob.lookup("b"))        # 2
try:
    glob.lookup("c")
except NameError as e:
    print("P2 c:", e)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-1) <!-- code-viz link -->

### Try It Yourself

Break the chain on purpose and watch which operation notices.

<!-- run: id=cs374-liascript-scope-chains-2 viz=env -->
```python
class Environment:
    def __init__(self, parent=None, name="?"):
        self.vars = {}
        self.parent = parent
        self.name = name
    def define(self, name, value):
        self.vars[name] = value
    def lookup(self, name):
        env = self
        while env is not None:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        raise NameError(f"undefined variable {name!r}")
    def assign(self, name, value):
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        raise NameError(f"cannot assign to undefined variable {name!r}")
    def __repr__(self):
        parts = [f"{self.name}:{self.vars}"]
        if self.parent:
            parts.append(repr(self.parent))
        return " -> ".join(parts)

glob  = Environment(name="global")
glob.define("total", 0)
inner = Environment(parent=glob, name="inner")

print("=== Start ===")
print(f"  {inner}")

# TODO 1: call inner.assign("total", 5) and print the chain. WHICH frame
#         changed? Predict before you run.

# TODO 2: now call inner.define("total", 99) and print the chain again.
#         There are now two bindings named "total". Which one does
#         inner.lookup("total") find, and which does glob.lookup("total")
#         find? Print both.

# TODO 3: break it. Set inner.parent = None, then try inner.lookup("total")
#         and glob.lookup("total"). Which one still works, and why does
#         that tell you where the chain actually lives?

print("\n=== After your edits ===")
print(f"  inner: {inner}")
print(f"  glob : {glob}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-2) <!-- code-viz link -->

### Critical Thinking Questions

13.  `define` writes only to `self.vars`; `assign` walks the chain.  Construct a two-line program where confusing the two produces a wrong answer rather than an error.  Then state the rule: `let` means which method, and bare `=` means which?
14.  Verify your question 10 walk lengths with the built-in tracer: call `lookup(..., trace=True)`.  Does the executable machine agree with your paper machine?
15.  Leaving the block means the interpreter stops using the child environment, and nothing else happens.  What reclaims the child's memory in Python, and why does the parent never need to know the child existed?

---

# Part II: Define, Assign, and Blocks

`define` writes to the current frame; `assign` walks outward and updates the first match. The [tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains) has the hotel picture and the full reading.

## Model 5: The Four Operations in Practice

| Operation | Method | Scope targeted | Used for |
|-----------|--------|----------------|----------|
| **Define** | `define(name, val)` | current (innermost) only | `let x = ...` declarations |
| **Lookup** | `lookup(name)` | walks outward to root | reading any variable `x` |
| **Assign** | `assign(name, val)` | walks outward, updates first match | bare `x = ...` assignments |
| **Push** | `Environment(parent=e)` | creates a new innermost | entering a block `{ ... }` |

The critical distinction: `define` writes to `self.vars` without checking ancestors, so a child silently creates a new shadowing binding.  `assign` walks first and then writes, updating the binding where it was first declared.

Run the cell; predict each `print` before you run it.

<!-- run: id=cs374-liascript-scope-chains-3 viz=env -->
```python
# --- The canonical Environment class from Model 3 (repeated so this cell
# --- runs on its own; each cell in this deck is self-contained).
class Environment:
    """A chain of scopes: each environment holds bindings and a parent link."""
    def __init__(self, parent=None, name="?"):
        self.vars = {}
        self.parent = parent
        self.name = name   # label used in drawings and traces

    def define(self, name, value):
        """Create a NEW binding in THIS scope (a declaration: let)."""
        self.vars[name] = value

    def lookup(self, name, trace=False):
        """Resolve a name by walking outward: static scope, executable."""
        env = self
        depth = 0
        while env is not None:
            if name in env.vars:
                if trace:
                    print(f"    lookup({name!r}): found in [{env.name}] "
                          f"after {depth+1} hop(s) -> {env.vars[name]}")
                return env.vars[name]
            if trace:
                print(f"    lookup({name!r}): not in [{env.name}], trying parent...")
            env = env.parent
            depth += 1
        raise NameError(f"undefined variable {name!r}")

    def assign(self, name, value):
        """Update an EXISTING binding wherever it lives (an assignment: x = ...)."""
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        raise NameError(f"cannot assign to undefined variable {name!r}")

    def __repr__(self):
        parts = [f"{self.name}:{self.vars}"]
        if self.parent:
            parts.append(repr(self.parent))
        return " -> ".join(parts)

# Demo: define vs assign difference
outer = Environment(name="outer")
outer.define('x', 10)
inner = Environment(parent=outer, name="inner")
inner.define('y', 20)

# define creates a NEW binding in inner
inner.define('x', 99)    # shadows outer x
print(f"inner.lookup('x') = {inner.lookup('x')}")   # 99
print(f"outer.lookup('x') = {outer.lookup('x')}")   # 10, unaffected

# assign modifies the EXISTING binding (walks to outer)
outer2 = Environment(name="outer2")
outer2.define('x', 10)
inner2 = Environment(parent=outer2, name="inner2")
inner2.assign('x', 99)   # modifies outer2's x
print(f"inner2.lookup('x') = {inner2.lookup('x')}")   # 99
print(f"outer2.lookup('x') = {outer2.lookup('x')}")   # 99, changed

print(f"\nEnvironment chain: {inner}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-3) <!-- code-viz link -->

### Critical Thinking Questions

16.  After `inner.define('x', 99)`, the chain contains two bindings for `x`.  How many environments does `inner.lookup('x')` visit before returning?  How many does `outer.lookup('x')` visit?
17.  `inner2.assign('x', 99)` changed `outer2`'s binding, while `inner.define('x', 99)` left `outer`'s binding unchanged.  In one sentence, state the rule: what is the correct behavior for a bare `=` assignment in a statically scoped language, and why does `assign` (not `define`) implement it?
18.  The canonical class's `__repr__` method (Model 3) uses `->` to print the chain.  Add a third level (`deep = Environment(parent=inner, name="deep")`) and define a new variable `z = 5` in it.  Predict what `print(deep)` will show before running.  Then add those two lines to the cell and verify.

---

## Model 6: Blocks, Loops, and Per-Iteration Scope

Each iteration pushes a child environment. `n` lives in `glob` and is updated with `assign`; `t` is defined in the iteration and vanishes with it.

<!-- run: id=cs374-liascript-scope-chains-4 viz=env -->
```python
# --- The canonical Environment class from Model 3 (repeated so this cell
# --- runs on its own; each cell in this deck is self-contained).
class Environment:
    """A chain of scopes: each environment holds bindings and a parent link."""
    def __init__(self, parent=None, name="?"):
        self.vars = {}
        self.parent = parent
        self.name = name   # label used in drawings and traces

    def define(self, name, value):
        """Create a NEW binding in THIS scope (a declaration: let)."""
        self.vars[name] = value

    def lookup(self, name, trace=False):
        """Resolve a name by walking outward: static scope, executable."""
        env = self
        depth = 0
        while env is not None:
            if name in env.vars:
                if trace:
                    print(f"    lookup({name!r}): found in [{env.name}] "
                          f"after {depth+1} hop(s) -> {env.vars[name]}")
                return env.vars[name]
            if trace:
                print(f"    lookup({name!r}): not in [{env.name}], trying parent...")
            env = env.parent
            depth += 1
        raise NameError(f"undefined variable {name!r}")

    def assign(self, name, value):
        """Update an EXISTING binding wherever it lives (an assignment: x = ...)."""
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        raise NameError(f"cannot assign to undefined variable {name!r}")

    def __repr__(self):
        parts = [f"{self.name}:{self.vars}"]
        if self.parent:
            parts.append(repr(self.parent))
        return " -> ".join(parts)

# --- simulate: while (n > 0) { let t = n * 2; print t; n = n - 1; }
glob = Environment(name="global")
glob.define("n", 4)

iteration = 0
while glob.lookup("n") > 0:
    iteration += 1
    # Each iteration gets its own scope:
    loop_env = Environment(parent=glob, name="loop")
    loop_env.define("t", glob.lookup("n") * 2)   # let t = n * 2
    print(f"  iteration {iteration}: t = {loop_env.lookup('t')}, "
          f"n visible = {loop_env.lookup('n')}")
    # n is in glob, so assign walks up and mutates glob:
    loop_env.assign("n", glob.lookup("n") - 1)
    # loop_env goes out of scope here; t disappears

print("After loop: n =", glob.lookup("n"))

# Confirm t is gone at the global level:
try:
    glob.lookup("t")
except NameError as e:
    print("After loop: t is gone --", e)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-4) <!-- code-viz link -->

If the body used `define` for `n`, the outer `n` would never decrease and the loop would never end. The tutorial's Model 8 shows that bug in slow motion.

### Try It Yourself

Decide the per-iteration question for your own language, and prove your answer with the environment rather than by asserting it.

<!-- run: id=cs374-liascript-scope-chains-5 viz=env -->
```python
class Environment:
    def __init__(self, parent=None, name="?"):
        self.vars, self.parent, self.name = {}, parent, name
    def define(self, name, value):
        self.vars[name] = value
    def lookup(self, name):
        env = self
        while env is not None:
            if name in env.vars: return env.vars[name]
            env = env.parent
        raise NameError(f"undefined variable {name!r}")
    def assign(self, name, value):
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value; return
            env = env.parent
        raise NameError(f"cannot assign to undefined variable {name!r}")
    def __repr__(self):
        parts = [f"{self.name}:{self.vars}"]
        if self.parent: parts.append(repr(self.parent))
        return " -> ".join(parts)

# Simulate:  for i in 0..2 { let captured = i; remember(captured); }
# The question: does each iteration get a FRESH frame, or share one?

def run(fresh_frame_per_iteration):
    glob = Environment(name="global")
    remembered = []
    shared = Environment(parent=glob, name="loop")     # used when NOT fresh
    for i in range(3):
        if fresh_frame_per_iteration:
            body = Environment(parent=glob, name=f"iter{i}")   # a new frame
        else:
            body = shared                                      # the same frame
        body.define("captured", i)
        remembered.append(body)                        # keep the frame alive
    return [f.lookup("captured") for f in remembered]

print("=== Fresh frame per iteration ===")
print(f"  remembered values: {run(True)}")
print("=== One shared frame ===")
print(f"  remembered values: {run(False)}")

# TODO 1: explain the second line. All three frames are the SAME object,
#         so all three report the last value written. Which Python bug
#         from the tutorial's loop-variable trap is this?

# TODO 2: your language has to pick. Write the one-sentence rule for
#         SEMANTICS.md, and name a language that made each choice.

# TODO 3: harder. Make the shared version behave like the fresh one WITHOUT
#         creating a new Environment per iteration. What do you have to
#         copy instead, and what does that tell you about what a closure
#         really captures?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-5) <!-- code-viz link -->

### Critical Thinking Questions

19.  In the first loop, `t` is defined anew each iteration and disappears at the end of each iteration.  Is `t`'s scope per-iteration, is its lifetime per-iteration, or both?  Define your terms before answering.
20.  Suppose the loop body called `loop_env.define("n", ...)` instead of `assign`, the bug from the tutorial's Model 8.  Explain precisely why the loop would never end: what does `define` do that prevents `glob`'s `n` from ever decreasing?
21.  In C, a `for` loop's init clause (`int i = 0`) creates a variable that is in scope for the entire loop but gone after it.  Where in the environment chain would you model that binding in your interpreter?  Would it live in the same environment as the loop body, or in a separate one?
22.  Python does not give loop bodies their own scope: a variable declared inside a `for` loop is visible after the loop ends.  Design an experiment (two small programs in your own language) that would tell a user whether your language follows Python's rule or C's rule.  State which rule your team chose and document it in `SEMANTICS.md`.

---

## Model 12: A Linked List of Dictionaries

The fix is one dictionary per scope, with a link to the scope around it, which makes a linked list:

```text
self.scope --> [ x: 10 ]          the block's scope
                  |  parent
                  v
               [ x: 1, y: 20 ]    the global scope
```

<!-- run: id=cs374-liascript-scope-chains-6 viz=env -->
```python
import re

class Scope:
    """One dictionary, plus a link to the scope around it."""
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def lookup(self, name):
        scope = self
        while scope is not None:            # walk outward along the links
            if name in scope.vars:
                return scope.vars[name]
            scope = scope.parent
        raise NameError(f"undefined variable {name!r}")

    def define(self, name, value):
        self.vars[name] = value             # this scope only

    def assign(self, name, value):
        scope = self
        while scope is not None:            # update the x we find
            if name in scope.vars:
                scope.vars[name] = value
                return
            scope = scope.parent
        raise NameError(f"undefined variable {name!r}")


class Parser:
    def __init__(self, text):
        # Names have several characters, so split the text into tokens first.
        self.tokens = re.findall(r"\d+|[A-Za-z_]\w*|\S", text)
        self.pos = 0
        self.scope = Scope()                # the global scope

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def match(self, token):
        if self.peek() == token:
            self.pos += 1
            return True
        return False

    def E(self):
        value = self.T()
        while self.peek() in ("+", "-"):
            op = self.peek()
            self.match(op)
            right = self.T()
            value = value + right if op == "+" else value - right
        return value

    def T(self):
        value = self.F()
        while self.peek() in ("*", "/"):
            op = self.peek()
            self.match(op)
            right = self.F()
            value = value * right if op == "*" else value / right
        return value

    def F(self):
        token = self.peek()
        if self.match("("):
            value = self.E()
            self.match(")")
            return value
        self.match(token)
        if token.isdigit():
            return int(token)
        return self.scope.lookup(token)     # lookup: walk the chain

    def statement(self):
        token = self.peek()
        self.match(token)
        if token == "{":
            self.scope = Scope(self.scope)  # enter: push a new scope
            while not self.match("}"):
                self.statement()
            self.scope = self.scope.parent  # leave: back to the parent
            return
        if token == "print":
            print(self.E())
        elif token == "let":
            name = self.peek()
            self.match(name)
            self.match("=")
            self.scope.define(name, self.E())
        else:
            self.match("=")
            self.scope.assign(token, self.E())
        self.match(";")

    def parse(self):
        while self.peek() is not None:
            self.statement()


Parser("""
let x = 1;
let y = 2;
{
    let x = 10;
    y = 20;
    print x + y;
}
print x + y;
""").parse()                                          # 30, then 21
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-6) <!-- code-viz link -->

### Critical Thinking Questions

38.  What does this program print if `let x = 10;` in the block becomes `x = 10;`?  Predict, and then run it.  Why does the second `print` change?

39.  What happens if you `let z = 5;` inside the block and then `print z;` after it?  Which line of `Scope` reports the error?

40.  The [Flex and Bison tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/FlexAndBison) builds this same list of symbol tables in C.  Where does its `push_scope` run, compared with `Scope(self.scope)` here?

---

# Part III: Closures, the Problem and the Mechanism

First-class functions plus static scope means a function can outlive its birth scope, so it carries that scope with it. The [tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains) has the full argument and the glossary.

## 6.  A Function Outlives Its Scope

<!-- run: id=cs374-liascript-scope-chains-7 viz=env -->
```python
def make_adder(n):
    def adder(x):
        return x + n
    return adder

add5  = make_adder(5)
add10 = make_adder(10)

print(f"add5(3)  = {add5(3)}")    # 8
print(f"add10(3) = {add10(3)}")   # 13

# make_adder has RETURNED, yet n=5 and n=10 still live somewhere.
# Where?
print(f"add5's closure cells: {add5.__closure__[0].cell_contents}")
print(f"add10's closure cells: {add10.__closure__[0].cell_contents}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-7) <!-- code-viz link -->

> **CTQ 5.1** Draw the environment diagram at `print(add5(3))`: the global frame, the still-alive `make_adder` frame holding `n = 5`, the call frame holding `x = 3`, and every parent arrow.  Which arrow embodies "static scope"?

---

## Model 5: Closures Capture, Not Copy

<!-- run: id=cs374-liascript-scope-chains-8 viz=env -->
```python
# CRITICAL: closures capture the VARIABLE BINDING, not the value at capture time

x = 10

def get_x():
    return x    # captures the variable x, not the value 10

print(f"get_x() = {get_x()}")   # 10

x = 99
print(f"After x=99, get_x() = {get_x()}")   # 99, the closure sees the new value!

# Contrast: a default argument captures the VALUE at definition time
def get_x_snapshot(val=x):
    return val

x = 42
print(f"get_x_snapshot() = {get_x_snapshot()}")   # 99, not 42, captured at def time

# Multiple closures sharing a mutable cell:
def make_counter():
    count = [0]   # list so we can mutate it (Python 2 workaround; Python 3 uses nonlocal)
    def increment():
        count[0] += 1
        return count[0]
    def reset():
        count[0] = 0
    return increment, reset

inc, rst = make_counter()
print(inc(), inc(), inc())   # 1 2 3
rst()
print(inc())                 # 1, both closures share the same count cell
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-8) <!-- code-viz link -->

> **CTQ 5.4** `get_x()` returns 99 after `x = 99`.  What does this prove about whether closures copy or reference the captured binding?

### Try It Yourself

Find out, by experiment, exactly what Python keeps in a closure.

<!-- run: id=cs374-liascript-scope-chains-9 viz=env -->
```python
def make():
    secret = "original"
    hidden  = "never used by the inner function"
    def peek():
        return secret            # only 'secret' is referenced
    def poke(v):
        nonlocal secret
        secret = v
    return peek, poke

peek, poke = make()
print("=== Capture is by reference, not by value ===")
print(f"  peek()          -> {peek()!r}")
poke("changed")
print(f"  after poke      -> {peek()!r}")

print("\n=== What is actually in the closure? ===")
names = peek.__code__.co_freevars
cells = [c.cell_contents for c in (peek.__closure__ or ())]
print(f"  peek captured: {dict(zip(names, cells))}")

# TODO 1: 'hidden' was in scope when peek was defined, but is it captured?
#         Look at the printed dict and say why or why not. What does that
#         tell you about what a closure costs in memory?

# TODO 2: peek and poke were made by the SAME call to make(). Print
#         poke.__closure__ too and compare the cell objects with
#         `peek.__closure__[0] is poke.__closure__[0]`. What does the
#         answer say about how they share state?

# TODO 3: call make() a second time and confirm the new peek is unaffected
#         by the old poke. How many 'secret' variables exist now?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-9) <!-- code-viz link -->

---

# Part IV: Functions in Our Scheme

Here is the Scheme from *From Calculator to Scheme* again.  `symbols` became a chain called `Env`, `evaluate` takes the environment it is working in, and `lambda` makes a `Closure`, which a call turns into a new scope.

<!-- run: id=cs374-liascript-scope-chains-10 viz=env -->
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


# The Scheme from last time, with its one dictionary replaced by a chain.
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
class Env:
    def __init__(self, names=(), values=(), parent=None):
        self.table = dict(zip(names, values))    # this scope's dictionary
        self.parent = parent                     # the link to the scope around it

    def lookup(self, name):
        env = self
        while env is not None:                   # walk the linked list outward
            if name in env.table:
                return env.table[name]
            env = env.parent
        raise NameError(f"undefined name {name}")

    def define(self, name, value):
        self.table[name] = value                 # always in the current scope


class Closure:
    def __init__(self, params, body, env):
        self.params, self.body, self.env = params, body, env


global_env = Env(PRIMITIVES.keys(), PRIMITIVES.values())

def evaluate(x, env):
    if isinstance(x, int):
        return x
    if isinstance(x, str):
        return env.lookup(x)
    if x[0] == "define":
        env.define(x[1], evaluate(x[2], env))
        return None
    if x[0] == "quote":
        return x[1]
    if x[0] == "if":
        test, yes, no = x[1:]
        return evaluate(yes if evaluate(test, env) else no, env)
    if x[0] == "lambda":
        return Closure(x[1], x[2], env)          # remember the scope it was made in
    function, *args = [evaluate(part, env) for part in x]
    if isinstance(function, Closure):
        # A new scope for this call, linked to where the function was DEFINED.
        call_env = Env(function.params, args, function.env)
        return evaluate(function.body, call_env)
    return function(*args)


def run(text):
    tokens = tokenize(text)
    while tokens:
        result = evaluate(read(tokens), global_env)
        if result is not None:
            print(result)


run("""
(define x 1)
(define shadow (lambda (x) (+ x 10)))
(shadow 5)
x
(define adder (lambda (a) (lambda (b) (+ a b))))
(define add3 (adder 3))
(add3 4)
(define fact (lambda (n) (if (= n 0) 1 (* n (fact (- n 1))))))
(fact 5)
""")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-10) <!-- code-viz link -->

Trace `(add3 4)`:

```text
evaluate(add3)     finds a Closure in the global scope: params (b), and env = the scope from (adder 3)
call_env           [ b: 4 ] -> [ a: 3 ] -> [ global ]
evaluate (+ a b)   + walks all the way out to global; a is one link out; b is right here    -> 7
```

> **CTQ** In `call_env`, the parent is `function.env`.  Change it to `env`, the scope of the caller.  Which kind of scoping did you just build?  Find a program in this cell that prints something different, and explain why.

> **CTQ** Why can `fact` call itself, even though `fact` has not been defined at the moment the `lambda` is evaluated?

---

# Part V: Two Ways to Get What the Calculus Lacks

## 8.  A Combinator and a Captured Binding

The lambda calculus buys self-reference with a combinator and no names.  A closure buys names that persist by capturing an environment.  The [tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains) works both mechanisms against the same missing thing.

> **CTQ 7.1** Scheme ships both mechanisms.  Write `factorial` twice, once with `define` and a self-reference, once with $\textbf{Z}$ and a generator.  Which one would you hand a first-year student, and which one would you rather implement in your evaluator?  Notice those may not be the same answer.

**In-class work stops here.**  The full explanations, the line-by-line readings, and the self-paced extensions are in the [tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains).

---

# Check Your Understanding

`[lambda: i for i in range(3)]` returns three functions that all print `2`. This is because:

[(X)] All three closed over the same binding of `i`, and by call time it holds the loop's final value
[( )] Python evaluates lambdas lazily and only the last one survives
[( )] List comprehensions reuse one function object
[( )] `range(3)` is exhausted before the lambdas run

---

A `while` loop's body declares `let t = ...` each iteration, and the team gives each iteration a fresh child environment.  After the loop, `t` is undefined.  This behavior is the direct consequence of:

[( )] The lexer discarding the variable
[( )] Dynamic scoping
[(X)] The binding's lifetime ending with the environment that held it, when the block scope is discarded
[( )] Python's garbage collector running mid-loop

---

A student writes `inner.define("x", 99)` when they meant to update the outer scope's `x`.  The symptom they observe is:

[( )] A `NameError` because `x` was not yet defined anywhere
[( )] The outer `x` is updated to 99, as expected
[(X)] A new inner `x` shadows the outer one, so the outer `x` is unchanged and the bug is silent
[( )] The program crashes with a `KeyError`

---

A closure is created when the evaluator meets a function expression. What does it store?

[(X)] The parameter, the unevaluated body, and the environment in force at that moment
[( )] The parameter, the body, and the values of every free variable, copied out
[( )] The fully evaluated body, ready to return on the next call
[( )] Only the body; the environment is looked up again at call time

---

In the AST interpreter model (tutorial, Extension D), changing `base = fn.env` to `base = env` in the `Call` branch turns the language from lexically scoped to dynamically scoped. Why is that one line enough?

[(X)] It is the only place the body's environment is chosen; everything else already threads environments unchanged
[( )] It also changes how `Fun` captures, because the two share a reference
[( )] It changes name lookup, which is what scope means
[( )] It is not enough; `Env.lookup` must change too

---

`fact(5)` raises `NameError` in the tutorial's Extension D because:

[(X)] The closure captured the environment *before* `fact` was bound into it, so the body cannot see its own name
[( )] Recursion requires a stack, which the evaluator does not have
[( )] `If0` evaluates both branches, so it never terminates
[( )] `Let` does not extend the environment


---

# Exercises

1.  *Bug forensics.*  Construct a program where shadowing causes a quiet wrong answer rather than an error.  Propose one language rule that would catch it, and say what that rule costs.
2.  *Interpreter surgery.*  Replace your interpreter's flat dict with `Environment`, wiring `Let`, `Assign`, `Var`, and `Block` as Part II describes.  Re-run last module's summation program (it must still work).  Then run the paper-machine program and confirm 51 and 2.
3.  *Nested shadowing torture.*  Write a three-level program (global, block, inner block) where the same name is bound at all three levels and a fourth name is read from each level.  Hand-draw the environment chain at the innermost print, then confirm by execution.
4.  *Error message upgrade.*  Upgrade the `NameError` messages to also list the names visible in the entire chain ("undefined variable 'pritnValue'; did you mean one of: printValue, x, n, total?").  Do this with a `suggestions()` helper in `lookup` that collects visible names by walking the chain.  Show a before-and-after transcript on a plausible typo.
5.  *Design decision: if/while scope.*  Do `if` and `while` bodies create fresh child environments, or do they execute in the enclosing environment?  Implement both behaviors behind a flag (`body_creates_scope: bool`).  Write one program whose output differs between the two choices.  Document your team's decision in `SEMANTICS.md`, with that program as the evidence.

6.  *Integrate closures into Mini (30 min).*  Add closures to your Mini interpreter:
    1.  Add `FunDef(name, params, body)` and `Call(callee, args)` AST nodes
    2.  In the parser, add `fun name(params) { body }` syntax and `name(args)` call syntax
    3.  In the evaluator, implement `execute_fundef` (create closure, bind name) and `eval_call` (create child env, run body, catch ReturnSignal)
    4.  Demonstrate: a plain function, `factorial(5)`, and `make_adder` working in your language
7.  *Counter objects (15 min).*  Build `make_counter()` using closures (not a class) that returns an increment function.  Then build `make_account(balance)` with `deposit(amount)` and `withdraw(amount)` methods.  Demonstrate shared state between the two returned functions.

---

## Further Reading

- [Scope Chains and Closures tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ScopeChains): the full explanations and self-paced extensions for every model in this deck.

- Robert Nystrom.  *Crafting Interpreters*, "Statements and State," "Functions," and "Closures" (online).
- Abelson and Sussman.  *Structure and Interpretation of Computer Programs*, section 3.2, the environment model, beautifully drawn.
- Steele and Sussman.  "The Art of the Interpreter" (1978): closures invented and explained.
- [Flex and Bison tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/FlexAndBison): the same list of symbol tables, in C.

---

**Up next:** *Lambda Calculus I* sets the interpreter aside and asks what computation is at bottom.

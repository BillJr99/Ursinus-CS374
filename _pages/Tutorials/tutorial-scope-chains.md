---
layout: textbook
permalink: /Tutorials/ScopeChains
title: "CS374: Scope Chains, a Worked Tutorial"
info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Implement an `Environment` class as a chain of dictionaries linked by parent pointers, and explain why a flat dictionary cannot model nested scope"
    - "Trace the four environment operations (`define`, `lookup`, `assign`, and scope entry/exit) on a program with nested blocks, and predict the value printed at each point in a program with shadowed names"
tags:
  - scope
  - closures
  - tutorial
---

# Tutorial: Scope Chains, Worked (Part 1 of 2)

## Learning Goals

This is part 1 of the worked companion to the [Scope Chains and Closures activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scope-chains.md).  The activity keeps the in-class sequence and the small checks; this part carries the full explanations for the environment chain and blocks.  The two objectives in the front matter are its learning goals.

## How to Use This Tutorial

Work Parts I and II of the activity in class, then read the matched section here when a model feels thin.  Parts III through V and the closure extensions are in [Part 2: Closures]({{ site.baseurl }}/Tutorials/ScopeClosures).

---

# Part I: The Environment Chain

## 1.1 One Dictionary Cannot Shadow

A single flat dictionary makes every variable global: a block that declares `x` overwrites any outer `x` for good, and nothing goes away when the block ends. The fix is one dictionary per scope, each with a parent pointer. Entering a block creates a child environment; leaving it returns to the parent and the child's bindings vanish. An inner binding that hides an outer one shadows it.

Lookup walks the chain: check the current environment, then the parent, until the root; past the root is a name error.  That walk is static scope in code.

## 1.2 The Sticky-Note Picture

Global bindings live on the page; each inner block adds a sticky note on top, and you read the top note first. When the block ends, you peel the note off and anything it covered is visible again. A real note covers everything under it; an environment hides only the names it defines.

## 1.3 Model 3: The Paper Machine

A paper machine is a trace you run by hand: you play the interpreter and draw each environment as a box. The activity poses CTQs 9 through 12 on this program; draw the two boxes at line P1, resolve each name, and predict P2 before you run the cell.

## 1.4 Reading the Model 3 Cell

Run this cell to check your answers to questions 9 through 12.  This cell holds the canonical `Environment` class; every later cell repeats it so each runs on its own.

### Reading the Code

- The data structure is only `vars` and `parent`: one frame per box, and every method a walk over the chain.
- `define` writes to `self.vars` and never looks at `parent`; `assign` never writes to `self.vars` unless the name is already there.  That difference separates declaring from updating.
- `lookup` walks outward and stops at the first frame with the name.  Shadowing falls out of stopping early.
- Leaving a block is not an operation: the code stops using `block` and Python reclaims it, unless a closure keeps it alive.
- `__repr__` prints the chain outward with `->`.

## 1.5 Try It Yourself: Break the Chain

Break the chain on purpose: run the activity's Try It Yourself cell, then check the notes here. The chain prints as `inner:{} -> global:{'total': 0}` at the start and end; each TODO changes one thing, so run it after each.

## 1.6 Model 4: Read the Class

Read the class as three operations that differ in where they write: `define` writes the current frame only, `lookup` reads up the chain, and `assign` updates the existing binding wherever it lives. Mixing up `define` and `assign` is the most common environment bug.

# Part II: Define, Assign, and Blocks

## 2.1 Model 5: The Four Operations in Practice

`define` is a hotel check-in: it always creates a fresh entry on the current floor, even if a guest with the same name is registered above.  `assign` is the manager walking the floors to hand the existing guest a new key; it never adds an entry.  `assign` always starts at the innermost frame and moves outward.

> Watch out: `define` in place of `assign` silently creates a shadow copy in the inner scope and leaves the outer binding unchanged.  There is no error, only a wrong answer.

| Operation | Method | Scope targeted | Used for |
|-----------|--------|----------------|----------|
| **Define** | `define(name, val)` | current (innermost) only | `let x = ...` declarations |
| **Lookup** | `lookup(name)` | walks outward to root | reading any variable `x` |
| **Assign** | `assign(name, val)` | walks outward, updates first match | bare `x = ...` assignments |
| **Push** | `Environment(parent=e)` | creates a new innermost | entering a block `{ ... }` |

`define` writes to `self.vars` without checking ancestors, so a child silently shadows; `assign` walks first, then writes where the name was first declared. Neither copies a frame, so a change deep inside a block is visible after the block ends.

## 2.2 Blocks Push, Statements Thread

`execute(Block(stmts), env)` creates `child = Environment(parent=env)` and executes the statements against it; `Let` calls `define`, `Assign` calls `assign`, and `Var` calls `lookup`. Does an `if` or `while` body get its own scope? C says yes with braces, Python says no; your language must say something in `SEMANTICS.md`. Thread the correct environment into every recursive `execute` and `evaluate` call, never a global.

## 2.3 Model 6: Blocks, Loops, and Per-Iteration Scope

When a loop body gets a fresh scope per iteration, a variable declared in one iteration is invisible to the next and gone after the loop. The activity's cell simulates a `while` loop that pushes a child environment per iteration; if the body used `define` for `n` instead of `assign`, the outer `n` would never decrease.

### Reading the Code

- `loop_env` is rebuilt inside the `while`, once per iteration.  Move it above the loop and every iteration shares one frame.
- `n` is updated with `assign`, so the write reaches `glob` and the loop can end; `t` is created with `define`, so it vanishes each iteration.  Swap them and you get an infinite loop.
- The final lookup of `t` raising `NameError` proves per-iteration scope worked.

### Try It Yourself

Decide the per-iteration question for your own language and prove it with the environment.  Expected output: `[0, 1, 2]` then `[2, 2, 2]`.  If you have seen `[2, 2, 2]` before, that is the point.

## 2.4 Model 12: A Linked List of Dictionaries

The fix is one dictionary per scope with a link to the scope around it, a linked list:

```text
self.scope --> [ x: 10 ]          the block's scope
                  |  parent
                  v
               [ x: 1, y: 20 ]    the global scope
```

Lookup checks the first dictionary, then follows the links outward, stopping at the first match.  `let x = 1;` defines `x` in the current scope; `x = 1;` walks outward and updates the `x` it finds.  Entering a block pushes a new `Scope` onto the front of the list; leaving moves back to its parent.

Run the Model 12 cell in the activity, then read the trace:

```text
let x = 1;        global: x=1
let y = 2;        global: x=1, y=2
{                 push:   block: (empty) -> global: x=1, y=2
let x = 10;       block: x=10 -> global: x=1, y=2       define in the block
y = 20;           block: x=10 -> global: x=1, y=20      y is not in the block, so walk out
print x + y;      x found in block, y found in global:  30
}                 pop:    global: x=1, y=20
print x + y;      the inner x is gone:                  21
```

- `Scope` is `Environment` by another name; `statement` handles `{` with a recursive call, so nested blocks work; nothing deletes the inner dictionary, the parser stops pointing at it.

---

# Self-Paced Extensions: Environments

Nothing in class assumes these; each is a model you run on your own.  The closure extensions are in [Part 2]({{ site.baseurl }}/Tutorials/ScopeClosures).

# Extension: Define When You Meant Assign (self-paced)

> Nothing in class assumes it.  Read it the first time a loop in your interpreter never terminates.

**Intuition for Model 8:** A `define` inside a loop body writes a fresh binding into the body's frame each time around.  The outer counter is never touched, so it never changes.  This model shows that bug in slow motion.

## Model 8: Define When You Meant Assign

The most common environment bug is quiet: updating a loop counter needs `assign`, not `define`. The code runs, but the outer counter never changes, so the loop runs forever. With `assign`, the counter would reach 0 after three iterations; Model 6 shows that working version.

<!-- run: id=cs374-liascript-scope-chains-11 viz=env -->
```python
# --- The canonical Environment class from Model 3 (repeated so this cell
# --- runs on its own; each cell in this tutorial is self-contained).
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

# Buggy version: define creates a fresh inner binding each iteration
print("=== Buggy: define instead of assign ===")
glob2 = Environment()
glob2.define('counter', 3)
# Simulate 3 iterations but outer counter never changes
for i in range(1, 4):
    body_env2 = Environment(parent=glob2)
    body_env2.define('counter', glob2.lookup('counter') - 1)
    print(f"  iter {i}: inner counter={body_env2.lookup('counter')}, "
          f"outer counter={glob2.lookup('counter')}")
print(f"  outer counter at end = {glob2.lookup('counter')}")  # still 3!
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-11) <!-- code-viz link -->

### Critical Thinking Questions

29.  Why does `body_env2.define('counter', ...)` leave `glob2`'s binding unchanged, even though `glob2` is the parent?
30.  Suppose a student writes `let x = 1` inside a `while` loop, intending to update `x` each iteration. What happens, and what error would you report?
31.  If `assign` cannot find the variable anywhere, should that be a `NameError` (strict) or auto-declare it globally (permissive)? Name one language for each.

---

# Extension: A Three-Level Environment Chain Trace (self-paced)

> Nothing in class assumes it.  It is the closest rehearsal for the lab's paper trace.

**Intuition for Model 9:** The chain is fixed by where code appears in the source, not by who called it: a three-level nest stacks three frames in source order, and lookup searches innermost first. The tracer prints every hop.

> Watch out: lexical scope follows the source structure; dynamic scope follows the call stack. Your class is lexical because the parent is set at block entry. Set it from the call stack and your language silently becomes dynamically scoped.

Before you run the cell, trace line INNER by hand: `x` is found in `global` after 3 hops, `y` in `mid-block` after 2, and `z` and `w` in `inner-block` after 1 each, for 7 hops and a result of 721. Check both against the trace output.

## Model 9: A Three-Level Environment Chain Trace

No new code is needed.  Your canonical `lookup` already carries the tracer (`trace=True`), and this model is where it earns its keep.  The cell builds a three-level program and prints a full trace of every lookup at line INNER, showing which environment satisfied each one.  Extend it to trace lines MID and OUTER.

<!-- run: id=cs374-liascript-scope-chains-12 viz=env -->
```python
# --- The canonical Environment class from Model 3 (repeated so this cell
# --- runs on its own; each cell in this tutorial is self-contained).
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

# Three-level program:
#   let x = 1; let y = 2;
#   { let y = 20; let z = 30;
#     { let z = 300; let w = 400;
#       print x + y + z + w; }    <-- line INNER
#     print x + y + z; }          <-- line MID
#   print x + y;                  <-- line OUTER

glob = Environment(name="global")
glob.define("x", 1)
glob.define("y", 2)

mid = Environment(name="mid-block", parent=glob)
mid.define("y", 20)
mid.define("z", 30)

inner = Environment(name="inner-block", parent=mid)
inner.define("z", 300)
inner.define("w", 400)

print("=== Trace at INNER ===")
result_inner = (inner.lookup("x", trace=True) +
                inner.lookup("y", trace=True) +
                inner.lookup("z", trace=True) +
                inner.lookup("w", trace=True))
print(f"  INNER result: {result_inner}")   # 1+20+300+400 = 721

# Confirm w is not visible at MID (or OUTER):
print("\n=== Checking visibility of w at MID ===")
try:
    mid.lookup("w", trace=True)
except NameError as e:
    print("  As expected:", e)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-12) <!-- code-viz link -->

### Reading the Code

- Three frames, three groups of `define` calls at different depths, and every printed lookup reports the hop count that found it.  Read the hop count as the cost of a name: a variable two blocks out costs two pointer follows on every use.
- `x` is found in the global frame from all three depths.  `z` resolves to a different value depending on where you stand.  Same name, same program, three answers, all correct.
- The `w` lookup from MID raising `NameError` is the containment check.  Inner names are invisible from outside, and that property is what makes blocks safe to nest.

### Critical Thinking Questions

32.  At line INNER, how many environment hops do all four lookups together require?  Count from the trace output.  Could you reduce this count without changing semantics?  (Hint: think about which variable is looked up most often in a real program.)
33.  The trace shows that `y` resolves to 20 at INNER (found in `mid-block`) rather than 2 (in `global`).  This is shadowing.  Now suppose your language also has a keyword `outer` that explicitly requests the enclosing scope's binding, skipping the innermost match.  How would you modify `lookup` to support `outer.y` vs. `y`?
34.  At line OUTER, `w` and `z` are gone.  Is this a scope end, a lifetime end, or both?  Can you construct a scenario in a language with closures where the lifetime of a binding outlives its lexical scope?  (You do not need to implement this; describe it.)

---

# Extension: Variable Storage, A Step-by-Step Trace (self-paced)

> Nothing in class assumes it.  Work it before you wire the `Environment` class into your interpreter.

## Model 10: Dictionary-Based Environment, Walking Through Every Operation

Before you wire the `Environment` class into your interpreter, trace every environment operation on one concrete program.  This model runs that program step by step and prints the state of every dictionary at each moment.  The goal is to predict the chain's exact contents at any point in any program, without running it.

The program to trace:

```
let total = 0;
let n = 5;
{
    let i = 1;
    total = total + i;       # prints: total=1 after first iteration
}
print total;
```

Before you run the trace, predict the chain's contents after each of these moments: both `let` statements, block entry, `let i = 1`, the assignment `total = total + i`, and block exit.

The class itself contains nothing new; this model is pure rehearsal.  Run the trace and check each printed state against your prediction.

<!-- run: id=cs374-liascript-scope-chains-13 viz=env -->
```python
# --- The canonical Environment class from Model 3 (repeated so this cell
# --- runs on its own; each cell in this tutorial is self-contained).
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

def trace_program():
    print("=== Step-by-step environment trace ===\n")

    glob = Environment(name="global")     # Step 1: create global environment
    print(f"Start:                  {glob}\n")

    glob.define("total", 0)               # Step 2: let total = 0
    print(f"After 'let total = 0':  {glob}\n")

    glob.define("n", 5)                   # Step 3: let n = 5
    print(f"After 'let n = 5':      {glob}\n")

    inner = Environment(parent=glob, name="inner")   # Step 4: enter inner block
    print(f"Enter block:            {inner}\n")

    inner.define("i", 1)                  # Step 5: let i = 1
    print(f"After 'let i = 1':      {inner}\n")

    # Step 6: total = total + i  (lookup total and i, assign to total)
    inner.assign("total", inner.lookup("total") + inner.lookup("i"))
    print(f"After 'total = total+i': {inner}\n")

    # Step 7: exit inner block (discard inner)
    print(f"Exit block:             {glob}\n")

    # Step 8: print total
    print(f"print total -> {glob.lookup('total')}\n")

    # Step 9: demonstrate NameError after block exits
    try:
        glob.lookup("i")
    except NameError as e:
        print(f"lookup 'i' after block: {e}  (correct: 'i' is gone)\n")

trace_program()
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-scope-chains-13) <!-- code-viz link -->

### Critical Thinking Questions

35.  In Step 6 of the trace (`total = total + i`), the lookup for `total` walks to the global environment, and the assign also updates the global.  Walk through the `assign` method step by step to show exactly why `inner.assign("total", 1)` updates `glob.vars["total"]` rather than creating a new `inner.vars["total"]`.

36.  The `__repr__` method prints the chain as `inner:{...} -> global:{...}`.  After Step 6, what does the full chain print?  Write it out before running the code, then confirm.

37.  Extend the cell with a shadowing experiment: `outer` holds `x = 10`, and its child `inner2` holds its own `x = 99`.  `inner2.assign("x", 42)` updates the inner binding, because that is the first match on the walk.  With `inner2.define("x", 42)` instead, what would `inner2.lookup("x")` and `outer.lookup("x")` return?  State the `define`/`assign` difference in one sentence.

---

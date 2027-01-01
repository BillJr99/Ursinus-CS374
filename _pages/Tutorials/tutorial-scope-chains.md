---
layout: textbook
permalink: /Tutorials/ScopeChains
title: "CS374: Scope Chains and Closures, a Worked Tutorial"
info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Implement an `Environment` class as a chain of dictionaries linked by parent pointers, and explain why a flat dictionary cannot model nested scope"
    - "Trace the four environment operations (`define`, `lookup`, `assign`, and scope entry/exit) on a program with nested blocks, and predict the value printed at each point in a program with shadowed names"
    - "Define a closure as a pair of code and its defining environment, and explain why a language with first-class functions and static scope needs it"
    - "Trace environment diagrams for closure creation and invocation, identifying captured variable bindings and parent environment pointers"
    - "Add `lambda` to a small Scheme, using a scope chain for its parameters"
tags:
  - scope
  - closures
  - tutorial
---

# Tutorial: Scope Chains and Closures, Worked

## Learning Goals

This is the worked companion to the [Scope Chains and Closures activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scope-chains.md).  The activity keeps the in-class sequence and the small checks; this tutorial carries the full explanations and line-by-line readings.  The five objectives in the front matter are the learning goals.

## How to Use This Tutorial

Work Parts I through V of the activity in class.  Then read the matched section here when a model feels thin, and work the extensions on your own.  Each section names the activity model it explains.

---

# Part I: The Environment Chain

## 1.1 One Dictionary Cannot Shadow

A single flat dictionary makes every variable global: a block that declares `x` overwrites any outer `x` for good, and nothing goes away when the block ends.  The fix mirrors the source text: one dictionary per scope, each holding a pointer to its parent.  Entering a block creates a child environment; leaving it returns to the parent and the child's bindings vanish.  An inner binding that hides an outer one shadows it.

Lookup walks the chain: check the current environment, then the parent, until the root; past the root is a name error.  That walk is static scope in code.

## 1.2 The Sticky-Note Picture

Global bindings live on the page; each inner block adds a sticky note on top.  You read the top note first, then the page under it.  When the block ends, you peel the note off and anything it covered is visible again.  The analogy stops at one point: a real note covers everything under it, but an environment hides only the names it defines.

## 1.3 Model 3: The Paper Machine

A paper machine is a trace you run by hand: you play the interpreter and draw each environment as a box.  The activity shows the program (block braces create scopes).

The activity poses CTQs 9 through 12 on this program.  Draw the two boxes at line P1, resolve each name by walking the chain, and predict P2 before you run the cell.

## 1.4 Reading the Model 3 Cell

Run this cell to check your answers to questions 9 through 12.  This cell holds the canonical `Environment` class; every later cell repeats it so each runs on its own.

### Reading the Code

- The data structure is only `vars` and `parent`: one frame per box, and every method a walk over the chain.
- `define` writes to `self.vars` and never looks at `parent`; `assign` never writes to `self.vars` unless the name is already there.  That difference separates declaring from updating.
- `lookup` walks outward and stops at the first frame with the name.  Shadowing falls out of stopping early.
- Leaving a block is not an operation: the code stops using `block`, and Python's garbage collector reclaims it.  A closure created inside can keep the environment alive after the block's scope ends.
- `__repr__` prints the chain outward with `->`.

## 1.5 Try It Yourself: Break the Chain

Break the chain on purpose and watch which operation notices.  Run the Try It Yourself cell in the activity, then check the notes here.  The chain prints as `inner:{} -> global:{'total': 0}` at the start and end; each TODO changes one thing, so run the cell after each.

## 1.6 Model 4: Read the Class

Read the class as three operations that differ in where they write.  `define` writes to the current frame only; `lookup` reads, asking each frame up the chain; `assign` updates the existing binding wherever it lives and never creates a duplicate.  Mixing up `define` and `assign` is the most common environment bug.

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

`define` writes to `self.vars` without checking ancestors, so a child silently shadows.  `assign` walks first, then writes where the name was first declared.  The demo runs the same two-line program twice, once with each; after the `define` run `inner` holds its own `x`, and after the `assign` run `inner2` is empty and `outer2`'s `x` changed.  Neither operation copies a frame, so a change deep inside a block is visible after the block ends.

## 2.2 Blocks Push, Statements Thread

`execute(Block(stmts), env)` creates `child = Environment(parent=env)` and executes the statements against it.  `Let` calls `define`; `Assign` calls `assign`; `Var` calls `lookup`.  Conditionals and loops then inherit a design decision: does an `if` or `while` body get its own scope?  C says yes with braces, Python says no.  Your language must say something, in `SEMANTICS.md`.

> Watch out: every recursive call to `execute` or `evaluate` must receive the correct environment as an argument, never through a global.  If variables resolve to wrong values inside blocks, first check that the right environment is threaded through every call.

## 2.3 Model 6: Blocks, Loops, and Per-Iteration Scope

When a loop body gets a fresh scope per iteration, a variable declared in one iteration is invisible to the next and gone after the loop.  The activity's cell simulates a `while` loop where each iteration pushes a child environment.  If the body used `define` for `n` instead of `assign`, the outer `n` would never decrease and the loop would never end.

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

- `Scope` is the same idea as `Environment`: a dictionary and a parent link.
- `statement` handles `{` with a recursive call per statement, so nested blocks work with no extra code.
- Nothing deletes the inner dictionary; the parser stops pointing at it.

# Part III: Closures, the Problem and the Mechanism

A language has **first-class functions** when a function is an ordinary value: stored, passed, returned.  It has static scope when a name refers to the variable declared where the function was written.  Together, a function can escape the scope where it was born; to keep working it carries that scope with it.  The bundle of code plus captured environment is a closure.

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

A function defined inside another function keeps reading the variables of its birth environment after the enclosing function returns.  A contractor trained in your workshop still knows its tools after the workshop closes; a closure carries a live link, not a memory.

Run the `make_adder` cell in the activity.  By the lifetime rules, `make_adder`'s local scope should die at `return` and take `n` with it, yet `add5` still finds `n = 5`.  A function value is a **closure**, a pair of `(code, defining_environment)`.  When Python created `adder`, it captured the environment where `n` was bound, and that environment survives because the closure points to it.  Lifetime follows reachability.

Calling a closure creates a fresh environment for the parameter (`x = 10`) whose parent is the closure's captured environment (where `n = 5`), not the caller's.  That parent choice is static scoping enforced at runtime, and it is the whole difference between lexical and dynamic scope.

> **CTQ 5.2** After `add5 = make_adder(5)` and `add10 = make_adder(10)`, how many `make_adder` environments exist at once?  What does each captured pointer tell you about whether closures copy or reference?
>
> **CTQ 5.3** In the lambda calculus, `(λn. λx. x + n) 5` reduces by substitution.  Closures are an implementation strategy for what substitution specifies.  Why might an interpreter prefer environments over literal substitution for large bodies?

## 3.3 Closures Capture, Not Copy

A closure holds a live reference to a binding; any change after the closure is created is visible through it.  A security camera pointed at a shelf, not a photograph: the feed shows whatever is there now, and a closure can also write through `nonlocal` or a mutable cell.

> **Watch out!**  A closure does not copy the value at creation; it captures a reference to the binding.  If the variable changes, the closure sees the new value.

Run the capture cell in the activity (CTQ 5.4).  Then:

> **CTQ 5.5** `make_counter` has two closures (`increment` and `reset`) sharing one captured environment.  Draw the diagram.  Which arrow makes them share state?

### Reading the Code

- The first block reassigns the captured variable after the closure is built, and the closure reports the new value: capture by reference.
- `get_x_snapshot(val=x)` evaluates `x` once at definition and stores it in `val`; it is not a closure over `x`.
- Two functions closing over one binding is how you get an object with two methods.

# Part IV: Functions in Our Scheme

Here is the Scheme from *From Calculator to Scheme* again.  Three things changed: `symbols` became a chain called `Env`, `evaluate` takes the environment it is working in, and `lambda` makes a `Closure`, which a call turns into a new scope.

Run the Scheme cell in the activity, then read the trace:

```text
evaluate(add3)     finds a Closure in the global scope: params (b), and env = the scope from (adder 3)
call_env           [ b: 4 ] -> [ a: 3 ] -> [ global ]
evaluate (+ a b)   + walks all the way out to global; a is one link out; b is right here    -> 7
```

The Team Language Project's Interpreter starter's `scheme.c` does the same thing in C.

# Part V: Two Ways to Get What the Calculus Lacks

In *Lambda Calculus II* you derived **Z** and **Y** and used **Z** to make a function call itself with no name in the term.  Nothing was captured and nothing was mutated; there was only application and substitution.

A closure is the opposite: it gets its power from holding a *binding*, and `set!` from writing to that binding.  The counter remembers because the frame outlived the call and because somebody could change it.  The two mechanisms are unrelated, yet both buy the same missing thing: the calculus gives no way to refer back to something, and the combinator buys self-reference without names while the closure buys names that persist without a global.

When `Fun` runs, the function's own name is not in `env` yet, so a closure cannot capture it.  The fix is to reach into the captured environment afterward and point the name at the closure, called *tying the knot*.  It is the mutation-based answer to what **Y** solves without mutation.  Most real languages pick the knot.

## Model 7: Choose Your Mechanism

> **CTQ 7.1** Scheme ships both mechanisms.  Write `factorial` twice, once with `define` and a self-reference, once with **Z** and a generator.  Which would you hand a first-year student, and which would you rather implement?
>
> **CTQ 7.2** Tying the knot creates a cycle: an environment holds a closure whose captured environment is that same environment.  **Z** creates no cycle.  What does that difference cost a garbage collector?
>
> **CTQ 7.3** A memoized function keeps a cache in a captured binding, so it mutates on every miss.  Could you memoize a **Z**-built function without mutation?  If not, what would have to change?

---
layout: assignment
permalink: /Assignments/EnvironmentsLab
title: "CS374: Principles of Programming Languages - Lab: Environments and Scope"

info:
  coursenum: CS374
  purpose: "To build the scope table an interpreter uses for nested scopes, individually or with a partner."
  tilt:
    task: "Individually or with a partner, fill in the define, lookup, and assign methods of a provided Environment class."
    criteria: "I grade a scope table that passes the six provided tests and a short prediction of a scope trace made before you run it.  The full breakdown is in the rubric below."
  points: 15
  goals:
    - To implement a scope table with parent chaining that supports nested scopes and shadowing
    - To distinguish definition (creating a name in the current scope) from assignment (updating the nearest enclosing binding)
  rubric:
    - weight: 66.5
      description: "The Scope Table (Goals 1, 2)"
      preemerging: define, lookup, and assign are missing, or lookup never consults an enclosing scope
      beginning: lookup walks the chain, but define and assign are conflated, so an inner assignment creates a new binding instead of updating the outer one
      progressing: define and assign are distinguished and shadowing works, but assigning to an undefined name does not raise LangNameError, or a test among 1 through 6 still fails
      proficient: define writes only into the current scope, lookup walks the chain to any depth, assign updates the nearest enclosing binding and raises LangNameError naming the variable when no binding exists, and tests 1 through 6 all pass
    - weight: 28.5
      description: "Predicting the Scope Trace (Goal 2)"
      preemerging: No predictions are written, or they were written after the run
      beginning: Predictions are written, but more than two of the six are wrong and no miss is explained
      progressing: All six predictions are written before the run, and each miss is noted, but at least one explanation does not name the rule that was misapplied
      proficient: All six predictions are written before the run, and every miss is explained by naming the rule misapplied (define versus assign, or the scope where a lookup starts)
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Binding, Scope, and Environments Activity"
      rlink: "Activities/liascript-bindingscope.md"
      liapage: true
    - rtitle: "Optional Extensions to the Environments Lab (no points)"
      rlink: "../Tutorials/EnvironmentsExtensions"

tags:
  - interpreter
  - scope
  - languages
  - lab

---

In this lab you build one data structure: a **scope table**, a class named `Environment` that maps names to what they mean, one table per block, each pointing to the block that encloses it.  An interpreter needs it to run a program whose blocks open and close their own scopes, and it is the table your later work on interpretation builds on.

You start from `scope_lab.py`.  Everything is written except three method bodies marked `TODO`; the test file has six tests that turn from `FAIL` to `ok`.

> **Time budget.** About 1.5 to 2 hours: the three method bodies about 1 to 1.5, and the six tests and reflection about 0.5.

**Pair policy.**  You may work in pairs (both submit the same files, name each other, and earn the same grade) or alone.

---

## Before You Start

You need Python 3.10 or newer, the starter [scope_lab.py]({{ site.baseurl }}/files/starters/environments/scope_lab.py), and the tests [test_scope_lab.py]({{ site.baseurl }}/files/starters/environments/test_scope_lab.py).  On Windows, use `python` if `python3` is not found.

> **Do this.**  Make a folder named `cs374-scopes`, download both files, create `notes.md` with your name (and your partner's), and run `python3 test_scope_lab.py`.

> **You should see.**  Six tests marked `FAIL` and `FAILED (failures=6)`.  That list is your to-do list, in order.  You never edit the test file or any code outside the three `TODO` bodies.

---

## The Scope Table

A block can use the names of the blocks around it and hide them with its own.  Each scope needs its own table and a link to the scope that encloses it:

```text
   inner                       outer
+-----------+   _parent    +---------------+   _parent
| x: 51     | -----------> | x: 2, y: 10   | -----------> None
+-----------+              +---------------+
```

Each box is one `Environment`.  Its table is `self._bindings`; its arrow is `self._parent`, which is `None` at the top level.  You write three methods:

| Method | Contract |
|--------|----------|
| `define(name, value)` | Create `name` in *this* scope with `value`.  This shadows any outer binding of the same name. |
| `lookup(name)` | Return the value of the nearest binding of `name`.  If no scope in the chain has it, raise `LangNameError` naming the variable. |
| `assign(name, value)` | Update the nearest binding of `name`.  Never create a binding.  If no scope has it, raise `LangNameError` naming the variable. |

The difference between `define` and `assign` is the difference between `let x = 1;` and `x = 1;`.  `lookup` and `assign` have the same shape, because both walk the chain.

Here is the worked example from the picture.  A `let` is a `define`, and entering a block makes a new `Environment` whose parent is the current one:

```python
outer = Environment()               # the top-level scope
outer.define("x", 2)                # let x = 2;
outer.define("y", 10)               # let y = 10;
inner = Environment(parent=outer)   # {   enter a block
inner.define("x", 51)               #     let x = 51;
inner.lookup("y")                   #     ... y ...
```

The last call walks outward: `inner` has no `y`, so it asks `outer`, which returns `10`.  That is all shadowing is: `inner.lookup("x")` stops at `inner` and never sees the outer `x`.

Fill in the three `TODO` bodies and run the tests.  Tests 1 through 6 cover `define`, `lookup`, and `assign`, including the shadowing program that prints `51`, then `2`, then `11`.

> **If a test fails.**
> - `RecursionError: maximum recursion depth exceeded`: `lookup` called `self.lookup` instead of `self._parent.lookup`.
> - `AttributeError: 'NoneType' object has no attribute 'lookup'`: `lookup` asked the parent without checking that there is one.
> - Test 2 fails on `a name bound to None still counts as bound`: you used `.get` instead of `in`.
> - Test 4 fails on `assign created a new y in the inner scope`: your `assign` wrote into `self._bindings` when the name was not there.  That is the define-versus-assign bug.
> - Test 5 fails with a `KeyError`: `assign` indexed a dictionary instead of raising `LangNameError`.

### Predict the Scope Trace, Then Run It

The test file includes a program of three nested blocks.  Predict it by hand before you run it; this is the graded paper work for the lab.

```text
let x = 1;               # step 1
let y = 10;              # step 2
{                        # step 3   enter block A
    let x = 2;           # step 4   define: shadows the outer x
    y = y + x;           # step 5   assign: no let, so it updates an existing y
    {                    # step 6   enter block B
        x = x * 10;      # step 7   assign
        let z = y;       # step 8   define
        {                # step 9   enter block C
            let y = 0;   # step 10  define: shadows an outer y
            z = z + x;   # step 11  assign
            print y;     # step 12
        }                # step 13  leave block C
        print x;         # step 14
        print z;         # step 15
    }                    # step 16  leave block B
    print x;             # step 17
}                        # step 18  leave block A
print x;                 # step 19
print y;                 # step 20
```

> **Do this.**  Work the program by hand.  In `notes.md` under `Predict the Scope Trace, Then Run It`, write the six values that `print` produces, in order.  Then run `python3 test_scope_lab.py --trace`.  For each value you missed, write one sentence naming the rule you misapplied.

---

## Deliverables

Submit a ZIP with the files below, with your name (and your partner's, if any) at the top of `notes.md`.

| File | What it shows | Rubric row |
|------|---------------|------------|
| `scope_lab.py` | `define`, `lookup`, and `assign` | The Scope Table |
| `test_output.txt`, made with `python3 test_scope_lab.py > test_output.txt 2>&1` (or a screenshot) | all six tests passing | The Scope Table |
| `notes.md`, `Predict the Scope Trace, Then Run It` | six predictions written before the run, and one sentence per miss | Predicting the Scope Trace |

The [optional extensions]({{ site.baseurl }}/Tutorials/EnvironmentsExtensions) earn no points.

---

## Self-Check Before You Submit

- [ ] `python3 test_scope_lab.py` ends in `OK`, and `test_output.txt` holds that run.
- [ ] `define` writes only into the current scope; `assign` never creates a binding.
- [ ] `assign` and `lookup` raise `LangNameError` (not `KeyError`) with the name in the message.
- [ ] `notes.md` has the six predictions.

---

## Reflection Prompts

- What is the observable difference, in one example program, between a language where assignment creates bindings and one where it only updates them?
- Which part of the contract surprised you when you ran the trace, and what did you change in your mental model?
- If you worked in a pair, who did what, and name one thing your partner caught that you would have missed.  If you worked alone, note that instead.

---
layout: assignment
permalink: /Assignments/EnvironmentsLab
title: "CS374: Principles of Programming Languages - Lab: Environments and Scope"

info:
  coursenum: CS374
  purpose: "To build the scope table your interpreter uses for nested scopes, and then to reuse that same table to check a program's types before it runs, individually or with a partner."
  tilt:
    task: "Individually or with a partner, fill in the define, lookup, and assign methods of a provided Environment class, then fill in the type rules for literals, variables, binary operators, and if and while conditions in a provided checker that stores types in that same Environment."
    criteria: "I grade a scope table and a checker that pass the eleven provided tests, a short prediction of a scope trace made before you run it, and four typing rules written on paper.  The full breakdown is in the rubric below."
  points: 15
  goals:
    - To implement a scope table with parent chaining that supports nested scopes and shadowing
    - To distinguish definition (creating a name in the current scope) from assignment (updating the nearest enclosing binding)
    - To reuse the same scope table to check types before a program runs, with positioned errors that name both conflicting types
    - To state typing rules precisely and connect each rule to the code that enforces it
  rubric:
    - weight: 35
      description: "Part 1: The Scope Table (Goals 1, 2)"
      preemerging: define, lookup, and assign are missing, or lookup never consults an enclosing scope
      beginning: lookup walks the chain, but define and assign are conflated, so an inner assignment creates a new binding instead of updating the outer one
      progressing: define and assign are distinguished and shadowing works, but assigning to an undefined name does not raise LangNameError, or a test among 1 through 6 still fails
      proficient: define writes only into the current scope, lookup walks the chain to any depth, assign updates the nearest enclosing binding and raises LangNameError naming the variable when no binding exists, and tests 1 through 6 all pass
    - weight: 15
      description: "Part 1: Predicting the Scope Trace (Goal 2)"
      preemerging: No predictions are written, or they were written after the run
      beginning: Predictions are written, but more than two of the six are wrong and no miss is explained
      progressing: All six predictions are written before the run, and each miss is noted, but at least one explanation does not name the rule that was misapplied
      proficient: All six predictions are written before the run, and every miss is explained by naming the rule misapplied (define versus assign, or the scope where a lookup starts)
    - weight: 35
      description: "Part 2: The Type Rules (Goal 3)"
      preemerging: The type rules are missing, or the checker never rejects an ill-typed program
      beginning: Literals and variables are typed, but the operator rules are missing or crash on programs they should reject
      progressing: Every rule is present, but an error message lacks its position or names only one of the two types, or a test among 7 through 11 still fails
      proficient: Literals, variables, binary operators, and if and while conditions are checked through the Part 1 scope table, an undeclared name is treated as unknown, every error names its line, column, and both types, and tests 7 through 11 all pass
    - weight: 15
      description: "Part 2: Typing Rules on Paper (Goal 4)"
      preemerging: No rules are written, or they contradict the checker
      beginning: Rules are written for literals only
      progressing: Rules cover all four constructs, but at least one rule leaves out a premise the code checks
      proficient: Each of the four constructs has a precise rule (premises above a line and the conclusion below it, or a disciplined if-then sentence), and each rule names the function in scope_lab.py that enforces it
  readings:
    - rtitle: "Binding, Scope, and Environments Activity"
      rlink: "Activities/liascript-bindingscope.md"
      liapage: true
    - rtitle: "Type Systems Activity"
      rlink: "Activities/liascript-types.md"
      liapage: true
    - rtitle: "Core Tutorial: Typing Disciplines, Strong vs. Weak, Static vs. Dynamic, and Gradual Typing"
      rlink: "../Tutorials/TypingDisciplines"
    - rtitle: "Optional Extensions to the Environments Lab (no points)"
      rlink: "../Tutorials/EnvironmentsExtensions"

tags:
  - interpreter
  - scope
  - types
  - languages
  - lab

---

In this lab you build one data structure and use it twice.  It is a **scope table**: a class named `Environment` that maps names to what they mean, one table per block, each pointing to the block that encloses it.  Part 1 maps names to *values*, which is what your interpreter needs to run a program with nested blocks.  Part 2 maps names to *types* to check a program before it runs.  The class does not change, because scope rules and type rules walk the same chain.

You start from `scope_lab.py`.  Everything is written except seven method bodies marked `TODO`; the test file has eleven tests that turn from `FAIL` to `ok`.  Your `Environment` goes into the Interpreter assignment's Step 2c.

**Pair policy.**  You may work in pairs (both submit the same files, name each other, and earn the same grade) or alone.  The Interpreter assignment stays individual.

---

## Before You Start

You need Python 3.10 or newer, the starter [scope_lab.py]({{ site.baseurl }}/files/starters/environments/scope_lab.py), and the tests [test_scope_lab.py]({{ site.baseurl }}/files/starters/environments/test_scope_lab.py).  On Windows, use `python` if `python3` is not found.

> **Do this.**  Make a folder named `cs374-scopes`, download both files, create `notes.md` with your name (and your partner's), and run `python3 test_scope_lab.py`.

> **You should see.**  Eleven tests marked `FAIL` and `FAILED (failures=11)`.  That list is your to-do list, in order.  You never edit the test file or any code outside the seven `TODO` bodies.

---

## Part 1: The Scope Table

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

The test file includes a program of three nested blocks.  Predict it by hand before you run it; this is the graded paper work for Part 1.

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

> **Do this.**  Work the program by hand.  In `notes.md` under `Step 1.4`, write the six values that `print` produces, in order.  Then run `python3 test_scope_lab.py --trace`.  For each value you missed, write one sentence naming the rule you misapplied.

---

## Part 2: Type Checking with the Same Table

A **static type checker** reads the AST and decides whether each operation makes sense before the program runs.  It remembers *types* instead of values, and it has to know each name's type at each point, which is the same question as Part 1.  So it stores types in your `Environment`.

The starter has `LangTypeError`, the class AST, `check`, and `check_stmt`, which opens a child table for each block.  You write the rules for literals, variables, binary operators, and conditions; their `TODO` comments state each rule.

| Rule | What it checks |
|------|----------------|
| Literals | A `Num` literal is `Num`; a `BoolLit` is `Bool`; a `Str` is `Str`. |
| Variables | Look the name up in the type environment.  An undeclared name is `None`, the unknown type, and the rule that reads it skips its check. |
| Binary operators | Arithmetic and comparison need `Num`; equality also allows two `Str`.  The error names the operator's line and column and both types. |
| Conditions | The condition of an `if` or `while` must be `Bool` when its type is known. |

`None` is the *unknown* type.  A rule that compares a type skips its check when either side is `None`.  The checker leaves the error to the evaluator, which reports `Undefined variable` at run time.

Fill in the four `TODO` bodies and run the tests.  Tests 7 through 11 cover the four rules; the last line reads `OK`.

> **If a test fails.**
> - `not written yet: no typing rule yet for Str`: the branch sits below the final `raise`, tests the wrong class, or has no `return`.
> - Test 8 fails on `an undeclared name has the unknown type None`: the `Var` branch let the `LangNameError` escape.  Catch it.
> - Test 9 fails on `must sit at the operator's position`: you raised at an operand's position.  Use the `BinOp`'s `line` and `col`.
> - Test 10 fails on `two Strs may be compared with ==`: the equality family is falling into the `Num` check.  Test for `EQUALITY` first.

### Write the Four Typing Rules on Paper

A **typing rule** has premises and a conclusion.  Write the rule for `+` with the premises above a line and the conclusion below it:

```text
e1 : Num    e2 : Num
--------------------
   e1 + e2 : Num
```

Or as a sentence: *if `e1 : Num` and `e2 : Num`, then `e1 + e2 : Num`*.

> **Do this.**  In `notes.md` under `Step 2.5`, write one rule each for literals, variables, binary operators (one per family), and conditions.  Under each, name the function that enforces it.  Check each rule against its code and fix whichever is wrong.

---

## Deliverables

Submit a ZIP with the files below, with your name (and your partner's, if any) at the top of `notes.md`.

| File | What it shows | Rubric row |
|------|---------------|------------|
| `scope_lab.py` | `define`, `lookup`, and `assign`; the literal, variable, operator, and condition rules | Part 1: The Scope Table; Part 2: The Type Rules |
| `test_output.txt`, made with `python3 test_scope_lab.py > test_output.txt 2>&1` (or a screenshot) | all eleven tests passing | Part 1: The Scope Table; Part 2: The Type Rules |
| `notes.md`, Step 1.4 | six predictions written before the run, and one sentence per miss | Part 1: Predicting the Scope Trace |
| `notes.md`, Step 2.5 | four typing rules, each naming the function that enforces it | Part 2: Typing Rules on Paper |

The [optional extensions]({{ site.baseurl }}/Tutorials/EnvironmentsExtensions) earn no points.

---

## Self-Check Before You Submit

- [ ] `python3 test_scope_lab.py` ends in `OK`, and `test_output.txt` holds that run.
- [ ] `define` writes only into the current scope; `assign` never creates a binding.
- [ ] `assign` and `lookup` raise `LangNameError` (not `KeyError`) with the name in the message.
- [ ] An undeclared name is unknown (`None`), not an error.
- [ ] Every type error names its line, column, and both types.
- [ ] `notes.md` has six predictions and four rules.

---

## Reflection Prompts

- What is the observable difference, in one example program, between a language where assignment creates bindings and one where it only updates them?
- Your checker rejects `while 1 { ... }`, though the evaluator's truthiness rule would happily run it.  Which behavior do you consider correct for the class language, and why?
- If you worked in a pair, who did what, and name one thing your partner caught that you would have missed.  If you worked alone, note that instead.

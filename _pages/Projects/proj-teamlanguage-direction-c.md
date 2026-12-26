---
layout: assignment
permalink: /Projects/TeamLanguageDirectionC
title: "CS374: Principles of Programming Languages - Final Project Direction C: Extend the Interpreter"

info:
  coursenum: CS374
  points: 100
  purpose: "To extend the provided small Scheme in Flex, Bison, and C into a language of your own, and to submit that language as the Team Language Project."
  goals:
    - To read and change the the provided interpreter and its scanner, grammar, and evaluator
    - To add a primitive, new syntax, and a special form, and explain each
    - To carry the project milestones, the proposal, the first draft, and Demo Day
  readings:
    - rtitle: "The Project Language Guide, including the Grammar v0 starter and the feature menu"
      rlink: "../Tutorials/ProjectLanguageGuide"
    - rtitle: "ShipIt Guide: Repo Hygiene, README, Packaging, and Your Portfolio"
      rlink: "../Tutorials/ShipIt"
    - rtitle: "From Calculator to Scheme Activity"
      rlink: "Activities/liascript-calculator-to-scheme.md"
    - rtitle: "Flex and Bison"
      rlink: "../Tutorials/FlexAndBison"
    - rtitle: "C for Flex and Bison"
      rlink: "../Tutorials/CForFlexAndBison"

tags:
  - final-project
  - languages
  - team
---

This page is **Direction C** of the [Team Language Project]({{ site.baseurl }}/Projects/TeamLanguage): extend the provided small Scheme in Flex, Bison, and C. It used to be an anchor on the main page; it now has its own permalink at `/Projects/TeamLanguageDirectionC`, and the main page links here. The milestone timeline, the required scope, how your team works, the proposal and its charter, the sprints, the rubric, Demo Day, and the extensions menu all live on the main page.

---

### Direction C: Extend the Interpreter

Your team may choose to extend the [small Scheme in Flex, Bison, and C]({{ site.baseurl }}/files/starters/interpreter/) as its Team Language Project.  Follow the [Interpreter guide]({{ site.baseurl }}/Projects/TeamLanguageDirectionC) to build and read it, add a primitive, extend the scanner and grammar, and add a special form.  You submit the language your team extends as the final project.  It is graded through the same proposal, project milestones, Demo Day, and rubric as Directions A and B, with no separate Interpreter assignment or submission.

Defend your design choices with the design scorecard: readability, writability, reliability, and implementation cost, including the priorities and sacrifices for each.  Write grammar v0 and the node inventory for the language you extend, and document its rules and your changes in `SEMANTICS.md`.  Add a distinctive feature that meets the required project scope.  Include the same REPL, file-runner, sample programs, tests, language reference, report, and team contribution statements required below.  The guide's exercises help you extend the interpreter; the final submission must meet the project requirements.

Name this direction and the provided Interpreter in your proposal and project README.  Use the guide's build instructions, and document your C implementation's build, run, and test commands in place of the Python examples below.

#### Purpose and Readings

Read the small working interpreter and change its evaluator, scanner, and grammar to see how the pieces of a language fit together.  The steps below ask you to explain the scanner, grammar, and evaluator; add a primitive; add syntax through the scanner and grammar; and add a special form and explain why it cannot be a function.  Use the answers and checks to verify your changes; this work is submitted and graded through the final project.

- [From Calculator to Scheme Activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-calculator-to-scheme.md)
- [Flex and Bison]({{ site.baseurl }}/Tutorials/FlexAndBison)
- [C for Flex and Bison]({{ site.baseurl }}/Tutorials/CForFlexAndBison)
- [Scope Chains and Closures Activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scope-chains.md), the scope chain this interpreter uses
- [Functional Programming in Scheme Activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-functional.md)

In this direction, you extend the Interpreter as your final project.  You read a small working interpreter and change it.  You get a Scheme written in Flex, Bison, and C, about 300 lines in all, and you add to it in three small steps.  Everything is in the [starter kit]({{ site.baseurl }}/files/starters/interpreter/), and nothing depends on any earlier assignment.  This guide has no separate grade, deadline, or submission.  Submit your extended language as the Team Language Project, following its required scope, graded milestones, Demo Day, and rubric.

---

#### Before You Start

You need `flex`, `bison`, `gcc`, and `make`.  On Ubuntu, run `sudo apt update` and then `sudo apt install flex libfl-dev bison gcc make` to install them (`libfl-dev` is the library that `-lfl` links against).  Make a folder named `cs374-interpreter`, and copy the starter kit into it.

---

#### Part 1: Build It, Run It, and Read It

**You write:** `notes.md`.
**You run:** `make`, from inside your folder.

Build it and run the two provided programs.  `make` runs `bison -d parser.y`, `flex scanner.l`, and `gcc`, so you only have to run it again after a change.  The interpreter reads a program from standard input, and it prints the value of each expression at the top level:

```bash
make
./scheme < programs/basics.scm
./scheme < programs/functions.scm
```

> **You should see.**
>
> ```text
> 7
> 9
> (a b c)
> 2
> 120
> 7
> (4 5 6)
> ```

[From Calculator to Scheme](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-calculator-to-scheme.md#7) builds this same evaluator in Python, and [C for Flex and Bison]({{ site.baseurl }}/Tutorials/CForFlexAndBison) covers the C it is written in: structs, `->`, `switch`, and the table of functions.

Read these three files in this order, because each change below touches a different one:

- **`scanner.l`** turns characters into tokens: numbers, symbols, `#t`, `#f`, and parentheses.
- **`parser.y`** turns tokens into Scheme data.  A list in the source becomes a linked list of `Value`s, built with `cons` in the `items` rule.  Scheme code and Scheme data are the same thing, so the parser needs no other structure.  The `program` rule evaluates each item as soon as it is read.
- **`scheme.c`** holds the evaluator.  In `eval`, a number evaluates to itself and a symbol is looked up.  A list is either a special form, which decides for itself what to evaluate, or a call, which evaluates everything and then applies the function.  `lookup` walks a linked list of scopes, and a call makes a new scope whose parent is the scope where the function was created.  That parent link is why `adder` in `functions.scm` works.

**Do this.**  Answer these in `notes.md`.  The answers are short, and each one points you at a part of the code.

1. Trace `(+ 1 (* 2 3))` through `eval`.  Which case handles the outer list, in what order are its parts evaluated, and what does `apply` receive?
2. Why is `if` a special form in `eval`, when `+` is a primitive?  What would go wrong with `(if (= n 0) 1 (fact (- n 1)))` if `if` were a primitive?
3. In `functions.scm`, `add3` is called after `adder` has already returned.  How does `lookup` still find `a`?  Name the two scopes on the chain.

---

#### Part 2: Add a Primitive, `max`

A primitive is a function written in C, and [the table of functions]({{ site.baseurl }}/Tutorials/CForFlexAndBison#enums-switch-and-a-table-of-functions) shows the pattern on another example.  It receives its evaluated arguments as a list, and `first(a)` and `second(a)` read them.  So adding one takes two lines in `scheme.c`: a function next to `prim_add`, and a row in the `PRIMITIVES` table.  Write `prim_max`, which returns the larger argument, and add its row under the name `max`.

```bash
make && printf '(max 3 7)\n(max (+ 5 5) 7)\n' | ./scheme
```

> **You should see.** `7`, then `10`.  The arguments are evaluated before your function runs, which is why `(+ 5 5)` arrives as `10`.

#### Part 3: Add a Shorthand, `'`

Scheme programmers write `'x` for `(quote x)`, and [Step 5: Quote](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-calculator-to-scheme.md#10) explains what `quote` does.  The evaluator already handles `quote`, so this change lives only in the scanner and the grammar.

1. In `scanner.l`, the last rule catches a stray `'` as an error, and it is the only character that rule can still reach.  Replace that rule with one that returns the character:

   ```text
   "'"     { return '\''; }
   ```

2. In `parser.y`, add a rule to `datum` that builds the same list the long form would build:

   ```text
   | '\'' datum   { /* TODO: $$ is the list (quote <datum>), built with cons, make_symbol, and nil */ }
   ```

```bash
make && printf "'(a b c)\n(car '(1 2))\n" | ./scheme
```

> **You should see.** `(a b c)`, then `1`.

#### Part 4: Add a Special Form, `cond`

[Step 4: If](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-calculator-to-scheme.md#9) shows why `if` is a special form, and `cond` has to be one for the same reason: a call would evaluate every clause, and `cond` must evaluate only the one it chooses.  It looks like this:

```text
(cond (test1 expr1) (test2 expr2) ...)
```

Add it to `eval` in `scheme.c`, next to `if`.  Here is the algorithm, and `x->cdr` is the list of clauses:

```text
for each clause c in x->cdr:
    if is_true(eval(first(c), env)):
        return eval(second(c), env)
report an error, with die, that no clause matched
```

```bash
make && printf '(define sign (lambda (n) (cond ((< n 0) -1) ((= n 0) 0) (#t 1))))\n(sign -5)\n(sign 0)\n(sign 9)\n' | ./scheme
```

> **You should see.** `-1`, `0`, and `1`.  Then run the two provided programs again, and confirm their output has not changed.

---

#### Carry This Into Your Project

Keep `notes.md` and the interpreter with your three changes in your team's project repository.  Use `make clean` to remove build products before packaging your `cs374-interpreter` folder.  Continue from these changes toward your team's language design and the Team Language Project requirements; completing this guide alone does not complete the project.

#### Self-Check Before You Continue

- [ ] `make clean && make` shows no warnings.
- [ ] `max`, `'`, and `cond` work.
- [ ] Both provided programs give the same output as before your changes.

#### Reflection Prompts

- Each change touched a different file.  How did you decide where each one belonged?
- `'` needed no change to `eval`.  What does that tell you about the difference between syntax and meaning?

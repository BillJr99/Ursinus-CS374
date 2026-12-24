---
layout: assignment
permalink: /Assignments/ParserProblems
title: "CS374: Principles of Programming Languages - Written Problems: The Parser"

info:
  coursenum: CS374
  points: 25
  purpose: "To check, on paper, the bottom-up half of parsing: FIRST sets, one LR(1) closure, a shift-reduce trace, a conflict found and named, static and dynamic scope traced on one program, and one typing question."
  tilt:
    task: "Answer six problems by hand: the FIRST sets of a grammar, one LR(1) closure, a shift-reduce trace, a conflict in a small grammar, a scope trace under both rules with drawings, and one typing derivation."
    criteria: "I grade each problem on correct steps, a correct result, and the reasons for one step. The rubric below spells out the four levels."
  goals:
    - To compute FIRST sets for a small grammar
    - To compute one LR(1) closure by hand
    - To trace a shift-reduce parse from a table
    - To find and name a shift-reduce or reduce-reduce conflict
    - To trace one program under static and dynamic scope, with environment drawings
    - To derive the type of one expression and say where a checker would stop
  rubric:
    - weight: 100
      description: "Written Problems: The Parser (Goals 1 to 6)"
      preemerging: Fewer than four problems are attempted, or the answers are results with no steps shown
      beginning: The FIRST sets are incomplete, the closure is a single pass, or the scope trace uses one environment for both rules
      progressing: All six problems are answered with steps, but one or two reasons are missing or restate the question
      proficient: Every problem shows its steps and a one-sentence reason for one named step; the closure is closed under the prediction rule; the conflict is named by its two items and its token; the two scope traces differ, with a drawing for each; and the typing derivation names the rule at each line
  readings:
    - rtitle: "Parsing, Part 2 Activity: shift-reduce parsing and a table built by hand"
      rlink: Activities/liascript-parsing2.md
      liapage: true
    - rtitle: "Building an LR Parser from the Grammar Up Tutorial"
      rlink: ../Tutorials/LRConstruction
    - rtitle: "Binding and Scope Activity"
      rlink: Activities/liascript-bindingscope.md
      liapage: true
    - rtitle: "Environments and Type Checking"
      rlink: ../Assignments/EnvironmentsLab

tags:
  - parser
  - written
  - scope

---

This set is 25 of the 100 points of the [Parser]({{ site.baseurl }}/Assignments/Parser) assignment. Work alone, in writing, about 90 minutes. Write the steps, not only the answer: for each problem, add one sentence saying why a step is allowed. Typed or handwritten, both fine. Nothing here runs.

**Tools.** Work alone, no AI for the answers. I may ask you to explain one in the [one-on-one interview]({{ site.baseurl }}/Assignments/Interview).

---

## Problem 1: FIRST sets

Compute FIRST for every nonterminal:

```text
0  S' -> E
1  E  -> E + T
2  E  -> T
3  T  -> T * F
4  T  -> F
5  F  -> num
6  F  -> ( E )
```

Show the sweep: write the sets after each pass until nothing grows. Then say why pass order matters, and what one pass in production order would miss.

**Why this step:** name the production that carries a terminal into `T` from `F`, and say what would be missing without it.

## Problem 2: One LR(1) closure

Compute the closure of `[S' -> . E, $]` for the grammar in Problem 1. Write the items and say how many passes you needed. Use the lookahead rule: when the dot is before a nonterminal `B` in an item with lookahead `a`, add every `B` production at the front with each terminal that can follow `B` here.

**Why this step:** name one item whose lookahead is not `$`, and say where that lookahead came from.

## Problem 3: Shift-reduce trace

Using this table, trace the parse of `num * num + num`. Write three columns: the stack, the remaining input, the action.

```text
state   num    +    *    $
0       s4
1              s5        acc
2              r2   s6   r2
3              r4   r4   r4
4              r5   r5   r5
5       s4
6       s4
7              r1   s6   r1
8              r3   r3   r3

GOTO, from state 0:  E -> 1   T -> 2   F -> 3
```

Productions: 1 `E -> E + T`, 2 `E -> T`, 3 `T -> T * F`, 4 `T -> F`, 5 `F -> num`.

**Why this step:** find the row where the tree for `num * num` is complete, and say what the stack holds there.

## Problem 4: A conflict, found and named

The grammar `E -> E + E | E * E | num` is ambiguous. Find the conflict: name the state, the token, the two items that disagree, and whether it is shift-reduce or reduce-reduce. Then name the fix, and say what the fix does to the language.

**Why this step:** quote both items in the `[A -> x . y, a]` form, and say which one wants to shift and which wants to reduce.

## Problem 5: Static and dynamic scope, traced

Trace this program twice, under static and under dynamic scope. Draw the environment chain at line `P1` for each rule, then write the printed values.

```text
let x = 10;
let f = fun _ -> x;
let g = fun _ -> { let x = 99; f(0); };
print g(0);        # line P1
```

Say what the free variable is, and why the two rules disagree only about it.

**Why this step:** name the binding each rule walks to, and say which environment the walk ends in.

## Problem 6: One typing question

Derive the type bottom-up, one line per subexpression, naming the rule used. The type environment starts empty. Types are `Int` and `Bool`; comparison yields `Bool`, arithmetic `Int`, both branches of an `if` must agree, and `let` extends the environment.

```text
let x = 2 in if x < 5 then x + 1 else 0
```

Then do the same for `let x = 2 in if x then x + 1 else 0`, and say which line the checker stops at and which premise fails.

**Why this step:** name the rule that fails, and say what a dynamic language would do instead at run time.

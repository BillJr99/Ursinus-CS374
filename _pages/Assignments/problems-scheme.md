---
layout: assignment
permalink: /Assignments/SchemeProblems
title: "CS374: Principles of Programming Languages - Written Problems: Scheme"

info:
  coursenum: CS374
  points: 25
  purpose: "To check, in writing, the Scheme ideas the programming assignment asks you to write: substitution, recursion, folds, functions as values, and purity."
  tilt:
    task: "Answer six problems by hand: two substitutions, one recursion trace, one loop rewritten as a fold, one question about higher-order types, and one purity judgement with a proof by replacement."
    criteria: "I grade each problem on correct steps, a correct result, and the reasons you give for one step. The rubric below spells out the four levels."
  goals:
    - To evaluate a Scheme call by substituting arguments into a body
    - To trace a recursive list function call by call and name its base case
    - To rewrite an imperative loop as a fold over a list
    - To state the type of a higher-order function in words
    - To decide whether a function is pure and prove the answer by replacement
  rubric:
    - weight: 95
      description: "Written Problems: Scheme (Goals 1 to 5)"
      preemerging: Fewer than four problems are attempted, or the answers are results with no steps shown
      beginning: The substitutions are incomplete, the trace loses the base case, or the fold still carries an index variable
      progressing: All six problems are answered with steps, but one or two reasons are missing or restate the question
      proficient: Every problem shows its steps and a one-sentence reason for one named step; the fold has no loop variable, the purity proof uses replacement rather than assertion, and the higher-order type is stated in words
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Functional Programming in Scheme, Part 2 Activity"
      rlink: Activities/liascript-scheme.md
      liapage: true
    - rtitle: "Functional Programming and Higher-Order Functions Activity"
      rlink: Activities/liascript-functional.md
      liapage: true
    - rtitle: "Scheme Essentials Tutorial"
      rlink: ../Tutorials/SchemeEssentials

tags:
  - scheme
  - written
  - functional

---

Scheme 1: List Recursion is 45 points and Scheme 2: Functions as Values and an Evaluator is 30 points; this set is 25 points, due with Scheme 2: 100 in all. Work alone, in writing, about 90 minutes. Write the steps, not only the answer: for each problem, add one sentence saying why a step is allowed. Typed or handwritten, both fine. Nothing here runs.

> **Time budget.** About 90 minutes: six paper questions, roughly 15 minutes each.

**Tools.** Work alone, no AI for the answers. I may ask you to explain one in the [one-on-one interview]({{ site.baseurl }}/Assignments/Interview).

---

## Problem 1: Evaluate by substitution

Evaluate each expression by substituting the argument into the body, one step per line. Write the substitution you perform, not only the number you reach.

```scheme
((lambda (x) (+ x 7)) 5)

((lambda (y) (* y y)) (+ 1 2))
```

**Why this step:** for each expression, name the substitution and say in one sentence what makes it legal, given that the parameter appears twice in the second body.

## Problem 2: Trace the recursion

Trace `(sumlist '(3 1 4))` for this function, which you wrote in the assignment:

```scheme
(define (sumlist L)
  (if (null? L)
      0
      (+ (car L) (sumlist (cdr L)))))
```

Write one line per call: the argument `L`, the value returned, and which branch fired. Then answer in one sentence what the base case returns and why the recursion reaches it.

**Why this step:** name the line where a call stops growing and say what guarantees it.

## Problem 3: Rewrite the loop as a fold

Rewrite this loop, which multiplies every number in a list into an accumulator, as a fold with no index and no assignment:

```scheme
(define (product L)
  (let ((acc 1))
    (for-each (lambda (x) (set! acc (* acc x))) L)
    acc))
```

Write the replacement as a call to `foldl` or `foldr` (or `reduce`, if you say which), and give the two-argument combining function and the seed. Then evaluate your version on `'(2 3 4)` and write the intermediate values of the accumulator at each step.

**Why this step:** say in one sentence what the seed stands for and why that value is the right one for multiplication.

## Problem 4: Higher-order types in words

State the type of each function in words, naming the types of the arguments and the result. Do not write a programming-language type syntax; describe it.

```scheme
(define (apply-twice f x) (f (f x)))

(define (compose f g) (lambda (x) (f (g x))))
```

Then write one sentence saying what the two types have in common, and one about where the difference shows up when you call them.

**Why this step:** point at the position in the type where a function itself is an argument, and say what that position forces the caller to supply.

## Problem 5: Pure or not, and why

Decide whether each function is pure. For each, give a proof by replacement: either show that the call can be replaced by its result anywhere in a program without changing the program's behaviour, or show one expression where the replacement changes the behaviour.

```scheme
(define (f x) (+ x 1))

(define (g x) (begin (display x) (+ x 1)))

(define (h x) (let ((n 0)) (set! n (+ n x)) n))
```

**Why this step:** for the one you call impure, name the effect that survives the replacement and say which part of the body produces it.

## Problem 6: Which paradigm, and why

In three to five sentences, compare the functional paradigm with the imperative paradigm on one task: keeping a running total over a list. Use Problem 3 as the functional side and the `let`/`for-each` version as the imperative side. Say what each version asks the reader to track, and state one situation where the imperative version is the better fit. Take a position and defend it.

**Why this step:** end with one sentence that says what would change your mind.

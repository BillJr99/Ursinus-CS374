---
layout: assignment
permalink: /Assignments/SchemeEvaluator
title: "CS374: Principles of Programming Languages - Scheme 2: Functions as Values and an Evaluator"

info:
  coursenum: CS374
  purpose: "To compose functions and pass them as values, including building a fold that takes its operator as a parameter, and then to write a closure and a recursive evaluator over a nested-list expression tree, the same structure the parser you write later in this course produces."
  tilt:
    task: "Write the higher-order exercises in Scheme, then read the tools primer and build an evaluator for nested-list arithmetic expressions that reports an unknown operator, submitting real transcripts of each running."
    criteria: "I grade a fold that takes its operator as a parameter, two counters that count independently with a write-up naming what each closure captured, and a working expression evaluator that handles an unknown operator and is explained, weighted according to the rubric below."
  points: 30
  goals:
    - To compose functions and pass them as values, including building a fold that takes its operator as a parameter
    - To write a closure and explain what it captured
    - To read and write let, association lists, and assq before you need them in the evaluator
    - To write a recursive evaluator over a nested-list expression tree, the same structure the parser you write later in this course produces
  rubric:
    - weight: 43
      description: "Functions as Values (Goals 1, 2)"
      preemerging: "No function takes or returns another function"
      beginning: "The operator fold works for addition only, or the counter is written with a global rather than a captured binding"
      progressing: "The fold works for several operators and the counter increments, but two counters share state or the write-up does not say what was captured"
      proficient: "The fold takes its operator as a parameter and is demonstrated on at least three operators including one you define yourself; two independently created counters count independently; and the write-up names exactly what each closure captured and where it lives"
    - weight: 52
      description: "The Expression Evaluator (Goal 3)"
      preemerging: "No evaluator is submitted, or it does not run"
      beginning: "The evaluator handles a flat expression such as (+ 1 2) but fails on a nested one, or the operator symbol is never resolved to a procedure"
      progressing: "The evaluator is correct on all the required test cases but does not detect an unknown operator, or the required extension is missing"
      proficient: "The evaluator is correct on every required test case including the three-deep nesting and the division case; an unknown operator is reported rather than crashing; one of the two extensions works; and the write-up answers all three questions, including where the recursion bottoms out and why it terminates"
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Functional Programming and Higher-Order Functions Activity"
      rlink: Activities/liascript-functional.md
      liapage: true
    - rtitle: "Scheme Essentials for the Programming Languages Course"
      rlink: ../Tutorials/SchemeEssentials
    - rtitle: "The Scheme Programming Language (Dybvig)"
      rlink: https://www.scheme.com/tspl3/
tags:
  - functional
  - scheme
  - paradigms
---

This is the second half of the Functional Programming with Scheme assignment: **Scheme 2: Functions as Values and an Evaluator**. It covers Part 3, a short tools primer, and Part 4. The first half, [Scheme 1: List Recursion]({{ site.baseurl }}/Assignments/Scheme), covered Part 0, Part 1, and Part 2.

It needs your `square` from Scheme 1 and the `let` from Part 2's `largest`; fix any failed check from that feedback first.  There are no solution files for either half.

Work it in order. Part 3 is the higher-order exercises, then the primer introduces four forms the evaluator needs, then Part 4 is the evaluator itself, and it is the part I most want to read.

> **Time budget.** About 4 to 5 hours, plus 90 minutes for the [written problems]({{ site.baseurl }}/Assignments/SchemeProblems): Part 3 about 1.5 to 2, the tools primer about 0.5, Part 4 about 2, and the write-up about 0.5.

- **Build:** `higher_order.scm`, then `evaluate.scm`.
- **Hand in:** a ZIP with those two files and a `writeup.md` (see Deliverables).
- **Graded on:** the functions as values and the expression evaluator (weights 43/52).
- **With this half:** the [written problems]({{ site.baseurl }}/Assignments/SchemeProblems) (25 points), due the same day.

**This is individual work.** Talk to each other about ideas and error messages as much as you like; the code and the write-up are yours.

---
## Part 3: Functions as Values

Put these in `higher_order.scm`.

{:start="6"}
6. **`y` and a projectile**: write the linear equation as a function of three parameters, then use it and `square` together.
{: start="6"}

```scheme
(define y
  (lambda (m x b)
    (+ (* x m) b)))

(y 5 6 7)                    ; 37
```

Do the same for projectile motion: with `v0`, `t`, and `a`, the distance is `v0*t + 0.5*a*t^2`. Write it twice, once with `(* t t)` and once with `square`, and confirm they agree. Then use `map` at `t` values `'(1 2 3 4 5)` with a one-argument lambda closing over `v0` and `a`.

{:start="7"}
7. **`plusminus`**: given two numbers, return a two-element list of their sum and their difference, using an anonymous `lambda` applied immediately:
{: start="7"}

```scheme
(define plusminus
  (lambda (a b)
    ((lambda (x y) (list (+ x y) (- x y)))
     a b)))

(plusminus 6 2)              ; (8 4)
```

Run it, then draw (on paper, and describe in your write-up) how `a` and `b` bind to `x` and `y` in that inner lambda.

{:start="8"}
8. **`oplist`**: write a function that accepts a list *and an operator* as parameters. Apply that operator to the whole list recursively: if the operator is `+`, return the sum; if it is `*`, return the product. Demonstrate it on at least three operators, one of which is a function you define yourself. Then compare your result against `(apply * (list 2 4 6))` and say when the two would disagree.

9. **`make-counter`**: write a function that returns a counter function. Each call to the returned function gives the next number, and two counters made separately must count independently.
{: start="8"}

```scheme
(define (make-counter)
  (let ((count 0))
    (lambda ()
      (set! count (+ count 1))
      count)))
```

Run it with two counters interleaved. Then answer in your write-up: what exactly did each returned function capture, and where does that captured value live once `make-counter` has returned? Compare a closure with an object in two or three sentences.

The `(let ((count 0)) ...)` gives the counter a private variable; the primer below covers `let`.  Read it first if you have not used `let`.

## Tools You'll Need First

Part 4 needs four forms: `let`, association lists, `assq`, and `map`/`apply`.  [Scheme Essentials]({{ site.baseurl }}/Tutorials/SchemeEssentials#part-4b-let-association-lists-and-assq) walks through all four; if its final program runs and you can explain it, you have every piece.

---

## Part 4: An Expression Evaluator

Write this in `evaluate.scm`.  John McCarthy's 1960 paper defined Lisp with an evaluator for Lisp in Lisp; you write the arithmetic-sized version.

### The representation

An arithmetic expression is a **nested list**, written exactly the way Scheme writes its own code. The `car` is the operator symbol; the `cdr` is the list of operands. A number is a leaf and stands for itself.

So `(* (+ 2 3) 4)` is this list:

```
'(* (+ 2 3) 4)              *
 ├─ car:  *                / \
 └─ cdr: ((+ 2 3) 4)      +   4
                         / \
                        2   3
```

That picture is a **syntax tree**. Later, the Parser assignment builds the same tree from the flat text `(2 + 3) * 4`; Scheme hands it over because its source code *is* the tree, which is why the evaluator fits in fifteen lines here.

### The shape of the solution

Every recursion in Part 2 had the same two-case shape, and so does this one:

```scheme
(define evaluate
  (lambda (expr)
    (if (number? expr)
        expr                     ; base case: a number evaluates to itself
        ...)))                   ; recursive case: expr is a list
```

The recursive case has three steps. Work them in order. Each step reaches for one of the tools from the primer above, and each has a checkpoint you can run before moving on.

**Step 1: get the operator.**

```scheme
(car '(+ 1 2))                   ; +
```

That looks like it gave you addition. It did not. It gave you the **symbol** `+`, which is a name rather than the procedure that adds. Run the next line and read the error. This is the single place most students lose twenty minutes, so lose it deliberately now:

```scheme
((car '(+ 1 2)) 1 2)             ; error: + is not a procedure
```

You must convert the symbol into the procedure yourself. Two ways work, and you should understand both. The primer previewed each one.

```scheme
; Way A: dispatch with cond
(define lookup-op
  (lambda (sym)
    (cond ((eq? sym '+) +)
          ((eq? sym '-) -)
          ((eq? sym '*) *)
          ((eq? sym '/) /)
          (else (error "unknown operator:" sym)))))

; Way B: an association list, searched with assq
(define ops (list (cons '+ +) (cons '- -) (cons '* *) (cons '/ /)))

(define lookup-op
  (lambda (sym)
    (let ((found (assq sym ops)))
      (if found
          (cdr found)
          (error "unknown operator:" sym)))))
```

Way B is the primer's `ops`/`lookup` pattern with the error message naming the operator. Its values **are procedures**, Part 3's functions-as-values doing real work. Either way is acceptable; say which you chose.

If you choose Way B, the `let` inside `lookup-op` serves the same purpose it served in Part 2's `largest`. The expression `(assq sym ops)` is used twice, once in the `if` test and once in the `cdr`, so you compute it once and name it.

**Checkpoint.** Test `lookup-op` on its own before wiring it into anything:

```scheme
(lookup-op '+)                   ; #<procedure:+>
((lookup-op '+) 1 2)             ; 3
(lookup-op '&)                   ; error: unknown operator: &
```

The second line is the payoff. You now hold the procedure itself, so you can call it. The third line is the unknown-operator requirement below, already satisfied.

**Step 2: evaluate the operands.** Each operand may itself be a whole expression, so each one needs the same treatment. That means `evaluate` calls itself:

```scheme
(map evaluate (cdr expr))        ; on (* (+ 2 3) 4), the cdr is ((+ 2 3) 4) => (5 4)
```

This is the same `map` from Part 1's Example 4 and from the primer, except that the function you pass it is `evaluate` itself, the procedure you are in the middle of writing.

`(cdr expr)` drops the operator, `map` calls its function once per element, and the result has one entry per operand:

```scheme
(cdr '(* (+ 2 3) 4))             ; ((+ 2 3) 4)      two operands
(evaluate '(+ 2 3))              ; 5                the first, on its own
(evaluate 4)                     ; 4                the second, on its own
(map evaluate '((+ 2 3) 4))      ; (5 4)            both, in one call
```

The last line is the first three lines combined. `map` did nothing clever: it made the same two calls you just made by hand and collected the answers into a list, in order.

`(+ 2 3)` is a list, so it takes the recursive branch and returns `5`; `4` takes the base case. Nesting only means the recursive branch runs again before the answer returns:

```scheme
(map evaluate (cdr '(+ 1 (* 2 (- 5 3)))))   ; (1 4)
```

Here the second operand is `(* 2 (- 5 3))`, whose own operand list is evaluated by this same line one level down, giving `(2 2)` before `*` is applied to it. Every level of nesting is one more trip through Steps 1 to 3.

Unlike the primer's `(map square '(2 (+ 1 2) 4))`, which failed because `square` cannot take a list, `evaluate` handles lists: that is its recursive case.

After Step 2 you have a **list of numbers**, and nothing in it is still an expression. That is exactly the shape Step 3 needs.

**Step 3: apply.** You now hold two things: a procedure, from Step 1, and a list of numbers, from Step 2. Those are exactly what `apply` takes.

```scheme
(apply + '(5 4))                 ; 9
```

This is the same `apply` from the primer's `(apply * '(2 3 4))` practice step, with the procedure coming from `lookup-op` instead of being written literally.

`apply` exists because of a mismatch between what you have and what `+` wants. You have one list, `(5 4)`. `+` wants its numbers as separate arguments. `apply` is the translation between the two, so these two lines mean the same thing:

```scheme
(apply + '(5 4))                 ; 9
(+ 5 4)                          ; 9, the same call, written by hand
```

Calling the procedure on the list directly is the error this avoids, and it is worth producing once so you recognize it later:

```scheme
((lookup-op '+) '(5 4))          ; error: + expects a number, given (5 4)
```

The translation does not care how long the list is, which is what makes the evaluator work for expressions of any width without extra code:

```scheme
(apply + '(5 4))                 ; 9       same as (+ 5 4)
(apply + '(1 2 3 4))             ; 10      same as (+ 1 2 3 4)
(apply * (map evaluate (cdr '(* (+ 2 3) 4))))   ; 20, both steps together
```

That line is the whole branch in miniature. Read it inside out: `(cdr ...)` gives the operands, `map evaluate` yields `(5 4)`, `apply` spreads it into `(* 5 4)`. Replace `*` with `(lookup-op (car expr))` and the branch is written.

`map` walks a list and returns a list; `apply` takes a list apart and hands the pieces to one procedure. Step 2 is the first, Step 3 the second.

### Assembling the three steps

The three steps compose into one procedure. Write it yourself rather than looking for a finished version to copy. Nothing below is new material; it is a method for putting together the three pieces you have already run.

**Build against a real value first.** `expr` is a parameter, so bind it at the REPL and build each piece against a real expression:

```scheme
(define expr '(* (+ 2 3) 4))     ; a scratch binding, only while you build
```

Now every fragment you write is something you can run.

**Work out the two arguments separately.** The recursive branch is a single call to `apply`, and `apply` takes exactly two arguments here. Build each one alone, at the REPL, against that scratch binding:

- **First argument, a procedure.** Call `lookup-op` on the operator from `expr`; the result must print as a procedure, not a symbol.
- **The second argument is a list of numbers.** You wrote this one in Step 2, complete. Run it against the scratch binding: it must return `(5 4)`. Two numbers, no remaining lists. If a sub-expression is still there unevaluated, the function you mapped is wrong.

**Substitute, then generalize.** Put the fragments into the `apply` call, replace the `...` in the skeleton with it (true branch still returns `expr`), and delete the scratch `define`.

**Check parentheses by counting closers.** Scheme reports these errors far from the cause. The `apply` closes before the `if`, the `if` before the `lambda`, the `lambda` before the `define`: four closers. Unexpected end of input means one short; an extra closer means one too many.

Nothing else belongs in the procedure. A `cond` with more than two branches, or a helper you did not test in a step above, means you have added something the three steps did not ask for.

**Checkpoint.** Your assembled procedure must produce these:

```scheme
(evaluate 42)                    ; 42   <- the base case alone
(evaluate '(+ 1 2))              ; 3    <- flat, one operator
(evaluate '(* (+ 2 3) 4))        ; 20   <- one level of nesting
```

Work them in that order, because each one tests strictly more than the last. Read a failure this way:

| What fails | Where to look |
|---|---|
| The first one | Your base case. The `if` test or the true branch is wrong. |
| The first passes, the second fails with "not a procedure" | Step 1. You handed `apply` a symbol instead of a procedure. |
| The first two pass, the third fails | Step 2. You are handing `apply` a list that still contains an unevaluated expression. |
| All three pass | You are done. |

Count the lines when you are finished; the write-up asks for the number.

### Optional and ungraded: trace it by hand

Optional and ungraded. Trace `(evaluate '(* (+ 2 3) 4))` by hand: each row is one call, with what it receives, which branch it takes, and what it returns.

### Required test cases

Run all of these and capture the output:

```scheme
(evaluate '(+ 1 2))                        ; 3
(evaluate '(* (+ 2 3) 4))                  ; 20
(evaluate '(- (* 6 7) (/ 10 2)))           ; 37
(evaluate '(+ 1 (* 2 (- 10 (/ 8 4)))))     ; 17   <- nested three deep
(evaluate 42)                              ; 42   <- the base case, on its own
```

Then add **one edge case you chose deliberately**, and say in your write-up why you picked it and what it told you.

### Required: the unknown operator

`(evaluate '(+ 1 (& 2 3)))` must **detect the unknown operator and report it** by name, not crash. Put the check in `lookup-op`'s `else` (Way A) or `if found ... (error ...)` (Way B), using `error`. Say what was wrong and which symbol was wrong.

### Required: one extension, your choice of two

Pick **one** and make it work. Each description below gives you the reasoning you need. Neither gives you the code.

#### Option A: any number of arguments

**The goal.** `(evaluate '(+ 1 2 3 4))` returns `10`, and `(evaluate '(* 2 3 4 5))` returns `120`.  Test both first: if Step 3 uses `apply`, they likely already work and the extension is an explanation, not a change.

**Why it already works, if it does.** `map` keeps the operand count, and `apply` spreads however many results it gets into arguments; neither hardcodes two. Say that in one sentence, naming both steps.

**When it does not already work.** Pulling `(car ...)`/`(cadr ...)` by hand writes arity two into the evaluator. Remove that assumption and use the `apply` shape.

**Two edge cases.** Try `(evaluate '(+ 5))` and `(evaluate '(+))`; both should work without special handling. Try `(evaluate '(- 5))` and report what you get and why.

#### Option B: variables

**The goal.** `(evaluate '(+ x 1) '((x . 5)))` returns `6`.

The second argument is an association list mapping symbols to values, exactly as `ops` maps symbols to procedures. This is an **environment**.

**Change 1: the signature.** `evaluate` now takes the expression and the environment; update every call, including recursive ones.

**Change 2: a third case.** Replace the `if` with a `cond`:

1. A **number** evaluates to itself, unchanged from before.
2. A **symbol** is a variable. Look it up in the environment and return the value it is bound to.
3. Anything else is a **list**, handled the same way as before.

Scheme gives you `symbol?` to test the second case, the way `number?` tests the first.

**Change 3: the lookup.** Use `assq` on the environment and `cdr` the pair to reach the value. Decide what an unbound variable does and write it down; reporting it with `error`, naming the symbol, matches the unknown-operator rule.

**Change 4: threading the environment.** This is the part that catches people, so work it deliberately. Every recursive call needs the same environment, but `map` calls the function you give it with exactly one argument, the list element. Your `evaluate` now wants two. Those do not fit.

The fix is a closure, as in `make-counter`: hand `map` a one-argument `lambda` that calls `evaluate` with the element **and** the environment captured from the surrounding scope. In the write-up, say what was captured and where it lives.

**One subtle trap.** The operator in `(+ x 1)` is a symbol too. If you map `evaluate` over the whole list, it looks for `+` in the environment and reports it as unbound. Keep the operator on the `lookup-op` path and evaluate only the operands, `(cdr expr)`.

**Test these.** A bare variable `'x`, a nested variable `'(* x (+ y 1))`, an unbound variable, and an expression with no variables.

### What to write up

In `writeup.md`:

- How many lines is `evaluate`?
- What does `(map evaluate (cdr expr))` do that a `for` loop would not? Answer in terms of nesting, not style.
- Where does the recursion bottom out, and why does it terminate on every well-formed expression?
- Where did you use `let` or `assq`, and why? If nowhere, what did you use instead?

---

## Deliverables

Submit a ZIP with `higher_order.scm`, `evaluate.scm`, and a `writeup.md` answering the questions above and in Part 3, with each file's output included.  Ungraded practice steps are not submitted.

This half is 30 points and the [written problems]({{ site.baseurl }}/Assignments/SchemeProblems) are 25 points, due the same day. With Scheme 1's 45 points, that is 100 in all.

## Self-Check Before You Submit

- `oplist` runs on three operators, one defined by you.
- Two counters count independently; the write-up names what each closure captured.
- `evaluate` passes every required test, including three-deep nesting and division, and reports an unknown operator by name.
- One extension works, and the write-up answers all four questions.
- Every `.scm` file runs top to bottom.

## Reflection Prompts

- Your `evaluate` walks a syntax tree in about fifteen lines. Later in this course you will write a parser whose only job is to *build* that tree from flat text. Before you write it: how much code do you think that will take, and what exactly is the parser doing that Scheme did for you here? I will ask you to look back at your answer.
- Of `let`, `assq`, `map`, and `apply`, which one took the longest to feel natural, and what finally made it click?

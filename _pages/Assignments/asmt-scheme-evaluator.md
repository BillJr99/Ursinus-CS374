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
    - weight: 45
      description: "Functions as Values (Goals 1, 2)"
      preemerging: "No function takes or returns another function"
      beginning: "The operator fold works for addition only, or the counter is written with a global rather than a captured binding"
      progressing: "The fold works for several operators and the counter increments, but two counters share state or the write-up does not say what was captured"
      proficient: "The fold takes its operator as a parameter and is demonstrated on at least three operators including one you define yourself; two independently created counters count independently; and the write-up names exactly what each closure captured and where it lives"
    - weight: 55
      description: "The Expression Evaluator (Goal 3)"
      preemerging: "No evaluator is submitted, or it does not run"
      beginning: "The evaluator handles a flat expression such as (+ 1 2) but fails on a nested one, or the operator symbol is never resolved to a procedure"
      progressing: "The evaluator is correct on all the required test cases but does not detect an unknown operator, or the required extension is missing"
      proficient: "The evaluator is correct on every required test case including the three-deep nesting and the division case; an unknown operator is reported rather than crashing; one of the two extensions works; and the write-up answers all three questions, including where the recursion bottoms out and why it terminates"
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

It needs two things from Scheme 1: your `square` from Part 1, Example 2, and the `let` you met in Part 2's improved `largest`. If a check there failed, fix it from the feedback first. Do that before you start Part 3; the work below assumes those files run. There are no solution files for either half.

Work it in order. Part 3 is the higher-order exercises, then the primer introduces four forms the evaluator needs, then Part 4 is the evaluator itself, and it is the part I most want to read.

- **Estimated time:** about seven hours, in the week before it is due.
- **Build:** `higher_order.scm`, then `evaluate.scm`.
- **Hand in:** a ZIP with those two files and a `writeup.md` (see Deliverables).
- **Graded on:** the functions as values and the expression evaluator (weights 45/55).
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

Now do the same for projectile motion. With `v0` the initial velocity, `t` the time, and `a` the acceleration, the distance is `v0*t + 0.5*a*t^2`. Write it twice: once with `(* t t)` written out, and once with your `square` from Part 1 substituted in. Confirm the two agree, then say in one sentence what substituting `square` bought you, given that it did not change the answer. Finally, use `map` to compute the distance at `t` values `'(1 2 3 4 5)`; you will need a one-argument lambda that closes over `v0` and `a`.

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

That `(let ((count 0)) ...)` at the top of `make-counter` is the same `let` the primer below covers in more depth: it is what gives this counter a private variable that nothing outside the function can see or reset. If you have not written `let` before this exercise, read the primer first and come back.

### The same two ideas in Python

A lambda handed to a higher-order function, and a function that returns a function, both work in Python too.

```scheme
(display (map (lambda (n) (* n n)) '(2 3 4)))   ; (4 9 16)
(newline)
```

```python
assert list(map(lambda n: n * n, (2, 3, 4))) == [4, 9, 16]
```

```scheme
(define make-adder
  (lambda (step) (lambda (value) (+ value step))))
(display ((make-adder 3) 10))                   ; 13
(newline)
```

```python
def make_adder(step):
    return lambda value: value + step
assert make_adder(3)(10) == 13
```

`make_adder` returns a function that still knows `step`; that captured binding is the closure.

Practice, not graded: `product(L)` with `reduce`, returning 1 on the empty list.

```python
from functools import reduce
def product(L):
    pass  # replace with your code

assert product([2, 3, 4]) == 24
assert product([]) == 1
```

Practice, not graded: `make_multiplier(step)`. Two multipliers keep their own `step`.

```python
def make_multiplier(step):
    pass  # replace with your code

double = make_multiplier(2)
half = make_multiplier(0.5)
assert double(5) == 10
assert half(10) == 5.0
```

---

## Tools You'll Need First

Part 4 assembles an evaluator out of four ingredients: `let` to name a value once, an association list to store lookups, `assq` to search that list, and `map` and `apply` to spread work across a list.  [Scheme Essentials]({{ site.baseurl }}/Tutorials/SchemeEssentials#part-4b-let-association-lists-and-assq) walks through all four with short examples and ungraded practice, and it ends with a small program that uses them together.  If that program runs and you can explain it, you have every piece Part 4 needs.

---

## Part 4: An Expression Evaluator

Write this one in `evaluate.scm`. It runs to about fifteen lines, and it is the oldest program in this language's history. John McCarthy's 1960 paper defined Lisp by writing an evaluator for Lisp in Lisp, and every interpreter you have ever used descends from that idea. You write the arithmetic-sized version of it in your first week.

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

That picture on the right is a **syntax tree**, and it is worth knowing now that you will meet it again. Later in this course, the Parser assignment's entire job is to build that same tree out of the flat text `(2 + 3) * 4`. Scheme hands it to you for free, because Scheme's source code *is* the tree. That is the trade the language made, and it is why the evaluator fits in fifteen lines here and does not there.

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

Way B is the `ops` and `lookup` pattern from the primer, with the error message reworded to name the operator. Look at what Way B is: a list whose values **are procedures**. That is Part 3's functions as values doing load-bearing work rather than sitting in an exercise. Either way is acceptable. Say in your write-up which you chose.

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

Read that line as three separate facts. `(cdr expr)` drops the operator and leaves the operands, so on `'(* (+ 2 3) 4)` it gives `((+ 2 3) 4)`. `map` calls its first argument once per element of that list. And the list that comes back is the same length as the list that went in, one result per operand:

```scheme
(cdr '(* (+ 2 3) 4))             ; ((+ 2 3) 4)      two operands
(evaluate '(+ 2 3))              ; 5                the first, on its own
(evaluate 4)                     ; 4                the second, on its own
(map evaluate '((+ 2 3) 4))      ; (5 4)            both, in one call
```

The last line is the first three lines combined. `map` did nothing clever: it made the same two calls you just made by hand and collected the answers into a list, in order.

Each operand is handled by whichever branch of `evaluate` fits it, which is why a mixed list works. `(+ 2 3)` is a list, so it takes the recursive branch and comes back as `5`. `4` is a number, so it takes the base case and comes back unchanged. Nesting does not change the shape of this step, it only means the recursive branch runs again before the answer comes back:

```scheme
(map evaluate (cdr '(+ 1 (* 2 (- 5 3)))))   ; (1 4)
```

Here the second operand is `(* 2 (- 5 3))`, whose own operand list is evaluated by this same line one level down, giving `(2 2)` before `*` is applied to it. Every level of nesting is one more trip through Steps 1 to 3.

Compare this against the primer's practice step, where `(map square '(2 (+ 1 2) 4))` failed. `square` did not know what to do with a list. `evaluate` does know, because handling a list is its recursive case. That is why mapping `evaluate` over a mix of numbers and sub-expressions works where mapping `square` did not.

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

That last line is the whole recursive branch in miniature, with the procedure written literally instead of looked up. Read it inside out: `(cdr ...)` gives the operands, `map evaluate` turns them into `(5 4)`, and `apply` spreads that list into `(* 5 4)`. Replace the literal `*` with `(lookup-op (car expr))` and you have written the branch.

The two steps divide the work cleanly, and it helps to say which does which: `map` walks a list and hands you a list back, one element at a time; `apply` takes a list apart and hands the pieces to one procedure, all at once. Step 2 is the first, Step 3 is the second, and using them in the other order will not typecheck against what you hold.

### Assembling the three steps

The three steps compose into one procedure. Write it yourself rather than looking for a finished version to copy. Nothing below is new material; it is a method for putting together the three pieces you have already run.

**Build it against a real value first.** The hardest part of assembly is that `expr` is a parameter, so you cannot see what it holds while you are writing the body. Remove that problem. At your REPL, bind `expr` to a test expression and build each piece against it, watching each one produce the right answer before you commit to it:

```scheme
(define expr '(* (+ 2 3) 4))     ; a scratch binding, only while you build
```

Now every fragment you write is something you can run.

**Work out the two arguments separately.** The recursive branch is a single call to `apply`, and `apply` takes exactly two arguments here. Build each one alone, at the REPL, against that scratch binding:

- **The first argument is a procedure.** You wrote the expression that produces it in Step 1's checkpoint, where you called `lookup-op` on a quoted symbol. Write the same call, but pass the operator out of `expr` rather than a symbol you typed. Step 1 says which accessor gets the operator. Run it: the result must print as a procedure, not as a symbol. If you see `*` rather than something that says procedure, you passed the symbol through without converting it.
- **The second argument is a list of numbers.** You wrote this one in Step 2, complete. Run it against the scratch binding: it must return `(5 4)`. Two numbers, no remaining lists. If a sub-expression is still there unevaluated, the function you mapped is wrong.

**Substitute, then generalize.** Put the two working fragments into the `apply` call in that order. Then replace the `...` in the skeleton with that call. The `if` keeps both branches: the true branch still returns `expr` itself, and this new call becomes the false branch. Finally, delete the scratch `define` of `expr`, because the parameter now supplies it.

**Check the parentheses by counting closers.** Assembly errors in this procedure are almost always parenthesis errors rather than logic errors, and Scheme reports them far from where you made them. Work outward from the innermost form. The `apply` call closes before the `if` closes, the `if` closes before the `lambda` closes, and the `lambda` closes before the `define` closes. Four closing parentheses end the procedure, one for each of those forms. If Scheme complains about an unexpected end of input, you are short one. If it complains about an extra close paren, you have one too many.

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

This step is optional. You submit none of it, in the same way the primer's practice steps are not submitted. Do it if the recursion still feels like magic, because filling the table in is usually the moment it stops.

Trace `(evaluate '(* (+ 2 3) 4))` by hand. Each row is one call to `evaluate`. Fill in what that call receives, which branch of the `if` it takes, and what it returns. The first row is done for you.

| Call | `expr` received | Branch taken | Returns |
|---|---|---|---|
| 1 | `(* (+ 2 3) 4)` | list, so the recursive branch | |
| 2 | `(+ 2 3)` | | |
| 3 | `2` | | |
| 4 | `3` | | |
| 5 | `4` | | |

Answer two questions for yourself once the table is full. Which rows return without making any further call, and what do those rows have in common? Which row cannot return until other rows have returned, and why?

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

What should `(evaluate '(+ 1 (& 2 3)))` do? Your evaluator must **detect the unknown operator and report it**, naming the offending symbol, rather than crashing with whatever Scheme says by default. `error` is the procedure you want, and `lookup-op`'s `else` branch (Way A) or its `if found ... (error ...)` branch (Way B) is where that detection lives. This is your first error message as a language implementer. It must meet the standard you will be held to in the Lexer and Parser assignments: say what was wrong, and say which thing was wrong.

### Required: one extension, your choice of two

Pick **one** and make it work. Each description below gives you the reasoning you need. Neither gives you the code.

#### Option A: any number of arguments

**The goal.** `(evaluate '(+ 1 2 3 4))` returns `10`, and `(evaluate '(* 2 3 4 5))` returns `120`.

**Start by testing, not by editing.** Run those two calls against the evaluator you already have. If you built Step 3 with `apply`, they very likely work already, and the extension is then an explanation rather than a change.

**Why it already works, if it does.** Trace the two steps that touch the operand list. `map` returns a list the same length as its input, so a four-operand expression produces four numbers rather than two. `apply` then spreads however many elements that list holds into separate arguments. Neither step hardcodes a count, and neither one checks for two. Scheme's `+` and `*` accept any number of arguments, so the whole path is indifferent to arity. Say this in one sentence in your write-up, naming the two steps, rather than changing working code.

**When it does not already work.** Some students build Step 3 another way: pulling out `(car ...)` and `(cadr ...)` by hand, or folding the operands two at a time. Either approach writes arity two into the evaluator. Find that assumption and remove it. The cleanest repair is to reach the `apply` shape the three steps describe, because `apply` makes arity somebody else's problem.

**Two edge cases worth trying.** Check `(evaluate '(+ 5))`, a single operand, and `(evaluate '(+))`, none at all. Scheme's `+` returns `0` for no arguments and `5` for one, so both should work without special handling. Subtraction and division do not behave the same way with one argument, so try `(evaluate '(- 5))` and say what you get and why. Report whatever you find rather than making it match a guess.

#### Option B: variables

**The goal.** `(evaluate '(+ x 1) '((x . 5)))` returns `6`.

That second argument is an association list, the structure the primer covered. It maps a symbol to a value, exactly as `ops` maps a symbol to a procedure. It has a name: this is an **environment**, the same structure you can build in the Team Language Project and the Environments and Scope lab makes you get right.

**Change 1: the signature.** `evaluate` takes two parameters now, the expression and the environment. Every existing call site changes to match, including the recursive ones.

**Change 2: a third case.** Your evaluator currently asks one question, "is this a number?", and has a branch for yes and a branch for no. It now needs three outcomes, so a `cond` replaces the `if`:

1. A **number** evaluates to itself, unchanged from before.
2. A **symbol** is a variable. Look it up in the environment and return the value it is bound to.
3. Anything else is a **list**, handled the same way as before.

Scheme gives you `symbol?` to test the second case, the way `number?` tests the first.

**Change 3: the lookup.** The variable case is the `assq` pattern from the primer, applied to the environment rather than to `ops`. Search for the symbol, and `cdr` the pair you get back to reach the value. `assq` returns `#f` when the symbol is absent, so decide now what an unbound variable should do and write that decision down. Reporting it with `error`, naming the offending symbol, matches what you already do for an unknown operator, and matches the standard the Lexer and Parser assignments hold you to.

**Change 4: threading the environment.** This is the part that catches people, so work it deliberately. Every recursive call needs the same environment, but `map` calls the function you give it with exactly one argument, the list element. Your `evaluate` now wants two. Those do not fit.

The fix is a closure, the same idea as `make-counter` in Part 3. Instead of handing `map` the name `evaluate`, hand it a one-argument `lambda` whose body calls `evaluate` with that one argument **and** with the environment. The environment is not a parameter of that lambda; it is captured from the surrounding scope, which is what makes this a closure. Write it out and then answer, for your write-up, what exactly got captured and where it lives.

**One subtle trap.** The operator in `(+ x 1)` is the symbol `+`, and symbols are now a case your evaluator handles. Test for the symbol case before separating the operator from the operands, and the evaluator will look up `+` in the environment, fail to find it, and report `+` as unbound. Keep the operator on the `lookup-op` path and the operands on the `evaluate` path. Only operands are evaluated as expressions; the operator is never one.

**Test these.** A bare variable, `(evaluate 'x '((x . 5)))`. A variable inside nesting, `(evaluate '(* x (+ y 1)) '((x . 2) (y . 3)))`. An unbound variable, to confirm your decision from Change 3 fires. And an expression with no variables at all, to confirm you did not break the cases that already worked.

### What to write up

In `writeup.md`:

- How many lines is your `evaluate`? Count them.
- What is `(map evaluate (cdr expr))` doing that a `for` loop over the operands would not? Answer in terms of the nesting, not in terms of style.
- Where does the recursion bottom out, and how do you know it terminates on every well-formed expression?
- If you used `let` or `assq` anywhere in `evaluate.scm` or `lookup-op`, say where and why; if you did not use them at all, say what you used instead.

---

This assignment is 75 points and the [written problems]({{ site.baseurl }}/Assignments/SchemeProblems) are 25 points: 100 in all. The problems are six paper questions, due with this assignment.

## Deliverables

Submit a ZIP containing `part0.md` (both loop versions, their output, and your readability argument), `setup.md` (route, version, four transcripts, one error), `recursion.scm`, `higher_order.scm`, `evaluate.scm`, and a `writeup.md` answering the questions raised in Parts 2, 3, and 4. Include the output of each `.scm` file, either captured in a comment at the bottom of the file or pasted into the write-up. The primer's practice steps are ungraded and do not need to be submitted.

## Reflection Prompts

- Which was harder: getting Scheme installed, or getting your first recursion to terminate? What does your answer suggest about where the real cost of a new language sits?
- Name one thing that was easier here than it would have been in Python, and one thing that was harder.
- Your `evaluate` walks a syntax tree in about fifteen lines. Later in this course you will write a parser whose only job is to *build* that tree from flat text. Before you write it: how much code do you think that will take, and what exactly is the parser doing that Scheme did for you here? I will ask you to look back at your answer.
- Of `let`, `assq`, `map`, and `apply`, which one took the longest to feel natural, and what finally made it click?

---

## What to write up

In `writeup.md`:

- How many lines is your `evaluate`? Count them.
- What is `(map evaluate (cdr expr))` doing that a `for` loop over the operands would not? Answer in terms of the nesting, not in terms of style.
- Where does the recursion bottom out, and how do you know it terminates on every well-formed expression?
- If you used `let` or `assq` anywhere in `evaluate.scm` or `lookup-op`, say where and why; if you did not use them at all, say what you used instead.

## Deliverables

Submit a ZIP containing `higher_order.scm`, `evaluate.scm`, and a `writeup.md` answering the questions above and the ones raised in Part 3. Include the output of each `.scm` file, either captured in a comment at the bottom of the file or pasted into the write-up. The primer's and the exercises' practice steps are ungraded and do not need to be submitted.

This half is 30 points and the [written problems]({{ site.baseurl }}/Assignments/SchemeProblems) are 25 points, due the same day. With Scheme 1's 45 points, that is 100 in all.

## Self-Check Before You Submit

- `oplist` was demonstrated on at least three operators, one of them defined by you.
- Two counters made separately count independently, and the write-up names exactly what each closure captured and where it lives.
- `evaluate` returns 42, 3, and 20 on the three checkpoint expressions, passes every required test case including the three-deep nesting and the division case, and reports an unknown operator by name instead of crashing.
- One of the two extensions works, and the write-up answers all four questions under What to write up.
- Every `.scm` file runs from top to bottom and prints what the comments say it prints.

## Reflection Prompts

- Your `evaluate` walks a syntax tree in about fifteen lines. Later in this course you will write a parser whose only job is to *build* that tree from flat text. Before you write it: how much code do you think that will take, and what exactly is the parser doing that Scheme did for you here? I will ask you to look back at your answer.
- Of `let`, `assq`, `map`, and `apply`, which one took the longest to feel natural, and what finally made it click?

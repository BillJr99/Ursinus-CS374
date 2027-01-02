---
layout: assignment
permalink: /Assignments/Scheme
title: "CS374: Principles of Programming Languages - Scheme 1: List Recursion"

info:
  coursenum: CS374
  purpose: "To get a Scheme environment running on your own machine, rewrite a loop you already know in a functional style, and write from scratch the recursive list functions that the functional paradigm is actually made of."
  tilt:
    task: "Rewrite one of your own loops in a functional style, install Scheme (or open a browser REPL), work the four guided examples, then write the list recursion exercises, submitting real transcripts of each running."
    criteria: "I grade this on a defended functional rewrite of a loop you wrote, a working environment with evidence, and correct recursive list functions with their empty-list cases handled, weighted according to the rubric below. The second half of this assignment builds the evaluator on top of these functions."
  points: 45
  goals:
    - To rewrite a loop you already know how to write into map, filter, and reduce, and to say honestly which version reads better and why
    - To install and run a Scheme implementation, or run one in a browser, and to read its error messages
    - To write recursive functions over lists using car, cdr, cons, and a base case, since Scheme has no loop
  rubric:
    - weight: 16
      description: "Part 0: The Functional Rewrite (Goal 1)"
      preemerging: "No rewrite is submitted, or the original loop is not shown"
      beginning: "A rewrite is submitted but it does not run, or it still uses an explicit loop"
      progressing: "The rewrite runs and is equivalent to the original, but the write-up asserts a preference without arguing for it"
      proficient: "Both versions are shown and run; the rewrite uses map, filter, and reduce appropriately; and the write-up argues which is more readable and separates what is about the code from what is about your own habits"
    - weight: 29
      description: "Setup and the Guided Examples (Goal 2)"
      preemerging: "No environment is running and no transcript is submitted"
      beginning: "A REPL is running but the transcripts are retyped by hand rather than captured, or several examples were not run"
      progressing: "All four guided examples run and are captured, but the write-up does not say which route was used or what went wrong along the way"
      proficient: "Every guided example is captured as a real transcript, the write-up names the route taken (local install or browser) with its version, and it reports at least one error you hit and how you read the message"
    - weight: 50
      description: "List Recursion (Goal 3)"
      preemerging: "The recursive functions are missing, or none returns a correct answer on a nonempty list"
      beginning: "Some functions work on typical lists but every one of them errors or loops forever on the empty list"
      progressing: "All functions are correct on nonempty lists and most handle the empty list, but at least one empty-list decision is undocumented or inconsistent with the others"
      proficient: "czr, reverse, count, and the improved largest are all correct; every one has a documented, defended answer for the empty list using pair? or null?; and the improvement to largest is explained in terms of how many recursive calls it makes rather than asserted"
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Programming Paradigms, Evaluating Languages, and an Introduction to Functional Programming Activity"
      rlink: Activities/liascript-languageevaluation.md
      liapage: true
    - rtitle: "Functional Programming in Scheme, Part 2 Activity"
      rlink: Activities/liascript-scheme.md
      liapage: true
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

This is the first half of the Functional Programming with Scheme assignment: **Scheme 1: List Recursion**.  It covers Parts 0, 1, and 2.  The second half, [Scheme 2: Functions as Values and an Evaluator]({{ site.baseurl }}/Assignments/SchemeEvaluator), covers Part 3, the short tools primer, and Part 4.

You have seen most of these ideas at the board and in the activity decks.  Now you write the code yourself and run it in a real Scheme interpreter.  Work it in order: Part 0 is a short warmup in a language you already know, and you should do it before you start Part 1.  Part 1 gets Scheme running and walks four examples with you.  Part 2 is built directly on those examples.

> **Time budget.** About 4 to 5 hours: Part 0 about 0.5, Part 1 about 1 to 1.5 (the install is the step that can eat time), Part 2 about 2, and the write-up about 0.5.

- **Build:** `part0.md`, `setup.md`, and `recursion.scm`.
- **Hand in:** a ZIP with those three files and their captured output (see Deliverables).
- **Graded on:** the functional rewrite, the setup and guided examples, and the list recursion (weights 16/29/50).

**This is individual work.** Talk to each other about ideas and error messages as much as you like; the code and the write-up are yours.

> **Continuing to Scheme 2.** Scheme 2 needs your `square` from Example 2 and the `let` habit you build in Part 2's `largest`. If a check here failed, fix it from the feedback first; Scheme 2 assumes those files run. There are no solution files for either half.

---
## Part 0: Before You Start - The Functional Rewrite

Do this first, in **Python or whatever language you reach for by default**, not in Scheme.  Its purpose is to make you notice your own habits before a new language rearranges them.

Find a loop you have actually written: something from a previous course, a script, anything with a `for` in it that does real work. Rewrite it using `map`, `filter`, and `reduce` (in Python, `functools.reduce`, and comprehensions count as `map`/`filter` if you say so).

Then, in `part0.md`, put:

1. **Both versions**, the original loop and the rewrite, and the output of each showing they agree.
2. **Which one you find more readable**, in two or three sentences.
3. **The honest part**: how much of your answer to (2) is about the code, and how much is about which one you have seen more often? The first time most people do this, the functional version reads *worse* to them, and that reaction is the interesting data, not a wrong answer.

If your loop refuses to translate cleanly, that is the best possible outcome here. Say where it broke. A loop that carries two accumulators, mutates something outside itself, or breaks early is exactly the case where the paradigms genuinely diverge, and naming why is worth more than a smooth rewrite.

> **Note:** the second half of this assignment, [Scheme 2]({{ site.baseurl }}/Assignments/SchemeEvaluator), asks you to write a closure (`make-counter`) and trace what it captured. Do not do that twice; this part is only the loop.

---

## Part 1: Getting Scheme Running

### Pick a route

You need a Scheme prompt. Any of these gives you one, and the first three need no new install at all:

- **The course dev container**: if you built the [course container]({{ site.baseurl }}/Tutorials/DevEnvironment) in the Overview assignment, Scheme is already installed.  Run `guile` for a REPL, or `guile your_file.scm` to run a file; `mit-scheme` is in there too, on the CPU architectures Debian builds it for.  Report which one you use, and its version, in the write-up.
- **[try.scheme.org](https://try.scheme.org)**: a full Scheme REPL in a browser tab, and nothing to set up.  There is no file to load here; the page evaluates whatever you paste into it, in the order you paste it.  So paste a function's `define` and run it first, and only then paste the call that uses it.  Pasting `(square 5)` before `(define square ...)` gives you an unbound-variable error that looks like a problem with Scheme and is really a problem with the order.
- **The course's own runner**: the [Scheme warmup exercise]({{ site.baseurl }}/Modules/Scheme/Warmup/Exercise) runs Scheme directly in the page and checks your answer.  Do that one first; it takes two minutes and confirms your browser is not the problem.
- **A Python Scheme, no package manager needed**: `git clone https://github.com/BillJr99/scheme-interpreter.git`, which gives you a `scheme.py` you run as `python scheme.py <your scheme file>`.
- **A real local install**, which is what you should end up with:
  - Cygwin (Windows): install `guile` from the Cygwin installer.
  - Ubuntu (Linux): `sudo apt install mit-scheme`.
  - Mac: `brew install mit-scheme`, or `brew install guile`, provided you have [Homebrew](https://brew.sh/) installed.  Either one is a fine Scheme for this assignment; guile is the safer bet on Apple Silicon, where MIT/GNU Scheme is not always available.

Whichever route you pick, get to the point where you can run a file rather than only type at a prompt.  Every exercise below wants a file you can hand in.

### Making your program print something

A REPL echoes the value of every expression you type, so at a prompt `(square 5)` shows you `25` on its own.  Running a *file* is different: nothing is echoed, and a file full of correct definitions prints absolutely nothing.  That silence is the most common "my Scheme is broken" report, and the fix is one procedure.  `display` prints a value, and `newline` ends the line.

Always follow a `display` with a `(newline)`.  It separates your output, and some interpreters buffer what you print and only flush a line once it is terminated, so a `display` with no `newline` after it can leave your last result sitting in the buffer, unprinted, even though the program ran correctly.  If output is missing and you are sure the code is right, a missing `(newline)` is the first thing to check.

```scheme
(define square
  (lambda (n)
    (* n n)))

(square 5)            ; at a REPL this shows 25; in a file it prints nothing at all
(display (square 5))  ; prints 25
(newline)             ; ends the line, so the next output does not run into this one
                      ; and so a buffering interpreter actually flushes it to the terminal
```

Every exercise wants a file, so wrap results in `display`/`newline`; it makes the same file behave the same everywhere.

> **Watch out!** Forgetting the quote before a list literal is the most common beginner error in this language.  `(1 2 3)` tells Scheme to call the function named `1` with arguments `2` and `3`, and since `1` is not a function you get `application: not a procedure` or a similar message.  Write `'(1 2 3)` when you mean data.  Trigger this error on purpose once and read the message; the write-up asks you about it.

### The four guided examples

Type each of these, run it, and **capture the transcript**. Then change one thing and run it again. The exercises build directly on these worked examples.

**Example 1: lists, and `define` as binding.**

```scheme
(define L (list 'a 'b 'c))
(car L)                      ; a
(cdr L)                      ; (b c)
(cons 'z L)                  ; (z a b c)

(define x (+ 3 2))
(+ x 5)                      ; 10

(define add +)
(add 3 2)                    ; 5
```

`car` is the first element, `cdr` is everything after it, and `cons` puts one element back on the front. Those three are the whole engine. `(define add +)` is not a typo: `+` is an ordinary value, and `define` binds names to values of any kind, functions included.

**Example 2: `lambda`, `if`, and recursion.**

```scheme
(define square
  (lambda (n)
    (* n n)))

(define pow
  (lambda (n k)
    (if (= k 0)
        1
        (* n (pow n (- k 1))))))

(square (pow 5 3))           ; 15625
```

Every recursion in this assignment has that shape: a base case that answers directly, and a recursive case that does a little work and asks a smaller version of itself.

**Example 3: recursion over a list.**

```scheme
(define sumlist
  (lambda (L)
    (if (null? (cdr L))
        (car L)
        (+ (car L) (sumlist (cdr L))))))

(sumlist (list 1 2 3))       ; 6
```

Note where this one stops: at the *last element*, not at the empty list. That means `(sumlist '())` is an error. Whether that is a bug is Part 2's first question.

**Example 4: `cond`, `map`, and `apply`.**

```scheme
(define classify
  (lambda (n)
    (cond ((< n 0) 'negative)
          ((= n 0) 'zero)
          (else    'positive))))

(map classify '(-3 0 7))     ; (negative zero positive)

(define L1 '(1 2 3))
(define L2 '(4 5 6))
(map - L1 L2)                ; (-3 -3 -3)
(apply + '(1 2 3))           ; 6
```

`cond` is `if` with more than two branches. `map` takes a *function* as its first argument and applies it across a list. `apply` does the opposite: it takes one function and one list, and spreads the list out as that function's arguments, so `(apply + '(1 2 3))` is `(+ 1 2 3)`.

We will come back to both `map` and `apply` in the primer before Scheme 2's Part 4, so do not worry yet about using them fluently; for now, just get the transcript above running and matching the comments.

### What to write up

In `setup.md`: which route you used and its version, the four captured transcripts, and one error you hit along the way with the message it printed and what it turned out to mean. If nothing went wrong, go trigger the unquoted-list error deliberately and write that one up.

---

## Part 2: List Recursion

Put these in `recursion.scm`, with a test call after each one. Every function here must have a documented answer for the empty list; use `null?` or `pair?` (which returns `#t` for a nonempty list) to guard it, and say in a comment what you decided and why.

1. **`czr`**: return the last element of a list. Model it on `sumlist`, but notice that nothing has to happen on the way back up: the answer is just whatever the deepest call found.
2. **`count`**: return how many items are in a list. Use `czr` as a guide to traversing the list. Its base case cannot look at `(car L)` at all, which is the hint you need.
3. **`reverse-list`**: reverse a list using only `car`, `cdr`, and `append`. (Name it `reverse-list` so you do not collide with the built-in `reverse`; compare against the built-in when you are done.)
4. **`largest`**: return the largest element. Start from the version below, which is correct but wasteful, and improve it.

```scheme
(define largest
  (lambda (L)
    (if (null? (cdr L))
        (car L)
        (if (>= (car L) (largest (cdr L)))
            (car L)
            (largest (cdr L))))))
```

Look closely at that second branch: `(largest (cdr L))` appears **twice**, once in the `if` test and once again if the test fails. Scheme does not remember the answer from the first call; it walks all the way to the end of the list and back a second time, from scratch, just to get a value it already computed once. The improvement is not a style preference. Count the recursive calls each version makes on `'(1 2 3 4 5 6 7 8)`, where the largest element is last, and report both numbers. Your write-up should explain the difference in terms of what gets recomputed, not in terms of which one looks nicer.

Here is the hint. Add a `(let ((X y)) ...)` to the lambda, where `X` is a name and `y` is an expression. Which expression should you bind to `X` so that Scheme computes it only once? The primer before Scheme 2's Part 4 introduces `let`. Skim it now if this hint does not land.

{:start="5"}
5. **The empty-list question**: `sumlist` from Part 1 errors on `'()`. Fix it so it returns 0, and then argue in two or three sentences whether that was a bug in `sumlist` or a deliberate choice about what summing nothing should mean. There is a defensible answer either way; I am grading the argument.
{: start="5"}

### The same ideas in Python

Every idea here is in Python too.

| Idea | Scheme form | Python form |
| --- | --- | --- |
| `map` | `(map f L)` | `list(map(f, L))` |
| `filter` | `(filter p L)` | `list(filter(p, L))` |
| fold / reduce | `(fold + 0 L)` | `reduce(lambda a, b: a + b, L, 0)` |
| lambda | `(lambda (x) ...)` | `lambda x: ...` |
| `define` | `(define (f x) ...)` | `def f(x): ...` |
| closure | `(lambda (n) (lambda (x) ...))` | `lambda n: lambda x: ...` |

`reduce` is in `functools`. The table's `(fold + 0 L)` is in `srfi-1`, so a Guile run starts with `(use-modules (srfi srfi-1))`.

A worked pair, `member`, not graded in either assignment.

```scheme
(define member
  (lambda (item L)
    (cond ((null? L)             #f)
          ((equal? item (car L)) #t)
          (else                  (member item (cdr L))))))
(display (member 'b '(a b c)))   ; #t
(newline)
```

The shape is above: the empty list answers first, the step checks `(car L)` then asks about `(cdr L)`. In Python:

```python
def member(item, L):
    if not L:                    # the empty list
        return False
    if item == L[0]:             # the head
        return True
    return member(item, L[1:])   # the rest

assert member('b', ['a', 'b', 'c']) is True
assert member('q', ['a', 'b', 'c']) is False
```

`not L` tests the empty list, `L[0]` is `car`, `L[1:]` holds `cdr`.

Practice, not graded: `take(L, n)`, the first `n` items of `L`, by recursion.

```python
def take(L, n):
    pass  # replace with your code

assert take(['a', 'b', 'c', 'd'], 2) == ['a', 'b']
assert take(['a', 'b'], 5) == ['a', 'b']
```

---

## Deliverables

Submit a ZIP containing `part0.md` (both loop versions, their output, and your readability argument), `setup.md` (route, version, four transcripts, one error), and `recursion.scm`. Include the output of `recursion.scm`, either captured in a comment at the bottom of the file or pasted into a `writeup.md` answering the questions raised in Part 2. The practice steps are ungraded and do not need to be submitted.

## Self-Check Before You Submit

- Both loop versions are shown, both run, and their outputs agree; you argued which reads better and how much of that is habit.
- Your route and its version are named, all four guided examples are captured as real transcripts, and one error is written up with its message.
- `czr`, `count`, `reverse-list`, and `largest` each have a documented empty-list decision, `largest` computes `(largest (cdr L))` once, and you counted the calls both versions make on `'(1 2 3 4 5 6 7 8)`.
- Every `display` is followed by a `newline`, so nothing sits in the buffer.
- `recursion.scm` runs from top to bottom with no unbound variables and prints what the comments say it prints.

## Reflection Prompts

- Which was harder: getting Scheme installed, or getting your first recursion to terminate?  What does your answer suggest about where the real cost of a new language sits?
- Name one thing that was easier here than it would have been in Python, and one thing that was harder.

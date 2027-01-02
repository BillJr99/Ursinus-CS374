<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-functional-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Functional Programming: Pythonic and Scheme Practice

This deck goes with the in-class [Functional Programming](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-functional.md) slides.  Work through it after class, at your own pace: declarative comprehensions, what declarative buys and charges, and going further with Scheme (tail recursion, `let`/`let*`/`letrec`, quasiquoting, and the metacircular evaluator).

# Extension: Pythonic and Declarative

> Self-paced.  Nothing in class assumes it.  Model 2 showed that a comprehension and a `map`/`filter` pair compute the same thing.  This extension picks up the other question: what the comprehension *is*, why Python grew four of them, and what the declarative style costs when you pay for it.

## Four Comprehensions, One Idea

The bracket you use decides the container; everything inside is unchanged.  Predict all four outputs, then run.

<!-- run: id=cs374-liascript-functional-18 viz=env -->
```python
import sys

scores = [58, 72, 91, 64, 88, 45, 70]

# --- 1. The comprehension is not just for lists ------------------------------
as_list = [min(s + 5, 100) for s in scores if s >= 60]
as_set  = {min(s + 5, 100) for s in scores if s >= 60}
as_dict = {s: min(s + 5, 100) for s in scores if s >= 60}

print("list :", as_list)
print("set  :", sorted(as_set), "  (duplicates collapsed, order gone)")
print("dict :", as_dict)
print()

# --- 2. The double-evaluation problem, and the := fix -------------------------
calls = []


def curve(s):
    calls.append(s)
    return min(s + 5, 100)


calls.clear()
twice = [curve(s) for s in scores if curve(s) >= 70]
print("naive comprehension called curve()", len(calls), "times for", len(scores), "scores")

calls.clear()
once = [c for s in scores if (c := curve(s)) >= 70]
print("walrus comprehension called curve()", len(calls), "times")
print("same answer:", twice == once)
print()

# --- 3. Nesting: the clauses read left to right, like nested for-loops --------
pairs = [(a, b) for a in "ab" for b in [1, 2]]
print("[(a, b) for a in 'ab' for b in [1, 2]] ->", pairs)
print("   the FIRST for is the OUTER loop, exactly as if you had indented them")
print()

# --- 4. Same syntax, different brackets: laziness ------------------------------
listcomp = [n * n for n in range(100000)]
genexpr  = (n * n for n in range(100000))
print("list comprehension holds", sys.getsizeof(listcomp), "bytes")
print("generator expression holds", sys.getsizeof(genexpr), "bytes")
print()

# A generator can be asked about a collection too large to build.
print("any(n * n > 1000 for n in range(10**9)):",
      any(n * n > 1000 for n in range(10**9)))
print("   that answered without building a billion squares: it stopped at the first True")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-18) <!-- code-viz link -->

### Reading the Code

- The four brackets.  `[...]` builds a list, `{...}` a set, `{k: v ...}` a dict, and `(...)` a generator.  The clause grammar, `for` then optional `if`, never changes.  Learn it once and you have four constructions.
- The double evaluation answers CTQ 2.4 with a measurement.  The naive comprehension calls `curve` 11 times for 7 scores, because every element pays for the filter and the survivors pay again for the transformation.  The walrus operator `:=` binds the result inside the `if` so the body can reuse it, and the count drops to 7.  This is the cost of a notation with no place to put a temporary variable, and Python added `:=` largely to give it one.
- Nesting order trips nearly everyone.  `for a ... for b ...` runs `a` as the *outer* loop, the same order you would write the nested `for` statements.  That is the opposite of what the reversed reading "for b, for a" suggests.
- The generator costs 208 bytes against roughly 800 KB for the list, because it stores a recipe rather than a result.  That is CTQ 2.5's answer, and the `any(...)` line is the sharper version: a generator can answer a question about a billion elements because it stops at the first one that settles the matter.  A list comprehension would have to build all billion first.

## What Declarative Buys, and What It Charges

Put the three notations from Model 2 side by side one more time, because the equivalence is the entire argument for the style:

| Notation | The same query |
|---|---|
| Set-builder | $\{\, f(x) \mid x \in S,\ p(x) \,\}$ |
| Python | `[f(x) for x in S if p(x)]` |
| SQL | `SELECT f(x) FROM S WHERE p(x)` |

Each names a source, a filter, and a transformation, and none of them says in what order to do the work.  That silence is the point.  It is what lets SQL's optimizer apply your `WHERE` before your `SELECT`, or use an index, or run the scan on eight cores, without asking you.  You gave up control of the *how* and got machinery in return.

Python's comprehension is the small, tame version.  The language reserves the right to build the list however it likes, and in practice it does roughly what your loop would have done, slightly faster.  Prolog and SQL are the ambitious versions, where "let the machinery find it" means a query planner or a resolution engine.  Same bargain, very different scale.

And it is a bargain, not a gift.  Here is what you pay:

- You cannot step into it.  There is no line to set a breakpoint on, no place to add a `print`, and no `break` when you have seen enough.  Refactoring a comprehension back into a loop is a routine debugging move, and having to do it is the cost showing up.
- You cannot easily short-circuit it.  A list comprehension always runs to the end of the source.  A generator can stop early, which is why `any` and `next` pair with generators and not with list comprehensions.
- It stops scaling with depth.  One `for` and one `if` reads well.  Three `for`s, two `if`s, and a conditional expression in the body is a write-only line, and the loop it replaced was better.  A comprehension is a *sentence*; when it needs a paragraph, write the paragraph.
- Fluency is not universal.  The language-evaluation criteria from *Programming Paradigms* called readability relative to the reader, and comprehensions are the sharpest example in the language.  The same line is clearer to a fluent Python reader and murkier to a newcomer, and both readings are correct reports about the reader.

> **Watch out!**  "Pythonic" is a claim about idiom, not about brevity, and the two come apart in both directions.  A comprehension that has grown three clauses is short and thoroughly un-Pythonic.  An explicit loop with a good name is longer and, at that point, the idiomatic choice.  When you catch yourself defending a line because it is clever, you have stopped arguing about idiom.

### Critical Thinking Questions

20.  The dict comprehension printed its pairs in the order the scores appeared, while the set printed in an order you did not choose.  Which of those two is a *guarantee* of the language and which is an accident of the implementation?  Look it up before answering, and say how you checked.
21.  `[c for s in scores if (c := curve(s)) >= 70]` fixes the double evaluation, but a reader now has to notice that the `if` clause has a side effect on the body.  Is that a fair trade?  Give the version you would actually ship, and defend it.
22.  SQL's optimizer is free to reorder your query because you did not specify an order.  Python's comprehension has essentially no optimizer.  What would Python have to give up to earn one?  (Consider: what could `f` do that a SQL expression cannot?)
23.  A comprehension cannot `break`.  A generator plus `next` can stop whenever the consumer likes.  Explain that difference in terms of *who controls the loop*, and connect it to why `reduce` was the awkward one of the big three in Part II.
24.  Your project language will need some way to build a collection.  Decide now whether it gets a comprehension, and write two sentences for `SEMANTICS.md`: what the syntax is, and whether it is lazy.  If you say no, say what the programmer writes instead.

### Try It Yourself

```python
# TODO 1: rewrite each of these as a single comprehension, then decide, for
#         each one, whether the comprehension is actually the better code.
#         Say so explicitly. One of the three should be left as a loop.
#
#   (a) result = []
#       for w in words:
#           if len(w) > 3:
#               result.append(w.upper())
#
#   (b) counts = {}
#       for w in words:
#           counts[w] = counts.get(w, 0) + 1
#
#   (c) best = None
#       for w in words:
#           if best is None or len(w) > len(best):
#               best = w

words = ["to", "be", "or", "not", "to", "be", "that", "is", "the", "question"]

# TODO 2: write the SQL statement that corresponds to your answer for (a),
#         treating `words` as a one-column table. Then say which part of your
#         Python is the SELECT, which is the FROM, and which is the WHERE.

# TODO 3: (b) counts words. Write it as a comprehension and then explain why
#         the result is wrong, in terms of what a comprehension cannot do that
#         the loop's accumulator could. This is the one to leave as a loop.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

---

# Extension: Going Further with Scheme

> Self-paced.  Nothing in class assumes any of it.  Read it if the Scheme assignment left you wanting more, or later in the term if your team's language takes a Lisp-shaped direction.  The Scheme cells want a real REPL; the Python cells run in the page as usual.

## 9.  Where This Picks Up

You already wrote recursion over `car` and `cdr` in *Functional Programming in Scheme, Part 2*.  The base-case-plus-recursive-case shape you used there is the same one `my_reduce` used above, and the same one `evaluate` will use when it walks an AST later in the course.  This extension starts where that session stopped: what recursion *costs*, how Scheme's scoping forms differ, and how to build code out of lists on purpose.

Model 9 covers one of the most practical differences between Scheme and Python: what happens when recursion goes very deep.  Scheme guarantees that a tail-recursive function uses no more stack space than a simple loop.  So an algorithm that is naturally recursive (like traversing a million-element list) is both clear and efficient in Scheme.  Python offers no such guarantee, which is why Python programmers reach for `for` loops even when recursion would be cleaner.

> **Watch out!** `define` in Scheme is not assignment in the imperative sense.  Writing `(define x 5)` does not create a mutable variable you update later; it introduces a name binding in the current environment.  In functional Scheme style, you do not reassign `x`.  Instead, you pass updated values forward as function arguments (hence the accumulator pattern in tail recursion).  If you find yourself wanting to write `(set! x (+ x 1))` inside a loop, stop and think about how to express the same idea with a recursive accumulator parameter.

## Model 9: Tail Recursion, Scheme vs Python

A **tail call** is a recursive call that is the *last* operation in a function: no pending work remains after the call returns.  Scheme (and Racket) *guarantee* tail-call optimization (TCO), so a tail-recursive function uses O(1) stack space.  Python does not perform TCO; deep tail calls still overflow the call stack.

The cell below shows both a naive (non-tail) factorial and a tail-recursive accumulator version in Python.  It counts stack frames to make the difference concrete.

<!-- run: id=cs374-liascript-functional-19 viz=env -->
```python
import sys

def fact_naive(n):
    """Non-tail-recursive: the multiplication happens AFTER the recursive call returns."""
    if n == 0:
        return 1
    return n * fact_naive(n - 1)   # pending multiply on the stack

def fact_tail(n, acc=1):
    """Tail-recursive: accumulator carries the work; nothing left to do on return."""
    if n == 0:
        return acc
    return fact_tail(n - 1, acc * n)  # last action IS the call

# Show call-depth difference using a frame counter
def count_frames_naive(n, depth=0):
    if n == 0:
        return depth
    return count_frames_naive(n - 1, depth + 1)

def count_frames_tail(n, depth=0):
    if n == 0:
        return depth
    return count_frames_tail(n - 1, depth + 1)

print("fact_naive(10)  =", fact_naive(10))
print("fact_tail(10)   =", fact_tail(10))
print()
print("Python default recursion limit:", DEFAULT_RECURSION_LIMIT)
print()

# Show that both reach the same depth - Python cannot collapse either
print("Frames used by naive  fact(20):", count_frames_naive(20))
print("Frames used by tail   fact(20):", count_frames_tail(20))
print()

# In Scheme, the tail version would keep a FIXED stack depth.
# In Python we can simulate TCO with a trampoline:
def trampoline(f, *args):
    """Run a 'thunk-returning' function without growing the stack."""
    result = f(*args)
    while callable(result):
        result = result()
    return result

def fact_trampoline(n, acc=1):
    if n == 0:
        return acc
    return lambda: fact_trampoline(n - 1, acc * n)

print("Trampoline fact(10):", trampoline(fact_trampoline, 10))
print("Trampoline fact(100):", trampoline(fact_trampoline, 100))
print()
print("Key insight: Scheme tail calls are as cheap as loops.")
print("Python tail calls still grow the stack unless you add a trampoline manually.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-19) <!-- code-viz link -->

### Critical Thinking Questions

8.  In `fact_naive`, where is the pending multiplication "stored" between the recursive call and its return?  What data structure holds it, and what happens to that structure in a Scheme tail call?
9.  The trampoline converts recursive calls into *returned values* (thunks).  Explain in one sentence why that prevents stack growth, and identify the analogous mechanism Scheme's runtime uses.
10.  If you rewrote `sum` from *Recursion Is the Loop* above as a tail-recursive `sum-tail` with an accumulator, in what order would the additions be performed compared with the naive version?  Does the final answer change?
11.  Python's recursion limit defaults to 1000.  Name one algorithm from your CS coursework where hitting this limit would be a real practical concern, and describe how you would restructure it.

---

Model 10 asks a small but important question: when you write several name bindings together, can each one see the others?  The three forms `let`, `let*`, and `letrec` give three different answers.  The difference matters for reading Scheme code correctly, and it explains why Python's `def` and assignment behave the way they do.

## Model 10: let, let*, and letrec

Scheme's local binding forms give names to intermediate values.  They differ in *when* bindings become visible:

- `let`: all right-hand sides are evaluated in the outer environment; the bindings are parallel and independent.
- `let*`: the bindings are sequential; each right-hand side sees all previous bindings in the same `let*`.
- `letrec`: all names are in scope for all right-hand sides (required for mutually recursive local functions).

The Python simulation below models each form's scoping rule explicitly so you can observe the difference.

<!-- run: id=cs374-liascript-functional-20 viz=env -->
```python
# Simulate Scheme's let / let* / letrec scoping rules in Python

def demo_let():
    """
    Scheme:
      (let ((x 1)
            (y 2))
        (+ x y))
    All bindings use the OUTER scope.  Neither x nor y sees the other.
    """
    outer_x = 10
    # In a real 'let', both RHS are evaluated with outer_x = 10
    x = outer_x + 1   # x = 11
    y = outer_x + 2   # y = 12  (not x + 2, because let is parallel)
    result = x + y
    print(f"let:   x={x}, y={y}, x+y={result}")
    print("       Note: y used outer_x (10), NOT the new x (11)")

def demo_let_star():
    """
    Scheme:
      (let* ((x 1)
             (y (+ x 1)))   ; y CAN see x
        (+ x y))
    Sequential: each binding sees the previous ones.
    """
    x = 1
    y = x + 1   # y = 2; uses the JUST-BOUND x
    result = x + y
    print(f"let*:  x={x}, y={y}, x+y={result}")
    print("       Note: y used the new x (1), giving y=2")

def demo_letrec():
    """
    Scheme:
      (letrec ((even? (lambda (n) (if (= n 0) #t (odd?  (- n 1)))))
               (odd?  (lambda (n) (if (= n 0) #f (even? (- n 1))))))
        (even? 4))
    Both names are in scope for BOTH RHS, needed for mutual recursion.
    """
    # Python nested functions already implement letrec-like mutual visibility
    def even_q(n):
        if n == 0:
            return True
        return odd_q(n - 1)

    def odd_q(n):
        if n == 0:
            return False
        return even_q(n - 1)

    print(f"letrec: even?(4) = {even_q(4)}")
    print(f"letrec: odd?(7)  = {odd_q(7)}")
    print("        Note: even? and odd? reference each other - impossible with let or let*")

demo_let()
print()
demo_let_star()
print()
demo_letrec()
print()

# Bonus: show that let evaluates its bindings in parallel
print("--- Parallel swap (let) vs sequential (let*) ---")
a, b = 3, 7
# let swap: new_a = old_b, new_b = old_a  (evaluated simultaneously from outer scope)
new_a_let = b    # uses original b
new_b_let = a    # uses original a
print(f"let  swap: a={new_a_let}, b={new_b_let}  (correct parallel swap)")

# let* swap: sequential, so new_a is visible when new_b is evaluated
new_a_star = b           # new_a = 7
new_b_star = new_a_star  # new_b sees new_a (7), not original a (3)
print(f"let* swap: a={new_a_star}, b={new_b_star}  (WRONG - new_a leaked into new_b)")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-20) <!-- code-viz link -->

### Critical Thinking Questions

12.  In the "parallel swap" demonstration, `let` gives the correct result but `let*` does not.  Explain this in terms of evaluation order and what each binding's right-hand side is permitted to see.
13.  Why does `letrec` require all names to be in scope *before* any right-hand side is evaluated?  Construct a two-function mutual-recursion example where omitting `letrec` (using `let*` instead) would fail.
14.  Python's `def` inside a function body corresponds most closely to which Scheme binding form?  Justify your answer by pointing to the scoping rule each uses.
15.  A Scheme `let` can always be rewritten as a `lambda` application: `(let ((x 5)) body)` becomes `((lambda (x) body) 5)`.  Write out this transformation for the parallel-swap example.  What does this equivalence reveal about `let` as syntactic sugar?

---

Model 11 brings the pieces together.  You now know how Scheme evaluates expressions and how lists are constructed, so you can use Scheme's quasiquoting mechanism to build lists that are *programs* and then hand them to `eval`.  This is homoiconicity made concrete and operational.  The Python simulation in the runnable cell re-implements the same ideas so you can experiment without a Racket installation.

## Model 11: Quasiquoting and List Operations

Quasiquoting (the backtick, `\``) is a templating mechanism.  The entire form is treated as data (like `'`), *except* that subexpressions preceded by `,` (unquote) or `,@` (unquote-splicing) are evaluated.  It is the foundation of Scheme macros and a useful tool for building lists.

<!-- run: id=cs374-liascript-functional-21 viz=env -->
```python
# We cannot run Racket here, so we simulate quasiquoting semantics in Python
# to make the evaluation rules concrete.

def quasiquote(template, env):
    """
    Recursively process a nested list 'template'.
    - Strings that start with ',' are unquoted: look up the rest in env.
    - Lists that start with ',@' are spliced in.
    - Everything else is kept as-is (quoted).
    """
    if isinstance(template, list):
        result = []
        for item in template:
            if isinstance(item, list) and len(item) == 2 and item[0] == ',@':
                # Unquote-splicing: evaluate and extend
                val = env.get(item[1], [])
                if isinstance(val, list):
                    result.extend(val)
                else:
                    result.append(val)
            elif isinstance(item, str) and item.startswith(','):
                # Unquote: evaluate the name
                name = item[1:]
                result.append(env.get(name, item))
            elif isinstance(item, list):
                result.append(quasiquote(item, env))
            else:
                result.append(item)
        return result
    elif isinstance(template, str) and template.startswith(','):
        return env.get(template[1:], template)
    else:
        return template

# Example 1: basic unquote
env1 = {'x': 42, 'name': 'Alice'}
tmpl1 = ['define', ',name', ',x']
print("Template:", tmpl1)
print("Result:  ", quasiquote(tmpl1, env1))
# Equivalent Scheme: `(define ,name ,x)  with name='Alice' x=42
# => (define Alice 42)
print()

# Example 2: unquote-splicing to build a function call
env2 = {'fname': 'my-func', 'args': [1, 2, 3]}
tmpl2 = [',fname', [',@', 'args']]
print("Template:", tmpl2)
print("Result:  ", quasiquote(tmpl2, env2))
# Equivalent Scheme: `(,fname ,@args)  => (my-func 1 2 3)
print()

# Example 3: building a list of squares using quasiquote + list operations
nums = [1, 2, 3, 4, 5]

# car / cdr / cons equivalents
def car(lst): return lst[0]
def cdr(lst): return lst[1:]
def cons(x, lst): return [x] + lst
def null_p(lst): return lst == []

def my_map(f, lst):
    if null_p(lst):
        return []
    return cons(f(car(lst)), my_map(f, cdr(lst)))

def my_filter(pred, lst):
    if null_p(lst):
        return []
    if pred(car(lst)):
        return cons(car(lst), my_filter(pred, cdr(lst)))
    return my_filter(pred, cdr(lst))

def my_reduce(f, init, lst):
    if null_p(lst):
        return init
    return my_reduce(f, f(init, car(lst)), cdr(lst))

squares = my_map(lambda x: x * x, nums)
evens   = my_filter(lambda x: x % 2 == 0, nums)
total   = my_reduce(lambda a, b: a + b, 0, nums)

print("Original list:", nums)
print("Squares      :", squares)
print("Evens        :", evens)
print("Sum          :", total)
print()

# Demonstrate that (map f (filter pred lst)) composes cleanly
sum_of_even_squares = my_reduce(
    lambda a, b: a + b, 0,
    my_map(lambda x: x * x, my_filter(lambda x: x % 2 == 0, nums))
)
print("Sum of squares of even numbers:", sum_of_even_squares)
print("Expected: 4 + 16 = 20")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-21) <!-- code-viz link -->

### Critical Thinking Questions

16.  In Scheme, `` `(define ,name ,x) `` is syntactic sugar for a call to the `quasiquote` special form. Explain the difference between `,name` (unquote) and `,@name` (unquote-splicing) in terms of what the resulting list structure looks like.
17.  Macros in Scheme use quasiquoting to construct code.  If you wanted to write a `my-when` macro that desugars `(my-when test body)` into `(if test body (void))`, write out the quasiquoted template the macro body would return.
18.  The `my_map / my_filter / my_reduce` pipeline in the cell composes without intermediate variable names.  Compare this style with a Python `for`-loop equivalent and describe one advantage and one disadvantage of each.
19.  Unquote-splicing (`,@`) inserts a list's *elements* rather than the list itself.  Write a Scheme expression (or Python simulation) that uses `,@` to combine two argument lists into a single function call, and explain what would go wrong if you used `,` (plain unquote) instead.

---

## 10.  Taking It Back to the REPL

Everything above simulated Scheme semantics in Python so the cells could run in the page.  The real thing belongs in a real REPL, and you already have one open from *Functional Programming in Scheme, Part 2*: [try.scheme.org](https://try.scheme.org), or a local install.

The **Functional Programming with Scheme** assignment is where this gets written rather than read.  If you want more than it asks for, the natural next steps are the three below.

1.  *Trees, of course.*  Represent an arithmetic expression in Scheme as nested lists, like `'(* (+ 2 3) 4)`, and write `(evaluate tree)` for `+ - * /` in about fifteen lines.  Keep it.  Later in the course you will write the parser whose whole job is to *build* that list from the flat text `(2 + 3) * 4`, and comparing the two line counts is the punchline of the front half of this course.
2.  *Quote experiments.*  Using `car`, `cdr`, and `cons`, take apart the list `'(+ 1 2)` and rebuild it as `'(* 1 2)`.  You have just written a program transformer, which is all a macro is.
3.  *Tail calls for real.*  Write a tail-recursive `sum` with an accumulator and run it on a list of one million elements.  It will finish in Scheme.  Try the same depth in Python and read the traceback.

### Check Yourself on Tail Calls

Scheme guarantees that a tail-recursive call uses no additional stack. That means:

[(X)] Recursion can express iteration with constant space, so a loop is not needed for a million-element traversal
[( )] Recursive functions run faster than loops
[( )] Every recursive function is automatically tail recursive
[( )] Deep recursion is impossible

---

---

### If you explore the evaluator: reflection prompts

Answer these in your course notebook if you work through the metacircular evaluator tutorial.

**Reflection 1.**  The word "metacircular" implies the evaluator is defined in terms of itself.  Our evaluator is written in Python, not Scheme, so in what sense is it still "metacircular"?  What would it take to port our evaluator from Python into the Scheme subset our evaluator understands, and what would that accomplish?

**Reflection 2.**  The course final project asks you to extend a language interpreter.  Identify three specific features from this evaluator (the `Env` chain, `Procedure` as a closure, or TCO via trampoline) that map directly to something you will need in your final project.  For each, write one sentence explaining the connection.

**Reflection 3.**  Our evaluator has no type system: `(+ 1 "hello")` raises a Python `TypeError` that leaks through the abstraction boundary.  Describe at least two changes you would make to add a static type system to this evaluator.  Consider: where would type annotations appear in the s-expression representation?  Where in `scheme_eval` would you insert a type-checking pass?  What new data structure would represent a type error vs. a value?

---

### Further reading on metacircular evaluation

- **Runnable example archive**: [SchemeInterpreter.zip](https://www.billmongan.com/Ursinus-CS374/files/replit/SchemeInterpreter.zip): a complete reference implementation of this activity's evaluator.  Explore it after you have attempted the activity yourself.

- **SICP Chapter 4**: Abelson & Sussman, *Structure and Interpretation of Computer Programs*, 2nd ed.  The original metacircular evaluator.  MIT Press open access: [https://sarabander.github.io/sicp/](https://sarabander.github.io/sicp/)

- **"The Art of the Interpreter"**: Guy Steele & Gerald Sussman (1978).  The founding paper on meta-circular evaluation, environments, and the relationship between interpreters and compilers.  [MIT AI Memo 452.](https://dspace.mit.edu/handle/1721.1/6094)

- **Norvig's `lis.py`**: Peter Norvig's "How to Write a (Lisp) Interpreter in Python."  Norvig's version is short and clear; ours extends it with TCO and a fuller set of special forms.  Search for "Norvig lis.py" to find his blog post.

- **R7RS Scheme specification**: The current small Scheme standard.  Section 4 (Expressions) maps directly to our `scheme_eval` dispatch table.  Available at [https://small.r7rs.org/](https://small.r7rs.org/).

- **"Proper Tail Recursion and Space Efficiency"**: Will Clinger (PLDI 1998).  A careful treatment of what tail-call optimization guarantees and how to implement it correctly.

---

## Reflection Prompt

Purity forbids a function from leaving traces on the world.  That makes it trustworthy, but it also means the function *cannot do anything* (no printing, no saving) without breaking the rules.  Real programs must do things.  Where should the impurity live in a well-organized program?  Name a non-programming system (kitchen, lab, organization) organized the same way.

---

## Further Reading

- **"Why Functional Programming Matters"**: John Hughes (1990): the classic argument that *composition* is the point: https://www.cse.chalmers.se/~rjmh/Papers/whyfp.pdf
- **SICP Sections 1.1-1.3**: Abelson & Sussman: the functional core
- **Python `functools` documentation**: `reduce`, `partial`, `lru_cache`
- **Haskell Tour**: for seeing what pure FP looks like at full scale: https://www.haskell.org/tutorial/
- **"Structure and Interpretation of Computer Programs"**: online at https://sarabander.github.io/sicp/
- [Haskell Essentials](https://www.billmongan.com/Ursinus-CS374/Tutorials/HaskellEssentials): the Haskell behind this unit, covering functions, pattern matching, algebraic data types, and higher-order style.
- [Parser Combinators: Parsers as First-Class Values](https://www.billmongan.com/Ursinus-CS374/Tutorials/ParserCombinators): parsers themselves as composable higher-order functions.
- Monads (Maybe, List, IO), the monad laws, do-notation, thunks, and infinite streams: not covered in the course materials.  The [Coroutines and Generators tutorial](https://www.billmongan.com/Ursinus-CS374/Tutorials/CoroutinesAndGenerators) covers lazy, pausable computation with generators in Python.
- Abelson and Sussman.  *Structure and Interpretation of Computer Programs*, Chapter 1 (free online).
- The Racket Guide, chapters 1 through 4: https://docs.racket-lang.org/guide/
- Paul Graham.  "The Roots of Lisp" (online essay): eval in a page.
- [Build a Complete Interpreter in Python](https://www.billmongan.com/Ursinus-CS374/Tutorials/BuildAnInterpreter): its metacircular Scheme evaluator section covers s-expression parsing, environment chains, the evaluator core, the global environment, and tail-call optimization via trampoline.  You can use the same architecture for a Mini language in the Team Language Project.

---
- Continuation-passing style returns as the optional [continuations extension](https://www.billmongan.com/Ursinus-CS374/Tutorials/LanguageExtensions#continuations-and-first-class-control) of the Team Language Project.

---

Up next: *Syntax and BNF/EBNF*, where we stop writing programs and start writing down, precisely, what a program is allowed to look like.  That is the machinery Scheme almost does without, and the machinery your own language will need.

Everything in these three sessions, purity through code as data, comes back twice: in the **Functional Programming with Scheme** assignment, and in the lambda calculus sessions at the end of the term, where functions turn out to be all a language needs.

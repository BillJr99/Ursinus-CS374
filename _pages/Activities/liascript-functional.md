<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-functional.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Functional Programming

Functional programming describes *what* you want the data to become and leaves the step-by-step work to the language.  Compare it to driving directions.  Imperative programming says "turn left on Main, go two blocks, turn right": a recipe for *how* to get somewhere.  Functional programming names the destination instead.  The comparison stops there, because the language does not pick its own route; it follows the rules for `map`, `filter`, and `reduce` that you learn today.  Every modern language (Python, JavaScript, Java, Rust) now carries these ideas, and learning them gives you a shorter and clearer way to say what a program does.

## Learning Goals

By the end of this activity, you will be able to:

- Tell a pure function from an impure one, and explain why purity gives you referential transparency, easy testing, and safe parallelism
- Apply `map`, `filter`, and `reduce` to transform and combine data without writing a loop
- Write higher-order functions that take other functions as arguments and return functions, including anonymous `lambda` expressions
- Use currying and partial application to build a specialized function from a general one
- Solve iterative problems recursively, with no mutable state and no assignment
- Read Scheme's single syntactic form and explain why a language whose programs are already trees needs almost no parser
- Write a macro: a function that takes a program as data, returns a different program, and hands it back to the evaluator

This is the third and last of the sessions that open the term inside one paradigm.  You met the paradigms in *Programming Paradigms* and wrote real Scheme in *Functional Programming in Scheme, Part 2*.  Today you bring the same ideas to Python and add the discipline of purity and immutability.  The deck ends where Scheme is strangest: a program that is literally a list you can take apart and rewrite.

Arc: purity and why it pays -> the big three combinators -> higher-order thinking -> currying and partial application -> recursion without loops -> code as data

Everything in this deck is Python except Part V, which returns to the Scheme you have been writing since your first s-expressions.  Nothing here assumes the parser, the interpreter, or the type checker you build later in the term.  Where those come up, they are previews.

> **Before You Begin:** This activity assumes you can:
> - Write and call Python functions, including functions that take other functions as arguments
> - Use Python lists and explain that lists are mutable (they can be changed in place)
> - Read a `for` loop and describe what it does step by step
>
> If any of these feel shaky, review them first.

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (Manager, Recorder, Presenter, Reflector).  Think each model and question through on your own first, then talk it over with your group.  The Recorder posts your answers to the Class Activity Questions discussion board.  The Presenter reports out wherever you disagreed or found another approach.

> **How today runs.**  This deck serves two meetings.  Meeting 1 covers Parts I through III: purity, the big three combinators, and higher-order functions with currying.  Meeting 2 covers Part IV (recursion without loops) and Part V (code as data), which feed the Scheme assignment.  Meeting 2 ends with Check Your Understanding.  The exercises are homework.

---

## Key Concepts

This table defines the terms the activity uses, in plain English.  Come back to it whenever a term starts to feel slippery.

| Term | Plain-English meaning | Why it matters |
|------|-----------------------|----------------|
| **Pure function** | The output depends only on the inputs, and nothing outside the function changes | You can test, cache, substitute, and parallelize a pure function without fear |
| **Side effect** | Anything a function does besides return a value: changing data in place, printing, reading a global | Side effects are exactly what purity forbids; spotting them is a skill |
| **Immutability** | Never change existing data; build new data instead | Removes a whole class of "who changed my list?" bugs |
| **Referential transparency** | You can replace a call with its result anywhere without changing behavior | The formal reward for purity, and the license for safe refactoring |
| **`map`** | Transform every element of a list with a function | Replaces the "loop that builds a new list" pattern |
| **`filter`** | Keep only the elements that pass a test | Replaces the "loop with an `if` inside" pattern |
| **`reduce` (fold)** | Collapse a whole list into one value with a two-argument function | Replaces the "loop with an accumulator variable" pattern |
| **Higher-order function** | A function that takes a function as an argument or returns one | The mechanism behind combinators, decorators, and callbacks |
| **Lambda** | A small anonymous function written inline | Lets you hand behavior to `map`, `filter`, and `reduce` without naming it |
| **Currying / partial application** | Supply a function's arguments one at a time to build a specialized function from a general one | Turns general tools into custom ones; central to Haskell and to the lambda calculus ahead |

---

# Part I: Purity

## 1.  Functions Like Mathematics Meant

A pure function's output depends only on its inputs, and it changes nothing outside itself.  It does not change its arguments, read or write globals, print, or use randomness.  Purity buys three concrete powers:

1.  Substitution: you can replace a call with its result anywhere (this is referential transparency)
2.  Testability: no setup and no teardown, only input -> expected output
3.  Parallel safety: no shared state means no interference

Immutability is purity's partner.  Functional style does not modify a list; it produces a new one.  Run the cell below and watch what happens to `original`.

<!-- run: id=cs374-liascript-functional-1 viz=env -->
```python
# Spot the impure function, run this and observe the difference
def pure_double(xs):
    return [x * 2 for x in xs]    # produces a NEW list

def impure_double(xs):
    for i in range(len(xs)):
        xs[i] *= 2                # mutates the ARGUMENT
    return xs

original = [1, 2, 3, 4, 5]

result1 = pure_double(original)
print(f"After pure_double: original={original}, result={result1}")

result2 = impure_double(original)
print(f"After impure_double: original={original}, result={result2}")

# Surprise: original has changed! Try calling impure_double twice:
data = [1, 2, 3]
impure_double(data)
impure_double(data)
print(f"data after two calls to impure_double: {data}")   # [4, 8, 12], not [4, 4, 4]!
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-1) <!-- code-viz link -->

**Critical Thinking Questions (CTQs)**

> **CTQ 1.1** `pure_double` and `impure_double` return the same value for `[1, 2, 3]`, yet they differ in a basic way.  What is the difference, and why does it matter when a function is called more than once?

> **CTQ 1.2** The rule "calling a pure function twice with the same input always gives the same output" is called referential transparency.  Which functions in the code above have this property?  Which do not?

> **CTQ 1.3** Could `pure_double` safely run on two halves of the list in parallel and merge the results?  Could `impure_double`?  Explain.

---

A pure function behaves like a calculator: press `2 + 3` and you get `5` every time.  Model 1 gives you six functions.  Decide which behave like that calculator and which secretly remember, or change, the world around them.

## Model 1: The Purity Audit

<!-- run: id=cs374-liascript-functional-2 viz=env -->
```python
import random

LOG_LINES = ["startup", "config loaded"]  # module global

def f1(xs):           return sorted(xs)
def f2(xs):           xs.sort(); return xs
total = 0
def f3(x):            global total; total += x; return total
def f4(x):            return x + len(LOG_LINES)   # reads a global
def f5(x, factor=2):  return x * factor
def f6():             return random.random()

# Test each
data = [3, 1, 4, 1, 5]
print(f"f1([3,1,4,1,5]) = {f1(data)}, data after = {data}")
print(f"f2([3,1,4,1,5]) = {f2(data)}, data after = {data}")  # data mutated!
print(f"f3(10) twice: {f3(10)}, {f3(10)}")     # different each time!
print(f"f4(0) = {f4(0)}")
print(f"f5(7) = {f5(7)}")
print(f"f6() twice: {f6():.4f}, {f6():.4f}")   # random
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-2) <!-- code-viz link -->

### Reading the Code

- The audit asks one question per function: given the same arguments, does it always return the same value, and does it change anything outside itself?  Both halves must hold for purity.
- `f4` reads a global without writing one.  It is still impure, because "same input, same output" fails the moment somebody else changes that global.  Purity is a property of the function *and* everything it can observe.
- The mutation surprise at the top is the practical stake: `impure_double` looked like a transformation and was in fact an edit.

### Try It Yourself

Write the test that catches the impurity, then make the function pure.

<!-- run: id=cs374-liascript-functional-3 viz=env -->
```python
LOG_LINES = []

def f_impure(xs):
    LOG_LINES.append(f"called with {len(xs)} items")
    return [x * 2 for x in xs]

def f_reads_global(x):
    return x + len(LOG_LINES)

print("=== The bug purity prevents ===")
data = [1, 2, 3]
print(f"  f_reads_global(10) = {f_reads_global(10)}")
f_impure(data)                        # someone else's call, elsewhere
print(f"  f_reads_global(10) = {f_reads_global(10)}   <- same input, new answer")

# TODO 1: write an assertion that PASSES right now and FAILS after another
#         call to f_impure. That assertion is the test CTQ 1.5 asks for,
#         and the fact that you can write it is the definition of the bug.

# TODO 2: make f_reads_global pure by turning the hidden dependency into a
#         parameter. What is its new signature, and who now has to supply
#         the extra argument?

# TODO 3: f_impure both logs AND transforms. Split it into a pure transform
#         and a separate logging step. Which half can you now test without
#         any setup at all?

print("\n=== After your refactor, this should hold no matter what ===")
print("  same input -> same output, every time, forever")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-3) <!-- code-viz link -->

Expected output: `f_reads_global(10)` returns 10 and then 11, from identical arguments.  That one changed digit is the whole case for purity, made in one line.

> **CTQ 1.4** Classify each function as pure or impure.  For each impure one, name the exact disqualifying feature.

> **CTQ 1.5** `f4` reads but never writes a global.  What referential transparency property does it still forfeit?  Construct a test that would *pass* today but *fail* after appending to `LOG_LINES`.

---

# Part II: The Big Three Combinators

The next two models cover the three combinators that replace nearly every explicit loop you have written.  A combinator takes a function and a list and builds a result from them.  Each answers a question you already ask about data: what does each element look like after a change, which elements do I want to keep, and what single summary value do they produce?

> **Watch out!**  Python's `map` and `filter` do not stop you from passing in an impure function, one that prints, changes a global, or reads a file.  The combinators themselves are pure, but they run whatever function you hand them.  Make sure the lambda or function you pass in has no side effects.  Otherwise you lose the guarantees that make functional style worth using.

## 2.  Map, Filter, Reduce

$$\text{map}(f, [x_1, \dots, x_n]) = [f(x_1), \dots, f(x_n)]$$

$$\text{filter}(p, [x_1, \dots, x_n]) = [x_i \mid p(x_i) = \text{True}]$$

$$\text{reduce}(\oplus, [x_1, \dots, x_n], z) = ((z \oplus x_1) \oplus x_2) \oplus \cdots \oplus x_n$$

Each formula replaces a loop pattern you have written a hundred times.  `map` *transforms* every element, `filter` *selects* elements, and `reduce` *collapses* a list to one value.  In the `reduce` formula, $z$ is the starting value (the seed) and $\oplus$ is the two-argument function that combines the running result with the next element.

<!-- run: id=cs374-liascript-functional-4 viz=env -->
```python
from functools import reduce

scores = [88, 92, 54, 71, 67, 95, 49, 83]

# map: transform every element
curved = list(map(lambda s: min(s + 5, 100), scores))
print("curved:  ", curved)

# filter: select elements satisfying a predicate
passing = list(filter(lambda s: s >= 70, curved))
print("passing: ", passing)

# reduce: fold to one value
total = reduce(lambda acc, s: acc + s, passing, 0)
mean  = total / len(passing)
print(f"mean of passing: {mean:.1f}")

# The same pipeline composed in one expression:
pipeline_result = reduce(
    lambda acc, s: acc + s,
    filter(lambda s: s >= 70,
           map(lambda s: min(s + 5, 100), scores)),
    0)
print(f"pipeline result: {pipeline_result}")

# reduce builds ANY aggregate: maximum score
max_score = reduce(lambda a, b: a if a > b else b, scores)
print(f"max score: {max_score}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-4) <!-- code-viz link -->

> **CTQ 2.1** Rewrite the `map` call as an explicit `for` loop.  What bookkeeping did `map` absorb?  Do the same for `filter`.

> **CTQ 2.2** `reduce` with `lambda a, b: a - b` over `[10, 3, 2]` and seed 0: compute it by hand using the left-fold formula `((0 - 10) - 3) - 2`.  What is the result?  Now try seed 10 with `[3, 2]`.  What does "left fold" mean?

> **CTQ 2.3** The pipeline composes `map`, `filter`, and `reduce` in a *single expression* with no intermediate names.  Name one benefit and one cost for a reader.

---

Python gives you two roads to the same result: the `map`/`filter` combinators you just saw, and *list comprehensions*, a syntax borrowed from mathematical set-builder notation.  Model 2 puts them side by side so you can see that they produce identical results while looking quite different.  You will meet both in real Python code, and comparing them sharpens your sense of what "transforming a collection" means.

> **Watch out!**  Immutability does not mean "constant."  In Python, `x = 5` creates a variable that you could reassign at any time.  Immutability in functional programming means that once you build a data structure you never modify it; you build a new one instead.  Python's `tuple` is immutable; a `list` is not.  When you call `pure_double` above, `original` stays unchanged because the function was *written* to build a new list, not because Python enforces it.  Nothing stops you from writing an impure version.  Discipline and code review do.

## Model 2: Comprehensions vs. Combinators

Python offers *list comprehensions* as a second syntax for map plus filter:

<!-- run: id=cs374-liascript-functional-5 viz=env -->
```python
scores = [88, 92, 54, 71, 67, 95, 49, 83]

# Using map + filter
via_combinators = list(filter(lambda s: s >= 70, map(lambda s: min(s + 5, 100), scores)))

# Using list comprehension
via_comprehension = [min(s + 5, 100) for s in scores if min(s + 5, 100) >= 70]

# Are they the same?
print(f"combinators:   {via_combinators}")
print(f"comprehension: {via_comprehension}")
print(f"equal: {via_combinators == via_comprehension}")

# Generator expression (lazy, no list built until needed):
gen = (min(s + 5, 100) for s in scores if min(s + 5, 100) >= 70)
print(f"generator sum: {sum(gen)}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-5) <!-- code-viz link -->

> **CTQ 2.4** The comprehension evaluates `min(s + 5, 100)` *twice* for each element.  How would you fix this using a nested comprehension or a helper function?

> **CTQ 2.5** Generators are *lazy*: they produce elements one at a time on demand.  What advantage does this have for processing a file with 10 million lines?

A loop is *imperative*: it tells the machine *how* to build the answer, one `append` at a time.  A comprehension is *declarative*: it describes *what* collection you want and leaves the construction to the language.  The notation is borrowed from mathematics:

- set-builder: $\{\, f(x) \mid x \in S,\ p(x) \,\}$
- Python: `[f(x) for x in S if p(x)]`
- SQL: `SELECT f(x) FROM S WHERE p(x)`

All three name the source, the filter, and the transformation, and say nothing about the order of operations.  You met this declarative style in *Programming Paradigms* as the fourth paradigm.

Python programmers call the comprehension *Pythonic*, which means idiomatic for this language, not merely short.

> **CTQ 2.6** "Pythonic" and "short" clearly are not the same thing, since a deeply nested comprehension is short and nobody calls it Pythonic.  Propose a test a reader could apply to decide whether a given comprehension has crossed the line, and try it on the generator expression above.

---

Before you move on, run one pipeline entirely by hand.  Once you can produce every intermediate list on paper, `map`, `filter`, and `reduce` stop being incantations.

## Model 3: Tracing a Map-Filter-Reduce Pipeline by Hand

**Worked example.**  Trace the scores pipeline from Section 2, one stage at a time:

```
scores    [88, 92, 54, 71, 67, 95, 49, 83]
   |  map: s -> min(s + 5, 100)          (curve, capped at 100)
curved    [93, 97, 59, 76, 72, 100, 54, 88]
   |  filter: s >= 70                    (keep passing scores)
passing   [93, 97, 76, 72, 100, 88]
   |  reduce: (acc, s) -> acc + s, seed 0
total     526                            mean = 526 / 6 = 87.7
```

Here is the same computation element by element.  Notice that `map` *transforms* the two failing scores but `filter` *discards* them, so they never reach `reduce`:

| Element | After `map` (`min(s+5, 100)`) | Passes `>= 70`? | Running total in `reduce` |
|---------|-------------------------------|-----------------|---------------------------|
| 88 | 93 | yes | 0 + 93 = 93 |
| 92 | 97 | yes | 93 + 97 = 190 |
| 54 | 59 | no | 190 (unchanged) |
| 71 | 76 | yes | 190 + 76 = 266 |
| 67 | 72 | yes | 266 + 72 = 338 |
| 95 | 100 | yes | 338 + 100 = 438 |
| 49 | 54 | no | 438 (unchanged) |
| 83 | 88 | yes | 438 + 88 = 526 |

Run the cell to see the machine agree with your paper trace, one fold step at a time:

<!-- run: id=cs374-liascript-functional-6 viz=env -->
```python
from functools import reduce

scores = [88, 92, 54, 71, 67, 95, 49, 83]

curved = list(map(lambda s: min(s + 5, 100), scores))
print(f"after map:    {curved}")

passing = list(filter(lambda s: s >= 70, curved))
print(f"after filter: {passing}")

def traced_add(acc, s):
    print(f"    fold step: acc={acc:3} + {s:3} -> {acc + s}")
    return acc + s

print("reduce, step by step:")
total = reduce(traced_add, passing, 0)
print(f"total = {total}, mean = {total / len(passing):.1f}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-6) <!-- code-viz link -->

In the pipeline trace, the score 54 becomes 59 after the map stage and then vanishes.  Which statement is accurate?

[( )] `map` removed it because it was below 70
[(X)] `map` transformed it (54 -> 59) and `filter` discarded it because 59 < 70
[( )] `reduce` skipped it while folding
[( )] It was removed before the map stage ran

### Reading the Code

- Each stage is a separate line that produces a separate list, purely so the trace can print the intermediate results.  The one-expression version composes them without ever naming the intermediates.
- `reduce` is the only stage that collapses.  `map` preserves length, `filter` can only shorten, and `reduce` returns one value regardless.  Knowing which stage can change the length is most of debugging a pipeline.
- Nothing is mutated anywhere.  The "running total" column is the accumulator argument travelling from one call to the next.  That argument replaces the mutable variable an imperative loop would have needed.

### Try It Yourself

Rebuild the big three from scratch, so you can see there is nothing hidden in them.

<!-- run: id=cs374-liascript-functional-7 viz=env -->
```python
from functools import reduce

def my_map(f, xs):
    return [f(x) for x in xs]

def my_filter(p, xs):
    return [x for x in xs if p(x)]

def my_reduce(f, xs, init):
    acc = init
    for x in xs:
        acc = f(acc, x)
    return acc

scores = [54, 71, 88, 63, 95, 70]

print("=== yours against the library's ===")
print(f"  my_map    {my_map(lambda s: s + 5, scores)}")
print(f"  map       {list(map(lambda s: s + 5, scores))}")
print(f"  my_filter {my_filter(lambda s: s >= 70, scores)}")
print(f"  filter    {list(filter(lambda s: s >= 70, scores))}")
print(f"  my_reduce {my_reduce(lambda a, b: a + b, scores, 0)}")
print(f"  reduce    {reduce(lambda a, b: a + b, scores, 0)}")

# TODO 1: my_reduce uses a mutable accumulator and a for loop. Rewrite it
#         RECURSIVELY with no assignment at all. Both versions are pure
#         from the outside, so does the mutation inside matter? Argue it.

# TODO 2: define my_map using only my_reduce. Then define my_filter using
#         only my_reduce. What does that tell you about which of the three
#         is the fundamental one?

# TODO 3: my_reduce takes an explicit init. What goes wrong if you drop it
#         and start from xs[0]? Try it on an empty list and say what a
#         well-designed library should do.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-7) <!-- code-viz link -->

Expected output: each pair of lines identical.  TODO 2 is the interesting one: `reduce` is the general fold, and the other two are special cases of it.

**Critical Thinking Questions (CTQs)**

> **CTQ 3.1** Recompute the running-total column yourself to confirm 526.  Which two original scores never reach `reduce`, and which stage eliminated each one?

> **CTQ 3.2** The stage diagram builds two whole intermediate lists (`curved`, `passing`) because the code calls `list(...)`.  In the one-expression pipeline from Section 2 (no `list` calls), do those intermediate lists ever exist in memory?  Connect your answer to the laziness you observed in CTQ 2.5.

> **CTQ 3.3** The running-total column is exactly the accumulator variable from an imperative loop, yet nothing here is mutated.  Where does the "updated" accumulator live on each fold step instead?  And is `reduce` with `traced_add` still pure?  (Careful: `traced_add` prints.)

---

# Part III: Higher-Order Functions

You have already passed functions as arguments: every call to `map(lambda x: x*2, data)` hands a function to another function.  Part III adds the other direction: a function can also *return* a new function.  `make_adder(5)` is a factory: call it once and you get back a custom addition function.  The returned function is a closure: a function bundled with the values it could see when it was created.

## 3.  Functions That Make Functions

A higher-order function takes functions as arguments *or* returns functions.  Today you also *return* them, which creates parameterized behavior without classes.

<!-- run: id=cs374-liascript-functional-8 viz=env -->
```python
# make_adder returns a function; each call creates a new closure
def make_adder(n):
    return lambda x: x + n

add5 = make_adder(5)
add10 = make_adder(10)
print(f"add5(3) = {add5(3)}")       # 8
print(f"add10(3) = {add10(3)}")     # 13
print(f"add5(add10(1)) = {add5(add10(1))}")  # 16

# Function composition
def compose(f, g):
    return lambda x: f(g(x))

# Pipeline of transformations
def pipeline(*fns):
    return lambda x: reduce(lambda v, f: f(v), fns, x)

from functools import reduce

clean = pipeline(str.strip, str.lower, lambda s: s.replace(' ', '_'))
print(clean("  Hello World  "))   # "hello_world"

# twice: apply a function twice
twice = lambda f: lambda x: f(f(x))
add5_twice = twice(add5)
print(f"add5 twice applied to 0: {add5_twice(0)}")   # 10
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-8) <!-- code-viz link -->

`compose = lambda f, g: lambda x: f(g(x))` is a higher-order function because it:

[( )] Uses lambda syntax twice
[( )] Avoids mutation
[(X)] Both consumes functions as arguments and produces a function as its result
[( )] Runs in logarithmic time

---

A composed pipeline like `clean` reads as one gesture, but the machine runs it one function at a time.  Tracing a composition call by call, writing down each intermediate value, is the fastest way to see that data flows left to right through `pipeline` and right to left through `compose`.

## Model 4: Composition, Traced One Call at a Time

**Worked example.**  Trace `clean("  Hello World  ")` where `clean = pipeline(str.strip, str.lower, lambda s: s.replace(' ', '_'))`.  Because `pipeline` folds with `lambda v, f: f(v)`, the string threads through the functions in order:

| Step | Function applied | Input value | Output value |
|------|------------------|-------------|--------------|
| start | - | `"  Hello World  "` | - |
| 1 | `str.strip` | `"  Hello World  "` | `"Hello World"` |
| 2 | `str.lower` | `"Hello World"` | `"hello world"` |
| 3 | `s.replace(' ', '_')` | `"hello world"` | `"hello_world"` |

Here is the same trace as a flow diagram, next to `compose`, which runs right to left:

```bash
pipeline:  x --> [strip] --> [lower] --> [replace ' '->'_'] --> "hello_world"
compose:   compose(f, g)(x) = f(g(x))    (g runs FIRST, then f)
```

The cell below wraps each stage so it narrates itself.  It then swaps the first and last stages to show that composition order is part of the meaning:

<!-- run: id=cs374-liascript-functional-9 viz=env -->
```python
from functools import reduce

def pipeline(*fns):
    return lambda x: reduce(lambda v, f: f(v), fns, x)

def traced(name, f):
    """Wrap f so each application narrates itself."""
    def wrapper(x):
        result = f(x)
        print(f"  {name:22} {x!r:22} -> {result!r}")
        return result
    return wrapper

clean = pipeline(
    traced("str.strip", str.strip),
    traced("str.lower", str.lower),
    traced("replace ' ' -> '_'", lambda s: s.replace(' ', '_')),
)

print("clean('  Hello World  '):")
print(f"result: {clean('  Hello World  ')!r}")

# Order matters: replace first, and the edge spaces get underscored
messy = pipeline(
    traced("replace ' ' -> '_'", lambda s: s.replace(' ', '_')),
    traced("str.strip", str.strip),
    traced("str.lower", str.lower),
)
print("\nsame three functions, different order:")
print(f"result: {messy('  Hello World  ')!r}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-9) <!-- code-viz link -->

Notice that `traced` is itself a higher-order function.  It consumes a function and returns a new one with the same behavior plus narration, the same shape as `twice` and `compose`.

`compose(f, g)` returns `lambda x: f(g(x))`.  Evaluating `compose(str.lower, str.strip)("  ABC  ")` therefore:

[( )] Applies `lower` first, then `strip`
[(X)] Applies `strip` first (it is innermost), then `lower`
[( )] Applies both simultaneously
[( )] Raises an error because strings are immutable

**Critical Thinking Questions (CTQs)**

> **CTQ 4.1** Each stage's output becomes the next stage's input.  What requirement connects the *return type* of one stage to the *parameter type* of the next?  The swapped `messy` pipeline still ran without error; did it satisfy your requirement, and is "runs without error" the same as "correct"?

> **CTQ 4.2** Unroll `pipeline(f, g, h)(x)` by hand using the left-fold formula from CTQ 2.2 to show it computes `h(g(f(x)))`.  Then unroll `compose(f, g)(x)`.  Which order do you find easier to read, and why might data-pipeline libraries prefer left-to-right?

> **CTQ 4.3** `pipeline` is implemented with `reduce`, but it folds over a list of *functions* rather than numbers.  In the trace table, what plays the role of the accumulator, and what is its value after step 2?

---

If higher-order functions are factories, then currying and partial application are ways to customize the factory.  Take a general `power(base, exp)` function.  Partial application lets you say "I always want `exp=2`; give me a `square` function."  Currying goes further.  It restructures any multi-argument function so you supply arguments one at a time, producing a chain of single-argument functions.  Functional languages like Haskell use this style everywhere, and knowing it will make the lambda calculus later in the term feel natural.

## 4.  Partial Application and Currying

Partial application fixes some arguments of a function to produce a simpler one.

Currying transforms a function `f(a, b)` into `f(a)(b)`: a chain of single-argument functions.

<!-- run: id=cs374-liascript-functional-10 viz=env -->
```python
from functools import partial

# Partial application with functools.partial
def power(base, exp):
    return base ** exp

square = partial(power, exp=2)
cube   = partial(power, exp=3)

print(f"square(5) = {square(5)}")
print(f"cube(3)   = {cube(3)}")

# Manual currying
def curried_add(a):
    return lambda b: a + b

add = curried_add
print(f"add(3)(4) = {add(3)(4)}")

# Curried map: fix the function, get a list transformer
def map_with(f):
    return lambda lst: list(map(f, lst))

double_all = map_with(lambda x: x * 2)
negate_all = map_with(lambda x: -x)

data = [1, 2, 3, 4, 5]
print(f"double_all({data}) = {double_all(data)}")
print(f"negate_all({data}) = {negate_all(data)}")

# Point-free style: compose transformers without naming the data
from functools import reduce
process = lambda lst: reduce(lambda a, b: a + b,
                             filter(lambda x: x > 0,
                                    map(lambda x: x - 2, lst)), 0)
print(f"process({data}) = {process(data)}")   # sum of elements > 0 after subtracting 2
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-10) <!-- code-viz link -->

> **CTQ 4.4** `map_with(lambda x: x * 2)` returns a function.  How is this different from `map(lambda x: x * 2, data)`?  When is the list transformer version more useful?

> **CTQ 4.5** Haskell functions are automatically curried: `f x y` is always `(f x) y`.  What advantage does automatic currying give you for composing functions?

---

**End of Meeting 1.**  Meeting 2 begins here with Part IV.

# Part IV: Recursion Without Loops

In Python you have used `for` loops to walk through lists.  A `for` loop needs mutable state: a loop variable that changes on every pass.  Pure functional programming avoids mutable state entirely, so loops are off the table.  The replacement is recursion: a function solves a big problem by calling itself on a smaller piece of that problem.  Section 5 shows that `map`, `filter`, and `reduce` can themselves be written as recursive functions, which makes their structure visible and precise.

> **Watch out!**  When students first hear "no loops allowed," a common instinct is to reach for a `while True` loop with a counter.  That is still a loop.  Pure functional recursion means the function calls itself with a *smaller* argument: no loop variable, no `i += 1`, and no change to any list.  If you find yourself writing an assignment statement inside a recursive function, pause and reconsider.

## 5.  Thinking Recursively

In pure functional style there are no loops, only recursion.  Every loop corresponds to a recursive function:

<!-- run: id=cs374-liascript-functional-11 viz=env -->
```python
import sys
DEFAULT_RECURSION_LIMIT = sys.getrecursionlimit()
sys.setrecursionlimit(10000)

# Implement map recursively (no loops!)
def my_map(f, lst):
    if not lst:
        return []
    return [f(lst[0])] + my_map(f, lst[1:])

# Implement filter recursively
def my_filter(pred, lst):
    if not lst:
        return []
    head, *tail = lst
    if pred(head):
        return [head] + my_filter(pred, tail)
    return my_filter(pred, tail)

# Implement reduce recursively
def my_reduce(f, lst, init):
    if not lst:
        return init
    head, *tail = lst
    return my_reduce(f, tail, f(init, head))

# Test all three
nums = [1, 2, 3, 4, 5]
print(f"my_map(x²):     {my_map(lambda x: x**2, nums)}")
print(f"my_filter(odd): {my_filter(lambda x: x % 2 != 0, nums)}")
print(f"my_reduce(+):   {my_reduce(lambda a, b: a + b, nums, 0)}")

# Recursive sum, no loop, no accumulator variable
def rsum(lst):
    if not lst: return 0
    return lst[0] + rsum(lst[1:])

print(f"rsum({nums}) = {rsum(nums)}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-11) <!-- code-viz link -->

> **CTQ 5.1** Each recursive function has a base case and a recursive case.  Identify them for `my_map`.  What guarantees the recursion terminates?

> **CTQ 5.2** `my_reduce(f, lst, init)` uses `init` as an accumulator.  Trace `my_reduce(lambda a, b: a - b, [3, 2, 1], 10)` step by step.  What is the result?

> **CTQ 5.3** Python has a default recursion limit of 1000.  Haskell compiles tail-recursive functions to loops.  What is a "tail call," and why can't Python's `rsum` be optimized this way?

---

Section 6 pushes recursion in two new directions: *mutual* recursion (two functions that call each other) and *structural* recursion (recursing along the shape of nested data instead of a numeric counter).  It also includes a fully functional merge sort with no mutation anywhere.  First, study the worked example below.  It shows how to turn an imperative loop into a functional composition, one step at a time.

**Worked Example: Imperative -> Functional**

Suppose you have this imperative code, which sums the squares of all even numbers in a list:

```python
# Imperative version. 5 statements, 2 mutation points
result = 0
for x in nums:
    if x % 2 == 0:
        result += x ** 2
```

Here is how to turn it into a functional composition, step by step.

Step 1.  Name the three loop concerns separately:
- *Filter*: keep only even numbers -> `x % 2 == 0`
- *Transform*: square each kept number -> `x ** 2`
- *Aggregate*: sum the results -> `+`

Step 2.  Write each concern as a lambda:

```python
is_even  = lambda x: x % 2 == 0
square   = lambda x: x ** 2
add      = lambda a, b: a + b
```

Step 3.  Assemble with `filter`, `map`, and `reduce`:

```python
from functools import reduce
result = reduce(add, map(square, filter(is_even, nums)), 0)
```

Step 4.  Inline the lambdas for a one-liner (optional):

```python
result = reduce(lambda a, b: a + b,
                map(lambda x: x**2,
                    filter(lambda x: x % 2 == 0, nums)), 0)
```

The result is identical to the loop.  The difference: the functional version has no mutation (`result` is never reassigned) and no loop variable, and each concern is a named, testable piece.

## 6.  Mutual Recursion and Structural Recursion

<!-- run: id=cs374-liascript-functional-12 viz=env -->
```python
import sys
sys.setrecursionlimit(10000)

# Mutual recursion: is_even and is_odd define each other
def is_even(n):
    if n == 0: return True
    return is_odd(n - 1)

def is_odd(n):
    if n == 0: return False
    return is_even(n - 1)

print(f"is_even(10) = {is_even(10)}")
print(f"is_odd(7)   = {is_odd(7)}")

# Structural recursion over a tree (nested lists)
def tree_sum(tree):
    """Sum all numbers in a nested list tree."""
    if isinstance(tree, (int, float)):
        return tree
    return sum(tree_sum(child) for child in tree)

nested = [1, [2, [3, 4], 5], [6, 7]]
print(f"tree_sum({nested}) = {tree_sum(nested)}")

# Flatten a nested list
def flatten(lst):
    if not lst: return []
    head, *tail = lst
    if isinstance(head, list):
        return flatten(head) + flatten(tail)
    return [head] + flatten(tail)

print(f"flatten({nested}) = {flatten(nested)}")

# Merge sort: purely functional, no mutation
def merge(xs, ys):
    if not xs: return ys
    if not ys: return xs
    if xs[0] <= ys[0]:
        return [xs[0]] + merge(xs[1:], ys)
    return [ys[0]] + merge(xs, ys[1:])

def mergesort(lst):
    if len(lst) <= 1: return lst
    mid = len(lst) // 2
    return merge(mergesort(lst[:mid]), mergesort(lst[mid:]))

print(f"mergesort([5,2,8,1,9,3]) = {mergesort([5,2,8,1,9,3])}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-12) <!-- code-viz link -->

> **CTQ 6.1** `tree_sum` recurses on the *structure* of the data, not a loop counter.  What property of the tree guarantees this terminates?

> **CTQ 6.2** `mergesort` produces new lists at each step: it never mutates the input.  What is the memory cost compared to in-place quicksort?  Is purity free?

---

## Model 5: Recursion in a Single Expression

Everything above was Python written in a functional *style*.  Here is the same recursion with nowhere left to hide: no `def`, no statement, and no name except the one the lambda needs to call itself.

<!-- run: id=cs374-liascript-functional-13 viz=env -->
```python
# Define sumlist using a lambda and recursion.  This is the Scheme
# definition from the Scheme session, transliterated one symbol at a time:
#
#   (define sumlist (lambda (L) (if (null? (cdr L)) (car L) (+ (car L) (sumlist (cdr L))))))
#
# L[0] is (car L); L[1:] is (cdr L); len(L) == 1 is (null? (cdr L)).

sumlist = lambda L: L[0] if len(L) == 1 else L[0] + sumlist(L[1:])

print(f"  sumlist([1, 2, 3])        = {sumlist([1, 2, 3])}")
print(f"  sumlist([4])              = {sumlist([4])}")
print(f"  sumlist(list(range(101))) = {sumlist(list(range(101)))}")

# The same shape, with the operator lifted out into a parameter.  This is
# oplist from the Scheme session, and it is also reduce with the argument
# order rearranged.
oplist = lambda op, L: L[0] if len(L) == 1 else op(L[0], oplist(op, L[1:]))

import operator
print()
print(f"  oplist(add, [2, 4, 6])    = {oplist(operator.add, [2, 4, 6])}")
print(f"  oplist(mul, [2, 4, 6])    = {oplist(operator.mul, [2, 4, 6])}")
print(f"  oplist(max, [2, 9, 6])    = {oplist(max, [2, 9, 6])}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-13) <!-- code-viz link -->

### Reading the Code

- The conditional expression `a if test else b` is Python's `if` *as an expression*, which is the only kind Scheme has.  That is why the transliteration works symbol for symbol.
- `sumlist` refers to itself by name inside its own body.  This works because the name is bound before the lambda is ever called.  It is also the reason the lambda calculus needs the Y combinator: strip the name away and recursion becomes hard.
- `oplist` is `sumlist` with the operator promoted to a parameter.  Once you see that, `reduce` stops being a library function you memorize and becomes a shape you recognize.

### Critical Thinking Questions

1.  What does this code do?  How does it do it?
2.  What are the advantages of programming this way?

---

## Model 6: Purity Buys Parallelism

Part I claimed that pure functions parallelize safely because there is no shared state to protect.  Here is that claim as code you can time.  Nothing below takes a lock, and nothing needs one.

<!-- run: id=cs374-liascript-functional-14 viz=env -->
```python
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import reduce
import operator, time

# A pure function: it does not depend on or modify any shared state.
def factorial(n):
    return reduce(operator.mul, range(1, n + 1), 1)

# Another pure function, built from the first.
def sum_of_factorials(numbers):
    return sum(map(factorial, numbers))

def run(numbers, workers):
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(factorial, n): n for n in numbers}
        results = {}
        for future in as_completed(futures):
            n = futures[future]
            try:
                results[n] = future.result()
            except Exception as exc:
                print(f"  factorial of {n} raised {exc}")
    return time.perf_counter() - start, results

numbers = [5, 7, 10, 12, 15]
for workers in (1, 2, 4, 8):
    elapsed, results = run(numbers, workers)
    print(f"  {workers} worker(s): {elapsed * 1000:7.2f} ms")

_, results = run(numbers, 4)
print()
print(f"  factorials:        { {n: results[n] for n in sorted(results)} }")
print(f"  sum of factorials: {sum_of_factorials(numbers)}")
print()
print("  No locks, no ordering constraints, no shared mutable state.  The only")
print("  reason this is safe is that factorial is pure.  Make it write to a")
print("  global and every one of those guarantees evaporates.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-14) <!-- code-viz link -->

### Reading the Code

- `as_completed` hands back results in whatever order they finish.  That is fine here, because each call is independent, so order carries no meaning.  That is a property of purity, not of the executor.
- The results come back into a dict keyed by input, so the answer is reproducible even though the schedule is not.  A pure function plus a deterministic key gives a deterministic output.
- Look at the timings carefully before you conclude anything about speed.  These factorials are small, and Python threads share one interpreter lock.  The *safety* is real; the *speedup* here mostly is not.  Question 3 is about that gap.

### Critical Thinking Questions

3.  Time the following program for various numbers of threads and values for `numbers`.  What do you notice?  Then say which part of your answer is about purity and which part is about Python.

---

# Part V: Code as Data

## 7.  Everything Is (operator operands...)

Scheme has one syntactic form: the parenthesized prefix application `(f a b c)`.  Arithmetic is not special: `(+ 2 3)` is 5, and `(* (+ 2 3) 4)` is 20.  Definitions, conditionals, and functions are *special forms* wearing the same parentheses:

```scheme
(define pi 3.14159)
(define (square x) (* x x))
(if (> x 0) "positive" "not positive")
(lambda (x) (* x x))
```

Notice what vanished.  There is no precedence (prefix notation needs none, because the nesting makes the tree explicit), no associativity rules, and no statement-versus-expression divide (everything is an expression with a value).  The parentheses *are* the tree, written by hand.

Bank that.  The next stretch of this course builds the machinery that recovers exactly that tree from flat infix text: grammars, then derivations and ambiguity, then a precedence ladder, then a recursive descent parser, then the abstract syntax tree (AST) that the parser finally hands to an interpreter.  Every piece of it exists because `2 + 3 * 4` does not say what it means.  When you meet the ladder grammar, come back to this page.

---

In Python, a parser has to work hard to turn the flat text `2 + 3 * 4` into a tree that captures precedence.  In Scheme, the programmer *writes* the tree.  Model 7 asks you to feel the difference by doing the translation yourself, before you write a line of the parser it makes unnecessary.

## Model 7: Trees Without a Parser

### Critical Thinking Questions

4.  Translate `2 + 3 * 4` and `(2 + 3) * 4` into Scheme.  Which required parentheses beyond the operators' own, and why does the question almost not make sense?
5.  Draw, by hand, the tree that `2 + 3 * 4` *means*: the multiplication has to happen first, so it hangs below the addition.  Now write the Scheme expression beside your drawing and state the relationship in one sentence.  Keep the page; later in the course you will build a parser whose entire output is that drawing.
6.  A Scheme "lexer" needs roughly four token types.  Name them.  Then predict what a Scheme "parser" would have to do, given that the nesting is already explicit in the text.
7.  What did Scheme's designers *pay* for this uniformity, in the four criteria from *Programming Paradigms, Evaluating Languages, and an Introduction to Functional Programming*?  (Ask anyone who has counted parentheses.)

---

## 8.  The Big Idea: Homoiconicity

`'(+ 1 2)` is a list whose first element is the symbol `+`.  The program is a data structure that the language itself can manipulate, and `(eval '(+ 1 2))` runs it.  This property is called **homoiconicity**.  It is why Lisp dialects have macros: functions that receive *code as lists*, transform it, and hand the result back to the evaluator.  The abstract syntax tree that most languages make you build out of classes is, in Scheme, the list you typed.

## Model 8: Homoiconicity, Executed

The claim above is easy to nod at and hard to feel.  Here it is as code you can run.  A Scheme program is a list, so we represent it as a Python list and evaluate it.  Then we write a macro: an ordinary function that takes a program as data, returns a different program as data, and hands it back to the evaluator.

<!-- run: id=cs374-liascript-functional-16 viz=env -->
```python
# A Scheme program IS a list. In Python, we write it as a Python list.
#   (+ 1 2)            ->  ["+", 1, 2]
#   (if (> x 0) 1 -1)  ->  ["if", [">", "x", 0], 1, -1]

import operator

BUILTINS = {
    "+": operator.add, "-": operator.sub, "*": operator.mul,
    ">": operator.gt,  "<": operator.lt,  "=": operator.eq,
}

def sch_eval(expr, env):
    if isinstance(expr, str):                 # a symbol: look it up
        return env[expr]
    if not isinstance(expr, list):            # a number: itself
        return expr

    head, *rest = expr
    if head == "quote":                       # (quote X) -> X, unevaluated
        return rest[0]
    if head == "if":
        test, conseq, alt = rest
        return sch_eval(conseq if sch_eval(test, env) else alt, env)
    if head == "let":
        (name, value), body = rest[0], rest[1]
        return sch_eval(body, {**env, name: sch_eval(value, env)})

    fn = sch_eval(head, env)
    return fn(*[sch_eval(a, env) for a in rest])

def show(expr):
    if isinstance(expr, list):
        return "(" + " ".join(show(e) for e in expr) + ")"
    return str(expr)

env = {**BUILTINS, "x": 7}

print("=== 1. A program is a list, and it runs ===")
program = ["+", 1, ["*", 2, 3]]
print(f"  as data:  {program}")
print(f"  as text:  {show(program)}")
print(f"  evaluated: {sch_eval(program, env)}")

print("\n=== 2. Quote turns a program back into data ===")
quoted = ["quote", ["+", 1, ["*", 2, 3]]]
print(f"  {show(quoted):24} -> {sch_eval(quoted, env)}")
print("  The SAME list. Evaluated it is 7; quoted it is a three-element list.")

print("\n=== 3. Programs are inspectable, because they are just lists ===")
def count_nodes(e):
    return 1 if not isinstance(e, list) else 1 + sum(count_nodes(c) for c in e)
print(f"  {show(program)} has {count_nodes(program)} nodes")
print(f"  its operator is {program[0]!r}, its second argument is {program[2]}")

print("\n=== 4. A MACRO: a function from program to program ===")
def unless_macro(form):
    """(unless test body)  ->  (if test 0 body)"""
    _, test, body = form
    return ["if", test, 0, body]

source   = ["unless", [">", "x", 100], ["*", "x", 2]]
expanded = unless_macro(source)
print(f"  you wrote:   {show(source)}")
print(f"  macro made:  {show(expanded)}")
print(f"  which runs to: {sch_eval(expanded, env)}")
print("  'unless' is not in the evaluator. A user added it, in six lines,")
print("  without touching the language implementation.")

print("\n=== 5. Why Python cannot do this as easily ===")
print("  In Python, 'if x > 100: ...' is syntax, parsed into an AST object")
print("  by the interpreter before your code ever sees it. In Scheme the")
print("  program was ALREADY the data structure, so no parsing step stands")
print("  between you and it. That is homoiconicity, and macros are the payoff.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-16) <!-- code-viz link -->

### Reading the Code

- `sch_eval` is about twenty lines and needs no parser.  The *Recursive Descent Parsing* session exists because most languages do not hand you the tree.  Scheme does, and that is what the One Syntax Rule buys.
- `quote` is the only form that returns its argument untouched.  Everything else recurses.  That one special case is the door between program and data, in both directions.
- `unless_macro` is an *ordinary function*.  It takes a list, returns a list, and the evaluator never knows a macro was involved.  Compare that with what adding `unless` will cost you in the interpreter you build this term: a new AST node, a parser change, and an evaluator branch.
- `count_nodes` works on programs for the same reason it would work on any nested list: there is no difference between the two.

> **Watch out!**  Homoiconicity is not "Lisp has `eval`."  Python has `eval` too, and it takes a *string* that must be parsed.  The Scheme property is that the program is already the data structure the evaluator consumes, so transforming code needs no parsing and no printing back to text.  That is why Lisp macros compose and string-based code generation does not.

### Try It Yourself

Add a form to the language without touching the evaluator.

<!-- run: id=cs374-liascript-functional-17 viz=env -->
```python
import operator

BUILTINS = {"+": operator.add, "-": operator.sub, "*": operator.mul,
            ">": operator.gt,  "<": operator.lt,  "=": operator.eq}

def sch_eval(expr, env):
    if isinstance(expr, str):   return env[expr]
    if not isinstance(expr, list): return expr
    head, *rest = expr
    if head == "quote": return rest[0]
    if head == "if":
        test, conseq, alt = rest
        return sch_eval(conseq if sch_eval(test, env) else alt, env)
    if head == "let":
        (name, value), body = rest[0], rest[1]
        return sch_eval(body, {**env, name: sch_eval(value, env)})
    fn = sch_eval(head, env)
    return fn(*[sch_eval(a, env) for a in rest])

def show(expr):
    if isinstance(expr, list):
        return "(" + " ".join(show(e) for e in expr) + ")"
    return str(expr)

env = {**BUILTINS, "x": 7, "y": 3}

# TODO 1: write a macro for `when`:  (when test body) -> (if test body 0)
def when_macro(form):
    return form            # replace me

# TODO 2: write a macro for `double`: (double e) -> (* e 2)
#         Then apply it to (double (+ x y)) and check you get 20.
#         Careful: does your macro evaluate `e` once, or twice? Look at
#         (* e 2) versus (+ e e) and say which you wrote and why it matters.
def double_macro(form):
    return form            # replace me

# TODO 3: write a macro `swap-args` that takes (op a b) and returns (op b a).
#         Apply it to (- 10 3). What comes out, and what does that tell you
#         about how much power a macro has over code you wrote?

for name, macro, src in [("when",   when_macro,   ["when", [">", "x", 0], ["*", "x", 10]]),
                         ("double", double_macro, ["double", ["+", "x", "y"]])]:
    expanded = macro(src)
    print(f"  {name:8} {show(src):28} -> {show(expanded):28}", end="  ")
    try:
        print(f"= {sch_eval(expanded, env)}")
    except (KeyError, TypeError) as e:
        print(f"(not expanded yet: {type(e).__name__})")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-functional-17) <!-- code-viz link -->

Expected output as written: both lines report that the macro has not been written yet.  The unexpanded form still has `when` or `double` at its head, and the evaluator has never heard of either.  Once your macros return real forms, you should see `70` and `20`.

---


# Check Your Understanding

Which of the following is a *pure* function?

[( )] `def f(lst): lst.append(1); return lst`
[(X)] `def f(lst): return lst + [1]`
[( )] `def f(x): print(x); return x`
[( )] `def f(): return time.time()`

---

Scheme's One Syntax Rule is that every compound form is `(operator operand ...)`. The practical consequence is:

[(X)] The program is already a tree when you type it, so the parser has almost nothing to do
[( )] Scheme programs are shorter than equivalent Python
[( )] Precedence is decided by a table at run time
[( )] Every Scheme program is a single expression

---

`(+ 1 2)` evaluates to 3; `'(+ 1 2)` is a three-element list. The quote:

[(X)] Suppresses evaluation, handing you the program itself as data
[( )] Converts the list to a string
[( )] Marks the expression as a comment
[( )] Makes evaluation lazy rather than eager

---

A Lisp macro differs from a function in that:

[(X)] It receives its argument as unevaluated code and returns code, which the evaluator then runs
[( )] It runs faster because it is compiled
[( )] It can access global variables that functions cannot
[( )] It may only be defined at the top level

---

Python has `eval` too. Homoiconicity is still different because:

[(X)] Python's `eval` takes a string that must be parsed; in Scheme the program is already the data structure the evaluator consumes
[( )] Python's `eval` is slower
[( )] Python cannot represent nested lists
[( )] Python's `eval` cannot see local variables

---

**In-class work stops here.**  Everything below is homework and going-deeper material.  Attempt the exercises before the related assignment.

## Exercises (Homework: ~95 minutes total)

### Exercise 1: Replace Loops With map, filter, and reduce (15 min)

Rewrite each of the following using `map`, `filter`, and `reduce`, with no loops or assignments:
- (a) lengths of all words longer than 3 in a sentence
- (b) product of all odd numbers in a list (use `reduce`)
- (c) word count of a string: split, map each word to 1, reduce with +

### Exercise 2: Higher-Order Toolkit (15 min)

Implement and test:
- `compose(f, g)`: apply g then f
- `twice(f)`: apply f two times
- `n_times(f, n)`: apply f exactly n times
- `pipeline(*fns)`: compose any number left-to-right

Demo: `pipeline(str.strip, str.lower, lambda s: s.split())` on `"  Hello World  "`.

### Exercise 3: My Map and Reduce (20 min)

Implement `my_map` and `my_reduce` recursively (no `for` or `while`).  Test each against the built-in on 5 inputs.  Then implement `my_zip(lst1, lst2)` and `my_flatten(nested)` recursively.

### Exercise 4: Purity Refactor (20 min)

Take the impure `f2` and `f3` from Model 1 and refactor them to be pure.  Then write tests that pass for the pure version but fail (or behave unexpectedly) for the impure version.

### Exercise 5: No-Assignment Challenge (25 min)

Compute the average word length of a paragraph using **exactly one expression**: no statements and no intermediate variable names (except the function parameter).  Then discuss: when does point-free style help, and when does it hurt readability?

---

# Going Further (self-paced)

Declarative Python and more Scheme are in the [Pythonic and Scheme Practice](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-functional-practice.md) deck, then the tutorials: [Python for Language Work](https://www.billmongan.com/Ursinus-CS374/Tutorials/PythonForLanguageWork) and [Scheme Essentials](https://www.billmongan.com/Ursinus-CS374/Tutorials/SchemeEssentials); continuations live in [Environments and Extensions](https://www.billmongan.com/Ursinus-CS374/Tutorials/EnvironmentsExtensions).

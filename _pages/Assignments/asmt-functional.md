---
layout: assignment
permalink: /Assignments/Functional
title: "CS374: Principles of Programming Languages - Functional Programming"

info:
  coursenum: CS374
  purpose: "To build fluency in the functional paradigm.  Everyone completes a shared core (pure functions, higher-order functions, and recursive structures with fold), and then takes one self-chosen direction deeper.  Your team will weigh this paradigm as a design option for its own language."
  tilt:
    task: "Complete the two core parts (pure functions with higher-order combinators, and recursive structures with a generic fold), then choose ONE direction and carry it to depth: closures and lazy generators, CPS and call/cc, Church encodings, combinatory logic, parallel functional programming, declarative logic programming in Prolog, or a scoped open-source contribution to a functional-language ecosystem."
    criteria: "I grade the core on honoring the no-loop and no-assignment constraints and on fully generic tree and list operations, and I grade your chosen direction on reaching its stated depth.  The direction-depth rubric row applies equally to every direction.  The rubric below breaks it down in full."
  points: 100
  goals:
    - To write pure functions and higher-order functions in Python using map, filter, reduce, and recursion without loops or assignment
    - To implement recursive data structures including trees and linked lists with map and fold operations
    - "To take the paradigm shift to depth along one self-chosen direction: closures and lazy generators, continuation-passing style and call/cc, Church encodings, combinatory logic, parallel functional programming, declarative logic programming in Prolog, or a scoped open-source contribution to a functional-language ecosystem"
  rubric:
    - weight: 25
      description: "Core: Pure Functions and Higher-Order Functions (Goal 1: write pure functions and higher-order functions using map, filter, reduce, and recursion without loops or assignment)"
      preemerging: The solutions rely pervasively on loops and assignment, or fail to run due to major errors
      beginning: Most solutions run but several use loops or assignment where the directions forbid them, or combinator usage is incorrect (e.g., map returns a map object that is never consumed)
      progressing: All solutions are correct and respect the no-loop and no-assignment constraints, but combinators are used awkwardly (e.g., reduce used where map would suffice, or lambda where a named function would be clearer)
      proficient: Correct solutions use map, filter, reduce, and recursion idiomatically throughout with no loops or assignment in solution bodies, demonstrating Goal 1; the compose function works for any arity; my_map and my_reduce are property-tested against the built-ins; each function is documented with its type signature and one-sentence description; and the functional theory questions are answered with a correct referential-transparency demonstration and paradigm placements
    - weight: 25
      description: "Core: Recursive Data Structures (Goal 2: implement recursive data structures including trees and linked lists with map and fold operations)"
      preemerging: The tree or linked-list structures are missing, or the recursive cases do not terminate
      beginning: The structures are defined but tree_map or tree_fold is missing, or the linked-list fold does not handle the empty-list base case
      progressing: All structures and operations are implemented correctly for the provided test cases, but the functions are not generic, e.g., tree_fold is hardcoded to addition rather than taking a combining function
      proficient: Both the binary tree and the linked-list structures are defined as dataclasses; tree_map, tree_fold, list_map, and list_fold all take a function argument and work for any operation, demonstrating Goal 2; flatten and depth are implemented in terms of fold; and all operations are tested with at least four inputs including edge cases (empty list, single-node tree)
    - weight: 50
      description: "Direction Depth (Goal 3: carry your chosen direction, closures and lazy generators, CPS and call/cc, Church encodings, combinatory logic, parallel functional programming, declarative logic programming in Prolog, or a scoped open-source contribution to a language ecosystem, to its stated depth)"
      preemerging: "The direction work is absent, or does not use the direction's defining mechanism, e.g., factories that use global state instead of closures, a CPS interpreter whose cases return values directly instead of calling k, encodings that are never reduced, a reducer that cannot contract a single redex, a \"parallel\" map that is sequential, Prolog clauses that never rely on unification/backtracking (e.g., only ground facts, no rules), or an open-source \"contribution\" with no functional-paradigm substance (a typo fix or formatting-only change)"
      beginning: "The direction's defining mechanism is present but one or more of its required components is incorrect or missing, e.g., generators that materialize the whole sequence before yielding, continuations threaded incorrectly through compound expressions, substitution that captures variables on the adversarial tests, combinator rules misapplied, parallel results never verified against the sequential baseline, Prolog solutions that solve some curated problems but omit the bidirectional-relation demonstration or the backtracking enumeration, or an open-source contribution submitted without tests or documentation, or with no maintainer exchange (or documented attempt) recorded"
      progressing: All of the direction's required components work correctly for the provided cases, but items on the direction's depth checklist are incomplete; the demonstrations, measurements, or analyses that turn a working artifact into an argued one
      proficient: Every item on the chosen direction's depth checklist is met, all required components work on provided and edge cases, and the writeup connects the direction back to the core, stating precisely what Parts 1 and 2's pure-function and fold disciplines contributed to the direction work, demonstrating Goal 3 at full depth
  readings:
    - rtitle: "Functional Programming Activity, including the Scheme extension for Direction C"
      rlink: "Activities/liascript-functional.md"
      liapage: true
    - rtitle: "Lambda Calculus Part 2 Activity"
      rlink: "Activities/liascript-lambdacalculus2.md"
      liapage: true
    - rtitle: "The Power of Prolog (Markus Triska): Direction F"
      rlink: "https://www.metalevel.at/prolog"
    - rtitle: "SWISH: SWI-Prolog in the Browser (Direction F)"
      rlink: "https://swish.swi-prolog.org/"
    - rtitle: "Prolog in the Browser with SWISH"
      rlink: "../Tutorials/Prolog"
    - rtitle: "Make-a-Lisp (mal): Direction G target"
      rlink: "https://github.com/kanaka/mal"
    - rtitle: "Strudel (TidalCycles): Direction G target"
      rlink: "https://github.com/tidalcycles/strudel"
    - rtitle: "tree-sitter: Direction G target"
      rlink: "https://tree-sitter.github.io/tree-sitter/"

tags:
  - functional
  - closures
  - generators
  - higher-order-functions
  - continuations
  - lambda-calculus
  - combinators
  - parallelism
  - logic-programming
  - prolog
  - open-source

---

> **Not assigned in Fall 2026.**  This assignment is not part of the Fall 2026 schedule, and nothing on this page is graded this term.  Its directions remain available as reference material: continuations, Church encodings, logic programming, and open-source contribution each appear as optional extensions in the [Team Language Project's Extensions Menu]({{ site.baseurl }}/Tutorials/LanguageExtensions).

You will write Python in the functional style: no loops and no assignment statements in Part 1, only functions that transform values.  Everyone builds the same two-part core, and then you take **one** direction further.

- **Build:** Part 1 (pure and higher-order functions), Part 2 (a tree and a linked list, each with a fold), and one direction from Part 3.
- **Hand in:** one ZIP with your code, your tests, their output, and a one-page `readme.md`.  See [Deliverables](#deliverables).
- **Run and test:** `python3 test_functional.py`, from your project folder.
- **Graded on:** Part 1 (25 points), Part 2 (25 points), and the depth of your direction (50 points).  The rubric is on this page.

Read Parts 1 and 2 and only the direction you choose.  Budget 6-8 hours for the direction, and finish the core first.

## Set Up

You need Python 3.10 or newer and only its standard library.  The [dev environment page]({{ site.baseurl }}/Tutorials/DevEnvironment) covers installation and the terminal.  Make a folder named `cs374-functional` with these files:

| File | What goes in it |
|---|---|
| `higher_order.py` | Part 1 functions |
| `recursive_structures.py` | Part 2 functions |
| `test_functional.py` | every assertion, for the core and your direction |
| `readme.md` | your writeup |
| your direction's files | named in its section |

If you see `ModuleNotFoundError`, your terminal is in a different folder: `cd` into `cs374-functional`.

---

## Part 1 (Core): Pure Functions and Higher-Order Functions

A pure function's output depends only on its inputs, and it changes nothing outside itself.  A higher-order function takes or returns a function.  The [Functional Programming activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-functional.md) explains `map`, `filter`, `reduce`, closures, and recursion on lists; keep it open.

**The rule:** no `for`, no `while`, and no assignment (`=`) inside a Part 1 function body.  Use `map`, `filter`, `functools.reduce`, `lambda`, recursion, `if`, `raise`, and `return`.  Test code may loop and assign.  Every function needs a type signature and a one-sentence description, as below.

### Step 1.1: Write the Functions

Start `higher_order.py` with this code.  `total_length` is the worked example.  Read it from the inside out: keep the long words, turn each into its length, then add the lengths, starting from the seed `0`.

```python
# higher_order.py
from functools import reduce

# total_length: list[str] -> int
# Total characters across the words longer than three letters.
def total_length(words):
    return reduce(lambda acc, n: acc + n,
                  map(len, filter(lambda w: len(w) > 3, words)),
                  0)

# product_of_odds: list[int] -> int
# Product of the odd numbers; 1 when there are none.
def product_of_odds(nums):
    ...

# longest: list[str] -> str
# The longest word, found with a single reduce; the first one on a tie;
# ValueError on an empty list.
def longest(words):
    ...

# flatten_once: list[list] -> list
# One level of flattening, using reduce; no itertools.
def flatten_once(lists):
    ...

# compose: (*Callable) -> Callable
# Left-to-right composition: compose(f, g, h)(x) == h(g(f(x))).
# TODO: say here what compose() with no arguments returns.
def compose(*fns):
    ...

# my_map: (Callable, list) -> list
# f applied to each x in xs, in order; recursive, with no comprehension.
def my_map(f, xs):
    ...

# my_reduce: (Callable, list, Any) -> Any
# A recursive left fold: combine seed with each x in xs, left to right.
def my_reduce(f, xs, seed):
    ...
```

- `longest`: the accumulator is the best word so far.
- `compose` must work for any number of functions.  Use `reduce` over `fns`: the accumulator is itself a function, "everything composed so far," and the seed is the identity function.
- `my_map` and `my_reduce`: the base case is the empty list.  Otherwise use the head `xs[0]`, and recurse on the tail `xs[1:]`.

### Step 1.2: Test Them

Start `test_functional.py` with this code.  The assertions follow the order above, so the first one that fails names the function to work on next.

```python
# test_functional.py
from functools import reduce
from higher_order import (total_length, product_of_odds, longest,
                          flatten_once, compose, my_map, my_reduce)

assert total_length(["hi", "hello", "world", "it"]) == 10
assert product_of_odds([1, 2, 3, 4, 5]) == 15
assert product_of_odds([]) == 1
assert longest(["cat", "elephant", "dog"]) == "elephant"
assert flatten_once([[1, 2], [3], [4, 5]]) == [1, 2, 3, 4, 5]
assert compose(str.strip, str.lower, len)("  Hello  ") == 5
# TODO: at least three assertions for each function, including empty lists,
#       a tie in longest, its ValueError, and compose with one function
print("Part 1 tests pass.")

# A property test: two implementations agree on many inputs.
for lst in [[1, 2, 3], [], [5], [1, 2, 3, 4, 5], [-1, 0, 1]]:
    assert my_map(lambda x: x * 2, lst) == list(map(lambda x: x * 2, lst))
    assert my_reduce(lambda a, b: a - b, lst, 0) == reduce(lambda a, b: a - b, lst, 0)
print("All my_map and my_reduce properties hold.")
```

If an assertion fails, check these first:

- `map` and `filter` return lazy objects, which never equal a list.  Wrap them in `list(...)` or consume them with `reduce`.
- `reduce() of empty iterable`: the seed is missing.
- `RecursionError`: a recursive call passes the whole list instead of its tail.

### Step 1.3: Answer the Theory Questions

Answer these in `readme.md` under `## Part 1: Theory Questions`.  They count in Part 1's rubric row.

1.  **Referential transparency, demonstrated.**  Define it in one sentence.  Show that replacing any call to `total_length` with its result preserves the program.  Then write one small *impure* Python function (it uses mutation or I/O) where that replacement changes the behavior, show both outputs, and name the property that broke.
2.  **Paradigm placement.**  Classify each as imperative, functional, or declarative, and state which question it makes the programmer answer ("how, step by step?", "what combination of transformations?", "what result?"):
    - `total = 0` / `for n in nums: total += n`
    - `reduce(lambda a, b: a + b, nums, 0)`
    - `SELECT SUM(n) FROM nums;`
3.  **Purity's price.**  Name one thing the no-loop, no-assignment rule made harder, and one thing it made automatic (testing, reasoning, or parallelism).  Tie each to a property of pure functions rather than to taste.

---

## Part 2 (Core): Recursive Data Structures

A tree contains smaller trees, and a list contains a smaller list.  A fold visits the whole structure and combines what it finds, so you can define other operations in terms of it.  Every function here has two cases: `None`, and a node that recurses on its children.

Start `recursive_structures.py` with this code.  A `@dataclass` writes the constructor, the printed form, and `==` for you, so a test can compare whole trees.  `count_nodes` is a worked example: a fold with `+` built in.

```python
# recursive_structures.py
from dataclasses import dataclass
from typing import Any, Optional
from higher_order import my_reduce

@dataclass
class BTree:
    value: Any
    left: Optional['BTree'] = None
    right: Optional['BTree'] = None

@dataclass
class LLNode:
    head: Any
    tail: Optional['LLNode'] = None

# count_nodes: Optional[BTree] -> int
# The number of nodes in the tree.
def count_nodes(tree):
    if tree is None:
        return 0
    return count_nodes(tree.left) + 1 + count_nodes(tree.right)
```

Then write these, each with a type signature and a description.  Every map returns a **new** structure and leaves the original unchanged.

| Function | What it returns | For the empty structure |
|---|---|---|
| `tree_map(f, tree)` | the same shape, with `f` applied to every value | `None` |
| `tree_fold(f, tree, seed)` | at each node, `f(left_result, value, right_result)` | `seed` |
| `tree_depth(tree)` | the number of nodes on the longest path from root to leaf, as one call to `tree_fold` | `0` |
| `tree_flatten(tree)` | a list of the values in order (left, root, right), as one call to `tree_fold` | `[]` |
| `list_map(f, node)` | the same list, with `f` applied to every element | `None` |
| `list_fold(f, node, seed)` | a left fold: `f(acc, element)`, from left to right | `seed` |
| `list_to_python(node)` | a Python list of the elements, as one call to `list_fold` | `[]` |
| `list_from_python(lst)` | a linked list, as one call to `my_reduce`, with no loops | `None`, from `[]` |

For `list_from_python`, a new node always goes on the front of the list built so far.  Which element of `lst` must be placed first?

Add these tests to the bottom of `test_functional.py`.  Test every operation on at least four inputs, including the empty structure and a single node.

```python
from recursive_structures import (BTree, tree_map, tree_fold, tree_depth, tree_flatten,
                                  LLNode, list_map, list_fold, list_to_python, list_from_python)

full = BTree(1, BTree(2, BTree(4), BTree(5)), BTree(3))
skew = BTree(1, None, BTree(2, None, BTree(3)))
assert tree_map(lambda x: x * 2, BTree(1, BTree(2), BTree(3))) == BTree(2, BTree(4), BTree(6))
assert tree_fold(lambda l, v, r: l + v + r, full, 0) == 15
assert tree_depth(full) == 3 and tree_depth(skew) == 3
assert tree_flatten(full) == [4, 2, 5, 1, 3]
# TODO: every tree operation on None, BTree(42), full, and skew
print("Part 2 tree tests pass.")

assert list_fold(lambda acc, x: acc + x, LLNode(1, LLNode(2, LLNode(3))), 0) == 6
assert list_from_python([]) is None
assert list_to_python(list_from_python([1, 2, 3])) == [1, 2, 3]
# TODO: every list operation on at least four inputs, including None and one node
print("Part 2 list tests pass.")
```

The finished core prints four lines: `Part 1 tests pass.`, `All my_map and my_reduce properties hold.`, `Part 2 tree tests pass.`, and `Part 2 list tests pass.`

- `'NoneType' object has no attribute ...`: test for `None` before you read any field.
- `takes 2 positional arguments but 3 were given`: the function you pass to `tree_fold` needs three parameters.

---

## Part 3: Your Direction (choose exactly one)

All seven are graded on the same rubric row, and none of them is the easy one.  Choose by interest.

| Direction | What you build | Pick this if |
|---|---|---|
| [A: Closures and Lazy Generators](#direction-a-closures-and-lazy-generators) | function factories, memoization, and infinite sequences | you want the most direct continuation of the core |
| [B: Continuation-Passing Style and call/cc](#direction-b-continuation-passing-style-and-callcc) | an interpreter in which no call returns | you enjoy interpreter work |
| [C: Church Encodings](#direction-c-church-encodings) | a lambda calculus reducer, with data as functions | you liked the Lambda Calculus lab |
| [D: Combinatory Logic, A Flock of Birds](#direction-d-combinatory-logic-a-flock-of-birds) | a reducer for a language with no variables | you want to see how far composition alone can go |
| [E: Parallel Functional Programming](#direction-e-parallel-functional-programming) | a MapReduce over a whole book, timed | you want to measure speedup, or you are on the [music path]({{ site.baseurl }}/Tutorials/MusicLiveCodingPath) |
| [F: Declarative Logic Programming in Prolog](#direction-f-declarative-logic-programming-in-prolog) | relations that also run backwards, in the browser | you want the widest contrast with Python |
| [G: Contribute to an Open-Source Language Ecosystem](#direction-g-contribute-to-an-open-source-language-ecosystem) | a public pull request | you want a portfolio line, and can get **my approval within 3 days of hand-out** |

Each section says what to write and ends with a **depth checklist**.  The checklist is what I grade: meet every item.  Unless your direction says otherwise, use only the standard library, and add your tests to the bottom of `test_functional.py`, ending each group with its own `print` line.

## Direction A: Closures and Lazy Generators

**Files:** `closures.py` and `generators.py`.  **Background:** the [Scope Chains and Closures activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scope-chains.md) and [generators as lazy sequences]({{ site.baseurl }}/Tutorials/CoroutinesAndGenerators#model-1-generators-as-lazy-sequences).

### A.1: Closures

A closure is a function that remembers variables from the scope that created it.  Each of these returns a function, and two functions from the same factory never share state.

| `closures.py` | The returned function |
|---|---|
| `make_adder(n)`, `make_multiplier(n)` | adds `n` to its argument; multiplies its argument by `n` |
| `make_between(lo, hi)` | is `True` when its argument is from `lo` to `hi`, both included |
| `make_counter(start=0)` | takes no argument; returns `start`, then `start + 1`, and so on (keep the count in a list) |
| `make_once(f)` | runs `f` on the first call only, and returns that first result every time, even if it is `None` |
| `memoize(f)` | returns what `f` returns, computing it once for each distinct set of hashable arguments |

```python
from closures import make_adder, make_multiplier, make_between, make_counter, make_once, memoize

add5, add10 = make_adder(5), make_adder(10)
assert add5(3) == 8 and add10(3) == 13
c1, c2 = make_counter(), make_counter(10)
assert (c1(), c1(), c2(), c1()) == (0, 1, 10, 2)

@memoize
def fib(n):
    return n if n <= 1 else fib(n - 1) + fib(n - 2)
assert fib(30) == 832040    # slow?  the cache is being rebuilt on every call
# TODO: the other factories, and an independence check for each
print("Direction A closure tests pass.")
```

In your writeup, draw what `make_adder(5)` and `make_adder(10)` each capture, and say why they do not share state.

### A.2: Generators

Lazy evaluation computes an element only when someone asks for it.  Loops are allowed here, inside a generator.

| `generators.py` | What it does |
|---|---|
| `naturals(start=0)`, `fibonacci()` | yield `start, start + 1, ...` and `0, 1, 1, 2, 3, 5, ...` forever, in O(1) extra memory |
| `take(n, it)` | returns a list of the first `n` elements, or fewer if `it` runs out |
| `gen_map(f, it)`, `gen_filter(pred, it)` | lazily yield `f(x)` for each `x`; lazily yield each `x` that passes `pred` |

```python
from generators import naturals, fibonacci, take, gen_map, gen_filter

assert take(5, naturals()) == [0, 1, 2, 3, 4]
squares = gen_map(lambda x: x**2, naturals(1))
assert take(10, gen_filter(lambda x: x % 2 == 0, squares)) == [4, 16, 36, 64, 100, 144, 196, 256, 324, 400]
# TODO: fibonacci, and take on an iterator shorter than n
print("Direction A generator tests pass.")
```

If a test hangs, something is consuming an infinite generator to its end, such as `list(naturals())`.

Then compare strict and lazy: find the first Fibonacci number over 1000 by building a list of the first 20,000, and again one element at a time.  Time both with `time.perf_counter()` under `if __name__ == "__main__":`.  Both answers are `1597`.

### Direction A depth checklist

- All five factories (`make_adder`, `make_multiplier`, `make_between`, `make_counter`, `make_once`) plus `memoize` are correct, with independence between factory instances tested; `memoize` handles any hashable arguments and is demonstrated as a decorator.
- All five generator functions are implemented with `yield`; infinite sequences are demonstrated without hanging; the lazy pipeline runs without intermediate lists.
- The strict-vs-lazy comparison demonstrates a concrete performance difference, and the writeup explains what would happen if `naturals()` used a list instead of `yield`, and why that makes the pipeline impossible to run.
- The closure-capture diagram appears in the writeup.

---

## Direction B: Continuation-Passing Style and call/cc

**File:** `continuations.py`.  Keep your Team Language Project interpreter open beside you.  **Background:** Model 9 of the [Functional Programming activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-functional.md) shows a trampoline.

In continuation-passing style (CPS), a function never returns a value to its caller.  It takes one extra argument, the continuation `k`, which says what to do next with the result:

```python
def length(xs):
    return 0 if not xs else 1 + length(xs[1:])

def length_k(xs, k):
    return k(0) if not xs else length_k(xs[1:], lambda n: k(1 + n))

print(length([7, 8, 9]), length_k([7, 8, 9], lambda v: v))    # 3 3
```

Wherever direct style evaluates something and then uses its value, CPS passes along a continuation that receives the value and does the rest.

### B.1: The CPS Transform

1. Write a direct-style `interp(expr, env)` over the nodes below.  Each means what it does in your project's interpreter: `Num` gives a `float`, `Lam` gives a `Closure`, and `Let` and `App` evaluate their bodies in a new child scope.  Check that `(λx. x + 1)(41)` gives `42.0` and `let y = 10 in y * y` gives `100.0`.
2. Copy it to `interp_k(expr, env, k)`, and transform one case at a time.
3. Test that `interp_k(e, env, lambda v: v) == interp(e, env)` for at least `Num`, nested `BinOp`, both branches of `If`, `Let`, and `App`.

```python
# continuations.py
from dataclasses import dataclass
import operator

@dataclass
class Num:
    n: float

@dataclass
class Bool:
    b: bool

@dataclass
class Var:
    name: str

@dataclass
class BinOp:
    op: str            # a key of OPS
    left: object
    right: object

@dataclass
class If:
    cond: object
    then: object
    orelse: object

@dataclass
class Let:
    name: str
    value: object
    body: object

@dataclass
class Lam:
    param: str
    body: object

@dataclass
class App:
    fn: object
    arg: object

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul,
       "/": operator.truediv, "<": operator.lt, "==": operator.eq}

class Env:
    def __init__(self, parent=None):
        self._bindings = {}
        self._parent = parent

    def define(self, name, value):
        ...  # binds name in THIS scope only

    def lookup(self, name):
        ...  # the nearest binding of name; NameError if there is none

@dataclass
class Closure:
    param: str
    body: object
    env: Env           # the environment where the Lam was evaluated
```

### B.2: The Trampoline

Python keeps a stack frame for every call, even a tail call.  Write `Thunk(f)`, which holds a zero-argument function without running it, and `trampoline(result)`, a loop that runs thunks until it holds a value that is not one.  Make each tail call in `interp_k` return a `Thunk` instead.  Test a chain of 2,000 nested `Let`s.  Run the same chain through the old version once, and record the `RecursionError` in your writeup.  Do not raise `sys.setrecursionlimit`.

### B.3: call/cc

`call/cc` ("call with current continuation") hands the program its own `k` as a value.

- `Callcc(fun)` is a new AST node.  Its case evaluates `fun` to a closure and runs the body with the parameter bound to `Continuation(k)`, continuing to the same `k`.
- `Continuation(k)`, when called with a value, raises `ContinuationEscape`, an exception that carries `k` and `value`.  `App` must accept a `Continuation` as its function.
- `run(expr, env=None)` evaluates with the identity continuation.  When it catches an escape, it hands the escape's `value` to the escape's `k`.

Demonstrate three programs through `run`:

1. `Callcc(Lam("k", Num(42)))` gives `42.0`: an unused continuation changes nothing.
2. `Callcc(Lam("k", App(Var("k"), Num(7))))` gives `7.0`: calling it escapes.
3. Bind `call/cc(λk. k(5))` in a `Let` whose body multiplies by 1000.  Document the value you get, and why.

### B.4: One Control Structure

Write **either** function in plain CPS, and test it, including the nested case.  You may choose another shape if you document it.

```python
# for_until: break as a continuation.  body(x, break_fn, continue_k) calls continue_k(None)
# to go on, or break_fn(v) to leave the loop with v.  k gets None if the items run out.
def for_until(items, body, k):
    ...

# with_handler: exceptions as continuations.  body(raise_fn, k) passes its value to k;
# raise_fn(err) abandons the body and runs handler(err, k), which may raise again outward.
def with_handler(body, handler, k):
    ...
```

For example, `for_until([1, 2, 5, 7], lambda x, brk, cont: brk(x) if x > 3 else cont(None), lambda v: v)` returns `5`.

### Direction B depth checklist

- CPS equivalence tests pass across at least four expression types, and every `interp_k` case ends in a call to `k` (state this invariant in a comment and explain why each recursive call is now a tail call).
- The trampolined interpreter survives the 2,000-deep `Let` chain.
- All three `call/cc` demonstrations produce their specified results, with escape verified across more than one nesting depth.
- The derived control structure (`for_until` or `with_handler`) works including its nested/propagation case.
- The writeup defines a continuation in one sentence, explains the "mother of all control structures" claim with one concrete example, and maps Python's `try/except`, generators, and `async/await` to the continuation model in a three-row table (naming the restriction that makes each a special case).

---

## Direction C: Church Encodings

**File:** `lambda_calc.py`.  **Background:** the [Lambda Calculus Part 2 activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-lambdacalculus2.md) and your Lambda Calculus lab, whose reductions your code should reproduce.

### C.1: Substitution and Reduction

```python
# lambda_calc.py
from dataclasses import dataclass
from functools import reduce

@dataclass(frozen=True)
class LVar:
    name: str

@dataclass(frozen=True)
class LLam:
    param: str
    body: "LVar | LLam | LApp"

@dataclass(frozen=True)
class LApp:
    rator: "LVar | LLam | LApp"
    rand: "LVar | LLam | LApp"

# free_vars: term -> set[str]; the names that occur free in term
def free_vars(term) -> set[str]:
    ...

# subst: (term, str, term) -> term; replace every free var, avoiding capture
def subst(term, var, replacement):
    ...

# step_normal: term -> term | None; contract the leftmost-outermost redex, or None
def step_normal(term):
    ...

# normalize: term -> term; step to normal form; trace=True prints each term.
# At max_steps, print a message naming the limit and the last term, and return that term.
def normalize(term, max_steps=1000, trace=False):
    ...

# app: (term, ...) -> term; app(f, a, b) == LApp(LApp(f, a), b)
def app(*terms):
    return reduce(LApp, terms)
```

In `subst`, a binder named `var` shadows it, so stop there.  If a binder's name is free in `replacement`, rename the binder to a fresh name before you go on.

Pass these capture traps before you write the reducer, and show them in your writeup:

- $$(\lambda y.\, x)[x := y]$$ gives $$\lambda y'.\, y$$.  If you get $$\lambda y.\, y$$, the free $$y$$ was captured.
- $$(\lambda y.\, x\ y)[x := y\ z]$$
- One of your own.  Show the wrong answer that naive substitution gives.

### C.2: The Encodings

Define each encoding as a constant, such as `TRUE = LLam("t", LLam("f", LVar("t")))`, and test it with your reducer:

- **Booleans:** `TRUE`, `FALSE`, `AND`, `OR`, `NOT`, and `IF`, with their full truth tables.
- **Numerals:** `ZERO` through `FOUR`, `SUCC`, `ADD`, and `MUL`.  `ADD 2 2` and `MUL 2 2` both reduce to `FOUR`, up to the names of bound variables.  Write `alpha_equiv(t1, t2)` to check that.
- **Pairs:** `PAIR`, `FST`, and `SND`, with `FST (PAIR a b)` giving `a` and `SND (PAIR a b)` giving `b`.

Present the results as a table that maps each law to a passing reduction.

### C.3: Strategy and Divergence

Write `step_applicative(term)`, which contracts a redex only after its argument can no longer step.  Give `normalize` a fourth parameter, `step=step_normal`, so that either strategy can be passed in.  Run both on $$(\lambda x.\, \lambda y.\, y)\ \Omega$$, where $$\Omega = (\lambda x.\, x\ x)(\lambda x.\, x\ x)$$.  Normal order finishes in one step, and applicative order must stop at your step limit without crashing.  Explain in one sentence what each strategy does and why, and in another why a lazy language can pass an infinite structure to a function that ignores it.

### Direction C depth checklist

- Substitution passes all three adversarial capture traps, with the naive wrong answer exhibited for your own trap.
- Both reduction strategies work behind a common interface, with the step limit and trace verbosity configurable, and the $$\Omega$$ divergence demonstrated (graceful step-limit report, not a crash).
- All encoding laws are verified mechanically, including `MUL 2 2` up to alpha-equivalence via your checker, presented as a law-to-reduction test table.
- One derivation (your choice) is worked by hand in the writeup, one reduction per line with the contracted redex marked, and cross-checked step-for-step against the interpreter's trace, reconciling any disagreement (finding your own mistake is worth more than not reporting one).
- The writeup answers: where in `map`/`filter`/`reduce` from Part 1 have you already been treating behavior as data, and where in a modern language have Church-style encodings earned their keep?

---

## Direction D: Combinatory Logic, A Flock of Birds

**Files:** `birds.py`, `bracket.py`, and `config.json`.  **Background:** Model 1 of the [Lambda Calculus Part 2 activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-lambdacalculus2.md).

Combinatory logic has no variables: only application and a few primitive combinators, named after birds.  Application is left-associative.

```text
I a     => a              B f g x => f (g x)
K a b   => a              C f a b => f b a
S f g x => f x (g x)      W f x   => f x x
                          M x     => x x
```

### D.1: Hand Reductions

In `readme.md`, under `## D.1: Hand Reductions`, reduce each term to normal form.  Write one rule per line, and name the rule.

- **(a)** `K I a b`.  Which standard function is this?
- **(b)** `S K K 42`.  Which combinator is `S K K`?
- **(c)** `B f (B g h) x` and `B (B f g) h x`.  Confirm that both give `f (g (h x))`.
- **(d)** `C (B f g) a b`.  What two-argument function is `C (B f g)`?
- **(e)** `S (K S) K f g x`.  Which bird is this?

### D.2: The Reducer

```python
# birds.py
from dataclasses import dataclass

@dataclass(frozen=True)
class Prim:
    name: str          # a bird ("S", "K", "I", "B", "C", "W", "M") or an atom like "a"

@dataclass(frozen=True)
class App:
    rator: object
    rand: object

# step_outermost: term -> term | None; contract the leftmost-outermost redex, or None
def step_outermost(term):
    ...

# step_innermost: term -> term | None; contract a redex only when its arguments cannot step
def step_innermost(term):
    ...

# reduce_term: (term, dict) -> term; reduce to normal form as config says
def reduce_term(term, config):
    ...
```

A bird fires when it has as many arguments as its rule needs; extra arguments stay applied, and an atom never fires.  Read the settings from `config.json`, for example `{"strategy": "outermost", "max_steps": 1000, "trace": false}`, and document your key names.  At the step limit, print a message that starts with its location (`birds.py: reduce_term:`), and return the term.

Test `I 42`, `K I a b`, `S K K x`, `B f g x`, and `M M`, which never ends.

### D.3: Point-Free Functions

In `birds.py`, write the seven birds as curried Python functions, so that `K(1)(2)` returns `1`.  Then define these five from the birds, with no `lambda`, `def`, or named parameter in the definition.  Test each on at least three inputs, and write its combinator expression beside it.

1. `double_then_negate`, from `double = partial(operator.mul, 2)` and `negate = operator.neg`
2. `apply_twice(f)`: apply `f` twice
3. `swap_args(f)`: swap the arguments of a curried two-argument function
4. `on(f, g)`: `on(f, g)(a)(b) = f(g(a))(g(b))`
5. `const_function(x)`: ignore the argument and return `x`

Then add a sixth of your own.

### D.4: Bracket Abstraction

These rules translate a lambda term into S, K, and I:

$$
[x]\, x = \mathbf{I} \qquad
[x]\, e = \mathbf{K}\, e \;\; (x \notin \mathrm{FV}(e)) \qquad
[x]\, (e_1\ e_2) = \mathbf{S}\, ([x]\, e_1)\, ([x]\, e_2)
$$

In `bracket.py`, define the dataclasses `LamVar(name)`, `LamAbs(param, body)`, and `LamApp(rator, rand)`.  Write `translate(term)`, which applies the rules until no lambda remains and builds the result from the `Prim` and `App` of `birds.py` (import them).  A free variable `x` becomes the atom `Prim("x")`.

Run the translations of $$\lambda x.\ x$$, $$\lambda f.\ \lambda x.\ f\ x$$, and $$\lambda x.\ \lambda y.\ x$$ through your reducer, and confirm that they act as identity, function-identity, and Kestrel.  For example, `reduce_term(App(translate(LamAbs("x", LamVar("x"))), Prim("a")), config)` returns `Prim(name='a')`.  Then write `size(term)`, which counts every leaf and application node, and compare $$\lambda x.\ \lambda y.\ x\ y$$ with its translation in your writeup.

### Direction D depth checklist

- All hand reductions are correct, one rule per line with rule names, and where multiple redexes were available the choice is noted with a remark that confluence held.
- The reducer supports all seven birds with a selectable strategy, a firing step limit on $$\mathbf{M}\ \mathbf{M}$$ (graceful, location-prefixed), and a trace mode showing each step.
- All five point-free functions are correct and tested, each with its combinator expression stated; a sixth of your own design is included with a motivation.
- The bracket-abstraction translator passes all three verifications *through the reducer*, and the size analysis appears in the writeup.
- The writeup answers: how does $$\mathbf{S}\ f\ g\ x = f\ x\ (g\ x)$$ do the job your interpreter's environment does (distributing a value to everywhere it is needed) without any environment at all?

---

## Direction E: Parallel Functional Programming

**Files:** `pipeline.py` and your corpus.  **Background:** Model 6 of the [Functional Programming activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-functional.md).

A pure map over independent inputs, followed by an associative reduce, can run in parallel with no locks.  (Associative means that grouping does not matter.)  You will test that claim by counting words with `multiprocessing`.

**Corpus:** save the "Plain Text UTF-8" file of [*Moby Dick*](https://www.gutenberg.org/ebooks/2701) as `moby_dick.txt`; each line is one document.  The license text may stay in if your readme says so.  On the [music path]({{ site.baseurl }}/Tutorials/MusicLiveCodingPath), you may use timed-event listings instead.  Use a machine with more than one core.

### E.1: The Sequential Baseline

| `pipeline.py` | What it returns |
|---|---|
| `word_frequencies(line)` | a dictionary from each word to its count, ignoring case; you decide what counts as a word, and document it |
| `merge_counts(a, b)` | a **new** dictionary with the counts added; `a` and `b` are unchanged |
| `top_n(counts, n)` | a list of the `n` most frequent `(word, count)` pairs, with ties in alphabetical order |

Test each on two or three short lines.  Then reduce `merge_counts` over the whole corpus, and record the total words, unique words, top 20, and runtime.

Two rules keep `Pool` working: define the functions you give it at module level, and start it only under `if __name__ == "__main__":`.

### E.2: The Parallel Map

Replace `map` with `Pool.map`, and assert that the result equals the sequential one.  Using `timeit`, report the mean of five runs for 1, 2, 4, and the maximum number of workers (`os.cpu_count()`), and at the maximum for chunk sizes default, 10, 100, and 1000.  Close the pool after each run.  Tabulate time, speedup, and efficiency ($$= \text{speedup} / \text{workers}$$).  At what worker count does efficiency drop below 0.8, and why?  What does chunk size change, and why?

### E.3: Tree-Reduce

Write `tree_reduce(merge_fn, results)`: merge adjacent pairs with `Pool.map`, and repeat until one element remains, carrying an odd element forward.  `Pool.map` passes one argument, so write a helper that merges one pair.  An empty list gives an empty dictionary.  Compare its result and time with the sequential reduce.  In your writeup, draw the dependency graph for 8 elements.  How many rounds are there, what is the maximum speedup on any number of cores, and how does waiting between rounds relate to the serial fraction below?

### E.4: Amdahl's Law

If a fraction $$f$$ of the work is serial, then $$n$$ processors give at most this speedup:

$$
S(n) = \frac{1}{f + \frac{1-f}{n}} \;\xrightarrow{\,n \to \infty\,}\; \frac{1}{f}
$$

In `readme.md`, under `## E.4: Amdahl's Law`, estimate $$f \approx \frac{1/S_{\text{max}} - 1/n_{\text{max}}}{1 - 1/n_{\text{max}}}$$ from your data, compute the maximum speedup, and explain why your measurements differ from it.  What speedup would 100 workers give, and what does that imply at datacenter scale?

### Direction E depth checklist

- The map function's purity and the reduce function's purity *and associativity* are argued in writing, and the parallel results are asserted equal to the sequential baseline.
- Timing uses at least five runs per configuration; the full time/speedup/efficiency table covers all worker counts and chunk sizes, with the chunk-size effect explained.
- The tree-reduce works (including the odd-element and empty/single-document edge cases), is measured against the sequential reduce, and its dependency-graph analysis appears in the writeup.
- The Amdahl analysis estimates $$f$$ from measured data, computes the theoretical bound, reconciles it with measurement, and projects to 100 workers.  Your machine's CPU model and core count are stated prominently; speedup numbers are meaningless without them.
- The writeup constructs one hypothetical *non*-associative reduce function and shows how tree-reduce would produce wrong results with it, connecting associativity back to Part 2's folds.

---

## Direction F: Declarative Logic Programming in Prolog

**Files:** `logic.pl` (your clauses) and `logic_session.md` (every query and its answers).  You work in the browser, in [SWISH](https://swish.swi-prolog.org/).  **Background:** the [Prolog in the Browser tutorial]({{ site.baseurl }}/Tutorials/Prolog) and the opening chapters of [The Power of Prolog](https://www.metalevel.at/prolog).

In Prolog you state relations that hold, and the engine searches for every way to make a query true.  After each query, press `;` until it reports `false`, so that you see every answer.

### F.1: Facts, Rules, and Queries

Start from these facts, and add enough for a grandparent, a sibling pair, and a three-generation chain:

```prolog
% logic.pl
parent(tom, bob).
parent(bob, ann).
```

Write three rules: `grandparent(X, Z)`; `sibling(X, Y)`, for two different people who share a parent; and the recursive `ancestor(X, Z)`.  Show one query with a single answer, one with several, and one on `ancestor/2` that takes several backtracking steps.  In one or two sentences, contrast "the engine searches for a proof" with "the evaluator computes a value."

If a query answers `false` unexpectedly, look for a misspelled name, or a variable that starts with a lowercase letter.

### F.2: Six Problems

Solve these, and record a query with its answers for each:

1.  **P01 `my_last(X, List)`**: the last element of a list.
2.  **P05 `rev(List, Reversed)`**: reverse a list, with an accumulator.
3.  **P07 `my_flatten(List, Flat)`**: flatten a nested list.
4.  **P31 `is_prime(N)`**: primality.  Explain your use of `\+`, negation as failure.
5.  **P46 `table(A, B, Expr)`**: print the truth table of a logical expression in `A` and `B`.
6.  **P90 `queens(Qs)`**: place eight non-attacking queens.  Step through a few solutions with `;`, then count them with `?- aggregate_all(count, queens(Qs), N).`

### F.3: Run It Backwards

Run one relation in at least two modes, such as `?- append([1,2],[3],Xs).` and `?- append(Xs, Ys, [1,2,3]).`  In `readme.md`, under `## F.3: Running Backwards`, explain why a Python function cannot do this, and which property of Prolog makes it possible.

### F.4: Compare It with Your Interpreter

In `readme.md`, under `## F.4: Unification vs. Environments`, write one paragraph that contrasts (a) binding by assignment with binding by unification, and (b) your evaluator's single forward pass with Prolog's search and backtracking.  If your project has type inference, connect its unification to Prolog's.

### Direction F depth checklist

- The warm-up knowledge base demonstrates a single-answer query, a multi-answer (backtracking) query, and a recursive rule, with the proof-search-vs-evaluation distinction stated.
- All six curated problems (P01, P05, P07, P31, P46, P90) are solved with correct clauses and shown queries/answers; P90's multiple solutions are enumerated and counted; negation-as-failure in P31 is explained.
- One relation is demonstrated running in at least two modes, with a written explanation of why unification (not evaluation) makes bidirectionality possible.
- The F.4 comparison contrasts assignment-binding vs. unification-binding and forward evaluation vs. backtracking search, connecting to the interpreter (and, if applicable, to Hindley-Milner (HM) type-inference unification).
- `logic.pl` loads cleanly in SWISH and `logic_session.md` records every query and its output.

---

## Direction G: Contribute to an Open-Source Language Ecosystem

**File:** `contribution.md`, a dated log that you start on day one.  You also need a GitHub account, git, and a fork of the project, set up as its own instructions say.

**Bring me your scope for approval within 3 days of hand-out.**  Choose a target:

- **[mal: Make-a-Lisp](https://github.com/kanaka/mal)**: an increment to a step in a language of your choice, or an improvement to the shared test harness.
- **[Strudel](https://github.com/tidalcycles/strudel) / TidalCycles**: a pattern or transformation function.  It is the open-source stop on the music path.
- **[tree-sitter](https://tree-sitter.github.io/tree-sitter/) grammars**: a fix or improvement, with its test cases.
- **[SWI-Prolog](https://www.swi-prolog.org/)**: documentation with worked examples, or test cases for library predicates.

You may propose another project.  The work must have functional-paradigm substance (a typo fix or formatting change does not qualify), and it must be small enough to finish.

1. **G.1: Scope.**  In `contribution.md`, record the issue or gap with links, which ideas from Parts 1 and 2 it uses, and the smallest version worth submitting, in one sentence.
2. **G.2: Specification first.**  Before the fix, write a failing test that shows the issue, in the project's own test layout.  For documentation, write the checklist that the new example must satisfy.  Keep a dated copy in `contribution.md`.
3. **G.3: The contribution.**  Work on a branch of your fork, and follow the project's `CONTRIBUTING` guidelines.  Include tests and documentation, keep the diff small, and confirm that the whole test suite passes.
4. **G.4: The exchange.**  Open the pull request, answer the review comments, and log the exchange.  A merge is not required.  If no maintainer responds within a week, document the attempt, and review your own work against the project's standards: what would a maintainer flag, and why?

### Direction G depth checklist

- The scope was approved by the instructor within 3 days of hand-out, and `contribution.md` records the issue, its functional-paradigm substance, and the minimum viable scope.
- Specification-first evidence exists: the failing test (or documentation checklist) is preserved in its original form, dated before the fix.
- The pull request is public, linked, and includes tests and documentation, following the upstream project's contributing guidelines.
- The maintainer exchange is documented, or, if none occurred within a week, the attempt is documented and a written self-review against the project's standards stands in its place.
- The writeup connects the contribution back to the core: which of Parts 1-2's pure-function and fold disciplines the upstream code exercises, with specific examples from the code you touched.

---

## Deliverables

Submit a ZIP containing the files below.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `higher_order.py` | Part 1: pure functions and combinators, `compose`, and the recursive `my_map` and `my_reduce`, each with its type signature and one-sentence description | Core: Pure Functions and Higher-Order Functions |
| `recursive_structures.py` | Part 2: the `BTree` and `LLNode` dataclasses with their map and fold operations | Core: Recursive Data Structures |
| Your direction's file(s), as named in its section | The direction work.  Direction F submits `logic.pl` and `logic_session.md` instead of Python direction files; Direction G submits `contribution.md` with the public pull request link | Direction Depth |
| `test_functional.py` | All tests for the core and your direction, with assertions.  Direction F's queries and expected answers live in `logic_session.md`; Direction G's tests live in the upstream pull request, linked from `contribution.md`; the core Part 1/Part 2 tests are still required in every direction | All three rows |
| `test_output.txt` | Output of running the test file, all tests passing | All three rows |
| `readme.md` | Approximately one page naming your chosen direction, answering the Part 1 theory questions, containing every writeup item on your direction's depth checklist, and closing with two or three sentences connecting the direction back to the core | Core: Pure Functions (theory questions) and Direction Depth |

Make the output file with `python3 test_functional.py > test_output.txt`.  List your Python version in `readme.md` (and, for Direction E, your CPU model and core count).

## Reflection Prompts

- Which constraint (no loops, or no assignment) changed your thinking more, and what did it force you to see?
- You wrote both `tree_depth` and `tree_flatten` with `tree_fold`.  What does this tell you about the relationship between fold and other recursive operations?

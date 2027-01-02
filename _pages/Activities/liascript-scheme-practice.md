<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-scheme-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Functional Programming in Scheme, Part 2: Code Reading

This deck goes with the in-class [Functional Programming in Scheme, Part 2](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-scheme.md) slides.  Work through it after class, at your own pace: the code-reading notes for every model, from definitions and recursion through closures, message passing and memoization.

### Reading the Code

- `(define add +)` is not a typo.  `+` is a *value*, the addition function, and `define` gives it a second name.  Nothing in Scheme distinguishes "a variable holding a number" from "a variable holding a function," and that single fact is what the rest of today is built on.
- `square` is written the long way on purpose: `(define (square n) (* n n))` is shorthand for exactly what you see.  Reading the long form first makes `lambda` feel ordinary rather than exotic.
- `pow` has the shape every recursion in this course will have: a base case that answers directly, and a recursive case that does a little work and asks a smaller version of itself.
- `factorial` has that identical shape, and putting the two side by side is the point: `pow` multiplies by a *fixed* `n` each time and counts `k` down, while `factorial` multiplies by the counter itself.  Change what the recursive case multiplies by and you change the function; the skeleton does not move.

> **Watch out!**  `define` in Scheme is not assignment in the imperative sense.  `(define x 5)` introduces a name binding in the current environment; it does not create a mutable box you update in a loop.  If you catch yourself wanting to write `(set! x (+ x 1))`, stop and ask how to pass the updated value forward as a function argument instead.

### Reading the Code

- `sumlist` stops at the *last element*, not at the empty list: its base case is `(null? (cdr L))`.  That choice means `(sumlist '())` is an error rather than 0.  Whether that is a bug or a design decision is question 9 in the class deck.
- `largest` evaluates `(largest (cdr L))` twice on every level.  Each of those calls does the same thing again, and the doubling compounds.  `largest2` calls it once and gives the answer a name with `let`.
- `let` introduces a binding for the duration of its body.  It is the tool for "I need this value more than once."

### Reading the Code

- `y` is `y = mx + b` with the parentheses moved.  Read it aloud as "add, to the product of x and m, b" and prefix notation stops fighting you.
- The two projectile lines compute the same number.  The second one substitutes `(square t)` for `(* t t)`, which is the whole idea of composition: a function call is an expression, so it goes anywhere an expression goes.
- `contains?` walks the list one `cdr` at a time and stops as soon as it knows the answer.  Nothing happens after the recursive call returns, and that is the shape to carry over to other list walks.
- `cxr` is the one to study, because it does its job with *no recursion of its own*.  Reverse the list, drop the new first element (which was the old last), then reverse it back.  Two calls to a function you already have replace a traversal you would otherwise have to write.  That is worth noticing before you write the harder version by hand.

### Reading the Code

There are two functions here.  The outer one is named `plusminus` and takes `a` and `b`.  The inner one has no name at all: it is created, applied to `a` and `b`, and thrown away.  Written out, the call is `((lambda (x y) ...) a b)`, which is the One Syntax Rule again, with a function *expression* in the operator position instead of a function *name*.

### Reading the Code

- `map` takes a *function* as its first argument.  `(map - L1 L2)` subtracts the lists element by element, because `map` here is walking two lists at once.
- `apply` does the opposite of `map`: it takes one function and one list, and spreads the list out as the function's arguments.  `(apply + '(1 2 3))` is `(+ 1 2 3)`.
- The third member of the family is `filter`, which keeps the elements a predicate accepts and returns a list, like `map` and unlike `apply`: `(filter odd? '(1 2 3 4 5))` gives `(1 3 5)`.  Guile and the browser REPLs have it; it is not part of the R5RS core the way `map` and `apply` are, so a bare Scheme may want `(use-modules (srfi srfi-1))` first.  The assignment does not let you reach for a built-in fold in place of `oplist` either, which is the point of the next block.
- `oplist` is `sumlist` with the `+` pulled out into a parameter.  That one change turns a function that sums into a function that does whatever you hand it.  Compare it against `(apply * ...)` on the last line: the built-in and your version agree.
- The Python `scheme.py` route prints its `okay` return value after each `display`, so the first line reads `48okay` there; mit-scheme prints `48`.

### Reading the Code

- `let` trades a repeated computation for a single computation plus a name. It costs nothing and it is the difference between `largest` and `largest2`, and between a `lookup` that searches once and one that searches twice.
- An alist is not a new kind of data; it is `cons`, `car`, and `cdr` arranged so each element carries a key and a value together.
- `assq` and `assoc` answer "is this key in the table" with two notions of "the same key." `assq` on structured keys silently returns `#f`, because `eq?` says two equal-looking lists are different objects.

### Reading the Code

- The two routes compute the same number and read nothing alike.  `convolution` says *how* to walk the lists; `dot` and `convolution2` say *what* the answer is and let `map`, `apply`, and `reverse` do the walking.  That is the declarative-versus-imperative split from *Evaluating Languages*, inside one file, on one problem.
- `(map * x y)` walks two lists at once, which is the two-list `map` from Model 5 doing real work rather than demonstrating itself.
- `convolution` consumes `y` from the back while it consumes `x` from the front, and it pays for that by reversing `y` at every level.  `convolution2` reverses once.
- The base case is `0`, not `'()`, because the function returns a number: a base case must return the same kind of thing the recursive case returns.

### Reading the Code

`make-counter` returns a function.  That function still has access to `count`, even though `make-counter` has long since returned and `count` is not visible anywhere else in the program.  The returned function plus the environment it captured is a **closure**.

`counter1` and `counter2` each captured their *own* `count`, which is why they count independently.  Note also that this is the one place today where `set!` earns its keep: the whole point is state that persists between calls.

### Reading the Code

- `balance` is the parameter of `make-account`, and `withdraw` and `deposit` were created in the frame that holds it.  One variable, two procedures that can see it, no way to reach it from outside: that is the whole mechanism.
- The returned lambda is not an operation.  It is a *dispatcher*: hand it a symbol and it hands you back a procedure.  That is why the call reads `((acc 'deposit) 50)` with two sets of parentheses.  The inner call chooses the operation and the outer one runs it.
- `eq?` on symbols is a pointer comparison, because the reader interns every symbol it reads.  Dispatching on `'deposit` costs about what a jump table costs, like a method lookup.
- `'balance` breaks the pattern: it hands back a *number* where the other two hand back *procedures*.  That is pleasant to type and unpleasant to use, and whether it is a convenience or a design error is question 23.

> **Watch out!**  The double parentheses trip everyone the first time.  `(acc 'deposit)` gives you a procedure and does nothing to the account; `((acc 'deposit) 50)` calls it.  Forget the outer pair and Scheme prints the procedure itself (`#<procedure deposit (a)>` in Guile) while your balance sits where it was.

### Reading the Code

- `assoc` walks the list looking for a pair whose `car` is `x`, and hands back that whole pair, or `#f` if there is no such pair.  `(cdr hit)` is therefore the cached answer.
- This is `assoc`, not `assq`: `assoc` compares with `equal?`, `assq` with `eq?`.  A general-purpose memoizer cannot assume its keys are numbers or symbols, and two `equal?` lists are rarely `eq?`, so `assq` would silently miss every hit on a list argument.  `assoc` is the safe default here, just as `assq` was right for the symbol keys of `ops` in Model 5.5.
- Naming the lookup with `let` means the cache is searched once instead of twice.  That is the same move `largest2` made in Model 2 and `lookup` made in Model 5.5, and it is worth noticing that the fix looks identical in three completely different settings.
- The cache is captured, not global.  Two calls to `memoize` build two independent caches, exactly as two calls to `make-counter` built two independent counters, and nothing else in the program can reach either one.
- `set!` earns its keep here for the second time today.  A memo table you cannot update is an empty list forever.
- **The recursive call has to go through the wrapper.**  `fib-fast`'s body names `fib-fast`, so every recursive call re-enters the memoized procedure and meets the cache.  Had it called an unmemoized copy of itself, only the outermost call would be cached and the running time would not move.  The cache has to sit *between* every call, not around the first one.

> **Watch out!**  An association list searches in $O(n)$, so this is a teaching cache.  MIT Scheme spells the real thing `(make-equal-hash-table)` and `(hash-table/get ...)`, Racket `make-hash`, and R7RS does not standardize hash tables at all, which is why the portable version above uses `assoc`.  The hash-table version also acquires a bug that this one does not have, and that bug is question 27.

### Reading the Code

- **Why exactly 26.**  The memoized version evaluates the underlying function once for each distinct input from 0 through 25 inclusive, which is 26 evaluations.  Every other call is a cache hit and never reaches the counter.
- The naive count is $2 \cdot \mathrm{fib}(n{+}1) - 1$, which for $n = 25$ is $2 \cdot 121393 - 1 = 242785$.  You can derive that on paper before running anything.
- Both `fib_fast` and `fib_slow` name a *module-level* function in their recursive call rather than themselves, for the same reason the Scheme version names `fib-fast`: the wrapper has to be in the path of every call.
- Put this beside `largest` and `largest2` from Model 2: the same disease, recomputing a subresult you already had.  `let` names a value so it is computed once in a call; `memoize` keeps a table so it is computed once across calls.

---

### Reading the Code

- `acc2` is untouched by everything done to `acc`, and it is untouched for the same reason `counter2` was: each call to the constructor allocated a fresh frame, and the two closures captured different ones.
- `nonlocal` is the confession Python has to make out loud.  Scheme's `set!` already means "assign to the binding you can see," so Scheme needs no keyword; Python's plain `balance = ...` would create a new local instead, so it needs one.  Two languages, one mechanism, and only one of them makes you say it.
- `242785` against `26` is the whole argument for closure state in one line.  The memoized version is the same recursion with the same base case; the only difference is a table nobody else can reach.

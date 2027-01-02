<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2-checks.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Lambda Calculus II: Checks, Exercises and Further Reading

This deck goes with the in-class [Lambda Calculus II](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2.md) slides and the [derivations deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2-practice.md).  Work through it after class, at your own pace: the common-misconception hierarchy, the check questions, the exercises, and the reflection and further reading.

### Common Misconceptions, and the Whole Hierarchy

Five mistakes to look for in your own reductions:

1. **The superscript is a numeric power.**  $f^{3}(x)$ is `f (f (f x))`.  It counts applications and does not multiply anything.
2. **ADD gives `m` the result of `n f`.**  `ADD` gives both numerals the original `f`.  Handing `m` the function `n f` is MULT, and it multiplies the counts.
3. **MULT hands `f` straight to `m`.**  `m f` is only $f^{m}$.  You need `m (n f)`, so that every repeat does `n` applications.
4. **`TWO THREE` is 2 times 3 or 2 cubed.**  `TWO THREE` applies `TWO` to `THREE`, which is `THREE` squared, or 9.  `POW` swaps its arguments so that the exponent comes first in the term.
5. **`POW TWO ZERO` and `ONE` are the same term.**  They are beta-eta equivalent: `λx.x` and `λf.λx.f x`, which eta-reduces to `λf.f`, but not beta-equivalent.

Each level of arithmetic repeats the level below it.  Alongside it sits a direct way to define the same operation by composing or transforming functions:

| Level | Repeated form | Direct form |
|-------|---------------|-------------|
| one more | `SUCC` | |
| addition | `ADD_ALT`: repeated successor | `ADD`: join the two chains |
| multiplication | `MULT_ALT`: repeated addition | `MULT_FULL`, `MULT_SHORT`: compose `n f`, `m` times |
| exponentiation | `POW_ALT`: repeated multiplication | `POW`: iterate the base as a transformer |

What the repeater is handed, level by level:

| Operation | The numeral that repeats | It is handed | Why |
|-----------|--------------------------|--------------|-----|
| `ADD` | `m` | `f` | `m` more links on the same chain |
| `MULT` | `m` | `n f` | each repeat is a block of `n` links |
| `POW` | `e` | `b` | each repeat multiplies the count by `b` |
| `ADD_ALT` | `m` | `SUCC` | each repeat adds one |
| `MULT_ALT` | `m` | `ADD n` | each repeat adds `n` |
| `POW_ALT` | `e` | `MULT b` | each repeat multiplies by `b` |

| Operation | Definition | Interpretation | Python |
|-----------|------------|----------------|--------|
| `SUCC` | $\lambda n.\lambda f.\lambda x.\, f\,(n\, f\, x)$ | one more application of `f` | `lambda n: lambda f: lambda x: f(n(f)(x))` |
| `ADD` | $\lambda m.\lambda n.\lambda f.\lambda x.\, m\, f\,(n\, f\, x)$ | `m` applications on top of `n` | `lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))` |
| `ADD_ALT` | $\lambda m.\lambda n.\, m\ \textbf{SUCC}\ n$ | start at `n`, repeat successor `m` times | `lambda m: lambda n: m(SUCC)(n)` |
| `MULT_FULL` | $\lambda m.\lambda n.\lambda f.\lambda x.\, m\,(n\, f)\, x$ | `m` groups of `n` applications | `lambda m: lambda n: lambda f: lambda x: m(n(f))(x)` |
| `MULT_SHORT` | $\lambda m.\lambda n.\lambda f.\, m\,(n\, f)$ | the same, eta-reduced | `lambda m: lambda n: lambda f: m(n(f))` |
| `MULT_ALT` | $\lambda m.\lambda n.\, m\,(\textbf{ADD}\, n)\ \textbf{ZERO}$ | add `n` to zero, `m` times | `lambda m: lambda n: m(ADD(n))(ZERO)` |
| `POW` | $\lambda b.\lambda e.\, e\, b$ | iterate the base transformer `e` times | `lambda b: lambda e: e(b)` |
| `POW_ALT` | $\lambda b.\lambda e.\, e\,(\textbf{MULT}\, b)\ \textbf{ONE}$ | multiply `ONE` by `b`, `e` times | `lambda b: lambda e: e(MULT(b))(ONE)` |

Here is the whole page in one runnable cell.  The decoder `TO_INT` and the Python arithmetic in the asserts are only for checking.  The Church terms themselves use no arithmetic:

<!-- church-py: church-arithmetic-demo -->
```python
# Church arithmetic in one cell: every operation, every alternative, and the checks.
ZERO = lambda f: lambda x: x
ONE = lambda f: lambda x: f(x)
TWO = lambda f: lambda x: f(f(x))
THREE = lambda f: lambda x: f(f(f(x)))
TO_INT = lambda n: n(lambda x: x + 1)(0)

SUCC = lambda n: lambda f: lambda x: f(n(f)(x))
ADD = lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))
ADD_ALT = lambda m: lambda n: m(SUCC)(n)
MULT_FULL = lambda m: lambda n: lambda f: lambda x: m(n(f))(x)
MULT_SHORT = lambda m: lambda n: lambda f: m(n(f))
MULT_ALT = lambda m: lambda n: m(ADD(n))(ZERO)
POW = lambda b: lambda e: e(b)
POW_ALT = lambda b: lambda e: e(MULT_ALT(b))(ONE)

print("SUCC THREE =", TO_INT(SUCC(THREE)))
print("ADD TWO THREE =", TO_INT(ADD(TWO)(THREE)))
print("MULT TWO THREE =", TO_INT(MULT_SHORT(TWO)(THREE)))
print("POW TWO THREE =", TO_INT(POW(TWO)(THREE)))
print("POW THREE TWO =", TO_INT(POW(THREE)(TWO)))
print("POW TWO ZERO =", TO_INT(POW(TWO)(ZERO)))

NUMS = [ZERO, ONE, TWO, THREE]
assert [TO_INT(n) for n in NUMS] == [0, 1, 2, 3]
assert [TO_INT(SUCC(THREE)), TO_INT(ADD(TWO)(THREE)), TO_INT(MULT_SHORT(TWO)(THREE))] == [4, 5, 6]
assert [TO_INT(POW(TWO)(THREE)), TO_INT(POW(THREE)(TWO)), TO_INT(POW(TWO)(ZERO))] == [8, 9, 1]
assert all(TO_INT(SUCC(a)) == TO_INT(a) + 1 for a in NUMS)
assert all(TO_INT(ADD(a)(b)) == TO_INT(ADD_ALT(a)(b)) == TO_INT(a) + TO_INT(b) for a in NUMS for b in NUMS)
assert all(TO_INT(MULT_FULL(a)(b)) == TO_INT(MULT_SHORT(a)(b)) == TO_INT(MULT_ALT(a)(b)) == TO_INT(a) * TO_INT(b) for a in NUMS for b in NUMS)
assert all(TO_INT(POW(a)(b)) == TO_INT(POW_ALT(a)(b)) == TO_INT(a) ** TO_INT(b) for a in NUMS for b in NUMS)
assert TO_INT(POW(ZERO)(ZERO)) == TO_INT(POW_ALT(ZERO)(ZERO)) == 1
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
SUCC THREE = 4
ADD TWO THREE = 5
MULT TWO THREE = 6
POW TWO THREE = 8
POW THREE TWO = 9
POW TWO ZERO = 1
```

---

### Reading the Code

- Every "value" here is a function, and nothing else exists.  `TRUE` and `FALSE` are not booleans in disguise; they are selectors.  `IF` works by applying its condition to the two branches and letting the condition choose.
- `church_to_int` is a decoder, not part of the encoding.  A Church numeral `n` means "apply `f` to `x`, `n` times."  Handing it Python's successor and `0` is only one way to read it back out.
- `SUCC` wraps one more application around whatever it was given.  That is why numerals compose without any arithmetic anywhere in sight.
- `ISZERO` applies `lambda _: FALSE` exactly `n` times to `TRUE`.  Applied zero times, the `TRUE` survives untouched; applied even once, it is gone.  With no numbers available, that is the only way to ask "is this zero?".

### Try It Yourself

Build operators the deck has not given you, using nothing but functions.

<!-- run: id=cs374-liascript-lambdacalculus2-6 viz=env -->
```python
TRUE  = lambda x: lambda y: x
FALSE = lambda x: lambda y: y
IF    = lambda b: lambda t: lambda f: b(t)(f)

ZERO  = lambda f: lambda x: x
SUCC  = lambda n: lambda f: lambda x: f(n(f)(x))
ADD   = lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))
MULT  = lambda m: lambda n: m(ADD(n))(ZERO)

to_int  = lambda n: n(lambda k: k + 1)(0)
to_bool = lambda b: b(True)(False)

ONE, TWO = SUCC(ZERO), SUCC(SUCC(ZERO))
THREE    = SUCC(TWO)

print("=== What you already have ===")
print("  to_int(THREE)            = " + str(to_int(THREE)))
print("  to_int(ADD(TWO)(THREE))  = " + str(to_int(ADD(TWO)(THREE))))
print("  to_int(MULT(TWO)(THREE)) = " + str(to_int(MULT(TWO)(THREE))))

# TODO 1: AND, OR, NOT. A Church boolean IS a selector, so each of these
#         is written by choosing what p should select.
#         Hint for the first: AND = lambda p: lambda q: p(q)(p)
AND = lambda p: lambda q: p            # replace me
OR  = lambda p: lambda q: p            # replace me
NOT = lambda p: p                      # replace me

print("\n=== Your booleans (all True until you fix the stubs) ===")
for name, expr in [("AND(TRUE)(FALSE)", AND(TRUE)(FALSE)),
                   ("OR(TRUE)(FALSE)",  OR(TRUE)(FALSE)),
                   ("NOT(TRUE)",        NOT(TRUE))]:
    print("  " + name.ljust(20) + " = " + str(to_bool(expr)))
print("  want: False, True, False")

# TODO 2: POW(m)(n) is m to the power n, and it is SHORTER than MULT.
#         Think about what happens when you apply one numeral to another.
POW = lambda m: lambda n: m            # replace me
print("\n  to_int(POW(TWO)(THREE)) = " + str(to_int(POW(TWO)(THREE))) + "   (want 8)")

# TODO 3: to_int decodes by counting. Decode THREE a DIFFERENT way: hand it
#         a function that appends to a string, so THREE becomes "fff".
#         What does that tell you about what a numeral actually is?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-6) <!-- code-viz link -->

Expected output: the first three lines are 3, 5 and 6.  Your three booleans all print `True` because the stubs return `p`, and `POW` reports 2 instead of 8.  Fix the stubs and the wanted values appear.

**In Python:**

<!-- church-py: f-f-three -->
```python
# F F THREE ->> SIX.  PRED is the predecessor from the pairs extension at the end of this page.
PAIR  = lambda a: lambda b: lambda s: s(a)(b)
FST   = lambda p: p(TRUE)
SND   = lambda p: p(FALSE)
SHIFT = lambda p: PAIR(SUCC(FST(p)))(FST(p))
PRED  = lambda n: SND(n(SHIFT)(PAIR(ZERO)(ZERO)))
F = lambda self: lambda n: IF(ISZERO(n))(lambda: ONE)(lambda: MULT(n)(self(self)(PRED(n))))()
assert to_int(F(F)(THREE)) == 6
```

**In Python:**

<!-- church-py: generator -->
```python
# G is the generator, and FACT = F F with F = λself. G (λv. (self self) v)
G = lambda rec: lambda n: IF(ISZERO(n))(lambda: ONE)(lambda: MULT(n)(rec(PRED(n))))()
F = lambda self: G(lambda v: self(self)(v))
assert to_int(F(F)(THREE)) == 6
```

**In Python:**

<!-- church-py: z -->
```python
# Z = λf. (λx. f (λv. (x x) v)) (λx. f (λv. (x x) v)), and FACT = Z G
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))
assert to_int(Z(G)(THREE)) == 6
```

**In Python:**

<!-- church-py: y -->
```python
# Y = λf. (λx. f (x x)) (λx. f (x x)).  In Python, Y G never returns.
Y = lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))
try:
    Y(G)
    y_returned = True
except RecursionError:
    y_returned = False
assert y_returned is False
```

---

# Check Your Understanding

`TRUE = \x.\y.x` and `FALSE = \x.\y.y`. A Church boolean is best described as:

[(X)] A selector: a function that picks one of the two things handed to it
[( )] A number in disguise, 1 for true and 0 for false
[( )] A primitive the lambda calculus provides
[( )] A pair whose first element is a flag

---

`IF = \b.\t.\f. b t f` works because:

[(X)] The boolean itself does the choosing; `IF` only hands it the two branches
[( )] It compares `b` against `TRUE`
[( )] It evaluates both branches and discards one
[( )] It relies on short-circuit evaluation

---

The Church numeral `THREE` is:

[(X)] A function that applies its first argument to its second, three times
[( )] The literal 3, encoded in binary
[( )] A list of three elements
[( )] A pair of `TWO` and `SUCC`

---

`ISZERO n` applies `\_.FALSE` to `TRUE`, `n` times. That decides zero because:

[(X)] Applied zero times the `TRUE` is never replaced; applied any positive number of times it becomes `FALSE`
[( )] It compares `n` against `ZERO` directly
[( )] `FALSE` absorbs any further application
[( )] Church numerals carry a zero flag

---

`PRED` is far harder than `SUCC` because:

[(X)] A numeral can only build applications outward, so removing one means rebuilding the count, classically with a pair that lags one behind
[( )] Subtraction is undefined on natural numbers
[( )] It requires the Y combinator
[( )] `SUCC` is not invertible in principle

---

The lambda calculus needs a fixed-point combinator because:

[(X)] A term has no name at the moment it is written, so a function cannot call itself by name
[( )] Beta reduction cannot express repetition
[( )] Church numerals are too weak to count loop iterations
[( )] Substitution is not powerful enough to duplicate a term

---

$\textbf{Y}$ diverges in Scheme but $\textbf{Z}$ does not, because:

[(X)] Scheme evaluates arguments before calling, so Y's inner `(x x)` re-triggers before `f` can reach its base case; Z's extra lambda makes that self-application a value instead
[( )] Z has a base case built into it and Y does not
[( )] Y is not a closed term, so Scheme cannot bind its free variables
[( )] Scheme's `lambda` is not the same construct as the calculus's abstraction

---

## 9.  Exercises

1.  *Pairs.*  Define $\textbf{PAIR} = \lambda a. \lambda b. \lambda f.\, f\, a\, b$, with $\textbf{FST} = \lambda p.\, p\, \textbf{K}$ and $\textbf{SND} = \lambda p.\, p\, \textbf{KI}$.  Verify in Python.  Then say what data structure you built from nothing, and what your AST could, in principle, be encoded as.
2.  *IS-ZERO.*  Define $\textbf{ISZERO} = \lambda n.\, n\, (\lambda x.\, \textbf{FALSE})\, \textbf{TRUE}$ and verify it on 0, 1, and 2.  Explain the trick: what happens to TRUE if $f$ is applied even once?
3.  *NAND.*  Build NAND from the flock (any correct construction).  Verify all four input pairs in code, and present your reduction for one pair on the board.
4.  *Flock report.*  Watch or skim Lebec's "A Flock of Functions" (linked below) and write a half page on one construction he presents that we did not build today.  Reduce or verify it yourself.
5.  *Church list.*  Build a Church-encoded linked list: `NIL`, `CONS(head)(tail)`, `HEAD`, `TAIL`, `ISNIL`.  Represent the list `[1, 2, 3]` as Church numerals in a Church list, and write a `to_python_list` function that decodes it.
6.  *Tie the knot.*  Write `sumlist-generator` so that $\textbf{Z}$ turns it into a function that sums a Scheme list.  Then write the same thing the ordinary way, with `define` and a self-reference, and say in two sentences what the name was doing that $\textbf{Z}$ now does instead.
7.  *Mechanical audit.*  Choose one Church-encoding reduction you performed by hand in this module (for example, $\textbf{ISZERO}\, \overline{1}$ or $\textbf{FST}\, (\textbf{PAIR}\, a\, b)$) and verify it mechanically using Lambda-Py / pycombinator (https://finsberg.github.io/pycombinator/docs/lambda-talk.html) or your own Python reducer.  Include the transcript, and reconcile in one sentence: did the machine agree with your hand derivation step for step, and if not, which artifact erred?

---

## Reflection Prompt

In your notebook: numbers, booleans, pairs, and conditionals all dissolved into functions today.  Does anything in computing now seem irreducibly data to you, or is it functions all the way down?  Defend your answer with one example, knowing that your team's language will choose what to make primitive.

---

## 10.  Further Reading

- Gabriel Lebec.  "Lambda as JS, or A Flock of Functions": https://speakerdeck.com/glebec/lambda-as-js-or-a-flock-of-functions-combinators-lambda-calculus-and-church-encodings-in-javascript (talk recording also online).  This is the companion reading for the lambda calculus half of today's module; every Python cell in Parts I through IV mirrors a section of that talk.
- **Lambda-Py / pycombinator**: combinators and Church encodings in Python.  Run every Church encoding from today interactively in your browser: https://finsberg.github.io/pycombinator/docs/lambda-talk.html
- Raymond Smullyan.  *To Mock a Mockingbird* (1985): the combinator birds.
- Raul Rojas.  "A Tutorial Introduction to the Lambda Calculus" (online), sections on encodings.
- Kate Morley.  [Boolean logic in the lambda calculus](https://web.archive.org/web/20210302223731/https://code.iamkate.com/lambda-calculus/boolean-logic/).
- [Church numerals and the successor, CS 312 recitation notes, Cornell University](http://www.cs.cornell.edu/courses/cs312/2008sp/recitations/rec26.html).
- [Build a Lambda Calculus Reducer](https://www.billmongan.com/Ursinus-CS374/Tutorials/LambdaCalculusReducer): builds the derivation from Part IV one step at a time in Python, from a factorial that takes a copy of itself through to the machinery separated out, and then implements the reducer that checks your hand reductions mechanically.  The Team Language Project's optional [lambda-calculus core extension](https://www.billmongan.com/Ursinus-CS374/Tutorials/LanguageExtensions) builds on the Church encodings from this activity.
- `call/cc`: capturing the rest of the computation as a value, and deriving break, return, exceptions, cooperative schedulers, generators, and backtracking from it.  The Team Language Project's optional [continuations extension](https://www.billmongan.com/Ursinus-CS374/Tutorials/LanguageExtensions) builds on this.
- The Curry-Howard correspondence: propositions as types, products and sums, the empty type and absurdity, and a glimpse of dependent types.  Philip Wadler, *Propositions as Types*.

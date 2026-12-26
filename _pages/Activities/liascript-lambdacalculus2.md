<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-lambdacalculus2.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Lambda Calculus II: Church Encodings and Combinators

---

## Learning Goals

After today you can:

1. Name a combinator as a closed term, and reduce one beta step at a time
2. Encode booleans, numerals, and conditionals as functions, and decode one back to Python
3. Build the fixed-point combinators **Z** and **Y** from the problem, and say why only one runs under call-by-value

You will need goals 2 and 3 in the [Lambda Calculus lab](https://www.billmongan.com/Ursinus-CS374-Fall2026/Assignments/LambdaCalculus).

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**). Think each model through on your own first, then talk it over. The Recorder posts your answers to the Class Activity Questions discussion board; the Presenter reports out where you disagreed.

---

## Key Concepts

| Term | What it means |
|------|---------------|
| **Combinator** | A closed term with no free variables, so it can be named and used anywhere |
| **Church boolean** | A function that selects its first or second argument: `TRUE` and `FALSE` are `K` and `KI` |
| **Church numeral** | $f$ applied $n$ times: `ZERO` ignores `f`, `SUCC` adds one application |
| **Currying** | Every function takes exactly one argument, so `TWO f x` reads `(TWO f) x` |
| **Lazy branch** | Passing both arms as thunks, so an unused arm is never evaluated |
| **Fixed point** | A value with `g (Y g) = Y g`; **Z** finds one without looping under call-by-value |

---

## Today's Plan

1. Part I: the bird combinators, and **S K K = I**
2. Part II: Church booleans, and `if` as plain application
3. Part III: Church numerals, arithmetic, and the `PRED` you need later
4. Part IV: deriving **Z** in five steps, and why **Y** hangs
5. Reflection, on your own

Everything after the slide marked *In-class work stops here* is self-paced: the exercises, the pairs and predecessor extension, the backwards derivation of **Y**, and Part V's same program in Python and JavaScript. Nothing graded assumes them, and the pairs extension supplies the `PRED` that Part IV's factorial uses.

---


# Part I: The Flock

## 1.  Combinators: Closed Terms with Names

A **combinator** is a lambda term with no free variables. Being closed is what lets us give it a permanent name: a closed term can be replaced by its name anywhere without changing meaning, which is referential transparency. The four we use today:

$$
\textbf{I} = \lambda x.x, \qquad
\textbf{K} = \lambda x.\lambda y.x, \qquad
\textbf{C} = \lambda f.\lambda a.\lambda b.\, f\, b\, a, \qquad
\textbf{S} = \lambda f.\lambda g.\lambda x.\, f\, x\, (g\, x)
$$

`K` selects its first argument and ignores the second, so `KI` selects its second. `C` flips the two arguments handed to `f`. `S` shares one argument between two functions. **S** and **K** together are complete: every closed term can be written with just those two, so a language does not need **I** as a built-in.


# Model 1: Combinators as Birds
# Critical Thinking Questions
<!-- run: id=cs374-liascript-lambdacalculus2-1 viz=env -->
```python
TRUE  = lambda x: lambda y: x
FALSE = lambda x: lambda y: y

def church_to_bool(b):
    return b(True)(False)

print("church_to_bool(TRUE)  =", church_to_bool(TRUE))
print("church_to_bool(FALSE) =", church_to_bool(FALSE))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-1) <!-- code-viz link -->
<!-- church-py: k-i -->
```python
# K I ->β λy.λx.x =α KI, and KI a b ->> b
I = lambda x: x
K = lambda x: lambda y: x
KI = K(I)
assert KI("a") is I
assert KI("a")("b") == "b"
```
<!-- church-py: c-and-s -->
```python
# C K A B = KI A B, and S K K A = I A
C = lambda f: lambda a: lambda b: f(b)(a)
S = lambda f: lambda g: lambda x: f(x)(g(x))
assert C(K)("A")("B") == KI("A")("B") == "B"
assert S(K)(K)("A") == I("A") == "A"
```
<!-- run: id=cs374-liascript-lambdacalculus2-11 viz=lambda lang=lambda -->
```
NOT TRUE
= (λb. b FALSE TRUE) (λx.λy. x)
->β (λx.λy. x) FALSE TRUE
->β (λy. FALSE) TRUE
->β FALSE  OK
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-11) <!-- code-viz link -->
# The birds, reduced
# C K A B = KI A B, and S K K A = I A
<!-- church-py: booleans -->
```python
# TRUE = K, FALSE = KI, NOT, AND and OR.  to_bool decodes a Church boolean.
TRUE  = lambda x: lambda y: x
FALSE = lambda x: lambda y: y
NOT = lambda b: b(FALSE)(TRUE)
AND = lambda p: lambda q: p(q)(p)
OR  = lambda p: lambda q: p(p)(q)
to_bool = lambda b: b(True)(False)
assert (to_bool(TRUE), to_bool(FALSE)) == (True, False)
assert [to_bool(AND(p)(q)) for p in (TRUE, FALSE) for q in (TRUE, FALSE)] == [True, False, False, False]
assert [to_bool(OR(p)(q)) for p in (TRUE, FALSE) for q in (TRUE, FALSE)] == [True, True, True, False]
```
<!-- church-py: not-true -->
```python
# NOT TRUE ->> FALSE
assert to_bool(NOT(TRUE)) is False
```
<!-- run: id=cs374-liascript-lambdacalculus2-12 viz=lambda lang=lambda -->
```
AND TRUE FALSE
= (λp.λq. p q p) TRUE FALSE
->β (λq. TRUE q TRUE) FALSE
->β TRUE FALSE TRUE
= (λx.λy. x) FALSE TRUE
->β (λy. FALSE) TRUE
->β FALSE  OK
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-12) <!-- code-viz link -->
<!-- church-py: and-true-false -->
```python
# AND TRUE FALSE ->> FALSE
assert to_bool(AND(TRUE)(FALSE)) is False
```
<!-- church-py: discard-omega -->
```python
# AND FALSE Ω ->> FALSE and OR TRUE Ω ->> TRUE, with Ω passed as a thunk
OMEGA = lambda: (lambda w: w(w))(lambda w: w(w))   # calling it recurses until Python stops it
AND_LAZY = lambda p: lambda q: p(q)(lambda: p)()
OR_LAZY  = lambda p: lambda q: p(lambda: p)(q)()
assert to_bool(AND_LAZY(FALSE)(OMEGA)) is False
assert to_bool(OR_LAZY(TRUE)(OMEGA)) is True
```

# Part II: Truth, Built from Selection

## 2.  Church Booleans

A Church boolean is a selector: it takes two candidates and returns one. That is exactly `K` and `KI`:

$$
\textbf{TRUE} = \lambda x.\lambda y.x \qquad \textbf{FALSE} = \lambda x.\lambda y.y
$$

`NOT`, `AND` and `OR` are written by choosing what the boolean should select. `IF b THEN u ELSE v` is just `b(u)(v)`, because `b` already is the selection. Laziness is the one subtlety: pass both arms as thunks, `b(lambda: u)(lambda: v)()`, so the unused arm is never reduced.


<!-- run: id=cs374-liascript-lambdacalculus2-2 viz=env -->
```python
# Church booleans: TRUE selects first, FALSE selects second.
TRUE  = lambda x: lambda y: x          # K  (Kestrel)
FALSE = lambda x: lambda y: y          # KI (Kite)
NOT   = lambda b: b(FALSE)(TRUE)
AND   = lambda p: lambda q: p(q)(p)
OR    = lambda p: lambda q: p(p)(q)

# Decode helper: peek inside any Church boolean
def church_to_bool(b):
    return b(True)(False)

show_bool = lambda b: b("TRUE")("FALSE")   # a boolean selects its own name

print("=== Church Booleans ===")
print("church_to_bool(TRUE)  =", church_to_bool(TRUE))
print("church_to_bool(FALSE) =", church_to_bool(FALSE))
print("NOT TRUE        =", show_bool(NOT(TRUE)))
print("NOT FALSE       =", show_bool(NOT(FALSE)))
print("AND TRUE FALSE  =", show_bool(AND(TRUE)(FALSE)))
print("OR  TRUE FALSE  =", show_bool(OR(TRUE)(FALSE)))

# if-then-else is just application: b(then)(else)
print("\n=== Church if-then-else ===")
print("if TRUE  then 'yes' else 'no' =", TRUE("yes")("no"))
print("if FALSE then 'yes' else 'no' =", FALSE("yes")("no"))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-2) <!-- code-viz link -->

## Church Booleans: Runnable


## Worked: NOT, Then EQUALS from Its Truth Table

<!-- church-py: not-and-equals -->
```python
# NOT TRUE = FALSE, NOT FALSE = TRUE, and both EQUALS definitions give the truth table
EQ_SELECT   = lambda p: lambda q: p(q)(NOT(q))
EQ_RULE_OUT = lambda p: lambda q: AND(OR(p)(NOT(q)))(OR(NOT(p))(q))
assert (to_bool(NOT(TRUE)), to_bool(NOT(FALSE))) == (False, True)
assert [to_bool(EQ_SELECT(p)(q)) for p in (FALSE, TRUE) for q in (FALSE, TRUE)] == [True, False, False, True]
assert [to_bool(EQ_RULE_OUT(p)(q)) for p in (FALSE, TRUE) for q in (FALSE, TRUE)] == [True, False, False, True]
```
<!-- run: id=cs374-liascript-lambdacalculus2-3 viz=env -->
```python
TRUE  = lambda a: lambda b: a
FALSE = lambda a: lambda b: b
NOT   = lambda x: x(FALSE)(TRUE)
AND   = lambda p: lambda q: p(q)(FALSE)
OR    = lambda p: lambda q: p(TRUE)(q)

EQ1 = lambda p: lambda q: AND(OR(p)(NOT(q)))(OR(NOT(p))(q))
EQ2 = lambda p: lambda q: p(q)(NOT(q))

show = lambda b: b(1)(0)
print("p q  EQ1 EQ2")
for p in (FALSE, TRUE):
    for q in (FALSE, TRUE):
        print(show(p), show(q), "", show(EQ1(p)(q)), " ", show(EQ2(p)(q)))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-3) <!-- code-viz link -->

## Worked: IF and NOT, One Redex per Line

<!-- church-py: if -->
```python
# IF TRUE u v ->> u and IF FALSE u v ->> v
IF = lambda b: lambda t: lambda e: b(t)(e)
assert IF(TRUE)("u")("v") == "u"
assert IF(FALSE)("u")("v") == "v"
```
<!-- church-py: not-false -->
```python
# NOT FALSE ->> TRUE
assert to_bool(NOT(FALSE)) is True
```
<!-- church-py: if-omega -->
```python
# IF TRUE a Ω ->> a, with both branches passed as thunks
assert IF(TRUE)(lambda: "a")(OMEGA)() == "a"
```

## Model 2: Prove the Logic

> **CTQ 2.1** Give `NOT` as a lambda term over Church booleans.
>
> **CTQ 2.2** Write `EQUALS` as a Church boolean that compares two numerals, from the truth table.
>
> **CTQ 2.3** Show `IF TRUE a b ->> a` in two beta steps.


# AND FALSE Ω ->> FALSE and OR TRUE Ω ->> TRUE, with Ω passed as a thunk

# Part III: Numbers as Repetition

## 3.  Church Numerals

A numeral is `f` applied `n` times:

$$
\overline{0} = \lambda f.\lambda x.x, \qquad
\overline{n+1} = \lambda f.\lambda x.\, f\,(n\,f\,x)
$$

So `SUCC` adds one application, `PLUS m n` runs `n`'s applications and then puts `m`'s on top, `MULT m n` composes them, and `POW b e` applies the numeral `b` as a transformer `e` times.


<!-- church-py: numerals -->
```python
# ZERO through THREE, SUCC, PLUS (also called ADD) and MULT.  to_int counts the applications.
ZERO  = lambda f: lambda x: x
ONE   = lambda f: lambda x: f(x)
TWO   = lambda f: lambda x: f(f(x))
THREE = lambda f: lambda x: f(f(f(x)))
SUCC  = lambda n: lambda f: lambda x: f(n(f)(x))
PLUS  = lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))
ADD   = PLUS
MULT  = lambda m: lambda n: m(PLUS(n))(ZERO)
to_int = lambda n: n(lambda k: k + 1)(0)
assert [to_int(n) for n in (ZERO, ONE, TWO, THREE)] == [0, 1, 2, 3]
```
<!-- church-py: zero-and-two-applied -->
```python
# ZERO g a ->> a and TWO g a ->> g (g a)
g = lambda s: "g(" + s + ")"     # a stand-in for the free g that shows each call
assert ZERO(g)("a") == "a"
assert TWO(g)("a") == "g(g(a))"
```

## Reading a Numeral: Repeated Application and Currying

A numeral is curried, so `TWO f x` reads `(TWO f) x`: each call binds exactly one parameter, and `ADD(TWO)` is still a function until it gets its second numeral. Run the cells and read the asserts as the results.


<!-- church-py: curry-steps -->
```python
# Each call to a curried function binds exactly one parameter.
increment = lambda x: x + 1
keep_three = (lambda x: lambda y: x)(3)    # binds x := 3 and returns a function of y
assert keep_three(99) == 3                  # binds y := 99; the body reads x, so the answer is 3
three_incs = THREE(increment)               # binds f := increment; still a function of x
assert callable(three_incs)
assert three_incs(0) == 3                   # binds x := 0
assert THREE(increment)(0) == 3
```
<!-- church-py: partial-application -->
```python
# ADD(TWO) and MULT(THREE) are partial applications: each is still a function until it gets its second numeral.
add_two = ADD(TWO)
assert callable(add_two) and to_int(add_two(THREE)) == 5
times_three = MULT(THREE)
assert callable(times_three) and to_int(times_three(TWO)) == 6
```
<!-- church-py: succ-one -->
```python
# SUCC ONE ->> TWO
assert to_int(SUCC(ONE)) == 2
assert SUCC(ONE)(g)("a") == TWO(g)("a") == "g(g(a))"
```
<!-- run: id=cs374-liascript-lambdacalculus2-13 viz=lambda lang=lambda -->
```
SUCC TWO
= (λn.λf.λx. f (n f x)) (λf.λx. f (f x))
->β λf.λx. f ((λf.λx. f (f x)) f x)
->β λf.λx. f ((λx. f (f x)) x)
->β λf.λx. f (f (f x))
= THREE  OK
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-13) <!-- code-viz link -->
<!-- church-py: succ-two -->
```python
# SUCC TWO ->> THREE
assert to_int(SUCC(TWO)) == 3
```
<!-- church-py: succ-three -->
```python
# SUCC = λn.λf.λx.f (n f x), and SUCC THREE ->> FOUR
SUCC = lambda n: lambda f: lambda x: f(n(f)(x))
mark = lambda s: "f(" + s + ")"       # shows each application of f
assert to_int(SUCC(THREE)) == 4
assert SUCC(THREE)(mark)("x") == "f(f(f(f(x))))"
assert to_int(SUCC(ZERO)) == 1 and SUCC(ZERO)(mark)("x") == "f(x)"
```

## Worked: PLUS, ISZERO and MULT, One Redex per Line

<!-- church-py: add-two-three -->
```python
# ADD TWO THREE and PLUS TWO THREE ->> λf.λx.f (f (f (f (f x)))), which is FIVE
assert to_int(ADD(TWO)(THREE)) == 5
assert PLUS(TWO)(THREE)(g)("x") == "g(g(g(g(g(x)))))"
```
<!-- church-py: plus-one-two -->
```python
# PLUS ONE TWO ->> THREE
assert to_int(PLUS(ONE)(TWO)) == 3
```
<!-- church-py: add-alt -->
```python
# ADD = λm.λn.λf.λx.m f (n f x).  ADD_ALT = λm.λn.m SUCC n: n starts and m repeats SUCC.
ADD = lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))
ADD_ALT = lambda m: lambda n: m(SUCC)(n)
assert to_int(ADD(TWO)(THREE)) == to_int(ADD_ALT(TWO)(THREE)) == 5
assert to_int(ADD(ZERO)(THREE)) == to_int(ADD_ALT(ZERO)(THREE)) == 3
assert to_int(ADD(THREE)(ZERO)) == to_int(ADD_ALT(THREE)(ZERO)) == 3
assert ADD_ALT(TWO)(THREE)(mark)("x") == "f(f(f(f(f(x)))))"
```
<!-- church-py: iszero -->
```python
# ISZERO ZERO ->> TRUE, ISZERO ONE ->> FALSE and ISZERO TWO ->> FALSE
ISZERO = lambda n: n(lambda z: FALSE)(TRUE)
assert to_bool(ISZERO(ZERO)) is True
assert to_bool(ISZERO(ONE)) is False
assert to_bool(ISZERO(TWO)) is False
```
<!-- church-py: mult-two-three -->
```python
# MULT TWO THREE ->> SIX, and MULT THREE TWO reaches the same numeral
assert to_int(MULT(TWO)(THREE)) == 6
assert to_int(MULT(THREE)(TWO)) == 6
```
<!-- church-py: mult-direct -->
```python
# MULT_FULL = λm.λn.λf.λx.m (n f) x, MULT_SHORT = λm.λn.λf.m (n f), MULT_ALT = λm.λn.m (ADD n) ZERO
increment = lambda x: x + 1
g = THREE(increment)
MULT_FULL = lambda m: lambda n: lambda f: lambda x: m(n(f))(x)
MULT_SHORT = lambda m: lambda n: lambda f: m(n(f))
MULT_ALT = lambda m: lambda n: m(ADD(n))(ZERO)
assert [g(0), g(g(0)), TWO(g)(0)] == [3, 6, 6]
assert to_int(MULT_FULL(TWO)(THREE)) == to_int(MULT_SHORT(TWO)(THREE)) == to_int(MULT_ALT(TWO)(THREE)) == 6
assert to_int(MULT_FULL(ZERO)(THREE)) == to_int(MULT_SHORT(ZERO)(THREE)) == to_int(MULT_ALT(ZERO)(THREE)) == 0
assert to_int(MULT_FULL(THREE)(ZERO)) == to_int(MULT_SHORT(THREE)(ZERO)) == to_int(MULT_ALT(THREE)(ZERO)) == 0
assert to_int(MULT_FULL(ONE)(THREE)) == to_int(MULT_SHORT(ONE)(THREE)) == to_int(MULT_ALT(ONE)(THREE)) == 3
assert to_int(MULT_SHORT(THREE)(ONE)) == to_int(MULT_ALT(THREE)(ONE)) == 3
```
<!-- church-py: pow -->
```python
# POW TWO TWO ->> FOUR, and POW TWO ZERO ->> λx.x, which acts like ONE
POW = lambda m: lambda n: n(m)
assert to_int(POW(TWO)(TWO)) == 4
assert POW(TWO)(ZERO)("anything") == "anything"
assert to_int(POW(TWO)(ZERO)) == 1
```
<!-- church-py: pow-transformer -->
```python
# POW = λb.λe.e b: the exponent e iterates the base numeral b as a function transformer.
POW = lambda b: lambda e: e(b)
increment = lambda x: x + 1
f0 = increment
f1 = TWO(f0)
f2 = TWO(f1)
f3 = TWO(f2)
assert [f0(0), f1(0), f2(0), f3(0)] == [1, 2, 4, 8]
assert THREE(TWO)(increment)(0) == 8
assert to_int(POW(TWO)(THREE)) == 8
assert to_int(POW(THREE)(TWO)) == 9
assert to_int(POW(TWO)(ONE)) == 2 and to_int(POW(ONE)(THREE)) == 1
```
<!-- church-py: pow-alt -->
```python
# POW_ALT = λb.λe.e (MULT b) ONE: start at ONE and multiply by b, e times.
POW_ALT = lambda b: lambda e: e(MULT(b))(ONE)
assert to_int(POW_ALT(TWO)(THREE)) == to_int(POW(TWO)(THREE)) == 8
assert to_int(POW_ALT(THREE)(TWO)) == to_int(POW(THREE)(TWO)) == 9
assert to_int(POW_ALT(TWO)(ZERO)) == to_int(POW(TWO)(ZERO)) == 1
assert to_int(POW_ALT(ZERO)(ZERO)) == to_int(POW(ZERO)(ZERO)) == 1
```
<!-- church-py: pow-zero -->
```python
# POW TWO ZERO and POW ZERO ZERO reduce to λx.x, which acts like ONE (beta-eta equal, not beta-equal).
identity = lambda x: x
assert POW(TWO)(ZERO)(increment)(5) == ONE(increment)(5) == 6
assert POW(TWO)(ZERO)("anything") == identity("anything")
assert to_int(POW(ZERO)(ZERO)) == 1 and 0 ** 0 == 1
assert to_int(POW(ZERO)(THREE)) == 0
```

## Common Misconceptions, and the Whole Hierarchy

`THREE(TWO)` is not multiplication: `THREE` applies `TWO` three times as a transformer, so it exponentiates. `POW` is not commutative (`TWO^THREE` is 8, `THREE^TWO` is 9). And `POW TWO ZERO` reduces to `λx.x`, which is beta-eta equal to `ONE`, so this encoding makes $0^0 = 1$.


<!-- run: id=cs374-liascript-lambdacalculus2-4 viz=env -->
```python
ZERO = lambda f: lambda x: x
SUCC = lambda n: lambda f: lambda x: f(n(f)(x))

def church_to_int(n):
    return n(lambda x: x + 1)(0)

ONE = SUCC(ZERO)
TWO = SUCC(ONE)
print("church_to_int(ZERO) =", church_to_int(ZERO))
print("church_to_int(ONE)  =", church_to_int(ONE))
print("church_to_int(TWO)  =", church_to_int(TWO))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-4) <!-- code-viz link -->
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

## Church Encodings: Runnable

<!-- run: id=cs374-liascript-lambdacalculus2-5 viz=env -->
```python
# Church encodings, executable. Python lambdas ARE lambda calculus terms.

TRUE  = lambda x: lambda y: x          # K  (Kestrel)
FALSE = lambda x: lambda y: y          # KI (Kite)
NOT   = lambda b: b(FALSE)(TRUE)
AND   = lambda p: lambda q: p(q)(p)
OR    = lambda p: lambda q: p(p)(q)

show_bool = lambda b: b("TRUE")("FALSE")    # a boolean selects its own name

# Decode helpers
def church_to_bool(b):
    return b(True)(False)

def church_to_int(n):
    return n(lambda x: x + 1)(0)

print("=== Church Numerals ===")
ZERO  = lambda f: lambda x: x
SUCC  = lambda n: lambda f: lambda x: f(n(f)(x))
PLUS  = lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))
MULT  = lambda m: lambda n: m(PLUS(n))(ZERO)
EXP   = lambda m: lambda n: n(m)    # m^n; shockingly simple

ONE, TWO = SUCC(ZERO), SUCC(SUCC(ZERO))
THREE    = PLUS(ONE)(TWO)
SIX      = MULT(TWO)(THREE)
EIGHT    = EXP(TWO)(THREE)   # 2^3

print("church_to_int(ZERO)  =", church_to_int(ZERO))
print("church_to_int(ONE)   =", church_to_int(ONE))
print("church_to_int(TWO)   =", church_to_int(TWO))
print("ONE, TWO, 1+2, 2*3  =", church_to_int(ONE), church_to_int(TWO), church_to_int(THREE), church_to_int(SIX))
print("2^3 =", church_to_int(EIGHT))

# if-then-else is just application: b(then)(else)
print("\n=== Church if-then-else ===")
print("if TRUE: 'yes'  =", TRUE("yes")("no"))
print("if FALSE: 'yes' =", FALSE("yes")("no"))

# ISZERO: apply (lambda x: FALSE) n times to TRUE. If n=0, never applied.
ISZERO = lambda n: n(lambda _: FALSE)(TRUE)
print("\n=== ISZERO ===")
for n, val in [(ZERO, "ZERO"), (ONE, "ONE"), (TWO, "TWO")]:
    print(f"ISZERO({val}) = {show_bool(ISZERO(n))}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-5) <!-- code-viz link -->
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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-6) <!-- code-viz link -->

# Part IV: Recursion Without Names

## 4.  The Problem: A Lambda Has No Name to Call

A lambda has no name inside its own body, so `lambda n: 1 if n == 0 else n * ???(n - 1)` cannot be written: there is nothing to put where `???` is.

## 5.  Deriving the Combinator One Step at a Time

Hand the function a copy of itself (`F = λself. G (λv. (self self) v)`), hide the self-application behind a name, lift the factorial logic out (`fact_gen`), abstract over the generator, and strip the delay. What remains is a combinator that knows nothing about factorials:

$$
\textbf{Z} = \lambda f.\, (\lambda x.\, f\,(\lambda v.\, (x\,x)\,v))\,(\lambda x.\, f\,(\lambda v.\, (x\,x)\,v))
$$

The classical **Y** drops the `λv` wrapper, so under call-by-value `Y g` evaluates `Y g` again before `g` ever runs and it loops. **Z** delays that one self-application, so recursion that stops is possible. This is the whole reason a strict language needs **Z**.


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
<!-- church-py: generator -->
```python
# G is the generator, and FACT = F F with F = λself. G (λv. (self self) v)
G = lambda rec: lambda n: IF(ISZERO(n))(lambda: ONE)(lambda: MULT(n)(rec(PRED(n))))()
F = lambda self: G(lambda v: self(self)(v))
assert to_int(F(F)(THREE)) == 6
```
<!-- church-py: z -->
```python
# Z = λf. (λx. f (λv. (x x) v)) (λx. f (λv. (x x) v)), and FACT = Z G
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))
assert to_int(Z(G)(THREE)) == 6
```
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
<!-- run: id=cs374-liascript-lambdacalculus2-7 viz=env -->
```python
# The derivation, each step runnable, so you can watch the machinery
# separate itself from the factorial one line at a time.

# Step 0 does not appear here, because it cannot be written:
#     lambda n: 1 if n == 0 else n * ???(n - 1)
# There is no name to put where ??? is.

# Step 1: hand the function a copy of itself, as an ordinary argument.
step1 = lambda self, n: 1 if n == 0 else n * self(self, n - 1)
print("step1 :", step1(step1, 5), "  called as step1(step1, 5)")

# Step 1, curried, one argument at a time, as the calculus insists.
# 'self' is a function you must apply to itself before you can use it.
step1c = lambda self: lambda n: 1 if n == 0 else n * self(self)(n - 1)
print("step1c:", step1c(step1c)(5), "  called as step1c(step1c)(5)")

# Step 2: the body is ugly because self(self) is spelled out inside it.
# Bind that self-application to a name so the body reads like factorial.
step2 = lambda self: (
    lambda rec: lambda n: 1 if n == 0 else n * rec(n - 1)
)(lambda v: self(self)(v))
print("step2 :", step2(step2)(5), "  the inner body now says rec(n - 1)")

# Step 3: that inner body never mentions self, so lift it out.  fact_gen is
# pure factorial logic: not recursive, no name of its own, calls what it gets.
fact_gen = lambda rec: lambda n: 1 if n == 0 else n * rec(n - 1)
step3 = lambda self: fact_gen(lambda v: self(self)(v))
print("step3 :", step3(step3)(5), "  logic and machinery now separate")

# Step 4: step3 mentions fact_gen only because we typed it there.  Abstract
# over it and nothing about factorial is left.  What remains is a combinator.
Z = lambda f: (lambda x: f(lambda v: (x(x))(v)))(
               lambda x: f(lambda v: (x(x))(v)))
print("step4 :", Z(fact_gen)(5), "  Z(fact_gen), and Z knows nothing of factorials")

# Proof that nothing about factorial survived: hand Z other generators.
fib_gen = lambda rec: lambda n: n if n < 2 else rec(n - 1) + rec(n - 2)
sum_gen = lambda rec: lambda xs: 0 if not xs else xs[0] + rec(xs[1:])
print()
print("Z(fib_gen)(10)           =", Z(fib_gen)(10))
print("Z(sum_gen)([1, 2, 3, 4]) =", Z(sum_gen)([1, 2, 3, 4]))

# Expected output:
# step1 : 120   called as step1(step1, 5)
# step1c: 120   called as step1c(step1c)(5)
# step2 : 120   the inner body now says rec(n - 1)
# step3 : 120   logic and machinery now separate
# step4 : 120   Z(fact_gen), and Z knows nothing of factorials
#
# Z(fib_gen)(10)           = 55
# Z(sum_gen)([1, 2, 3, 4]) = 10
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-7) <!-- code-viz link -->

---

**In-class work stops here.**

## 6.  Check Your Understanding

1. Which combinator selects its second argument? Write `KI` as a lambda.
2. Decode `THREE(f)(x)` for any `f` and `x`, and say how many `f`s appear.
3. Show `IF FALSE a b ->> b` in two beta steps.
4. Why does `AND FALSE Ω` stop when `Ω` is passed as a thunk, while the same term in Scheme prints both branches?

## 7.  Exercises

1.  Prove $\textbf{C}\,\textbf{K}\,A\,B = \textbf{KI}\,A\,B$ by reduction, and check it in Python.
2.  Write `XOR` from its truth table as a term over Church booleans.
3.  Write `ISZERO` so that `ISZERO ZERO` reduces to `TRUE` and `ISZERO ONE` to `FALSE`.
4.  Show `ADD TWO THREE ->> FIVE` one beta step at a time.

## Reflection Prompt

In your notebook: numbers, booleans, pairs, and conditionals all dissolved into functions today. Does anything in computing now seem irreducibly data to you, or is it functions all the way down? Defend your answer with one example.

## 8.  Further Reading

- Gabriel Lebec. "Lambda as JS, or A Flock of Functions": https://speakerdeck.com/glebec/lambda-as-js-or-a-flock-of-functions-combinators-lambda-calculus-and-church-encodings-in-javascript -- the companion reading for Parts I-IV.
- **Lambda-Py / pycombinator**: run every Church encoding interactively: https://finsberg.github.io/pycombinator/docs/lambda-talk.html
- Raymond Smullyan. *To Mock a Mockingbird* (1985): the combinator birds.
- Raul Rojas. "A Tutorial Introduction to the Lambda Calculus", sections on encodings.
- [Build a Lambda Calculus Reducer](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LambdaCalculusReducer): the Part IV derivation one step at a time, and the reducer that checks your hand work.

## Going Further (at home)

Everything below is self-paced, and the runnable cells are kept whole so you can run them where they sit.

- [Coroutines and Generators: Pausable Computation](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/CoroutinesAndGenerators)
- [Error Handling: From Return Codes to Algebraic Effects](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ErrorHandling)

---

# Extension: Pairs and the Predecessor

`PRED` is what `SUB` and the factorial's base case need. Encode a pair as a function that takes a selector, and build `PRED` from numeric pairs.


<!-- church-py: fst-snd -->
```python
# FST (PAIR u v) ->> u and SND (PAIR u v) ->> v
PAIR = lambda x: lambda y: lambda s: s(x)(y)
FST  = lambda p: p(TRUE)
SND  = lambda p: p(FALSE)
assert FST(PAIR("u")("v")) == "u"
assert SND(PAIR("u")("v")) == "v"
```
<!-- church-py: pred-one -->
```python
# PRED ONE ->> ZERO
SHIFT = lambda p: PAIR(SUCC(FST(p)))(FST(p))
PRED  = lambda n: SND(n(SHIFT)(PAIR(ZERO)(ZERO)))
assert to_int(PRED(ONE)) == 0
```
<!-- church-py: pred-two -->
```python
# PRED TWO ->> ONE, and PRED ZERO stays at ZERO
assert to_int(PRED(TWO)) == 1
assert to_int(PRED(ZERO)) == 0
```
<!-- church-py: sub -->
```python
# SUB TWO ONE ->> ONE, and SUB stops at ZERO instead of going negative
SUB = lambda m: lambda n: n(PRED)(m)
assert to_int(SUB(TWO)(ONE)) == 1
assert to_int(SUB(ONE)(TWO)) == 0
```
<!-- church-py: fixed-point-equation -->
```python
# Y g = g (Y g).  Python cannot evaluate Y g, so check the same equation for Z:
# Z G n and G (Z G) n give the same numeral.
assert to_int(Z(G)(TWO)) == to_int(G(Z(G))(TWO)) == 2
```
<!-- church-py: y-k-a -->
```python
# Y (K a) ->> a in normal order.  In Python Y (K a) loops forever, and Z (K a) gives a.
try:
    Y(K("a"))
    y_returned = True
except RecursionError:
    y_returned = False
assert y_returned is False
assert Z(K("a")) == "a"
```
<!-- church-py: fact -->
```python
# FACT ZERO ->> ONE, FACT ONE ->> ONE and FACT TWO ->> TWO, with Z in place of Y
FACT = Z(G)
assert to_int(FACT(ZERO)) == 1
assert to_int(FACT(ONE)) == 1
assert to_int(FACT(TWO)) == 2
assert to_int(FACT(THREE)) == 6
```
<!-- church-py: z-g -->
```python
# Z g ->> g (λv. V V v).  With g = λr. r, Z g returns that λv wrapper, and Y g loops.
wrapper = Z(lambda r: r)
assert callable(wrapper)
try:
    Y(lambda r: r)
    y_returned = True
except RecursionError:
    y_returned = False
assert y_returned is False
```
<!-- run: id=cs374-liascript-lambdacalculus2-8 viz=env -->
```python
# Church pairs: PAIR a b f = f a b
# FST p = p K  (select first)
# SND p = p KI (select second)

TRUE  = lambda x: lambda y: x   # K
FALSE = lambda x: lambda y: y   # KI

# Decode helpers
def church_to_int(n):
    return n(lambda k: k + 1)(0)

ZERO  = lambda f: lambda x: x
SUCC  = lambda n: lambda f: lambda x: f(n(f)(x))

PAIR = lambda a: lambda b: lambda f: f(a)(b)
FST  = lambda p: p(TRUE)
SND  = lambda p: p(FALSE)

print("=== Church Pairs ===")
p = PAIR("hello")("world")
print(f"FST (PAIR 'hello' 'world') = {FST(p)!r}")
print(f"SND (PAIR 'hello' 'world') = {SND(p)!r}")

# Numeric pairs for predecessor: PAIR n (n-1)
# Increment a pair: (n,m) -> (SUCC n, n)  i.e., shift right
shift = lambda p: PAIR(SUCC(FST(p)))(FST(p))

# PRED n: start from (0,0), apply shift n times, take SND
ZERO_PAIR = PAIR(ZERO)(ZERO)
PRED = lambda n: SND(n(shift)(ZERO_PAIR))

# Build some numerals
ONE = SUCC(ZERO); TWO = SUCC(ONE); THREE = SUCC(TWO); FOUR = SUCC(THREE)

print("\n=== Predecessor ===")
print(f"PRED(0) = {church_to_int(PRED(ZERO))}")   # 0 (special case)
print(f"PRED(1) = {church_to_int(PRED(ONE))}")    # 0
print(f"PRED(2) = {church_to_int(PRED(TWO))}")    # 1
print(f"PRED(4) = {church_to_int(PRED(FOUR))}")   # 3

# Subtraction from predecessor:
MINUS = lambda m: lambda n: n(PRED)(m)
print(f"\n4 - 2 = {church_to_int(MINUS(FOUR)(TWO))}")   # 2
print(f"3 - 4 = {church_to_int(MINUS(THREE)(FOUR))}")   # 0 (floored)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-8) <!-- code-viz link -->
<!-- run: id=cs374-liascript-lambdacalculus2-9 viz=env -->
```python
# Y and Z in Python.  Python is call-by-value, exactly like Scheme, so this
# cell is a fair test of the claim section 12 makes about Y.
import sys

# The classical Y, transcribed straight off the lambda term.
Y = lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))

# Z: the same term with each self-application wrapped in one more lambda.
Z = lambda f: (lambda x: f(lambda v: (x(x))(v)))(lambda x: f(lambda v: (x(x))(v)))

# The generator from Step 3.  Notice what is NOT in it: fact_gen never
# mentions its own name.  It takes the rest of the recursion as a parameter.
fact_gen = lambda self: lambda n: 1 if n == 0 else n * self(n - 1)

factorial = Z(fact_gen)
print("Z: factorial(0) =", factorial(0))
print("Z: factorial(5) =", factorial(5))

# The same machinery with two recursive calls instead of one.
fib_gen = lambda self: lambda n: n if n < 2 else self(n - 1) + self(n - 2)
print("Z: fib(10)      =", Z(fib_gen)(10))

# Now watch Y fail, for exactly the reason section 12 gives.  Note where it
# fails: building Y(fact_gen) is already enough.  We never get to call it.
sys.setrecursionlimit(300)
try:
    Y(fact_gen)
    print("Y: built a function (this does not happen in a strict language)")
except RecursionError:
    print("Y: RecursionError before f ran even once")
sys.setrecursionlimit(1000)

# Expected output:
# Z: factorial(0) = 1
# Z: factorial(5) = 120
# Z: fib(10)      = 55
# Y: RecursionError before f ran even once
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-9) <!-- code-viz link -->
<!-- run: id=cs374-liascript-lambdacalculus2-10 viz=env -->
```scheme
; The Z combinator, transcribed from the term in section 12.
(define Z
  (lambda (f)
    ((lambda (x) (f (lambda (v) ((x x) v))))
     (lambda (x) (f (lambda (v) ((x x) v)))))))

; fact-generator is not recursive.  It takes "self" as a parameter and calls
; (self n) wherever a recursive call belongs.  It never names itself.
(define fact-generator
  (lambda (self)
    (lambda (n)
      (if (= n 0)
          1
          (* n (self (- n 1)))))))

(define factorial (Z fact-generator))

(factorial 5)                ; 120
(factorial 0)                ; 1
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-10) <!-- code-viz link -->

---

# Part V: The Same Ideas, Running in Python and JavaScript

The whole program, executable, so you can see the calculus become code.


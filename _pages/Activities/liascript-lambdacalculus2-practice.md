<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Lambda Calculus II: Derivations, Exactly

This deck goes with the in-class [Lambda Calculus II](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2.md) slides.  Work through it after class, at your own pace: the code-reading notes and every worked reduction from Church numerals through NOT, EQUALS, IF, MULT, POW and FACT, one redex per line.  The in-class slides stop at Model 4; this deck finishes them.

## Finishing the Lambda Calculus: From Numerals to Factorial, Exactly

We stopped partway through Church numerals; after the meeting, finish this deck alone, one beta step at a time (firing redex marked ⟦ ⟧).

| # | Result | Where it is in this deck |
|---|--------|--------------------------|
| 1 | `ZERO` through `THREE`, and `SUCC ONE = TWO`, `SUCC TWO = THREE` | Part III, section 3 |
| 2 | `PLUS ONE TWO = THREE` | Today's worked derivations, below the line |
| 3 | `ISZERO ZERO = TRUE`, `ISZERO ONE = FALSE`, `ISZERO TWO = FALSE` | Today's worked derivations, below the line |
| 4 | `MULT TWO THREE = SIX` | Today's worked derivations, below the line |
| 5 | `PRED ONE = ZERO`, `PRED TWO = ONE`, and `SUB TWO ONE = ONE` | Extension: Pairs and the Predecessor |
| 6 | `Y g = g (Y g)`, and why `Y` loops under call-by-value while `Z` does not | Extension: Y from the Equation, sections 11 and 12 |
| 7 | `FACT ZERO = ONE`, `FACT ONE = ONE`, `FACT TWO = TWO` | Extension: Y from the Equation, Worked: Recursion That Stops |

How to read the derivations:

- `=` unfolds or folds a name; `->β` is one beta step, substitution on the right.
- "thrown away": unused parameter, so the argument disappears unreduced.
- `->>`: cites a result proved fully in another block.

---

### Reading the Code

- Every step prints `120`: steps 2–4 are pure refactoring; three-token step 1 holds all difficulty.
- `step1` and `step1c` differ only in currying: Python allows the comma, but the calculus has none, so compare `(self self) (PRED n)` against the math.
- `fact_gen` is worth memorizing: takes `rec`, calls `rec(n - 1)` where a recursive call belongs, not recursive itself.  Any recursive function bends into this shape.
- `Z(fib_gen)` and `Z(sum_gen)` show step 4 done: `Z` holds no factorial.

### Today's worked derivations

**Why these shapes.**  Parameters are the arguments a combinator receives; its body says what to do with them.  `K` takes two so `K a` still waits for one more.  `C` swaps a function and two arguments, each used as many times as it appears.

**S** gives the same $x$ to both $f$ and $g$, then applies the first result to the second.  **S** and **K** are *complete*: every closed term rewrites using only those two.  The other birds are conveniences (even **I**, CTQ 1.4).  You use the Cardinal today: flipping makes TRUE FALSE.

Only `S` uses a parameter twice: `(f x) (g x)`.

In Python, `K(I)` returns a function. Does applying it to `a` give back the very same `I`? Check that before supplying `b`.

```python
I = lambda x: x
K = lambda x: lambda y: x
KI = K(I)
a, b = "a", "b"

print("K(I)(a) is I:", KI(a) is I)
print("KI a b:", KI(a)(b))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
K(I)(a) is I: True
KI a b: b
```

**What happens when `q` is never needed?** Let `Ω` be the term from Part I that reduces to itself. In normal order, `AND FALSE` and `OR TRUE` both discard it. Follow which candidate each selector keeps:

```text
    AND FALSE Ω
=   ⟦(λp.λq.p q p) FALSE⟧ Ω   unfold AND
->β ⟦(λq.FALSE q FALSE) Ω⟧    p := FALSE
->β FALSE Ω FALSE              q := Ω
=   ⟦(λa.λb.b) Ω⟧ FALSE       unfold the first FALSE
->β ⟦(λb.b) FALSE⟧            a := Ω, thrown away
->β FALSE                      b := FALSE
```

```text
    OR TRUE Ω
=   ⟦(λp.λq.p p q) TRUE⟧ Ω   unfold OR
->β ⟦(λq.TRUE TRUE q) Ω⟧     p := TRUE
->β TRUE TRUE Ω               q := Ω
=   ⟦(λa.λb.a) TRUE⟧ Ω       unfold the first TRUE
->β ⟦(λb.TRUE) Ω⟧            a := TRUE
->β TRUE                      b := Ω, thrown away
```

**Why these shapes.**  A boolean chooses one of two.  The unused parameter is no mistake: both take the same two candidates; the discarded one stays out.

Every operator: write the first boolean's two candidates, then hand them over.

- **NOT** = $\lambda b.\, b\ \textbf{FALSE}\ \textbf{TRUE}$.  TRUE keeps FALSE, FALSE keeps TRUE.  No `λx.λy`; the answer exists.
- **AND** = $\lambda p. \lambda q.\, p\ q\ p$.  Let `p` choose: TRUE gives `q`; FALSE gives FALSE, and `p` already is FALSE, so hand back `p`.
- **OR** = $\lambda p. \lambda q.\, p\ p\ q$.  Mirrored: TRUE keeps `p`, FALSE keeps `q`.

**Run the discard cases in Python.** In place of an infinite computation, `omega` raises as soon as it is called. In `AND(FALSE)(omega())` and `OR(TRUE)(omega())`, Python calls `omega()` before the second application can select a result. In the lazy versions, pass `omega` without calling it. The selectors choose between two thunks (zero-argument functions), and only the chosen thunk runs.

```python
TRUE = lambda x: lambda y: x
FALSE = lambda x: lambda y: y
AND = lambda p: lambda q: p(q)(p)
OR = lambda p: lambda q: p(p)(q)
AND_LAZY = lambda p: lambda q: p(q)(lambda: p)()
OR_LAZY = lambda p: lambda q: p(lambda: p)(q)()

class OmegaCalled(Exception):
    pass

def omega():
    raise OmegaCalled

def show_bool(b):
    return b("TRUE")("FALSE")

for label, strict, lazy, p in (
    ("AND FALSE", AND, AND_LAZY, FALSE),
    ("OR TRUE", OR, OR_LAZY, TRUE),
):
    try:
        strict(p)(omega())
    except OmegaCalled:
        print(label + " strict: omega called")
    print(label + " lazy:", show_bool(lazy(p)(omega)))

# When the first operand cannot settle the result, the second thunk runs.
print("AND TRUE lazy:", show_bool(AND_LAZY(TRUE)(lambda: FALSE)))
print("OR FALSE lazy:", show_bool(OR_LAZY(FALSE)(lambda: TRUE)))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
AND FALSE strict: omega called
AND FALSE lazy: FALSE
OR TRUE strict: omega called
OR TRUE lazy: TRUE
AND TRUE lazy: FALSE
OR FALSE lazy: TRUE
```

**In Python:**

<!-- church-py: discard-omega -->
```python
# AND FALSE Ω ->> FALSE and OR TRUE Ω ->> TRUE, with Ω passed as a thunk
OMEGA = lambda: (lambda w: w(w))(lambda w: w(w))   # calling it recurses until Python stops it
AND_LAZY = lambda p: lambda q: p(q)(lambda: p)()
OR_LAZY  = lambda p: lambda q: p(lambda: p)(q)()
assert to_bool(AND_LAZY(FALSE)(OMEGA)) is False
assert to_bool(OR_LAZY(TRUE)(OMEGA)) is True
```

**Decode helper, "peek inside" a Church boolean:**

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-1) <!-- code-viz link -->

The helper hands a Church boolean Python's built-in `True` and `False` as its two arguments.  TRUE selects its first argument, so it returns `True`; FALSE returns `False`.  This is your window into the encoding.

**How to think about XOR.**  XOR is true when exactly one input is true.  You write it yourself in the Lambda Calculus lab, and you can reason it out the same way as the others:

| `p` | `q` | XOR |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

A Church boolean picks between two things, so let `p` do the picking.  In the rows where `p` is 1, the answer is the opposite of `q`.  In the rows where `p` is 0, the answer is `q`.  Those are the two things to hand to `p`.

Write the answer for the rows where `p` is 1, which is the opposite of `q`, as the first candidate, and the answer for the rows where `p` is 0, which is `q`, as the second:

```text
XOR = λp.λq. p (NOT q) q
```

Here `p` is the chooser again, and `NOT q` and `q` are the two candidates in the order the table gives them.  Like AND and OR, it has parameters `p` and `q` only, because the result is one of the booleans we already have.

```python
TRUE = lambda x: lambda y: x
FALSE = lambda x: lambda y: y
NOT = lambda b: b(FALSE)(TRUE)
XOR = lambda p: lambda q: p(NOT(q))(q)
show = lambda b: b(1)(0)
for p in (FALSE, TRUE):
    for q in (FALSE, TRUE):
        print(show(p), show(q), show(XOR(p)(q)))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
0 0 0
0 1 1
1 0 1
1 1 0
```

### Worked: NOT, Then EQUALS from Its Truth Table

A Church boolean chooses between two things: TRUE picks the first and FALSE picks the second.  So building a logic operator comes down to deciding what the boolean should choose between.

NOT should turn TRUE into FALSE, so hand `x` the two answers in swapped order: `NOT = λx. x FALSE TRUE`.

```text
NOT TRUE  = TRUE FALSE TRUE              substitute TRUE for x
          = (λa.λb. a) FALSE TRUE
          = FALSE                        TRUE picks the first item

NOT FALSE = FALSE FALSE TRUE             substitute FALSE for x
          = (λa.λb. b) FALSE TRUE
          = TRUE                         FALSE picks the second item
```

EQUALS is true exactly when its two inputs match.  Read the truth table, with 1 for TRUE:

| `p` | `q` | XOR | EQUALS |
|---|---|---|---|
| 0 | 0 | 0 | 1 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

The EQUALS column is the opposite of the XOR column, which gives one definition.  Reading the rows where EQUALS is 0 gives another: EQUALS fails only when `p` is true and `q` is false, or when `p` is false and `q` is true.  Rule out both cases, and you have a second.

```text
EQUALS = λp.λq. NOT (XOR p q)
EQUALS = λp.λq. AND (OR p (NOT q)) (OR (NOT p) q)
```

Selection gives a third that is shorter than both: if `p` is true, the answer is `q`; otherwise, it is `NOT q`.

```text
EQUALS = λp.λq. p q (NOT q)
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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-3) <!-- code-viz link -->

**In Python:**

<!-- church-py: not-and-equals -->
```python
# NOT TRUE = FALSE, NOT FALSE = TRUE, and both EQUALS definitions give the truth table
EQ_SELECT   = lambda p: lambda q: p(q)(NOT(q))
EQ_RULE_OUT = lambda p: lambda q: AND(OR(p)(NOT(q)))(OR(NOT(p))(q))
assert (to_bool(NOT(TRUE)), to_bool(NOT(FALSE))) == (False, True)
assert [to_bool(EQ_SELECT(p)(q)) for p in (FALSE, TRUE) for q in (FALSE, TRUE)] == [True, False, False, True]
assert [to_bool(EQ_RULE_OUT(p)(q)) for p in (FALSE, TRUE) for q in (FALSE, TRUE)] == [True, False, False, True]
```

These definitions follow Kate Morley's [Boolean logic in the lambda calculus](https://web.archive.org/web/20210302223731/https://code.iamkate.com/lambda-calculus/boolean-logic/).

### Worked: IF and NOT, One Redex per Line

How to read these.  `=` means the same term written differently (a name such as `TRUE` unfolded into its definition); `=α` means the same term with a bound name renamed; `->β` is exactly one beta step, and the redex it fires is marked ⟦ ⟧ on the line above it.  The substitution is written on the right, and "thrown away" means the parameter does not occur in the body, so the argument disappears without being reduced.  Every block was checked by a reducer, and the site checks re-check them on every push.  These blocks write TRUE as `λa.λb.a` and FALSE as `λa.λb.b`; they are the same terms as `λx.λy.x` and `λx.λy.y` above, and `IF = λb.λt.λe. b t e`.

**Why `IF = λb.λt.λe. b t e` has three parameters.**  `b` is the chooser, and `t` and `e` are the two candidates, named for their roles as the "then" and the "else" branch.  The body only passes the candidates to the chooser, so `IF` adds no behavior of its own.  `IF b t e` and `b t e` are the same computation, and `IF` exists to make a program read like an `if` statement.

`IF` does nothing but hand the two branches to the boolean:

```text
    IF TRUE u v
=   ⟦(λb.λt.λe.b t e) TRUE⟧ u v   unfold IF
->β ⟦(λt.λe.TRUE t e) u⟧ v        b := TRUE
->β ⟦(λe.TRUE u e) v⟧             t := u
->β TRUE u v                      e := v
=   ⟦(λa.λb.a) u⟧ v               unfold TRUE
->β ⟦(λb.u) v⟧                    a := u
->β u                             b := v, thrown away
```

```text
    IF FALSE u v
=   ⟦(λb.λt.λe.b t e) FALSE⟧ u v   unfold IF
->β ⟦(λt.λe.FALSE t e) u⟧ v        b := FALSE
->β ⟦(λe.FALSE u e) v⟧             t := u
->β FALSE u v                      e := v
=   ⟦(λa.λb.b) u⟧ v                unfold FALSE
->β ⟦(λb.b) v⟧                     a := u, thrown away
->β v                              b := v
```

**In Python:**

<!-- church-py: if -->
```python
# IF TRUE u v ->> u and IF FALSE u v ->> v
IF = lambda b: lambda t: lambda e: b(t)(e)
assert IF(TRUE)("u")("v") == "u"
assert IF(FALSE)("u")("v") == "v"
```

`NOT FALSE`, every step.  Substituting `FALSE` for `b` in `b FALSE TRUE` gives `FALSE FALSE TRUE`, and the leftmost `FALSE` picks its second argument:

```text
    NOT FALSE
=   ⟦(λb.b FALSE TRUE) FALSE⟧   unfold NOT
->β FALSE FALSE TRUE            b := FALSE
=   ⟦(λa.λb.b) FALSE⟧ TRUE      unfold FALSE
->β ⟦(λb.b) TRUE⟧               a := FALSE, thrown away
->β TRUE                        b := TRUE
```

**In Python:**

<!-- church-py: not-false -->
```python
# NOT FALSE ->> TRUE
assert to_bool(NOT(FALSE)) is True
```

**The branch that must not run.**  Here the else branch is `Ω`, which never stops.  In normal order the call is made first, `TRUE` throws `Ω` away, and `Ω` never takes a step:

```text
    IF TRUE a Ω
=   ⟦(λb.λt.λe.b t e) TRUE⟧ a Ω   unfold IF
->β ⟦(λt.λe.TRUE t e) a⟧ Ω        b := TRUE
->β ⟦(λe.TRUE a e) Ω⟧             t := a
->β TRUE a Ω                      e := Ω
=   ⟦(λc.λb.c) a⟧ Ω               unfold TRUE (bound names written c)
->β ⟦(λb.a) Ω⟧                    c := a
->β a                             b := Ω, thrown away
```

Python evaluates every argument before it makes a call, so each branch goes in as a thunk (`lambda: ...`) and `IF` calls only the branch it selects.

**In Python:**

<!-- church-py: if-omega -->
```python
# IF TRUE a Ω ->> a, with both branches passed as thunks
assert IF(TRUE)(lambda: "a")(OMEGA)() == "a"
```

Scheme and Python evaluate every argument before the call, so a Church `TRUE` in Scheme runs both branches.  That is why `if` in Scheme is a special form and not a function (CTQ 4.2 of *Calculator with Variables*).  The two `display` calls in the first line may print in either order, since Scheme leaves the order of argument evaluation unspecified:

```scheme
(define TRUE (lambda (a) (lambda (b) a)))
(display ((TRUE (begin (display "then ") 1)) (begin (display "else ") 2)))   ; then else 1
(display (if #t (begin (display "then ") 1) (begin (display "else ") 2)))    ; then 1
```

The same encodings in Scheme, one argument per call as in the calculus:

```scheme
(define TRUE  (lambda (a) (lambda (b) a)))
(define FALSE (lambda (a) (lambda (b) b)))
(define NOT   (lambda (b) ((b FALSE) TRUE)))
(define AND   (lambda (p) (lambda (q) ((p q) p))))
(define OR    (lambda (p) (lambda (q) ((p p) q))))
(define (show-bool b) ((b 'TRUE) 'FALSE))

(display (show-bool ((AND TRUE) FALSE))) (newline)   ; FALSE
(display (show-bool ((OR FALSE) TRUE)))  (newline)   ; TRUE
(display (show-bool (NOT TRUE)))         (newline)   ; FALSE

(define ZERO (lambda (f) (lambda (x) x)))
(define SUCC (lambda (n) (lambda (f) (lambda (x) (f ((n f) x))))))
(define PLUS (lambda (m) (lambda (n) (lambda (f) (lambda (x) ((m f) ((n f) x)))))))
(define ONE (SUCC ZERO))
(define TWO (SUCC ONE))
(define (to-int n) ((n (lambda (k) (+ k 1))) 0))

(display (to-int (SUCC ONE)))       (newline)   ; 2
(display (to-int ((PLUS ONE) TWO))) (newline)   ; 3
```

```python
f = lambda s: "f(" + s + ")"       # a stand-in for f that shows each call
ZERO = lambda f: lambda x: x
ONE = lambda f: lambda x: f(x)
TWO = lambda f: lambda x: f(f(x))
THREE = lambda f: lambda x: f(f(f(x)))
for name, n in (("ZERO", ZERO), ("ONE", ONE), ("TWO", TWO), ("THREE", THREE)):
    print(name, "f x =", n(f)("x"), "  | n(f) is a function:", callable(n(f)))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
ZERO f x = x   | n(f) is a function: True
ONE f x = f(x)   | n(f) is a function: True
TWO f x = f(f(x))   | n(f) is a function: True
THREE f x = f(f(f(x)))   | n(f) is a function: True
```

**Predict:** what is `ZERO(f)`, and what does it return when you give it `"x"`?

    [[?]] Hint: `ZERO(f)` is the function `λx. x`, which is the identity.  Giving it `"x"` returns `"x"` unchanged, because `f` was thrown away.

```python
f = lambda s: "f(" + s + ")"
THREE = lambda f: lambda x: f(f(f(x)))
SUCC = lambda n: lambda f: lambda x: f(n(f)(x))
old_chain = THREE(f)("x")           # n f x
print("n f x       =", old_chain)
print("f (n f x)   =", f(old_chain))
print("SUCC THREE  =", SUCC(THREE)(f)("x"))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
n f x       = f(f(f(x)))
f (n f x)   = f(f(f(f(x))))
SUCC THREE  = f(f(f(f(x))))
```

Three questions.  *Why `f` and `x`?*  The answer is a numeral: `λf.λx. ...`.  *Why does `n` get both?*  It idles until given both, reusing the same links.  *Why is the new `f` outside?*  $f^{n+1}(x) = f\,(f^{n}(x))$: one more than `n f x` (inside works too).

**SUCC THREE reduces to FOUR.**  The bound names `g` and `y` of the unfolded `THREE` differ from `SUCC`'s own `f` and `x`, so nothing is captured:

```text
    SUCC THREE
=   ⟦(λn.λf.λx.f (n f x)) THREE⟧             unfold SUCC
->β λf.λx.f (THREE f x)                       n := THREE
=   λf.λx.f (⟦(λg.λy.g (g (g y))) f⟧ x)     unfold THREE with bound names g and y
->β λf.λx.f ⟦(λy.f (f (f y))) x⟧              g := f
->β λf.λx.f (f (f (f x)))                     y := x
=   FOUR                                      fold FOUR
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

```python
f = lambda s: "f(" + s + ")"
TWO = lambda f: lambda x: f(f(x))
THREE = lambda f: lambda x: f(f(f(x)))
inner = THREE(f)("x")                  # n f x
print("n f x       =", inner)
print("m f (n f x) =", TWO(f)(inner))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
n f x       = f(f(f(x)))
m f (n f x) = f(f(f(f(f(x)))))
```

**Another order for the same sum.** `PLUS` and `ADD` name the same term. Start from the same `λf.λx.TWO f (THREE f x)`, but reduce `THREE f x` first. Then `TWO f` wraps two more applications around that result. This is a different choice of redex in a full beta reduction, not a second rule for addition.

```text
    PLUS TWO THREE
=   ⟦(λm.λn.λf.λx.m f (n f x)) TWO⟧ THREE    unfold PLUS
->β ⟦(λn.λf.λx.TWO f (n f x)) THREE⟧         m := TWO
->β λf.λx.TWO f (THREE f x)                     n := THREE
=   λf.λx.TWO f (⟦(λg.λy.g (g (g y))) f⟧ x)   unfold THREE
->β λf.λx.TWO f ⟦(λy.f (f (f y))) x⟧          g := f
->β λf.λx.TWO f (f (f (f x)))                   y := x
=   λf.λx.⟦(λg.λy.g (g y)) f⟧ (f (f (f x)))   unfold TWO
->β λf.λx.⟦(λy.f (f y)) (f (f (f x)))⟧        g := f
->β λf.λx.f (f (f (f (f x))))                   y := (f (f (f x)))
```

**In Python:**

<!-- church-py: add-two-three -->
```python
# ADD TWO THREE and PLUS TWO THREE ->> λf.λx.f (f (f (f (f x)))), which is FIVE
assert to_int(ADD(TWO)(THREE)) == 5
assert PLUS(TWO)(THREE)(g)("x") == "g(g(g(g(g(x)))))"
```

**Smaller drill: `PLUS ONE TWO`.** Before looking at the last line, predict how many `f` applications come from each operand.

```text
    PLUS ONE TWO
=   ⟦(λm.λn.λf.λx.m f (n f x)) ONE⟧ TWO   unfold PLUS
->β ⟦(λn.λf.λx.ONE f (n f x)) TWO⟧        m := ONE
->β λf.λx.ONE f (TWO f x)                   n := TWO
=   λf.λx.⟦(λg.λy.g y) f⟧ (TWO f x)       unfold ONE
->β λf.λx.⟦(λy.f y) (TWO f x)⟧            g := f
->β λf.λx.f (TWO f x)                       y := (TWO f x)
=   λf.λx.f (⟦(λg.λy.g (g y)) f⟧ x)       unfold TWO
->β λf.λx.f ⟦(λy.f (f y)) x⟧               g := f
->β λf.λx.f (f (f x))                       y := x
=   THREE                                    fold THREE
```

**In Python:**

<!-- church-py: plus-one-two -->
```python
# PLUS ONE TWO ->> THREE
assert to_int(PLUS(ONE)(TWO)) == 3
```

**A second way to add: repeat SUCC.**  `ADD_ALT` is $\lambda m.\lambda n.\, m\ \textbf{SUCC}\ n$.  The numeral `n` is the starting value, and `m` repeats `SUCC` on it $m$ times, so we add one $m$ times.

*The shape we need:* a numeral again, but this time we do not have to build one by hand.  Build it from the pieces that already return numerals:

```text
SUCC                 a function that takes a numeral and returns the next one
m SUCC               m is a repeater: this is SUCC applied m times, a function that adds m
m SUCC n             start the repetition at n
λn. m SUCC n         n is the second numeral
λm.λn. m SUCC n      m is the first numeral
```

*Why are there no `f` and `x`?*  `n` is already a numeral, and `SUCC` returns numerals, so `m SUCC n` is a numeral without any further work.  The `f` and `x` live inside `n` and inside `SUCC`.  Compare `ADD`, which builds the new numeral itself and so has to name `f` and `x`.  *Why does `n` start the repetition?*  `m` repeats a function on a starting value, and the numeral we want to grow is `n`, so it plays the part that `x` played in a numeral: it is the value the repeats are applied to.  `m` supplies the repeater and `SUCC` is what gets repeated, in the same way that `f` is repeated inside a numeral.

The trace picks the same redexes as `ADD TWO THREE` above:

```text
    ⟦(λm.λn.m SUCC n) TWO⟧ THREE
->β ⟦(λn.TWO SUCC n) THREE⟧                                    m := TWO
->β TWO SUCC THREE                                              n := THREE
=   ⟦(λg.λy.g (g y)) SUCC⟧ THREE                                unfold TWO with bound names g and y
->β ⟦(λy.SUCC (SUCC y)) THREE⟧                                 g := SUCC
->β SUCC (SUCC THREE)                                           y := THREE
=   ⟦(λn.λf.λx.f (n f x)) (SUCC THREE)⟧                         unfold the outer SUCC
->β λf.λx.f (SUCC THREE f x)                                    n := (SUCC THREE)
=   λf.λx.f (⟦(λn.λg.λy.g (n g y)) THREE⟧ f x)                  unfold the inner SUCC with bound names g and y
->β λf.λx.f (⟦(λg.λy.g (THREE g y)) f⟧ x)                      n := THREE
->β λf.λx.f ⟦(λy.f (THREE f y)) x⟧                              g := f
->β λf.λx.f (f (THREE f x))                                     y := x
=   λf.λx.f (f (⟦(λg.λy.g (g (g y))) f⟧ x))                    unfold THREE with bound names g and y
->β λf.λx.f (f ⟦(λy.f (f (f y))) x⟧)                            g := f
->β λf.λx.f (f (f (f (f x))))                                   y := x
```

Five applications of `f`, so this is `FIVE`.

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

**Why `ISZERO = λn. n (λz. FALSE) TRUE` has no `f` and no `x`.**  *Idea:* a numeral applies its function once for each count, so `ZERO` is the only numeral that returns its starting value untouched.  We choose `f` and `x` ourselves so that the answer tells us whether `f` ran.

```text
n                         the numeral to test
n (λz. FALSE)             f := a function that answers FALSE whatever it is given
n (λz. FALSE) TRUE        x := TRUE, the answer if f never runs
λn. n (λz. FALSE) TRUE    n is the only input
```

`ISZERO` returns a boolean, not a numeral, so it does not need a numeral's `f` and `x` as parameters.  It uses them as arguments for `n` instead.  The `λz` is there because `f` must be a function the numeral can call, and `z` is the argument it receives, which we ignore, so `z` is absent from the body.  The answer is FALSE and not TRUE because if `f` runs at all, `n` is at least one.

`ISZERO` hands the numeral a function that always answers FALSE, and TRUE to start from.  Zero applications leave TRUE; one or more replace it:

```text
    ISZERO ZERO
=   ⟦(λn.n (λz.FALSE) TRUE) ZERO⟧   unfold ISZERO
->β ZERO (λz.FALSE) TRUE            n := ZERO
=   ⟦(λf.λx.x) (λz.FALSE)⟧ TRUE     unfold ZERO
->β ⟦(λx.x) TRUE⟧                   f := (λz.FALSE), thrown away
->β TRUE                            x := TRUE
```

```text
    ISZERO ONE
=   ⟦(λn.n (λz.FALSE) TRUE) ONE⟧    unfold ISZERO
->β ONE (λz.FALSE) TRUE             n := ONE
=   ⟦(λf.λx.f x) (λz.FALSE)⟧ TRUE   unfold ONE
->β ⟦(λx.(λz.FALSE) x) TRUE⟧        f := (λz.FALSE)
->β ⟦(λz.FALSE) TRUE⟧               x := TRUE
->β FALSE                           z := TRUE, thrown away
```

`ISZERO TWO`.  Normal order fires the outer `(λz.FALSE)` first, so the inner one is thrown away before it ever runs.  We will use this result again in `FACT TWO`:

```text
    ISZERO TWO
=   ⟦(λn.n (λz.FALSE) TRUE) TWO⟧                unfold ISZERO
->β TWO (λz.FALSE) TRUE                         n := TWO
=   ⟦(λf.λx.f (f x)) (λz.FALSE)⟧ TRUE           unfold TWO
->β ⟦(λx.(λz.FALSE) ((λz.FALSE) x)) TRUE⟧       f := (λz.FALSE)
->β ⟦(λz.FALSE) ((λz.FALSE) TRUE)⟧              x := TRUE
->β FALSE                                       z := ((λz.FALSE) TRUE), thrown away
```

**In Python:**

<!-- church-py: iszero -->
```python
# ISZERO ZERO ->> TRUE, ISZERO ONE ->> FALSE and ISZERO TWO ->> FALSE
ISZERO = lambda n: n(lambda z: FALSE)(TRUE)
assert to_bool(ISZERO(ZERO)) is True
assert to_bool(ISZERO(ONE)) is False
assert to_bool(ISZERO(TWO)) is False
```

**Why `MULT = λm.λn. m (PLUS n) ZERO` has no `f` and no `x`.**  *Idea:* multiplying is repeated adding: add `n` to zero, `m` times.  *The shape we need:* a numeral.  Build it from pieces that already take and return numerals:

```text
PLUS n                a function that adds n to any numeral it is given
m (PLUS n)            m repeats it: m is the repeater, PLUS n is the function being repeated
m (PLUS n) ZERO       the starting value is ZERO, so we have added n to nothing, m times
λn. m (PLUS n) ZERO   n is the second numeral
λm.λn. ...            m is the first numeral
```

There is no `f` or `x` because the result is built by `m`, whose own `f` and `x` we fill in: its `f` is `PLUS n` and its `x` is `ZERO`.  Those are numerals, and `PLUS` returns numerals, so the answer is a numeral without a hand-built `λf.λx`.  We start from `ZERO` because it is the number that adding does not change.  Starting from `ONE` would give $m \cdot n + 1$.

`MULT TWO THREE` with this section's `MULT = λm.λn. m (PLUS n) ZERO`: `TWO` applies `(PLUS THREE)` twice to `ZERO`, and each `PLUS THREE` puts three more f's on top.  Sixteen steps, ending at SIX:

```text
    MULT TWO THREE
=   ⟦(λm.λn.m (PLUS n) ZERO) TWO⟧ THREE                            unfold MULT
->β ⟦(λn.TWO (PLUS n) ZERO) THREE⟧                                 m := TWO
->β TWO (PLUS THREE) ZERO                                          n := THREE
=   ⟦(λf.λx.f (f x)) (PLUS THREE)⟧ ZERO                            unfold TWO
->β ⟦(λx.PLUS THREE (PLUS THREE x)) ZERO⟧                          f := (PLUS THREE)
->β PLUS THREE (PLUS THREE ZERO)                                   x := ZERO
=   ⟦(λm.λn.λf.λx.m f (n f x)) THREE⟧ (PLUS THREE ZERO)            unfold PLUS
->β ⟦(λn.λf.λx.THREE f (n f x)) (PLUS THREE ZERO)⟧                 m := THREE
->β λf.λx.THREE f (PLUS THREE ZERO f x)                            n := (PLUS THREE ZERO)
=   λf.λx.⟦(λg.λy.g (g (g y))) f⟧ (PLUS THREE ZERO f x)            unfold THREE (bound names written g, y)
->β λf.λx.⟦(λy.f (f (f y))) (PLUS THREE ZERO f x)⟧                 g := f
->β λf.λx.f (f (f (PLUS THREE ZERO f x)))                          y := (PLUS THREE ZERO f x)
=   λf.λx.f (f (f (⟦(λm.λn.λg.λy.m g (n g y)) THREE⟧ ZERO f x)))   unfold PLUS (bound names written g, y)
->β λf.λx.f (f (f (⟦(λn.λg.λy.THREE g (n g y)) ZERO⟧ f x)))        m := THREE
->β λf.λx.f (f (f (⟦(λg.λy.THREE g (ZERO g y)) f⟧ x)))             n := ZERO
->β λf.λx.f (f (f ⟦(λy.THREE f (ZERO f y)) x⟧))                    g := f
->β λf.λx.f (f (f (THREE f (ZERO f x))))                           y := x
=   λf.λx.f (f (f (⟦(λg.λy.g (g (g y))) f⟧ (ZERO f x))))           unfold THREE (bound names written g, y)
->β λf.λx.f (f (f ⟦(λy.f (f (f y))) (ZERO f x)⟧))                  g := f
->β λf.λx.f (f (f (f (f (f (ZERO f x))))))                         y := (ZERO f x)
=   λf.λx.f (f (f (f (f (f (⟦(λg.λy.y) f⟧ x))))))                  unfold ZERO (bound names written g, y)
->β λf.λx.f (f (f (f (f (f ⟦(λy.y) x⟧)))))                         g := f, thrown away
->β λf.λx.f (f (f (f (f (f x)))))                                  y := x
```

**In Python:**

<!-- church-py: mult-two-three -->
```python
# MULT TWO THREE ->> SIX, and MULT THREE TWO reaches the same numeral
assert to_int(MULT(TWO)(THREE)) == 6
assert to_int(MULT(THREE)(TWO)) == 6
```

**Try the operands in the other order.** Reduce `MULT THREE TWO` on your own, one redex per arrow. After unfolding `MULT` and taking its first two beta steps, you get `THREE (PLUS TWO) ZERO`. This time you apply “add two” three times, starting from zero. Can you account for all six applications of `f` in the normal form?

**A direct MULT: compose, do not add.**  Let `g = n f`.  Then `g x` is $f^{n}(x)$, and applying `g` `m` times gives $(f^{n})^{m}(x) = m\, g\, x = m\,(n\, f)\, x$.  So

$$
\textbf{MULT}_{\text{full}} = \lambda m.\lambda n.\lambda f.\lambda x.\, m\,(n\, f)\, x
\qquad
\textbf{MULT}_{\text{short}} = \lambda m.\lambda n.\lambda f.\, m\,(n\, f)
$$

The short form is the eta-reduction $\lambda x.\, M\, x \to_\eta M$ with $M = m\,(n\, f)$, which is allowed because `x` is not free in `M`.  The numeral `m` repeats whatever function it is given.  If you hand it `f`, it applies `f` `m` times, which is just $f^{m}$.  If you hand it `n f`, each repeat does `n` applications of `f`, so you get `m` groups of `n`.  That is why we pass `n f` and not `f`.  Two groups of three:

```text
MULT TWO THREE
group 1:  f -> f -> f
group 2:  f -> f -> f
joined:   f -> f -> f -> f -> f -> f -> x     six f's in all
```

**Building MULT one piece at a time.**  *Idea:* `m` groups of `n`.  *The shape we need:* a numeral that applies `f` exactly $m \cdot n$ times.  We start from what we have: `m` repeats whatever function it is given, `m` times.

```text
f                           one application of f
n f                         a block: n applications of f, still waiting for its starting value
m (n f)                     repeat that block m times: m groups of n, still waiting for its starting value
m (n f) x                   give it the starting value: m * n applications of f, ending at x
λx. m (n f) x               x is the starting value, so it becomes a parameter
λf.λx. m (n f) x            f is the thing being repeated
λn.λf.λx. m (n f) x         n is the second numeral
λm.λn.λf.λx. m (n f) x      m is the first numeral: MULT_FULL
```

*Why `n f` and not `f`?*  `m f` is `m` applications of `f`, which is only $f^{m}$.  `n f` is "do `f` `n` times", a block with its own length.  When `m` repeats that block, every repeat contributes `n` applications, so we get `m` groups of `n`.  *Why is there no `x` in `m (n f)`?*  Look at the third line.  `m (n f)` is already a function that is waiting for a starting value, which is exactly what `λx. m (n f) x` produces.  The `λx. ... x` wrapper takes `x` and passes it straight to `m (n f)`.  That is the eta-expanded form of `m (n f)`, and the two are equal by eta, as long as `x` does not occur in `m (n f)`, which it does not.  Drop the wrapper and you get `MULT_SHORT = λm.λn.λf. m (n f)`.  It still behaves as a numeral: it takes `f`, and the result still waits for an `x`.  Nothing changed except that the `x` is no longer written down.  *Why does the order of `m` and `n` not matter?*  `n (m f)` gives `n` groups of `m`, which is the same count, so `MULT` gives the same number either way even though the two terms are different.

```python
f = lambda s: "f(" + s + ")"
TWO = lambda f: lambda x: f(f(x))
THREE = lambda f: lambda x: f(f(f(x)))
block = THREE(f)                         # n f: three applications of f, waiting for x
print("n f applied to x   =", block("x"))
print("m (n f) applied to x =", TWO(block)("x"))
MULT_FULL = lambda m: lambda n: lambda f: lambda x: m(n(f))(x)
MULT_SHORT = lambda m: lambda n: lambda f: m(n(f))
print("short, no x written =", MULT_SHORT(TWO)(THREE)(f)("x"))
print("full, with x        =", MULT_FULL(TWO)(THREE)(f)("x"))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
n f applied to x   = f(f(f(x)))
m (n f) applied to x = f(f(f(f(f(f(x))))))
short, no x written = f(f(f(f(f(f(x))))))
full, with x        = f(f(f(f(f(f(x))))))
```

**Predict:** what is `MULT_SHORT(TWO)(THREE)(f)`, a number, a function, or a string of `f`s?

    [[?]] Hint: a function.  It is `TWO(THREE(f))`, a block of six `f`s that still waits for `x`.  Giving it `"x"` is what produces the string.

The trace below checks the same result one beta step at a time.

```text
    ⟦(λm.λn.λf.λx.m (n f) x) TWO⟧ THREE
->β ⟦(λn.λf.λx.TWO (n f) x) THREE⟧                       m := TWO
->β λf.λx.TWO (THREE f) x                                 n := THREE
=   λf.λx.⟦(λg.λy.g (g y)) (THREE f)⟧ x                  unfold TWO with bound names g and y
->β λf.λx.⟦(λy.THREE f (THREE f y)) x⟧                   g := (THREE f)
->β λf.λx.THREE f (THREE f x)                             y := x
=   λf.λx.⟦(λg.λy.g (g (g y))) f⟧ (THREE f x)            unfold the left THREE with bound names g and y
->β λf.λx.⟦(λy.f (f (f y))) (THREE f x)⟧                 g := f
->β λf.λx.f (f (f (THREE f x)))                           y := (THREE f x)
=   λf.λx.f (f (f (⟦(λg.λy.g (g (g y))) f⟧ x)))          unfold the right THREE with bound names g and y
->β λf.λx.f (f (f ⟦(λy.f (f (f y))) x⟧))                  g := f
->β λf.λx.f (f (f (f (f (f x)))))                         y := x
=   SIX                                                   fold SIX
```

Here is the same idea in running code.  `THREE(increment)` is a function that adds three, `g` applied twice adds six, and `TWO(g)` is `g` repeated twice:

```python
increment = lambda x: x + 1
THREE = lambda f: lambda x: f(f(f(x)))
TWO = lambda f: lambda x: f(f(x))
g = THREE(increment)
print(g(0))
print(g(g(0)))
print(TWO(g)(0))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
3
6
6
```

**CTQ 3.4a** (predict first).  What would `TWO(THREE)(increment)(0)` print: 6, 8, or 9?  Say what `TWO(THREE)` is as a function before you decide.

    [[?]] Hint: `TWO(THREE)` applies `THREE` twice, so it is `λy.THREE (THREE y)`, and it turns `increment` into three applications of three applications.  The count is 9, which is three squared, not 2 * 3 or 2 to the 3.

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

**Why `MULT_ALT = λm.λn. m (ADD n) ZERO` has neither `f` nor `x`.**  It is the same shape as `ADD_ALT`, one level up.  `ADD n` takes a numeral and returns a numeral, so `m` repeats it.  `ZERO` is the starting numeral.  The numeral shape comes from `ADD` and `ZERO`, not from parameters we write ourselves.  This is the same term as the `MULT` in section 3, with `ADD` as another name for `PLUS`.

**Exponentiation.** `POW = λm.λn.n m` takes the base `m` first, then the exponent `n`. The exponent repeats the base numeral as a function. For base `TWO`, `TWO g` turns any function `g` into one that applies `g` twice. Doing that twice gives four applications. In the trace, `y` is the function to repeat and `t` is its starting value:

```text
    POW TWO TWO
=   ⟦(λm.λn.n m) TWO⟧ TWO                     unfold POW
->β ⟦(λn.n TWO) TWO⟧                          m := TWO
->β TWO TWO                                    n := TWO
=   ⟦(λg.λy.g (g y)) TWO⟧                      unfold the first TWO (the exponent)
->β λy.TWO (TWO y)                             g := TWO
=   λy.⟦(λs.λt.s (s t)) (TWO y)⟧              unfold the outer TWO in the body
->β λy.λt.TWO y (TWO y t)                       s := (TWO y)
=   λy.λt.⟦(λg.λu.g (g u)) y⟧ (TWO y t)       unfold TWO on the left
->β λy.λt.⟦(λu.y (y u)) (TWO y t)⟧            g := y
->β λy.λt.y (y (TWO y t))                       u := (TWO y t)
=   λy.λt.y (y (⟦(λg.λu.g (g u)) y⟧ t))       unfold the last TWO
->β λy.λt.y (y ⟦(λu.y (y u)) t⟧)               g := y
->β λy.λt.y (y (y (y t)))                       u := t
=   FOUR                                        fold FOUR
```

With exponent zero, the function you supply is left unchanged. Applied to `f` and `x`, the result gives `f x`, the same behavior as `ONE`. The two terms have different beta normal forms; the eta rule in Step 5 relates them:

```text
    POW TWO ZERO
=   ⟦(λm.λn.n m) TWO⟧ ZERO   unfold POW
->β ⟦(λn.n TWO) ZERO⟧        m := TWO
->β ZERO TWO                  n := ZERO
=   ⟦(λf.λx.x) TWO⟧          unfold ZERO
->β λx.x                      f := TWO, thrown away
```

Run the same two inputs. To count applications, supply Python's increment function and start at `0`.

```python
ZERO = lambda f: lambda x: x
TWO = lambda f: lambda x: f(f(x))
POW = lambda m: lambda n: n(m)

def church_to_int(n):
    return n(lambda x: x + 1)(0)

print("POW TWO TWO:", church_to_int(POW(TWO)(TWO)))
print("POW TWO ZERO:", church_to_int(POW(TWO)(ZERO)))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
POW TWO TWO: 4
POW TWO ZERO: 1
```

**In Python:**

<!-- church-py: pow -->
```python
# POW TWO TWO ->> FOUR, and POW TWO ZERO ->> λx.x, which acts like ONE
POW = lambda m: lambda n: n(m)
assert to_int(POW(TWO)(TWO)) == 4
assert POW(TWO)(ZERO)("anything") == "anything"
assert to_int(POW(TWO)(ZERO)) == 1
```

**Exponentiation as a transformer.**  Think of a numeral `b` as a function transformer: `b f` turns a function into one that applies it `b` times.  Then `b f` has count $b$, `b (b f)` has count $b^{2}$ because each of the outer `b` repeats applies the inner $b$-fold function, and `b (b (b f))` has count $b^{3}$:

$$
b\, f = f^{b}
\qquad
b\,(b\, f) = f^{b^{2}}
\qquad
b\,(b\,(b\, f)) = f^{b^{3}}
$$

With an exponent numeral `e`, `e b` iterates the transformer `b` `e` times, so

$$
e\ b\ f = f^{b^{e}}
\qquad
e\ b\ f\ x = f^{b^{e}}(x)
$$

Abstract over the four names, then eta-reduce twice:

$$
\lambda b.\lambda e.\lambda f.\lambda x.\, e\, b\, f\, x
\ \to_\eta\ 
\lambda b.\lambda e.\lambda f.\, e\, b\, f
\ \to_\eta\ 
\lambda b.\lambda e.\, e\, b
$$

The first step is legal because `x` is not free in `e b f`.  The second is legal because `f` is not free in `e b`.  The argument order is still base first, exponent second.  In the term `e b`, though, it is the exponent that does the iterating, and the base is what gets iterated.

**Building POW one piece at a time.**  *Idea:* the exponent repeats the base numeral, treated as a function transformer.  *The shape we need:* a numeral that applies `f` $b^{e}$ times.  A numeral `b` is also a function from functions to functions: given `f`, it returns `b f`, which does `f` `b` times.  Repeat that transformer and the counts multiply:

```text
b f                      count b
b (b f)                  the outer b repeats the block (b f) b times: count b * b
e b                      the transformer b repeated e times: a function that takes f
e b f                    b applied e times to f: count b to the e
e b f x                  starting value supplied: b^e applications ending at x
λx. e b f x              x is the starting value
λf.λx. e b f x           f is the thing being repeated
λe.λf.λx. e b f x        e is the exponent
λb.λe.λf.λx. e b f x     b is the base
```

*Why are there no `f` and no `x` in the short form `λb.λe. e b`?*  The last line is the eta-expanded form.  `e b` is already a function waiting for `f`, and `e b f` is already a function waiting for `x`, so each `λ` wrapper only passes its argument along.  Dropping `x` and then `f` leaves `e b`.  *Why does `e` get `b` and not `f`?*  `e f` would repeat `f` `e` times and give $f^{e}$.  We want the base `b` inside, so that each repeat multiplies the count, and `e` repeats whatever it is handed.  Handing it `b` makes each repeat a multiplication by `b`.  *Why does the base come first in `λb.λe.`?*  Only so the term is read "base, then exponent".  Swapping the roles gives `λe.λb. b e`, the same function with its arguments in the other order.

Compare what each repeater is handed.  `ADD` hands its repeater `f`, `MULT` hands it `n f`, and `POW` hands it `b`.  Each is one level above the last: an application, a block of applications, and a transformer of blocks.

`POW TWO THREE` reduces to `THREE TWO`, which is $\lambda y.\,\textbf{TWO}\,(\textbf{TWO}\,(\textbf{TWO}\, y))$.  Reading the three `TWO`s from the inside out, the number of applications of `y` goes 1, then 2, then 4, then 8, and the last line is the full eight-fold numeral:

```text
    POW TWO THREE
=   ⟦(λb.λe.e b) TWO⟧ THREE                                   unfold POW, with the base named b and the exponent named e
->β ⟦(λe.e TWO) THREE⟧                                        b := TWO
->β THREE TWO                                                  e := THREE
=   ⟦(λg.λy.g (g (g y))) TWO⟧                                  unfold THREE with bound names g and y
->β λy.TWO (TWO (TWO y))                                       g := TWO
=   λy.TWO (TWO (⟦(λg.λu.g (g u)) y⟧))                         unfold the innermost TWO with bound names g and u
->β λy.TWO (TWO (λu.y (y u)))                                  g := y
=   λy.TWO (⟦(λh.λv.h (h v)) (λu.y (y u))⟧)                    unfold the middle TWO with bound names h and v
->β λy.TWO (λv.(λu.y (y u)) ((λu.y (y u)) v))                  h := (λu.y (y u))
=   λy.TWO (λv.(λu.y (y u)) (⟦(λu.y (y u)) v⟧))                the inner redex first
->β λy.TWO (λv.(λu.y (y u)) (y (y v)))                         u := v
=   λy.TWO (λv.⟦(λu.y (y u)) (y (y v))⟧)                       the outer redex next
->β λy.TWO (λv.y (y (y (y v))))                                           u := (y (y v))
=   λy.⟦(λk.λw.k (k w)) (λv.y (y (y (y v))))⟧                             unfold the outer TWO with bound names k and w
->β λy.λw.(λv.y (y (y (y v)))) ((λv.y (y (y (y v)))) w)                              k := (λv.y (y (y (y v))))
=   λy.λw.(λv.y (y (y (y v)))) (⟦(λv.y (y (y (y v)))) w⟧)                            the inner redex first
->β λy.λw.(λv.y (y (y (y v)))) (y (y (y (y w))))                    v := w
=   λy.λw.⟦(λv.y (y (y (y v)))) (y (y (y (y w))))⟧                  the outer redex next
->β λy.λw.y (y (y (y (y (y (y (y w)))))))                                                 v := (y (y (y (y w))))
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

**CTQ 3.5** (predict first).  `f0` is `increment`, and each `f` below doubles the count of the one before.  Before you read the asserts, what do `f1(0)`, `f2(0)`, and `f3(0)` print?  What function is `THREE(TWO)`, and which of `f1`, `f2`, or `f3` does `THREE(TWO)(increment)` equal?

    [[?]] Hint: `f1(0)` is 2, `f2(0)` is 4, and `f3(0)` is 8.  `THREE(TWO)` applies `TWO` three times to what it is given, so `THREE(TWO)(increment)` is `f3`, and its value at 0 is 8.

**A second way to exponentiate: repeat MULT.**  `POW_ALT` is $\lambda b.\lambda e.\, e\,(\textbf{MULT}\, b)\ \textbf{ONE}$.  Start at `ONE`, and multiply by `b` once for each application, `e` times.  The direct `POW` instead iterates the base as a transformer.

*Why `λb.λe. e (MULT b) ONE` has no `f` and no `x`.*  The shape is the same as `MULT_ALT`.  `MULT b` takes a numeral and returns a numeral, so `e` repeats it, and `ONE` is the starting numeral.  We start at `ONE` and not `ZERO` because multiplying by `b` leaves `ONE` alone, and multiplying `ZERO` by anything stays `ZERO`.  The numeral shape comes from `MULT` and `ONE`.

<!-- church-py: pow-alt -->
```python
# POW_ALT = λb.λe.e (MULT b) ONE: start at ONE and multiply by b, e times.
POW_ALT = lambda b: lambda e: e(MULT(b))(ONE)
assert to_int(POW_ALT(TWO)(THREE)) == to_int(POW(TWO)(THREE)) == 8
assert to_int(POW_ALT(THREE)(TWO)) == to_int(POW(THREE)(TWO)) == 9
assert to_int(POW_ALT(TWO)(ZERO)) == to_int(POW(TWO)(ZERO)) == 1
assert to_int(POW_ALT(ZERO)(ZERO)) == to_int(POW(ZERO)(ZERO)) == 1
```

**Exponent zero, and zero to the zero.**  `POW TWO ZERO` reduced to `λx.x` above.  The numeral `ONE` is `λf.λx.f x`, which eta-reduces to `λf.f`, and that is also the identity.  So `λx.x` and `ONE` agree on every input, which makes them beta-eta equivalent.  They are not beta-equivalent in the untyped calculus, because they are different beta normal forms.  The same reasoning gives `POW ZERO ZERO = ZERO ZERO = λx.x`, which decodes as 1.  So $0^{0} = 1$ is the convention this encoding follows, and it matches Python's `0 ** 0`.

<!-- church-py: pow-zero -->
```python
# POW TWO ZERO and POW ZERO ZERO reduce to λx.x, which acts like ONE (beta-eta equal, not beta-equal).
identity = lambda x: x
assert POW(TWO)(ZERO)(increment)(5) == ONE(increment)(5) == 6
assert POW(TWO)(ZERO)("anything") == identity("anything")
assert to_int(POW(ZERO)(ZERO)) == 1 and 0 ** 0 == 1
assert to_int(POW(ZERO)(THREE)) == 0
```

**Contrast two powers.**  `TWO^THREE` is 8 and `THREE^TWO` is 9, so `POW` is not commutative.  `POW TWO THREE` is `THREE TWO`: `THREE` repeats the transformer `TWO` three times.  `POW THREE TWO` is `TWO THREE`: `TWO` repeats the transformer `THREE` twice.

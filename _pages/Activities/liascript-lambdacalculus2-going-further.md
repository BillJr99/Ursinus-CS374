<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2-going-further.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Lambda Calculus II: Pairs, the Fixed-Point Combinators and JavaScript

This deck goes with the in-class [Lambda Calculus II](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2.md) slides and the [derivations deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2-practice.md).  Work through it after class, at your own pace: pairs and the predecessor, deriving Y and Z from the equation, strictness, and the same program running in Python and JavaScript.

## Going Further (at home)

The core lesson above stands on its own.  Two self-paced tutorials extend today's mechanism into runtime territory that feeds the team project:

- [Coroutines and Generators: Pausable Computation](https://www.billmongan.com/Ursinus-CS374/Tutorials/CoroutinesAndGenerators): how `yield` freezes a stack frame, how `async`/`await` desugars to a state machine, and how to add generator objects to your interpreter
- [Error Handling: From Return Codes to Algebraic Effects](https://www.billmongan.com/Ursinus-CS374/Tutorials/ErrorHandling): return codes, exceptions, Option/Maybe, Result/Either, and designing error propagation for your interpreter

---

# Extension: Pairs and the Predecessor

> Work through the `PRED` and `SUB` derivations here on your own, because the factorial in Part IV borrows `PRED` from this extension.

> **Intuition before pairs:** A pair stores two values.  The pair itself is a function that waits for a "selector": `lambda sel: sel(a)(b)`.  FST passes `lambda x: lambda y: x` (which is TRUE, or K) to get the first element; SND passes `lambda x: lambda y: y` (which is FALSE, or KI) to get the second.  You built the selectors when you built booleans, so pairs come for free.

## Model 8: Pairs and the Predecessor

**Church pairs: building linked data from functions:**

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-8) <!-- code-viz link -->

### Critical Thinking Questions

> **CTQ 8.1** The pair-based predecessor works by shifting: `(0,0) -> (1,0) -> (2,1) -> (3,2)`.  After applying shift $n$ times to $(0,0)$, what is the SND?  Why does `PRED(ZERO)` return ZERO rather than negative one?

> **CTQ 8.2** Subtraction `m - n` is defined as "apply PRED n times to m."  What is `3 - 5` under this definition?  This is called *monus* (truncated subtraction).  Is this a bug or a deliberate design choice?

> **CTQ 8.3** You now have booleans, conditionals, numerals, arithmetic, and pairs.  What other data structures (lists, trees) could you build from Church pairs?  Sketch the encoding for a two-element list [a, b].

### Why Pairs, SHIFT, PRED and SUB Have These Shapes

**PAIR.**  *Idea:* hold two values and give them to whoever asks.  A function can return only one thing, so `PAIR` cannot return both values.  Instead it returns a function that is waiting for a selector, and it applies the selector to both:

```text
a b                      two values to keep
s a b                    hand both to a selector s, and let s choose
λs. s a b                s is the selector, supplied later
λa.λb.λs. s a b          a and b are supplied now, and are remembered until s arrives
```

`a` and `b` appear only inside `λs`, so they stay stored until a selector is supplied.  `FST = λp. p TRUE` and `SND = λp. p FALSE` supply the selectors from Part II: `p` already contains `a` and `b`, so `FST` needs only `p` as a parameter, and TRUE keeps the first value while FALSE keeps the second.

**SHIFT.**  *Idea:* slide a window along the numbers, so the pair `(a, b)` becomes `(a + 1, a)`.  The new first value is `SUCC (FST p)`, one more than the old first.  The new second value is `FST p`, the old first, so the second value always lags one step behind.  `SHIFT = λp. PAIR (SUCC (FST p)) (FST p)` takes only `p` because the new pair is built from the old one.

**PRED.**  *Idea:* a numeral can count up but cannot count down, so to find $n - 1$ we keep a value that lags behind.  Start with `(0, 0)` and shift `n` times, which gives `(n, n-1)` for any `n` of at least one, and then keep the second value:

```text
PAIR ZERO ZERO                 the starting pair
n SHIFT (PAIR ZERO ZERO)       n is the repeater, SHIFT is f, and the starting pair is x
SND (n SHIFT (PAIR ZERO ZERO)) keep the lagging half
λn. SND (...)                  n is the only input
```

`PRED` has no `f` and no `x` because it returns a numeral built by `SND`, and the `f` and `x` of `n` are filled in by us, as in `ISZERO`.  If `n` is `ZERO`, there are no shifts and `SND (ZERO, ZERO)` is `ZERO`, which is why `PRED ZERO = ZERO`.

**SUB.**  *Idea:* subtract `n` by taking one off `n` times.  `SUB = λm.λn. n PRED m` has `n` in the repeater position, `PRED` as the function repeated, and `m` as the value it starts from.  This is why `m` comes first in the parameters but last in the body, just as `POW` takes the base first and hands it to the exponent.

```python
ZERO = lambda f: lambda x: x
SUCC = lambda n: lambda f: lambda x: f(n(f)(x))
TRUE = lambda x: lambda y: x
FALSE = lambda x: lambda y: y
PAIR = lambda a: lambda b: lambda s: s(a)(b)
FST = lambda p: p(TRUE)
SND = lambda p: p(FALSE)
SHIFT = lambda p: PAIR(SUCC(FST(p)))(FST(p))
to_int = lambda n: n(lambda k: k + 1)(0)
pair = PAIR(ZERO)(ZERO)
for step in range(4):
    print("after", step, "shifts:", (to_int(FST(pair)), to_int(SND(pair))))
    pair = SHIFT(pair)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
after 0 shifts: (0, 0)
after 1 shifts: (1, 0)
after 2 shifts: (2, 1)
after 3 shifts: (3, 2)
```

### Worked: FST, SND and PRED, One Redex per Line

How to read these.  `=` means the same term written differently (a name such as `TRUE` unfolded into its definition); `=α` means the same term with a bound name renamed; `->β` is exactly one beta step, and the redex it fires is marked ⟦ ⟧ on the line above it.  The substitution is written on the right, and "thrown away" means the parameter does not occur in the body, so the argument disappears without being reduced.  Every block was checked by a reducer, and the site checks re-check them on every push.  These blocks write the pair as `PAIR = λx.λy.λs. s x y` (exercise 1's `λa.λb.λf. f a b` with other names), `FST = λp. p TRUE`, `SND = λp. p FALSE`, and, from the cell above, `SHIFT = λp. PAIR (SUCC (FST p)) (FST p)` and `PRED = λn. SND (n SHIFT (PAIR ZERO ZERO))`.

```text
    FST (PAIR u v)
=   ⟦(λp.p TRUE) (PAIR u v)⟧      unfold FST
->β PAIR u v TRUE                 p := (PAIR u v)
=   ⟦(λx.λy.λs.s x y) u⟧ v TRUE   unfold PAIR
->β ⟦(λy.λs.s u y) v⟧ TRUE        x := u
->β ⟦(λs.s u v) TRUE⟧             y := v
->β TRUE u v                      s := TRUE
=   ⟦(λa.λb.a) u⟧ v               unfold TRUE
->β ⟦(λb.u) v⟧                    a := u
->β u                             b := v, thrown away
```

```text
    SND (PAIR u v)
=   ⟦(λp.p FALSE) (PAIR u v)⟧      unfold SND
->β PAIR u v FALSE                 p := (PAIR u v)
=   ⟦(λx.λy.λs.s x y) u⟧ v FALSE   unfold PAIR
->β ⟦(λy.λs.s u y) v⟧ FALSE        x := u
->β ⟦(λs.s u v) FALSE⟧             y := v
->β FALSE u v                      s := FALSE
=   ⟦(λa.λb.b) u⟧ v                unfold FALSE
->β ⟦(λb.b) v⟧                     a := u, thrown away
->β v                              b := v
```

**In Python:**

<!-- church-py: fst-snd -->
```python
# FST (PAIR u v) ->> u and SND (PAIR u v) ->> v
PAIR = lambda x: lambda y: lambda s: s(x)(y)
FST  = lambda p: p(TRUE)
SND  = lambda p: p(FALSE)
assert FST(PAIR("u")("v")) == "u"
assert SND(PAIR("u")("v")) == "v"
```

`PRED ONE`.  One shift turns `(0, 0)` into `(1, 0)`, and `SND` keeps the 0.  Normal order never computes the first half of that pair, because `SND` throws it away:

```text
    PRED ONE
=   ⟦(λn.SND (n SHIFT (PAIR ZERO ZERO))) ONE⟧                                 unfold PRED
->β SND (ONE SHIFT (PAIR ZERO ZERO))                                          n := ONE
=   ⟦(λp.p FALSE) (ONE SHIFT (PAIR ZERO ZERO))⟧                               unfold SND
->β ONE SHIFT (PAIR ZERO ZERO) FALSE                                          p := (ONE SHIFT (PAIR ZERO ZERO))
=   ⟦(λf.λx.f x) SHIFT⟧ (PAIR ZERO ZERO) FALSE                                unfold ONE
->β ⟦(λx.SHIFT x) (PAIR ZERO ZERO)⟧ FALSE                                     f := SHIFT
->β SHIFT (PAIR ZERO ZERO) FALSE                                              x := (PAIR ZERO ZERO)
=   ⟦(λp.PAIR (SUCC (FST p)) (FST p)) (PAIR ZERO ZERO)⟧ FALSE                 unfold SHIFT
->β PAIR (SUCC (FST (PAIR ZERO ZERO))) (FST (PAIR ZERO ZERO)) FALSE           p := (PAIR ZERO ZERO)
=   ⟦(λx.λy.λs.s x y) (SUCC (FST (PAIR ZERO ZERO)))⟧ (FST (PAIR ZERO ZERO)) FALSE   unfold PAIR
->β ⟦(λy.λs.s (SUCC (FST (PAIR ZERO ZERO))) y) (FST (PAIR ZERO ZERO))⟧ FALSE   x := (SUCC (FST (PAIR ZERO ZERO)))
->β ⟦(λs.s (SUCC (FST (PAIR ZERO ZERO))) (FST (PAIR ZERO ZERO))) FALSE⟧       y := (FST (PAIR ZERO ZERO))
->β FALSE (SUCC (FST (PAIR ZERO ZERO))) (FST (PAIR ZERO ZERO))                s := FALSE
=   ⟦(λa.λb.b) (SUCC (FST (PAIR ZERO ZERO)))⟧ (FST (PAIR ZERO ZERO))          unfold FALSE
->β ⟦(λb.b) (FST (PAIR ZERO ZERO))⟧                                           a := (SUCC (FST (PAIR ZERO ZERO))), thrown away
->β FST (PAIR ZERO ZERO)                                                      b := (FST (PAIR ZERO ZERO))
=   ⟦(λp.p TRUE) (PAIR ZERO ZERO)⟧                                            unfold FST
->β PAIR ZERO ZERO TRUE                                                       p := (PAIR ZERO ZERO)
=   ⟦(λx.λy.λs.s x y) ZERO⟧ ZERO TRUE                                         unfold PAIR
->β ⟦(λy.λs.s ZERO y) ZERO⟧ TRUE                                              x := ZERO
->β ⟦(λs.s ZERO ZERO) TRUE⟧                                                   y := ZERO
->β TRUE ZERO ZERO                                                            s := TRUE
=   ⟦(λa.λb.a) ZERO⟧ ZERO                                                     unfold TRUE
->β ⟦(λb.ZERO) ZERO⟧                                                          a := ZERO
->β ZERO                                                                      b := ZERO, thrown away
```

**In Python:**

<!-- church-py: pred-one -->
```python
# PRED ONE ->> ZERO
SHIFT = lambda p: PAIR(SUCC(FST(p)))(FST(p))
PRED  = lambda n: SND(n(SHIFT)(PAIR(ZERO)(ZERO)))
assert to_int(PRED(ONE)) == 0
```

`PRED TWO`.  Two shifts give `(2, 1)`; only the half that `SND` keeps is ever computed, and it ends at ONE:

```text
    PRED TWO
=   ⟦(λn.SND (n SHIFT (PAIR ZERO ZERO))) TWO⟧                                 unfold PRED
->β SND (TWO SHIFT (PAIR ZERO ZERO))                                          n := TWO
=   ⟦(λp.p FALSE) (TWO SHIFT (PAIR ZERO ZERO))⟧                               unfold SND
->β TWO SHIFT (PAIR ZERO ZERO) FALSE                                          p := (TWO SHIFT (PAIR ZERO ZERO))
=   ⟦(λf.λx.f (f x)) SHIFT⟧ (PAIR ZERO ZERO) FALSE                            unfold TWO
->β ⟦(λx.SHIFT (SHIFT x)) (PAIR ZERO ZERO)⟧ FALSE                             f := SHIFT
->β SHIFT (SHIFT (PAIR ZERO ZERO)) FALSE                                      x := (PAIR ZERO ZERO)
=   ⟦(λp.PAIR (SUCC (FST p)) (FST p)) (SHIFT (PAIR ZERO ZERO))⟧ FALSE         unfold SHIFT
->β PAIR (SUCC (FST (SHIFT (PAIR ZERO ZERO)))) (FST (SHIFT (PAIR ZERO ZERO))) FALSE   p := (SHIFT (PAIR ZERO ZERO))
=   ⟦(λx.λy.λs.s x y) (SUCC (FST (SHIFT (PAIR ZERO ZERO))))⟧ (FST (SHIFT (PAIR ZERO ZERO))) FALSE   unfold PAIR
->β ⟦(λy.λs.s (SUCC (FST (SHIFT (PAIR ZERO ZERO)))) y) (FST (SHIFT (PAIR ZERO ZERO)))⟧ FALSE   x := (SUCC (FST (SHIFT (PAIR ZERO ZERO))))
->β ⟦(λs.s (SUCC (FST (SHIFT (PAIR ZERO ZERO)))) (FST (SHIFT (PAIR ZERO ZERO)))) FALSE⟧   y := (FST (SHIFT (PAIR ZERO ZERO)))
->β FALSE (SUCC (FST (SHIFT (PAIR ZERO ZERO)))) (FST (SHIFT (PAIR ZERO ZERO)))   s := FALSE
=   ⟦(λa.λb.b) (SUCC (FST (SHIFT (PAIR ZERO ZERO))))⟧ (FST (SHIFT (PAIR ZERO ZERO)))   unfold FALSE
->β ⟦(λb.b) (FST (SHIFT (PAIR ZERO ZERO)))⟧                                   a := (SUCC (FST (SHIFT (PAIR ZERO ZERO)))), thrown away
->β FST (SHIFT (PAIR ZERO ZERO))                                              b := (FST (SHIFT (PAIR ZERO ZERO)))
=   ⟦(λp.p TRUE) (SHIFT (PAIR ZERO ZERO))⟧                                    unfold FST
->β SHIFT (PAIR ZERO ZERO) TRUE                                               p := (SHIFT (PAIR ZERO ZERO))
=   ⟦(λp.PAIR (SUCC (FST p)) (FST p)) (PAIR ZERO ZERO)⟧ TRUE                  unfold SHIFT
->β PAIR (SUCC (FST (PAIR ZERO ZERO))) (FST (PAIR ZERO ZERO)) TRUE            p := (PAIR ZERO ZERO)
=   ⟦(λx.λy.λs.s x y) (SUCC (FST (PAIR ZERO ZERO)))⟧ (FST (PAIR ZERO ZERO)) TRUE   unfold PAIR
->β ⟦(λy.λs.s (SUCC (FST (PAIR ZERO ZERO))) y) (FST (PAIR ZERO ZERO))⟧ TRUE   x := (SUCC (FST (PAIR ZERO ZERO)))
->β ⟦(λs.s (SUCC (FST (PAIR ZERO ZERO))) (FST (PAIR ZERO ZERO))) TRUE⟧        y := (FST (PAIR ZERO ZERO))
->β TRUE (SUCC (FST (PAIR ZERO ZERO))) (FST (PAIR ZERO ZERO))                 s := TRUE
=   ⟦(λa.λb.a) (SUCC (FST (PAIR ZERO ZERO)))⟧ (FST (PAIR ZERO ZERO))          unfold TRUE
->β ⟦(λb.SUCC (FST (PAIR ZERO ZERO))) (FST (PAIR ZERO ZERO))⟧                 a := (SUCC (FST (PAIR ZERO ZERO)))
->β SUCC (FST (PAIR ZERO ZERO))                                               b := (FST (PAIR ZERO ZERO)), thrown away
=   ⟦(λn.λf.λx.f (n f x)) (FST (PAIR ZERO ZERO))⟧                             unfold SUCC
->β λf.λx.f (FST (PAIR ZERO ZERO) f x)                                        n := (FST (PAIR ZERO ZERO))
=   λf.λx.f (⟦(λp.p TRUE) (PAIR ZERO ZERO)⟧ f x)                              unfold FST
->β λf.λx.f (PAIR ZERO ZERO TRUE f x)                                         p := (PAIR ZERO ZERO)
=   λf.λx.f (⟦(λz.λy.λs.s z y) ZERO⟧ ZERO TRUE f x)                           unfold PAIR (bound names written z)
->β λf.λx.f (⟦(λy.λs.s ZERO y) ZERO⟧ TRUE f x)                                z := ZERO
->β λf.λx.f (⟦(λs.s ZERO ZERO) TRUE⟧ f x)                                     y := ZERO
->β λf.λx.f (TRUE ZERO ZERO f x)                                              s := TRUE
=   λf.λx.f (⟦(λa.λb.a) ZERO⟧ ZERO f x)                                       unfold TRUE
->β λf.λx.f (⟦(λb.ZERO) ZERO⟧ f x)                                            a := ZERO
->β λf.λx.f (ZERO f x)                                                        b := ZERO, thrown away
=   λf.λx.f (⟦(λg.λy.y) f⟧ x)                                                 unfold ZERO (bound names written g, y)
->β λf.λx.f ⟦(λy.y) x⟧                                                        g := f, thrown away
->β λf.λx.f x                                                                 y := x
```

**In Python:**

<!-- church-py: pred-two -->
```python
# PRED TWO ->> ONE, and PRED ZERO stays at ZERO
assert to_int(PRED(TWO)) == 1
assert to_int(PRED(ZERO)) == 0
```

**Subtraction.**  `SUB = λm.λn. n PRED m` applies `PRED` to `m`, `n` times.  `SUB TWO ONE` applies it once, and the last step reuses `PRED TWO` from the block above as a lemma:

```text
    SUB TWO ONE
=   ⟦(λm.λn.n PRED m) TWO⟧ ONE   unfold SUB
->β ⟦(λn.n PRED TWO) ONE⟧        m := TWO
->β ONE PRED TWO                 n := ONE
=   ⟦(λf.λx.f x) PRED⟧ TWO       unfold ONE
->β ⟦(λx.PRED x) TWO⟧            f := PRED
->β ⟦PRED TWO⟧                   x := TWO
->> ONE                          PRED TWO ->> ONE, worked in full above
```

**In Python:**

<!-- church-py: sub -->
```python
# SUB TWO ONE ->> ONE, and SUB stops at ZERO instead of going negative
SUB = lambda m: lambda n: n(PRED)(m)
assert to_int(SUB(TWO)(ONE)) == 1
assert to_int(SUB(ONE)(TWO)) == 0
```

Recap: a pair is a function holding two values and waiting for a selector, and the selectors are the booleans you already built.  The predecessor works by shifting a pair `n` times from `(0,0)` and keeping the second element, which lags one step behind.

---

# Extension: Y from the Equation, and Why Strictness Matters

> Finish the lambda calculus here on your own: `Y g = g (Y g)`, why `Y` loops under call-by-value, and `FACT TWO` reduced to a numeral.  Come back to it before you choose an evaluation order for your team's language.

## 11.  The Same Term, Derived Backwards from the Equation

The construction in Part IV is honest but long.  Now that we know what we are looking for, here is the four-line derivation.  It works from the fixed-point equation rather than from a factorial.

We want a $\textbf{Y}$ with $\textbf{Y}\, f = f\, (\textbf{Y}\, f)$.  The only device we have for making a term reproduce itself is self-application, which Part 1 showed us in $\Omega = (\lambda x.\, x\, x)\, (\lambda x.\, x\, x)$.  So guess that $\textbf{Y}\, f$ is a self-application, write $\textbf{Y} = \lambda f.\, W\, W$, and solve for $W$:

```
Want:   W W  =  f (W W)

Read it as a specification for W: applied to an argument x,
W must return f applied to (x x).  Write exactly that down:

        W  =  λx. f (x x)

Check it, by substituting W for x:

        W W = (λx. f (x x)) (λx. f (x x))
            ->β f ((λx. f (x x)) (λx. f (x x)))
             =  f (W W)                          OK

So      Y  =  λf. (λx. f (x x)) (λx. f (x x))
```

This is the same term the construction produced, reached from the other end.  $\Omega$ was the raw material both times: Step 1's $F\, F$ is a self-application, and so is $W\, W$.  The only difference between $\Omega$ and $\textbf{Y}$ is that $\textbf{Y}$ leaves a place for $f$ to do work on the way around the loop.

**The full reduction, with every substitution named**

```
Y = λf. W W          where W = λx. f (x x)

Y f
= (λf. (λx. f (x x)) (λx. f (x x))) f
->β (λx. f (x x)) (λx. f (x x))          <- substitute f for the bound f
                                            this is W W
->β f ((λx. f (x x)) (λx. f (x x)))      <- substitute W for x in f (x x)
=  f (W W)
=  f (Y f)                                OK
```

**Checked, one redex per line.**  Let `g` stand for any function (it is a free variable here).  We reduce each side of the equation separately:

```text
    Y g
=   ⟦(λf.(λx.f (x x)) (λx.f (x x))) g⟧   unfold Y
->β ⟦(λx.g (x x)) (λx.g (x x))⟧          f := g
->β g ((λx.g (x x)) (λx.g (x x)))        x := (λx.g (x x))
```

```text
    g (Y g)
=   g ⟦(λf.(λx.f (x x)) (λx.f (x x))) g⟧   unfold Y
->β g ((λx.g (x x)) (λx.g (x x)))          f := g
```

Both sides reach the same term, `g (W W)` with `W = λx.g (x x)`, so `Y g` and `g (Y g)` are equal by beta conversion: two terms are equal when they reduce to a common term.  Notice the direction.  `Y g` reduces *to* `g (W W)`, which is not literally `g (Y g)`, and `g (Y g)` reduces to `g (W W)` as well.  Neither block ends in a normal form, because `W W` can always take one more step.

Python cannot run `Y g`, which loops forever, but it can check the same equation for `Z`.

**In Python:**

<!-- church-py: fixed-point-equation -->
```python
# Y g = g (Y g).  Python cannot evaluate Y g, so check the same equation for Z:
# Z G n and G (Z G) n give the same numeral.
assert to_int(Z(G)(TWO)) == to_int(G(Z(G))(TWO)) == 2
```

Keep going and the pattern is the whole story of recursion:

```
Y f  ->β* f (W W)
     ->β* f (f (W W))
     ->β* f (f (f (W W)))
     ->β* ...
```

Each arrow wraps one more $f$ around the same self-applying core.  Nothing decides to stop, and nothing ever will: the term has no normal form.  What stops is the computation, when some $f$ finally ignores the argument it was handed because `ISZERO n` selected the base case.  That distinction is real and useful: a divergent term can compute a terminating function, as long as evaluation never demands the divergent part.

> **Watch out!**  "$\textbf{Y}$ has no normal form" and "$\textbf{Y}\, f$ never terminates" are different claims, and only the first is true.  Under normal-order reduction, `Y fact-gen 3` gets to 6 in finitely many steps, because the base case discards the unexpanded remainder before it is ever needed.

### Worked: Recursion That Stops, One Redex per Line

How to read these.  `=` means the same term written differently (a name such as `TRUE` unfolded into its definition); `=α` means the same term with a bound name renamed; `->β` is exactly one beta step, and the redex it fires is marked ⟦ ⟧ on the line above it.  The substitution is written on the right, and "thrown away" means the parameter does not occur in the body, so the argument disappears without being reduced.  Every block was checked by a reducer, and the site checks re-check them on every push.

The smallest generator that stops is one that ignores its argument.  `K a` throws away whatever it is handed, so the self-application is built once and then discarded:

```text
    Y (K a)
=   ⟦(λf.(λx.f (x x)) (λx.f (x x))) (K a)⟧          unfold Y
->β ⟦(λx.K a (x x)) (λx.K a (x x))⟧                 f := (K a)
->β K a ((λx.K a (x x)) (λx.K a (x x)))             x := (λx.K a (x x))
=   ⟦(λz.λy.z) a⟧ ((λx.K a (x x)) (λx.K a (x x)))   unfold K (bound names written z)
->β ⟦(λy.a) ((λx.K a (x x)) (λx.K a (x x)))⟧        z := a
->β a                                               y := ((λx.K a (x x)) (λx.K a (x x))), thrown away
```

Python builds `x(x)` before `K("a")` can throw it away, so `Y` loops.  `Z` hands `K("a")` an uncalled `lambda v: ...`, which `K` discards.

**In Python:**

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

Now the factorial from Part IV, in the calculus, with `Y` in place of `Z` (in normal order `Y` works):

```text
G    = λr.λn. IF (ISZERO n) ONE (MULT n (r (PRED n)))
FACT = Y G
W    = λx. G (x x)            so  Y G  ->β  W W
```

`FACT ZERO`.  `ISZERO ZERO` is TRUE, TRUE picks ONE, and the whole recursive call is thrown away without one step of its own:

```text
    FACT ZERO
=   Y G ZERO                                                             unfold FACT
=   ⟦(λf.(λx.f (x x)) (λx.f (x x))) G⟧ ZERO                              unfold Y
->β W W ZERO                                                             f := G; write W for λx.G (x x)
=   ⟦(λx.G (x x)) W⟧ ZERO                                                unfold W
->β G (W W) ZERO                                                         x := W
=   ⟦(λr.λn.IF (ISZERO n) ONE (MULT n (r (PRED n)))) (W W)⟧ ZERO         unfold G
->β ⟦(λn.IF (ISZERO n) ONE (MULT n (W W (PRED n)))) ZERO⟧                r := (W W)
->β IF (ISZERO ZERO) ONE (MULT ZERO (W W (PRED ZERO)))                   n := ZERO
=   ⟦(λb.λt.λe.b t e) (ISZERO ZERO)⟧ ONE (MULT ZERO (W W (PRED ZERO)))   unfold IF
->β ⟦(λt.λe.ISZERO ZERO t e) ONE⟧ (MULT ZERO (W W (PRED ZERO)))          b := (ISZERO ZERO)
->β ⟦(λe.ISZERO ZERO ONE e) (MULT ZERO (W W (PRED ZERO)))⟧               t := ONE
->β ISZERO ZERO ONE (MULT ZERO (W W (PRED ZERO)))                        e := (MULT ZERO (W W (PRED ZERO)))
=   ⟦(λn.n (λz.FALSE) TRUE) ZERO⟧ ONE (MULT ZERO (W W (PRED ZERO)))      unfold ISZERO
->β ZERO (λz.FALSE) TRUE ONE (MULT ZERO (W W (PRED ZERO)))               n := ZERO
=   ⟦(λf.λx.x) (λz.FALSE)⟧ TRUE ONE (MULT ZERO (W W (PRED ZERO)))        unfold ZERO
->β ⟦(λx.x) TRUE⟧ ONE (MULT ZERO (W W (PRED ZERO)))                      f := (λz.FALSE), thrown away
->β TRUE ONE (MULT ZERO (W W (PRED ZERO)))                               x := TRUE
=   ⟦(λa.λb.a) ONE⟧ (MULT ZERO (W W (PRED ZERO)))                        unfold TRUE
->β ⟦(λb.ONE) (MULT ZERO (W W (PRED ZERO)))⟧                             a := ONE
->β ONE                                                                  b := (MULT ZERO (W W (PRED ZERO))), thrown away
```

`FACT ONE`.  The recursion unfolds exactly once: the `W W` that appears inside `λf.λx.` is the recursive call on `PRED ONE`, and its own `IF` finds `ISZERO (PRED ONE)` true, so it gives ONE and throws its own recursive call away.  The two `->>` lines each stand for a reduction worked in full earlier on this page (`ISZERO ONE` in Part III, `PRED ONE` in the pairs extension):

```text
    FACT ONE
=   Y G ONE                                                                   unfold FACT
=   ⟦(λf.(λx.f (x x)) (λx.f (x x))) G⟧ ONE                                    unfold Y
->β W W ONE                                                                   f := G; write W for λx.G (x x)
=   ⟦(λx.G (x x)) W⟧ ONE                                                      unfold W
->β G (W W) ONE                                                               x := W
=   ⟦(λr.λn.IF (ISZERO n) ONE (MULT n (r (PRED n)))) (W W)⟧ ONE               unfold G
->β ⟦(λn.IF (ISZERO n) ONE (MULT n (W W (PRED n)))) ONE⟧                      r := (W W)
->β IF (ISZERO ONE) ONE (MULT ONE (W W (PRED ONE)))                           n := ONE
=   ⟦(λb.λt.λe.b t e) (ISZERO ONE)⟧ ONE (MULT ONE (W W (PRED ONE)))           unfold IF
->β ⟦(λt.λe.ISZERO ONE t e) ONE⟧ (MULT ONE (W W (PRED ONE)))                  b := (ISZERO ONE)
->β ⟦(λe.ISZERO ONE ONE e) (MULT ONE (W W (PRED ONE)))⟧                       t := ONE
->β ⟦ISZERO ONE⟧ ONE (MULT ONE (W W (PRED ONE)))                              e := (MULT ONE (W W (PRED ONE)))
->> FALSE ONE (MULT ONE (W W (PRED ONE)))                                     ISZERO ONE ->> FALSE, worked in full in Part III
=   ⟦(λa.λb.b) ONE⟧ (MULT ONE (W W (PRED ONE)))                               unfold FALSE
->β ⟦(λb.b) (MULT ONE (W W (PRED ONE)))⟧                                      a := ONE, thrown away
->β MULT ONE (W W (PRED ONE))                                                 b := (MULT ONE (W W (PRED ONE)))
=   ⟦(λm.λn.m (PLUS n) ZERO) ONE⟧ (W W (PRED ONE))                            unfold MULT
->β ⟦(λn.ONE (PLUS n) ZERO) (W W (PRED ONE))⟧                                 m := ONE
->β ONE (PLUS (W W (PRED ONE))) ZERO                                          n := (W W (PRED ONE))
=   ⟦(λf.λx.f x) (PLUS (W W (PRED ONE)))⟧ ZERO                                unfold ONE
->β ⟦(λx.PLUS (W W (PRED ONE)) x) ZERO⟧                                       f := (PLUS (W W (PRED ONE)))
->β PLUS (W W (PRED ONE)) ZERO                                                x := ZERO
=   ⟦(λm.λn.λf.λx.m f (n f x)) (W W (PRED ONE))⟧ ZERO                         unfold PLUS
->β ⟦(λn.λf.λx.W W (PRED ONE) f (n f x)) ZERO⟧                                m := (W W (PRED ONE))
->β λf.λx.W W (PRED ONE) f (ZERO f x)                                         n := ZERO
=   λf.λx.⟦(λy.G (y y)) W⟧ (PRED ONE) f (ZERO f x)                            unfold W (bound names written y)
->β λf.λx.G (W W) (PRED ONE) f (ZERO f x)                                     y := W
=   λf.λx.⟦(λr.λn.IF (ISZERO n) ONE (MULT n (r (PRED n)))) (W W)⟧ (PRED ONE) f (ZERO f x)   unfold G
->β λf.λx.⟦(λn.IF (ISZERO n) ONE (MULT n (W W (PRED n)))) (PRED ONE)⟧ f (ZERO f x)   r := (W W)
->β λf.λx.IF (ISZERO (PRED ONE)) ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   n := (PRED ONE)
=   λf.λx.⟦(λb.λt.λe.b t e) (ISZERO (PRED ONE))⟧ ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   unfold IF
->β λf.λx.⟦(λt.λe.ISZERO (PRED ONE) t e) ONE⟧ (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   b := (ISZERO (PRED ONE))
->β λf.λx.⟦(λe.ISZERO (PRED ONE) ONE e) (MULT (PRED ONE) (W W (PRED (PRED ONE))))⟧ f (ZERO f x)   t := ONE
->β λf.λx.ISZERO (PRED ONE) ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   e := (MULT (PRED ONE) (W W (PRED (PRED ONE))))
=   λf.λx.⟦(λn.n (λz.FALSE) TRUE) (PRED ONE)⟧ ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   unfold ISZERO
->β λf.λx.⟦PRED ONE⟧ (λz.FALSE) TRUE ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   n := (PRED ONE)
->> λf.λx.ZERO (λz.FALSE) TRUE ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   PRED ONE ->> ZERO, worked in full in the pairs extension
=   λf.λx.⟦(λg.λy.y) (λz.FALSE)⟧ TRUE ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   unfold ZERO (bound names written g, y)
->β λf.λx.⟦(λy.y) TRUE⟧ ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   g := (λz.FALSE), thrown away
->β λf.λx.TRUE ONE (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)     y := TRUE
=   λf.λx.⟦(λa.λb.a) ONE⟧ (MULT (PRED ONE) (W W (PRED (PRED ONE)))) f (ZERO f x)   unfold TRUE
->β λf.λx.⟦(λb.ONE) (MULT (PRED ONE) (W W (PRED (PRED ONE))))⟧ f (ZERO f x)   a := ONE
->β λf.λx.ONE f (ZERO f x)                                                    b := (MULT (PRED ONE) (W W (PRED (PRED ONE)))), thrown away
=   λf.λx.⟦(λg.λy.g y) f⟧ (ZERO f x)                                          unfold ONE (bound names written g, y)
->β λf.λx.⟦(λy.f y) (ZERO f x)⟧                                               g := f
->β λf.λx.f (ZERO f x)                                                        y := (ZERO f x)
=   λf.λx.f (⟦(λg.λy.y) f⟧ x)                                                 unfold ZERO (bound names written g, y)
->β λf.λx.f ⟦(λy.y) x⟧                                                        g := f, thrown away
->β λf.λx.f x                                                                 y := x
```

The answer is ONE, one f in front of x.  Count what was never computed: `PRED (PRED ONE)` and every `MULT` past the first were thrown away before normal order reached them.

`FACT TWO`.  The first unfolding is the same as in `FACT ONE`, with `TWO` in place of `ONE`, until `IF` picks the `MULT` branch.  Then we replace three subterms whose results we already know, each with a `->>` lemma: `ISZERO TWO` (Part III), `PRED TWO` (the pairs extension), and `W W ONE`.  `W W ONE` is a line of the `FACT ONE` block above, so it reduces to `ONE`.  Replacing a subterm with its normal form is an ordinary sequence of beta steps taken in a different order, and the Church-Rosser theorem guarantees that the order cannot change the final numeral.  Everything after the lemmas, from `MULT TWO ONE` down to `TWO`, is new, so it is written out in full:

```text
    FACT TWO
=   Y G TWO                                                           unfold FACT
=   ⟦(λf.(λx.f (x x)) (λx.f (x x))) G⟧ TWO                            unfold Y
->β W W TWO                                                           f := G; write W for λx.G (x x)
=   ⟦(λx.G (x x)) W⟧ TWO                                              unfold W
->β G (W W) TWO                                                       x := W
=   ⟦(λr.λn.IF (ISZERO n) ONE (MULT n (r (PRED n)))) (W W)⟧ TWO       unfold G
->β ⟦(λn.IF (ISZERO n) ONE (MULT n (W W (PRED n)))) TWO⟧              r := (W W)
->β IF (ISZERO TWO) ONE (MULT TWO (W W (PRED TWO)))                   n := TWO
=   ⟦(λb.λt.λe.b t e) (ISZERO TWO)⟧ ONE (MULT TWO (W W (PRED TWO)))   unfold IF
->β ⟦(λt.λe.ISZERO TWO t e) ONE⟧ (MULT TWO (W W (PRED TWO)))          b := (ISZERO TWO)
->β ⟦(λe.ISZERO TWO ONE e) (MULT TWO (W W (PRED TWO)))⟧               t := ONE
->β ⟦ISZERO TWO⟧ ONE (MULT TWO (W W (PRED TWO)))                      e := (MULT TWO (W W (PRED TWO)))
->> FALSE ONE (MULT TWO (W W (PRED TWO)))                             ISZERO TWO ->> FALSE, worked in full in Part III
=   ⟦(λa.λb.b) ONE⟧ (MULT TWO (W W (PRED TWO)))                       unfold FALSE
->β ⟦(λb.b) (MULT TWO (W W (PRED TWO)))⟧                              a := ONE, thrown away
->β MULT TWO (W W ⟦PRED TWO⟧)                                         b := (MULT TWO (W W (PRED TWO)))
->> MULT TWO ⟦W W ONE⟧                                                PRED TWO ->> ONE, worked in full in the pairs extension
->> MULT TWO ONE                                                      W W ONE ->> ONE, a line of the FACT ONE block above
=   ⟦(λm.λn.m (PLUS n) ZERO) TWO⟧ ONE                                 unfold MULT
->β ⟦(λn.TWO (PLUS n) ZERO) ONE⟧                                      m := TWO
->β TWO (PLUS ONE) ZERO                                               n := ONE
=   ⟦(λf.λx.f (f x)) (PLUS ONE)⟧ ZERO                                 unfold TWO
->β ⟦(λx.PLUS ONE (PLUS ONE x)) ZERO⟧                                 f := (PLUS ONE)
->β PLUS ONE (PLUS ONE ZERO)                                          x := ZERO
=   ⟦(λm.λn.λf.λx.m f (n f x)) ONE⟧ (PLUS ONE ZERO)                   unfold PLUS
->β ⟦(λn.λf.λx.ONE f (n f x)) (PLUS ONE ZERO)⟧                        m := ONE
->β λf.λx.ONE f (PLUS ONE ZERO f x)                                   n := (PLUS ONE ZERO)
=   λf.λx.⟦(λg.λy.g y) f⟧ (PLUS ONE ZERO f x)                         unfold ONE (bound names written g, y)
->β λf.λx.⟦(λy.f y) (PLUS ONE ZERO f x)⟧                              g := f
->β λf.λx.f (PLUS ONE ZERO f x)                                       y := (PLUS ONE ZERO f x)
=   λf.λx.f (⟦(λm.λn.λg.λy.m g (n g y)) ONE⟧ ZERO f x)                unfold PLUS (bound names written g, y)
->β λf.λx.f (⟦(λn.λg.λy.ONE g (n g y)) ZERO⟧ f x)                     m := ONE
->β λf.λx.f (⟦(λg.λy.ONE g (ZERO g y)) f⟧ x)                          n := ZERO
->β λf.λx.f ⟦(λy.ONE f (ZERO f y)) x⟧                                 g := f
->β λf.λx.f (ONE f (ZERO f x))                                        y := x
=   λf.λx.f (⟦(λg.λy.g y) f⟧ (ZERO f x))                              unfold ONE (bound names written g, y)
->β λf.λx.f ⟦(λy.f y) (ZERO f x)⟧                                     g := f
->β λf.λx.f (f (ZERO f x))                                            y := (ZERO f x)
=   λf.λx.f (f (⟦(λg.λy.y) f⟧ x))                                     unfold ZERO (bound names written g, y)
->β λf.λx.f (f ⟦(λy.y) x⟧)                                            g := f, thrown away
->β λf.λx.f (f x)                                                     y := x
=   TWO                                                               fold TWO
```

Python needs `Z` here, not `Y`, because it evaluates arguments first.  For the same reason, `G` passes its branches to `IF` as thunks.

**In Python:**

<!-- church-py: fact -->
```python
# FACT ZERO ->> ONE, FACT ONE ->> ONE and FACT TWO ->> TWO, with Z in place of Y
FACT = Z(G)
assert to_int(FACT(ZERO)) == 1
assert to_int(FACT(ONE)) == 1
assert to_int(FACT(TWO)) == 2
assert to_int(FACT(THREE)) == 6
```

The result has two applications of `f`, so `FACT TWO = TWO`, as 2! = 2 × 1! says it should.  The recursive call `W W (PRED TWO)` is `FACT` applied to `PRED TWO`, and the self-application built it without a name anywhere.  The test file `.github/scripts/test_lambda_results.py` in the course repository also reduces `FACT THREE` all the way to `SIX`.  In pure normal order, that takes 1,595 beta steps (`FACT TWO` takes 267), which is why we prove each lemma once and reuse it.

---

## 12.  Strictness: Why Y Hangs and Z Does Not

Everything in section 11 contracted the outermost redex first.  That strategy is **normal order**: reduce the function before its arguments.  Scheme, Python, JavaScript, and nearly every language you will be paid to write use call-by-value instead: an argument is reduced to a value before the function receiving it runs.

Under call-by-value, $\textbf{Y}$ is a disaster, and it fails before $f$ ever executes a single instruction:

```
Y f
->β W W                    where W = λx. f (x x)
->β f (W W)                to call f, first reduce its ARGUMENT (W W):
      W W ->β f (W W)      to call f, first reduce its argument (W W):
        W W ->β f (W W)    ...
                           f is never applied to anything.  No base case is
                           ever tested, because no test is ever reached.
```

The loop is not in the factorial.  It is in the machinery, and it spins before the factorial gets a turn.

Now put back the wrapper we deleted in Step 5, and follow the same rule:

```
Z f
->β V V                    where V = λx. f (λv. ((x x) v))
->β f (λv. ((V V) v))      the argument to f is now a LAMBDA.  A lambda is
                           already a value, so call-by-value stops right
                           here and hands it to f, which runs.          OK
```

The same two steps, checked, with `Z = λf.(λx.f (λv.x x v)) (λx.f (λv.x x v))` and `V = λx.g (λv.x x v)`:

```text
    Z g
=   ⟦(λf.(λx.f (λv.x x v)) (λx.f (λv.x x v))) g⟧   unfold Z
->β ⟦(λx.g (λv.x x v)) (λx.g (λv.x x v))⟧          f := g
->β g (λv.(λx.g (λv.x x v)) (λx.g (λv.x x v)) v)   x := (λx.g (λv.x x v))
```

**In Python:**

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

Compare the last line with the last line of `Y g`, which is `g ((λx.g (x x)) (λx.g (x x)))`.  There, the argument to `g` is an application, so call-by-value must reduce it first.  Reducing it produces another `g (W W)`, whose argument must also be reduced first, and so on forever.  Here, the argument to `g` starts with `λv.`, so it is already a value: call-by-value hands it to `g` and stops.  (Normal order would keep reducing inside the `λv.`, which is why this block, like `Y g`, has no normal form.)

That is the entire fix.  $\lambda v.\, ((x\, x)\, v)$ computes nothing, but it is a value.  Under call-by-value, the difference between a value and a computation is the difference between stopping and not stopping.  The self-application inside the wrapper happens later, when the recursive call is made on a real argument $v$.

So the two combinators sit exactly one eta step apart, and your evaluation order decides which one you want:

| | $\textbf{Y} = \lambda f.\, (\lambda x.\, f\, (x\, x))\, (\lambda x.\, f\, (x\, x))$ | $\textbf{Z} = \lambda f.\, (\lambda x.\, f\, (\lambda v.\, ((x\, x)\, v)))\, (\lambda x.\, f\, (\lambda v.\, ((x\, x)\, v)))$ |
|---|---|---|
| Normal order / lazy (Haskell) | works | works |
| Call-by-value (Scheme, Python) | diverges immediately | works |
| Difference | one eta-expansion | |

> **Watch out!**  "Y does not work" is the wrong lesson.  $\textbf{Y}$ works perfectly; our machines' evaluation order does not suit it.  The distinction matters because your team's language will have to choose an evaluation order, and this is one of the first places where that choice becomes visible to an ordinary programmer.

---

## Model 9: Y, Z, and the Order of Evaluation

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-9) <!-- code-viz link -->

Here are the same three definitions in Scheme.  They sit closer to the lambda terms because Scheme's `lambda` is the calculus's abstraction:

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-10) <!-- code-viz link -->

**Step-by-step: (factorial 3)**

```
(Z fact-generator)
 = (fact-generator self)          where self = (lambda (v) ((x x) v))
 = (lambda (n) (if (= n 0) 1 (* n (self (- n 1)))))

(factorial 3)
->  (* 3 (self 2))               ; calling self unfolds Z one more level
->  (* 3 (* 2 (self 1)))
->  (* 3 (* 2 (* 1 (self 0))))
->  (* 3 (* 2 (* 1 1)))          ; n = 0, base case, self is never called again
=   6                                                                       OK
```

### Reading the Code

- `fact-generator` is a plain function of one argument with no state, no mutation, and no name pointing back at itself.  Every recursive function you wrote before today needed that name.  This function needs no name pointing back at itself.
- Each call to `self` is another application of `Z` to `fact-generator`.  That is the fixed-point equation $(\textbf{Z}\, f) = (f\, (\textbf{Z}\, f))$ cashed in one unfolding at a time, and the trace above is that equation applied four times.
- The recursion stops because `n = 0` selects the `1` branch, so `self` is never called.  Delay is not what makes it terminate.  Delay keeps the machinery from running away before the base case can be tested.
- `(lambda (v) ...)` is the only textual difference between `Y` and `Z`.  In a strict language, it is the difference between a factorial and a hung REPL.

### Critical Thinking Questions

> **CTQ 9.1** Section 11 derived $\textbf{Y}$ in four lines and section 5 took five steps.  What does the long derivation tell you that the short one does not?  Answer in terms of what a student could reconstruct from memory a week later.

> **CTQ 9.2** Write `fib-generator` in Scheme, in the same shape as `fact-generator`, and hand it to `Z`.  It has two recursive calls rather than one.  Does anything about `Z` have to change?  Predict first, then check.

> **CTQ 9.3** $\lambda v.\, (M\, v)$ and $M$ are interchangeable in the calculus, yet swapping one for the other turns a working factorial into a hang.  How can two terms be equal and still behave differently?  Say exactly what "equal" quantifies over, and what it says nothing about.

> **CTQ 9.4** In the simply typed lambda calculus, $x\, x$ cannot be assigned a type at all, so $\textbf{Y}$ is not typable and every well-typed program terminates.  Connect this to the *Type Systems* activity: what did the type system buy, what did it cost, and by what mechanism do Haskell and ML get recursion back?

> **CTQ 9.5** `fact-generator` receives the rest of the recursion as a parameter.  `make-counter`, from the Scheme activity, got its persistence from `set!` on a captured variable instead.  Both supply something the bare calculus lacks.  Which would you rather explain to a first-year student, and which would you rather implement in your interpreter?  They need not be the same answer.

> **CTQ 9.6** A Scheme interpreter has to make recursion work somehow.  You will see how in *Scope Chains and Closures*.  For now, predict: does `define` work more like $\textbf{Z}$ or more like `set!`?

### Try It Yourself

```python
# Start from the Model 9 cell.

# TODO 1: write mult_gen so that Z(mult_gen) multiplies two numbers using
#         only addition and recursion.  The generator takes exactly one
#         parameter, so you must decide where the second argument goes.

# TODO 2: instrument Z so it prints one line every time self is called.
#         Run factorial(4) and count the lines.  Does the count match the
#         hand trace in Model 9?

# TODO 3: define Y_lazy, a version of Y that works in Python by delaying the
#         WHOLE call site rather than the self-application.  Compare it with
#         Z and say which one you would put in a language specification.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

Recap: a recursive function becomes a generator when it takes the rest of the recursion as a parameter, and a fixed-point combinator turns any generator into the recursive function it describes.  Y and Z differ by one eta-expansion, and under call-by-value that wrapper is what keeps the machinery from spinning before the base case is tested.

---

Up next: the Lambda Calculus lab puts today's ideas to work, and *From Calculator to Scheme* builds a language that can use all of this.

---

# Part V: The Same Ideas, Running in JavaScript and Python

Everything in this deck so far has run in Python.  Here is the same material twice over, in Python and in JavaScript: the combinator birds, composition, Church booleans, Church numerals with counting, pairs, and factorial through the Z combinator.  Each program is curried (every function takes one argument), exactly as the calculus insists, and each one prints its results so that you can check it against the expected output.  The files are in the course repository as [`lambda.py`](https://www.billmongan.com/Ursinus-CS374/files/examples/lambda/lambda.py) and [`lambda.js`](https://www.billmongan.com/Ursinus-CS374/files/examples/lambda/lambda.js).

## Birds, Booleans, Numerals, Pairs, and Z in Python

Run it, then change something and predict the output before you run it again.  Notice three things: `S K K` behaves like `I`; an `IF` built from Church booleans needs thunks (`lambda: ...`) to keep the dead branch from running, because Python evaluates both arguments before a call; and plain `Y` overflows the stack in an eager language while `Z` does not.

```python
# lambda.py: the lambda calculus in Python.  Run: python3 lambda.py
# Every function takes exactly one argument (curried), as in the calculus.
from functools import reduce

print("=== Birds (combinators) ===")
I  = lambda x: x                                    # Idiot:       I x = x
K  = lambda x: lambda y: x                          # Kestrel:     K x y = x
KI = lambda x: lambda y: y                          # Kite:        KI x y = y
M  = lambda f: f(f)                                 # Mockingbird: M f = f f
B  = lambda f: lambda g: lambda x: f(g(x))          # Bluebird:    B f g x = f (g x)  (composition)
C  = lambda f: lambda a: lambda b: f(b)(a)          # Cardinal:    C f a b = f b a   (flip)
T  = lambda x: lambda f: f(x)                       # Thrush:      T x f = f x
V  = lambda a: lambda b: lambda f: f(a)(b)          # Vireo:       V a b f = f a b   (pair)
S  = lambda f: lambda g: lambda x: f(x)(g(x))       # Starling:    S f g x = f x (g x)

inc = lambda n: n + 1
dbl = lambda n: n * 2
sub = lambda a: lambda b: a - b

print("I 7            =", I(7))
print("K 1 2          =", K(1)(2))
print("KI 1 2         =", KI(1)(2))
print("M (lambda f: 'f applied to itself') =", M(lambda f: "f applied to itself"))
print("B inc dbl 5    =", B(inc)(dbl)(5), "  (inc (dbl 5))")
print("B dbl inc 5    =", B(dbl)(inc)(5), "  (dbl (inc 5)), order matters")
print("C sub 1 10     =", C(sub)(1)(10), "  (sub 10 1)")
print("T 5 inc        =", T(5)(inc))
print("V 1 2 K        =", V(1)(2)(K), "  (first of the pair)")
print("V 1 2 KI       =", V(1)(2)(KI), "  (second of the pair)")
print("S K K 9        =", S(K)(K)(9), "  (S K K behaves as I)")
print("C K 1 2        =", C(K)(1)(2), "  (C K behaves as KI)")
print("B = S (K S) K  :", S(K(S))(K)(inc)(dbl)(5) == B(inc)(dbl)(5))

print()
print("=== Composition ===")
compose = lambda *fs: reduce(lambda a, b: B(a)(b), fs)        # compose(f, g, h)(x) = f(g(h(x)))
print("compose(inc, dbl, inc)(5) =", compose(inc, dbl, inc)(5), "  (inc (dbl (inc 5)))")
twice = lambda f: B(f)(f)
print("twice(dbl)(3)             =", twice(dbl)(3))
print("M(twice)(dbl)(1)          =", M(twice)(dbl)(1), "  (four doublings of 1)")

print()
print("=== Church booleans ===")
TRUE  = K
FALSE = KI
NOT = lambda b: b(FALSE)(TRUE)
AND = lambda p: lambda q: p(q)(p)
OR  = lambda p: lambda q: p(p)(q)
IF  = lambda b: lambda t: lambda e: b(t)(e)
to_bool = lambda b: b(True)(False)
for name, b in (("TRUE", TRUE), ("FALSE", FALSE)):
    print(f"NOT {name:5} =", to_bool(NOT(b)))
for p in (TRUE, FALSE):
    for q in (TRUE, FALSE):
        print(f"{to_bool(p)!s:5} AND {to_bool(q)!s:5} = {to_bool(AND(p)(q))!s:5}   "
              f"{to_bool(p)!s:5} OR {to_bool(q)!s:5} = {to_bool(OR(p)(q))}")
print("IF TRUE  'yes' 'no'  =", IF(TRUE)("yes")("no"))
print("IF FALSE 'yes' 'no'  =", IF(FALSE)("yes")("no"))
# Python evaluates both arguments before the call, so IF needs thunks (lambda: ...) to be lazy.
print("lazy IF, the dead branch never runs:", IF(TRUE)(lambda: "safe")(lambda: 1 / 0)())

print()
print("=== Church numerals ===")
ZERO  = lambda f: lambda x: x
SUCC  = lambda n: lambda f: lambda x: f(n(f)(x))
ONE   = SUCC(ZERO)
TWO   = SUCC(ONE)
THREE = SUCC(TWO)
ADD   = lambda m: lambda n: lambda f: lambda x: m(f)(n(f)(x))
EXP   = lambda m: lambda n: n(m)
ISZERO = lambda n: n(lambda _: FALSE)(TRUE)
to_int   = lambda n: n(lambda k: k + 1)(0)
from_int = lambda k: ZERO if k == 0 else SUCC(from_int(k - 1))
print("ZERO..THREE      =", [to_int(n) for n in (ZERO, ONE, TWO, THREE)])
print("ADD TWO THREE    =", to_int(ADD(TWO)(THREE)))
print("EXP TWO THREE    =", to_int(EXP(TWO)(THREE)), "  (2 to the 3)")
print("ISZERO ZERO      =", to_bool(ISZERO(ZERO)))
print("ISZERO THREE     =", to_bool(ISZERO(THREE)))
print("from_int(5)      =", to_int(from_int(5)))
print("THREE as a string of f's:", THREE(lambda s: s + "f")(""))

print()
print("=== Pairs (the Vireo) and PRED ===")
PAIR = V
FST  = lambda p: p(TRUE)
SND  = lambda p: p(FALSE)
p = PAIR("left")("right")
print("FST (PAIR 'left' 'right') =", FST(p))
print("SND (PAIR 'left' 'right') =", SND(p))
SHIFT = lambda p: PAIR(SUCC(FST(p)))(FST(p))        # (a, b) -> (a + 1, a)
PRED  = lambda n: SND(n(SHIFT)(PAIR(ZERO)(ZERO)))
SUB   = lambda m: lambda n: n(PRED)(m)
print("PRED THREE       =", to_int(PRED(THREE)))
print("PRED ZERO        =", to_int(PRED(ZERO)), "  (floors at zero)")
print("SUB (from_int 5) THREE =", to_int(SUB(from_int(5))(THREE)))

print()
print("=== Fixed points: Y loops in an eager language, Z works ===")
Y = lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))
try:
    Y(lambda r: lambda n: 1 if n == 0 else n * r(n - 1))
    print("Y returned (unexpected)")
except RecursionError:
    print("Y(fact_gen) -> RecursionError: x(x) is evaluated before f is ever called")
fact = Z(lambda r: lambda n: 1 if n == 0 else n * r(n - 1))
print("factorial via Z, 0..6 =", [fact(n) for n in range(7)])
print("factorial via Z, 10   =", fact(10))
print("fib via Z, 0..10      =", [Z(lambda r: lambda n: n if n < 2 else r(n - 1) + r(n - 2))(n) for n in range(11)])

print()
print("=== Counting with numerals ===")
count_up = lambda n: [to_int(from_int(k)) for k in range(n + 1)]
print("count up to 5   =", count_up(5))
ns, cur = [], from_int(5)
while not to_bool(ISZERO(cur)):          # a Python loop driven by Church ISZERO and PRED
    ns.append(to_int(cur))
    cur = PRED(cur)
print("count down from 5 =", ns + [to_int(cur)])
COUNTDOWN = Z(lambda r: lambda n: IF(ISZERO(n))(lambda: [0])(lambda: [to_int(n)] + r(PRED(n)))())
print("count down with Z, no loop =", COUNTDOWN(from_int(4)))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

Expected output:

```text
=== Birds (combinators) ===
I 7            = 7
K 1 2          = 1
KI 1 2         = 2
M (lambda f: 'f applied to itself') = f applied to itself
B inc dbl 5    = 11   (inc (dbl 5))
B dbl inc 5    = 12   (dbl (inc 5)), order matters
C sub 1 10     = 9   (sub 10 1)
T 5 inc        = 6
V 1 2 K        = 1   (first of the pair)
V 1 2 KI       = 2   (second of the pair)
S K K 9        = 9   (S K K behaves as I)
C K 1 2        = 2   (C K behaves as KI)
B = S (K S) K  : True

=== Composition ===
compose(inc, dbl, inc)(5) = 13   (inc (dbl (inc 5)))
twice(dbl)(3)             = 12
M(twice)(dbl)(1)          = 16   (four doublings of 1)

=== Church booleans ===
NOT TRUE  = False
NOT FALSE = True
True  AND True  = True    True  OR True  = True
True  AND False = False   True  OR False = True
False AND True  = False   False OR True  = True
False AND False = False   False OR False = False
IF TRUE  'yes' 'no'  = yes
IF FALSE 'yes' 'no'  = no
lazy IF, the dead branch never runs: safe

=== Church numerals ===
ZERO..THREE      = [0, 1, 2, 3]
ADD TWO THREE    = 5
EXP TWO THREE    = 8   (2 to the 3)
ISZERO ZERO      = True
ISZERO THREE     = False
from_int(5)      = 5
THREE as a string of f's: fff

=== Pairs (the Vireo) and PRED ===
FST (PAIR 'left' 'right') = left
SND (PAIR 'left' 'right') = right
PRED THREE       = 2
PRED ZERO        = 0   (floors at zero)
SUB (from_int 5) THREE = 2

=== Fixed points: Y loops in an eager language, Z works ===
Y(fact_gen) -> RecursionError: x(x) is evaluated before f is ever called
factorial via Z, 0..6 = [1, 1, 2, 6, 24, 120, 720]
factorial via Z, 10   = 3628800
fib via Z, 0..10      = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]

=== Counting with numerals ===
count up to 5   = [0, 1, 2, 3, 4, 5]
count down from 5 = [5, 4, 3, 2, 1, 0]
count down with Z, no loop = [4, 3, 2, 1, 0]
```

## The Same Program in JavaScript

Line for line the same program, with arrow functions.  `x => y => x` is `K`.  The output is the same except for the names (`fromInt`) and the kind of error that plain `Y` raises (`RangeError`, a stack overflow).

```javascript
// lambda.js: the lambda calculus in JavaScript.  Run: node lambda.js
// Every function takes exactly one argument (curried), as in the calculus.
const log = (...a) => console.log(...a.map(x => (Array.isArray(x) ? "[" + x.join(", ") + "]" : x)));  // print arrays like Python lists

log("=== Birds (combinators) ===");
const I  = x => x;                          // Idiot:       I x = x
const K  = x => y => x;                     // Kestrel:     K x y = x
const KI = x => y => y;                     // Kite:        KI x y = y
const M  = f => f(f);                       // Mockingbird: M f = f f
const B  = f => g => x => f(g(x));          // Bluebird:    B f g x = f (g x)  (composition)
const C  = f => a => b => f(b)(a);          // Cardinal:    C f a b = f b a   (flip)
const T  = x => f => f(x);                  // Thrush:      T x f = f x
const V  = a => b => f => f(a)(b);          // Vireo:       V a b f = f a b   (pair)
const S  = f => g => x => f(x)(g(x));       // Starling:    S f g x = f x (g x)

const inc = n => n + 1;
const dbl = n => n * 2;
const sub = a => b => a - b;

log("I 7            =", I(7));
log("K 1 2          =", K(1)(2));
log("KI 1 2         =", KI(1)(2));
log("M (f => 'f applied to itself') =", M(f => "f applied to itself"));
log("B inc dbl 5    =", B(inc)(dbl)(5), "  (inc (dbl 5))");
log("B dbl inc 5    =", B(dbl)(inc)(5), "  (dbl (inc 5)), order matters");
log("C sub 1 10     =", C(sub)(1)(10), "  (sub 10 1)");
log("T 5 inc        =", T(5)(inc));
log("V 1 2 K        =", V(1)(2)(K), "  (first of the pair)");
log("V 1 2 KI       =", V(1)(2)(KI), "  (second of the pair)");
log("S K K 9        =", S(K)(K)(9), "  (S K K behaves as I)");
log("C K 1 2        =", C(K)(1)(2), "  (C K behaves as KI)");
log("B = S (K S) K  :", S(K(S))(K)(inc)(dbl)(5) === B(inc)(dbl)(5));

log("");
log("=== Composition ===");
const compose = (...fs) => fs.reduce((a, b) => B(a)(b));   // compose(f, g, h)(x) = f(g(h(x)))
log("compose(inc, dbl, inc)(5) =", compose(inc, dbl, inc)(5), "  (inc (dbl (inc 5)))");
const twice = f => B(f)(f);
log("twice(dbl)(3)             =", twice(dbl)(3));
log("M(twice)(dbl)(1)          =", M(twice)(dbl)(1), "  (four doublings of 1)");

log("");
log("=== Church booleans ===");
const TRUE  = K;
const FALSE = KI;
const NOT = b => b(FALSE)(TRUE);
const AND = p => q => p(q)(p);
const OR  = p => q => p(p)(q);
const IF  = b => t => e => b(t)(e);
const toBool = b => b(true)(false);
for (const [name, b] of [["TRUE", TRUE], ["FALSE", FALSE]])
  log(`NOT ${name.padEnd(5)} =`, toBool(NOT(b)));
for (const p of [TRUE, FALSE])
  for (const q of [TRUE, FALSE])
    log(`${String(toBool(p)).padEnd(5)} AND ${String(toBool(q)).padEnd(5)} = ${String(toBool(AND(p)(q))).padEnd(5)}   ` +
        `${String(toBool(p)).padEnd(5)} OR ${String(toBool(q)).padEnd(5)} = ${toBool(OR(p)(q))}`);
log("IF TRUE  'yes' 'no'  =", IF(TRUE)("yes")("no"));
log("IF FALSE 'yes' 'no'  =", IF(FALSE)("yes")("no"));
// JavaScript evaluates both arguments before the call, so IF needs thunks (() => ...) to be lazy.
log("lazy IF, the dead branch never runs:", IF(TRUE)(() => "safe")(() => { throw new Error("boom"); })());

log("");
log("=== Church numerals ===");
const ZERO  = f => x => x;
const SUCC  = n => f => x => f(n(f)(x));
const ONE   = SUCC(ZERO);
const TWO   = SUCC(ONE);
const THREE = SUCC(TWO);
const ADD   = m => n => f => x => m(f)(n(f)(x));
const EXP   = m => n => n(m);
const ISZERO = n => n(_ => FALSE)(TRUE);
const toInt   = n => n(k => k + 1)(0);
const fromInt = k => (k === 0 ? ZERO : SUCC(fromInt(k - 1)));
log("ZERO..THREE      =", [ZERO, ONE, TWO, THREE].map(toInt));
log("ADD TWO THREE    =", toInt(ADD(TWO)(THREE)));
log("EXP TWO THREE    =", toInt(EXP(TWO)(THREE)), "  (2 to the 3)");
log("ISZERO ZERO      =", toBool(ISZERO(ZERO)));
log("ISZERO THREE     =", toBool(ISZERO(THREE)));
log("fromInt(5)       =", toInt(fromInt(5)));
log("THREE as a string of f's:", THREE(s => s + "f")(""));

log("");
log("=== Pairs (the Vireo) and PRED ===");
const PAIR = V;
const FST  = p => p(TRUE);
const SND  = p => p(FALSE);
const p = PAIR("left")("right");
log("FST (PAIR 'left' 'right') =", FST(p));
log("SND (PAIR 'left' 'right') =", SND(p));
const SHIFT = p => PAIR(SUCC(FST(p)))(FST(p));      // (a, b) -> (a + 1, a)
const PRED  = n => SND(n(SHIFT)(PAIR(ZERO)(ZERO)));
const SUB   = m => n => n(PRED)(m);
log("PRED THREE       =", toInt(PRED(THREE)));
log("PRED ZERO        =", toInt(PRED(ZERO)), "  (floors at zero)");
log("SUB (fromInt 5) THREE =", toInt(SUB(fromInt(5))(THREE)));

log("");
log("=== Fixed points: Y loops in an eager language, Z works ===");
const Y = f => (x => f(x(x)))(x => f(x(x)));
const Z = f => (x => f(v => x(x)(v)))(x => f(v => x(x)(v)));
try {
  Y(r => n => (n === 0 ? 1 : n * r(n - 1)));
  log("Y returned (unexpected)");
} catch (e) {
  log(`Y(factGen) -> ${e.name}: x(x) is evaluated before f is ever called`);
}
const fact = Z(r => n => (n === 0 ? 1 : n * r(n - 1)));
log("factorial via Z, 0..6 =", [0, 1, 2, 3, 4, 5, 6].map(fact));
log("factorial via Z, 10   =", fact(10));
const fib = Z(r => n => (n < 2 ? n : r(n - 1) + r(n - 2)));
log("fib via Z, 0..10      =", [...Array(11).keys()].map(fib));

log("");
log("=== Counting with numerals ===");
const countUp = n => [...Array(n + 1).keys()].map(k => toInt(fromInt(k)));
log("count up to 5   =", countUp(5));
const ns = [];
let cur = fromInt(5);
while (!toBool(ISZERO(cur))) {          // a JS loop driven by Church ISZERO and PRED
  ns.push(toInt(cur));
  cur = PRED(cur);
}
log("count down from 5 =", [...ns, toInt(cur)]);
const COUNTDOWN = Z(r => n => IF(ISZERO(n))(() => [0])(() => [toInt(n), ...r(PRED(n))])());
log("count down with Z, no loop =", COUNTDOWN(fromInt(4)));
```
<script>
@input
</script>

Expected output:

```text
=== Birds (combinators) ===
I 7            = 7
K 1 2          = 1
KI 1 2         = 2
M (f => 'f applied to itself') = f applied to itself
B inc dbl 5    = 11   (inc (dbl 5))
B dbl inc 5    = 12   (dbl (inc 5)), order matters
C sub 1 10     = 9   (sub 10 1)
T 5 inc        = 6
V 1 2 K        = 1   (first of the pair)
V 1 2 KI       = 2   (second of the pair)
S K K 9        = 9   (S K K behaves as I)
C K 1 2        = 2   (C K behaves as KI)
B = S (K S) K  : true

=== Composition ===
compose(inc, dbl, inc)(5) = 13   (inc (dbl (inc 5)))
twice(dbl)(3)             = 12
M(twice)(dbl)(1)          = 16   (four doublings of 1)

=== Church booleans ===
NOT TRUE  = false
NOT FALSE = true
true  AND true  = true    true  OR true  = true
true  AND false = false   true  OR false = true
false AND true  = false   false OR true  = true
false AND false = false   false OR false = false
IF TRUE  'yes' 'no'  = yes
IF FALSE 'yes' 'no'  = no
lazy IF, the dead branch never runs: safe

=== Church numerals ===
ZERO..THREE      = [0, 1, 2, 3]
ADD TWO THREE    = 5
EXP TWO THREE    = 8   (2 to the 3)
ISZERO ZERO      = true
ISZERO THREE     = false
fromInt(5)       = 5
THREE as a string of f's: fff

=== Pairs (the Vireo) and PRED ===
FST (PAIR 'left' 'right') = left
SND (PAIR 'left' 'right') = right
PRED THREE       = 2
PRED ZERO        = 0   (floors at zero)
SUB (fromInt 5) THREE = 2

=== Fixed points: Y loops in an eager language, Z works ===
Y(factGen) -> RangeError: x(x) is evaluated before f is ever called
factorial via Z, 0..6 = [1, 1, 2, 6, 24, 120, 720]
factorial via Z, 10   = 3628800
fib via Z, 0..10      = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]

=== Counting with numerals ===
count up to 5   = [0, 1, 2, 3, 4, 5]
count down from 5 = [5, 4, 3, 2, 1, 0]
count down with Z, no loop = [4, 3, 2, 1, 0]
```

### Reading the Code

- A bird is a one-line function.  `B = f => g => x => f(g(x))` is composition, `C` flips the order of two arguments, `T` hands a value to a function, and `V` stores two values until it is told what to do with them (`FST` and `SND` are `V` handed `TRUE` or `FALSE`).
- A numeral is a repeat count.  `THREE(s => s + "f")("")` prints `fff` because `THREE` applies its first argument three times.  `EXP` is just `n(m)`: apply a numeral to a numeral.
- `PRED` uses a pair that lags one step behind: `SHIFT` turns `(a, b)` into `(a + 1, a)`.  Applying it `n` times to `(0, 0)` and taking the second half gives `n - 1`.
- `Y` calls `x(x)` before `f` ever runs, so it never gets to the base case.  `Z` wraps the self-application in `v => x(x)(v)`, which waits until the function is actually called.

### Critical Thinking Questions

> **CTQ 10.1** `IF(TRUE)("yes")("no")` works, but `IF(TRUE)(f())(g())` runs both `f` and `g`.  Why, and what does wrapping each branch in a function change?

> **CTQ 10.2** `S(K)(K)(9)` returns `9`.  Reduce `S K K x` by hand, one step per line, and say which bird it equals.

> **CTQ 10.3** In the counting-down example, `PRED` of `ZERO` returns `ZERO`.  Why does the pair trick floor at zero instead of failing?

### Try It Yourself

```python
# Start from the Python program above.

# TODO 1: write DOUBLE using only SUCC and a numeral (hint: DOUBLE n applies SUCC twice per step, or use ADD n n).
# TODO 2: print the numeral for 2 to the 4th power, and check it against 16.
# TODO 3: write COUNTDOWN for a numeral without a Python loop, using Z and PRED, that returns a list.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

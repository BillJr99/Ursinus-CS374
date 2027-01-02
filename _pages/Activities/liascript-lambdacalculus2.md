<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Lambda Calculus II: Church Encodings and Combinators

## Learning Goals

By the end of this activity, you will be able to:

- Define and reduce I, K, KI, C, S by hand and in Python
- Encode booleans as Church terms; write `AND`/`OR`/`NOT`/`IF-THEN-ELSE` with only application
- Encode numbers as Church numerals; reduce successor, addition, multiplication, exponentiation
- Name closed combinators permanently; connect to referential transparency
- Trace a Church-notation expression to normal form
- Derive a fixed-point combinator two ways: refactor a self-applying factorial until machinery separates from logic, and solve $\textbf{Y}\, f = f\, (\textbf{Y}\, f)$ algebraically
- Put recursive functions in generator form, taking the rest of the recursion as a parameter

> **Before You Begin**
>
> This activity builds on **Lambda Calculus I**:
>
> - Read and write lambdas (e.g., `λx.λy. x`)
> - Beta-reduce step by step
> - Tell free from bound variables
> - Apply curried functions
> - Read/write Python functions returning inner functions
>
> Review [Lambda Calculus I](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus1.md) first if shaky.

---

The lambda calculus has no numbers, booleans, or if-statements, yet everything computable builds from functions alone.  Following Lebec's "A Flock of Functions" (our companion reading), build Church's encoding from scratch in Python: combinators, booleans, numerals and arithmetic, then recursion with no names; check each by hand and run it.

---

## Directions and Group Roles

Work in your POGIL team with rotated roles.  Whiteboard day: verify every equality.  The Recorder posts answers; the Presenter reports disagreements.  After class, answer the reflective prompt.

## How Today Runs

Whiteboard reductions; keep Python checks quick; finish Parts II and III, the lab's hand reductions.

| Segment | What your team does |
|---------|---------------------|
| Roles and whiteboard rules | Rotate roles; agree who verifies each reduction before it counts |
| Parts I and II: Combinators and Church Booleans | Answer CTQ 1.1, run the boolean cell, and reduce CTQs 2.1-2.3 at the board |
| Part III: Numbers as Repetition | Reduce `SUCC TWO` and `PLUS TWO THREE` together, run the encodings, and answer CTQs 3.1-3.3 |
| Part IV: Recursion Without Names | Walk Steps 0 through 5, run Model 4, and answer CTQ 4.1 |
| Parser check-in | Bring one question about Parts 2 and 3 of the Parser: Bison conflicts, `%left`, and variables |


## Finishing the Lambda Calculus: From Numerals to Factorial, Exactly

We stopped partway through Church numerals.  The class builds the encodings; the [Lambda Calculus Reducer](https://www.billmongan.com/Ursinus-CS374/Tutorials/LambdaCalculusReducer) tutorial works the longer derivations step by step, and the lab asks you to reduce them by hand.

| Result | Where it lives |
|---|---|
| `ZERO` through `THREE`, `SUCC ONE = TWO`, `SUCC TWO = THREE` | Part III, section 3 |
| `PLUS`, `MULT`, `ISZERO`, `POW` derivations | Lambda Calculus Reducer tutorial |
| `PRED`, `SUB`, `Y`/`Z`, factorial | Lambda Calculus Reducer tutorial and the lambda lab |

How to read the derivations:

- `=` unfolds or folds a name; `->β` is one beta step, substitution on the right.
- "thrown away": unused parameter, so the argument disappears unreduced.
- `->>`: cites a result proved fully in another block.

---

# Part I: The Flock

## 1.  Combinators: Closed Terms with Names

A **combinator** is a closed lambda term: same meaning everywhere, safe to name.  The famous ones have bird names, from Raymond Smullyan's puzzle book:

$$
\textbf{I} = \lambda x.\, x \quad \text{(Identity, the Idiot bird)}
$$
$$
\textbf{K} = \lambda x. \lambda y.\, x \quad \text{(the Kestrel: constant-maker)}
$$
**Build KI (the Kite) as K I** (contract only the marked `⟦ ⟧` per `->β` line).

```text
    K I
=   ⟦(λx.λy.x) (λx.x)⟧   unfold K and I
->β λy.λx.x                x := (λx.x)
=α  λa.λb.b                rename the outer y to a and the inner x to b
=   KI                     name the resulting selector
```

The remaining lambda ignores its input, returning the identity that returns the second input:

```text
    KI a b
=   ⟦(λx.λy.y) a⟧ b   unfold KI
->β ⟦(λy.y) b⟧        x := a, thrown away
->β b                  y := b
```

From here on, a Python `assert` follows each derivation (same code in [`files/examples/lambda/church.py`](https://www.billmongan.com/Ursinus-CS374/files/examples/lambda/church.py)).

**In Python:**

<!-- church-py: k-i -->
```python
# K I ->β λy.λx.x =α KI, and KI a b ->> b
I = lambda x: x
K = lambda x: lambda y: x
KI = K(I)
assert KI("a") is I
assert KI("a")("b") == "b"
```

$$
\textbf{C} = \lambda f. \lambda a. \lambda b.\, f\, b\, a \quad \text{(Cardinal: flips arguments)}
$$
$$
\textbf{S} = \lambda f. \lambda g. \lambda x.\, f\, x\, (g\, x) \quad \text{(Starling: hands one argument to two functions)}
$$

`K` selects first, `KI` second: in Part II they are TRUE and FALSE.


---

## Model 1: Combinators as Birds

### Critical Thinking Questions

> **CTQ 1.1** Verify by reduction that $\textbf{C}\, \textbf{K}\, A\, B$ is $\textbf{KI}\, A\, B$ (the Cardinal of the Kestrel is the Kite).

> **CTQ 1.2** Write each combinator as a Python lambda; verify question 1 running strings $A$ and $B$.

> **CTQ 1.3** Why must a combinator have no free variables to deserve a permanent name?  Connect to functional-module purity: a closed term can be replaced by its name anywhere without changing the program's meaning (referential transparency).

> **CTQ 1.4** Reduce $\textbf{S}\, \textbf{K}\, \textbf{K}\, A$ to $\textbf{I}\, A$; add `S` to the CTQ 1.2 lambdas and check in Python.  Must a language build in **I**?

After the hand reductions, compare the same inputs in Python: the output checks results, not steps.

```python
I = lambda x: x
K = lambda x: lambda y: x
KI = K(I)
C = lambda f: lambda a: lambda b: f(b)(a)
S = lambda f: lambda g: lambda x: f(x)(g(x))
a, b = "A", "B"

print("C K A B:", C(K)(a)(b), "| KI A B:", KI(a)(b))
print("S K K A:", S(K)(K)(a), "| I A:", I(a))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

```text
C K A B: B | KI A B: B
S K K A: A | I A: A
```

**In Python:**

<!-- church-py: c-and-s -->
```python
# C K A B = KI A B, and S K K A = I A
C = lambda f: lambda a: lambda b: f(b)(a)
S = lambda f: lambda g: lambda x: f(x)(g(x))
assert C(K)("A")("B") == KI("A")("B") == "B"
assert S(K)(K)("A") == I("A") == "A"
```

---

# Part II: Truth, Built from Selection

> **Intuition before booleans:** An `if` selects one of two, so booleans are selectors: TRUE keeps the first, FALSE the second.  If/then/else is application: `b(then)(else)` picks.

## 2.  Church Booleans

A **Church boolean** is a truth value: a two-argument function returning one.  Both selectors are above:

$$
\textbf{TRUE} = \textbf{K} = \lambda x. \lambda y.\, x \qquad \textbf{FALSE} = \textbf{KI} = \lambda x. \lambda y.\, y
$$

Here `if b then t else e` is $b\, t\, e$.  An operator decides the first boolean's selection:

$$
\textbf{NOT} = \lambda b.\, b\, \textbf{FALSE}\, \textbf{TRUE} \qquad
\textbf{AND} = \lambda p. \lambda q.\, p\, q\, p \qquad
\textbf{OR} = \lambda p. \lambda q.\, p\, p\, q
$$

| Operator | If `p` is TRUE, select the first candidate | If `p` is FALSE, select the second candidate |
|---|---|---|
| `AND p q = p q p` | `q` | `p` (FALSE) |
| `OR p q = p p q` | `p` (TRUE) | `q` |

**Why these shapes.**  A boolean chooses one of two; the unused candidate stays out.  NOT keeps the opposite pair, AND lets `p` choose between `q` and itself, and OR mirrors it.


**Predict:** in `p q p` with `p` FALSE, which of `p`, `q` is never looked at?

    [[?]] Hint: `q` (FALSE keeps `p`).

**In Python:**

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

> **Watch out!**  A Python `lambda` returns a single expression, so Church terms need currying (`lambda x: lambda y: x`, not `lambda x,y: x`): the first call returns a function taking `b`.

**Step-by-step reduction: NOT TRUE**

<!-- run: id=cs374-liascript-lambdacalculus2-11 viz=lambda lang=lambda -->
```
NOT TRUE
= (λb. b FALSE TRUE) (λx.λy. x)
->β (λx.λy. x) FALSE TRUE
->β (λy. FALSE) TRUE
->β FALSE  OK
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-11) <!-- code-viz link -->

**In Python:**

<!-- church-py: not-true -->
```python
# NOT TRUE ->> FALSE
assert to_bool(NOT(TRUE)) is False
```

**Step-by-step reduction: AND TRUE FALSE**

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-12) <!-- code-viz link -->

**In Python:**

<!-- church-py: and-true-false -->
```python
# AND TRUE FALSE ->> FALSE
assert to_bool(AND(TRUE)(FALSE)) is False
```

### Church Booleans: Runnable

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-2) <!-- code-viz link -->

---

## Model 2: Prove the Logic

### Critical Thinking Questions

> **CTQ 2.1** Reduce $\textbf{NOT}\, \textbf{TRUE}$ to $\textbf{FALSE}$ (substitute, then let TRUE select).  The trace above is a guide; show every substitution in your own.

> **CTQ 2.2** Reduce $\textbf{AND}\, \textbf{TRUE}\, \textbf{FALSE}$ (trace above).  In one sentence: when "whatever q is," and when "p itself"?

> **CTQ 2.3** Under normal order, $\textbf{AND}$ never reduces $q$ when $p$ is FALSE.  Which Scheme `and` is that?  Would an ordinary call skip its second argument?

> **CTQ 2.4** Does $\textbf{C}$ flip a Church boolean's selections?  Reduce $\textbf{C}\, \textbf{TRUE}\, A\, B$ against $\textbf{FALSE}\, A\, B$.

Normal order discards arguments before they run. Python and Scheme evaluate both first, so wrap a delayed branch in a zero-argument function; call only the one returned.

---

# Part III: Numbers as Repetition

> **Intuition before numerals:** zero is "apply `f` zero times"; one is "apply `f` once"; N is "apply `f` N times"; addition is "apply `f` m+n times": the number is the count; no digits are stored.

## 3.  Church Numerals

A **Church numeral** encodes the number $n$ as applying a function $n$ times:

$$
\textbf{0} = \lambda f. \lambda x.\, x \qquad
\textbf{1} = \lambda f. \lambda x.\, f\, x \qquad
\textbf{2} = \lambda f. \lambda x.\, f\, (f\, x) \qquad
\textbf{3} = \lambda f. \lambda x.\, f\, (f\, (f\, x))
$$

Calculus I's `twice` was $\textbf{2}$; arithmetic composes repetitions:

$$
\textbf{SUCC} = \lambda n. \lambda f. \lambda x.\, f\, (n\, f\, x) \qquad
\textbf{PLUS} = \lambda m. \lambda n. \lambda f. \lambda x.\, m\, f\, (n\, f\, x) \qquad
\textbf{MULT} = \lambda m. \lambda n.\, m\, (\textbf{PLUS}\, n)\, \textbf{0}
$$

`ADD` is another name for `PLUS`: `f` `n` times to `x`, then `m` more (the lab challenge asks for a shorter multiplication).

**In Python:**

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

Hand a numeral `g` and start `a`: `ZERO` drops `g`, `TWO` applies it twice:

```text
    ZERO g a
=   ⟦(λf.λx.x) g⟧ a   unfold ZERO
->β ⟦(λx.x) a⟧        f := g, thrown away
->β a                  x := a
```

```text
    TWO g a
=   ⟦(λf.λx.f (f x)) g⟧ a   unfold TWO
->β ⟦(λx.g (g x)) a⟧        f := g
->β g (g a)                  x := a
```

**In Python:**

<!-- church-py: zero-and-two-applied -->
```python
# ZERO g a ->> a and TWO g a ->> g (g a)
g = lambda s: "g(" + s + ")"     # a stand-in for the free g that shows each call
assert ZERO(g)("a") == "a"
assert TWO(g)("a") == "g(g(a))"
```

`church_to_int` hands the numeral "add one" and start `0`.

### Reading a Numeral: Repeated Application and Currying

Every numeral has shape $n = \lambda f.\lambda x.\, f^{n}(x)$: `THREE f x` is `(THREE f) x`, a function returning a function:

| Expression | What it is | Python |
|------------|------------|--------|
| `THREE` | a function waiting for `f` | `THREE` |
| `THREE f` | an intermediate function, $\lambda x.\, f^{3}(x)$, waiting for `x` | `THREE(increment)` |
| `THREE f x` | a value, $f^{3}(x)$ | `THREE(increment)(0)` |

Each call binds one parameter; a free `y` renames first, giving `λz.y`.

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

Partial application is the same idea: `ADD(TWO)` waits for its second numeral:

<!-- church-py: partial-application -->
```python
# ADD(TWO) and MULT(THREE) are partial applications: each is still a function until it gets its second numeral.
add_two = ADD(TWO)
assert callable(add_two) and to_int(add_two(THREE)) == 5
times_three = MULT(THREE)
assert callable(times_three) and to_int(times_three(TWO)) == 6
```

**CTQ 3.0** (predict first).  `THREE(increment)`: number or function?  What does `ADD(TWO)` return, and what is still missing before it is a number?

    [[?]] Hint: both are functions: `THREE(increment)` awaits a start, `ADD(TWO)` a second numeral.

**Why a numeral takes `f` and `x`.**  A number is a count held by repeating: a function takes what it repeats and a start, then repeats.  Build `TWO` piece by piece:

```text
x                  the starting value, with nothing applied yet
f x                apply f once
f (f x)            apply f twice: the outer f receives the result of the inner f
λx. f (f x)        x is the starting value, so it becomes a parameter
λf.λx. f (f x)     f is the thing being repeated, so it becomes the outer parameter
```

`f` comes first: `TWO f` awaits a start meaning "do `f` twice"; `x` ends the chain.  Every numeral takes both, so `ZERO` keeps an unused `f`.

**Building SUCC.**  The successor of `n` adds one `f`: the old chain, plus one link.

```text
n                      the numeral we start from
n f x                  n given the same f and x: the old chain of n links ending in x
f (n f x)              one more f wrapped around the outside: n + 1 links
λx. f (n f x)          x is the starting value of the new chain
λf.λx. f (n f x)       f is the thing being repeated
λn.λf.λx. f (n f x)    n is the numeral we are adding one to
```


**SUCC ONE reduces to TWO.**  Unfold `ONE` with `g` and `y`, unlike `SUCC`'s `f` and `x`:

```text
    SUCC ONE
=   ⟦(λn.λf.λx.f (n f x)) ONE⟧   unfold SUCC
->β λf.λx.f (ONE f x)             n := ONE
=   λf.λx.f (⟦(λg.λy.g y) f⟧ x)   unfold ONE with bound names g and y
->β λf.λx.f ⟦(λy.f y) x⟧          g := f
->β λf.λx.f (f x)                 y := x
=   TWO                           fold TWO
```

**In Python:**

<!-- church-py: succ-one -->
```python
# SUCC ONE ->> TWO
assert to_int(SUCC(ONE)) == 2
assert SUCC(ONE)(g)("a") == TWO(g)("a") == "g(g(a))"
```

**Step-by-step reduction: SUCC TWO reduces to THREE**

<!-- run: id=cs374-liascript-lambdacalculus2-13 viz=lambda lang=lambda -->
```
SUCC TWO
= (λn.λf.λx. f (n f x)) (λf.λx. f (f x))
->β λf.λx. f ((λf.λx. f (f x)) f x)
->β λf.λx. f ((λx. f (f x)) x)
->β λf.λx. f (f (f x))
= THREE  OK
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-13) <!-- code-viz link -->

The same trace with substitutions labeled:

```text
    SUCC TWO
=   ⟦(λn.λf.λx.f (n f x)) TWO⟧                unfold SUCC
->β λf.λx.f (TWO f x)                           n := TWO
=   λf.λx.f (⟦(λg.λy.g (g y)) f⟧ x)           unfold TWO with bound names g and y
->β λf.λx.f ⟦(λy.f (f y)) x⟧                   g := f
->β λf.λx.f (f (f x))                           y := x
=   THREE                                      fold THREE
```

**In Python:**

<!-- church-py: succ-two -->
```python
# SUCC TWO ->> THREE
assert to_int(SUCC(TWO)) == 3
```

**Why SUCC works:** `SUCC n` adds one `f` to `n`: $f^{n+1}(x) = f\,(n\, f\, x)$:

```text
THREE       f -> f -> f -> x          three links
SUCC THREE  f -> f -> f -> f -> x     the same chain with one new f on the front
```

### Worked: PLUS, One Redex per Line

**Building ADD.**  Join chains: `m` links atop `n` links.

```text
n f x                    the n links of the second numeral, ending at x
m f (n f x)              m more links on top: m's chain starts from the end of n's chain
λx. m f (n f x)          x is the starting value
λf.λx. m f (n f x)       f is the thing being repeated
λn.λf.λx. m f (n f x)    n is the second numeral
λm.λn.λf.λx. m f (n f x) m is the first numeral
```

*Why `f` and `x`?*  `ADD` returns a numeral; numerals need both.  *Why does each numeral get the original `f`?*  The joined chain is all the same links.  *Why is `x` only innermost?*  One start: `n f x` starts `m`'s links.

**Predict:** in `m f (n f x)`, `m`'s or `n`'s links sit closest to `x`?

    [[?]] Hint: `n`'s (built first, on `x`).

**Addition.** `ADD TWO THREE` gives `λf.λx.TWO f (THREE f x)`; reduce `TWO` first: two `f`s from `TWO` land around three from `THREE`:

```text
    ADD TWO THREE
=   ⟦(λm.λn.λf.λx.m f (n f x)) TWO⟧ THREE   unfold ADD
->β ⟦(λn.λf.λx.TWO f (n f x)) THREE⟧        m := TWO
->β λf.λx.TWO f (THREE f x)                  n := THREE
=   λf.λx.⟦(λg.λy.g (g y)) f⟧ (THREE f x)   unfold TWO
->β λf.λx.⟦(λy.f (f y)) (THREE f x)⟧        g := f
->β λf.λx.f (f (THREE f x))                  y := (THREE f x)
=   λf.λx.f (f (⟦(λg.λy.g (g (g y))) f⟧ x))   unfold THREE
->β λf.λx.f (f ⟦(λy.f (f (f y))) x⟧)          g := f
->β λf.λx.f (f (f (f (f x))))                  y := x
```

**Why ADD works.**  Run `n`'s, then `m`'s ($f^{m+n}(x) = m\, f\, (n\, f\, x)$): both numerals get the original `f`, joining the chains:

```text
TWO    f -> f -> x
THREE  f -> f -> f -> x
ADD    f -> f -> f -> f -> f -> x     TWO's two f's sit on top of THREE's three
```

**Decode helper: peek inside a Church numeral.**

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-4) <!-- code-viz link -->

The helper feeds the numeral Python's successor, seed 0.

---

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-5) <!-- code-viz link -->

## Model 3: Interrogate the Encodings

### Critical Thinking Questions

> **CTQ 3.1** `church_to_int` hands a numeral the machine-integer successor and seed 0.  Why, in one sentence beginning "A Church numeral n is..."?

> **CTQ 3.2** Reduce $\textbf{SUCC}\; \textbf{3}$ by hand to $\textbf{4}$ (two or three steps).  The `SUCC TWO` trace above is a model; repeat one numeral up.

> **CTQ 3.3** Verify in code that $\textbf{MULT}\, \textbf{2}\, \textbf{3}$ and $\textbf{PLUS}\, \textbf{3}\, \textbf{3}$ decode equally.  Then explain this MULT: what is `PLUS(n)`, and what does `m` do to that?

> **CTQ 3.4** Where is the data?  A Church numeral stores no digits.  Connect to homoiconicity week and "data is frozen behavior."

Under Church encoding, `b(t)(e)` with Church boolean `b` implements if-then-else because:

[( )] Python evaluates booleans specially
[(X)] TRUE and FALSE are themselves selector functions returning their first and second arguments respectively
[( )] The lambda calculus has a built-in conditional form
[( )] t and e must be numerals

---

# Part IV: Recursion Without Names

## 4.  The Problem: A Lambda Has No Name to Call

A nameless lambda cannot call itself: `sumlist` recurses only because its name was bound before the body ran.  The pure calculus has no `define`.

State the goal first: a **fixed point** of $f$ is $v$ with $f\, v = v$; we want a $\textbf{Y}$ finding one for every $f$:

$$
\textbf{Y}\, f \;=_\beta\; f\, (\textbf{Y}\, f)
$$

This is the **fixed-point equation**; a term satisfying it is a **fixed-point combinator**.  Read it as a promise: $f$, handed "the rest of the recursion," builds one more layer; $\textbf{Y}\, f$ is that definition unrolled.

We build that term from an unwritable factorial, one problem at a time.

> **Watch out!**  Nothing here defines recursion via recursion: every step is beta reduction.  If a step feels circular, find the repeated subterm's source: substituted, never called by name.

---

## 5.  Deriving the Combinator One Step at a Time

### Step 0: The Term You Cannot Write

The factorial you want (Part III encodings, `PRED` from pairs)

$$
\text{FACT} = \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, (\;???\;(\text{PRED}\, n)))
$$

Piece by piece: `λn` is the target.  `IF (ISZERO n)` asks "are we at the bottom?" (`\overline{1}`, since $0! = 1$), else `MULT n (...)` recurses smaller via `PRED n`.

The whole exercise is that box: Scheme's `define` puts `FACT` there first, but here nothing recurses, so a lambda reaches only its arguments.

### Step 1: Hand the Function a Copy of Itself

If a function cannot reach itself, hand it itself: add a parameter; pass the whole term in as an argument:

$$
F = \lambda \textit{self}.\, \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, ((\textit{self}\ \textit{self})\, (\text{PRED}\, n)))
$$

Note: the recursive call is $(\textit{self}\ \textit{self})$ ($\textit{self}$ still awaits its copy); start $F$ with $F\, F$, not a number.

Watch recursion appear out of pure substitution:

```
F F 3
= (λself. λn. IF (ISZERO n) 1 (MULT n ((self self) (PRED n)))) F 3
->β (λn. IF (ISZERO n) 1 (MULT n ((F F) (PRED n)))) 3      <- self := F
->β IF (ISZERO 3) 1 (MULT 3 ((F F) 2))
->β MULT 3 ((F F) 2)                                        <- (F F) again: back where we began
->β MULT 3 (MULT 2 ((F F) 1))
->β MULT 3 (MULT 2 (MULT 1 ((F F) 0)))
->β MULT 3 (MULT 2 (MULT 1 1))                              <- ISZERO 0 selects the base case
=  6                                                        OK
```

Python evaluates every argument before calling, so each branch goes in as a thunk (`lambda: ...`) for `IF` to select.  Without thunks, `F(F)(THREE)` would recurse even at `ZERO` and never stop.

That is a nameless working recursive factorial; the rest is refactoring.

### Step 2: Hide the Self-Application Behind a Name

The body of $F$ says $(\textit{self}\ \textit{self})$ where a reader wants "factorial of".  Bind the plumbing locally (`let` is only an applied lambda):

$$
F = \lambda \textit{self}.\, \underbrace{(\lambda \textit{rec}.\, \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, (\textit{rec}\, (\text{PRED}\, n))))}_{\text{clean: this is just factorial}}\, \underbrace{(\lambda v.\, ((\textit{self}\ \textit{self})\, v))}_{\text{the plumbing}}
$$

The underbraced left half reads like factorial with helper $\textit{rec}$; the right half is the self-application, wrapped in $\lambda v$ to travel instead of running.  Remember that wrapper: Step 5 throws it away (section 12 shows it mattered).

### Step 3: Lift the Logic Out

The clean half lacks $\textit{self}$; pull it out and name it:

$$
G = \lambda \textit{rec}.\, \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, (\textit{rec}\, (\text{PRED}\, n)))
$$

$$
F = \lambda \textit{self}.\, G\, (\lambda v.\, ((\textit{self}\ \textit{self})\, v))
\qquad\qquad
\text{FACT} = F\, F
$$

$G$ is the **generator**: takes "the rest of the recursion", names nothing itself.  Not recursive, just calling what it is handed; every recursive function fits.

### Step 4: Abstract Over the Generator

$F$ mentions $G$ only because we typed it there.  Nothing about $F$ is factorial-specific: make $G$ a parameter, inline $F$ into $F\, F$:

$$
\textbf{Z} = \lambda f.\, (\lambda x.\, f\, (\lambda v.\, ((x\, x)\, v)))\, (\lambda x.\, f\, (\lambda v.\, ((x\, x)\, v)))
$$

Now $\text{FACT} = \textbf{Z}\, G$: hand this closed combinator any generator, get back its recursive function.

Reading `Z` outside in: `f` is the generator; the two halves are the same function applied to itself (the $F\, F$ of Step 1).  `x` is `self`, rebuilding the machine each `x x`; `v` delays the number for `f`'s call.

### Step 5: Strip the Delay

Unexplained: $\lambda v.\, ((x\, x)\, v)$ passes its argument on.  When $v$ is not free in $M$, $\lambda v.\, (M\, v)$ and $M$ match: the **eta rule**, so delete the wrapper:

$$
\textbf{Y} = \lambda f.\, (\lambda x.\, f\, (x\, x))\, (\lambda x.\, f\, (x\, x))
$$

That is the Y combinator, left when the scaffolding came off: $\textbf{Y}$ is $\textbf{Z}$ minus one eta-expansion; section 12 covers where undoing it is a catastrophe.

In Python, `Y` loops forever: call-by-value evaluates `x(x)` before `f` runs, needing `x(x)` again, until a `RecursionError` (section 12 explains why; `Z` does not).

---

## Model 4: The Five Steps, Running

Every step above runs: watch the machinery separate from the factorial, one `print` each.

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus2-7) <!-- code-viz link -->

### Critical Thinking Questions

> **CTQ 4.1** Continue Step 1's `F F 3` for `F F 4`, writing every substitution.  At which arrow does `(F F)` reappear, and what if `ISZERO` never selects?

> **CTQ 4.2** Step 2's halves are "clean" and "plumbing."  Circle every $\textit{self}$ in Step 2's term.  How many in the clean half, and why does that allow Step 3?

> **CTQ 4.3** Write `sum_gen` for Scheme lists like `fact_gen` (`null?`, `car`, `cdr`).  Then say in one sentence what `rec` stands in for.

---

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

## Reflection Prompt

In your notebook: numbers, booleans, pairs, and conditionals all dissolved into functions today.  Does anything in computing now seem irreducibly data to you, or is it functions all the way down?  Defend your answer with one example, knowing that your team's language will choose what to make primitive.

---

## 10.  Further Reading

- Gabriel Lebec, ["Lambda as JS, or A Flock of Functions"](https://speakerdeck.com/glebec/lambda-as-js-or-a-flock-of-functions-combinators-lambda-calculus-and-church-encodings-in-javascript): the companion talk; every Python cell in Parts I through IV mirrors one of its sections.
- [Lambda-Py / pycombinator](https://finsberg.github.io/pycombinator/docs/lambda-talk.html): run every Church encoding interactively.
- Raymond Smullyan, *To Mock a Mockingbird* (1985): the combinator birds.
- [Build a Lambda Calculus Reducer](https://www.billmongan.com/Ursinus-CS374/Tutorials/LambdaCalculusReducer): builds the Part IV derivation in Python and checks hand reductions mechanically.

## Going Further (at home)

The core lesson above stands on its own.  Two self-paced tutorials extend today's mechanism into runtime territory that feeds the team project:

- [Coroutines and Generators: Pausable Computation](https://www.billmongan.com/Ursinus-CS374/Tutorials/CoroutinesAndGenerators): how `yield` freezes a stack frame, how `async`/`await` desugars to a state machine, and how to add generator objects to your interpreter
- [Error Handling: From Return Codes to Algebraic Effects](https://www.billmongan.com/Ursinus-CS374/Tutorials/ErrorHandling): return codes, exceptions, Option/Maybe, Result/Either, and designing error propagation for your interpreter

---







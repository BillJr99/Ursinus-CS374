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

## Learning Goals

By the end of this activity, you will be able to:

- Define and reduce the named combinators I, K, KI, C, and S as pure lambda terms, and check their behavior by hand reduction and by running Python
- Encode booleans as lambda terms (Church booleans) and write `AND`, `OR`, `NOT`, and `IF-THEN-ELSE` using only function application
- Encode natural numbers as Church numerals and reduce successor, addition, multiplication, and exponentiation
- Show that every combinator with no free variables can be given a permanent name, and connect this to referential transparency
- Trace the full reduction of an arithmetic expression written in Church numeral notation to its normal form
- Derive a fixed-point combinator twice: once by refactoring a self-applying factorial until the machinery separates from the logic, and once algebraically by solving $\textbf{Y}\, f = f\, (\textbf{Y}\, f)$ for a self-application
- Put any recursive function into generator form, so it takes the rest of the recursion as a parameter instead of calling itself by name

> **Before You Begin**
>
> This activity builds directly on **Lambda Calculus I**.  Before you start, you should be comfortable with:
>
> - Writing and reading lambda expressions (e.g., `λx.λy. x`)
> - Performing beta reduction step by step
> - Telling free variables from bound variables
> - Applying multi-argument (curried) functions
> - Reading and writing Python functions that define and return inner functions
>
> If any of those feel shaky, review the [Lambda Calculus I activity](liascript-lambdacalculus1.md) before continuing.

---

Everything you need to compute can be built from functions alone.  The lambda calculus has no numbers, no booleans, and no if-statements.  Alonzo Church showed that you can encode all of them as pure lambda terms, and today you build that encoding from scratch in Python.  We follow the same path as Gabriel Lebec's talk "A Flock of Functions" (our companion reading, in JavaScript): named combinators, then Church booleans, then Church numerals and arithmetic, then recursion with no names at all.  You check each construction twice, once by hand and once by running it.


---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Whiteboard day again: every claimed equality gets a stepwise reduction or a Python check, verified by a teammate.  The Recorder posts your answers to the Class Activity Questions discussion board, and the Presenter reports out wherever you disagreed or found another approach.  After class, please respond to the reflective prompt on your own in your notebook.

## How Today Runs

The reductions happen on the whiteboard, and the Python checks stay quick.  Parts II and III are the material the Lambda Calculus lab asks you to reduce by hand, so make sure your team finishes them.

| Segment | What your team does |
|---------|---------------------|
| Roles and whiteboard rules | Rotate roles; agree who verifies each reduction before it counts |
| Parts I and II: Combinators and Church Booleans | Answer CTQ 1.1, run the boolean cell, and reduce CTQs 2.1-2.3 at the board |
| Part III: Numbers as Repetition | Reduce `SUCC TWO` and `PLUS TWO THREE` together, run the encodings, and answer CTQs 3.1-3.3 |
| Part IV: Recursion Without Names | Walk Steps 0 through 5, run Model 4, and answer CTQ 4.1 |
| Parser check-in | Bring one question about Parts 2 and 3 of the Parser: Bison conflicts, `%left`, and variables |

If the period runs short, the Try It Yourself blocks and CTQs 1.2, 1.4, 2.4, 3.4, and 4.2-4.3 move to homework.  The exercises after **In-class work stops here** are self-paced.  The two extensions after them, Church pairs and the predecessor, and the backwards derivation of $\textbf{Y}$ with why strictness matters, are where we finish the lambda calculus in class on December 8 (see the next slide).  The pairs extension supplies the `PRED` that Part IV's factorial uses.

## Finishing on December 8: From Numerals to Factorial, Exactly

We stopped partway through Church numerals.  On December 8, let's finish this deck by deriving each result below one beta step at a time, in this order.  In every derivation, the redex that fires next is marked ⟦ ⟧ on the line above the step, and the site checks re-reduce every block whenever the page changes.

| # | Result | Where it is in this deck |
|---|--------|--------------------------|
| 1 | `ZERO` through `THREE`, and `SUCC ONE = TWO`, `SUCC TWO = THREE` | Part III, section 3 |
| 2 | `PLUS ONE TWO = THREE` | Part III, Worked: PLUS, ISZERO and MULT |
| 3 | `ISZERO ZERO = TRUE`, `ISZERO ONE = FALSE`, `ISZERO TWO = FALSE` | Part III, same slide |
| 4 | `MULT TWO THREE = SIX` | Part III, same slide |
| 5 | `PRED ONE = ZERO`, `PRED TWO = ONE`, and `SUB TWO ONE = ONE` | Extension: Pairs and the Predecessor |
| 6 | `Y g = g (Y g)`, and why `Y` loops under call-by-value while `Z` does not | Extension: Y from the Equation, sections 11 and 12 |
| 7 | `FACT ZERO = ONE`, `FACT ONE = ONE`, `FACT TWO = TWO` | Extension: Y from the Equation, Worked: Recursion That Stops |

How to read the derivations:

- `=` rewrites a name as its definition, or a definition back as its name.
- `->β` is exactly one beta step, with the substitution written on the right.
- "thrown away" means the parameter does not occur in the body, so the argument disappears without being reduced.
- `->>` replaces the marked subterm with a result we derived in full in another block (a lemma).

---

# Part I: The Flock

## 1.  Combinators: Closed Terms with Names

A **combinator** is a lambda expression with no free variables.  Because nothing inside it depends on the surrounding context, it means the same thing wherever you write it, so it can safely be given a name.  The famous combinators have bird names.  The names come from Raymond Smullyan's puzzle book, and Lebec's talk follows the same tradition:

$$
\textbf{I} = \lambda x.\, x \quad \text{(Identity, the Idiot bird)}
$$
$$
\textbf{K} = \lambda x. \lambda y.\, x \quad \text{(the Kestrel: constant-maker)}
$$
**Build KI (the Kite) by applying K to I.** `K I` means `K` takes `I` as its first argument. On each `->β` line, contract only the application marked `⟦ ⟧` on the line above. The label gives the substitution. `=` unfolds or folds a name; `=α` renames bound variables without changing what they bind.

```text
    K I
=   ⟦(λx.λy.x) (λx.x)⟧   unfold K and I
->β λy.λx.x                x := (λx.x)
=α  λa.λb.b                rename the outer y to a and the inner x to b
=   KI                     name the resulting selector
```

The first remaining lambda ignores its input. It returns the identity function, which takes the second input and returns it:

```text
    KI a b
=   ⟦(λx.λy.y) a⟧ b   unfold KI
->β ⟦(λy.y) b⟧        x := a, thrown away
->β b                  y := b
```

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

From here on, each derivation is followed by a Python block whose `assert` states the same result.  The blocks build on one another from top to bottom, and the same code is in [`files/examples/lambda/church.py`](https://www.billmongan.com/Ursinus-CS374-Fall2026/files/examples/lambda/church.py), so running that file checks every one.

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

`K` selects its first argument; `KI` selects its second. In Part II, we use those selectors as TRUE and FALSE.

**Why these shapes.**  A combinator's parameters are the arguments it will receive, and its body says what to do with them.  `K` takes two arguments because it must be ready to receive two, and its body uses only the first.  The second `λy` is present so that `K a` is a function waiting for one more argument, and `y` is absent from the body because that argument is thrown away.  `C = λf.λa.λb. f b a` takes three arguments: the function `f` and the two things to give it.  The body gives them to `f` in the opposite order, which is the whole job.  Each parameter is named in the body exactly as many times as it is used: `f`, `a`, and `b` once each.

**S** is the one that does real work.  It gives the same argument $x$ to both $f$ and $g$, then applies the first result to the second.  **S** and **K** together are *complete*: every closed lambda term can be rewritten using only those two, with no variables at all.  The other birds are conveniences.  Even **I** can be built from the pair, which CTQ 1.4 asks you to check.  The Cardinal is the one you use today, because flipping arguments is exactly how TRUE becomes FALSE.

`S = λf.λg.λx. f x (g x)` is the only one of these where a parameter is used twice.  Read the body from the left: `f x` gives `x` to `f`, and the result is then applied to `g x`, which gives the same `x` to `g`.  So `x` appears twice because the whole point of `S` is to share one argument between two functions.  Application is left-associative, so `f x (g x)` means `(f x) (g x)`, and the parentheses around `g x` are there so that `g x` is a single argument instead of three.

---

## Model 1: Combinators as Birds

### Critical Thinking Questions

> **CTQ 1.1** Verify by reduction that $\textbf{C}\, \textbf{K}\, A\, B$ behaves exactly like $\textbf{KI}\, A\, B$.  (The Cardinal of the Kestrel is the Kite: flipping "take the first" gives "take the second.")

> **CTQ 1.2** Write each combinator as a Python lambda (`K = lambda x: lambda y: x`, and so on) and verify question 1 by running it with strings for $A$ and $B$.

> **CTQ 1.3** Why must a combinator have no free variables before it deserves a permanent name?  Connect your answer to purity from the functional module: a closed term can be replaced by its name anywhere without changing the meaning of the program, which is what referential transparency means.

> **CTQ 1.4** Reduce $\textbf{S}\, \textbf{K}\, \textbf{K}\, A$ step by step, and show that it behaves exactly like $\textbf{I}\, A$.  Then add `S` to your CTQ 1.2 lambdas and check it in Python.  What does this say about whether a language needs **I** as a built-in?

After doing the hand reductions, compare the same inputs in Python. The output checks your result, not the steps that got you there.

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

Recap: a combinator is a closed lambda term, and closed terms can be named because they mean the same thing everywhere.  K selects its first argument and KI selects its second, and that pair of selectors is all we need for Part II.  C flips arguments, and S shares one argument between two functions; S and K alone can express every combinator.

---

# Part II: Truth, Built from Selection

> **Intuition before booleans:** An `if` does one job: it selects one of two things.  So we define the booleans as the selectors.  TRUE is `lambda x: lambda y: x`, which keeps the first argument, and FALSE is `lambda x: lambda y: y`, which keeps the second.  If/then/else is then application: write `b(then_branch)(else_branch)` and the boolean picks the branch itself.

## 2.  Church Booleans

A **Church boolean** is a truth value encoded as a function of two arguments that returns one of them.  You already have both selectors from Part I:

$$
\textbf{TRUE} = \textbf{K} = \lambda x. \lambda y.\, x \qquad \textbf{FALSE} = \textbf{KI} = \lambda x. \lambda y.\, y
$$

With this encoding, `if b then t else e` is the application $b\, t\, e$. To build a logic operator, decide what the first boolean should select in each case:

$$
\textbf{NOT} = \lambda b.\, b\, \textbf{FALSE}\, \textbf{TRUE} \qquad
\textbf{AND} = \lambda p. \lambda q.\, p\, q\, p \qquad
\textbf{OR} = \lambda p. \lambda q.\, p\, p\, q
$$

| Operator | If `p` is TRUE, select the first candidate | If `p` is FALSE, select the second candidate |
|---|---|---|
| `AND p q = p q p` | `q` | `p` (FALSE) |
| `OR p q = p p q` | `p` (TRUE) | `q` |

**Why these shapes.**  Start from what a boolean must do: choose one of two things.  A function can choose if it receives both candidates and returns one.  So a boolean needs exactly two parameters, one per candidate:

```text
λx.λy. ?         two parameters, one for each candidate
λx.λy. x         TRUE: the body is x, so the first candidate is kept and y is never used
λx.λy. y         FALSE: the body is y, so the second candidate is kept and x is never used
```

The unused parameter is not a mistake.  It is present so that both booleans accept the same two arguments, and absent from the body because that candidate is the one being discarded.

Every operator below is built the same way: write down the two candidates the first boolean should choose between, then hand them over.

- **NOT** = $\lambda b.\, b\ \textbf{FALSE}\ \textbf{TRUE}$.  The boolean `b` is the chooser, and we give it the two answers in swapped order.  If `b` is TRUE it keeps the first thing we gave it, which is FALSE, and if `b` is FALSE it keeps the second, which is TRUE.  There is no `λx.λy` here because the answer is a boolean that already exists (FALSE or TRUE), so we do not have to build a new chooser.
- **AND** = $\lambda p. \lambda q.\, p\ q\ p$.  Let `p` choose.  If `p` is TRUE, the answer is whatever `q` is, so `q` is the first candidate.  If `p` is FALSE, the answer is FALSE, and `p` is already FALSE in that case, so we hand back `p` itself as the second candidate.
- **OR** = $\lambda p. \lambda q.\, p\ p\ q$.  The same idea mirrored.  If `p` is TRUE, the answer is TRUE, which is `p` itself, so `p` is the first candidate.  If `p` is FALSE, the answer is whatever `q` is, so `q` is the second candidate.

**Predict:** in `AND p q = p q p`, which of `p` or `q` is never looked at when `p` is FALSE?

    [[?]] Hint: `q`.  FALSE keeps its second candidate, which is `p`, and throws the first candidate `q` away without using it.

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

> **Watch out!**  A Python `lambda` returns a single expression.  For multi-argument Church terms, use curried lambdas: `lambda x: lambda y: x`, not `lambda x,y: x`.  The curried form is what makes `TRUE(a)(b)` work: the first call returns another function, and that function accepts `b`.

**Step-by-step reduction: NOT TRUE**

<!-- run: id=cs374-liascript-lambdacalculus2-11 viz=lambda lang=lambda -->
```
NOT TRUE
= (λb. b FALSE TRUE) (λx.λy. x)
->β (λx.λy. x) FALSE TRUE
->β (λy. FALSE) TRUE
->β FALSE  OK
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-11) <!-- code-viz link -->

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-12) <!-- code-viz link -->

**In Python:**

<!-- church-py: and-true-false -->
```python
# AND TRUE FALSE ->> FALSE
assert to_bool(AND(TRUE)(FALSE)) is False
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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-1) <!-- code-viz link -->

The helper hands a Church boolean Python's built-in `True` and `False` as its two arguments.  TRUE selects its first argument, so it returns `True`; FALSE returns `False`.  This is your window into the encoding.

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-2) <!-- code-viz link -->

---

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-3) <!-- code-viz link -->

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

## Model 2: Prove the Logic

### Critical Thinking Questions

> **CTQ 2.1** Reduce $\textbf{NOT}\, \textbf{TRUE}$ step by step to $\textbf{FALSE}$.  (Substitute, then let TRUE select.)  The trace above is a guide; write your own with every substitution made explicit.

> **CTQ 2.2** Reduce $\textbf{AND}\, \textbf{TRUE}\, \textbf{FALSE}$, following the trace above.  Explain in one sentence why `p q p` works: when is the answer "whatever q is," and when is it "p itself"?

> **CTQ 2.3** Under normal order, $\textbf{AND}$ never reduces $q$ when $p$ is FALSE. Which behavior of Scheme's built-in `and` does that match? Would an ordinary Scheme function call skip evaluation of its second argument?

> **CTQ 2.4** Does applying $\textbf{C}$ to a Church boolean flip its selections?  Reduce $\textbf{C}\, \textbf{TRUE}\, A\, B$ and compare the result with $\textbf{FALSE}\, A\, B$.

In normal order, the selector can discard an argument before it runs. In Python or Scheme, passing both branches as ordinary arguments evaluates both before selection. To delay a branch, wrap it in a zero-argument function and call only the one the boolean returns.

---

# Part III: Numbers as Repetition

> **Intuition before numerals:** Zero is "apply f zero times": `lambda f: lambda x: x`.  One is "apply f once": `lambda f: lambda x: f(x)`.  The number N is "apply f N times to x."  Addition is "apply f m+n times."  Multiplication is "apply (n copies of f) m times."  The number is the iteration count; no digits are stored anywhere.

## 3.  Church Numerals

A **Church numeral** encodes the number $n$ as the act of applying a function $n$ times:

$$
\textbf{0} = \lambda f. \lambda x.\, x \qquad
\textbf{1} = \lambda f. \lambda x.\, f\, x \qquad
\textbf{2} = \lambda f. \lambda x.\, f\, (f\, x) \qquad
\textbf{3} = \lambda f. \lambda x.\, f\, (f\, (f\, x))
$$

You met $\textbf{2}$ in *Lambda Calculus I* as `twice`.  Arithmetic becomes composition of repetitions:

$$
\textbf{SUCC} = \lambda n. \lambda f. \lambda x.\, f\, (n\, f\, x) \qquad
\textbf{PLUS} = \lambda m. \lambda n. \lambda f. \lambda x.\, m\, f\, (n\, f\, x) \qquad
\textbf{MULT} = \lambda m. \lambda n.\, m\, (\textbf{PLUS}\, n)\, \textbf{0}
$$

`ADD` is another name for `PLUS`: apply `f` `n` times to `x`, then `m` more times. `MULT` starts at `ZERO` and applies `PLUS n` a total of `m` times. The optional challenge in the Lambda Calculus lab has you build a shorter formula for multiplication.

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

Give a numeral a function `g` and a starting value `a`. `ZERO` ignores the function; `TWO` applies it to `a` and then again to the result:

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

`church_to_int` gives the numeral a function that adds one and a starting value of `0`. The result counts the applications of that function.

### Reading a Numeral: Repeated Application and Currying

Every Church numeral has one shape, $n = \lambda f.\lambda x.\, f^{n}(x)$.  The superscript counts repeated application.  It is not a numeric power of `f`: $f^{3}(x)$ means `f (f (f x))`, and $f^{0}(x)$ means `x`.

Application is left-associative and every abstraction takes one argument, so `THREE f x` means `(THREE f) x`.  A numeral is a function that returns a function:

| Expression | What it is | Python |
|------------|------------|--------|
| `THREE` | a function waiting for `f` | `THREE` |
| `THREE f` | an intermediate function, $\lambda x.\, f^{3}(x)$, waiting for `x` | `THREE(increment)` |
| `THREE f x` | a value, $f^{3}(x)$ | `THREE(increment)(0)` |

This is the same two-step binding as the `(λx.λy.x) 3` warm-up in [Lambda Calculus I](liascript-lambdacalculus1.md).  The first call binds the first parameter and returns a function.  The second call, with `99` there and with `0` here, binds the next parameter and runs the body.  If the argument is itself a free `y`, as in `(λx.λy.x) y`, the bound `y` is renamed first, giving `λz.y`, so the free `y` is not captured.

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

Partial application is the same idea for arithmetic.  `ADD(TWO)` has its first numeral and waits for the second.  `MULT(THREE)` does too:

<!-- church-py: partial-application -->
```python
# ADD(TWO) and MULT(THREE) are partial applications: each is still a function until it gets its second numeral.
add_two = ADD(TWO)
assert callable(add_two) and to_int(add_two(THREE)) == 5
times_three = MULT(THREE)
assert callable(times_three) and to_int(times_three(TWO)) == 6
```

**CTQ 3.0** (predict before you run it).  Is `THREE(increment)` a number or a function?  What does `ADD(TWO)` return, and what is still missing before it becomes a number?

    [[?]] Hint: Both are functions.  `THREE(increment)` still waits for a starting value, and `THREE(increment)(0)` is 3.  `ADD(TWO)` still waits for the second numeral.

**Why a numeral takes `f` and `x`.**  *Idea:* a number is a count, and a function can hold a count by remembering how many times it repeats something.  *The shape we need:* a function that takes the thing to repeat, takes a starting value, and does the repeating.  Build `TWO` one piece at a time:

```text
x                  the starting value, with nothing applied yet
f x                apply f once
f (f x)            apply f twice: the outer f receives the result of the inner f
λx. f (f x)        x is the starting value, so it becomes a parameter
λf.λx. f (f x)     f is the thing being repeated, so it becomes the outer parameter
```

`f` comes first because we want `TWO f` to mean "do `f` twice", a function that is still waiting for a starting value.  That is the intermediate function from the table above.  `x` comes second because it is the end of the chain: every `f` is applied to something, and the innermost one needs a starting value to apply to.  The numerals differ only in how many `f`s sit in the body.  `ZERO = λf.λx. x` applies `f` no times, so `f` is absent from its body but still a parameter, because `ZERO` has to accept the same two arguments as every other numeral.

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

**Building SUCC.**  *Idea:* the successor of `n` is a numeral with one more `f` in its chain.  *The shape we need:* a numeral, which is `λf.λx. (a chain of f's ending in x)`, and the chain must be the old chain for `n` plus one link.

```text
n                      the numeral we start from
n f x                  n given the same f and x: the old chain of n links ending in x
f (n f x)              one more f wrapped around the outside: n + 1 links
λx. f (n f x)          x is the starting value of the new chain
λf.λx. f (n f x)       f is the thing being repeated
λn.λf.λx. f (n f x)    n is the numeral we are adding one to
```

Three questions come up here.  *Why does `SUCC` have `f` and `x`?*  Its answer has to be a numeral, and every numeral is `λf.λx. ...`.  Without them, `f` and `x` in the body would be free variables that nobody supplies.  *Why does `n` receive `f` and `x`?*  `n` is a numeral, and a numeral does nothing until it is given a function and a starting value.  We give it the same `f` and `x` that the new numeral received, so the old chain is made of the same links.  *Why is the new `f` on the outside?*  It mirrors $f^{n+1}(x) = f\,(f^{n}(x))$.  Writing `n f (f x)` puts the extra link on the inside instead, and it also gives $n+1$ applications, because every link is the same `f`.  Both are correct successors, and the outside version is the one that reads as "one more than `n f x`".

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

The trace below checks the same result one beta step at a time.

**SUCC ONE reduces to TWO.**  `SUCC` takes a numeral `n` and returns a numeral that applies `f` one more time than `n` does.  We unfold `ONE` with bound names `g` and `y`, so that they cannot be confused with `SUCC`'s own `f` and `x`:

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-13) <!-- code-viz link -->

In the same trace with substitutions labeled, unfold `TWO` with bound names `g` and `y` to distinguish them from the surrounding `f` and `x`. `SUCC` supplies the outermost `f` before we take any steps inside its argument:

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

Some references spell the same term with other letters.  [Cornell's CS 312 notes](http://www.cs.cornell.edu/courses/cs312/2008sp/recitations/rec26.html) write the successor as `λw.λy.λx. y (w y x)`, which is this `SUCC` with `n`, `f`, and `x` renamed, so the reduction is the same.

**Why SUCC works.**  `SUCC n` must apply `f` one more time than `n` does: $f^{n+1}(x) = f\,(f^{n}(x)) = f\,(n\, f\, x)$.  Abstracting over `n`, `f`, and `x` gives $\lambda n.\lambda f.\lambda x.\, f\,(n\, f\, x)$.  The inner `n f x` is the old chain, and the outer `f` is the one new link.  Read the diagram left to right, from the outermost `f` to the starting `x`:

```text
THREE       f -> f -> f -> x          three links
SUCC THREE  f -> f -> f -> f -> x     the same chain with one new f on the front
```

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


### Worked: PLUS, ISZERO and MULT, One Redex per Line

**Building ADD.**  *Idea:* join two chains end to end.  `m` links go on top of `n` links.  *The shape we need:* a numeral, `λf.λx. (m + n links ending in x)`.

```text
n f x                    the n links of the second numeral, ending at x
m f (n f x)              m more links on top: m's chain starts from the end of n's chain
λx. m f (n f x)          x is the starting value
λf.λx. m f (n f x)       f is the thing being repeated
λn.λf.λx. m f (n f x)    n is the second numeral
λm.λn.λf.λx. m f (n f x) m is the first numeral
```

*Why `f` and `x`?*  `ADD` returns a numeral, so it takes `f` and `x` like every numeral does, and it has to supply them to `m` and `n` because neither numeral can run without them.  *Why does each numeral get the original `f`?*  We want one long chain of the same links.  If `m` were given a different function, the result would not be a count of `f`s.  *Why is `x` only in the innermost place?*  A chain has one starting value, at the bottom.  The starting value for `m`'s links is the end of `n`'s links, which is `n f x`, so `x` appears once, inside `n f x`.  *Why not `m f x` and `n f x` side by side?*  They would be two separate results, and writing them next to each other would apply one result to the other, which is not addition.  Passing `n f x` as the starting value of `m` is what makes the chains join.

**Predict:** in `m f (n f x)`, whose links sit closest to `x`, the links of `m` or of `n`?

    [[?]] Hint: the links of `n`.  They are built first, directly on `x`, and `m`'s links are applied to that result afterwards.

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

**Addition.** In `ADD TWO THREE`, the first two substitutions give `λf.λx.TWO f (THREE f x)`. We reduce the application of `TWO` before reducing its argument. The final term has two `f`s from `TWO` around three from `THREE`:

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

**Why ADD works.**  Run `n`'s applications first, then put `m`'s on top: $f^{m+n}(x) = f^{m}(f^{n}(x)) = m\, f\, (n\, f\, x)$.  Abstracting gives $\lambda m.\lambda n.\lambda f.\lambda x.\, m\, f\, (n\, f\, x)$.  Both numerals receive the original `f`, because each one is a chain of `f`s and the chains are being joined end to end:

```text
TWO    f -> f -> x
THREE  f -> f -> f -> x
ADD    f -> f -> f -> f -> f -> x     TWO's two f's sit on top of THREE's three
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

**Decode helper, "peek inside" a Church numeral:**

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

The helper hands the numeral the successor function on Python ints and the seed 0.  If the numeral applies its function twice (as TWO does), you get `0 + 1 + 1 = 2`.  The number of applications is exactly the Church numeral's value.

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-6) <!-- code-viz link -->

Expected output: the first three lines are 3, 5 and 6.  Your three booleans all print `True` because the stubs return `p`, and `POW` reports 2 instead of 8.  Fix the stubs and the wanted values appear.

## Model 3: Interrogate the Encodings

### Critical Thinking Questions

> **CTQ 3.1** `church_to_int` decodes a numeral by handing it the successor function on machine integers and the seed 0.  Explain why this works in one sentence that begins "A Church numeral n is...".

> **CTQ 3.2** Reduce $\textbf{SUCC}\; \textbf{3}$ by hand to confirm it is $\textbf{4}$ (expect two or three careful steps).  The trace for `SUCC TWO` above is a model; repeat the pattern one numeral up.

> **CTQ 3.3** Verify in code that $\textbf{MULT}\, \textbf{2}\, \textbf{3}$ and $\textbf{PLUS}\, \textbf{3}\, \textbf{3}$ decode equally.  Then explain why this MULT works: what is `PLUS(n)`, and what does `m` do to that?

> **CTQ 3.4** Where is the data?  A Church numeral stores no digits anywhere.  Connect this to the lesson from homoiconicity week, and to the claim "data is frozen behavior."

Under Church encoding, the expression `b(t)(e)` where b is a Church boolean implements if-then-else because:

[( )] Python evaluates booleans specially
[(X)] TRUE and FALSE are themselves selector functions returning their first and second arguments respectively
[( )] The lambda calculus has a built-in conditional form
[( )] t and e must be numerals

Each operation chooses a different function to repeat. `ADD` repeats `f` in two groups. `MULT` repeats the operation `PLUS n` starting at `ZERO`. `POW` repeats the base numeral itself, so each repetition multiplies the number of applications in the resulting function.

---

# Part IV: Recursion Without Names

## 4.  The Problem: A Lambda Has No Name to Call

A lambda term has no name at the moment you write it, so it cannot call itself by name.  Every recursive function you have written before today worked because a name was bound before the body ran: `sumlist` calls `sumlist`, and `fact` calls `fact`.  The pure calculus has no `define`, so there is nothing to recurse through.

Everything else on today's list survived the reduction to functions.  Booleans became selectors and numerals became repetition.  Repetition itself is the one thing that looks like it needs something the calculus does not have.

State the goal precisely before pushing any symbols.  A **fixed point** of a function $f$ is a value $v$ with $f\, v = v$.  We want a term $\textbf{Y}$ that finds one for every $f$:

$$
\textbf{Y}\, f \;=_\beta\; f\, (\textbf{Y}\, f)
$$

This is the **fixed-point equation**, and a term that satisfies it is a **fixed-point combinator**.  Read it as a promise.  If $f$ is a function that, handed "the rest of the recursion," produces one more layer of a recursive definition, then $\textbf{Y}\, f$ is that definition unrolled as far as anyone ever asks for it.

We build that term from a factorial that cannot be written, fixing one problem at a time until a combinator falls out.  An extension at the end of this page then derives the same term backwards from the equation above in four lines, as a check that the construction was not a lucky accident.

> **Watch out!**  Nothing in this Part defines recursion in terms of recursion.  Every step is beta reduction, and the finished $\textbf{Y}$ is a closed term you could write on a whiteboard from memory.  If a step ever feels circular, find where the repeated subterm came from: it always came from substituting, never from calling something by name.

---

## 5.  Deriving the Combinator One Step at a Time

### Step 0: The Term You Cannot Write

Here is factorial as you want to write it, using the encodings from Part III and the predecessor `PRED` built from pairs in the extension at the end of this page:

$$
\text{FACT} = \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, (\;???\;(\text{PRED}\, n)))
$$

Read this term piece by piece before looking for the missing name.  `λn` is the one parameter, the number whose factorial we want.  `IF (ISZERO n)` is the question "are we at the bottom?".  `\overline{1}` is the answer at the bottom, because $0! = 1$.  Otherwise the answer is `MULT n (...)`, because $n! = n \cdot (n-1)!$, and the parenthesized part is the recursive call, which has to be the factorial of something smaller.  `PRED n` is that smaller number, and without it the recursion would never reach the base case.

The whole exercise is that box.  In Scheme, `define` puts `FACT` there before the body ever runs.  Here there is no `define`, the term has no name, and a term cannot refer to itself.  So stop reaching outward for a name, and ask instead what a lambda term can get at.

It can get at its arguments.  That is the only thing it can get at.

### Step 1: Hand the Function a Copy of Itself

If a function cannot reach itself, hand it itself.  Add a parameter for it and pass the whole term in as an ordinary argument:

$$
F = \lambda \textit{self}.\, \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, ((\textit{self}\ \textit{self})\, (\text{PRED}\, n)))
$$

Two things to notice.  The recursive call is $(\textit{self}\ \textit{self})$ rather than $\textit{self}$, because $\textit{self}$ arrives as a function still waiting to be handed a copy of itself.  And you do not start $F$ by calling it on a number; you start it by applying it to itself, $F\, F$.

Watch the recursion appear out of pure substitution:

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

Python evaluates every argument before it makes a call, so each branch goes in as a thunk (`lambda: ...`) and `IF` calls only the branch it selects.  Without the thunks, `F(F)(THREE)` would compute the recursive call even at `ZERO` and never stop.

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

That is a working recursive factorial with no name anywhere in it.  The problem is solved.  Everything after this point is refactoring, not new power; the goal is only to make the term tolerable to read.

### Step 2: Hide the Self-Application Behind a Name

The body of $F$ is unpleasant because it says $(\textit{self}\ \textit{self})$ where a reader wants to see "factorial of."  The plumbing has leaked into the arithmetic.  So bind the plumbing to a local name.  There are no `let` forms here either, but a `let` is only an applied lambda, so write it as one:

$$
F = \lambda \textit{self}.\, \underbrace{(\lambda \textit{rec}.\, \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, (\textit{rec}\, (\text{PRED}\, n))))}_{\text{clean: this is just factorial}}\, \underbrace{(\lambda v.\, ((\textit{self}\ \textit{self})\, v))}_{\text{the plumbing}}
$$

The underbraced left half now reads exactly like factorial written with a helper called $\textit{rec}$.  The right half is the self-application, wrapped in $\lambda v$ so that it is handed along as a function rather than run on the spot.  Remember that wrapper.  In Step 5 we throw it away, and in section 12 (an extension) we find out that it mattered after all.

### Step 3: Lift the Logic Out

The clean half no longer mentions $\textit{self}$, so nothing keeps it inside $F$.  Pull it out and give it a name of its own:

$$
G = \lambda \textit{rec}.\, \lambda n.\, \text{IF}\, (\text{ISZERO}\, n)\, \overline{1}\, (\text{MULT}\, n\, (\textit{rec}\, (\text{PRED}\, n)))
$$

$$
F = \lambda \textit{self}.\, G\, (\lambda v.\, ((\textit{self}\ \textit{self})\, v))
\qquad\qquad
\text{FACT} = F\, F
$$

$G$ is the **generator**: a function that takes "the rest of the recursion" as a parameter and never names itself.  It is not recursive.  It has no name of its own, so it cannot mention one.  It is an ordinary function of one argument that calls whatever it is handed, and every recursive function you will ever write can be put in this shape.

**In Python:**

<!-- church-py: generator -->
```python
# G is the generator, and FACT = F F with F = λself. G (λv. (self self) v)
G = lambda rec: lambda n: IF(ISZERO(n))(lambda: ONE)(lambda: MULT(n)(rec(PRED(n))))()
F = lambda self: G(lambda v: self(self)(v))
assert to_int(F(F)(THREE)) == 6
```

### Step 4: Abstract Over the Generator

$F$ mentions $G$ only because we typed $G$ there.  Nothing about $F$ is specific to factorial, so make $G$ a parameter and inline $F$ into $F\, F$:

$$
\textbf{Z} = \lambda f.\, (\lambda x.\, f\, (\lambda v.\, ((x\, x)\, v)))\, (\lambda x.\, f\, (\lambda v.\, ((x\, x)\, v)))
$$

Now $\text{FACT} = \textbf{Z}\, G$.  This is a combinator: closed, generic, and finished.  Hand it any generator and it hands you back the recursive function that generator describes.  Nothing about factorials survives in it.

Reading `Z` from the outside in.  `f` is the generator, the one thing we hand it.  The two halves `(λx. f (λv. (x x) v))` are the same function, and the term applies one to the other, which is the $F\, F$ of Step 1.  `x` is the `self` parameter: whenever `x x` runs, it rebuilds the whole machine, ready for one more layer.  `v` is the number that the wrapper delays, so that `x x` is not run until `f` actually asks for the recursive call.

**In Python:**

<!-- church-py: z -->
```python
# Z = λf. (λx. f (λv. (x x) v)) (λx. f (λv. (x x) v)), and FACT = Z G
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))
assert to_int(Z(G)(THREE)) == 6
```

### Step 5: Strip the Delay

One piece is still unexplained.  What is $\lambda v.\, ((x\, x)\, v)$ doing?  It takes an argument and passes it straight to $(x\, x)$, unchanged.  It computes nothing.

In the pure calculus, $\lambda v.\, (M\, v)$ and $M$ are interchangeable whenever $v$ is not free in $M$.  That is the **eta rule**.  So delete the wrapper:

$$
\textbf{Y} = \lambda f.\, (\lambda x.\, f\, (x\, x))\, (\lambda x.\, f\, (x\, x))
$$

That is the Y combinator, the classic fixed-point combinator.  Notice how it arrived: nobody invented it, and it was left behind when the last piece of scaffolding was removed.  $\textbf{Y}$ is $\textbf{Z}$ with one eta-expansion undone.  Remember that, because section 12 is about the one situation in which undoing it is a catastrophe.

In Python, `Y` loops forever: call-by-value evaluates `x(x)` before `f` runs, that evaluation needs `x(x)` again, and so on until Python gives up with a `RecursionError`.  Section 12 explains why, and why `Z` does not loop.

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

## Model 4: The Five Steps, Running

Every step above is executable.  Run the cell and watch the machinery separate itself from the factorial one line at a time.  Each `print` corresponds to one numbered step.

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

### Reading the Code

- Every step prints `120`.  No step adds power, and steps 2 through 4 are refactoring.  All the difficulty lives in step 1, and step 1 is three tokens long.
- `step1` and `step1c` differ only in currying.  Python lets you write `self(self, n - 1)` with a comma.  The calculus has no commas, so `(self self) (PRED n)` is the honest spelling, and `step1c` is the one to compare against the math.
- `fact_gen` is the shape worth memorizing.  It takes `rec`, calls `rec(n - 1)` exactly where a recursive call belongs, and is not recursive itself.  You can bend any recursive function into this shape mechanically.
- `Z(fib_gen)` and `Z(sum_gen)` show that step 4 finished the job.  If any trace of factorial had survived in `Z`, those two lines could not work.

### Critical Thinking Questions

> **CTQ 4.1** Take the reduction of `F F 3` in Step 1 and continue it for `F F 4`, writing every substitution.  At which arrow does the term `(F F)` reappear, and what would happen to the reduction if `ISZERO` never selected the base case?

> **CTQ 4.2** Step 2 claims the two halves are "clean" and "plumbing."  Circle every occurrence of $\textit{self}$ in Step 2's term.  How many are in the clean half?  Why does that number make Step 3 possible?

> **CTQ 4.3** Write `sum_gen` for Scheme lists rather than Python lists, in the same shape as `fact_gen`, using `null?`, `car`, and `cdr`.  Then say in one sentence what `rec` stands in for.

---

**In-class work stops here.**  Everything below is homework and going-deeper material; attempt the exercises as you work on the Lambda Calculus lab.  The exception is the two extensions at the end (pairs and the predecessor, and Y from the equation), which we finish together on December 8.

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
- [Build a Lambda Calculus Reducer](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LambdaCalculusReducer): builds the derivation from Part IV one step at a time in Python, from a factorial that takes a copy of itself through to the machinery separated out, and then implements the reducer that checks your hand reductions mechanically.  The Team Language Project's optional [lambda-calculus core extension](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LanguageExtensions) builds on the Church encodings from this activity.
- `call/cc`: capturing the rest of the computation as a value, and deriving break, return, exceptions, cooperative schedulers, generators, and backtracking from it.  The Team Language Project's optional [continuations extension](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LanguageExtensions) builds on this.
- The Curry-Howard correspondence: propositions as types, products and sums, the empty type and absurdity, and a glimpse of dependent types.  Philip Wadler, *Propositions as Types*.

## Going Further (at home)

The core lesson above stands on its own.  Two self-paced tutorials extend today's mechanism into runtime territory that feeds the team project:

- [Coroutines and Generators: Pausable Computation](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/CoroutinesAndGenerators): how `yield` freezes a stack frame, how `async`/`await` desugars to a state machine, and how to add generator objects to your interpreter
- [Error Handling: From Return Codes to Algebraic Effects](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/ErrorHandling): return codes, exceptions, Option/Maybe, Result/Either, and designing error propagation for your interpreter

---

# Extension: Pairs and the Predecessor

> We work through the `PRED` and `SUB` derivations here in class on December 8, because the factorial in Part IV borrows `PRED` from this extension.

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-8) <!-- code-viz link -->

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

> We finish the lambda calculus here on December 8: `Y g = g (Y g)`, why `Y` loops under call-by-value, and `FACT TWO` reduced to a numeral.  Come back to it before you choose an evaluation order for your team's language.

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-9) <!-- code-viz link -->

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus2-10) <!-- code-viz link -->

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

Everything in this deck so far has run in Python.  Here is the same material twice over, in Python and in JavaScript: the combinator birds, composition, Church booleans, Church numerals with counting, pairs, and factorial through the Z combinator.  Each program is curried (every function takes one argument), exactly as the calculus insists, and each one prints its results so that you can check it against the expected output.  The files are in the course repository as [`lambda.py`](https://www.billmongan.com/Ursinus-CS374-Fall2026/files/examples/lambda/lambda.py) and [`lambda.js`](https://www.billmongan.com/Ursinus-CS374-Fall2026/files/examples/lambda/lambda.js).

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

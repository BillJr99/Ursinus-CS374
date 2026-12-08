<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://liascript.github.io/course/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-lambdacalculus1.md or locally via https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-lambdacalculus1.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# The Lambda Calculus, Part 1: Syntax and Reduction

The lambda calculus is a small formal system that Alonzo Church invented in the 1930s to study what "computable" means.  It has three kinds of expression (variables, functions, and function calls) and one rule of computation (substitution).  With only that, it can compute anything a Turing machine can.  Every language you have used, including Python, is a lambda calculus with extra syntax.  In this activity you learn to read lambda expressions, tell bound variables from free ones, and reduce expressions by hand.  Hand reduction is the skill that everything in Part 2 builds on.

## Learning Goals

By the end of this activity, you will be able to:

- Write and read lambda calculus expressions in formal notation, applying the conventions that application associates left and that a λ's body extends as far right as possible
- Classify every variable occurrence in a lambda expression as either bound (and identify its binding λ) or free
- Perform beta reduction step by step on paper, substituting arguments into function bodies following the one reduction rule
- Recognize when variable capture would occur during substitution and apply alpha renaming to avoid it
- Translate between lambda calculus notation and equivalent Python `lambda` expressions

> **Before You Begin: Prerequisites**
>
> This activity goes best if you are comfortable with the following.  If any feel shaky, review them before the session.
>
> - Functions as values: in Python you can write `f = lambda x: x + 1` and pass `f` to another function as an argument.  The lambda calculus is built entirely on this idea.
> - Substitution: evaluating `(lambda x: x * x)(5)` means replacing every `x` in the body with `5`.  The lambda calculus makes substitution the only rule of computation, and you will apply it by hand today.
> - Repeated reduction: a large expression simplifies when you apply the substitution rule again and again.  Each application is one step, and you will write out every step on the whiteboard.

Church asked one question: what does it mean to compute?  His answer used two symbols, λ (for "function") and juxtaposition, writing one expression next to another (for "apply"), and nothing else.  By the end of this activity you will have seen Python's entire evaluation model in eight lines of math.  You will also reduce expressions by hand, the way Church did, because hand reduction is what makes the system real.  Today runs in this order: the three forms, then free and bound variables, then beta reduction by hand, then alpha renaming when names collide.

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Today is a whiteboard day.  Write out every reduction one step at a time, and check each teammate's substitutions character by character.  The Recorder photographs the board for the discussion post.  After class, respond to the reflection prompt on your own in your notebook.

---

## How Today Runs

| Segment | What your team does |
|---------|---------------------|
| Roles and whiteboard rules | Move to your POGIL team, rotate roles, and agree who checks each substitution before it counts |
| Part I: The Whole Language | Read the notation bridge and the three forms, then parse by eye in Model 1 and answer its questions |
| Part II: Beta Reduction | Work the three worked examples at the board, then reduce by hand in Model 2 and answer its questions |
| Part II: Alpha Renaming | Walk the capture example, wrong and then right, and say aloud which step renames and why |
| Part III: Model 3 | Run the step tracer, read the code, and answer its questions |

The Model 3 Try It Yourself block and Models 3b, 4, and 5 are self-paced today.  Work them after class, before *Lambda Calculus II*.  Everything after **In-class work stops here** is self-paced as well: the Check Your Understanding questions, the exercises, and the further reading.

---

# Part I: The Whole Language

## Notation Bridge: Lambda Calculus vs. Python

Try this in Python first. Before you run it, predict what the first call returns. Does it return `3` yet, or a function you still need to call?

```python
keep_three = (lambda x: lambda y: x)(3)
print(callable(keep_three))
print(keep_three(99))
print((lambda x: lambda y: x)(3)(99))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

The output is `True`, `3`, then `3`. The first call binds `x` to `3` and returns the inner function. Its body has not run yet. If you enter `keep_three` on its own at the Python prompt, you see a function representation such as `<function <lambda>.<locals>.<lambda> at 0x…>`. The address varies. Now call it: the `99` binds `y`, but the body reads `x`, which the returned function still remembers. The chained call does those same two steps without naming the intermediate function.

In lambda notation, `(λx.λy.x) 3` reduces to `λy.3`. Applying that function to `99` reduces to `3`. The numbers are just convenient names for values in this example. Keep the table nearby as you translate the notation. Python makes the same binding visible, but it does not use the same evaluation order for every example.

| Lambda Calculus | Python | Meaning |
|---|---|---|
| `λx.x` | `lambda x: x` | identity function |
| `λx.λy.x` | `lambda x: lambda y: x` | constant function (returns first arg) |
| `(λx.x+1) 5` | `(lambda x: x+1)(5)` | function application |
| `λf.λx.f (f x)` | `lambda f: lambda x: f(f(x))` | apply-twice |

> **Note for beginners**: In Python, `lambda x: x` is a function with no name.  It takes one argument `x` and returns `x`.  The lambda calculus writes the same function as `λx.x`: a λ symbol in place of the word `lambda`, and a dot in place of the colon.  The table above maps every symbol one-to-one.

Two expression forms and the notation for substitution:

| Lambda Notation | Python Equivalent | Meaning |
|-----------------|-------------------|---------|
| `λx.e` | `lambda x: e` | A function taking x, returning e |
| `(f a)` | `f(a)` | Apply function f to argument a |
| `e[x := a]` | (substitution) | Replace free occurrences of x with a in e, avoiding capture |

---

## 1.  Three Forms

The whole language has three kinds of expression: a name, a function definition, and a function call.  The grammar says so in one line:

$$
e ::= x \;\mid\; (\lambda x.\, e) \;\mid\; (e_1\; e_2)
$$

- A variable is a name, such as $x$.
- An abstraction (also called a lambda abstraction) is a function of one parameter.  `λx.e` means "the function that takes $x$ and returns $e$."  The λ marks the parameter, and the dot separates the parameter from the body $e$.  In Python: `lambda x: e`.
- An application is a function call.  $(e_1\; e_2)$ means "apply $e_1$ to the argument $e_2$."  In Python: `e1(e2)`.

That is the entire grammar.  There are no numbers, no booleans, and no operators; Part 2 builds all of them from functions.  Check the grammar against Python's `lambda x: f(f(x))`: `x` and `f` are variables, `lambda x: ...` is an abstraction, and `f(f(x))` is two nested applications.

Three conventions save parentheses:

1. Application associates left.  $f\,a\,b$ means $((f\,a)\,b)$.
2. The body of a λ extends as far right as possible.  $\lambda x.\, x\, y$ means $\lambda x.\,(x\, y)$.
3. A function of several parameters is written as nested one-parameter functions.  $\lambda x y.\, e$ abbreviates $\lambda x.\,(\lambda y.\, e)$.  This trick is called currying, after Haskell Curry.

> **Watch out**: `λx.λy.x` takes `x` and returns a function.  That returned function takes `y` and returns `x`.  You must apply it twice to get a value out.  In Python, `(lambda x: lambda y: x)(3)(99)` returns `3`, but `(lambda x: lambda y: x)(3)` alone returns a function, not a value.

**Bound and free.**  A variable occurrence is bound when an enclosing λ names it; that λ is its binder.  A variable occurrence is free when no enclosing λ names it, so it refers to something outside the expression.  In $\lambda x.\, x\, y$, the $x$ in the body is bound by the λ, and $y$ is free.  This is the lexical scoping from your scope module in its original mathematical form: a λ is a binder, and its body is the scope.

> **Watch out**: Application is left-associative.  `f a b` means `(f a) b`, not `f (a b)`.  Apply `f` to `a` first; the result is a function; then apply that function to `b`.  This matters most for curried functions.  `(λx.λy.x) A B` is `((λx.λy.x) A) B`.  The first application removes one λ and gives `(λy.A) B`, which reduces to `A`.  If you group it as `(λx.λy.x) (A B)` instead, you get a different computation.

---

## Model 1: Parse by Eye

> **Intuition**: Parsing a lambda expression is mechanical.  Apply the two conventions (application associates left, a body extends right) until every sub-expression has its own parentheses.  Work from the outside in: find the outermost application first, then repeat inside each part.  When you reach a `λ`, its body runs to the right end of the current parenthesized group.

### Critical Thinking Questions

1.  Fully parenthesize each expression, then circle each binder and underline each free variable: (a) $\lambda x. x$; (b) $\lambda x. \lambda y. x$; (c) $(\lambda x. x\, x)(\lambda x. x\, x)$; (d) $\lambda x. x\, (\lambda y. y\, x)$.
2.  Expression (b) takes two arguments (curried) and returns the first.  Which familiar Python one-liner is it?  Write the Python.
3.  In (d), which λ binds the inner $x$ at the far right?  Apply the rule that the innermost enclosing binder wins, and compare it with how Scheme treats a nested `lambda` that reuses a name.  You will see this formally later, in *Scope Chains and Closures*.
4.  Why does the grammar need no precedence ladder?  (You answered this once for Scheme; Scheme got it from the lambda calculus.)

---

# Part II: Computation Is Substitution

## 2.  Beta Reduction

To take one beta step, find an application `(λx.body) a`. Remove that application and its binder `λx`, replacing each free occurrence of `x` in `body` with `a`. Leave occurrences under another `λx` alone. The rest of the expression stays in place.

The one rule.  Applying an abstraction to an argument reduces by substitution:

$$
(\lambda x.\, e)\; a \;\;\rightarrow_\beta\;\; e[x := a]
$$

Read the right side as "$e$ with every free occurrence of $x$ replaced by $a$, without capturing any free variables in $a$." Section 3 shows how to avoid capture. A **redex** is a subexpression of the form `(λx.body) a`. A term is in **beta normal form** when no redex remains anywhere, including inside a lambda body. Draw one `->β` arrow for each redex you reduce; `[x := a]` describes the substitution and is not a separate step.

> **Watch out**: Beta reduction does not require the argument to be a value. In the arithmetic analogy `(λx.x*x) (2+3)`, one beta step copies `(2+3)` into each `x` position. Python instead computes `5` before calling the function. This is **call-by-value**. Call-by-name passes the argument unevaluated and evaluates it only if needed. The beta rule itself does not choose a reduction order.

### Worked Example 1: Identity Function

$$
(\lambda x.\, x)\; z
$$

Step by step:

The linked visualization replays for these examples and the capture comparison use older notation. Count the arrows in the deck traces below: the substitution is part of the contraction, not an extra step.

<!-- run: id=cs374-liascript-lambdacalculus1-6 viz=lambda lang=lambda -->
```
(λx.x) z
->β  z               # [x := z]: the body is just x, so replace it with z
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-6) <!-- code-viz link -->

From here on, each reduction is followed by a Python block whose `assert` states the same result.  The blocks build on one another from top to bottom, and the same code is in [`files/examples/lambda/church.py`](https://www.billmongan.com/Ursinus-CS374-Fall2026/files/examples/lambda/church.py), so running that file checks every one.

**In Python:**

<!-- church-py: identity -->
```python
# (λx.x) z ->β z
I = lambda x: x
assert I("z") == "z"
```

Result: `z`.  The identity function returns its argument unchanged.

### Worked Example 2: Constant Function (K Combinator)

A combinator is a lambda expression with no free variables.  This one is called K.

$$
(\lambda x. \lambda y.\, x)\; A\; B
$$

Step by step.  Application is left-associative, so this is $(((\lambda x. \lambda y. x)\; A)\; B)$:

<!-- run: id=cs374-liascript-lambdacalculus1-7 viz=lambda lang=lambda -->
```
(λx.λy.x) A B
->β  (λy.A) B    # [x := A]: replace x in λy.x; leave the application to B in place
->β  A           # [y := B]: y does not occur in A, so discard B
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-7) <!-- code-viz link -->

**In Python:**

<!-- church-py: k -->
```python
# (λx.λy.x) A B ->β (λy.A) B ->β A
K = lambda x: lambda y: x
assert K("A")("B") == "A"
```

Result: `A`.  This function selects its first argument and ignores its second.

The same reduction in math notation:

$$
(\lambda x. \lambda y.\, x)\; A\; B
\;\rightarrow_\beta\; (\lambda y.\, A)\; B
\;\rightarrow_\beta\; A
$$

Step 1 substituted $A$ for $x$ in $\lambda y. x$.  The $y$-abstraction remained, now constant.  Step 2 applied it to $B$, and $B$ was discarded because $y$ never occurs in the body.  The function selected its first argument, and substitution alone produced that behavior.

### Worked Example 3: Apply-Twice

$$
(\lambda f. \lambda x.\, f\,(f\, x))\; g\; a
$$

Step by step:

<!-- run: id=cs374-liascript-lambdacalculus1-8 viz=lambda lang=lambda -->
```
(λf.λx. f(f x)) g a
->β  (λx. g(g x)) a   # [f := g]: replace both occurrences of f with g
->β  g(g a)           # [x := a]: replace the single occurrence of x with a
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-8) <!-- code-viz link -->

**In Python:**

<!-- church-py: apply-twice -->
```python
# (λf.λx.f (f x)) g a ->β (λx.g (g x)) a ->β g (g a)
TWICE = lambda f: lambda x: f(f(x))
g = lambda s: "g(" + s + ")"     # a stand-in for the free g that shows each call
assert TWICE(g)("a") == "g(g(a))"
```

Result: `g(g a)`.  This applies `g` twice to `a`, exactly what `twice(g)(a)` does in Python.

**Why the term has this shape.**  We want a function that does something twice, so it needs two inputs: the thing to do, `f`, and the thing to do it to, `x`.  Build it from the inside out:

```text
x                  the starting value
f x                apply f once
f (f x)            apply f again, to the result of the first
λx. f (f x)        x is the starting value, so it becomes the inner parameter
λf.λx. f (f x)     f is the thing to repeat, so it becomes the outer parameter
```

The outer parameter is `f`, so applying the term to `g` gives back a function `λx. g (g x)` that is still waiting for its starting value.  That is why `(λf.λx. f (f x)) g a` takes two applications.  Part III of Lambda Calculus II reuses exactly this shape for the number two.

> **Watch out**: One reduction path may loop while another reaches normal form. By the Church-Rosser theorem, if both paths reach normal form, their results agree up to alpha renaming. When you work by hand, try **normal order**: contract the leftmost outermost redex. It reaches a normal form whenever one exists.

---

## Model 2: Reduce by Hand

> **Intuition**: Work at the pace of one substitution per arrow.  Before you draw an arrow, identify (1) which sub-expression is the redex (a `(λx.body) arg` shape) and (2) which substitution you will perform.  Write the result, draw the arrow, and look for the next redex.  The Omega term in Question 7 is the main lesson: some expressions have no normal form, so not every computation terminates.

### Critical Thinking Questions

5.  Reduce, one arrow per step, all the way to normal form: (a) $(\lambda x.\, x)\, z$; (b) $(\lambda x.\, x\, x)(\lambda y.\, y)$; (c) $(\lambda x. \lambda y.\, y)\; A\; B$ (compare with the worked example: what does *this* function select?); (d) $(\lambda f. \lambda x.\, f\, (f\, x))\; g\; a$.
6.  Expression (d)'s result applies $g$ twice.  You wrote `twice(f)` in Python in the *Functional Programming* activity.  Write the lambda calculus term and the Python side by side.  Which is which?
7.  Now reduce $(\lambda x.\, x\, x)(\lambda x.\, x\, x)$, the famous Omega.  Perform two steps.  What do you notice, and what does Omega prove about whether every expression has a normal form?
8.  In (d) you had a choice of which redex to reduce first at one point.  Try the other order.  Does the normal form change?  (The Church-Rosser theorem says it cannot; you have just collected one data point.)

---

## 3.  Alpha Renaming: When Names Collide

In `(λx.λy.x) y`, the argument `y` is free. If we put it in place of `x` without preparation, the inner `λy` binds it. This change in which binder an occurrence belongs to is **variable capture**.

**Alpha conversion** (alpha renaming) changes a binder and the occurrences it binds together. It leaves free names and occurrences bound by other lambdas alone. Pick a fresh name, such as `z`, that appears neither in the body nor in the argument. Rename the inner `λy` first, then substitute:

$$
(\lambda x. \lambda y.\, x)\; y \;=_\alpha\; (\lambda x. \lambda z.\, x)\; y \;\rightarrow_\beta\; \lambda z.\, y
$$

The `=α` line changes the spelling, not the binding. Only `→β` applies a function. The result ignores its argument and returns the same free `y` we started with.

### Step-by-step capture example (WRONG, then RIGHT):

**Wrong (capture):**

<!-- run: id=cs374-liascript-lambdacalculus1-9 viz=lambda lang=lambda -->
```
(λx.λy.x) y
# invalid result: λy.y (a naive [x := y] captures the free y under λy)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-9) <!-- code-viz link -->
`λy.y` returns its own argument. It has no free `y`, so it cannot be the intended constant function.

Right (alpha-rename first):

<!-- run: id=cs374-liascript-lambdacalculus1-10 viz=lambda lang=lambda -->
```
(λx.λy.x) y
=α   (λx.λz.x) y   # rename the inner binder to fresh z
->β  λz.y          # [x := y]: the result ignores its argument and returns free y
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-10) <!-- code-viz link -->

Python does not substitute text, so capture cannot happen: the closure keeps the outer `y`, even though the inner parameter has the same name.  The result is the constant function from the alpha-renamed line.

**In Python:**

<!-- church-py: capture -->
```python
# (λx.λy.x) y =α (λx.λz.x) y ->β λz.y
y = "free y"
const_y = (lambda x: lambda y: x)(y)
assert const_y("any argument") == "free y"
```

The reduction $(\lambda x. \lambda y.\, x\, y)\; y \rightarrow \lambda y.\, y\, y$ is wrong because:

[( )] Application associates left
[( )] The expression was already in normal form
[(X)] The substituted free y was captured by the inner binder; alpha-renaming the inner λy is required first
[( )] Beta reduction may only be applied once per expression

---

## Worked Reductions, One Redex per Line

How to read these.  `=` means the same term written differently (a name such as `TRUE` unfolded into its definition); `=α` means the same term with a bound name renamed; `->β` is exactly one beta step, and the redex it fires is marked ⟦ ⟧ on the line above it.  The substitution is written on the right, and "thrown away" means the parameter does not occur in the body, so the argument disappears without being reduced.  Every block was checked by a reducer, and the site checks re-check them on every push.

**Free variables, by the rules.**  The three rules below compute the free variables of any term.  The second term shows why you look at each occurrence and not at the letter: the far-right `x` sits inside `λy`, but `λy` binds only `y`.

```text
FV(x)       = {x}
FV(λx. M)   = FV(M) minus {x}
FV(M N)     = FV(M) ∪ FV(N)

FV(λx. x y)  = FV(x y) minus {x} = {x, y} minus {x} = {y}

FV(λx. (x (λy. y x)) z)
  the body runs right, so this is  λx. ((x (λy. y x)) z)
  FV(λy. y x)            = {y, x} minus {y}      = {x}
  FV(x (λy. y x))        = {x} ∪ {x}             = {x}
  FV((x (λy. y x)) z)    = {x} ∪ {z}             = {x, z}
  FV(λx. ...)            = {x, z} minus {x}      = {z}
```

**One term, two roads.**  `(λx.λy.x y) (λz.z) w` has two redexes at its second line.  Normal order fires the outer one:

```text
    ⟦(λx.λy.x y) (λz.z)⟧ w
->β ⟦(λy.(λz.z) y) w⟧        x := (λz.z)
->β ⟦(λz.z) w⟧               y := w
->β w                        z := w
```

Fire the inner redex `(λz.z) y` first instead, and the middle line changes but the answer does not:

```text
    ⟦(λx.λy.x y) (λz.z)⟧ w
->β (λy.⟦(λz.z) y⟧) w        x := (λz.z)
->β ⟦(λy.y) w⟧               z := y
->β w                        y := w
```

**In Python:**

<!-- church-py: two-roads -->
```python
# (λx.λy.x y) (λz.z) w ->> w, whichever redex fires first
assert (lambda x: lambda y: x(y))(lambda z: z)("w") == "w"
```

That is the Church-Rosser theorem in one example: when two orders of reduction both finish, they finish at the same normal form.

**Renaming a binder and its use.** In `λy.x y`, the last `y` belongs to `λy`, but the `y` outside the parentheses in the term below is free. On the `=α` line, change only the binder and the `y` it binds. The `->β` line then inserts the free `y` for `x`:

```text
    (λx.λy.x y) y
=α  ⟦(λx.λz.x z) y⟧   rename the inner y and its bound occurrence to z
->β λz.y z              x := y
```

**In Python:**

<!-- church-py: rename -->
```python
# (λx.λy.x y) y =α (λx.λz.x z) y ->β λz.y z
y = lambda arg: "y(" + arg + ")"   # the free y, as a function that shows its argument
result = (lambda x: lambda y: x(y))(y)
assert result("z") == "y(z)"
```

**I applied to I, and K I.** The space in `K I` means application: give the identity function `I` to `K`. The result is a function that ignores its next argument and returns `I`. With two more arguments, it returns the second:

```text
    ⟦(λx.x) (λx.x)⟧
->β λx.x              x := (λx.x)
```

```text
    K I a b
=   ⟦(λx.λy.x) I⟧ a b   unfold K
->β ⟦(λy.I) a⟧ b        x := I
->β I b                 y := a, thrown away
=   ⟦(λx.x) b⟧          unfold I
->β b                   x := b
```

**In Python:**

<!-- church-py: i-i-and-k-i -->
```python
# (λx.x) (λx.x) ->β λx.x, and K I a b ->> b
I = lambda x: x
K = lambda x: lambda y: x
assert I(I) is I
assert K(I)("a")("b") == "b"
```

**When the order decides whether you finish.** In `K I Ω`, first apply `K` to `I`. Normal order then applies the resulting function to `Ω` without reducing `Ω`:

```text
    ⟦(λx.λy.x) (λz.z)⟧ ((λw.w w) (λw.w w))
->β ⟦(λy.λz.z) ((λw.w w) (λw.w w))⟧          x := (λz.z)
->β λz.z                                     y := ((λw.w w) (λw.w w)), thrown away
```

Applicative order picks the leftmost innermost redex, so it keeps reducing `Ω` to itself before the second call. Call-by-value in Python or Scheme would also get stuck evaluating that argument, though unlike full applicative-order reduction it does not reduce inside an uncalled lambda:

```text
    ⟦(λx.λy.x) (λz.z)⟧ ((λw.w w) (λw.w w))
->β (λy.λz.z) ⟦(λw.w w) (λw.w w)⟧            x := (λz.z)
->β (λy.λz.z) ⟦(λw.w w) (λw.w w)⟧            w := (λw.w w)
->β (λy.λz.z) ⟦(λw.w w) (λw.w w)⟧            w := (λw.w w)
->β (λy.λz.z) ((λw.w w) (λw.w w))            w := (λw.w w)
```

The term has normal form `I`. Applicative order never reaches it.

Python evaluates arguments first (call-by-value), so `K(I)(OMEGA())` runs Ω before `K(I)` is ever applied.  Passing `OMEGA` itself, uncalled, gives the normal-order result.

**In Python:**

<!-- church-py: k-i-omega -->
```python
# K I Ω ->> I in normal order.  Python evaluates Ω first, so pass it as a thunk instead.
OMEGA = lambda: (lambda w: w(w))(lambda w: w(w))   # calling it recurses until Python stops it
assert K(I)(OMEGA) is I
try:
    K(I)(OMEGA())
    omega_finished = True
except RecursionError:
    omega_finished = False
assert omega_finished is False
```

---

# Part III: Runnable Models

## Model 3: Beta Reduction Step Tracer

> **Intuition**: This tracer represents lambda expressions as nested Python tuples and implements the substitution rule directly.  Before you run it, predict the output for the first two examples by applying the substitution rule by hand.  Then run the code and compare.  Watch for the alpha-rename message in the capture example: that is the mechanism you applied by hand in Section 3, now automated.

The tracer below handles a small subset of the lambda calculus (small examples need no full substitution engine) and prints each beta-reduction step.  Study the output to see exactly what the substitution rule does.

<!-- run: id=cs374-liascript-lambdacalculus1-1 viz=env -->
```python
# A Python-based beta-reduction step tracer for the lambda calculus.
# Expressions are represented as Python tuples:
#   ('var', name)
#   ('lam', param, body)
#   ('app', func, arg)

def var(name):      return ('var', name)
def lam(p, body):   return ('lam', p, body)
def app(f, a):      return ('app', f, a)

def pretty(expr, parens=False):
    """Pretty-print a lambda expression."""
    tag = expr[0]
    if tag == 'var':
        return expr[1]
    elif tag == 'lam':
        s = f"λ{expr[1]}.{pretty(expr[2])}"
        return f"({s})" if parens else s
    elif tag == 'app':
        f_str = pretty(expr[1], parens=True)
        a_str = pretty(expr[2], parens=True)
        return f"{f_str} {a_str}"

def free_vars(expr):
    """Return the set of free variable names in expr."""
    tag = expr[0]
    if tag == 'var':
        return {expr[1]}
    elif tag == 'lam':
        return free_vars(expr[2]) - {expr[1]}
    elif tag == 'app':
        return free_vars(expr[1]) | free_vars(expr[2])

_fresh_counter = [0]
def fresh(hint='z'):
    _fresh_counter[0] += 1
    return f"{hint}{_fresh_counter[0]}"

def subst(expr, var_name, replacement):
    """Substitute replacement for free occurrences of var_name in expr."""
    tag = expr[0]
    if tag == 'var':
        return replacement if expr[1] == var_name else expr
    elif tag == 'lam':
        if expr[1] == var_name:
            # Bound by this lambda - no substitution inside
            return expr
        elif expr[1] in free_vars(replacement):
            # Capture risk! Alpha-rename the bound variable first
            new_param = fresh(expr[1])
            renamed_body = subst(expr[2], expr[1], var(new_param))
            print(f"  [α-rename] {expr[1]} -> {new_param} to avoid capture")
            return lam(new_param, subst(renamed_body, var_name, replacement))
        else:
            return lam(expr[1], subst(expr[2], var_name, replacement))
    elif tag == 'app':
        return app(subst(expr[1], var_name, replacement),
                   subst(expr[2], var_name, replacement))

def step(expr):
    """Perform one outermost beta-reduction step. Returns (new_expr, did_reduce)."""
    tag = expr[0]
    if tag == 'app':
        f, a = expr[1], expr[2]
        if f[0] == 'lam':
            # This is a redex: (λx.body) arg -> body[x := arg]
            result = subst(f[2], f[1], a)
            return result, True
        # Try to reduce the function part, then the argument
        f2, reduced = step(f)
        if reduced:
            return app(f2, a), True
        a2, reduced = step(a)
        if reduced:
            return app(f, a2), True
    elif tag == 'lam':
        body2, reduced = step(expr[2])
        if reduced:
            return lam(expr[1], body2), True
    return expr, False

def normalize(expr, max_steps=20):
    """Reduce expr to normal form, printing each step."""
    print(f"  Start: {pretty(expr)}")
    for i in range(max_steps):
        new_expr, reduced = step(expr)
        if not reduced:
            print(f"  Normal form reached in {i} step(s).")
            return expr
        print(f"  Step {i+1}: {pretty(new_expr)}")
        expr = new_expr
    print("  (max steps reached)")
    return expr

# --- Demo reductions ---

print("=== (λx.x) z  [identity applied to z] ===")
e1 = app(lam('x', var('x')), var('z'))
normalize(e1)
print()

print("=== (λx.λy.x) A B  [K combinator: select first] ===")
e2 = app(app(lam('x', lam('y', var('x'))), var('A')), var('B'))
normalize(e2)
print()

print("=== (λf.λx. f(f x)) g a  [apply g twice] ===")
e3 = app(
    app(lam('f', lam('x', app(var('f'), app(var('f'), var('x'))))),
        var('g')),
    var('a'))
normalize(e3)
print()

print("=== Capture example: (λx.λy.x) y  [needs alpha-rename] ===")
e4 = app(lam('x', lam('y', var('x'))), var('y'))
normalize(e4)
print()

print("Free vars in (λx. x y):", free_vars(lam('x', app(var('x'), var('y')))))
print("Free vars in (λx.λy. x):", free_vars(lam('x', lam('y', var('x')))))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-1) <!-- code-viz link -->

### Reading the Code

- The three tuple shapes `('var', n)`, `('lam', p, b)` and `('app', f, a)` are the entire grammar of the lambda calculus.  There is nothing else to represent, which is why the tracer fits on one screen.
- `subst` is where capture avoidance lives.  It consults `free_vars` before descending into a `lam`, and it renames the bound variable if substituting would otherwise capture a free one.  Every hard part of this session is in that one check.
- `step` finds the **outermost** redex first, which is normal order.  Normal order reaches a normal form whenever one exists.  Python's own evaluation is the opposite: it evaluates arguments first.
- The tracer stops when `step` reports no redex.  That is the definition of normal form, and the precise sense in which normal form is "the answer": the tracer does not recognize a result, it only notices that nothing is left to reduce.

### Try It Yourself

Make variable capture happen, then watch renaming prevent it.

<!-- run: id=cs374-liascript-lambdacalculus1-2 viz=env -->
```python
def free_vars(e):
    tag = e[0]
    if tag == "var": return {e[1]}
    if tag == "lam": return free_vars(e[2]) - {e[1]}
    return free_vars(e[1]) | free_vars(e[2])

def show(e):
    tag = e[0]
    if tag == "var": return e[1]
    if tag == "lam": return "(\\" + e[1] + "." + show(e[2]) + ")"
    return "(" + show(e[1]) + " " + show(e[2]) + ")"

def fresh(name, avoid):
    n = name
    while n in avoid:
        n += "'"
    return n

def subst(body, var, value, rename=True):
    """body[var := value].  Pass rename=False to watch capture happen."""
    tag = body[0]
    if tag == "var":
        return value if body[1] == var else body
    if tag == "app":
        return ("app", subst(body[1], var, value, rename),
                       subst(body[2], var, value, rename))
    param, inner = body[1], body[2]
    if param == var:
        return body                        # var is shadowed here; stop
    if rename and param in free_vars(value):
        new = fresh(param, free_vars(value) | free_vars(inner))
        inner = subst(inner, param, ("var", new), rename)
        param = new
    return ("lam", param, subst(inner, var, value, rename))

# The classic case. Substituting y for x inside a binder that ALSO binds y.
term  = ("lam", "y", ("app", ("var", "x"), ("var", "y")))
value = ("var", "y")

print("=== Substituting y for x inside " + show(term) + " ===")
print("  value being substituted: " + show(value))

bad  = subst(term, "x", value, rename=False)
good = subst(term, "x", value, rename=True)

print("\n  WITHOUT renaming: " + show(bad))
print("     The free y was CAPTURED by the inner binder. Both y's are now")
print("     the bound one, and the term means something else entirely.")
print("\n  WITH renaming:    " + show(good))
print("     The binder was renamed first, so the free y stays free.")

print("\n  free vars without renaming: " + str(sorted(free_vars(bad))))
print("  free vars with renaming:    " + str(sorted(free_vars(good))))

# TODO 1: the correct result should still have y free. Does the bad one?
#         The printed sets above answer it; say why that IS the bug.

# TODO 2: build a term where capture changes the ANSWER, not just the
#         names. Apply both results to something and show they differ.

# TODO 3: alpha-equivalence says two terms are the same if they differ only
#         in bound names. Write alpha_eq(a, b) that decides it, by renaming
#         both to a canonical form as you walk.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-2) <!-- code-viz link -->

Expected output: without renaming you get a term whose free-variable set is empty; with renaming, `y` is still free.  A substitution that changes which variables are free has changed the meaning.  Alpha renaming exists to prevent exactly that.

### Critical Thinking Questions

9.  The tracer prints each beta-reduction step.  For the K-combinator example `(λx.λy.x) A B`, write out both steps in the mathematical notation $\rightarrow_\beta$ and match each printed line to one step.
10.  When does the tracer print an alpha-rename message?  Trace the capture example by hand first, then run the code to verify.  Identify the exact variable that was at risk of capture, and explain why the renamed variable avoids it.
11.  The `free_vars` function returns a set.  Why a set rather than a list, and how does `free_vars` influence the substitution decision inside `subst`?
12.  The `step` function applies the outermost redex first (normal order).  How would the output change for the "apply g twice" example if you always reduced the innermost redex instead (applicative order)?  Which order does Python use when evaluating function calls?

---

## Model 3b: Interactive Reduction Simulator

> **Self-paced today.**  Models 3b, 4, and 5 are after-class work; see How Today Runs at the top of this page.

> **Intuition**: This simulator uses Python dataclasses (`Var`, `Lam`, `App`) to represent the three syntactic forms as Python objects, so the structure of each expression is explicit and easy to inspect.  Use it to check your hand reductions from Model 2: build the same expression you reduced on the whiteboard, run `normalize`, and verify that the steps match.  Note that the `subst` function here does not implement full capture-avoiding renaming.  Compare it with Model 3 to see what is missing.

Build any lambda expression from the `Var`, `Lam`, and `App` building blocks, then watch each substitution step.  Build the expression you want, call `normalize(...)`, and compare the output with your whiteboard work.

<!-- run: id=cs374-liascript-lambdacalculus1-3 viz=env -->
```python
# A simple substitution-based reducer for lambda calculus
# Represents: Var(name), Lam(param, body), App(fun, arg)

from dataclasses import dataclass
from typing import Any

@dataclass
class Var:
    name: str
    def __str__(self): return self.name

@dataclass
class Lam:
    param: str
    body: Any
    def __str__(self): return f"(λ{self.param}.{self.body})"

@dataclass
class App:
    fun: Any
    arg: Any
    def __str__(self): return f"({self.fun} {self.arg})"

def subst(expr, var, value):
    """Substitute value for var in expr (capture-avoiding for Var only)."""
    if isinstance(expr, Var):
        return value if expr.name == var else expr
    if isinstance(expr, Lam):
        if expr.param == var:  # bound variable shadows
            return expr
        return Lam(expr.param, subst(expr.body, var, value))
    if isinstance(expr, App):
        return App(subst(expr.fun, var, value), subst(expr.arg, var, value))

def reduce_one(expr, depth=0):
    """Try one beta-reduction step. Return (new_expr, True) if reduced."""
    if isinstance(expr, App):
        if isinstance(expr.fun, Lam):
            # Beta reduction: (λx.body) arg -> [x:=arg] body
            result = subst(expr.fun.body, expr.fun.param, expr.arg)
            print(f"  ->β {result}")
            return result, True
        # Try reducing inside
        new_fun, r1 = reduce_one(expr.fun)
        if r1: return App(new_fun, expr.arg), True
        new_arg, r2 = reduce_one(expr.arg)
        if r2: return App(expr.fun, new_arg), True
    return expr, False

def normalize(expr, limit=20):
    """Reduce to normal form, printing each step."""
    print(f"  {expr}")
    for _ in range(limit):
        expr, reduced = reduce_one(expr)
        if not reduced:
            print(f"  = {expr} (normal form)")
            return expr
    print("  ... (did not terminate)")
    return expr

# Identity: (λx.x) 5
print("Identity: (λx.x) 5")
normalize(App(Lam("x", Var("x")), Var("5")))

# Constant: (λx.λy.x) a b
print("\nConstant: ((λx.λy.x) a) b")
normalize(App(App(Lam("x", Lam("y", Var("x"))), Var("a")), Var("b")))

# Self-application: (λx.x x) (λx.x)
print("\nSelf-apply identity to identity: (λx.x x)(λy.y)")
normalize(App(Lam("x", App(Var("x"), Var("x"))), Lam("y", Var("y"))))

# Apply-twice: (λf.λx.f(f x)) g a
print("\nApply-twice: (λf.λx.f(f x)) g a")
normalize(App(App(Lam("f", Lam("x", App(Var("f"), App(Var("f"), Var("x"))))), Var("g")), Var("a")))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-3) <!-- code-viz link -->

---

## Model 4: Alpha Equivalence Checker

> **Intuition**: De Bruijn indices settle alpha equivalence without names.  Instead of naming each bound variable, replace it with a number that says "I am bound by the lambda this many steps outward."  Under this scheme, `λx.x` and `λy.y` both become `λ_.#0`: the bound variable has index 0, meaning the nearest enclosing lambda.  Two expressions are alpha-equivalent exactly when their de Bruijn representations are identical.  Free variables keep their names, because they refer to the same outside binding no matter how you rename.

Two lambda expressions are alpha-equivalent ($=_\alpha$) when you can turn one into the other by consistently renaming bound variables.  They mean the same thing; only the choice of parameter names differs.

<!-- run: id=cs374-liascript-lambdacalculus1-4 viz=env -->
```python
# Alpha-equivalence checker using de Bruijn indices.
# Replace each bound variable with the numeric "distance" to its binder.
# Free variables keep their names.  Then structural equality = alpha-equiv.

def to_debruijn(expr, env=None):
    """
    Convert to de Bruijn index representation.
    env: list of bound variable names, innermost first.
    Returns a new structure using integers for bound vars, strings for free vars.
    """
    if env is None:
        env = []
    tag = expr[0]
    if tag == 'var':
        name = expr[1]
        if name in env:
            return ('idx', env.index(name))   # bound: replace with depth
        else:
            return ('free', name)              # free: keep name
    elif tag == 'lam':
        param = expr[1]
        new_env = [param] + env
        return ('lam_db', to_debruijn(expr[2], new_env))
    elif tag == 'app':
        return ('app', to_debruijn(expr[1], env), to_debruijn(expr[2], env))

def alpha_equiv(e1, e2):
    """Return True iff e1 and e2 are alpha-equivalent."""
    return to_debruijn(e1) == to_debruijn(e2)

def pretty(expr, parens=False):
    tag = expr[0]
    if tag == 'var':   return expr[1]
    if tag == 'lam':   
        s = f"λ{expr[1]}.{pretty(expr[2])}"
        return f"({s})" if parens else s
    if tag == 'app':   
        return f"{pretty(expr[1], True)} {pretty(expr[2], True)}"

var  = lambda n:    ('var', n)
lam  = lambda p, b: ('lam', p, b)
app  = lambda f, a: ('app', f, a)

# --- Test pairs ---
pairs = [
    # (description, expr1, expr2, expected)
    ("λx.x  vs  λy.y  (identity, different names)",
     lam('x', var('x')),
     lam('y', var('y')),
     True),

    ("λx.λy.x  vs  λa.λb.a  (K combinator, renamed)",
     lam('x', lam('y', var('x'))),
     lam('a', lam('b', var('a'))),
     True),

    ("λx.λy.x  vs  λx.λy.y  (K vs K', pick first vs second)",
     lam('x', lam('y', var('x'))),
     lam('x', lam('y', var('y'))),
     False),

    ("λx.x y  vs  λz.z y  (free y preserved)",
     lam('x', app(var('x'), var('y'))),
     lam('z', app(var('z'), var('y'))),
     True),

    ("λx.x y  vs  λx.x w  (different free variables)",
     lam('x', app(var('x'), var('y'))),
     lam('x', app(var('x'), var('w'))),
     False),
]

print(f"{'Expression 1':<30} {'Expression 2':<30} {'α-equiv?':<10} {'Correct?'}")
print("-" * 85)
for desc, e1, e2, expected in pairs:
    result = alpha_equiv(e1, e2)
    correct = "YES" if result == expected else "NO (BUG)"
    print(f"{pretty(e1):<30} {pretty(e2):<30} {str(result):<10} {correct}")
    print(f"  ({desc})")

print()
print("De Bruijn indices for λx.λy.x:")
print(" ", to_debruijn(lam('x', lam('y', var('x')))))
print("De Bruijn indices for λa.λb.a:")
print(" ", to_debruijn(lam('a', lam('b', var('a')))))
print("They match -> alpha-equivalent.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-4) <!-- code-viz link -->

### Critical Thinking Questions

13.  De Bruijn indices replace variable names with distances to the binder.  For `λx.λy.x`, the `x` in the body has index 1 (one lambda up).  Confirm this by reading the printed de Bruijn structure, and explain why index 0 would mean "bound by the innermost lambda."
14.  The checker says `λx.x y` is alpha-equivalent to `λz.z y`.  Why must the free variable `y` stay a name (not an index) for the comparison to be correct?  What would go wrong if free variables were also replaced by indices?
15.  Two expressions with different de Bruijn representations are never alpha-equivalent.  Prove this claim in two sentences by referring to what de Bruijn indices encode.
16.  In the AST activity's trees, when do two AST nodes represent "the same" computation?  Is that relation alpha equivalence, beta-normal-form equality, or something else?  Give a concrete example where the distinction matters.

---

## Model 5: Free vs Bound Variables and WHNF

> **Intuition**: Weak head normal form (WHNF) is the "good enough" answer for lazy evaluation.  An expression is in WHNF when its outermost position is not a redex: it is a variable, a lambda, or an application whose function part is not a lambda.  Haskell stops here rather than reducing everything inside.  That is how it can represent infinite lists: the spine of the list is in WHNF (a cons cell whose tail is an unevaluated thunk), and the tail is reduced only when you ask for the next element.

Weak Head Normal Form (WHNF) is a partial normal form used by lazy languages such as Haskell.  An expression is in WHNF when its outermost form is not a redex, even if sub-expressions remain unreduced.  Full normal form is stricter: no redexes remain anywhere.

<!-- run: id=cs374-liascript-lambdacalculus1-5 viz=env -->
```python
# Demonstrate free/bound variable analysis and WHNF detection.

var  = lambda n:    ('var', n)
lam  = lambda p, b: ('lam', p, b)
app  = lambda f, a: ('app', f, a)

def free_vars(expr):
    tag = expr[0]
    if tag == 'var':  return {expr[1]}
    if tag == 'lam':  return free_vars(expr[2]) - {expr[1]}
    if tag == 'app':  return free_vars(expr[1]) | free_vars(expr[2])

def bound_vars(expr):
    """Return the set of all bound variable names in expr."""
    tag = expr[0]
    if tag == 'var':  return set()
    if tag == 'lam':  return {expr[1]} | bound_vars(expr[2])
    if tag == 'app':  return bound_vars(expr[1]) | bound_vars(expr[2])

def is_whnf(expr):
    """
    An expression is in Weak Head Normal Form if:
    - It is a variable, OR
    - It is a lambda abstraction (regardless of body), OR
    - It is an application whose head (leftmost function position) is NOT a lambda
      (i.e., the outermost application is not a redex).
    """
    tag = expr[0]
    if tag == 'var':  return True   # variable: trivially WHNF
    if tag == 'lam':  return True   # abstraction: WHNF (body may have redexes)
    if tag == 'app':
        # A redex (λx.body) arg is NOT in WHNF
        if expr[1][0] == 'lam':
            return False
        # Otherwise, the head is not a lambda - WHNF (even if args have redexes)
        return True

def has_redex(expr):
    """True if expr contains any beta redex anywhere."""
    tag = expr[0]
    if tag == 'var':  return False
    if tag == 'lam':  return has_redex(expr[2])
    if tag == 'app':
        if expr[1][0] == 'lam':  return True   # outermost is a redex
        return has_redex(expr[1]) or has_redex(expr[2])

def classify(expr, name):
    fv = free_vars(expr)
    bv = bound_vars(expr)
    whnf = is_whnf(expr)
    nf   = not has_redex(expr)
    print(f"{name}:")
    print(f"  Free vars : {fv if fv else '∅'}")
    print(f"  Bound vars: {bv if bv else '∅'}")
    print(f"  WHNF?     : {whnf}")
    print(f"  Normal form? : {nf}")
    print()

# λx.x  - identity: no free vars, x is bound; is a lambda so WHNF
classify(lam('x', var('x')), "λx.x")

# λx. x y  - y is free
classify(lam('x', app(var('x'), var('y'))), "λx.(x y)")

# (λx.x) z  - outermost is a redex: NOT WHNF, NOT normal form
classify(app(lam('x', var('x')), var('z')), "(λx.x) z")

# f ((λx.x) z)  - outermost head is free var f: IS WHNF, but NOT normal form
classify(app(var('f'), app(lam('x', var('x')), var('z'))), "f ((λx.x) z)")

# λy. (λx.x) z  - lambda at top: IS WHNF; body has redex, so NOT full NF
classify(lam('y', app(lam('x', var('x')), var('z'))), "λy.((λx.x) z)")

print("Key distinction:")
print("  Normal Form  - no redexes ANYWHERE in the expression.")
print("  WHNF         - outermost position is not a redex (body may still have them).")
print("  Lazy evaluation (Haskell) only reduces to WHNF: avoids evaluating")
print("  unreachable subexpressions, enabling infinite data structures.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-lambdacalculus1-5) <!-- code-viz link -->

### Critical Thinking Questions

17.  The expression `f ((λx.x) z)` is in WHNF but not in normal form.  Explain precisely why: what makes it WHNF, and where is the remaining redex?
18.  Haskell evaluates to WHNF rather than full normal form.  Write a Python example where evaluating an argument before it is needed causes an error or an infinite loop that lazy (WHNF) evaluation would avoid.
19.  The `bound_vars` function returns all bound variable names, not only the one bound at the outermost lambda.  In the expression `λx. λy. x`, both `x` and `y` are bound.  Explain why knowing the full set of bound variable names matters when performing a substitution.
20.  Connect WHNF to Scheme: when Scheme evaluates a call, does it evaluate the argument before or after it looks up the function?  What evaluation strategy does that correspond to, and what is its name?

---

# Part IV: Synthesis and Practice

---
**In-class work stops here.**  Everything below is homework and going-deeper material.  Attempt the exercises before the related assignment.

# Check Your Understanding

The lambda calculus has exactly three syntactic forms. They are:

[(X)] Variable, abstraction (`\x.E`), and application (`E1 E2`)
[( )] Variable, number, and function
[( )] Abstraction, application, and conditional
[( )] Variable, application, and recursion

---

Beta reduction of `(\x.B) A` means:

[(X)] Substitute `A` for every free occurrence of `x` in `B`
[( )] Evaluate `A`, then evaluate `B`
[( )] Rename `x` to `A` throughout `B`, bound occurrences included
[( )] Apply `B` to `A`

---

Alpha renaming exists to prevent:

[(X)] Variable capture: a free variable in the substituted term being swallowed by a binder it lands inside
[( )] Infinite reduction sequences
[( )] Name collisions between unrelated functions
[( )] Ambiguity in the parser

---

Normal-order reduction always reduces the outermost redex first. Its guarantee is:

[(X)] If a normal form exists, normal order finds it; applicative order may diverge instead
[( )] It always terminates
[( )] It takes the fewest steps
[( )] It matches how Python evaluates function calls

---

A term is in normal form when:

[(X)] It contains no redex anywhere, so no reduction step applies
[( )] It has been reduced at least once
[( )] Its outermost form is a lambda
[( )] It contains no free variables

---

## 4.  Exercises

1.  *Reduction portfolio.*  Reduce to normal form, showing every step: $(\lambda x.\, x)(\lambda y.\, y)(z)$; $(\lambda f.\, f\, a)(\lambda x.\, x)$; $(\lambda x. \lambda y.\, y\, x)\; p\; (\lambda q.\, q)$; and one capture trap of your own design, solved with explicit alpha renaming.
2.  *Python mirror.*  Express the first three terms from exercise 1 as Python lambdas, and verify by running them that each normal form matches Python's answer (use strings or small functions as stand-ins for the free variables).
3.  *Currying made real.*  Write Python's `add = lambda x: lambda y: x + y` and call `add(3)(4)`.  Then write the lambda calculus term it transliterates.  In one sentence, say what partial application (`add(3)` alone) means in both notations.
4.  *The scope bridge.*  Write a paragraph that maps the vocabulary from the calculus to Scheme and Python: λ-binder and a `lambda` parameter or a `let`; free variable and a name resolved outside the function; alpha renaming and picking a fresh local name.  Keep it for *Binding and Scope*.

---

## Reflection Prompt

In your notebook: Church built this system in 1936 to study what "computable" means, with no machine in mind, and it turned out equivalent to Turing's machines.  Does it change your view of programming to learn that its functional core predates computers?  What, then, is a programming language about?

---

## 5.  Further Reading

- Raul Rojas.  "A Tutorial Introduction to the Lambda Calculus" (online): short and gentle.
- Henk Barendregt and Erik Barendsen.  "Introduction to Lambda Calculus" (online notes), for the formal substitution definition.
- Gabriel Lebec.  "Lambda as JS, or A Flock of Functions" (talk and slides), which Part 2 follows: https://speakerdeck.com/glebec/lambda-as-js-or-a-flock-of-functions-combinators-lambda-calculus-and-church-encodings-in-javascript
- **Lambda-Py / pycombinator**: combinators and Church encodings in Python.  Run the calculus interactively in your browser: https://finsberg.github.io/pycombinator/docs/lambda-talk.html, and try the reductions from today's module without installing anything.
- [Implementing a Lambda Calculus Reducer](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LambdaCalculusReducer): combinatory logic and the SKI calculus (S, K, I, B, C, W), deriving B and C from S and K, bracket abstraction, and point-free programming.  The Team Language Project's optional [lambda-calculus core extension](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LanguageExtensions) builds on this.
- [Typing Disciplines](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/TypingDisciplines): product and sum types.  Pattern matching on nested structures is in the Modern Language Features material; safe lookups, Maybe-style values, and symbolic differentiation over an expression tree make good self-study exercises.

---

Up next: *Lambda Calculus II* builds booleans, numbers, and arithmetic from nothing but these functions.  You will reduce those Church encodings by hand.


---

# Part IV: Practical Lambdas in Python and JavaScript

The `lambda` in the calculus and the `lambda` in Python are the same idea: an anonymous function.  This part shows what that is good for outside the theory: transforming, filtering and combining lists with a short function written right where it is needed.  The programs are in the course repository as [`pythonic.py`](https://www.billmongan.com/Ursinus-CS374-Fall2026/files/examples/lambda/pythonic.py) and [`arrays.js`](https://www.billmongan.com/Ursinus-CS374-Fall2026/files/examples/lambda/arrays.js).

## Pythonic Lambdas

List comprehensions, `map`, `filter`, `reduce`, `sorted` with `key=lambda`, `any` and `all`, and dictionary and set comprehensions.  Each comprehension is shown next to the `map` or `filter` form that means the same thing.  Watch the **Gotchas** section at the end: a lambda created in a loop captures the *variable*, not its value.

```python
# pythonic.py: practical lambdas, comprehensions and friends.  Run: python3 pythonic.py
from functools import reduce

nums  = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
words = ["pear", "fig", "banana", "kiwi", "apple", "plum"]

print("=== Lambdas are anonymous functions ===")
square = lambda x: x * x
add    = lambda a, b: a + b
print("square(7)    =", square(7))
print("add(2, 3)    =", add(2, 3))
print("(lambda x: x + 1)(41) =", (lambda x: x + 1)(41), " (call it on the spot)")
print("curried add  =", (lambda a: lambda b: a + b)(2)(3), " (the calculus way: one argument at a time)")

print()
print("=== List comprehensions ===")
print("squares          =", [n * n for n in nums])
print("evens            =", [n for n in nums if n % 2 == 0])
print("odd squares      =", [n * n for n in nums if n % 2 == 1])
print("lengths          =", [len(w) for w in words])
print("upper, long only =", [w.upper() for w in words if len(w) > 4])
print("pairs (nested)   =", [(a, b) for a in (1, 2, 3) for b in "ab"])
print("flatten          =", [x for row in [[1, 2], [3], [4, 5]] for x in row])
print("if/else in expr  =", ["even" if n % 2 == 0 else "odd" for n in nums[:4]])

print()
print("=== map, filter, reduce with lambdas ===")
print("map     =", list(map(lambda n: n * n, nums)))
print("filter  =", list(filter(lambda n: n % 2 == 0, nums)))
print("reduce sum     =", reduce(lambda acc, n: acc + n, nums))
print("reduce product =", reduce(lambda acc, n: acc * n, nums[:5]))
print("reduce max     =", reduce(lambda a, b: a if a > b else b, nums))
print("map two lists  =", list(map(lambda a, b: a + b, [1, 2, 3], [10, 20, 30])))
print("pipeline       =", reduce(lambda acc, n: acc + n,
                                  map(lambda n: n * n, filter(lambda n: n % 2 == 0, nums))))
print("same, as a generator expression =", sum(n * n for n in nums if n % 2 == 0))

print()
print("=== sorted, min, max with key=lambda ===")
print("by length         =", sorted(words, key=lambda w: len(w)))
print("by length, then a-z =", sorted(words, key=lambda w: (len(w), w)))
print("longest first     =", sorted(words, key=lambda w: -len(w)))
print("reverse=True      =", sorted(words, key=lambda w: w[-1], reverse=True), " (by last letter)")
people = [("Ada", 36), ("Grace", 45), ("Alan", 41)]
print("people by age     =", sorted(people, key=lambda p: p[1]))
print("youngest          =", min(people, key=lambda p: p[1]))
print("longest word      =", max(words, key=lambda w: len(w)))

print()
print("=== any, all ===")
print("any even?         =", any(n % 2 == 0 for n in nums))
print("all positive?     =", all(n > 0 for n in nums))
print("all even?         =", all(n % 2 == 0 for n in nums))
print("any word has 'z'? =", any("z" in w for w in words))
print("empty any / all   =", any([]), all([]), " (all of nothing is True)")

print()
print("=== Dict and set comprehensions ===")
print("word -> length    =", {w: len(w) for w in words})
print("n -> n squared    =", {n: n * n for n in range(1, 6)})
print("swap keys/values  =", {v: k for k, v in {"a": 1, "b": 2}.items()})
print("set of lengths    =", sorted({len(w) for w in words}))
print("first letters     =", sorted({w[0] for w in words}))
print("group by length   =", {k: [w for w in words if len(w) == k] for k in sorted({len(w) for w in words})})
print("dict from zip     =", dict(zip(["x", "y", "z"], [1, 2, 3])))
print("enumerate         =", [(i, w) for i, w in enumerate(words[:3])])

print()
print("=== Gotchas ===")
fs = [lambda: i for i in range(3)]
print("late binding      =", [f() for f in fs], " (every lambda sees the final i)")
fs = [lambda i=i: i for i in range(3)]
print("default arg fixes =", [f() for f in fs], " (bind i at definition time)")
make_adder = lambda n: lambda x: x + n
add5 = make_adder(5)
print("closure adder     =", add5(10), " (make_adder returns a function: a closure)")
print("dispatch table    =", {op: f(6, 3) for op, f in {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
                                                      "*": lambda a, b: a * b, "/": lambda a, b: a / b}.items()})
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

Expected output:

```text
=== Lambdas are anonymous functions ===
square(7)    = 49
add(2, 3)    = 5
(lambda x: x + 1)(41) = 42  (call it on the spot)
curried add  = 5  (the calculus way: one argument at a time)

=== List comprehensions ===
squares          = [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
evens            = [2, 4, 6, 8, 10]
odd squares      = [1, 9, 25, 49, 81]
lengths          = [4, 3, 6, 4, 5, 4]
upper, long only = ['BANANA', 'APPLE']
pairs (nested)   = [(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b'), (3, 'a'), (3, 'b')]
flatten          = [1, 2, 3, 4, 5]
if/else in expr  = ['odd', 'even', 'odd', 'even']

=== map, filter, reduce with lambdas ===
map     = [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
filter  = [2, 4, 6, 8, 10]
reduce sum     = 55
reduce product = 120
reduce max     = 10
map two lists  = [11, 22, 33]
pipeline       = 220
same, as a generator expression = 220

=== sorted, min, max with key=lambda ===
by length         = ['fig', 'pear', 'kiwi', 'plum', 'apple', 'banana']
by length, then a-z = ['fig', 'kiwi', 'pear', 'plum', 'apple', 'banana']
longest first     = ['banana', 'apple', 'pear', 'kiwi', 'plum', 'fig']
reverse=True      = ['pear', 'plum', 'kiwi', 'fig', 'apple', 'banana']  (by last letter)
people by age     = [('Ada', 36), ('Alan', 41), ('Grace', 45)]
youngest          = ('Ada', 36)
longest word      = banana

=== any, all ===
any even?         = True
all positive?     = True
all even?         = False
any word has 'z'? = False
empty any / all   = False True  (all of nothing is True)

=== Dict and set comprehensions ===
word -> length    = {'pear': 4, 'fig': 3, 'banana': 6, 'kiwi': 4, 'apple': 5, 'plum': 4}
n -> n squared    = {1: 1, 2: 4, 3: 9, 4: 16, 5: 25}
swap keys/values  = {1: 'a', 2: 'b'}
set of lengths    = [3, 4, 5, 6]
first letters     = ['a', 'b', 'f', 'k', 'p']
group by length   = {3: ['fig'], 4: ['pear', 'kiwi', 'plum'], 5: ['apple'], 6: ['banana']}
dict from zip     = {'x': 1, 'y': 2, 'z': 3}
enumerate         = [(0, 'pear'), (1, 'fig'), (2, 'banana')]

=== Gotchas ===
late binding      = [2, 2, 2]  (every lambda sees the final i)
default arg fixes = [0, 1, 2]  (bind i at definition time)
closure adder     = 15  (make_adder returns a function: a closure)
dispatch table    = {'+': 9, '-': 3, '*': 18, '/': 2.0}
```

### Use a lambda to choose what to compare

Suppose you want the highest score, but you also want to know who earned it. Give `max` a function that looks only at the score. Python calls the function on each `(name, score)` pair and returns the original pair with the largest key. `sorted` works the same way: it uses the keys to order the original items, not to replace them.

```python
tasks = [{"name": "Write tests", "priority": 2}, {"name": "Fix login", "priority": 1}]
scores = {"Ada": 92, "Grace": 97}
words = ["pear", "fig", "plum", "kiwi"]

print(sorted(tasks, key=lambda task: task["priority"]))
print(max(scores.items(), key=lambda pair: pair[1]))
print(sorted(words, key=lambda word: (len(word), word)))
```

```text
[{'name': 'Fix login', 'priority': 1}, {'name': 'Write tests', 'priority': 2}]
('Grace', 97)
['fig', 'kiwi', 'pear', 'plum']
```

- `task["priority"]` gives a numeric key, so priority `1` sorts before `2`. The result still contains the full task dictionaries.
- `pair[1]` gives the score, so `97` wins. The result still includes the name, `Grace`.
- `(len(word), word)` gives two keys in order. Python compares the lengths first. When lengths tie, it compares the words, so `kiwi` comes before `pear`.

### Find the student with the highest average

This time, each name maps to a dictionary of test scores. Iterating over `scores` gives the student names. The lambda takes one name, looks up that student's test scores, and returns their average. `max` compares those averages but returns the original name. Charlie's average is 94, so `winner` is `'Charlie'`.

```python
from statistics import mean

scores = {"Alan": {"test1": 90, "test2": 92}, "Bob": {"test1": 43, "test2": 99}, "Charlie": {"test1": 88, "test2": 100}}
winner = max(scores, key=lambda name: mean(scores[name].values()))  # 'Charlie'
print(winner)
```

```text
Charlie
```

## Arrow Functions and Array Iteration in JavaScript

The same ideas with JavaScript's arrow functions and the array methods `map`, `filter`, `reduce`, `sort`, `some`, `every`, `find`, `forEach`, and `flatMap`.  Notice two traps in the output: the default `sort()` compares numbers as strings, and `["1", "2", "3"].map(parseInt)` does not give `[1, 2, 3]`, because `parseInt` also receives the index.

```javascript
// arrays.js: arrow functions and array iteration.  Run: node arrays.js
const show = (label, v) => console.log(label.padEnd(20) + "= " + JSON.stringify(v));

const nums  = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
const words = ["pear", "fig", "banana", "kiwi", "apple", "plum"];

console.log("=== Arrow functions are anonymous functions ===");
const square = x => x * x;
const add    = (a, b) => a + b;
show("square(7)", square(7));
show("add(2, 3)", add(2, 3));
show("(x => x + 1)(41)", (x => x + 1)(41));
show("curried add", (a => b => a + b)(2)(3));

console.log("");
console.log("=== map, filter, reduce ===");
show("map squares", nums.map(n => n * n));
show("filter evens", nums.filter(n => n % 2 === 0));
show("map lengths", words.map(w => w.length));
show("upper, long only", words.filter(w => w.length > 4).map(w => w.toUpperCase()));
show("reduce sum", nums.reduce((acc, n) => acc + n, 0));
show("reduce product", nums.slice(0, 5).reduce((acc, n) => acc * n, 1));
show("reduce max", nums.reduce((a, b) => (a > b ? a : b)));
show("pipeline", nums.filter(n => n % 2 === 0).map(n => n * n).reduce((a, b) => a + b, 0));
show("map with index", words.slice(0, 3).map((w, i) => [i, w]));
show("flatMap", [[1, 2], [3], [4, 5]].flatMap(row => row));
show("pairs (nested)", [1, 2, 3].flatMap(a => ["a", "b"].map(b => [a, b])));
show("group by length", words.reduce((acc, w) => ({ ...acc, [w.length]: [...(acc[w.length] || []), w] }), {}));

console.log("");
console.log("=== some, every, find, includes ===");
show("some even?", nums.some(n => n % 2 === 0));
show("every positive?", nums.every(n => n > 0));
show("every even?", nums.every(n => n % 2 === 0));
show("some word has z?", words.some(w => w.includes("z")));
show("find first > 4", nums.find(n => n > 4));
show("findIndex 'kiwi'", words.findIndex(w => w === "kiwi"));
show("empty some/every", [[].some(x => x), [].every(x => x)]);

console.log("");
console.log("=== sort with a comparator ===");
show("default sort", [10, 9, 1, 100].sort());                 // compares as strings!
show("numeric sort", [10, 9, 1, 100].sort((a, b) => a - b));
show("by length", [...words].sort((a, b) => a.length - b.length));
show("length, then a-z", [...words].sort((a, b) => a.length - b.length || a.localeCompare(b)));
show("longest first", [...words].sort((a, b) => b.length - a.length));
const people = [{ name: "Ada", age: 36 }, { name: "Grace", age: 45 }, { name: "Alan", age: 41 }];
show("people by age", [...people].sort((a, b) => a.age - b.age).map(p => p.name));
show("youngest", people.reduce((a, b) => (a.age < b.age ? a : b)).name);

console.log("");
console.log("=== forEach, objects, Map and Set ===");
const seen = [];
words.slice(0, 3).forEach((w, i) => seen.push(`${i}:${w}`));
show("forEach pushes", seen);
show("word -> length", Object.fromEntries(words.map(w => [w, w.length])));
show("swap keys/values", Object.fromEntries(Object.entries({ a: 1, b: 2 }).map(([k, v]) => [v, k])));
show("set of lengths", [...new Set(words.map(w => w.length))].sort((a, b) => a - b));
show("first letters", [...new Set(words.map(w => w[0]))].sort());
show("zip into object", Object.fromEntries(["x", "y", "z"].map((k, i) => [k, [1, 2, 3][i]])));
show("Map entries", [...new Map(words.slice(0, 2).map(w => [w, w.length]))]);

console.log("");
console.log("=== Gotchas ===");
const bad = [];
for (var i = 0; i < 3; i++) bad.push(() => i);
show("var late binding", bad.map(f => f()));          // every closure shares one i
const good = [];
for (let j = 0; j < 3; j++) good.push(() => j);
show("let fixes it", good.map(f => f()));               // a fresh j per iteration
const makeAdder = n => x => x + n;
show("closure adder", makeAdder(5)(10));
show("dispatch table", Object.fromEntries(Object.entries({
  "+": (a, b) => a + b, "-": (a, b) => a - b, "*": (a, b) => a * b, "/": (a, b) => a / b,
}).map(([op, f]) => [op, f(6, 3)])));
show("map(parseInt) trap", ["1", "2", "3"].map(parseInt).map(String));  // parseInt gets (value, index)
show("map(Number) fine", ["1", "2", "3"].map(Number));
```
<script>
@input
</script>

Expected output:

```text
=== Arrow functions are anonymous functions ===
square(7)           = 49
add(2, 3)           = 5
(x => x + 1)(41)    = 42
curried add         = 5

=== map, filter, reduce ===
map squares         = [1,4,9,16,25,36,49,64,81,100]
filter evens        = [2,4,6,8,10]
map lengths         = [4,3,6,4,5,4]
upper, long only    = ["BANANA","APPLE"]
reduce sum          = 55
reduce product      = 120
reduce max          = 10
pipeline            = 220
map with index      = [[0,"pear"],[1,"fig"],[2,"banana"]]
flatMap             = [1,2,3,4,5]
pairs (nested)      = [[1,"a"],[1,"b"],[2,"a"],[2,"b"],[3,"a"],[3,"b"]]
group by length     = {"3":["fig"],"4":["pear","kiwi","plum"],"5":["apple"],"6":["banana"]}

=== some, every, find, includes ===
some even?          = true
every positive?     = true
every even?         = false
some word has z?    = false
find first > 4      = 5
findIndex 'kiwi'    = 3
empty some/every    = [false,true]

=== sort with a comparator ===
default sort        = [1,10,100,9]
numeric sort        = [1,9,10,100]
by length           = ["fig","pear","kiwi","plum","apple","banana"]
length, then a-z    = ["fig","kiwi","pear","plum","apple","banana"]
longest first       = ["banana","apple","pear","kiwi","plum","fig"]
people by age       = ["Ada","Alan","Grace"]
youngest            = "Ada"

=== forEach, objects, Map and Set ===
forEach pushes      = ["0:pear","1:fig","2:banana"]
word -> length      = {"pear":4,"fig":3,"banana":6,"kiwi":4,"apple":5,"plum":4}
swap keys/values    = {"1":"a","2":"b"}
set of lengths      = [3,4,5,6]
first letters       = ["a","b","f","k","p"]
zip into object     = {"x":1,"y":2,"z":3}
Map entries         = [["pear",4],["fig",3]]

=== Gotchas ===
var late binding    = [3,3,3]
let fixes it        = [0,1,2]
closure adder       = 15
dispatch table      = {"+":9,"-":3,"*":18,"/":2}
map(parseInt) trap  = ["1","NaN","NaN"]
map(Number) fine    = [1,2,3]
```

### Critical Thinking Questions

> **CTQ 4.1** `[n * n for n in nums if n % 2 == 0]` and `list(map(lambda n: n * n, filter(lambda n: n % 2 == 0, nums)))` give the same list.  Which reads better, and which one would you write in a code review?

> **CTQ 4.2** `sorted(words, key=lambda w: (len(w), w))` sorts by length and then alphabetically.  How does a tuple key do that, and what is the equivalent comparator in JavaScript?

> **CTQ 4.3** Predict `[f() for f in [lambda: i for i in range(3)]]`, then run it.  Why is the answer not `[0, 1, 2]`, and what does `lambda i=i: i` change?

### Try It Yourself

```python
words = ["pear", "fig", "banana", "kiwi", "apple", "plum"]

# TODO 1: using only a comprehension, build a dictionary from each word to its first letter.
# TODO 2: using filter and a lambda, keep the words that contain the letter 'p'.
# TODO 3: using reduce and a lambda, find the longest word.  Check it against max(words, key=len).
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

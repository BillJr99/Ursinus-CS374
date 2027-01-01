<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus1.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->
# Lambda Calculus I: Syntax and Beta Reduction

The lambda calculus is the smallest programming language there is. It has three kinds of expression and one rule, and it can compute anything a computer can.

**By the end of today you can:**

- Read and write lambda expressions, and put the parentheses back where they belong
- Say whether each variable is bound (and by which λ) or free
- Reduce an expression by hand, one beta step at a time
- Spot variable capture and fix it with alpha renaming
- Translate between lambda notation and Python's `lambda`

<details><summary>Speaker notes</summary>

Alonzo Church invented this in the 1930s to answer one question: what does it mean to compute? He had no computer in mind. By the end of today you will have seen Python's whole evaluation model in a few lines of math, and you will have done it by hand, the way Church did. Before we start, you should be comfortable passing a function to another function in Python, and with the idea that calling a function means substituting the argument into its body.

</details>

## How Today Runs

| Part | What your team does |
|---|---|
| Warm-up | Predict, then run, a Python function that returns a function |
| The language | Learn the three forms, the conventions and free versus bound, then parse four expressions on the board |
| Beta reduction | Follow three worked examples, then reduce four expressions with the rotating role cards |
| Alpha renaming | Watch a substitution go wrong, then fix it |
| Wrap-up | Run the step tracer and answer the exit question |

**Do:** Move to your POGIL team and rotate roles (Manager, Recorder, Presenter, Reflector). Agree on one rule: nobody's substitution counts until a teammate has checked it character by character. The Recorder photographs the board at the end.

<details><summary>Speaker notes</summary>

Today is a whiteboard day. Write every reduction one step per line, and check each other's work. Most mistakes today are a single misplaced letter, so the checking rule matters. Anything we do not finish in class is in the practice deck linked at the end.

</details>

## Warm-Up: A Function That Returns a Function

```python
keep_three = (lambda x: lambda y: x)(3)
print(callable(keep_three))
print(keep_three(99))
print((lambda x: lambda y: x)(3)(99))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

**Discuss:** Before you run it, predict what the first call returns. Is it `3` yet, or a function you still need to call?

**Do:** Run it and compare with your prediction.

<details><summary>Speaker notes</summary>

The output is True, 3, then 3. The first call binds x to 3 and hands back the inner function, whose body has not run yet. The 99 binds y, but the body only reads x, which the inner function still remembers. Hold on to this picture: in lambda notation, (λx.λy.x) 3 becomes λy.3, and applying that to 99 gives 3. That is exactly what we are about to do by hand.

</details>

## From Python to Lambda Notation

| Lambda Calculus | Python | Meaning |
|---|---|---|
| `λx.x` | `lambda x: x` | identity function |
| `λx.λy.x` | `lambda x: lambda y: x` | returns its first argument |
| `(λx.x+1) 5` | `(lambda x: x+1)(5)` | function application |
| `λf.λx.f (f x)` | `lambda f: lambda x: f(f(x))` | apply-twice |

The λ replaces the word `lambda`, and the dot replaces the colon. A call is written by putting the function next to its argument: `f a` means `f(a)`.

**Do:** Cover the Python column and translate each lambda term out loud. Then cover the lambda column and go the other way.

<details><summary>Speaker notes</summary>

Keep this table nearby all day. One warning: Python makes the same bindings, but it does not always evaluate in the same order. We will see where that matters near the end.

</details>

## The Whole Language: Three Forms

$$
e ::= x \;\mid\; (\lambda x.\, e) \;\mid\; (e_1\; e_2)
$$

- A **variable** is a name, such as `x`.
- An **abstraction** `λx.e` is a function of one parameter `x` with body `e`. In Python: `lambda x: e`.
- An **application** `e1 e2` calls `e1` with the argument `e2`. In Python: `e1(e2)`.

That is the entire grammar. There are no numbers, no booleans and no operators.

**Discuss:** Why does this grammar need no precedence ladder, when the calculator grammar did? You answered this once for Scheme, and Scheme got its answer from here.

**Do:** Find each form in `lambda x: f(f(x))`.

<details><summary>Speaker notes</summary>

In that Python expression, x and f are variables, lambda x: is the abstraction, and f(f(x)) is two nested applications. Next time we build booleans and numbers out of nothing but these three forms.

</details>

## Three Conventions That Save Parentheses

1. Application associates left: `f a b` means `(f a) b`.
2. A λ's body runs as far right as it can: `λx. x y` means `λx. (x y)`.
3. A function of several parameters is a chain of one-parameter functions: `λx.λy. e`. This is called currying, after Haskell Curry.

**Watch out:** `(λx.λy.x) A B` is `((λx.λy.x) A) B`. If you group it as `(λx.λy.x) (A B)`, you get a different computation.

**Do:** Fully parenthesize `(λx.λy.x) A B` and `λx. x (λy. y x)` on the board.

<details><summary>Speaker notes</summary>

Work from the outside in. Find the outermost application first, then repeat inside each part. When you reach a λ, its body runs to the right end of whatever group you are in. The curried function λx.λy.x takes x and returns a function; you have to apply it twice to get a value out, just like the warm-up.

</details>

## Bound and Free

A variable is **bound** when an enclosing λ names it; that λ is its binder. A variable is **free** when no enclosing λ names it. In `λx. x y`, the `x` in the body is bound and `y` is free.

**Do:** Parenthesize each expression, circle each binder and underline each free variable:

1. `λx. x`
2. `λx. λy. x`
3. `(λx. x x) (λx. x x)`
4. `λx. x (λy. y x)`

**Discuss:** Expression 2 takes two arguments and returns the first. Which Python one-liner is it? In expression 4, which λ binds the `x` at the far right?

<details><summary>Speaker notes</summary>

This is the lexical scoping from our scope unit in its original mathematical form: a λ is a binder, and its body is its scope. In expression 4 the far-right x sits inside λy, but λy binds only y, so the outer λx binds it. Look at each occurrence, not at the letter. We see this again formally in Scope Chains and Closures.

</details>

## Free Variables by the Rules

Three rules compute the free variables of any term. The second example shows why you look at each occurrence and not at the letter.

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

**Do:** Use the rules to find the free variables of `λx. λy. x z`.

<details><summary>Speaker notes</summary>

The answer is just z. Notice that the rules follow the grammar exactly: one rule for each of the three forms. That pattern, one case per grammar rule, is what you will write in code in the reducer tutorial.

</details>

## Beta Reduction: The One Rule

$$
(\lambda x.\, e)\; a \;\;\rightarrow_\beta\;\; e[x := a]
$$

1. Find an application `(λx.body) a`. That is a **redex**.
2. Replace each free `x` in `body` with `a`, and drop the `λx`.
3. Leave everything else where it is.

A term is in **normal form** when no redex is left anywhere. Draw one `->β` arrow per redex you reduce.

**Discuss:** In `(λx.x*x) (2+3)`, one beta step copies `(2+3)` into both places. Python computes `5` first. Does the beta rule say which one is right?

<details><summary>Speaker notes</summary>

It does not. Beta reduction never requires the argument to be a value. Python's choice is called call-by-value; passing the argument unevaluated is call-by-name. The rule itself is silent about order, and we will see later today that the order can decide whether you finish at all. The substitution [x := a] is a description of the step, not an extra step.

</details>

## Worked Example 1: Identity

<!-- run: id=cs374-liascript-lambdacalculus1-6 viz=lambda lang=lambda -->
```
(λx.x) z
->β  z               # [x := z]: the body is just x, so replace it with z
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus1-6) <!-- code-viz link -->

<!-- church-py: identity -->
```python
# (λx.x) z ->β z
I = lambda x: x
assert I("z") == "z"
```

From here on, each reduction is followed by a Python block whose `assert` states the same result. The same code is in [`files/examples/lambda/church.py`](https://www.billmongan.com/Ursinus-CS374/files/examples/lambda/church.py), so running that file checks every one.

**Do:** Write this reduction on the board, then run the Python.

<details><summary>Speaker notes</summary>

The body is just x, so replacing x with z leaves z. The identity function returns its argument unchanged. This one is easy on purpose: get the habit of one arrow per step, with the substitution written on the right.

</details>

## Worked Example 2: The K Combinator

A **combinator** is a lambda expression with no free variables. This one is called K.

<!-- run: id=cs374-liascript-lambdacalculus1-7 viz=lambda lang=lambda -->
```
(λx.λy.x) A B
->β  (λy.A) B    # [x := A]: replace x in λy.x; leave the application to B in place
->β  A           # [y := B]: y does not occur in A, so discard B
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus1-7) <!-- code-viz link -->

<!-- church-py: k -->
```python
# (λx.λy.x) A B ->β (λy.A) B ->β A
K = lambda x: lambda y: x
assert K("A")("B") == "A"
```

**Discuss:** Where did `B` go? Why was it allowed to disappear without being reduced?

<details><summary>Speaker notes</summary>

Application associates left, so we apply to A first. Step 1 puts A in for x and leaves λy.A, a function that always returns A. Step 2 applies that to B, and since y never appears in the body, B is simply thrown away. K picks its first argument, and substitution alone produced that behavior!

</details>

## Worked Example 3: Apply-Twice

<!-- run: id=cs374-liascript-lambdacalculus1-8 viz=lambda lang=lambda -->
```
(λf.λx. f(f x)) g a
->β  (λx. g(g x)) a   # [f := g]: replace both occurrences of f with g
->β  g(g a)           # [x := a]: replace the single occurrence of x with a
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus1-8) <!-- code-viz link -->

<!-- church-py: apply-twice -->
```python
# (λf.λx.f (f x)) g a ->β (λx.g (g x)) a ->β g (g a)
TWICE = lambda f: lambda x: f(f(x))
g = lambda s: "g(" + s + ")"     # a stand-in for the free g that shows each call
assert TWICE(g)("a") == "g(g(a))"
```

Here is why the term has this shape. Build it from the inside out:

```text
x                  the starting value
f x                apply f once
f (f x)            apply f again, to the result of the first
λx. f (f x)        x is the starting value, so it becomes the inner parameter
λf.λx. f (f x)     f is the thing to repeat, so it becomes the outer parameter
```

**Discuss:** Why does `(λf.λx. f (f x)) g a` need two applications to finish?

<details><summary>Speaker notes</summary>

We want to do something twice, so we need two inputs: the thing to do, f, and the thing to do it to, x. Applying the term to g gives back λx. g (g x), which is still waiting for its starting value. Remember this shape. Next time it turns out to be the number two.

</details>

## Role Cards: Beta Reduction

Allow 20 minutes for two rounds of 10 minutes each. Rotate roles after the first round. Each card carries one observation and one individual check; do the check alone before the team compares.

| Role | This round | Observation | Individual check |
|---|---|---|---|
| **Manager** | Keep one redex per arrow, with the substitution written beside it. | Every arrow names the redex and the substitution. | Reduce `(λx. x) z` and write `[x := z]`. |
| **Recorder** | Write one step per line and mark the redex. | No line reduces more than one redex. | Reduce `(λx.λy.x) a b` in two arrows. |
| **Presenter** | Read the reduction aloud and say which binder owns each variable. | The team agrees on the normal form before moving on. | State the normal form of `(λf. λx. f (f x)) g a`. |
| **Reflector** | Watch for capture and for reducing the argument before the function. | Which step was hardest to agree on? | Name the capture that alpha renaming prevents in `(λx.λy.x) y`. |

**Round 1, guided:** reduce the four expressions below with the worked examples as a model.

**Round 2, independent:** rotate roles, put the worked examples away, and reduce `(λx.λy.x) y` and Omega, `(λx. x x) (λx. x x)`. Say which one has no normal form.

## Your Turn: Reduce by Hand

Reduce each one to normal form, one arrow per step:

1. `(λx. x) z`
2. `(λx. x x) (λy. y)`
3. `(λx. λy. y) A B` (what does this function pick?)
4. `(λf. λx. f (f x)) g a`

Then try two steps of `(λx. x x) (λx. x x)`. This is Omega.

**Discuss:** What happens with Omega? In number 4 you had a choice of which redex to reduce first. Try the other order. Does the answer change?

<details><summary>Speaker notes</summary>

Before each arrow, say out loud which part is the redex and which substitution you are doing. Omega reduces to itself forever, so not every expression has a normal form, and not every computation finishes. On the order question: the Church-Rosser theorem says that if two orders both finish, they finish at the same answer. You have just collected one data point. When you work by hand, reduce the leftmost, outermost redex first. That is normal order, and it finds a normal form whenever one exists.

</details>

## When Names Collide

In `(λx.λy.x) y`, the argument `y` is free. If we drop it in for `x` without care, the inner `λy` grabs it. That is **variable capture**.

**Wrong:**

<!-- run: id=cs374-liascript-lambdacalculus1-9 viz=lambda lang=lambda -->
```
(λx.λy.x) y
# invalid result: λy.y (a naive [x := y] captures the free y under λy)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus1-9) <!-- code-viz link -->

**Right:** rename the inner binder to a fresh name first. This is **alpha renaming**.

<!-- run: id=cs374-liascript-lambdacalculus1-10 viz=lambda lang=lambda -->
```
(λx.λy.x) y
=α   (λx.λz.x) y   # rename the inner binder to fresh z
->β  λz.y          # [x := y]: the result ignores its argument and returns free y
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-lambdacalculus1-10) <!-- code-viz link -->

**Discuss:** Why can `λy.y` not be the right answer?

<details><summary>Speaker notes</summary>

λy.y returns its own argument, so it has no free y left. The answer should ignore its argument and hand back the free y we started with. Alpha renaming changes a binder and the occurrences it binds together, and nothing else. The =α line changes the spelling, not the meaning. Only the ->β line applies a function.

</details>

## Python Never Captures

<!-- church-py: capture -->
```python
# (λx.λy.x) y =α (λx.λz.x) y ->β λz.y
y = "free y"
const_y = (lambda x: lambda y: x)(y)
assert const_y("any argument") == "free y"
```

The reduction `(λx. λy. x y) y ->β λy. y y` is wrong because:

[( )] Application associates left
[( )] The expression was already in normal form
[(X)] The substituted free y was captured by the inner binder; alpha-renaming the inner λy is required first
[( )] Beta reduction may only be applied once per expression

<details><summary>Speaker notes</summary>

Python does not substitute text, so it cannot capture. The closure keeps the outer y even though the inner parameter has the same name. That is the same result as the alpha-renamed line. Have teams answer the quiz before you reveal it.

</details>

## How to Read the Next Few Slides

- `=` means the same term written another way, such as `K` unfolded into its definition.
- `=α` means the same term with a bound name renamed.
- `->β` is exactly one beta step. The redex it fires is marked ⟦ ⟧ on the line above.
- "thrown away" means the parameter does not appear in the body, so the argument disappears without being reduced.

Every block was checked by a reducer, and the site checks re-check them on every push.

<details><summary>Speaker notes</summary>

These are the same steps we did on the board, written more carefully. The brackets show which redex fires next, so you can check each line against the one above it.

</details>

## One Term, Two Roads

`(λx.λy.x y) (λz.z) w` has two redexes on its second line. Normal order fires the outer one:

```text
    ⟦(λx.λy.x y) (λz.z)⟧ w
->β ⟦(λy.(λz.z) y) w⟧        x := (λz.z)
->β ⟦(λz.z) w⟧               y := w
->β w                        z := w
```

Fire the inner one first, and the middle line changes but the answer does not:

```text
    ⟦(λx.λy.x y) (λz.z)⟧ w
->β (λy.⟦(λz.z) y⟧) w        x := (λz.z)
->β ⟦(λy.y) w⟧               z := y
->β w                        y := w
```

<!-- church-py: two-roads -->
```python
# (λx.λy.x y) (λz.z) w ->> w, whichever redex fires first
assert (lambda x: lambda y: x(y))(lambda z: z)("w") == "w"
```

**Discuss:** Which theorem did we just see in action?

<details><summary>Speaker notes</summary>

That is the Church-Rosser theorem in one example: when two orders both finish, they finish at the same normal form.

</details>

## Renaming a Binder and Its Use

In `λy.x y`, the last `y` belongs to `λy`. The `y` outside the parentheses below is free.

```text
    (λx.λy.x y) y
=α  ⟦(λx.λz.x z) y⟧   rename the inner y and its bound occurrence to z
->β λz.y z              x := y
```

<!-- church-py: rename -->
```python
# (λx.λy.x y) y =α (λx.λz.x z) y ->β λz.y z
y = lambda arg: "y(" + arg + ")"   # the free y, as a function that shows its argument
result = (lambda x: lambda y: x(y))(y)
assert result("z") == "y(z)"
```

**Do:** On the board, mark which `y` is free before and after the `=α` line.

<details><summary>Speaker notes</summary>

On the =α line, change only the binder and the y it binds. The free y does not move. Then the beta step puts the free y in for x, and nothing captures it.

</details>

## I Applied to I, and K I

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

<!-- church-py: i-i-and-k-i -->
```python
# (λx.x) (λx.x) ->β λx.x, and K I a b ->> b
I = lambda x: x
K = lambda x: lambda y: x
assert I(I) is I
assert K(I)("a")("b") == "b"
```

**Discuss:** `K I` is a function waiting for two more arguments. Which one does it return?

<details><summary>Speaker notes</summary>

K I ignores its next argument and returns I, and I then returns whatever comes after. So K I a b gives b: K I picks its second argument. Next time this is FALSE.

</details>

## When the Order Decides Whether You Finish

Normal order applies `K I` to Omega without reducing Omega:

```text
    ⟦(λx.λy.x) (λz.z)⟧ ((λw.w w) (λw.w w))
->β ⟦(λy.λz.z) ((λw.w w) (λw.w w))⟧          x := (λz.z)
->β λz.z                                     y := ((λw.w w) (λw.w w)), thrown away
```

Applicative order reduces the innermost redex first, so it reduces Omega to itself forever:

```text
    ⟦(λx.λy.x) (λz.z)⟧ ((λw.w w) (λw.w w))
->β (λy.λz.z) ⟦(λw.w w) (λw.w w)⟧            x := (λz.z)
->β (λy.λz.z) ⟦(λw.w w) (λw.w w)⟧            w := (λw.w w)
->β (λy.λz.z) ⟦(λw.w w) (λw.w w)⟧            w := (λw.w w)
->β (λy.λz.z) ((λw.w w) (λw.w w))            w := (λw.w w)
```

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

**Discuss:** Python evaluates arguments before it calls a function. Which of these two roads does Python take?

<details><summary>Speaker notes</summary>

The term has normal form I, and applicative order never reaches it. Python and Scheme are call-by-value, so they would also get stuck evaluating Omega. The Python block gets around that by passing Omega as a function that has not been called yet, a thunk. You will use that trick again when we build if-then-else.

</details>

## Watch a Machine Do It

Open [the step tracer](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus1-practice.md#3) in the practice deck. It represents lambda terms as Python tuples and applies the beta rule one step at a time.

**Do:** Before you run it, predict the output for the first two examples. Then run it and match each printed line to a step on your board.

**Discuss:** When does the tracer print an alpha-rename message?

<details><summary>Speaker notes</summary>

The tracer does exactly what we did by hand, including the capture check. It finds the outermost redex first, so it uses normal order. It stops when no redex is left, and that is the precise sense in which normal form is "the answer": the tracer never recognizes a result, it only notices that nothing is left to reduce.

</details>

## Wrap-Up

**Exit question (in your notebook):** Church built this system in 1936, with no machine in mind, and it turned out to be equivalent to Turing's machines. Does it change your view of programming that its functional core is older than computers?

**After class:**

- Work through the [practice deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus1-practice.md): the step tracer, more models, quiz questions, exercises and practical lambdas in Python and JavaScript.
- *Lambda Calculus II* builds booleans, numbers and arithmetic out of nothing but these functions, and the Lambda Calculus lab has you reduce them by hand.

<details><summary>Speaker notes</summary>

Collect the board photos. If teams did not get through the two-roads and Omega slides, assign them with the practice deck. The lab is handed out next time.

</details>

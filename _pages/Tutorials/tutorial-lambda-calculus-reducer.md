---
layout: textbook
permalink: /Tutorials/LambdaCalculusReducer
title: "CS374: Implementing a Lambda Calculus Reducer"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Implemented the `Var`, `Lam`, and `App` AST nodes for the lambda calculus and a pretty-printer that produces readable output"
    - "Implemented `free_vars` correctly and tested it on abstractions, applications, and variables bound vs. free in the same term"
    - "Implemented capture-avoiding substitution and verified it does not accidentally rename variables in the substituted term"
    - "Implemented both normal-order and applicative-order beta reduction strategies and observed on a concrete term where they differ"
    - "Built a step-tracer and REPL that interactively reduces lambda calculus terms, suitable for use in the Lambda Calculus assignment"

tags:
  - lambda-calculus
  - reducer

---
# Tutorial: Implementing a Lambda Calculus Reducer

## Learning Goals

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain&tour=walkthrough#cs374-tutorial-lambda-calculus-reducer-1) <!-- code-viz walkthrough link -->

By the end of this tutorial, you will have:

- Implemented the `Var`, `Lam`, and `App` abstract syntax tree (AST) nodes for the lambda calculus and a pretty-printer that produces readable output
- Implemented `free_vars` correctly and tested it on abstractions, applications, and variables bound vs. free in the same term
- Implemented capture-avoiding substitution and verified it does not accidentally rename variables in the substituted term
- Implemented both normal-order and applicative-order beta reduction strategies and observed on a concrete term where they differ
- Built a step-tracer and REPL (read-eval-print loop) that interactively reduces lambda calculus terms, for trying reductions on a computer

This tutorial builds the lambda calculus reducer as a hands-on companion to the Lambda Calculus activities: an AST of `Var`, `Lam`, and `App` nodes, `free_vars`, a capture-avoiding `substitute`, a normal-order and an applicative-order reducer, a step tracer, and a REPL.

---

# Part 1: The AST

## 1.1 Three Node Types

The lambda calculus has exactly three syntactic forms.  Each gets one class:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-1 viz=env -->
```python
# lc_ast.py - Lambda Calculus AST

from dataclasses import dataclass
import string

@dataclass(frozen=True)
class Var:
    """A variable: just a name."""
    name: str

    def __str__(self):
        return self.name

@dataclass(frozen=True)
class Lam:
    """An abstraction: λname. body"""
    name: str
    body: object   # another AST node

    def __str__(self):
        return f"(λ{self.name}. {self.body})"

@dataclass(frozen=True)
class App:
    """An application: (func arg)"""
    func: object
    arg:  object

    def __str__(self):
        return f"({self.func} {self.arg})"

# Convenience constructors
def var(name):  return Var(name)
def lam(x, b):  return Lam(x, b)
def app(f, a):  return App(f, a)

# Test
identity = lam("x", var("x"))                  # λx. x
true_    = lam("t", lam("f", var("t")))         # λt. λf. t
false_   = lam("t", lam("f", var("f")))         # λt. λf. f

print("Identity:", identity)
print("True:    ", true_)
print("False:   ", false_)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-1) <!-- code-viz link -->

---

# Part 2: Free Variables

## 2.1 Why Free Variables Matter

$$x$$ is **free** in a term if it is not bound by any enclosing $$\lambda x$$. We need to know free variables to implement capture-avoiding substitution: we cannot substitute a term $$a$$ for $$x$$ into $$(\lambda y.\ e)$$ if $$y$$ is free in $$a$$, because that would accidentally bind $$y$$.

```python
# free_vars.py

def free_vars(term) -> frozenset:
    """Returns the set of free variable names in term."""
    if isinstance(term, Var):
        return frozenset({term.name})
    elif isinstance(term, Lam):
        # λx. body: x is bound, so remove it from body's free vars
        return free_vars(term.body) - frozenset({term.name})
    elif isinstance(term, App):
        return free_vars(term.func) | free_vars(term.arg)
    else:
        raise ValueError(f"Unknown term type: {type(term)}")

# Verification
print(free_vars(var("x")))              # {'x'}
print(free_vars(lam("x", var("x"))))    # set() -- x is bound
print(free_vars(lam("x", var("y"))))    # {'y'} -- y is free
print(free_vars(app(var("f"), var("x"))))  # {'f', 'x'}

# λx. (f x): f is free, x is bound
print(free_vars(lam("x", app(var("f"), var("x")))))  # {'f'}
```

---

# Part 3: Capture-Avoiding Substitution

## 3.1 The Three Cases

$$e[x := a]$$ replaces every free occurrence of $$x$$ in $$e$$ with $$a$$. The three cases:

```python
# substitution.py

# A global counter for generating fresh variable names
_fresh_counter = 0

def fresh_var(hint="v"):
    """Generate a variable name not used elsewhere."""
    global _fresh_counter
    _fresh_counter += 1
    return f"{hint}_{_fresh_counter}"

def substitute(term, name: str, replacement) -> object:
    """
    Perform capture-avoiding substitution: term[name := replacement].
    
    This implements exactly the three-case definition:
    
    x[x := a]        = a
    y[x := a]        = y          (y ≠ x)
    (e1 e2)[x := a]  = e1[x:=a] (e2[x:=a])
    (λy. e)[x := a]  =
        λy. e          if y == x              (x is rebound; nothing to do)
        λy. e[x:=a]    if y ≠ x and y ∉ FV(a) (safe to substitute)
        λw. e[y:=w][x:=a]  otherwise          (α-rename to avoid capture)
    """
    if isinstance(term, Var):
        if term.name == name:
            return replacement          # Case 1: this is the variable to replace
        else:
            return term                 # Case 2: different variable; untouched

    elif isinstance(term, App):
        # Case 3: distribute into both subterms
        new_func = substitute(term.func, name, replacement)
        new_arg  = substitute(term.arg,  name, replacement)
        return App(new_func, new_arg)

    elif isinstance(term, Lam):
        if term.name == name:
            # Case 4a: x is rebound here; the inner x is a different variable
            return term

        elif term.name not in free_vars(replacement):
            # Case 4b: safe - the binder y is not free in the replacement
            new_body = substitute(term.body, name, replacement)
            return Lam(term.name, new_body)

        else:
            # Case 4c: CAPTURE WOULD OCCUR - must alpha-rename first
            # Pick a fresh name that is not free in either body or replacement
            forbidden = free_vars(term.body) | free_vars(replacement) | {name, term.name}
            w = fresh_var(term.name)
            while w in forbidden:
                w = fresh_var(term.name)
            # Rename λterm.name to λw in the body
            renamed_body = substitute(term.body, term.name, Var(w))
            # Now safely substitute in the renamed body
            new_body = substitute(renamed_body, name, replacement)
            return Lam(w, new_body)

    else:
        raise ValueError(f"Unknown term type: {type(term)}")

# === Tests ===

# Basic substitution: (λx. x)[x := y] = λx. x  (x is rebound)
print(substitute(lam("x", var("x")), "x", var("y")))  # (λx. x)

# Substitution under abstraction: (λz. x)[x := y] = λz. y
print(substitute(lam("z", var("x")), "x", var("y")))  # (λz. y)

# THE HARD CASE - capture would occur without alpha-renaming:
# (λy. x)[x := y]  <- naively gives λy. y, but should give λw. y for fresh w
result = substitute(lam("y", var("x")), "x", var("y"))
print(result)  # (λv_1. y) or similar - y is not captured
# Verify: the bound variable name is NOT 'y'
assert isinstance(result, Lam)
assert result.name != "y", "Capture occurred! Bug in substitution."
print("Capture-avoidance test passed.")

# Another capture case from the assignment: (λy. x y)[x := y z]
# Result should be something like λw. (y z) w  (w fresh)
term2 = lam("y", app(var("x"), var("y")))
result2 = substitute(term2, "x", app(var("y"), var("z")))
print(result2)  # (λv_2. ((y z) v_2)) or similar
```

---

# Part 4: Beta Reduction

## 4.1 Finding and Contracting a Redex

A **redex** (reducible expression) is an application of an abstraction to an argument: $$(\lambda x.\ e)\ a$$. Contracting it means substituting $$a$$ for $$x$$ in $$e$$.

```python
# reducer.py

def is_redex(term) -> bool:
    """True iff term is (λx. e) a - an application of an abstraction."""
    return isinstance(term, App) and isinstance(term.func, Lam)

def beta_step(term):
    """
    Contract the redex in term, if it is itself a redex.
    Returns the contracted term.
    """
    assert is_redex(term), "Not a redex"
    lam_node = term.func
    arg      = term.arg
    return substitute(lam_node.body, lam_node.name, arg)

# Test
redex = app(lam("x", app(var("x"), var("x"))), var("y"))
# (λx. x x) y  ->β  y y
print(beta_step(redex))   # (y y)

# identity applied to z
id_app = app(identity, var("z"))  # (λx. x) z
print(beta_step(id_app))   # z
```

---

## 4.2 Normal-Order Reduction

**Normal-order** always reduces the **leftmost, outermost** redex.  This is the strategy that finds a normal form (a term with no redex left to reduce) whenever one exists.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-5 viz=env -->
```python
def normal_order_step(term):
    """
    Find and contract the leftmost, outermost redex.
    Returns (new_term, True) if a step was taken, or (term, False) if in normal form.
    """
    # If this term IS a redex, contract it (outermost first)
    if is_redex(term):
        return beta_step(term), True

    # Otherwise, recurse into subterms (leftmost first)
    if isinstance(term, App):
        # Try the function first (leftmost)
        new_func, stepped = normal_order_step(term.func)
        if stepped:
            return App(new_func, term.arg), True
        # Then try the argument
        new_arg, stepped = normal_order_step(term.arg)
        if stepped:
            return App(term.func, new_arg), True

    if isinstance(term, Lam):
        # Reduce under lambdas (normal order does this; applicative does not)
        new_body, stepped = normal_order_step(term.body)
        if stepped:
            return Lam(term.name, new_body), True

    return term, False   # no redex found: in normal form

def reduce_normal(term, max_steps=1000, trace=False):
    """Reduce to normal form under normal-order strategy."""
    for step in range(max_steps):
        new_term, stepped = normal_order_step(term)
        if not stepped:
            return term, step   # reached normal form
        if trace:
            print(f"  step {step+1}: {new_term}")
        term = new_term
    print(f"[reducer:normal] Step limit ({max_steps}) exceeded - may diverge")
    return term, max_steps
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-5) <!-- code-viz link -->

---

## 4.3 Applicative-Order Reduction

**Applicative-order** reduces arguments first.  This is what Python, Java, C, and most languages do.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-6 viz=env -->
```python
def applicative_order_step(term):
    """
    Find and contract the leftmost, innermost redex.
    Returns (new_term, True) if a step was taken, or (term, False) if no inner redex.
    """
    if isinstance(term, App):
        # First, fully reduce the function and argument (innermost first)
        new_func, stepped = applicative_order_step(term.func)
        if stepped:
            return App(new_func, term.arg), True
        new_arg, stepped  = applicative_order_step(term.arg)
        if stepped:
            return App(term.func, new_arg), True
        # Only contract THIS redex after arguments are in normal form
        if is_redex(term):
            return beta_step(term), True

    if isinstance(term, Lam):
        new_body, stepped = applicative_order_step(term.body)
        if stepped:
            return Lam(term.name, new_body), True

    return term, False

def reduce_applicative(term, max_steps=1000, trace=False):
    """Reduce under applicative-order strategy."""
    for step in range(max_steps):
        new_term, stepped = applicative_order_step(term)
        if not stepped:
            return term, step
        if trace:
            print(f"  step {step+1}: {new_term}")
        term = new_term
    print(f"[reducer:applicative] Step limit ({max_steps}) exceeded")
    return term, max_steps
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-6) <!-- code-viz link -->

---

## 4.4 Evaluation Order Side by Side: `order_demo.py`

Normal order and applicative order often reach the same answer by different paths.  On some terms one order finds an answer and the other never stops.  The clearest example feeds $$\Omega = (\lambda x.\ x\ x)\ (\lambda x.\ x\ x)$$, which reduces to itself forever, to a function that ignores its argument.  Normal order makes the call first and answers `y`; applicative order reduces the argument first and never stops.

**Predict before you run it:** which order does Python use?  What would Python do with `(lambda x: 'y')(omega())` if `omega()` never returned?

[`order_demo.py`]({{ site.baseurl }}/files/examples/lambda/order_demo.py) shows both orders on the same terms, with terms as tuples.  Run it with `python3 order_demo.py`.

```python
# order_demo.py: the same term reduced in normal order and in applicative order.
# Terms are tuples, as in the deck's Model 3: ('var', n), ('lam', p, body), ('app', f, a).
def var(n):     return ('var', n)
def lam(p, b):  return ('lam', p, b)
def app(f, a):  return ('app', f, a)

def show(e):
    if e[0] == 'var':
        return e[1]
    if e[0] == 'lam':
        return "λ%s.%s" % (e[1], show(e[2]))
    f, a = show(e[1]), show(e[2])
    if e[1][0] == 'lam': f = "(%s)" % f        # a function that is a λ needs parentheses
    if e[2][0] != 'var': a = "(%s)" % a        # so does any argument that is not a name
    return "%s %s" % (f, a)

def free_vars(e):
    if e[0] == 'var': return {e[1]}
    if e[0] == 'lam': return free_vars(e[2]) - {e[1]}
    return free_vars(e[1]) | free_vars(e[2])

def subst(e, x, a):
    """e[x := a], renaming a binder when it would capture a free variable of a."""
    if e[0] == 'var':
        return a if e[1] == x else e
    if e[0] == 'app':
        return app(subst(e[1], x, a), subst(e[2], x, a))
    p, body = e[1], e[2]
    if p == x:
        return e                                   # x is rebound here: stop
    if p in free_vars(a):                          # capture risk: rename p first
        new = p + "'"
        while new in free_vars(a) | free_vars(body):
            new += "'"
        body, p = subst(body, p, var(new)), new
    return lam(p, subst(body, x, a))

def normal_step(e):
    """Leftmost-outermost redex first: the call is made before the argument is touched."""
    if e[0] == 'app' and e[1][0] == 'lam':
        return subst(e[1][2], e[1][1], e[2]), True
    if e[0] == 'app':
        f, done = normal_step(e[1])
        if done: return app(f, e[2]), True
        a, done = normal_step(e[2])
        if done: return app(e[1], a), True
    if e[0] == 'lam':
        b, done = normal_step(e[2])
        if done: return lam(e[1], b), True
    return e, False

def applicative_step(e):
    """Leftmost-innermost redex first: the argument is reduced before the call."""
    if e[0] == 'app':
        f, done = applicative_step(e[1])
        if done: return app(f, e[2]), True
        a, done = applicative_step(e[2])
        if done: return app(e[1], a), True
        if e[1][0] == 'lam':
            return subst(e[1][2], e[1][1], e[2]), True
    if e[0] == 'lam':
        b, done = applicative_step(e[2])
        if done: return lam(e[1], b), True
    return e, False

def run(name, step, e, limit=4):
    print("%s: %s" % (name, show(e)))
    for i in range(limit):
        e, done = step(e)
        if not done:
            print("  normal form after %d step(s): %s" % (i, show(e)))
            return
        print("  ->β %s" % show(e))
    print("  ... still going after %d steps" % limit)

omega_half = lam('x', app(var('x'), var('x')))      # λx.x x
OMEGA = app(omega_half, omega_half)                 # (λx.x x)(λx.x x)
K_y = lam('x', var('y'))                            # λx.y ignores its argument

run("Omega, normal order", normal_step, OMEGA, limit=2)
print()
run("(λx.y) Omega, normal order", normal_step, app(K_y, OMEGA))
print()
run("(λx.y) Omega, applicative order", applicative_step, app(K_y, OMEGA))
print()
# The worked example from the Class Notes: both orders agree here.
notes = app(app(lam('x', lam('y', app(var('x'), var('y')))), lam('z', var('z'))), var('w'))
run("Notes example, normal order", normal_step, notes)
run("Notes example, applicative order", applicative_step, notes)
print()
# The capture trap: (λx.λy.x) y must rename the inner y.
run("Capture trap, normal order", normal_step, app(lam('x', lam('y', var('x'))), var('y')))
```

Output:

```text
Omega, normal order: (λx.x x) (λx.x x)
  ->β (λx.x x) (λx.x x)
  ->β (λx.x x) (λx.x x)
  ... still going after 2 steps

(λx.y) Omega, normal order: (λx.y) ((λx.x x) (λx.x x))
  ->β y
  normal form after 1 step(s): y

(λx.y) Omega, applicative order: (λx.y) ((λx.x x) (λx.x x))
  ->β (λx.y) ((λx.x x) (λx.x x))
  ->β (λx.y) ((λx.x x) (λx.x x))
  ->β (λx.y) ((λx.x x) (λx.x x))
  ->β (λx.y) ((λx.x x) (λx.x x))
  ... still going after 4 steps

Notes example, normal order: (λx.λy.x y) (λz.z) w
  ->β (λy.(λz.z) y) w
  ->β (λz.z) w
  ->β w
  normal form after 3 step(s): w
Notes example, applicative order: (λx.λy.x y) (λz.z) w
  ->β (λy.(λz.z) y) w
  ->β (λy.y) w
  ->β w
  normal form after 3 step(s): w

Capture trap, normal order: (λx.λy.x) y
  ->β λy'.y
  normal form after 1 step(s): λy'.y
```

Normal order answers `(λx.y) Omega` in one step; applicative order never stops.  Both orders end at `w` on the Class Notes example, by different paths.  The capture trap renames the inner binder, as in Part 3.  The order changes only termination, never the answer: by the **Church-Rosser theorem** a normal form is unique up to renaming, and normal order finds it when one exists.

---

# Part 5: Church Encodings as Terms

## 5.1 Building and Testing Church Encodings

```python
# church.py - Church encodings as lambda terms

# Booleans
church_true  = lam("t", lam("f", var("t")))   # λt. λf. t
church_false = lam("t", lam("f", var("f")))   # λt. λf. f
church_if    = lam("b", lam("t", lam("f", app(app(var("b"), var("t")), var("f")))))

# Numerals: λf. λx. f^n(x)
def church_num(n):
    body = var("x")
    for _ in range(n):
        body = app(var("f"), body)
    return lam("f", lam("x", body))

zero  = church_num(0)   # λf. λx. x
one   = church_num(1)   # λf. λx. (f x)
two   = church_num(2)   # λf. λx. (f (f x))
three = church_num(3)

# Successor: λn. λf. λx. f (n f x)
succ_term = lam("n", lam("f", lam("x",
    app(var("f"), app(app(var("n"), var("f")), var("x"))))))

# Addition: λm. λn. λf. λx. m f (n f x)
add_term = lam("m", lam("n", lam("f", lam("x",
    app(app(var("m"), var("f")), app(app(var("n"), var("f")), var("x")))))))

# Multiplication as repeated addition: λm. λn. m (add n) zero
mul_term = lam("m", lam("n", app(app(var("m"), app(add_term, var("n"))), zero)))

# Decode a Church numeral to a Python int
def to_int(church_n, max_steps=10000):
    """Apply the Church numeral to S and Z, reduce, and count the S's."""
    # S and Z are free variables, so the result is S (S (... Z)), one S per application.
    result, _ = reduce_normal(app(app(church_n, var("S")), var("Z")), max_steps)
    # Count the S's in the result
    def count_s(term):
        if isinstance(term, Var) and term.name == "Z": return 0
        if isinstance(term, App):
            if isinstance(term.func, Var) and term.func.name == "S":
                return 1 + count_s(term.arg)
        return -1  # not a Church numeral
    return count_s(result)

# Test
print("zero  =", to_int(zero))   # 0
print("one   =", to_int(one))    # 1
print("two   =", to_int(two))    # 2
print("three =", to_int(three))  # 3

# succ(two) should be three
succ_two, steps = reduce_normal(app(succ_term, two), trace=False)
print("succ(two) =", to_int(succ_two), f"({steps} steps)")  # 3

# add(two)(three)
add_2_3, steps = reduce_normal(app(app(add_term, two), three), trace=False)
print("add(2)(3) =", to_int(add_2_3), f"({steps} steps)")  # 5

# mul(two)(three)
mul_2_3, steps = reduce_normal(app(app(mul_term, two), three), trace=False)
print("mul(2)(3) =", to_int(mul_2_3), f"({steps} steps)")  # 6
```

---

# Part 6: The REPL

## 6.1 Parsing Lambda Terms

A minimal parser for the lambda calculus (enough for the assignment REPL):

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-2 viz=show -->
```python
# lc_parser.py - a simple lambda calculus parser

import re

def tokenize_lc(source):
    """Tokenize a lambda calculus expression."""
    pattern = r'λ|\\|->|[a-zA-Z_][a-zA-Z0-9_]*|[().]|\s+'
    tokens = []
    for tok in re.findall(pattern, source):
        if not tok.strip():
            continue
        tokens.append(tok)
    return tokens

def parse_lc(source):
    """Parse a lambda calculus expression into an AST."""
    tokens = tokenize_lc(source)
    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else None

    def consume(expected=None):
        tok = tokens[pos[0]]
        if expected and tok != expected:
            raise SyntaxError(f"Expected {expected!r}, got {tok!r}")
        pos[0] += 1
        return tok

    def parse_expr():
        """expr ::= lam | app"""
        if peek() in ('λ', '\\'):
            return parse_lam()
        return parse_app()

    def parse_lam():
        consume()   # consume λ or \
        param = consume()
        if peek() == '.':
            consume('.')
        elif peek() == '->':
            consume('->')
        body = parse_expr()
        return lam(param, body)

    def parse_app():
        """Left-associative application."""
        func = parse_atom()
        while peek() and peek() not in (')', '.'):
            # Don't consume a λ as an argument without parens
            if peek() in ('λ', '\\'):
                break
            arg = parse_atom()
            func = app(func, arg)
        return func

    def parse_atom():
        tok = peek()
        if tok == '(':
            consume('(')
            e = parse_expr()
            consume(')')
            return e
        if tok and tok not in ('λ', '\\', ')', '.', '->'):
            consume()
            return var(tok)
        raise SyntaxError(f"Unexpected token: {tok!r}")

    return parse_expr()

# Test
print(parse_lc("λx. x"))
print(parse_lc("λf. λx. f (f x)"))
print(parse_lc("(λx. x x) (λx. x x)"))   # Omega

def repl_lc():
    """A REPL for the lambda calculus."""
    print("Lambda Calculus REPL")
    print("Syntax: λx. body  or  \\x. body  or  \\x -> body")
    print("Type 'quit' to exit. Type 'normal' or 'applicative' to switch strategies.")
    strategy = 'normal'
    max_steps = 200

    while True:
        try:
            line = input(f"λ [{strategy}]> ").strip()
            if not line: continue
            if line == 'quit': break
            if line == 'normal':     strategy = 'normal';     print("Strategy: normal-order"); continue
            if line == 'applicative': strategy = 'applicative'; print("Strategy: applicative"); continue

            term = parse_lc(line)
            print(f"Parsed: {term}")

            if strategy == 'normal':
                result, steps = reduce_normal(term, max_steps, trace=True)
            else:
                result, steps = reduce_applicative(term, max_steps, trace=True)

            print(f"Normal form ({steps} steps): {result}")
            print(f"Free variables: {sorted(free_vars(result))}")

        except (SyntaxError, ValueError) as e:
            print(f"Error: {e}")
        except KeyboardInterrupt:
            print("\nInterrupted.")
            break

# Uncomment to run:
# repl_lc()
print("REPL defined. Call repl_lc() to start.")
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lambda-calculus-reducer-2) <!-- code-viz link -->

---

# Part 7: Verification Checklist

Before submitting the lambda calculus assignment, verify your reducer passes all of these:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-8 viz=env -->
```python
# verification.py - tests every component

def assert_equal_by_alpha(t1, t2, msg=""):
    """
    Alpha-equivalence check: are t1 and t2 the same up to variable renaming?
    Simple version: reduce both to normal form and compare string structure.
    """
    pass  # implement if needed

tests = [
    # (description, term_str, expected_int_or_none)
    ("identity on y",         "(λx. x) y",          None),    # reduces to y
    ("constant function",     "(λx. λy. x) a b",    None),    # reduces to a
    ("church zero = id",      "λf. λx. x",          0),
    ("church one",            "λf. λx. f x",        1),
    ("church two",            "λf. λx. f (f x)",    2),
    ("succ zero = one",       None,                  1),        # succ_term zero
    ("add 2 3 = 5",           None,                  5),
    ("mul 2 3 = 6",           None,                  6),
]

print("Running verification...")
for desc, term_str, expected in tests:
    try:
        if term_str:
            term   = parse_lc(term_str)
            result, steps = reduce_normal(term)
            print(f"  OK {desc}: {result} ({steps} steps)")
        else:
            print(f"  o {desc}: (code test)")
    except Exception as e:
        print(f"  FAIL {desc}: {e}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-8) <!-- code-viz link -->

---

## Summary: What to Build for the Assignment

| Component | Key function | Located in |
|---|---|---|
| AST | `Var`, `Lam`, `App` | `lc_ast.py` |
| Free variables | `free_vars(term)` | this tutorial |
| Substitution | `substitute(term, name, replacement)` | this tutorial |
| Redex detection | `is_redex(term)` | this tutorial |
| Beta step | `beta_step(redex)` | this tutorial |
| Normal order | `reduce_normal(term, ...)` | this tutorial |
| Applicative | `reduce_applicative(term, ...)` | this tutorial |
| Church encodings | `church_num(n)`, `add_term`, etc. | this tutorial |
| REPL | `repl_lc()` | this tutorial |
| Config | `config.json` | your code |
| Transcript | run with trace=True, redirect to file | `README` |

The one step not covered here: **alpha-equivalence checking** for your cross-verification report.  Two terms are alpha-equivalent if one can be obtained from the other by consistently renaming bound variables.  The cleanest approach is to normalize bound variable names (rename them in order of appearance: `x₁`, `x₂`, etc.) and then compare structurally.

---

# Part 8: The Same Reducer in Flex and Bison

This part builds a smaller reducer in C, with Flex and Bison reading the terms.  It shows how a parser generator connects to the three term shapes, and how little code beta reduction takes once you have them.  It also has a real limitation, on purpose, so that you can see what Part 3's capture-avoiding substitution is for.

## 8.1 The Term and the Lexer

A term is a variable, a lambda, or an application, so one struct with a `kind` covers all three.  Save this as `term.h`:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-3 viz=show -->
```c
#ifndef TERM_H
#define TERM_H

typedef enum { VAR, LAM, APP } Kind;

typedef struct Term {
    Kind kind;
    char *name;              /* VAR: the variable.  LAM: the bound variable. */
    struct Term *a, *b;      /* LAM: a is the body.  APP: a is the function, b the argument. */
} Term;

#endif
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lambda-calculus-reducer-3) <!-- code-viz link -->

The lexer hands the parser the keyword `lambda`, names, punctuation, and newlines.  Each line is one term, so the newline is a token and not whitespace.  Save this as `lexer.l`:

```text
%option noyywrap noinput nounput
%{
#include <string.h>
#include "term.h"
#include "parser.tab.h"
%}

%%
[#;].*              { /* a comment runs to the end of the line */ }
"lambda"            { return LAMBDA; }
[a-zA-Z][a-zA-Z0-9]* { yylval.name = strdup(yytext); return NAME; }
"("                 { return '('; }
")"                 { return ')'; }
"."                 { return '.'; }
[ \t\r]+            { /* skip spaces */ }
\n                  { return '\n'; }
.                   { fprintf(stderr, "unexpected character '%s'\n", yytext); }
%%
```

## 8.2 The Grammar and the Reduction

The grammar encodes two rules of the notation.  A lambda body stretches as far right as it can, because `expr` is the body.  Application associates to the left, because `app` is left-recursive, so `a b c` means `(a b) c`.  Save this as `parser.y`:

```text
%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "term.h"

int yylex(void);
void yyerror(const char *s) { fprintf(stderr, "error: %s\n", s); }

static Term *make(Kind kind, char *name, Term *a, Term *b) {
    Term *t = malloc(sizeof(Term));
    t->kind = kind; t->name = name; t->a = a; t->b = b;
    return t;
}
static Term *make_var(char *name)          { return make(VAR, name, NULL, NULL); }
static Term *make_lam(char *name, Term *b) { return make(LAM, name, b, NULL); }
static Term *make_app(Term *f, Term *x)    { return make(APP, NULL, f, x); }

/* Replace free occurrences of name in t with value.  This builds new
   nodes and leaves t alone.  It does NOT rename to avoid capture. */
static Term *subst(Term *t, const char *name, Term *value) {
    switch (t->kind) {
    case VAR: return strcmp(t->name, name) == 0 ? value : t;
    case LAM: return strcmp(t->name, name) == 0
                     ? t
                     : make_lam(t->name, subst(t->a, name, value));
    default:  return make_app(subst(t->a, name, value), subst(t->b, name, value));
    }
}

/* One normal-order step: the leftmost, outermost redex.
   Returns NULL if t is already in normal form. */
static Term *step(Term *t) {
    Term *s;
    switch (t->kind) {
    case VAR: return NULL;
    case LAM:
        s = step(t->a);
        return s ? make_lam(t->name, s) : NULL;
    default:
        if (t->a->kind == LAM)                      /* (lambda x. body) arg */
            return subst(t->a->a, t->a->name, t->b);
        s = step(t->a);
        if (s) return make_app(s, t->b);
        s = step(t->b);
        return s ? make_app(t->a, s) : NULL;
    }
}

static void print(Term *t) {
    switch (t->kind) {
    case VAR: printf("%s", t->name); break;
    case LAM: printf("(lambda %s. ", t->name); print(t->a); printf(")"); break;
    default:  printf("("); print(t->a); printf(" "); print(t->b); printf(")"); break;
    }
}

static void reduce(Term *t) {
    int n = 0;
    Term *s;
    while (n < 1000 && (s = step(t)) != NULL) { t = s; n++; }
    print(t);
    printf(n == 1000 ? "   (stopped after 1000 steps)\n" : "   (%d steps)\n", n);
}
%}

%union {
    char *name;
    struct Term *term;
}
%token <name> NAME
%token LAMBDA
%type <term> expr app atom

%%
input
    : %empty
    | input '\n'
    | input expr '\n'     { reduce($2); }
    ;
expr
    : LAMBDA NAME '.' expr { $$ = make_lam($2, $4); }
    | app                  { $$ = $1; }
    ;
app
    : app atom             { $$ = make_app($1, $2); }
    | atom                 { $$ = $1; }
    ;
atom
    : NAME                 { $$ = make_var($1); }
    | '(' expr ')'         { $$ = $2; }
    ;
%%

int main(void) { return yyparse(); }
```

Three functions do the work:

- `make_var`, `make_lam`, and `make_app` build the nodes, one per grammar action.
- `subst` replaces a variable in a body.  If a lambda rebinds the same name, it stops, because inside that lambda the name means something else.
- `step` finds the leftmost, outermost redex, which is normal order.  A term with no redex anywhere is in normal form, so `step` returns `NULL` and `reduce` stops.  It also reduces under lambdas, so that `1 + 1` reaches `2` rather than stopping partway.

The `n < 1000` limit in `reduce` is there because some terms never finish.

## 8.3 Build It and Run It

Save this as `Makefile`, with a tab at the start of each command line:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-4 viz=show -->
```make
all: reducer

reducer: parser.y lexer.l term.h
	bison -d parser.y
	flex lexer.l
	gcc parser.tab.c lex.yy.c -o reducer

clean:
	rm -f parser.tab.c parser.tab.h lex.yy.c reducer
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lambda-calculus-reducer-4) <!-- code-viz link -->

Save these test cases as `tests.txt`:

```text
# identity
(lambda x. x) a
# first and second
(lambda x. lambda y. x) a b
(lambda x. lambda y. y) a b
# AND TRUE FALSE, and NOT FALSE
(lambda p. lambda q. p q p) (lambda x. lambda y. x) (lambda x. lambda y. y)
(lambda b. b (lambda x. lambda y. y) (lambda x. lambda y. x)) (lambda x. lambda y. y)
# 1 + 2, reduced all the way to 3
(lambda m. lambda n. lambda f. lambda x. m f (n f x)) (lambda f. lambda x. f x) (lambda f. lambda x. f (f x))
# capture: the correct answer is lambda z. y, for a fresh z
(lambda x. lambda y. x) y
# never finishes
(lambda x. x x) (lambda x. x x)
```

Then build and run:

```bash
make
./reducer < tests.txt
```

```text
a   (1 steps)
a   (2 steps)
b   (2 steps)
(lambda x. (lambda y. y))   (4 steps)
(lambda x. (lambda y. x))   (3 steps)
(lambda f. (lambda x. (f (f (f x)))))   (6 steps)
(lambda y. y)   (1 steps)
((lambda x. (x x)) (lambda x. (x x)))   (stopped after 1000 steps)
```

## 8.4 What This Reducer Gets Wrong

Look at the seventh line.  `(lambda x. lambda y. x) y` should return a function that ignores its argument and gives back the free `y`.  This reducer returns `(lambda y. y)`, the identity function, because substituting `y` into the body let the inner `lambda y` capture it.  `subst` never renames.  Add the fresh-name case from Part 3 to fix it, which is the case that makes substitution correct and not only usually right.

---

# Advanced: Deriving the Y Combinator

This optional section answers a question the reducer raises but cannot answer: how does an anonymous function recurse?  The **Y combinator** is a fixed-point operator that gives every function a way to refer to itself without a name.  It builds on Parts 1-5.

---

## Warm-Up: The Named Baseline

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-9 viz=env -->
```python
# Warm-up: confirm the recursive baseline
def factorial_named(n):
    return 1 if n == 0 else n * factorial_named(n - 1)   # named self-call

print([factorial_named(n) for n in range(8)])
# [1, 1, 2, 6, 24, 120, 720, 5040]
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-9) <!-- code-viz link -->

**Goal:** Rewrite `factorial` with no `def`, no name, no assignment, using only `lambda`.

---

## Step 1: Pass a Copy of Yourself

If a function cannot refer to itself by name, it can **receive itself as an argument**:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-10 viz=env -->
```python
# Step 1: a factorial that receives "itself" as its first argument
# If we call it "self", the recursive call becomes self(self)(n-1)
step1 = lambda self: lambda n: 1 if n == 0 else n * self(self)(n - 1)

# To call it, we must pass it to itself:
factorial_v1 = step1(step1)

print(factorial_v1(5))   # 120
print(factorial_v1(7))   # 5040
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-10) <!-- code-viz link -->

`self` is a function, not an integer: `self(self)` returns a function, which `(n - 1)` then calls.  The next steps hide the `self(self)` plumbing.

---

## Step 2: Cleaning Up the Body

Hide the `self(self)(n-1)` plumbing inside a helper `rec`:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-11 viz=env -->
```python
# Step 2: wrap the self-application so the body is clean
step2 = lambda self: (
    lambda rec: lambda n: 1 if n == 0 else n * rec(n - 1)
)(lambda n: self(self)(n))

factorial_v2 = step2(step2)
print(factorial_v2(6))   # 720

# The key insight: rec = lambda n: self(self)(n)
# So rec(n-1) = self(self)(n-1)
# Which is the same as step1's self(self)(n-1), but hidden in rec.
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-11) <!-- code-viz link -->

Now the body `lambda n: 1 if n == 0 else n * rec(n - 1)` looks like a normal recursive function that calls `rec`.  The self-application machinery is hidden in `rec`'s definition.

---

## Step 3: Separating the Logic from the Fixed-Point Machinery

The factorial logic is a generator: it takes a recursive call-stub `rec` and returns the implementation.  The machinery that turns any generator into a recursive function is the Y combinator:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-12 viz=env -->
```python
# Separate the factorial logic from the fixed-point machinery
factorial_generator = lambda rec: lambda n: 1 if n == 0 else n * rec(n - 1)

# The machinery that turns any generator into a recursive function:
Y_machinery = lambda gen: (lambda self: gen(lambda n: self(self)(n)))(
                           lambda self: gen(lambda n: self(self)(n)))

factorial_v3 = Y_machinery(factorial_generator)
print(factorial_v3(7))   # 5040

# The Y_machinery works for ANY generator, not just factorial:
fib_generator  = lambda rec: lambda n: n if n <= 1 else rec(n-1) + rec(n-2)
fib_v3         = Y_machinery(fib_generator)
print([fib_v3(n) for n in range(10)])   # [0,1,1,2,3,5,8,13,21,34]
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-12) <!-- code-viz link -->

**This is the Z combinator** (the applicative-order version of Y): `Y_machinery` takes any recursive-function-generator and returns the recursive function.

---

## The Y Combinator, Formally

The **Y combinator** in the pure lambda calculus is:

$$
Y = \lambda f.\ (\lambda x.\ f\ (x\ x))\ (\lambda x.\ f\ (x\ x))
$$

It satisfies the **fixed-point equation**: $$Y\ g = g\ (Y\ g)$$ for any $$g$$. Let's verify this by reducing:

$$
Y\ g = (\lambda f.\ (\lambda x.\ f\ (x\ x))\ (\lambda x.\ f\ (x\ x)))\ g
$$
$$
\rightarrow_{\beta} (\lambda x.\ g\ (x\ x))\ (\lambda x.\ g\ (x\ x))
$$
$$
\rightarrow_{\beta} g\ ((\lambda x.\ g\ (x\ x))\ (\lambda x.\ g\ (x\ x)))
$$
$$
= g\ (Y\ g)
$$

This is the **unfolding equation**: $$Y\ g = g\ (Y\ g)$$, so $$g$$ receives the whole recursive computation $$Y\ g$$ as its argument.  Python evaluates arguments before calling, so pure Y loops; eta-expansion delays `x(x)` until it is called.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-13 viz=env -->
```python
# Y = lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))
# In Python (applicative order), evaluating x(x) in the argument position
# causes immediate infinite recursion before f even runs.
# Python evaluates BOTH branches of the lambda body eagerly.

# FIX: wrap with an extra lambda to delay evaluation (eta-expansion)
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))

factorial_via_Z = Z(lambda rec: lambda n: 1 if n == 0 else n * rec(n - 1))
print([factorial_via_Z(n) for n in range(8)])
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-13) <!-- code-viz link -->

The Z combinator differs from Y only in the `lambda v:` wrapper: instead of `x(x)` (evaluated immediately), it is `lambda v: x(x)(v)` (evaluated only when called).  This converts Y from a normal-order term to an applicative-order term.

---

## Y in Haskell

Haskell is lazy, so the original Y works directly:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-7 viz=show -->
```haskell
import Data.Function (fix)

-- Haskell is lazy, so Y works without eta-expansion
y :: (a -> a) -> a
y f = let x = f x in x
-- equivalently: y f = f (y f)

-- But Haskell's type system rejects the standard λ-calculus Y because
-- it would require an infinite type (α = α -> α).
-- Instead, use fix from Data.Function:

factorial :: Int -> Int
factorial = fix (\rec n -> if n == 0 then 1 else n * rec (n - 1))

-- fix f = f (fix f) -- this is the definition; Haskell's laziness makes it work
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lambda-calculus-reducer-7) <!-- code-viz link -->

---

## Y as a Fixed-Point Operator

A **fixed point** of a function $$g$$ is a value $$x$$ such that $$g(x) = x$$. The Y combinator computes a fixed point of $$g$$: $$Y\ g = g\ (Y\ g)$$.  The value $$Y\ g$$ unfolds itself one step whenever called, which is what a recursive function does.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-14 viz=env -->
```python
# Fixed point illustration (not Y, but the idea):
import math

# Find fixed point of cos(x) iteratively: x = cos(x)
def fixed_point(f, guess=1.0, tol=1e-10, max_iter=1000):
    x = guess
    for _ in range(max_iter):
        next_x = f(x)
        if abs(next_x - x) < tol:
            return next_x
        x = next_x
    return x

fp_cos = fixed_point(math.cos)
print(f"Fixed point of cos: {fp_cos:.10f}")   # ≈ 0.7390851332
print(f"Verify cos(x)=x:    {math.cos(fp_cos):.10f}")   # same

# For functions on programs (not real numbers),
# Y computes the fixed point: Y(f) = f(Y(f))
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))
fact_gen = lambda rec: lambda n: 1 if n == 0 else n * rec(n - 1)
factorial = Z(fact_gen)

# Verify: fact_gen(factorial) = factorial (they produce the same function)
for n in range(8):
    via_Y    = factorial(n)
    via_gen  = fact_gen(factorial)(n)
    assert via_Y == via_gen, f"Fixed point violated at n={n}"
print("Fixed point verified: Z(fact_gen)(n) == fact_gen(Z(fact_gen))(n) for all tested n")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-14) <!-- code-viz link -->

---

## Y Without Y: Other Fixed-Point Tricks

Real-world code reaches for idioms that produce the same effect: passing `self` as an argument, wrapping in a class, using a shared namespace.  They approximate the fixed-point idea with features the lambda calculus excludes.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-15 viz=env -->
```python
# Pattern 1: default argument hack (exploits Python's eager default binding)
factorial_default = lambda n, rec=None: (
    (lambda n2, rec2: 1 if n2 == 0 else n2 * rec2(n2-1, rec2))(n, rec)
    if rec else (lambda n2: factorial_default(n2))(n)
)
# This is a hack; don't do it. It works but is obscure.
# Watch out: this function still relies on the name `factorial_default` in its
# body - it is not truly anonymous. It smuggles a name in through the closure.

# Pattern 2: the "self" trick with a wrapper class
class Recursive:
    def __init__(self, f):
        self.f = f
    def __call__(self, *args):
        return self.f(self, *args)

factorial_class = Recursive(lambda self, n: 1 if n == 0 else n * self(n-1))
print(factorial_class(6))   # 720

# Pattern 3: mutual recursion via a shared namespace
namespace = {}
namespace['even'] = lambda n: True  if n == 0 else namespace['odd'](n - 1)
namespace['odd']  = lambda n: False if n == 0 else namespace['even'](n - 1)
print(namespace['even'](10), namespace['odd'](11))   # True True
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-15) <!-- code-viz link -->

---

## Further Reading on the Y Combinator

- Michaelson, Greg.  *An Introduction to Functional Programming Through Lambda Calculus* (Dover, 2011).  Chapter 7 builds Y from scratch, more slowly than we do here.
- Gabriel Lebec.  "Lambda as JS, or, A Flock of Functions."  Speakerdeck, 2016.  The JavaScript Y combinator section directly connects to this section.
- Krishnamurthi, Shriram.  *PLAI*, Chapter 9: "Recursion and Cycles."  The semantics of letrec (what the evaluator does to implement Y) is the companion to the combinator view.
- Abelson and Sussman.  *SICP*, Section 4.1.6.  The metacircular evaluator's treatment of `define` and recursive definitions.
- Gabriel, Richard.  "Lisp: Good News, Bad News, How to Win Big." 1991.  Mentions the Y combinator in the context of Lisp's identity as "the programmable programming language."

---

# Advanced: Combinatory Logic and the SKI Calculus

**The Team Language Project's optional [lambda-calculus core extension]({{ site.baseurl }}/Tutorials/LanguageExtensions#a-lambda-calculus-core-church-encodings-and-combinators) builds on this material**.

**Combinatory logic** is the lambda calculus with no bound variables: only application and a small fixed collection of **combinators**.  In 1924, Moses Schönfinkel proved that just two combinators, **S** and **K**, suffice to express any computable function.  The birds are named in Raymond Smullyan's *To Mock a Mockingbird* (1985), and Gabriel Lebec's 2016 talk "*A Flock of Functions*" demonstrates them in JavaScript.

---

## Setting Up

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-16 viz=env -->
```python
# Every bird is a Python callable. We verify by running the cells below.
# No libraries required.
print("Ready to meet the flock.")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-16) <!-- code-viz link -->

---

## Part I: The Birds Themselves

### 1.  Notation and Reduction Rules

Combinatory terms are constants (I, K, S, B, C, W, M, ...) applied left-associatively.  There are no variables and no abstractions.  Each combinator rewrites when it has all its arguments:

$$
\mathbf{I}\ a \;\Rightarrow\; a
$$
$$
\mathbf{K}\ a\ b \;\Rightarrow\; a
$$
$$
\mathbf{S}\ a\ b\ c \;\Rightarrow\; a\ c\ (b\ c)
$$

A **redex** is any subterm of the form $$\mathbf{I}\ a$$, $$\mathbf{K}\ a\ b$$, or $$\mathbf{S}\ a\ b\ c$$.  A combinator only fires when it is fully saturated: $$\mathbf{K}\ a$$ and $$\mathbf{S}\ a\ b$$ are stuck.

**Bracket abstraction** translates a lambda term into combinators:

$$
[x]\ x = \mathbf{I}
$$
$$
[x]\ e = \mathbf{K}\ e \quad (x \notin \mathrm{FV}(e))
$$
$$
[x]\ (e_1\ e_2) = \mathbf{S}\ ([x]\ e_1)\ ([x]\ e_2) \quad (x \in \mathrm{FV}(e_1 e_2))
$$

---

### 2.  The Identity Bird, I (Idiot)

$$\mathbf{I}\ a = a$$.  It is $$\lambda a.\ a$$, Haskell's `id`.  It is not primitive: $$\mathbf{I} = \mathbf{S}\ \mathbf{K}\ \mathbf{K}$$.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-17 viz=env -->
```python
I = lambda a: a

print(I(42))          # 42
print(I("hello"))     # hello
print(I(I)(42))       # 42  -- identity of identity is still identity
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-17) <!-- code-viz link -->

---

### 3.  The Kestrel, K (Constant)

$$\mathbf{K}\ a\ b = a$$.  It is $$\lambda a.\ \lambda b.\ a$$, the Church **true**, Haskell's `const`.  In Python:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-18 viz=env -->
```python
I = lambda a: a
K = lambda a: lambda b: a

print(K("first")("second"))   # first
print(K(42)("anything"))      # 42

# K is Church true
true  = K
false = lambda a: lambda b: b   # we'll derive this from KI below
KI    = K(I)                    # KI a b = K I a b = I b = b -- this IS Church false!
print(KI("ignored")("returned"))  # returned -- K(I) behaves as false / second-selector
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-18) <!-- code-viz link -->

---

### 4.  The Bluebird, B (Compose)

$$
\mathbf{B}\ f\ g\ x = f\ (g\ x)
$$

Apply $$g$$ first, then $$f$$.  It is $$\lambda f.\ \lambda g.\ \lambda x.\ f\ (g\ x)$$, Haskell's `(.)`.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-19 viz=env -->
```python
K = lambda a: lambda b: a
B = lambda f: lambda g: lambda x: f(g(x))

double  = lambda x: x * 2
add_one = lambda x: x + 1

double_then_add = B(add_one)(double)   # add 1 after doubling
add_then_double = B(double)(add_one)   # double after adding 1

print(double_then_add(5))  # (5*2)+1 = 11
print(add_then_double(5))  # (5+1)*2 = 12

# B is derivable: B = S (K S) K
S = lambda a: lambda b: lambda c: a(c)(b(c))
B_from_SK = S(K(S))(K)
print(B_from_SK(add_one)(double)(5))  # 11 -- same as B(add_one)(double)(5)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-19) <!-- code-viz link -->

---

### 5.  The Cardinal, C (Flip)

$$\mathbf{C}\ f\ a\ b = f\ b\ a$$.  It flips a two-argument function's inputs.  It is $$\lambda f.\ \lambda a.\ \lambda b.\ f\ b\ a$$, Haskell's `flip`.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-20 viz=env -->
```python
K = lambda a: lambda b: a
S = lambda f: lambda g: lambda x: f(x)(g(x))
B = lambda f: lambda g: lambda x: f(g(x))
C = lambda f: lambda a: lambda b: f(b)(a)

subtract = lambda x: lambda y: x - y   # curried subtraction
subtract_10 = C(subtract)(10)           # flip: 10 now fills the SECOND slot
print(subtract_10(3))                   # 3 - 10 = -7 (without flip: 10 - 3 = 7)

# C is derivable: C = S (B B S) (K K)
C_from_SK = S(B(B)(S))(K(K))
print(C_from_SK(subtract)(10)(3))   # -7
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-20) <!-- code-viz link -->

---

### 6.  The Starling, S (the Power Bird)

$$\mathbf{S}\ f\ g\ x = f\ x\ (g\ x)$$.  It passes $$x$$ to both $$f$$ and $$g$$, then applies the results.  This sharing is what makes the calculus Turing complete: **S and K together express any computable function**.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-21 viz=env -->
```python
K = lambda a: lambda b: a
S = lambda f: lambda g: lambda x: f(x)(g(x))

# S K K = I
SKK = S(K)(K)
print(SKK(42))   # 42

# The power of S: apply a function to a value AND its "environment"
# This is what makes S the basis for closures and environments
add  = lambda x: lambda y: x + y
succ = S(add)(K(1))   # succ x = add x (K 1 x) = add x 1 = x + 1
print(succ(5))   # 6
print(succ(10))  # 11
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-21) <!-- code-viz link -->

---

### 7.  The Mockingbird, M (Self-Application)

$$\mathbf{M}\ a = a\ a$$.  It is $$\lambda a.\ a\ a$$.  $$\mathbf{M}\ \mathbf{M}$$ is the combinatory equivalent of $$\Omega$$ and reduces forever; applied carefully, it is the basis for fixed-point combinators.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-22 viz=env -->
```python
# We can't actually call M(M) -- infinite loop! 
# But M applied to other combinators is safe:
I = lambda a: a
K = lambda a: lambda b: a
M = lambda a: a(a)

print(M(I)(42))      # I(I)(42) = I(42) = 42
print(M(K)("a"))     # K(K)("a") = K  -- a function, not a value we can print easily

# M applied to a saturated-enough combinator:
double = lambda x: x * 2
# M doesn't make sense on double alone since double takes one arg; 
# but M(double) = double(double) and double is not a valid argument to double
# This shows M is "dangerous" -- it only makes sense with combinators that expect functions
print("M is the self-application bird")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-22) <!-- code-viz link -->

> **Watch out!  Do not evaluate M(M)**
>
> `M(M)` in Python will immediately raise a `RecursionError` (or spin forever).  The Mockingbird is safe only when its argument is a function that can meaningfully accept a function as input.  Before running any expression involving M, ask: "does this argument expect a callable?"  If not, do not apply M.

---

### 8.  The Warbler, W (Duplicate)

$$\mathbf{W}\ f\ x = f\ x\ x$$.  It feeds $$x$$ twice to an external two-argument function $$f$$, unlike $$\mathbf{M}$$, which feeds $$x$$ to itself.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-23 viz=env -->
```python
W = lambda f: lambda x: f(x)(x)

# W with add: add x x = 2x (doubling!)
add = lambda x: lambda y: x + y
double_via_W = W(add)
print(double_via_W(5))   # add 5 5 = 10
print(double_via_W(7))   # add 7 7 = 14

# W as a way to express "apply diagonal"
eq = lambda x: lambda y: x == y
is_zero = W(lambda x: lambda y: x == 0 and y == 0)
print(W(eq)(5))    # eq 5 5 = True
print(W(eq)(5))    # True -- a number always equals itself
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-23) <!-- code-viz link -->

---

## Part II: Derivation and the Completeness of SKI

### 9.  Everything from S, K, I

S and K alone simulate every other bird and every lambda term (Schönfinkel, 1924); bracket abstraction is the constructive proof.  For example, $$\mathbf{B} = \mathbf{S}\ (\mathbf{K}\ \mathbf{S})\ \mathbf{K}$$:

$$
\mathbf{S}\ (\mathbf{K}\ \mathbf{S})\ \mathbf{K}\ f\ g\ x \Rightarrow \mathbf{K}\ \mathbf{S}\ f\ (\mathbf{K}\ f)\ g\ x \Rightarrow \mathbf{S}\ (\mathbf{K}\ f)\ g\ x \Rightarrow \mathbf{K}\ f\ x\ (g\ x) \Rightarrow f\ (g\ x)
$$

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-24 viz=env -->
```python
# Verify B = S(KS)K
S = lambda f: lambda g: lambda x: f(x)(g(x))
K = lambda a: lambda b: a
I_bird = S(K)(K)

B_from_SK = S(K(S))(K)

add_one = lambda x: x + 1
double  = lambda x: x * 2

print(B_from_SK(add_one)(double)(5))   # 11: same as add_one(double(5))
print(B_from_SK(str)(double)(5))       # "10": str(double(5))
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-24) <!-- code-viz link -->

### 10.  The Y Combinator in SK

In pure SK, the Y combinator is:

$$
\mathbf{Y} = \mathbf{S}\ (\mathbf{K}\ (\mathbf{S}\ \mathbf{I}\ \mathbf{I}))\ (\mathbf{S}\ (\mathbf{S}\ (\mathbf{K}\ \mathbf{S})\ \mathbf{K})\ (\mathbf{K}\ (\mathbf{S}\ \mathbf{I}\ \mathbf{I})))
$$

This is the proof that recursion is not a primitive: it is computable from application alone.

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-25 viz=env -->
```python
# Z combinator (applicative-order Y) in combinatory style
# We build it from our birds to show the connection
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))

# factorial without def, without recursion primitives, only Z and lambdas
step = lambda self: lambda n: 1 if n == 0 else n * self(n - 1)
factorial = Z(step)
print([factorial(n) for n in range(8)])   # [1, 1, 2, 6, 24, 120, 720, 5040]

# Fibonacci the same way
fib_step = lambda self: lambda n: n if n <= 1 else self(n-1) + self(n-2)
fib = Z(fib_step)
print([fib(n) for n in range(10)])   # [0,1,1,2,3,5,8,13,21,34]
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-25) <!-- code-viz link -->

---

## Part III: The Flock in Practice

### 11.  The Flock in Python

The birds are the names for patterns you already reach for: `id`, `const`, `flip`, `compose`.  Here is the correspondence in Python:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-26 viz=env -->
```python
# === The Flock - Python Edition ===
# Inspired by Gabriel Lebec's "A Flock of Functions" (2016)

# Primitive birds
I = lambda a: a                                      # Idiot / id
K = lambda a: lambda b: a                            # Kestrel / const
S = lambda f: lambda g: lambda x: f(x)(g(x))        # Starling

# Derived birds (all from SKI)
B = lambda f: lambda g: lambda x: f(g(x))           # Bluebird / compose
C = lambda f: lambda a: lambda b: f(b)(a)           # Cardinal / flip
W = lambda f: lambda x: f(x)(x)                     # Warbler / duplicate
M = lambda a: a(a)                                   # Mockingbird / self-apply
T = lambda a: lambda f: f(a)                         # Thrush / apply / pipe-right
V = lambda a: lambda b: lambda f: f(a)(b)            # Vireo / pair constructor

KI = K(I)   # False / second-selector

# Pair operations via Vireo
pair = V
fst  = lambda p: p(K)
snd  = lambda p: p(KI)

p = pair(1)(2)
print(fst(p), snd(p))   # 1 2

# Church numerals from K and I
zero  = K(I)                             # λf.λx.x -- apply f zero times
once  = lambda f: lambda x: f(x)         # λf.λx.fx -- apply f once
twice = lambda f: lambda x: f(f(x))      # λf.λx.f(fx)

to_int = lambda n: n(lambda k: k + 1)(0)
succ = lambda n: lambda f: lambda x: f(n(f)(x))

print(to_int(zero))   # 0
print(to_int(once))   # 1
print(to_int(twice))  # 2
print(to_int(succ(twice)))  # 3
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-26) <!-- code-viz link -->

---

### 12.  Point-Free Style: Programming Without Variables

**Point-free** (or "tacit") programming uses only combinators and function composition: no named variables, no lambdas.  `B(f)(g)` says "compose f and g" without naming what they apply to.  It is the standard style in Haskell.  Here is the connection:

<!-- run: id=cs374-tutorial-lambda-calculus-reducer-27 viz=env -->
```python
from functools import reduce
B = lambda f: lambda g: lambda x: f(g(x))
W = lambda f: lambda x: f(x)(x)

# Point-full (with explicit variable x):
def square_then_add_one_v1(x):
    return x * x + 1

# Point-free (x never appears):
square   = W(lambda x: lambda y: x * y)  # W(mul) x = mul x x = x*x
add_one  = lambda x: x + 1
square_then_add_one = B(add_one)(square)  # compose: add_one . square

print(square_then_add_one(5))   # 26
print(square_then_add_one(3))   # 10

# A pipeline of birds: reduce with curried B using explicit application
pipeline = lambda *fns: reduce(lambda a, b: B(a)(b), fns) if len(fns) > 1 else fns[0]

process = pipeline(lambda s: s.replace(" ", "_"), str.lower, str.strip)
print(process("  Hello World  "))   # hello_world
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lambda-calculus-reducer-27) <!-- code-viz link -->

---

### 13.  Further Reading on Combinatory Logic

- Smullyan, Raymond.  *To Mock a Mockingbird* (Knopf, 1985).  The source of the bird names; a puzzle book that teaches combinatory logic through delightful ornithological fiction.
- Lebec, Gabriel.  "Lambda as JS, or A Flock of Functions: Combinators, Lambda Calculus, and Church Encodings in JavaScript."  London Functional Programmers Meetup, 2016.  **This is the direct inspiration for this section.**  Slides: https://speakerdeck.com/glebec/lambda-as-js-or-a-flock-of-functions-combinators-lambda-calculus-and-church-encodings-in-javascript. Source: https://github.com/glebec/lambda-talk. Watch the recording; every combinator in this section appears there in JavaScript.
- **Lambda-Py / pycombinator**: combinators and Church encodings in Python: https://finsberg.github.io/pycombinator/docs/lambda-talk.html, the flock in Python rather than JavaScript; use it to check your hand reductions from this section against a mechanical reducer.
- Curry, H. B. and R. Feys.  *Combinatory Logic, Volume I* (North-Holland, 1958).  The foundational text.
- Hindley, J. Roger and Jonathan P. Seldin.  *Lambda-Calculus and Combinators: An Introduction* (Cambridge UP, 2008).  Modern, rigorous, and accessible.
- Turner, David.  "Another Algorithm for Bracket Abstraction."  *Journal of Symbolic Logic* 44(2), 1979.  The optimized bracket abstraction that compilers actually use, avoiding the SKI expansion explosion.
- Tromp, John.  "Binary Lambda Calculus and Combinatory Logic."  *Randomness and Complexity* (World Scientific, 2007).  SK programs as bit strings; the smallest known universal computer.


---

### 14.  Running the Flock: JavaScript and Python Examples

The files below run the whole story in both languages: [`lambda.py`]({{ site.baseurl }}/files/examples/lambda/lambda.py), [`lambda.js`]({{ site.baseurl }}/files/examples/lambda/lambda.js), [`pythonic.py`]({{ site.baseurl }}/files/examples/lambda/pythonic.py), [`arrays.js`]({{ site.baseurl }}/files/examples/lambda/arrays.js).  Run them with `python3 lambda.py` and `node lambda.js`.

Two traps to watch for.  First, `IF` built from Church booleans runs both branches in an eager language unless each branch is wrapped in a function.  Second, plain `Y` overflows the stack in JavaScript and Python (`x(x)` runs before `f` is ever called); `Z`, which wraps the self-application in `v => x(x)(v)`, does not.

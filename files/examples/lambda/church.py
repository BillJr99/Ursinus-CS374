#!/usr/bin/env python3
"""church.py: every Church encoding from the two lambda calculus decks, as Python lambdas.

Run: python3 church.py

Each section below is the "In Python" block that follows a lambda term or a
derivation in the decks, in deck order, and each assert states the result that
derivation reaches.  The sections build on one another, top to bottom.
.github/scripts/test_python_lambdas.py checks that this file and the decks hold
exactly the same blocks, so edit a block in the deck and here together.

Python evaluates every argument before it calls a function (call-by-value), so
two things differ from the pure calculus: the branches of IF go in as thunks
(lambda: ...) and IF calls only the one it selects, and recursion uses Z, because
Y loops forever in Python (it raises RecursionError).
"""
import ast
import sys

# ===== Lambda Calculus I (_pages/Activities/liascript-lambdacalculus1.md)

# --- church-py: identity ---
# (λx.x) z ->β z
I = lambda x: x
assert I("z") == "z"

# --- church-py: k ---
# (λx.λy.x) A B ->β (λy.A) B ->β A
K = lambda x: lambda y: x
assert K("A")("B") == "A"

# --- church-py: apply-twice ---
# (λf.λx.f (f x)) g a ->β (λx.g (g x)) a ->β g (g a)
TWICE = lambda f: lambda x: f(f(x))
g = lambda s: "g(" + s + ")"     # a stand-in for the free g that shows each call
assert TWICE(g)("a") == "g(g(a))"

# --- church-py: capture ---
# (λx.λy.x) y =α (λx.λz.x) y ->β λz.y
y = "free y"
const_y = (lambda x: lambda y: x)(y)
assert const_y("any argument") == "free y"

# --- church-py: two-roads ---
# (λx.λy.x y) (λz.z) w ->> w, whichever redex fires first
assert (lambda x: lambda y: x(y))(lambda z: z)("w") == "w"

# --- church-py: rename ---
# (λx.λy.x y) y =α (λx.λz.x z) y ->β λz.y z
y = lambda arg: "y(" + arg + ")"   # the free y, as a function that shows its argument
result = (lambda x: lambda y: x(y))(y)
assert result("z") == "y(z)"

# --- church-py: i-i-and-k-i ---
# (λx.x) (λx.x) ->β λx.x, and K I a b ->> b
I = lambda x: x
K = lambda x: lambda y: x
assert I(I) is I
assert K(I)("a")("b") == "b"

# --- church-py: k-i-omega ---
# K I Ω ->> I in normal order.  Python evaluates Ω first, so pass it as a thunk instead.
OMEGA = lambda: (lambda w: w(w))(lambda w: w(w))   # calling it recurses until Python stops it
assert K(I)(OMEGA) is I
try:
    K(I)(OMEGA())
    omega_finished = True
except RecursionError:
    omega_finished = False
assert omega_finished is False

# ===== Lambda Calculus II (_pages/Activities/liascript-lambdacalculus2.md)

# --- church-py: k-i ---
# K I ->β λy.λx.x =α KI, and KI a b ->> b
I = lambda x: x
K = lambda x: lambda y: x
KI = K(I)
assert KI("a") is I
assert KI("a")("b") == "b"

# --- church-py: c-and-s ---
# C K A B = KI A B, and S K K A = I A
C = lambda f: lambda a: lambda b: f(b)(a)
S = lambda f: lambda g: lambda x: f(x)(g(x))
assert C(K)("A")("B") == KI("A")("B") == "B"
assert S(K)(K)("A") == I("A") == "A"

# --- church-py: booleans ---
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

# --- church-py: not-true ---
# NOT TRUE ->> FALSE
assert to_bool(NOT(TRUE)) is False

# --- church-py: and-true-false ---
# AND TRUE FALSE ->> FALSE
assert to_bool(AND(TRUE)(FALSE)) is False

# --- church-py: discard-omega ---
# AND FALSE Ω ->> FALSE and OR TRUE Ω ->> TRUE, with Ω passed as a thunk
OMEGA = lambda: (lambda w: w(w))(lambda w: w(w))   # calling it recurses until Python stops it
AND_LAZY = lambda p: lambda q: p(q)(lambda: p)()
OR_LAZY  = lambda p: lambda q: p(lambda: p)(q)()
assert to_bool(AND_LAZY(FALSE)(OMEGA)) is False
assert to_bool(OR_LAZY(TRUE)(OMEGA)) is True

# --- church-py: not-and-equals ---
# NOT TRUE = FALSE, NOT FALSE = TRUE, and both EQUALS definitions give the truth table
EQ_SELECT   = lambda p: lambda q: p(q)(NOT(q))
EQ_RULE_OUT = lambda p: lambda q: AND(OR(p)(NOT(q)))(OR(NOT(p))(q))
assert (to_bool(NOT(TRUE)), to_bool(NOT(FALSE))) == (False, True)
assert [to_bool(EQ_SELECT(p)(q)) for p in (FALSE, TRUE) for q in (FALSE, TRUE)] == [True, False, False, True]
assert [to_bool(EQ_RULE_OUT(p)(q)) for p in (FALSE, TRUE) for q in (FALSE, TRUE)] == [True, False, False, True]

# --- church-py: if ---
# IF TRUE u v ->> u and IF FALSE u v ->> v
IF = lambda b: lambda t: lambda e: b(t)(e)
assert IF(TRUE)("u")("v") == "u"
assert IF(FALSE)("u")("v") == "v"

# --- church-py: not-false ---
# NOT FALSE ->> TRUE
assert to_bool(NOT(FALSE)) is True

# --- church-py: if-omega ---
# IF TRUE a Ω ->> a, with both branches passed as thunks
assert IF(TRUE)(lambda: "a")(OMEGA)() == "a"

# --- church-py: numerals ---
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

# --- church-py: zero-and-two-applied ---
# ZERO g a ->> a and TWO g a ->> g (g a)
g = lambda s: "g(" + s + ")"     # a stand-in for the free g that shows each call
assert ZERO(g)("a") == "a"
assert TWO(g)("a") == "g(g(a))"

# --- church-py: succ-one ---
# SUCC ONE ->> TWO
assert to_int(SUCC(ONE)) == 2
assert SUCC(ONE)(g)("a") == TWO(g)("a") == "g(g(a))"

# --- church-py: succ-two ---
# SUCC TWO ->> THREE
assert to_int(SUCC(TWO)) == 3

# --- church-py: add-two-three ---
# ADD TWO THREE and PLUS TWO THREE ->> λf.λx.f (f (f (f (f x)))), which is FIVE
assert to_int(ADD(TWO)(THREE)) == 5
assert PLUS(TWO)(THREE)(g)("x") == "g(g(g(g(g(x)))))"

# --- church-py: plus-one-two ---
# PLUS ONE TWO ->> THREE
assert to_int(PLUS(ONE)(TWO)) == 3

# --- church-py: iszero ---
# ISZERO ZERO ->> TRUE, ISZERO ONE ->> FALSE and ISZERO TWO ->> FALSE
ISZERO = lambda n: n(lambda z: FALSE)(TRUE)
assert to_bool(ISZERO(ZERO)) is True
assert to_bool(ISZERO(ONE)) is False
assert to_bool(ISZERO(TWO)) is False

# --- church-py: mult-two-three ---
# MULT TWO THREE ->> SIX, and MULT THREE TWO reaches the same numeral
assert to_int(MULT(TWO)(THREE)) == 6
assert to_int(MULT(THREE)(TWO)) == 6

# --- church-py: pow ---
# POW TWO TWO ->> FOUR, and POW TWO ZERO ->> λx.x, which acts like ONE
POW = lambda m: lambda n: n(m)
assert to_int(POW(TWO)(TWO)) == 4
assert POW(TWO)(ZERO)("anything") == "anything"
assert to_int(POW(TWO)(ZERO)) == 1

# --- church-py: f-f-three ---
# F F THREE ->> SIX.  PRED is the predecessor from the pairs extension at the end of this page.
PAIR  = lambda a: lambda b: lambda s: s(a)(b)
FST   = lambda p: p(TRUE)
SND   = lambda p: p(FALSE)
SHIFT = lambda p: PAIR(SUCC(FST(p)))(FST(p))
PRED  = lambda n: SND(n(SHIFT)(PAIR(ZERO)(ZERO)))
F = lambda self: lambda n: IF(ISZERO(n))(lambda: ONE)(lambda: MULT(n)(self(self)(PRED(n))))()
assert to_int(F(F)(THREE)) == 6

# --- church-py: generator ---
# G is the generator, and FACT = F F with F = λself. G (λv. (self self) v)
G = lambda rec: lambda n: IF(ISZERO(n))(lambda: ONE)(lambda: MULT(n)(rec(PRED(n))))()
F = lambda self: G(lambda v: self(self)(v))
assert to_int(F(F)(THREE)) == 6

# --- church-py: z ---
# Z = λf. (λx. f (λv. (x x) v)) (λx. f (λv. (x x) v)), and FACT = Z G
Z = lambda f: (lambda x: f(lambda v: x(x)(v)))(lambda x: f(lambda v: x(x)(v)))
assert to_int(Z(G)(THREE)) == 6

# --- church-py: y ---
# Y = λf. (λx. f (x x)) (λx. f (x x)).  In Python, Y G never returns.
Y = lambda f: (lambda x: f(x(x)))(lambda x: f(x(x)))
try:
    Y(G)
    y_returned = True
except RecursionError:
    y_returned = False
assert y_returned is False

# --- church-py: fst-snd ---
# FST (PAIR u v) ->> u and SND (PAIR u v) ->> v
PAIR = lambda x: lambda y: lambda s: s(x)(y)
FST  = lambda p: p(TRUE)
SND  = lambda p: p(FALSE)
assert FST(PAIR("u")("v")) == "u"
assert SND(PAIR("u")("v")) == "v"

# --- church-py: pred-one ---
# PRED ONE ->> ZERO
SHIFT = lambda p: PAIR(SUCC(FST(p)))(FST(p))
PRED  = lambda n: SND(n(SHIFT)(PAIR(ZERO)(ZERO)))
assert to_int(PRED(ONE)) == 0

# --- church-py: pred-two ---
# PRED TWO ->> ONE, and PRED ZERO stays at ZERO
assert to_int(PRED(TWO)) == 1
assert to_int(PRED(ZERO)) == 0

# --- church-py: sub ---
# SUB TWO ONE ->> ONE, and SUB stops at ZERO instead of going negative
SUB = lambda m: lambda n: n(PRED)(m)
assert to_int(SUB(TWO)(ONE)) == 1
assert to_int(SUB(ONE)(TWO)) == 0

# --- church-py: fixed-point-equation ---
# Y g = g (Y g).  Python cannot evaluate Y g, so check the same equation for Z:
# Z G n and G (Z G) n give the same numeral.
assert to_int(Z(G)(TWO)) == to_int(G(Z(G))(TWO)) == 2

# --- church-py: y-k-a ---
# Y (K a) ->> a in normal order.  In Python Y (K a) loops forever, and Z (K a) gives a.
try:
    Y(K("a"))
    y_returned = True
except RecursionError:
    y_returned = False
assert y_returned is False
assert Z(K("a")) == "a"

# --- church-py: fact ---
# FACT ZERO ->> ONE, FACT ONE ->> ONE and FACT TWO ->> TWO, with Z in place of Y
FACT = Z(G)
assert to_int(FACT(ZERO)) == 1
assert to_int(FACT(ONE)) == 1
assert to_int(FACT(TWO)) == 2
assert to_int(FACT(THREE)) == 6

# --- church-py: z-g ---
# Z g ->> g (λv. V V v).  With g = λr. r, Z g returns that λv wrapper, and Y g loops.
wrapper = Z(lambda r: r)
assert callable(wrapper)
try:
    Y(lambda r: r)
    y_returned = True
except RecursionError:
    y_returned = False
assert y_returned is False

# ===== end
# Reaching this line means every assert above ran and held.
_count = sum(isinstance(node, ast.Assert) for node in ast.parse(open(__file__, encoding="utf-8").read()).body)
print(f"church.py: {_count} assertions passed")
sys.exit(0)

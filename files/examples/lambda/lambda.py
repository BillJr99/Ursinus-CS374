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

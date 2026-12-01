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

#!/usr/bin/env python3
"""Mechanical checks on the Church encoding results the lambda decks teach.

Usage: python3 .github/scripts/test_lambda_results.py

check_lambda_derivations.py proves that every printed step is valid.  This file
adds three things on top of it, using the same normal-order reducer:

1.  Results.  Each named term reduces (normal order) to the numeral or boolean
    the decks claim, including FACT THREE = SIX, which no deck prints in full.
2.  Traces.  For the short derivations the decks present as normal order, every
    ->β line is exactly the step the reducer's own normal-order strategy takes,
    so the deck's sequence and the machine's sequence are the same sequence.
3.  The checker itself.  A tampered step and an unproven ->> lemma are rejected.

Exit status 1 on any failure.  Standard library only.
"""

import contextlib
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_lambda_derivations as C  # noqa: E402

# The Lambda Calculus II material is split across the class deck and its
# self-paced practice decks.  Read them together, in teaching order.
_HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DECKS = [
    os.path.join(_HERE, '_pages', 'Activities', 'liascript-lambdacalculus2.md'),
    os.path.join(_HERE, '_pages', 'Activities', 'liascript-lambdacalculus2-practice.md'),
    os.path.join(_HERE, '_pages', 'Activities', 'liascript-lambdacalculus2-checks.md'),
    os.path.join(_HERE, '_pages', 'Activities', 'liascript-lambdacalculus2-going-further.md'),
]

failures = []


def check(cond, msg):
    print(('ok    ' if cond else 'FAIL  ') + msg)
    if not cond:
        failures.append(msg)


C.DEFS['FIVE'] = C.parse('λf.λx.f (f (f (f (f x))))')
C.NAMES.add('FIVE')


def nf(src, limit=200000):
    return C.normalize(C.expand(C.parse(src)), limit=limit)


# 1. Results ---------------------------------------------------------------
RESULTS = [
    ('SUCC ZERO', 'ONE'), ('SUCC ONE', 'TWO'), ('SUCC TWO', 'THREE'),
    ('PLUS ONE TWO', 'THREE'), ('PLUS TWO THREE', 'FIVE'),
    ('MULT TWO TWO', 'FOUR'), ('MULT TWO THREE', 'SIX'), ('MULT THREE TWO', 'SIX'),
    ('ISZERO ZERO', 'TRUE'), ('ISZERO ONE', 'FALSE'), ('ISZERO TWO', 'FALSE'),
    ('PRED ZERO', 'ZERO'), ('PRED ONE', 'ZERO'), ('PRED TWO', 'ONE'), ('PRED THREE', 'TWO'),
    ('SUB TWO ONE', 'ONE'), ('SUB THREE ONE', 'TWO'), ('SUB THREE THREE', 'ZERO'),
    ('SUB ONE TWO', 'ZERO'),  # monus: truncated at zero
    ('FACT ZERO', 'ONE'), ('FACT ONE', 'ONE'), ('FACT TWO', 'TWO'), ('FACT THREE', 'SIX'),
    ('Y (K a)', 'a'),
]
for term, want in RESULTS:
    got, steps = nf(term)
    ok = got is not None and C.aeq(got, C.expand(C.parse(want)))
    check(ok, '%-16s ->> %-6s (%d normal-order steps)' % (term, want, steps))

for term in ('Y g', 'g (Y g)', 'Z g', 'Ω'):
    got, steps = nf(term, limit=300)
    check(got is None, '%-16s has no normal form (still reducing after %d steps)' % (term, steps))

# Y g and g (Y g) are beta-equal: both reach g (W W) in a few steps.
yg = C.expand(C.parse('Y g'))
gyg = C.expand(C.parse('g (Y g)'))
target = C.expand(C.parse('g ((λx.g (x x)) (λx.g (x x)))'))
yg2 = C.normal_step(C.normal_step(yg))
gyg1 = C.normal_step(gyg)
check(C.aeq(yg2, target) and C.aeq(gyg1, target),
      'Y g ->β ->β g (W W) and g (Y g) ->β g (W W): Y g = g (Y g)')


# 2. Traces ----------------------------------------------------------------
NORMAL_ORDER_BLOCKS = [
    'SUCC ONE', 'SUCC TWO', 'PLUS ONE TWO', 'ADD TWO THREE',
    'ISZERO ZERO', 'ISZERO ONE', 'ISZERO TWO', 'MULT TWO THREE',
    'PRED ONE', 'PRED TWO', 'Y g', 'Y (K a)', 'FACT ZERO', 'Z g',
]
text = '\n\n'.join(open(path, encoding='utf-8').read() for path in DECKS)
found = {}
for lineno, blk in C.blocks(text):
    rows = [r for r in blk if r.strip()]
    if not rows or not rows[0].startswith('    '):
        continue
    head = C.split_term_label(rows[0][4:])[0].strip()
    if head in NORMAL_ORDER_BLOCKS and head not in found:
        found[head] = (lineno, rows)
for head in NORMAL_ORDER_BLOCKS:
    if head not in found:
        check(False, 'deck has a derivation block starting %r' % head)
        continue
    lineno, rows = found[head]
    prev = None
    nsteps = 0
    mismatch = None
    for r in rows:
        m = C.PREFIX.match(r)
        t = C.expand(C.parse(C.split_term_label(m.group(2))[0]))
        if m.group(1) == '->β ':
            nsteps += 1
            if not C.aeq(C.normal_step(prev), t):
                mismatch = r.strip()[:60]
        prev = t
    check(mismatch is None,
          'deck line %d %-14s: all %d ->β lines are the reducer\'s normal-order steps%s'
          % (lineno, head, nsteps, '' if mismatch is None else ' (differs at %r)' % mismatch))


# 3. The checker rejects bad derivations ----------------------------------
def run_checker(md):
    with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False, encoding='utf-8') as f:
        f.write(md)
        name = f.name
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return C.main(name)
    finally:
        os.unlink(name)


good = """```text
    SUCC ONE
=   ⟦(λn.λf.λx.f (n f x)) ONE⟧   unfold SUCC
->β λf.λx.f (ONE f x)             n := ONE
=   λf.λx.f (⟦(λg.λy.g y) f⟧ x)   unfold ONE
->β λf.λx.f ⟦(λy.f y) x⟧          g := f
->β λf.λx.f (f x)                 y := x
```
"""
check(run_checker(good) == 0, 'checker accepts a correct SUCC ONE')
check(run_checker(good.replace('->β λf.λx.f (f x) ', '->β λf.λx.f (f (f x))')) == 1,
      'checker rejects a step that is not the contraction of the marked redex')
check(run_checker(good.replace('n := ONE', 'm := ONE')) == 1,
      'checker rejects a label that names the wrong parameter')
lemma = """```text
    SUB TWO ONE
=   ⟦(λm.λn.n PRED m) TWO⟧ ONE   unfold SUB
->β ⟦(λn.n PRED TWO) ONE⟧        m := TWO
->β ONE PRED TWO                 n := ONE
=   ⟦(λf.λx.f x) PRED⟧ TWO       unfold ONE
->β ⟦(λx.PRED x) TWO⟧            f := PRED
->β ⟦PRED TWO⟧                   x := TWO
->> ONE                          PRED TWO, not proven in this file
```
"""
check(run_checker(lemma) == 1, 'checker rejects a ->> lemma that no block in the file proves')

def test_lambda_results():
    """pytest entry point: the checks above run at import time."""
    assert not failures, '%d checks failed' % len(failures)


if __name__ == '__main__':
    print('%d checks failed' % len(failures) if failures else 'all checks passed')
    sys.exit(1 if failures else 0)

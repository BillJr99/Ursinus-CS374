#!/usr/bin/env python3
"""Run every "In Python" block in the lambda decks and keep church.py identical to them.

Usage: python3 .github/scripts/test_python_lambdas.py

Each lambda term or derivation in liascript-lambdacalculus1.md and
liascript-lambdacalculus2.md is followed by a Python block marked
<!-- church-py: ID -->.  This test:

1.  Runs each deck's blocks in order, in one namespace per deck (they build on
    one another), and fails on any exception.  Every assert must be a top-level
    statement of its block, so finishing the block means every assert ran.
2.  Checks that files/examples/lambda/church.py holds the same blocks, with the
    same ids, in the same order, and the same text, and that it runs cleanly.
3.  Checks that the decks define every encoding they teach (TRUE ... FACT).
4.  Checks the test itself: a block with a wrong expected value must fail.

Exit status 1 on any failure.  Standard library only.
"""

import ast
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
DECKS = [os.path.join(ROOT, '_pages', 'Activities', f'liascript-lambdacalculus{n}.md') for n in (1, 2)]
# Lambda Calculus II is split across the class deck and its self-paced practice
# decks.  Read each course deck as one ordered set, so the blocks still build on
# one another and still match church.py.
GROUPS = {
    1: [DECKS[0]],
    2: [DECKS[1],
         os.path.join(ROOT, '_pages', 'Activities', 'liascript-lambdacalculus2-practice.md'),
         os.path.join(ROOT, '_pages', 'Activities', 'liascript-lambdacalculus2-checks.md'),
         os.path.join(ROOT, '_pages', 'Activities', 'liascript-lambdacalculus2-going-further.md')],
}
CHURCH = os.path.join(ROOT, 'files', 'examples', 'lambda', 'church.py')
BLOCK = re.compile(r'^<!-- church-py: (\S+) -->\n```python\n(.*?)\n```$', re.M | re.S)
SECTION = re.compile(r'^# --- church-py: (\S+) ---\n(.*?)(?=^# --- church-py: |^# ===|\Z)', re.M | re.S)
REQUIRED = {
    1: ['I', 'K', 'TWICE', 'OMEGA'],
    2: ['I', 'K', 'KI', 'C', 'S', 'TRUE', 'FALSE', 'NOT', 'AND', 'OR', 'IF', 'ZERO', 'ONE', 'TWO',
        'THREE', 'SUCC', 'PLUS', 'ADD', 'MULT', 'POW', 'ISZERO', 'PAIR', 'FST', 'SND', 'SHIFT',
        'PRED', 'SUB', 'G', 'Z', 'Y', 'FACT', 'to_int', 'to_bool'],
}

failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)
        print('FAIL ' + msg)
    return cond


def deck_blocks(path):
    return BLOCK.findall(open(path, encoding='utf-8').read())


def asserts_in(ident, code):
    """Count the asserts in a block; each must be a top-level statement."""
    tree = ast.parse(code, filename=ident)
    top = [n for n in tree.body if isinstance(n, ast.Assert)]
    every = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    check(len(top) == len(every), f'{ident}: an assert is nested inside another statement')
    check(len(top) > 0, f'{ident}: no assert')
    return len(top)


def run_blocks(blocks, label):
    """Run blocks in order in one namespace.  Returns (namespace, asserts run)."""
    ns = {'__name__': 'church_py_test'}
    total = 0
    for ident, code in blocks:
        n = asserts_in(ident, code)
        try:
            exec(compile(code, f'{label}:{ident}', 'exec'), ns)
        except AssertionError:
            check(False, f'{label}:{ident}: an assertion failed')
            continue
        except Exception as e:  # noqa: BLE001
            check(False, f'{label}:{ident}: raised {type(e).__name__}: {e}')
            continue
        total += n
    return ns, total


def main():
    if not __debug__:
        print('FAIL run without -O: asserts are switched off')
        return 1
    sys.setrecursionlimit(1000)
    all_blocks = []
    grand = 0
    for n in sorted(GROUPS):
        blocks = []
        for path in GROUPS[n]:
            name = os.path.basename(path)
            page_blocks = deck_blocks(path)
            ids = [i for i, _ in page_blocks]
            check(len(ids) == len(set(ids)), f'{name}: duplicate church-py ids')
            raw = open(path, encoding='utf-8').read().count('<!-- church-py:')
            check(raw == len(page_blocks),
                  f'{name}: {raw} markers but {len(page_blocks)} well-formed blocks')
            blocks += page_blocks
        check(len(blocks) > 0, f'lambda{n}: no church-py blocks')
        ns, total = run_blocks(blocks, f'lambda{n}')
        missing = [k for k in REQUIRED[n] if k not in ns]
        check(not missing, f'lambda{n}: never defines {missing}')
        print(f'lambda{n}: {len(blocks)} blocks, {total} assertions passed')
        grand += total
        all_blocks += blocks

    # church.py: same blocks, same order, same text
    text = open(CHURCH, encoding='utf-8').read()
    sections = [(i, c.rstrip('\n')) for i, c in SECTION.findall(text)]
    check([i for i, _ in sections] == [i for i, _ in all_blocks],
          'church.py sections are not the deck blocks in deck order')
    for (i, code), (j, sec) in zip(all_blocks, sections):
        if i == j:
            check(code == sec, f'church.py section {i} differs from the deck block')
    p = subprocess.run([sys.executable, CHURCH], capture_output=True, text=True, timeout=120)
    check(p.returncode == 0, f'church.py exited {p.returncode}: {p.stderr.strip()[-300:]}')
    check(f'church.py: {grand} assertions passed' in p.stdout,
          f'church.py did not report {grand} assertions: {p.stdout.strip()[-200:]}')

    # the test catches a wrong value
    lambda1_count = len(deck_blocks(GROUPS[1][0]))
    tampered = [(i, c.replace('== 6', '== 7')) for i, c in all_blocks[lambda1_count:]]
    before = len(failures)
    with open(os.devnull, 'w') as quiet:
        old, sys.stdout = sys.stdout, quiet
        try:
            run_blocks(tampered, 'tampered')
        finally:
            sys.stdout = old
    caught = len(failures) > before
    del failures[before:]
    check(caught, 'a block with a wrong expected value (== 7 for SIX) was not caught')

    print(f'total: {grand} assertions in {len(all_blocks)} blocks; church.py in step with the decks')
    if failures:
        print(f'{len(failures)} failure(s)')
        return 1
    print('all checks passed')
    return 0


def test_python_lambdas():
    """pytest entry point: run the whole deck and church.py check."""
    assert main() == 0


if __name__ == '__main__':
    sys.exit(main())

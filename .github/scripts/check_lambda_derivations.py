#!/usr/bin/env python3
"""Check the one-redex-per-line lambda derivations in the course pages.

Usage: python3 .github/scripts/check_lambda_derivations.py PAGE.md [PAGE.md ...]

It reads the file itself, so what is checked is exactly the text on the page.
A derivation is a ```text block with at least one line starting '->β', '->>' or '=α'
(blocks containing the word WRONG are deliberate counter-examples and are listed,
not checked).  Line forms:

    TERM            LABEL      the starting term (four spaces)
=   TERM            LABEL      same term: a definition unfolded or folded
=α  TERM            LABEL      same term up to renaming bound names
->β TERM            LABEL      exactly one beta step: the redex marked ⟦ ⟧ on the line above
->> TERM            LABEL      a sub-reduction proven in full in another block of the file
                               (the marked subterm is any line of a block that reaches its
                               normal form, and it is replaced by that normal form)

Checks per ->β line: the line above has exactly one ⟦ ⟧ marker, it surrounds a beta
redex, contracting that redex (capture-avoiding) gives this line, and the label's
'x := N' names the redex's parameter and argument.  Per block: the last line is the
normal form of the first (normal order), or the first term has no normal form and every
step is valid, or the block follows applicative order (each step is the applicative-order
step) and applicative order never terminates.  Exit status 1 on any failure.

The names a block may use (TRUE, PLUS, PRED, SUB, Y, Z, G, W, ...) are defined in DEFS_SRC below.
Standard library only.
"""

import re
import sys
sys.setrecursionlimit(20000)

DEFS_SRC = {
    'I': 'λx.x',
    'K': 'λx.λy.x',
    'KI': 'λx.λy.y',
    'TRUE': 'λa.λb.a',
    'FALSE': 'λa.λb.b',
    'IF': 'λb.λt.λe.b t e',
    'NOT': 'λb.b FALSE TRUE',
    'AND': 'λp.λq.p q p',
    'OR': 'λp.λq.p p q',
    'ZERO': 'λf.λx.x',
    'ONE': 'λf.λx.f x',
    'TWO': 'λf.λx.f (f x)',
    'THREE': 'λf.λx.f (f (f x))',
    'FOUR': 'λf.λx.f (f (f (f x)))',
    'SIX': 'λf.λx.f (f (f (f (f (f x)))))',
    'SUCC': 'λn.λf.λx.f (n f x)',
    'PLUS': 'λm.λn.λf.λx.m f (n f x)',
    'ADD': 'λm.λn.λf.λx.m f (n f x)',
    'MULT': 'λm.λn.m (PLUS n) ZERO',
    'POW': 'λm.λn.n m',
    'ISZERO': 'λn.n (λz.FALSE) TRUE',
    'PAIR': 'λx.λy.λs.s x y',
    'FST': 'λp.p TRUE',
    'SND': 'λp.p FALSE',
    'SHIFT': 'λp.PAIR (SUCC (FST p)) (FST p)',
    'PRED': 'λn.SND (n SHIFT (PAIR ZERO ZERO))',
    'Ω': '(λx.x x) (λx.x x)',
    'SUB': 'λm.λn.n PRED m',
    'Y': 'λf.(λx.f (x x)) (λx.f (x x))',
    'Z': 'λf.(λx.f (λv.x x v)) (λx.f (λv.x x v))',
    'G': 'λr.λn.IF (ISZERO n) ONE (MULT n (r (PRED n)))',
    'W': 'λx.G (x x)',
    'FACT': 'Y G',
}
NAMES = set(DEFS_SRC)

TOK = re.compile(r"\s*(λ|\\|\.|\(|\)|⟦|⟧|Ω|[A-Za-z][A-Za-z0-9_']*)")


def tokenize(s):
    s = s.strip()
    i = 0
    out = []
    while i < len(s):
        m = TOK.match(s, i)
        if not m or m.end() == i:
            raise SyntaxError('bad char at %r in %r' % (s[i:], s))
        out.append(m.group(1))
        i = m.end()
    return out


def V(n): return ('var', n)
def L(p, b): return ('lam', p, b)
def A(f, a): return ('app', f, a)


def parse(s, keep_marks=False):
    toks = tokenize(s)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def eat(t=None):
        tok = peek()
        if t is not None and tok != t:
            raise SyntaxError('expected %s got %s in %s' % (t, tok, s))
        pos[0] += 1
        return tok

    def term():
        if peek() in ('λ', '\\'):
            eat()
            params = []
            while peek() != '.':
                params.append(eat())
            eat('.')
            body = term()
            for p in reversed(params):
                body = L(p, body)
            return body
        e = atom()
        while peek() is not None and peek() not in (')', '⟧'):
            if peek() in ('λ', '\\'):
                e = A(e, term())
                break
            e = A(e, atom())
        return e

    def atom():
        t = peek()
        if t == '(':
            eat()
            e = term()
            eat(')')
            return e
        if t == '⟦':
            eat()
            e = term()
            eat('⟧')
            return ('mark', e) if keep_marks else e
        if t is None or t in ('.', ')', '⟧'):
            raise SyntaxError('unexpected %s in %s' % (t, s))
        eat()
        return ('name', t) if t in NAMES else V(t)

    e = term()
    if peek() is not None:
        raise SyntaxError('trailing %s in %s' % (peek(), s))
    return e


DEFS = {k: parse(v) for k, v in DEFS_SRC.items()}


def expand(e):
    k = e[0]
    if k == 'name':
        return expand(DEFS[e[1]])
    if k == 'var':
        return e
    if k == 'lam':
        return L(e[1], expand(e[2]))
    if k == 'mark':
        return expand(e[1])
    return A(expand(e[1]), expand(e[2]))


def unmark(e):
    k = e[0]
    if k in ('var', 'name'):
        return e
    if k == 'mark':
        return unmark(e[1])
    if k == 'lam':
        return L(e[1], unmark(e[2]))
    return A(unmark(e[1]), unmark(e[2]))


def fv(e):
    k = e[0]
    if k == 'var':
        return {e[1]}
    if k == 'name':
        return set()
    if k == 'mark':
        return fv(e[1])
    if k == 'lam':
        return fv(e[2]) - {e[1]}
    return fv(e[1]) | fv(e[2])


def allvars(e):
    k = e[0]
    if k == 'var':
        return {e[1]}
    if k == 'name':
        return set()
    if k == 'mark':
        return allvars(e[1])
    if k == 'lam':
        return allvars(e[2]) | {e[1]}
    return allvars(e[1]) | allvars(e[2])


def fresh(base, avoid):
    n = base + "'"
    while n in avoid:
        n += "'"
    return n


def subst(e, x, a):
    """Capture-avoiding e[x := a] (renames with primes if it must)."""
    k = e[0]
    if k == 'var':
        return a if e[1] == x else e
    if k == 'name':
        return e
    if k == 'mark':
        return subst(e[1], x, a)
    if k == 'app':
        return A(subst(e[1], x, a), subst(e[2], x, a))
    p, b = e[1], e[2]
    if p == x:
        return e
    if p in fv(a) and x in fv(b):
        new = fresh(p, fv(a) | allvars(b))
        b, p = subst(b, p, V(new)), new
    return L(p, subst(b, x, a))


def debruijn(e, env=()):
    k = e[0]
    if k == 'var':
        return ('b', env.index(e[1])) if e[1] in env else ('f', e[1])
    if k == 'name':
        return ('n', e[1])
    if k == 'mark':
        return debruijn(e[1], env)
    if k == 'lam':
        return ('l', debruijn(e[2], (e[1],) + env))
    return ('a', debruijn(e[1], env), debruijn(e[2], env))


def aeq(x, y):
    return debruijn(x) == debruijn(y)


def reducts(e):
    out = []
    if e[0] == 'app':
        if e[1][0] == 'lam':
            out.append(subst(e[1][2], e[1][1], e[2]))
        out += [A(f, e[2]) for f in reducts(e[1])]
        out += [A(e[1], a) for a in reducts(e[2])]
    elif e[0] == 'lam':
        out += [L(e[1], b) for b in reducts(e[2])]
    return out


def normal_step(e):
    if e[0] == 'app' and e[1][0] == 'lam':
        return subst(e[1][2], e[1][1], e[2])
    if e[0] == 'app':
        f = normal_step(e[1])
        if f is not None:
            return A(f, e[2])
        a = normal_step(e[2])
        if a is not None:
            return A(e[1], a)
    if e[0] == 'lam':
        b = normal_step(e[2])
        if b is not None:
            return L(e[1], b)
    return None


def applicative_step(e):
    if e[0] == 'app':
        f = applicative_step(e[1])
        if f is not None:
            return A(f, e[2])
        a = applicative_step(e[2])
        if a is not None:
            return A(e[1], a)
        if e[1][0] == 'lam':
            return subst(e[1][2], e[1][1], e[2])
    if e[0] == 'lam':
        b = applicative_step(e[2])
        if b is not None:
            return L(e[1], b)
    return None


def normalize(e, step=normal_step, limit=5000):
    for i in range(limit):
        try:
            n = step(e)
        except RecursionError:
            return None, i
        if n is None:
            return e, i
        e = n
    return None, limit


def show(e, mark_path=None, _path=()):
    """Board notation: application left, body right, ⟦ ⟧ around the node at mark_path."""
    def wrap_if(s, cond, path):
        if mark_path is not None and path == mark_path:
            return '⟦' + s + '⟧'
        return '(' + s + ')' if cond else s

    def go(e, path, ctx):
        # ctx: 'top', 'fun' (left of an application), 'arg' (right of an application),
        # 'body' (body of a lambda)
        k = e[0]
        if k == 'var' or k == 'name':
            s = e[1]
            return '⟦' + s + '⟧' if mark_path == path else s
        if k == 'lam':
            s = 'λ%s.%s' % (e[1], go(e[2], path + (2,), 'body'))
            return wrap_if(s, ctx in ('fun', 'arg', 'argmid'), path)
        # app
        f = go(e[1], path + (1,), 'fun')
        a = go(e[2], path + (2,), 'arg')
        s = '%s %s' % (f, a)
        return wrap_if(s, ctx == 'arg', path)

    return go(e, (), 'top')


def subterm(e, path):
    for i in path:
        e = e[i]
    return e


def replace_at(e, path, new):
    if not path:
        return new
    i = path[0]
    lst = list(e)
    lst[i] = replace_at(e[i], path[1:], new)
    return tuple(lst)


# ---------------------------------------------------------------- checker


PREFIX = re.compile(r'^(    |=   |=α  |->β |->> )(\S.*)$')


def blocks(text):
    out = []
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith('```text'):
            start = i + 1
            j = start
            while j < len(lines) and not lines[j].strip().startswith('```'):
                j += 1
            out.append((start + 1, lines[start:j]))
            i = j + 1
        else:
            i += 1
    return out


def split_term_label(rest):
    parts = re.split(r'\s{3,}', rest.rstrip(), maxsplit=1)
    return parts[0], (parts[1] if len(parts) > 1 else '')


def find_marks(t, path=()):
    k = t[0]
    if k == 'mark':
        return [(path, t[1])] + find_marks(t[1], path + (1,))
    if k in ('var', 'name'):
        return []
    if k == 'lam':
        return find_marks(t[2], path + (2,))
    return find_marks(t[1], path + (1,)) + find_marks(t[2], path + (2,))


def replace_mark(t, new):
    k = t[0]
    if k == 'mark':
        return new
    if k in ('var', 'name'):
        return t
    if k == 'lam':
        return ('lam', t[1], replace_mark(t[2], new))
    return ('app', replace_mark(t[1], new), replace_mark(t[2], new))


def argtext(a):
    s = show(a)
    return s if a[0] in ('var', 'name') else '(' + s + ')'


def main(path):
    text = open(path, encoding='utf-8').read()
    results = []
    failures = []
    skipped = []
    proven = []   # (first, last) expanded pairs of fully checked blocks
    pending_lemmas = []
    for lineno, blk in blocks(text):
        rows = [l for l in blk if l.strip()]
        if any('WRONG' in r for r in rows) and any('->β' in r for r in rows):
            skipped.append(lineno)
            continue
        if not any(PREFIX.match(r) and PREFIX.match(r).group(1) in ('->β ', '->> ', '=α  ') for r in rows):
            continue
        if any('WRONG' in r for r in rows):
            skipped.append(lineno)
            continue
        parsed = []
        bad = False
        for r in rows:
            m = PREFIX.match(r)
            if not m:
                failures.append('line %d: not a derivation line: %r' % (lineno, r))
                bad = True
                break
            term_s, label = split_term_label(m.group(2))
            try:
                t = parse(term_s, keep_marks=True)
            except SyntaxError as e:
                failures.append('line %d: cannot parse %r (%s)' % (lineno, term_s, e))
                bad = True
                break
            parsed.append((m.group(1).strip() or 'start', t, label, r))
        if bad:
            continue
        nfail = len(failures)
        first = expand(parsed[0][1])
        steps_app = True
        lemma_uses = []
        for i in range(1, len(parsed)):
            rel, t, label, raw = parsed[i]
            prev_t = parsed[i - 1][1]
            pe, ce = expand(prev_t), expand(t)
            where = 'block at line %d, step %d (%s)' % (lineno, i, raw.strip()[:60])
            if rel in ('=', '=α'):
                if not aeq(pe, ce):
                    failures.append(where + ': not the same term')
                if find_marks(t) and i + 1 < len(parsed) and parsed[i + 1][0] == '=':
                    pass
                continue
            marks = find_marks(prev_t)
            if len(marks) != 1:
                failures.append(where + ': line above has %d redex markers, wants 1' % len(marks))
                continue
            mpath, msub = marks[0]
            if rel == '->β':
                if not (msub[0] == 'app' and unmark(msub[1])[0] == 'lam'):
                    failures.append(where + ': marked term is not a beta redex')
                    continue
                lam, arg = unmark(msub[1]), unmark(msub[2])
                contracted = subst(lam[2], lam[1], arg)
                want = expand(replace_mark(prev_t, contracted))
                if not aeq(want, ce):
                    failures.append(where + ': not the contraction of the marked redex')
                if not any(aeq(r, ce) for r in reducts(pe)):
                    failures.append(where + ': not one beta step')
                m = re.match(r"^(\S+) := (.*?)(, thrown away)?(;.*)?$", label)
                if not m:
                    failures.append(where + ': label is not "x := N": %r' % label)
                else:
                    if m.group(1) != lam[1]:
                        failures.append(where + ': label names %s, redex binds %s' % (m.group(1), lam[1]))
                    if m.group(2) != argtext(arg):
                        failures.append(where + ': label argument %r is not %r' % (m.group(2), argtext(arg)))
                    thrown = lam[1] not in fv(lam[2])
                    if bool(m.group(3)) != thrown:
                        failures.append(where + ': "thrown away" is %s but should be %s' % (bool(m.group(3)), thrown))
                a = applicative_step(pe)
                if a is None or not aeq(a, ce):
                    steps_app = False
            else:  # ->>
                rhs = None
                # the part of the current line that replaced the marked subterm
                # find it by comparing structure along the mark path
                node = t
                ok = True
                for k in mpath:
                    if node[0] == 'mark':
                        node = node[1]
                    try:
                        node = node[k]
                    except (IndexError, TypeError):
                        ok = False
                        break
                if not ok:
                    failures.append(where + ': cannot locate the replaced subterm')
                    continue
                rhs = node
                lhs = expand(msub)
                if not aeq(expand(replace_mark(prev_t, rhs)), ce):
                    failures.append(where + ': only the marked subterm may change')
                lemma_uses.append((lineno, where, lhs, expand(rhs)))
                steps_app = False
        if len(failures) > nfail:
            results.append((lineno, 'FAIL', rows[0].strip()))
            continue
        last = expand(parsed[-1][1])
        nf, n = normalize(first, limit=3000)
        if nf is not None and aeq(nf, last):
            status = 'NF'
            # Every line of a block that reaches the normal form is a proven lemma: each
            # line is beta-equal to the first, so (confluence) its normal form is the last.
            # A block may not cite itself: lemma uses are matched against OTHER blocks.
            for _, t_line, _, _ in parsed:
                proven.append((lineno, expand(t_line), last))
        elif nf is None:
            status = 'NO-NF (every step valid; the term has no normal form)'
        elif steps_app and normalize(first, step=applicative_step, limit=300)[0] is None:
            status = 'APPLICATIVE (every step is the applicative-order step; applicative order loops)'
        else:
            failures.append('block at line %d: last line is not the normal form %s' % (lineno, show(nf)))
            results.append((lineno, 'FAIL', rows[0].strip()))
            continue
        pending_lemmas += lemma_uses
        results.append((lineno, status, rows[0].strip()))
    for blk_line, where, lhs, rhs in pending_lemmas:
        if not any(src != blk_line and aeq(a, lhs) and aeq(b, rhs) for src, a, b in proven):
            failures.append(where + ': the ->> step is not proven in full elsewhere in the file')
    for lineno, status, head in results:
        print('%-6d %-10s %s' % (lineno, status.split(' ')[0], head[:70]))
    print('derivation blocks: %d   checked OK: %d   WRONG examples skipped: %d   failures: %d'
          % (len(results), sum(1 for r in results if r[1] != 'FAIL'), len(skipped), len(failures)))
    for f in failures:
        print('FAIL', f)
    return 1 if failures else 0


if __name__ == '__main__':
    status = 0
    for path in sys.argv[1:]:
        print('==', path)
        status |= main(path)
    sys.exit(status)

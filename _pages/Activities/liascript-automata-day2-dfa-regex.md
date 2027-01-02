<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2-dfa-regex.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Finite Automata, Day 2: DFA to Regular Expression

This deck goes with the in-class [Finite Automata, Day 2](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md) slides and the [subset construction practice](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2-practice.md).  Work through it after class, at your own pace: state elimination on a GNFA, the three worked examples, the quick exam checklist and the exercises.

### Step 1: Convert the DFA into a GNFA

A **Generalized NFA (GNFA)** allows transitions to be labeled with regular expressions instead of individual symbols, for example $q_0 \xrightarrow{a|b} q_1$.  Two parallel arrows between the same pair of states merge into one arrow labeled with their union: arrows on `a` and on `b` from $q_0$ to $q_1$ become one arrow labeled `a|b`.

Then add:

- a new start state $s$, connected to the original start state by $s \xrightarrow{\varepsilon} q_0$;
- a new accepting state $f$, with $q_i \xrightarrow{\varepsilon} f$ for every original accepting state $q_i$.

Now there is exactly one start state and exactly one accepting state, and neither has any arrows coming back into it (into $s$) or going out of it (out of $f$).  That is why we add them even when the DFA already looks tidy: if the original start state has a self-loop, eliminating everything else must not erase it.

### Step 2: Eliminate States

Suppose we want to eliminate state $k$.  Imagine

$$
i \xrightarrow{R_{ik}} k, \qquad k \xrightarrow{R_{kj}} j,
$$

and $k$ has a loop $k \xrightarrow{R_{kk}} k$.  There may also already be a direct transition $i \xrightarrow{R_{ij}} j$.  After eliminating $k$, replace the transition from $i$ to $j$ with

$$
\boxed{R'_{ij} = R_{ij} \mid R_{ik}\,(R_{kk})^*\,R_{kj}}
$$

This is the most important formula for DFA → regex conversion.  Apply it to **every** pair $(i, j)$ with an arrow into $k$ and an arrow out of $k$, including the case $i = j$, which creates or updates a self-loop on $i$.  A missing arrow is the empty language: if $R_{ik}$ or $R_{kj}$ is missing, there is no path through $k$, and if $R_{kk}$ is missing, $(R_{kk})^*$ is just $\varepsilon$.

**Why this works.**  There are two ways to get from $i$ to $j$.

- *Option 1: go directly.*  That is $R_{ij}$.
- *Option 2: travel through $k$.*  First enter $k$, which is $R_{ik}$.  Loop at $k$ zero or more times, which is $(R_{kk})^*$.  Then leave $k$, which is $R_{kj}$.  Together: $R_{ik}(R_{kk})^*R_{kj}$.

Therefore $R'_{ij} = R_{ij} \mid R_{ik}(R_{kk})^*R_{kj}$.

**Intuition.**  *Either go directly from $i$ to $j$, or go through the state being eliminated.*  Every time a state disappears, the arrows around it absorb everything it used to do.

### The Algorithm, Start to Finish

1. Add a new start state and a new accepting state, joined to the machine with ε-arrows.
2. Label transitions with regexes, and combine parallel edges using `|`.
3. Eliminate intermediate states one at a time with the formula above.
4. Continue until only the new start and final states remain.
5. The label on the single arrow from $s$ to $f$ is the final regular expression.

### Example 1: Zero or More `a`s, Then `b`

Suppose the DFA contains $q_0 \xrightarrow{a} q_0$ and $q_0 \xrightarrow{b} q_1$, where $q_1$ is accepting.  This recognizes strings of zero or more `a`s followed by a `b`.  Add a new start and final state:

![GNFA for zero or more a's followed by b. A new start state s has a dashed epsilon arrow to q0; q0 loops to itself on a and goes to q1 on b; q1 has a dashed epsilon arrow to the new accepting state f.](../../files/dotty/gnfa_a_star_b.svg)

Eliminate $q_0$.  The only arrow in is from $s$ and the only arrow out is to $q_1$, so we need one pair, $(s, q_1)$:

$$
R_{s q_0} = \varepsilon, \qquad R_{q_0 q_0} = a, \qquad R_{q_0 q_1} = b.
$$

There is no direct $s \to q_1$ arrow, so the new label from $s$ to $q_1$ is $\varepsilon\,(a)^*\,b$.  Since concatenating with $\varepsilon$ changes nothing, $\varepsilon a^* b = a^* b$.  Then eliminating $q_1$ (in from $s$ with $a^*b$, no loop, out to $f$ with $\varepsilon$) produces

$$
\boxed{a^* b}.
$$

### Example 2: An Even Number of `a`s

This DFA over $\{a, b\}$ accepts strings with an even number of `a`s.  State $E$ (even) is both the start and the only accepting state; $O$ is odd.  Each state loops on `b`, and `a` flips between them.

![GNFA for an even number of a's. A new start state s has a dashed epsilon arrow to E; E and O each loop to themselves on b; E goes to O on a and O goes back to E on a; E has a dashed epsilon arrow to the new accepting state f.](../../files/dotty/gnfa_even_as.svg)

Here the start state has a self-loop and is also accepting, which is exactly why Step 1 adds a fresh $s$ and $f$.

*Eliminate $O$.*  Arrows into $O$: from $E$ on `a`.  Arrows out of $O$: to $E$ on `a`.  The loop is $R_{OO} = b$.  The only pair is $(E, E)$, a self-loop:

$$
R'_{EE} = R_{EE} \mid R_{EO}(R_{OO})^* R_{OE} = b \mid a\,b^*\,a.
$$

Read it: from even, either read a `b` and stay even, or read an `a`, any number of `b`s, and another `a`, which also returns to even.

*Eliminate $E$.*  In from $s$ on $\varepsilon$, loop $b \mid ab^*a$, out to $f$ on $\varepsilon$:

$$
R'_{sf} = \varepsilon\,(b \mid ab^*a)^*\,\varepsilon = \boxed{(b \mid ab^*a)^*}.
$$

### Example 3: The "Ends in `ba`" DFA, and Why Order Matters

Now take the three-state DFA that Model 4's subset construction produced: $A$ (start), $B$, and $C$ (accepting), with $A \xrightarrow{b} B$, $A \xrightarrow{a} A$, $B \xrightarrow{b} B$, $B \xrightarrow{a} C$, $C \xrightarrow{b} B$, $C \xrightarrow{a} A$.  Add $s \xrightarrow{\varepsilon} A$ and $C \xrightarrow{\varepsilon} f$, then eliminate in the order $A$, $B$, $C$.

*Eliminate $A$* (loop `a`; in from $s$ on ε and from $C$ on `a`; out to $B$ on `b`):

- $(s, B)$: no direct arrow, so $R'_{sB} = \varepsilon\, a^*\, b = a^*b$.
- $(C, B)$: the direct arrow is `b`, so $R'_{CB} = b \mid a\,a^*\,b$.

*Eliminate $B$* (loop `b`; in from $s$ on $a^*b$ and from $C$ on $b \mid aa^*b$; out to $C$ on `a`):

- $(s, C)$: $R'_{sC} = a^*b\; b^*\; a$.
- $(C, C)$: a new self-loop, $R'_{CC} = (b \mid aa^*b)\, b^*\, a$.

*Eliminate $C$* (loop $(b \mid aa^*b)b^*a$; in from $s$; out to $f$ on ε):

$$
R'_{sf} = \boxed{a^*bb^*a\,\big((b \mid aa^*b)b^*a\big)^*}
$$

That is correct but nothing like the $(a|b)^*ba$ you would write by hand.  Both describe "ends in `ba`": the first part reaches the first `ba`, and each trip around the star leaves $C$ and comes back to it by reading some more input that again ends in `ba`.  Eliminating in a different order gives a different-looking, equally correct expression.  **The language is fixed; the shape of the regex depends on the elimination order.**  Two regexes are equivalent when they denote the same language, and proving it can take real work, which is one reason we test against the machine below rather than trusting our eyes.

What is the label from $i$ to $j$ after eliminating $k$, if $R_{ij} = c$, $R_{ik} = b$, $R_{kk} = a$, and $R_{kj} = b$?

[( )] `c|ba|b`
[( )] `(c|b)a*b`
[(X)] `c|ba*b`
[( )] `cba*b`
***********************************************************************

Apply $R'_{ij} = R_{ij} \mid R_{ik}(R_{kk})^*R_{kj}$: the direct route `c`, or enter `b`, loop `a*`, leave `b`.  The answer `(c|b)a*b` wrongly lets the direct route pick up the loop.

***********************************************************************

Why does Step 1 add a brand-new start state $s$ even when the DFA already has exactly one start state?

[( )] Regular expressions cannot begin with a state's own symbol
[(X)] So the start state has no incoming arrows; otherwise a loop on the original start state (like `a` in Example 2) could be lost when that state is eliminated
[( )] Because DFAs may have several start states
[( )] It is optional decoration and never changes the answer
***********************************************************************

With a fresh $s$ that nothing points back into, the original start state is eliminated like any other, and its self-loop is folded into the arrows around it by $(R_{kk})^*$.  The same reasoning gives the single fresh accepting state $f$.

***********************************************************************

> **Check it yourself.**  [FSM2Regex](https://ivanzuzak.info/noam/webapps/fsm2regex/) converts an automaton to a regular expression and back.  Enter Example 2 or Example 3, compare its regex with yours, and notice that it may look different and still be equivalent.

### The Construction as Code

The cell runs state elimination on all three examples, prints each new arrow as it is created, and then checks the final regex against the DFA on every string over `{a, b}` up to length 8 with Python's `re.fullmatch`.

<!-- run: id=cs374-liascript-automata-day2-10 viz=env -->
```python
import re
import traceback
from itertools import product

# DFA -> regular expression by state elimination on a GNFA.
# Edge labels are regex strings; None means "no edge" (the empty language).
EPS = ""   # the empty string, epsilon

def union(r, s):
    """R | S, treating None as the empty language."""
    if r is None: return s
    if s is None: return r
    if r == s: return r
    return f"{r}|{s}"

def top_level_union(r):
    """True when r has a | that is not inside parentheses, like a|bb*a."""
    depth = 0
    for ch in r:
        depth += (ch == "(") - (ch == ")")
        if ch == "|" and depth == 0:
            return True
    return False

def group(r):
    """Parenthesize r unless it is already a single symbol or epsilon."""
    return r if len(r) <= 1 else f"({r})"

def concat(*parts):
    """R S T ..., where None anywhere kills the path and epsilon disappears."""
    if any(p is None for p in parts):
        return None
    out = ""
    for p in parts:
        out += group(p) if top_level_union(p) else p
    return out

def star(r):
    """(R)*; a missing self-loop contributes epsilon, since (empty)* = epsilon."""
    return EPS if r is None or r == EPS else group(r) + "*"

def dfa_to_regex(states, delta, start, accept, order):
    # Step 1: build the GNFA. New start s, new final f, parallel edges merged with |.
    R = {}
    def edge(i, j): return R.get((i, j))
    for (q, x), r in delta.items():
        R[(q, r)] = union(edge(q, r), x)
    R[("s", start)] = EPS
    for q in accept:
        R[(q, "f")] = union(edge(q, "f"), EPS)

    # Step 2: eliminate states one at a time with R'_ij = R_ij | R_ik (R_kk)* R_kj.
    alive = set(states) | {"s", "f"}
    for k in order:
        alive.discard(k)
        loop = star(edge(k, k))
        for i in alive:
            for j in alive:
                through = concat(edge(i, k), loop, edge(k, j))
                if through is not None:
                    R[(i, j)] = union(edge(i, j), through)
                    print(f"  eliminate {k}: {i}->{j} becomes {R[(i, j)] or 'ε'}")
        R = {(i, j): r for (i, j), r in R.items() if i in alive and j in alive}
    return edge("s", "f")

def run_dfa(delta, start, accept, s):
    q = start
    for ch in s:
        q = delta.get((q, ch))
        if q is None:
            return False
    return q in accept

EXAMPLES = {
    "a*b": dict(states=["q0", "q1"],
                delta={("q0", "a"): "q0", ("q0", "b"): "q1"},
                start="q0", accept={"q1"}, order=["q0", "q1"]),
    "even number of a's": dict(states=["E", "O"],
                delta={("E", "a"): "O", ("E", "b"): "E",
                       ("O", "a"): "E", ("O", "b"): "O"},
                start="E", accept={"E"}, order=["O", "E"]),
    "ends in ba": dict(states=["A", "B", "C"],
                delta={("A", "b"): "B", ("A", "a"): "A",
                       ("B", "b"): "B", ("B", "a"): "C",
                       ("C", "b"): "B", ("C", "a"): "A"},
                start="A", accept={"C"}, order=["A", "B", "C"]),
}

try:
    tests = ["".join(p) for n in range(9) for p in product("ab", repeat=n)]
    for name, m in EXAMPLES.items():
        print(f"=== {name} (eliminate in order {m['order']}) ===")
        regex = dfa_to_regex(m["states"], m["delta"], m["start"], m["accept"], m["order"])
        agree = all(bool(re.fullmatch(regex, s)) == run_dfa(m["delta"], m["start"], m["accept"], s)
                    for s in tests)
        print(f"  regex: {regex}")
        print(f"  agrees with the DFA on all {len(tests)} strings up to length 8: {agree}\n")
except Exception as e:
    print(f"[automata:state_elimination] {e}")
    traceback.print_exc()
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-10) <!-- code-viz link -->

You should see each elimination step, matching the hand derivations above:

```text
=== a*b (eliminate in order ['q0', 'q1']) ===
  eliminate q0: s->q1 becomes a*b
  eliminate q1: s->f becomes a*b
  regex: a*b
  agrees with the DFA on all 511 strings up to length 8: True

=== even number of a's (eliminate in order ['O', 'E']) ===
  eliminate O: E->E becomes b|ab*a
  eliminate E: s->f becomes (b|ab*a)*
  regex: (b|ab*a)*
  agrees with the DFA on all 511 strings up to length 8: True

=== ends in ba (eliminate in order ['A', 'B', 'C']) ===
  eliminate A: s->B becomes a*b
  eliminate A: C->B becomes b|aa*b
  eliminate B: s->C becomes a*bb*a
  eliminate B: C->C becomes (b|aa*b)b*a
  eliminate C: s->f becomes a*bb*a((b|aa*b)b*a)*
  regex: a*bb*a((b|aa*b)b*a)*
  agrees with the DFA on all 511 strings up to length 8: True
```

### Reading the Code

- `R` maps a pair of states to a regex string, and a missing key is the empty language.  That is the GNFA: one label per ordered pair, with parallel arrows merged by `union` as the table is built.
- The inner loop is the boxed formula, `union(edge(i, j), concat(edge(i, k), star(edge(k, k)), edge(k, j)))`, applied to every surviving pair, including $i = j$.
- `star(None)` returns ε because a state with no self-loop can be visited "zero or more times around a loop" only zero times; `concat` returns `None` when any piece is missing, because there is then no path through $k$.
- Change `order` in any example and rerun.  The regex changes shape, and the agreement check stays `True`.

### Critical Thinking Questions

14.  In Example 3, rerun the cell with the order `["C", "B", "A"]`.  Is the regex shorter or longer?  Does the agreement check still pass?  What does that tell you about whether "the" regex for a DFA is unique?
15.  When eliminating $k$, why is the loop contribution $(R_{kk})^*$ and not $(R_{kk})^+$?  Give a string from Example 2 that would be lost with $+$.
16.  Each conversion in the chain removes one kind of structure.  For DFA → regex, what is removed, and where does that information go?

---

### Quick Exam Checklist

Use these as a procedure when working a conversion by hand.

**ε-NFA → NFA**

1. Compute the epsilon closure for every state.
2. For every state and symbol: follow epsilon transitions, consume the symbol, then follow epsilon transitions again.
3. Add the resulting transitions.
4. Update accepting states: $q$ accepts if $E(q)$ contains an accepting state.
5. Remove all ε-transitions.

**NFA → DFA**

1. Start with $\{q_0\}$, or $E(q_0)$ for an ε-NFA.
2. For every state-set and input symbol, compute all possible destinations (and close them, for an ε-NFA).
3. Combine those destinations into a set.
4. Make every new set a DFA state.
5. Continue until no new sets appear.
6. A set is accepting if it contains an accepting NFA state.

**DFA → regex**

1. Add a new start state.
2. Add a new accepting state.
3. Label transitions with regexes.
4. Combine parallel edges using `|`.
5. Eliminate intermediate states one at a time.
6. When eliminating $k$, use $R'_{ij} = R_{ij} \mid R_{ik}(R_{kk})^*R_{kj}$ for every pair $(i, j)$ through $k$.
7. Continue until only the new start and final states remain.
8. The label between them is the final regular expression.

---

## 4.  Exercises

1.  *Design portfolio.*  Draw DFAs for three languages: strings over $\{0,1\}$ that are divisible by 3 when read as binary (three states; label them with remainders); strings not containing `bb`; and strings whose length is even.  Encode one in the dictionary format and test it.
2.  *NFA to DFA by hand.*  Apply the subset construction to the ends-in-`ba` NFA.  Draw the resulting DFA and confirm that it matches your Day 1 design (possibly with renamed states).
3.  *Three notations, one language.*  For "identifiers" (a letter, then letters or digits), produce all three artifacts: the regex, an NFA sketch, and a DFA in dictionary form with passing tests.  Keep this trio; it is the worked example at the center of your lexer.
4.  *Equivalence argument.*  In a paragraph, explain to a skeptical friend why adding nondeterminism (which looks like a superpower) adds no recognizing power, while adding a stack (the pushdown automaton) does.
5.  *Thompson's construction.*  Implement a mini Thompson's construction that builds an NFA from a regex with only `|`, `*`, and concatenation.  Test it on `(a|b)*abb` (the classic example) and verify that the NFA accepts the same strings as Python's `re.match(r"(a|b)*abb", s)`.
6.  *DFA to regex, two ways.*  The DFA over $\{a, b\}$ with states $P$ (start, accepting) and $Q$, where $P \xrightarrow{a} Q$, $P \xrightarrow{b} P$, $Q \xrightarrow{a} Q$, $Q \xrightarrow{b} P$, accepts the empty string and every string ending in `b`.  Convert it to a regex by state elimination, first eliminating $Q$ then $P$, and again eliminating $P$ then $Q$.  Show each new arrow.  Check both answers against the Model 4b code cell, then explain in a sentence why they look different.

---

<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Finite Automata, Day 2: Nondeterminism and Equivalence

Day 1 built deterministic machines and traced them by hand.  Today the machine is allowed to guess.  We then show that guessing adds no power: the subset construction turns any nondeterministic machine into a deterministic one.  Finally we close the loop, turning a deterministic machine back into a regular expression, so that the whole chain ε-NFA → NFA → DFA → regex preserves the language at every step.  This theorem is the reason your lexer can use regular expressions and still run in linear time.

> This is the second of two sessions on this topic.  If you have not done Day 1, start there: [Finite Automata](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata.md).

# Part II, continued: Nondeterminism and Equivalence (Day 2)

## 3.  NFAs: Generous Machines

A **nondeterministic finite automaton (NFA)** relaxes the rules: a state may have several arrows for one symbol, or none, and it may have an ε-transition that reads no input.  In symbols, $\delta: Q \times (\Sigma \cup \{\varepsilon\}) \rightarrow \mathcal{P}(Q)$, so one transition returns a *set* of states.  An NFA accepts a string if any sequence of choices ends in an accepting state.

NFAs are easier to design than DFAs: the "ends in `ab`" NFA is three states and a self-loop.  Regular expressions compile into NFAs by the same recipe (concatenation chains, `|` forks, `*` loops), which is Thompson's construction.

NFAs are no more powerful than DFAs.  The subset construction converts any NFA into a DFA.  Each DFA state is a set of NFA states, and that set records everywhere the NFA could be.  Two machines (or a machine and a regex) are equivalent when they accept exactly the same strings.  The construction gives a chain of equivalences:

$$
\text{regex} \equiv \text{NFA} \equiv \text{DFA}
$$

Models 4 and 4b make each arrow of that equivalence concrete, as a chain of conversions: $\varepsilon\text{-NFA} \rightarrow \text{NFA} \rightarrow \text{DFA} \rightarrow \text{regex}$.

The price of determinism is a worst-case exponential number of states ($2^{|Q|}$ subsets).

An NFA has 4 states.  The subset-construction DFA recognizing the same language has at most:

[( )] 4 states
[( )] 8 states
[(X)] 16 states, one per subset of the NFA's states
[( )] Unboundedly many states

The NFA "ends in ab" has 3 states: start/loop (q0), saw-a (q1), saw-ab (q2).  The nondeterminism is at q0 on input 'a': the machine can stay in q0 (still looping) OR move to q1 (guessing that the ending starts here).  This nondeterminism means:

[( )] The machine will fail on inputs where multiple paths exist
[( )] The machine requires exponential time to simulate
[(X)] The machine accepts if ANY choice of path leads to an accepting state
[( )] The machine requires the programmer to specify which path to take

---

## Model 3: NFA Simulation

Simulating an NFA tracks the *set* of states it could be in.  Each symbol advances every state and unions the results; that is the subset construction run lazily, one character at a time, at $O(k)$ work per symbol.

<!-- run: id=cs374-liascript-automata-day2-1 viz=env -->
```python
# NFA simulation by tracking the SET of possible states: the subset
# construction performed lazily, one input symbol at a time.

ENDS_IN_AB_NFA = {
    "start": frozenset({"q0"}),
    "accept": frozenset({"q2"}),
    "delta": {                       # sets of successor states
        ("q0", "a"): frozenset({"q0", "q1"}),  # loop OR guess ending starts
        ("q0", "b"): frozenset({"q0"}),
        ("q1", "b"): frozenset({"q2"}),
        # no transition from q2: it's a dead end (accepting, but no moves)
    },
}

def run_nfa(machine, s, trace=False):
    current = set(machine["start"])
    if trace: print("  start: " + "{" + ", ".join(sorted(current)) + "}")
    for ch in s:
        nxt = set()
        for state in current:
            nxt |= machine["delta"].get((state, ch), frozenset())
        current = nxt
        if trace: print(f"  '{ch}' -> " + "{" + ", ".join(sorted(current)) + "}")
        if not current:
            if trace: print(f"  DEAD STATE (all paths exhausted)")
            return False
    accepted = bool(current & machine["accept"])
    if trace: print(f"  -> {'ACCEPT' if accepted else 'REJECT'}")
    return accepted

print("=== NFA: ends-in-ab ===")
for s in ["ab", "aab", "abab", "ba", "a", "b", "aabb", ""]:
    print(f"  {s!r:7} -> {run_nfa(ENDS_IN_AB_NFA, s)}")

print("\n=== Trace of 'aab' ===")
run_nfa(ENDS_IN_AB_NFA, "aab", trace=True)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-1) <!-- code-viz link -->

> **Watch out!**  An NFA does not "guess" which path to take; that phrasing makes it sound like luck is involved.  The machine *explores all paths at once*, and it accepts if *any* of them reaches an accepting state.  The simulation above makes this concrete: `current` is always a set, never a single lucky choice.

### Try It Yourself

Build an NFA of your own and watch the state set grow and shrink.

<!-- run: id=cs374-liascript-automata-day2-3 viz=env -->
```python
def run_nfa(machine, s, trace=False):
    current = set(machine["start"])
    if trace:
        print("    start: " + "{" + ", ".join(sorted(current)) + "}")
    for ch in s:
        nxt = set()
        for st in current:
            nxt |= set(machine["delta"].get((st, ch), ()))
        current = nxt
        if trace:
            shown = ", ".join(sorted(current)) if current else "(dead)"
            print(f"    after {ch!r}: " + "{" + shown + "}")
        if not current:
            break
    return bool(current & set(machine["accept"]))

# Accepts strings over {a, b} that CONTAIN "aba" anywhere.
CONTAINS_ABA = {
    "start":  frozenset({"q0"}),
    "accept": frozenset({"q3"}),
    "delta": {
        ("q0", "a"): frozenset({"q0", "q1"}),   # stay, or guess "aba" starts here
        ("q0", "b"): frozenset({"q0"}),
        ("q1", "b"): frozenset({"q2"}),
        ("q2", "a"): frozenset({"q3"}),
        ("q3", "a"): frozenset({"q3"}),         # once accepted, stay accepted
        ("q3", "b"): frozenset({"q3"}),
    },
}

print("=== contains 'aba' ===")
for s in ["aba", "bbabab", "abba", "aab", ""]:
    print(f"  {s!r:9} -> {run_nfa(CONTAINS_ABA, s)}")

print("\n=== watch the state set on 'bbaba' ===")
run_nfa(CONTAINS_ABA, "bbaba", trace=True)

# TODO 1: in the trace, find the step where the set holds TWO states. What
#         are the machine's two hypotheses at that moment, in English?

# TODO 2: build an NFA for strings that END in "ab" OR END in "ba".
#         Hint: one start state with two guesses. Test it on
#         "ab", "ba", "aab", "abb", "b", "".

# TODO 3: how many states did your NFA need? Now sketch the DFA for the
#         same language and count ITS states. Which was easier to design?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-3) <!-- code-viz link -->

Expected output: `aba` and `bbabab` accepted; `abba`, `aab` and the empty string rejected.  In the trace, `{q0, q1}` is the machine believing two things at once: "this `a` begins an `aba`" and "it does not".

### Critical Thinking Questions

8.  Trace `aab` by hand, writing the *set* of states after each symbol.  Where does the machine "hedge its bets," and which bet pays off?
9.  Compare the NFA's three states with the DFA for the same language.  Which was easier to design, and which is cheaper to run per input symbol?
10.  The simulation tracks sets, so it runs the subset construction on the fly.  For an NFA with $k$ states, bound the work per input character ($O(k)$ per symbol).  Why do we still call this fast?

---

### Reading an NFA's Transitions

The NFA Simulator lab stores an NFA's moves differently from a DFA's, because a DFA row gives one next state per symbol and an NFA can have several arrows with the same label.  Here is one entry from the "ends in `ab`" NFA:

```json
"q0,a": ["q0", "q1"]
```

Read it as "from state `q0`, reading `a`, the machine can go to `q0` or to `q1`."  The key holds the state and the symbol in one string, separated by a comma.  The value lists every arrow with that label:

```text
          a
    q0 ------> q0     stay here and keep looking
    q0 ------> q1     guess that this a starts the final ab
          a
```

The list is the nondeterminism: one state and one symbol, with two arrows.  A pair with no arrow has no key at all, so there is no `"q1,a"`, and reading with `delta.get(key, [])` turns a missing key into "no arrows" rather than a `KeyError`.  An ε-arrow uses the same kind of key, with `eps` as the symbol, as in `"q1,eps"`.

<!-- run: id=cs374-liascript-automata-day2-4 viz=env -->
```python
delta = {"q0,a": ["q0", "q1"], "q0,b": ["q0"], "q1,b": ["q2"]}

# Read every arrow.  split cuts "q0,a" into "q0" and "a".
for key, targets in delta.items():
    state, symbol = key.split(",")
    print(f"{state} on {symbol} goes to {targets}")

# Ask about one pair.  A missing key means "no arrows."
print(delta.get("q0,a", []))
print(delta.get("q1,a", []))

# A program builds the key from whatever the state and symbol are.
state = "q1"
symbol = "b"
print(delta.get(f"{state},{symbol}", []))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-4) <!-- code-viz link -->

No line of the output mentions `q2`, because no arrow leaves it.

### Python's `set` and `frozenset`

A Python `set` matches the theory's set of states: each item once, no order, so print `sorted(active)` for stable output.  Start one with `set()` (not `{}`, which is a dictionary); `update` adds a list of arrow targets, `add` adds one item.

A `frozenset` cannot change, so unlike a regular set it can sit inside another set.  The subset construction needs that to ask "have I seen this set of states before?"

<!-- run: id=cs374-liascript-automata-day2-5 viz=env -->
```python
active = {"q0", "q1"}
print("q0" in active, len({"q2", "q2"}), {"q1", "q0"} == {"q0", "q1"})
print(sorted({"q1", "q0"}), type({}).__name__)

moved = set()
moved.update(["q0"])
moved.update(["q0", "q2"])
moved.update([])
print(sorted(moved))

closed = frozenset({"q0", "q1"})
print("q0" in closed, closed == {"q1", "q0"})

seen = set()
try:
    seen.add({"q0", "q1"})
except TypeError as e:
    print("TypeError:", e)
seen.add(frozenset({"q0", "q1"}))
print(frozenset({"q1", "q0"}) in seen)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-5) <!-- code-viz link -->

### One Step of an NFA, Worked: Move, Then Close

You do not have to guess which choice is right.  Follow every choice at once, and keep track of the set of states the NFA could be in right now.  We call that set the *active set*.  If the active set is $S$ and the next symbol is $a$, the next active set is

$$
\text{next}(S, a) \;=\; E\Big(\bigcup_{q \in S} \delta(q, a)\Big).
$$

The rule has two parts.  First move, by taking a union: for every state in $S$, look up where it goes on $a$, and collect all of the results.  Then close: take the ε-closure of that union, because after reading $a$ the machine may also slide along free moves.  The first active set is $E(\{\text{start}\})$, not $\{\text{start}\}$.  If the union is empty, the NFA is stuck and rejects.

*Example 1, with no ε-moves: "ends in `ab`."*

![NFA for strings that end in ab. States q0, q1, and q2; q0 is the start state and q2 is the only accepting state. q0 loops to itself on a or b, q0 goes to q1 on a, and q1 goes to q2 on b.](../../files/dotty/example_nfa_ends_in_ab.svg)

| Step | Union of the moves | Active set |
|---|---|---|
| start | (nothing read yet) | {q0} |
| read `a` | q0 → {q0, q1} | {q0, q1} |
| read `a` | q0 → {q0, q1} ∪ q1 → ∅ | {q0, q1} |
| read `b` | q0 → {q0} ∪ q1 → {q2} | {q0, q2} |
| end | {q0, q2} contains the accepting state q2 | accept |

In the last step, each state in the set contributes its own targets, and the union collects them.

*Example 2, with an ε-move: `ab?`.*  This NFA accepts an `a`, optionally followed by a `b`.  The ε-arrow from `q1` to `q2` makes the `b` optional.

![Epsilon-NFA for a followed by an optional b. States q0, q1, and q2; q0 is the start state and q2 is the only accepting state. q0 goes to q1 on a, q1 goes to q2 on b, and q1 also goes to q2 on an epsilon move, drawn dashed.](../../files/dotty/example_epsnfa_ab_optional.svg)

| Step | Move | Close | Active set |
|---|---|---|---|
| start | (nothing read yet) | E({q0}) = {q0} | {q0} |
| read `a` | q0 → {q1} | E({q1}) = {q1, q2} | {q1, q2} |
| end | | {q1, q2} contains q2 | accept |

Skip the closure after the move and the active set is `{q1}`, so `a` is wrongly rejected.

### The ε-Closure, in One Sentence

The **ε-closure** of a set of states $S$, written $E(S)$, is $S$ together with every state you can reach from $S$ by following ε-arrows alone, zero or more of them.

Here is a five-state NFA over $\{a, b\}$ that accepts strings ending in `bb`.  The ε-arrows are the free moves, and `q4` is the only accepting state.

```text
q0 ──ε──▶ q1
q1 ──a──▶ q1        (loop)
q1 ──b──▶ q1        (loop)
q1 ──b──▶ q2
q2 ──ε──▶ q3
q3 ──b──▶ q4        (q4 accepts)
```

Because zero moves count, $E(\{q4\}) = \{q4\}$, and $E(\{q0\}) = \{q0, q1\}$.

> **Discuss.**  Before the machine reads anything, which states can it be in?  Follow the ε-arrows out of `q0` and say why `q1` is in the set and `q2` is not.

### A Closure by Hand: the Worklist

To close a set, follow its ε-arrows until nothing new appears.  Keep a *worklist* of the states whose ε-arrows you have not followed yet, and a set of the states you have already collected.  A state already in the set is not added again, so a cycle ends.

Close $E(\{q0, q2\})$ on the machine above.

| Worklist | Take | New ε-targets | Closure so far |
|---|---|---|---|
| [q0, q2] | q0 | q1 | {q0, q1, q2} |
| [q2, q1] | q2 | q3 | {q0, q1, q2, q3} |
| [q1, q3] | q1 | none | {q0, q1, q2, q3} |
| [q3] | q3 | none | {q0, q1, q2, q3} |
| [] | | | done: $E(\{q0, q2\}) = \{q0, q1, q2, q3\}$ |

> **Do this.**  Close $E(\{q1, q2\})$.  It is one step shorter than the example; say which ε-arrow you followed.

### A Full Trace: Move, Then Close

Trace `abb` through the same machine.  Each row reads one symbol: the *move set* is the union of the arrows on that symbol, the *closure* is $E$ of the move set, and the *state set* is the active set after closing.

| Step | Symbol | Move set | Closure | State set |
|---|---|---|---|---|
| start | (none) | (none) | $E(\{q0\}) = \{q0, q1\}$ | {q0, q1} |
| 1 | `a` | {q1} | $E(\{q1\}) = \{q1\}$ | {q1} |
| 2 | `b` | {q1, q2} | $E(\{q1, q2\}) = \{q1, q2, q3\}$ | {q1, q2, q3} |
| 3 | `b` | {q1, q2, q4} | $E(\{q1, q2, q4\}) = \{q1, q2, q3, q4\}$ | {q1, q2, q3, q4} |
| end | | | {q1, q2, q3, q4} contains `q4` | accept |

The state set is always the closure of the move set: the machine may slide along ε-arrows at any time, so the active set absorbs them.

> **Do this.**  Find the row where `q4` first appears.  Did the move or the closure put it there, and along which arrow?  Then name one state that a closure added.

### Check the Closure with Code

This program closes a set in *rounds*: add every ε-target of every state in the set, and stop when a round adds nothing.  The ε-arrows are the two from the machine above.

```python
EPS = {"q0": {"q1"}, "q2": {"q3"}}

def one_round(states):
    """The set, plus everything one ε-arrow away from it."""
    return states | {target for state in states for target in EPS.get(state, set())}

current = {"q0", "q2"}
while one_round(current) != current:
    current = one_round(current)
    print("after a round:", sorted(current))

assert current == {"q0", "q1", "q2", "q3"}
print("matches the hand table")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)

> **You should see.**  `after a round: ['q0', 'q1', 'q2', 'q3']` and `matches the hand table`.

> **Do this.**  Start from `{"q1", "q2"}`, change the `assert` to your hand answer from the worklist slide, and run it again.

> **Discuss.**  Each round looks at every state again, even ones it has already followed.  How does the worklist avoid that?  In the lab you write the worklist version, `eps_closure`.

### Your Turn: Trace `bab`

Trace `bab` through the same machine.  Fill the table; the move set is the union of the arrows on that symbol, and the state set is its closure.

| Step | Symbol | Move set | Closure | State set |
|---|---|---|---|---|
| start | (none) | | | |
| 1 | `b` | | | |
| 2 | `a` | | | |
| 3 | `b` | | | |
| end | | | | |

> **Do this.**  Fill the table, then say which row first reaches `q4`, or say that none does.

***********************************************************************

| Step | Symbol | Move set | Closure | State set |
|---|---|---|---|---|
| start | (none) | (none) | $E(\{q0\}) = \{q0, q1\}$ | {q0, q1} |
| 1 | `b` | {q1, q2} | $E(\{q1, q2\}) = \{q1, q2, q3\}$ | {q1, q2, q3} |
| 2 | `a` | {q1} | $E(\{q1\}) = \{q1\}$ | {q1} |
| 3 | `b` | {q1, q2} | $E(\{q1, q2\}) = \{q1, q2, q3\}$ | {q1, q2, q3} |
| end | | | no `q4` in the set | reject |

The machine never reaches `q4`: after the second `b` it is back in `{q1, q2, q3}`, and `q4` needs a `b` from `q3`.

***********************************************************************

## The Conversion Chain: ε-NFA → NFA → DFA → Regular Expression

Model 4 and Model 4b walk through a chain of conversions.  It fits together like this:

$$
\varepsilon\text{-NFA} \rightarrow \text{NFA} \rightarrow \text{DFA} \rightarrow \text{Regular Expression}
$$

**Each step preserves the language recognized by the automaton.**  Nothing is gained or lost along the way; only the *form* changes.  Thompson's construction closes the loop in the other direction (regex → ε-NFA), so all four notations describe exactly the same class of languages.

The useful question to carry through every conversion is *what structure does this step remove?*  Each one removes a different kind:

| Conversion | What it removes | How it accounts for what was removed |
|---|---|---|
| ε-NFA → NFA | **free transitions** (moves that read no input) | follow them before and after every real symbol: $E(q) \rightarrow a \rightarrow E(\cdot)$ |
| NFA → DFA | **multiple possible current states** | the DFA stores all possible NFA states at once, as one set such as $\{q_1, q_3, q_7\}$ |
| DFA → regex | **explicit automaton states** | paths through the machine are written algebraically, using union, concatenation, and star |

---

## Model 4: Subset Construction, NFA -> DFA

The subset construction makes each DFA state a *frozenset* of NFA states: everywhere the NFA could be after reading this much input.  It is a reachability search over those sets, and Model 3's simulation was already doing it on every string.  NFAs and DFAs recognize exactly the same class of languages; this construction is the proof.

We run it by hand first, on the NFA that Thompson's construction builds for `(a|b)*abb`, and then read the same steps as code.

## Code Cell: ε-Removal

The cell computes every row, then checks that the new NFA agrees with the original on every string over `{a, b}` up to length 6.

<!-- run: id=cs374-liascript-automata-day2-6 viz=env -->
```python
import traceback

# Thompson NFA for (a|b)*abb, states 0-10, from the worked example above.
STATES = range(11)
EPS  = {0: {1, 7}, 1: {2, 4}, 3: {6}, 5: {6}, 6: {1, 7}}
MOVE = {(2, "a"): {3}, (4, "b"): {5}, (7, "a"): {8}, (8, "b"): {9}, (9, "b"): {10}}
START, ACCEPT = 0, {10}

def closure(S):
    """Every state reachable from S by epsilon moves alone, including S itself."""
    stack, out = list(S), set(S)
    while stack:
        q = stack.pop()
        for r in EPS.get(q, ()):
            if r not in out:
                out.add(r)
                stack.append(r)
    return out

def move(S, x):
    """Every state reachable from S by exactly one x."""
    return {r for q in S for r in MOVE.get((q, x), ())}

try:
    # Remove the epsilon moves: one new row per state, no epsilon column.
    #   delta'(q, x) = closure(move(closure({q}), x))
    #   q accepts in the new NFA when closure({q}) contains an accepting state.
    new_delta, new_accept = {}, set()
    for q in STATES:
        cq = closure({q})
        for x in "ab":
            new_delta[(q, x)] = closure(move(cq, x))
        if cq & ACCEPT:
            new_accept.add(q)
        print(f"{q:>2}  closure={sorted(cq)!s:<20} a: {sorted(new_delta[(q, 'a')])!s:<24} b: {sorted(new_delta[(q, 'b')])}")
    print("accepting:", sorted(new_accept))

    # Check: the epsilon-free NFA accepts exactly the strings the original does.
    def run_eps_nfa(s):
        cur = closure({START})
        for ch in s:
            cur = closure(move(cur, ch))
        return bool(cur & ACCEPT)

    def run_new_nfa(s):
        cur = {START}
        for ch in s:
            cur = {r for q in cur for r in new_delta[(q, ch)]}
        return bool(cur & new_accept)

    from itertools import product
    tests = ["".join(p) for n in range(7) for p in product("ab", repeat=n)]
    agree = all(run_eps_nfa(s) == run_new_nfa(s) for s in tests)
    print(f"same answer on all {len(tests)} strings up to length 6: {agree}")
except Exception as e:
    print(f"[automata:eps_removal] {e}")
    traceback.print_exc()
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-6) <!-- code-viz link -->

You should see one row per state and the agreement check:

```text
 0  closure=[0, 1, 2, 4, 7]      a: [1, 2, 3, 4, 6, 7, 8]    b: [1, 2, 4, 5, 6, 7]
 1  closure=[1, 2, 4]            a: [1, 2, 3, 4, 6, 7]       b: [1, 2, 4, 5, 6, 7]
 2  closure=[2]                  a: [1, 2, 3, 4, 6, 7]       b: []
 3  closure=[1, 2, 3, 4, 6, 7]   a: [1, 2, 3, 4, 6, 7, 8]    b: [1, 2, 4, 5, 6, 7]
 4  closure=[4]                  a: []                       b: [1, 2, 4, 5, 6, 7]
 5  closure=[1, 2, 4, 5, 6, 7]   a: [1, 2, 3, 4, 6, 7, 8]    b: [1, 2, 4, 5, 6, 7]
 6  closure=[1, 2, 4, 6, 7]      a: [1, 2, 3, 4, 6, 7, 8]    b: [1, 2, 4, 5, 6, 7]
 7  closure=[7]                  a: [8]                      b: []
 8  closure=[8]                  a: []                       b: [9]
 9  closure=[9]                  a: []                       b: [10]
10  closure=[10]                 a: []                       b: []
accepting: [10]
same answer on all 127 strings up to length 6: True
```

Now run the plain subset construction on this ε-free NFA, starting from `{0}`.  It reaches five DFA states, and four of them are exactly B, C, D, and E from the worked example.  Only the start state looks different: it is `{0}` instead of `{0, 1, 2, 4, 7}`, because the closure that the worked example applied to the start set is already built into state 0's outgoing transitions.  Both routes do the same closures; they only do them at different times.

`ε-closure({5}) = {1, 2, 4, 5, 6, 7}`.  In the ε-free NFA, which states accept?

[( )] 5, 6, and 7, because they reach 7 without reading input
[(X)] Only 10, because no other state's ε-closure contains 10
[( )] 9 and 10, because 9 is one `b` away from 10
[( )] Every state, because the loop can always be skipped
***********************************************************************

A state accepts in the new NFA only if it can reach the original accepting state *without reading input*.  State 9 needs a `b` to reach 10, so it does not qualify, and nothing else has an ε-path to 10.

***********************************************************************

### The Construction With ε-Moves

The same construction on the Thompson ε-NFA for `(a|b)*abb`.  The two `closure(...)` calls handle the start set and every move result; leave either out and the table changes.

<!-- run: id=cs374-liascript-automata-day2-8 viz=env -->
```python
import traceback

# Thompson NFA for (a|b)*abb, states 0-10, from the worked example above.
EPS  = {0: {1, 7}, 1: {2, 4}, 3: {6}, 5: {6}, 6: {1, 7}}
MOVE = {(2, "a"): {3}, (4, "b"): {5}, (7, "a"): {8}, (8, "b"): {9}, (9, "b"): {10}}
ACCEPT = {10}

def closure(S):
    """Every state reachable from S by epsilon moves alone, including S itself."""
    stack, out = list(S), set(S)
    while stack:
        q = stack.pop()
        for r in EPS.get(q, ()):
            if r not in out:          # this check stops the 6 -> 1 back edge from looping
                out.add(r)
                stack.append(r)
    return frozenset(out)

def move(S, x):
    """Every state reachable from S by exactly one x."""
    return frozenset(r for q in S for r in MOVE.get((q, x), ()))

try:
    start = closure({0})                      # close the START set
    names, order, work, table = {start: "A"}, [start], [start], {}
    while work:
        S = work.pop(0)
        for x in "ab":
            m = move(S, x)
            T = closure(m)                    # close every MOVE result
            if T not in names:
                names[T] = "ABCDEFGH"[len(names)]
                order.append(T)
                work.append(T)
            table[(S, x)] = (sorted(m), names[T])
    for S in order:
        acc = "yes" if S & ACCEPT else "no"
        (ma, ta), (mb, tb) = table[(S, "a")], table[(S, "b")]
        print(f"{names[S]}  {sorted(S)}  a: move={ma} -> {ta}   b: move={mb} -> {tb}   accept={acc}")
except Exception as e:
    print(f"[automata:eps_subset] {e}")
    traceback.print_exc()
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-8) <!-- code-viz link -->

You should see the table from the worked example, row for row:

```text
A  [0, 1, 2, 4, 7]  a: move=[3, 8] -> B   b: move=[5] -> C   accept=no
B  [1, 2, 3, 4, 6, 7, 8]  a: move=[3, 8] -> B   b: move=[5, 9] -> D   accept=no
C  [1, 2, 4, 5, 6, 7]  a: move=[3, 8] -> B   b: move=[5] -> C   accept=no
D  [1, 2, 4, 5, 6, 7, 9]  a: move=[3, 8] -> B   b: move=[5, 10] -> E   accept=no
E  [1, 2, 4, 5, 6, 7, 10]  a: move=[3, 8] -> B   b: move=[5] -> C   accept=yes
```

Read row B's `b` column: `move` gives `[5, 9]`, and only the closure turns it into D.

### Critical Thinking Questions

11.  How many DFA states did the subset construction produce for the ends-in-ba NFA? Was there exponential blowup?  (For this NFA, the answer is no; why not?)
12.  The subset construction creates DFA states that are *sets* of NFA states.  In what sense is this DFA tracking "where the NFA might be"?
13.  Sketch Thompson's construction (boxes and epsilon arrows) for the regex `(x|y)*z`.  How many states does it produce, and why is an NFA the natural output of a regex compiler rather than a DFA?

> **Watch out!**  The subset construction is the *theoretical* bridge between NFAs and DFAs.  In practice it can produce exponentially many DFA states ($2^{|Q|}$ in the worst case).  Real regex engines usually simulate the NFA directly (as in Model 3) to avoid this blowup, and they still run in linear time on the input string.

---

## Thompson's Construction: Regex to NFA

Thompson's construction builds an NFA from a regular expression by fixed rules: one rule for a symbol and one each for union, concatenation, and star, applied from the inside outward.  Every fragment has one start state and one accepting state, with no arrows entering the start or leaving the accept, so fragments connect like plugs.  Union and star are choices, which is why the result is an NFA.

Read the regex's structure first: star binds tightest, then concatenation, then union, so `ab*|c` means `(a(b*))|c`.  Number states in the order you create them; each rule adds at most two states.
### Thompson, Step 1: One Fragment per Symbol

A single symbol gets two new states and one arrow.  This is the rule, with `s` the start and `f` the accept:

![Thompson rule for a single symbol x: a start state s with one arrow labeled x to an accepting state f.](../../files/dotty/thompson_rule_symbol.svg)

So `x` and `y` are two separate fragments, each with its own start and accept:

![Two separate Thompson fragments. Fragment for x: start state 1 goes to accepting state 2 on x. Fragment for y: start state 3 goes to accepting state 4 on y.](../../files/dotty/thompson_x_y.svg)

### Thompson, Step 2: An Or, with a New Start and a New Accept

An or adds one new start with ε-arrows into both fragments, and one new accept with ε-arrows out of both.  In the rule, `[ A ]` stands for any fragment you already built:

![Thompson rule for union: a new start state s with dashed epsilon arrows into fragment A and fragment B, and dashed epsilon arrows from both fragments into a new accepting state f.](../../files/dotty/thompson_rule_union.svg)

Here it is on `x|y`.  At state 5 the machine would have to guess which branch the input follows, and the active set follows both.  States 2 and 4 no longer accept, because only the outermost accept does.

![Thompson fragment for x or y. New start state 5 has dashed epsilon arrows to 1 and 3. 1 goes to 2 on x, and 3 goes to 4 on y. 2 and 4 have dashed epsilon arrows to the new accepting state 6.](../../files/dotty/thompson_x_or_y.svg)

### Thompson, Step 3: Concatenate with an ε-Arrow

Concatenation joins the first fragment's accept to the second fragment's start with one ε-arrow, and it adds no new states of its own:

![Thompson rule for concatenation: fragment A, drawn as a box, joined to fragment B by one dashed epsilon arrow from A's accept to B's start.](../../files/dotty/thompson_rule_concat.svg)

To build `(x|y)z`, make `z` as states 7 and 8, and then add the arrow from 6 to 7.  The result starts at 5 and accepts only at 8:

![The finished Thompson NFA for (x|y)z. Start state 5 has dashed epsilon arrows to 1 and 3; 1 goes to 2 on x and 3 goes to 4 on y; 2 and 4 have dashed epsilon arrows to 6; 6 has a dashed epsilon arrow to 7; 7 goes to the accepting state 8 on z.](../../files/dotty/thompson_xy_z.svg)

Check it on `yz`: $E(\{5\}) = \{5, 1, 3\}$; on `y`, move to $\{4\}$ and close to $\{4, 6, 7\}$; on `z`, move to $\{8\}$, which accepts.  On `xy`, the active set after `x` is $\{2, 6, 7\}$, none of those states has a `y` arrow, and the NFA rejects.

### Thompson, Step 4: A Star

A star adds a new start, a new accept, and four ε-arrows.  One enters the fragment, one stops after any number of repetitions, one goes around again, and one matches zero repetitions, so that `A*` accepts the empty string.  Leave out the last and `A*` becomes `A+`.  Leave out the back arrow and it becomes `A?`.

![Thompson rule for star: a new start state s and a new accepting state f around fragment A. Dashed epsilon arrows go from s into A (enter), from A to f (stop), from A back to its own start (repeat), and from s straight to f (zero times).](../../files/dotty/thompson_rule_star.svg)

Here it is around the `x|y` fragment from Step 2:

![Thompson fragment for the star of x or y. New start state 7 has dashed epsilon arrows to 5 and to the new accepting state 8. Inside, 5 has dashed epsilon arrows to 1 and 3, 1 goes to 2 on x, 3 goes to 4 on y, and 2 and 4 have dashed epsilon arrows to 6. 6 has dashed epsilon arrows back to 5 and on to 8.](../../files/dotty/thompson_x_or_y_star.svg)

### Thompson, One More Worked: `(ab)*`

```text
a:       1 -a-> 2                     start 1, accept 2
b:       3 -b-> 4                     start 3, accept 4
ab:      2 -ε-> 3                     start 1, accept 4
(ab)*:   5 -ε-> 1   enter
         4 -ε-> 6   stop
         4 -ε-> 1   go around again
         5 -ε-> 6   zero times        start 5, accept 6
```

![The finished Thompson NFA for (ab)*. Start state 5 has dashed epsilon arrows to 1 (enter) and to the accepting state 6 (zero times); 1 goes to 2 on a, 2 has a dashed epsilon arrow to 3, 3 goes to 4 on b, and 4 has dashed epsilon arrows to 6 (stop) and back to 1 (repeat).](../../files/dotty/thompson_ab_star.svg)

Trace `abab`: start at $E(\{5\}) = \{1, 5, 6\}$; `a` gives $\{2, 3\}$; `b` gives $\{1, 4, 6\}$, where the repeat arrow puts 1 back in play; `a` gives $\{2, 3\}$; `b` gives $\{1, 4, 6\}$, which contains 6, so it accepts.  The empty string accepts too, because $E(\{5\})$ already contains 6.

A person would draw `(ab)*` with two states, so hand-drawn NFAs are often smaller than Thompson's.  The advantage is that a program can follow it mechanically.

## Model 4b: Closing the Loop, DFA → Regular Expression

Model 4 turned nondeterministic machines into deterministic ones.  The last link in the chain turns a machine back into notation.  Together with Thompson's construction, it proves that regular expressions and finite automata describe *exactly* the same languages: every regex has a machine, and every machine has a regex.

**Rationale.**  A DFA describes a language by its states and arrows; a regex describes it algebraically.  To get from one to the other, we remove **explicit automaton states** and keep only what they meant.  A systematic way to do this is **state elimination**: replace paths through states with regular-expression labels until only the start and accepting states remain.

### Step 1: Convert the DFA into a GNFA

A **Generalized NFA (GNFA)** labels transitions with regular expressions instead of single symbols; parallel arrows merge into their union, so `a` and `b` from $q_0$ to $q_1$ become `a|b`.  Add a new start $s \xrightarrow{\varepsilon} q_0$ and a new accept $f$ with $q_i \xrightarrow{\varepsilon} f$ from every original accept state.  Neither has arrows back in or out, so eliminating the other states cannot erase a self-loop on the original start.

### Step 2: Eliminate States

Suppose we want to eliminate state $k$.  Imagine

$$
i \xrightarrow{R_{ik}} k, \qquad k \xrightarrow{R_{kj}} j,
$$

and $k$ has a loop $k \xrightarrow{R_{kk}} k$.  There may also already be a direct transition $i \xrightarrow{R_{ij}} j$.  After eliminating $k$, replace the transition from $i$ to $j$ with

$$
\boxed{R'_{ij} = R_{ij} \mid R_{ik}\,(R_{kk})^*\,R_{kj}}
$$

Apply this to **every** pair $(i, j)$ with an arrow into $k$ and out of $k$, including $i = j$.  A missing arrow is the empty language, so a missing $R_{kk}$ makes $(R_{kk})^*$ equal $\varepsilon$.  The two options are the direct $R_{ij}$, or entering $k$, looping zero or more times, and leaving: $R_{ik}(R_{kk})^*R_{kj}$.

### Critical Thinking Questions

15.  When eliminating $k$, why is the loop contribution $(R_{kk})^*$ and not $(R_{kk})^+$?  Give a string that $(R_{kk})^+$ would lose.
16.  Each conversion in the chain removes one kind of structure.  For DFA → regex, what is removed, and where does that information go?

---

# Part III: Synthesis and Practice

## The Conversion Chain at a Glance

The three transformations remove different kinds of structure.

- **ε-NFA → NFA** removes *free transitions*.  We account for them using $E(q) \rightarrow a \rightarrow E(\cdot)$.
- **NFA → DFA** removes *multiple possible current states*.  The DFA stores all possible NFA states simultaneously, as one set such as $\{q_1, q_3, q_7\}$.
- **DFA → regular expression** removes *explicit automaton states*.  Paths through the automaton are represented algebraically using union (`|`), concatenation, and star (`*`).

### Three Formulas Worth Memorizing

**ε-NFA → NFA**

$$
\boxed{\delta'(q, a) = E\big(\delta(E(q), a)\big)}
$$

Meaning: epsilon-close, consume the symbol, epsilon-close again.

**NFA → DFA**

$$
\boxed{\delta_D(S, a) = \bigcup_{q \in S} \delta_N(q, a)}
$$

Meaning: take the union of every place the NFA could go.  (For an ε-NFA, start from $E(q_0)$ and wrap the union in $E(\cdot)$: move, then epsilon-close.)

**DFA → regular expression**

$$
\boxed{R'_{ij} = R_{ij} \mid R_{ik}(R_{kk})^*R_{kj}}
$$

Meaning: either go directly from $i$ to $j$, or go through the state being eliminated.

# Check Your Understanding

In the subset construction, a DFA state is:

[(X)] A set of NFA states: exactly the set the NFA could be in at that point
[( )] A single NFA state chosen arbitrarily
[( )] A pair of an NFA state and an input symbol
[( )] A path through the NFA

---

In ε-NFA → NFA conversion, state $q$ has $q \xrightarrow{\varepsilon} q_f$, and $q_f$ is accepting.  In the ε-free NFA, $q$:

[( )] Stays non-accepting, because accepting status never changes
[(X)] Becomes accepting, because $E(q) \cap F \neq \emptyset$
[( )] Is deleted along with the ε-transition
[( )] Accepts only if it also has an arrow on a real symbol into $q_f$

---

State elimination on a DFA always produces:

[(X)] A regex for the same language, whose written form depends on the order of elimination
[( )] The shortest possible regex for the language
[( )] The same regex no matter which order the states are eliminated in
[( )] A regex only when the DFA has no cycles

## After Class (self-paced)

The in-class deck stops at the conversion chain.  Three practice decks carry the rest, at your own pace:

- [Subset Construction Practice](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2-practice.md): role cards, the NFA to DFA rationale and algorithm, worked subset traces with ε-closure, and removing ε-moves first.
- [DFA to Regular Expression](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2-dfa-regex.md): state elimination on a GNFA, three worked examples, the quick exam checklist and exercises.
- [Applications and Answers](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2-applications.md): three adapted Allison models, the Allison readings, and the worked answer key for the conversion chain.

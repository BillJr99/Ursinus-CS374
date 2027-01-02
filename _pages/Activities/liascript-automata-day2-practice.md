<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Finite Automata, Day 2: Subset Construction Practice

This deck goes with the in-class [Finite Automata, Day 2](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md) slides.  Work through it after class, at your own pace: role cards, the rationale and algorithm for converting an NFA to a DFA, worked subset-construction traces with ε-closure, removing ε-moves first, and the construction as code.  Attempt it before the Finite Automata lab.

> **Watch out!**  NFAs and DFAs recognize *exactly the same class of languages*; neither is more powerful.  NFAs are only more *compact to write*, and the gap can be exponential, as Model 4's Try It Yourself table shows.  The subset construction proves the equivalence; we do not assume it.

For each conversion below, we follow the same four beats: the **rationale** (why we want that structure gone), the **algorithm** (the steps and the one formula that drives them), the **intuition** (the sentence to remember when the formula is not in front of you), and **examples** (always more than one).  You can do ε-NFA → DFA in a single pass, too: the "directly" route below combines the first two steps.

### Role Cards: Subset Construction

Allow 20 minutes for two rounds of 10 minutes each. Rotate roles after the first round. Each card carries one observation and one individual check; do the check alone before the team compares.

| Role | This round | Observation | Individual check |
|---|---|---|---|
| **Manager** | Keep the order: start set, move, close, name, repeat. | Every new set is named before it is expanded. | Write `A = ε-closure({0})` and say why it is closed. |
| **Recorder** | Write each DFA state as a set of NFA states and each arrow with its symbol. | No set appears under two different names. | List the DFA states and mark the accepting ones. |
| **Presenter** | Read the table aloud and state the language in one sentence. | The table and the NFA agree on `babb` and `abab`. | Trace `babb` through both machines. |
| **Reflector** | Watch for the two classic misses: a forgotten ε-closure and a dropped dead state. | Which step took the longest, and why? | Name one mistake the team almost made. |

**Round 1, guided:** rebuild the "ends in `ba`" DFA from its NFA table, using the move-then-close table as a model.

**Round 2, independent:** rotate roles, put the worked tables away, and build the `(a|b)*abb` DFA from the NFA table alone. No steps are written out.

### NFA → DFA: Rationale, Algorithm, and Intuition

**Rationale.**  An NFA may have several arrows for one symbol, so after reading some input it could be in *several* states at once.  A DFA is only allowed one current state.  We need a way to keep every possibility alive while still taking exactly one step per symbol.

Suppose the NFA is

$$
N = (Q, \Sigma, \delta, q_0, F)
$$

where $\delta(q, a)$ may return **multiple possible states**.  The main idea is:

> **A DFA state represents a set of possible NFA states.**

For example, if the NFA could currently be in $q_1$, $q_2$, or $q_4$, the corresponding DFA state is the single state $\{q_1, q_2, q_4\}$.

**Algorithm (subset construction).**

1. Create the DFA start state $\{q_0\}$.
2. For every DFA state $S \subseteq Q$ and every symbol $a \in \Sigma$, compute

   $$
   \boxed{\delta_D(S, a) = \bigcup_{q \in S} \delta_N(q, a)}
   $$

3. Every new set of states discovered becomes a new DFA state.
4. Repeat until no new state sets are discovered.
5. A DFA state is accepting if it contains at least one accepting NFA state: $S \cap F \neq \emptyset$.

**Intuition.**  *Take the union of every place the NFA could go.*  The DFA does not guess; it remembers every guess at once.

**Example 1: a warm-up with one symbol.**  Suppose $\delta(q_0, a) = \{q_0, q_1\}$ and $\delta(q_1, a) = \{q_2\}$, with $q_2$ accepting.  Start with $A = \{q_0\}$.  On input `a`, $\delta_D(A, a) = \{q_0, q_1\}$; call this state $B$.  Now process `a` from $B$:

$$
\begin{aligned}
\delta_D(B, a) &= \delta(q_0, a) \cup \delta(q_1, a) \\
               &= \{q_0, q_1\} \cup \{q_2\} \\
               &= \{q_0, q_1, q_2\}.
\end{aligned}
$$

Call this state $C$, then continue the same process.  From $C$ on `a`: $q_0$ gives $\{q_0, q_1\}$, $q_1$ gives $\{q_2\}$, and $q_2$ has no `a` arrow, so the union is $\{q_0, q_1, q_2\} = C$ again.  No new sets appear, so we stop: three DFA states, and only $C$ accepts, because only $C$ contains $q_2$.  Read off what each remembers: $A$ has read nothing, $B$ has read one `a`, and $C$ has read at least two.

> A DFA state is a set of possible NFA states.  An NFA with $n$ states can theoretically produce as many as $2^n$ DFA states, because the DFA states are subsets of the NFA states.  Usually far fewer are reachable.

### A Small Example First: "Ends in `ba`"

This is **Example 2** for NFA → DFA.  Before the eleven-state example, run the construction on a machine small enough to hold in your head.  This NFA accepts strings over `{a, b}` that end in `ba`.  It starts in `q0`, accepts in `q2`, and its only nondeterministic moment is `q0` on `b`, where it can stay or guess that this `b` starts the ending.

![NFA for strings that end in ba. States q0, q1, and q2; q0 is the start state and q2 is the only accepting state. q0 loops to itself on a or b, q0 goes to q1 on b, and q1 goes to q2 on a.](../../files/dotty/example_nfa_ends_in_ba.svg)

| NFA state | on `a` | on `b` |
|---|---|---|
| → q0 | {q0} | {q0, q1} |
| q1 | {q2} | ∅ |
| **q2** (accepting) | ∅ | ∅ |

There are no ε-moves here, so the rule is short.  A DFA state is a set of NFA states.  Begin with `{q0}`.  For each set you have not processed yet and each symbol, the next set is the union of every arrow leaving that set on that symbol.  A set accepts when it contains `q2`.

```text
{q0}      on a:  q0 -> {q0}                     gives {q0}
          on b:  q0 -> {q0, q1}                 gives {q0, q1}   new
{q0, q1}  on a:  q0 -> {q0},      q1 -> {q2}    gives {q0, q2}   new
          on b:  q0 -> {q0, q1},  q1 -> none    gives {q0, q1}
{q0, q2}  on a:  q0 -> {q0},      q2 -> none    gives {q0}
          on b:  q0 -> {q0, q1},  q2 -> none    gives {q0, q1}
no unprocessed sets remain, so the construction stops
```

| DFA state | on `a` | on `b` | what it remembers |
|---|---|---|---|
| → A = {q0} | A | B | the last symbol was not a `b` |
| B = {q0, q1} | C | B | the last symbol was a `b` |
| **C = {q0, q2}** (accepting) | A | B | the input just ended in `ba` |

![DFA from the subset construction. States A, B, and C, where A is the set q0, B is the set q0 and q1, and C is the set q0 and q2. A is the start state and C is the only accepting state. A loops on a and goes to B on b; B loops on b and goes to C on a; C goes to B on b and back to A on a.](../../files/dotty/example_dfa_ends_in_ba.svg)

Trace `bba`: A on `b` goes to B, B on `b` stays in B, and B on `a` goes to C, which accepts.  Three NFA states became three DFA states, so this language costs nothing to determinize.

### ε-NFA → DFA Directly: Rationale, Algorithm, and Intuition

**Rationale.**  An ε-transition lets the automaton change states **without consuming an input symbol**.  The subset construction above only knows how to follow arrows labeled with real symbols, so it would miss every state the NFA can slide into for free.  You do **not** need to build an intermediate ε-free NFA first: you can combine ε-closure with the subset construction.

The central concept is the **epsilon closure**.  Define

$$
E(q) = \varepsilon\text{-closure}(q),
$$

which means *all states reachable from $q$ using zero or more ε-transitions*.  Because zero transitions are allowed, $q \in E(q)$ always.  For example, if $q_0 \xrightarrow{\varepsilon} q_1$ and $q_1 \xrightarrow{\varepsilon} q_2$, then $E(q_0) = \{q_0, q_1, q_2\}$.  For a set, $E(S)$ is the union of $E(q)$ over every $q \in S$.

**Algorithm.**

- *Start state.*  Instead of starting with $\{q_0\}$, start with $E(q_0)$.  If $E(q_0) = \{q_0, q_1, q_2\}$, the DFA begins in $\{q_0, q_1, q_2\}$ rather than simply $\{q_0\}$.
- *Transition rule.*  For a DFA state $S$ and symbol $a$:

  $$
  \boxed{\delta_D(S, a) = E\left(\bigcup_{q \in S} \delta(q, a)\right)}
  $$

The procedure is: (1) start with an epsilon-closed set, (2) consume one input symbol, (3) take the epsilon closure again.  Accepting states are the same as before: any set containing an accepting NFA state.

**Intuition.**  *Move, then epsilon-close.*  Every DFA state is a set that has already absorbed every free move, so the next real symbol starts from everywhere the machine could possibly be.

**Example 1: a small one.**  Take $q_0 \xrightarrow{\varepsilon} q_1$, $q_1 \xrightarrow{a} q_2$, $q_2 \xrightarrow{\varepsilon} q_3$, with $q_3$ accepting.  The start state is $E(q_0) = \{q_0, q_1\}$, not $\{q_0\}$.  On `a`, the move from that set is $\{q_2\}$, and closing it gives $\{q_2, q_3\}$, which accepts because it contains $q_3$.  From $\{q_2, q_3\}$ there are no `a` moves at all, so the next state is $\emptyset$, a dead state.  The DFA accepts exactly the string `a`.  Had we started from $\{q_0\}$ without closing, the `a` arrow out of $q_1$ would have been invisible, and the DFA would accept nothing.

**Example 2** is the classic one, worked in full next.

### A Small ε Example: `ab?`, with a Dead State

The closure and the dead state both show up on the `ab?` machine from *One Step of an NFA, Worked*.  A result can be the empty set ∅.  That is a real DFA state, called a *dead state*: it loops to itself on every symbol and never accepts.  The start state is $E(\{q_0\}) = \{q_0\}$.

| Set being processed | Symbol | Move | Close | New? |
|---|---|---|---|---|
| {q0} | `a` | {q1} | {q1, q2} | new |
| {q0} | `b` | ∅ | ∅ | new (dead state) |
| {q1, q2} | `a` | ∅ | ∅ | |
| {q1, q2} | `b` | {q2} | {q2} | new |
| {q2} | `a` | ∅ | ∅ | |
| {q2} | `b` | ∅ | ∅ | |
| ∅ | `a` | ∅ | ∅ | |
| ∅ | `b` | ∅ | ∅ | |

| Powerset state | on `a` | on `b` | Accepting? |
|---|---|---|---|
| {q0} | {q1, q2} | ∅ | No |
| {q1, q2} | ∅ | {q2} | Yes |
| {q2} | ∅ | ∅ | Yes |
| ∅ | ∅ | ∅ | No |

### Worked Example: Subset Construction by Hand, with ε-closure

This is the classic example from the *Dragon Book* (Aho, Lam, Sethi, and Ullman).  Thompson's construction turns `(a|b)*abb` into the 11-state NFA below: states 0 through 7 are the `(a|b)*` loop, and 7 → 8 → 9 → 10 spells out `abb`.  State 10 is the only accepting state, and every blank cell is "no move."

| NFA state | on `a` | on `b` | on ε |
|---|---|---|---|
| → 0 | | | 1, 7 |
| 1 | | | 2, 4 |
| 2 | 3 | | |
| 3 | | | 6 |
| 4 | | 5 | |
| 5 | | | 6 |
| 6 | | | 1, 7 |
| 7 | 8 | | |
| 8 | | 9 | |
| 9 | | 10 | |
| **10** (accepting) | | | |

The same machine drawn out.  The upper branch reads `a` (2 → 3), the lower branch reads `b` (4 → 5), the ε-edge 6 → 1 repeats the loop, and the ε-edge 0 → 7 skips it entirely, which is how `(a|b)*` allows zero repetitions:

![Thompson NFA for (a|b)*abb with states 0 through 10; 0 is the start state and 10 is the only accepting state. Epsilon moves, drawn dashed: 0 to 1, 0 to 7, 1 to 2, 1 to 4, 3 to 6, 5 to 6, 6 back to 1, and 6 to 7. Symbol moves: 2 to 3 on a, 4 to 5 on b, 7 to 8 on a, 8 to 9 on b, and 9 to 10 on b.](../../files/dotty/dragon_nfa_abb.svg)

Two operations do all of the work:

- **ε-closure(S)**: every state reachable from the set `S` by following ε-moves alone, including the states of `S` themselves.  Compute it as a small graph search, and stop following a state once it is already in the set; that check is what keeps the 6 → 1 back edge from looping forever.
- **move(S, x)**: the set of states reachable from `S` by exactly one `x` transition.

A DFA state is `ε-closure(move(S, x))`, one per unprocessed set and symbol.  Forgetting the closure, either at the start or after a move, is the most common mistake in this construction.

**Step 0: the start state.**  From 0, the ε-moves reach 1 and 7, and from 1 they reach 2 and 4.  None of those has further ε-moves, so

`A = ε-closure({0}) = {0, 1, 2, 4, 7}`

**Step 1: process A.**

- on `a`: `move(A, a) = {3, 8}`, because 2 goes to 3 and 7 goes to 8.  Closing it: 3 → 6 → 1, 7, and 1 → 2, 4, which gives `{1, 2, 3, 4, 6, 7, 8}`.  That set is new: call it **B**.
- on `b`: `move(A, b) = {5}`.  Closing it: 5 → 6 → 1, 7 → 2, 4, which gives `{1, 2, 4, 5, 6, 7}`.  Also new: **C**.

**Step 2: process B.**

- on `a`: `move(B, a) = {3, 8}` again, whose closure is B itself.  Nothing new.
- on `b`: `move(B, b) = {5, 9}`, because 4 goes to 5 and 8 goes to 9.  The closure is `{1, 2, 4, 5, 6, 7, 9}`: new, **D**.

**Step 3: process C.**  On `a`, `move(C, a) = {3, 8}`, which closes to B.  On `b`, `move(C, b) = {5}`, which closes to C.  Nothing new.

**Step 4: process D.**  On `a` it goes to B, as before.  On `b`, `move(D, b) = {5, 10}`, which closes to `{1, 2, 4, 5, 6, 7, 10}`: new, **E**.  E contains 10, the NFA's accepting state, so **E is accepting**.

**Step 5: process E.**  On `a` it goes to B, and on `b`, `move(E, b) = {5}` closes to C.  Nothing new, and no unprocessed sets remain, so the construction is finished.

| DFA state | NFA states | on `a` | on `b` | accepting? |
|---|---|---|---|---|
| → A | {0, 1, 2, 4, 7} | B | C | no |
| B | {1, 2, 3, 4, 6, 7, 8} | B | D | no |
| C | {1, 2, 4, 5, 6, 7} | B | C | no |
| D | {1, 2, 4, 5, 6, 7, 9} | B | E | no |
| E | {1, 2, 4, 5, 6, 7, 10} | B | C | **yes** |

The same DFA as a diagram (the double circle marks the accepting state):

![DFA from the subset construction for (a|b)*abb. States A through E; A is the start state and E is the only accepting state. Every state goes to B on a. On b: A goes to C, B goes to D, C stays in C, D goes to E, and E goes to C.](../../files/dotty/dragon_dfa_abb.svg)

Eleven NFA states could have produced up to 2^11 = 2048 subsets.  The construction reached only five.  Read what each one remembers: B is "just read `a`," D is "just read `ab`," E is "just read `abb`," and A and C both mean "no part of `abb` in progress."  A and C behave identically on every input, so DFA minimization would merge them into a single state, leaving four.

Trace `babb` to check the table: A →b C →a B →b D →b E, which ends in an accepting state.  Trace `abab`: A →a B →b D →a B →b D, which does not.

`move(B, b) = {5, 9}`.  Which DFA state is `ε-closure({5, 9})`?

[( )] `{5, 9}`, because there is nothing left to add
[( )] `{1, 2, 4, 5, 6, 7, 9, 10}`
[(X)] `{1, 2, 4, 5, 6, 7, 9}`, the state D
[( )] `{6, 9}`
***********************************************************************

From 5, the ε-moves go to 6 and then to 1 and 7, and from 1 to 2 and 4.  State 9 has no ε-moves, and 9 → 10 needs a `b`, so 10 is not in the closure.  That is D.  Leaving the set at `{5, 9}` is the "forgot the closure" mistake.

***********************************************************************

Which DFA states are accepting?

[( )] Only the start state A
[( )] Every state that contains state 7
[(X)] Exactly the states whose set contains 10, which is only E
[( )] D and E, because both are near the end of `abb`
***********************************************************************

A DFA state accepts exactly when its set contains an accepting NFA state, and only E contains 10.

***********************************************************************

> **Check it yourself.**  Enter the NFA above into [Automata Studio](https://reyescarlata0.github.io/automata-studio/), which prints the full subset table and then minimizes the DFA, and watch A and C merge.  The [FSM Simulator](https://ivanzuzak.info/noam/webapps/fsm_simulator/) steps the same NFA one symbol at a time (it writes ε as `$`), and each set of active states it highlights is one row of the table above.  The DFA Simulator lab's Step 0.2 asks for a short trace of this same kind.

### Removing ε-Moves First: From an ε-NFA to an Ordinary NFA

The worked example folds the ε-moves into the subset construction: every time it builds a DFA state, it closes the set.  There is a second route that does the same work in two separate steps.  First remove the ε-moves, producing an ordinary NFA with the same states and the same language.  Then run the plain subset construction, the one in the code below that never calls a closure.  Separating the steps is useful when a tool or an algorithm only accepts NFAs without ε-moves, and it makes the role of ε-closure easier to see.

**Rationale.**  Some tools and proofs only accept NFAs without ε-moves.  Removing them is also the clearest way to see exactly what an ε-transition contributes: every real step the machine can take, once the free moves before and after it are counted.

**Algorithm.**  When processing a normal input symbol $a$, think:

$$
\boxed{\text{epsilon before} \rightarrow a \rightarrow \text{epsilon after}}
$$

Formally,

$$
\delta'(q, a) = E\left(\delta(E(q), a)\right),
$$

and expanded,

$$
\delta'(q, a) = \bigcup_{p \in E(q)} \; \bigcup_{r \in \delta(p, a)} E(r).
$$

**Intuition.**  Conceptually, if

$$
q \xrightarrow{\varepsilon^*} p \xrightarrow{a} r \xrightarrow{\varepsilon^*} s,
$$

then the ε-free NFA should include the single arrow $q \xrightarrow{a} s$.  We are drawing shortcuts: every path that reads exactly one real symbol, however many free moves surround it, becomes one direct arrow.

**Updating accepting states.**  This step is important.  If an accepting state can be reached from $q$ using only ε-transitions, then $q$ must also become accepting:

$$
q \in F' \iff E(q) \cap F \neq \emptyset.
$$

For example, if $q_0 \xrightarrow{\varepsilon} q_f$ and $q_f$ is accepting, then $q_0$ must also be accepting in the ε-free NFA; otherwise the empty string, which the original accepts by sliding to $q_f$, would be lost.

**Example 1: shortcut arrows.**  Suppose $q_0 \xrightarrow{\varepsilon} q_1$, $q_1 \xrightarrow{a} q_2$, and $q_2 \xrightarrow{\varepsilon} q_3$, with $q_3$ accepting.  First, $E(q_0) = \{q_0, q_1\}$.  From those states, consuming `a` reaches $\{q_2\}$.  Then $E(q_2) = \{q_2, q_3\}$.  Therefore the ε-free NFA receives the transitions $q_0 \xrightarrow{a} q_2$ and $q_0 \xrightarrow{a} q_3$.  The same reasoning from $q_1$ gives $q_1 \xrightarrow{a} q_2$ and $q_1 \xrightarrow{a} q_3$.  For accepting states: $E(q_2) = \{q_2, q_3\}$ contains $q_3$, so $q_2$ becomes accepting too.

The full procedure, step by step, follows.

The construction keeps every state and the start state, and it rebuilds the transitions and the accepting set:

- **New transitions.**  For each state $q$ and symbol $x$, $\delta'(q, x) = \varepsilon\text{-closure}(\text{move}(\varepsilon\text{-closure}(\{q\}), x))$.  In words: slide along ε-edges from $q$ as far as they go, take one real `x` step, then slide along ε-edges again.
- **New accepting states.**  A state $q$ accepts in the new NFA when $\varepsilon\text{-closure}(\{q\})$ contains an accepting state of the original, because the original could reach acceptance from $q$ without reading anything more.

**Example 2: `ab?`.**  This ε-NFA accepts an `a`, optionally followed by a `b`.  It starts in `q0` and accepts in `q2`, and the dashed ε-edge is what makes the `b` optional:

![Epsilon-NFA for ab-optional. States q0, q1, and q2; q0 is the start state and q2 is the only accepting state. q0 goes to q1 on a, q1 goes to q2 on b, and q1 also goes to q2 on an epsilon move, drawn dashed.](../../files/dotty/example_epsnfa_ab_optional.svg)

| state | on `a` | on `b` | on ε |
|---|---|---|---|
| → q0 | {q1} | | |
| q1 | | {q2} | {q2} |
| **q2** (accepting) | | | |

*Step 1, the closure of each state.*  Each state, plus everything it reaches by ε-moves alone: `ε-closure(q0) = {q0}`, `ε-closure(q1) = {q1, q2}`, `ε-closure(q2) = {q2}`.

*Step 2, the new arrows,* from $\delta'(q, x) = \varepsilon\text{-closure}(\text{move}(\varepsilon\text{-closure}(\{q\}), x))$:

```text
δ'(q0, a) = ε-closure(move({q0}, a))       = ε-closure({q1}) = {q1, q2}
δ'(q0, b) = ε-closure(move({q0}, b))       = ε-closure(∅)    = ∅
δ'(q1, a) = ε-closure(move({q1, q2}, a))   = ∅
δ'(q1, b) = ε-closure(move({q1, q2}, b))   = ε-closure({q2}) = {q2}
δ'(q2, a) = δ'(q2, b) = ∅
```

*Step 3, the new accepting states.*  A state accepts if its closure holds an old accepting state.  The closure of `q1` contains `q2`, so `q1` now accepts, and `q2` still does.  This is the step that is easiest to forget, and forgetting it has a visible cost: the string `a` ends in `q1`, so without it `a` would be rejected.

| state | on `a` | on `b` |
|---|---|---|
| → q0 | {q1, q2} | ∅ |
| **q1** (accepting) | ∅ | {q2} |
| **q2** (accepting) | ∅ | ∅ |

![The NFA after epsilon-removal. States q0, q1, and q2 with no epsilon moves; q0 is the start state, and q1 and q2 are both accepting, with q1 highlighted as newly accepting. q0 goes to q1 on a and also to q2 on a, and q1 goes to q2 on b.](../../files/dotty/example_nfa_ab_optional.svg)

Check it: `a` takes `q0` to `{q1, q2}`, which accepts; `ab` goes on to `{q2}`, which accepts; `b` has nowhere to go from `q0`, so it is rejected.  That is exactly `ab?`.  Notice that the result is still nondeterministic, since `q0` on `a` reaches two states, so the last step is the subset construction from the "ends in `ab`" example.  The other route skips ε-removal entirely and closes as it goes, as the worked example above does: a DFA state is `ε-closure(move(S, x))`, and the start set is closed too.

The same three steps scale to the eleven-state NFA.

**Example 3: worked rows, on the eleven-state NFA.**  Three rows show every case:

- State 0.  `ε-closure({0}) = {0, 1, 2, 4, 7}`.  On `a`, the move from that set is `{3, 8}`, which closes to `{1, 2, 3, 4, 6, 7, 8}`.  On `b`, the move is `{5}`, which closes to `{1, 2, 4, 5, 6, 7}`.  Those are exactly B and C from the worked example, as they should be.
- State 2.  `ε-closure({2}) = {2}`.  On `a`, the move is `{3}`, which closes to `{1, 2, 3, 4, 6, 7}`.  On `b`, there is no move at all, so the new transition is the empty set.
- State 7.  `ε-closure({7}) = {7}`.  On `a`, the move is `{8}`, and 8 has no ε-moves, so the result is `{8}`.  On `b`, nothing.

Only state 10 accepts, because no other state's closure reaches 10.  In particular, state 0 does not accept, so the empty string is still rejected, as `(a|b)*abb` requires.

### The Construction as Code

The code below automates Steps 0 through 5 for an NFA without ε-moves, which is why it never calls a closure; the NFA that ε-removal produces is exactly that kind of input.  For an ε-NFA, the change is exactly the two places the walkthrough used: close the start set, and close every `move` result before looking it up.

<!-- run: id=cs374-liascript-automata-day2-7 viz=env -->
```python
# Full subset construction: convert an NFA to an equivalent DFA.
# DFA states = frozensets of NFA states.

def subset_construction(nfa):
    """Convert NFA to DFA via subset construction."""
    start = nfa["start"]  # already a frozenset
    dfa_states = {}       # frozenset -> dict of transitions
    worklist = [start]
    visited = {start}

    while worklist:
        current_set = worklist.pop()
        dfa_states[current_set] = {}

        # Find all symbols that lead somewhere from this set of NFA states
        alphabet = set()
        for state in current_set:
            for (s, ch) in nfa["delta"]:
                if s in current_set:
                    alphabet.add(ch)

        for ch in alphabet:
            # Compute the set of NFA states reachable on this symbol
            next_set = frozenset(
                s2 for s1 in current_set
                for s2 in nfa["delta"].get((s1, ch), frozenset())
            )
            if next_set:
                dfa_states[current_set][ch] = next_set
                if next_set not in visited:
                    visited.add(next_set)
                    worklist.append(next_set)

    # Accepting DFA states: any set containing an NFA accept state
    dfa_accept = {s for s in dfa_states if s & nfa["accept"]}

    return {"start": start, "accept": dfa_accept, "delta_sets": dfa_states}

ENDS_IN_BA_NFA = {
    "start": frozenset({"q0"}),
    "accept": frozenset({"q2"}),
    "delta": {
        ("q0", "a"): frozenset({"q0"}),
        ("q0", "b"): frozenset({"q0", "q1"}),
        ("q1", "a"): frozenset({"q2"}),
    },
}

dfa = subset_construction(ENDS_IN_BA_NFA)

print("=== Subset Construction Result ===")
print(f"DFA states ({len(dfa['delta_sets'])} total):")
for state_set, transitions in sorted(dfa['delta_sets'].items(), key=str):
    is_start  = "->" if state_set == dfa["start"] else " "
    is_accept = "*" if state_set in dfa["accept"] else " "
    state_name = "{" + ",".join(sorted(state_set)) + "}"
    print(f"  {is_start}{is_accept} {state_name}: {dict(sorted((k,'{'+','.join(sorted(v))+'}') for k,v in transitions.items()))}")

# Verify: run strings through the DFA-from-subset-construction
def run_dfa_subset(dfa, s):
    state = dfa["start"]
    for ch in s:
        state = dfa["delta_sets"].get(state, {}).get(ch)
        if state is None: return False
    return state in dfa["accept"]

print("\n=== Verification (NFA vs constructed DFA) ===")
for s in ["ba", "bba", "baba", "ab", "b", "a", ""]:
    dfa_result = run_dfa_subset(dfa, s)
    print(f"  {s!r:7}: DFA={dfa_result}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-7) <!-- code-viz link -->

### Reading the Code

- DFA states are `frozenset`s of NFA states, which lets them be dictionary keys.  The *name* of a DFA state is the set of NFA states the machine could be in.
- The worklist loop is a breadth-first search over reachable subsets.  It terminates because $n$ NFA states have at most $2^n$ subsets, which is also the bound on the DFA's size.
- The blow-up is real but rarely reached: this NFA has three states, so at most eight subsets, and the construction finds fewer because most are unreachable.
- A DFA state is accepting exactly when its set contains an accepting NFA state.  Compare that with Model 3's intersection test: the same rule, computed once ahead of time instead of on every run.

### Try It Yourself

Find a language where the exponential blow-up actually happens.

<!-- run: id=cs374-liascript-automata-day2-9 viz=env -->
```python
def subset_construct(nfa, alphabet):
    start = frozenset(nfa["start"])
    states, worklist, delta = {start}, [start], {}
    while worklist:
        S = worklist.pop()
        for ch in alphabet:
            T = frozenset(q for st in S for q in nfa["delta"].get((st, ch), ()))
            delta[(S, ch)] = T
            if T and T not in states:
                states.add(T); worklist.append(T)
    return states, delta

def nth_from_end(n):
    """Strings over {a,b} whose n-th symbol FROM THE END is 'a'.
       Needs n+1 NFA states, and famously 2^n DFA states."""
    delta = {("q0", "a"): frozenset({"q0", "q1"}),
             ("q0", "b"): frozenset({"q0"})}
    for i in range(1, n):
        for ch in "ab":
            delta[(f"q{i}", ch)] = frozenset({f"q{i+1}"})
    return {"start": frozenset({"q0"}),
            "accept": frozenset({f"q{n}"}), "delta": delta}

print("=== n-th symbol from the end is 'a' ===")
print(f"  {'n':>3}  {'NFA states':>11}  {'DFA states':>11}")
for n in range(1, 8):
    states, _ = subset_construct(nth_from_end(n), "ab")
    print(f"  {n:>3}  {n+1:>11}  {len(states):>11}")

# TODO 1: the NFA grows by one state per row. What does the DFA do?
#         State the relationship as a formula and check it against the table.

# TODO 2: this is the standard witness that the 2^n bound is TIGHT, not
#         merely a worst case nobody meets. Say in one sentence why a DFA
#         must remember so much here. (Hint: what does it need to know at
#         the moment the string suddenly ends?)

# TODO 3: your lexer converts regexes to automata. Given this blow-up, why
#         is that still a good idea in practice? What is different about
#         the patterns real token definitions use?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-9) <!-- code-viz link -->

Expected output: the DFA column doubles on each row while the NFA column grows by one.  The exponential bound is met exactly here, for a language you can state in one English sentence.

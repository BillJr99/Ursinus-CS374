<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2-applications.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Finite Automata, Day 2: Applications and Answers

This deck goes with the in-class [Finite Automata, Day 2](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md) slides.  Work through it after class, at your own pace: three adapted Allison examples (a concrete DFA runner, emptiness by DFS, binary addition as a carry-state machine), the Allison readings, and the worked answer key for the conversion chain.

# Part IV: Formal Language Theory in Practice, Adapted Examples

These three models adapt Python programs from *Foundations of Computing* by Chuck Allison (Fresh Sources, Inc.), used under the [MIT License](https://github.com/chuckallison/foundations-of-computing/blob/main/LICENSE).  Each is rewritten to fit the dict representation used above.  The ideas are Allison's; the code is adapted for CS374.

---

## Model 5: Ends-With-b, A Concrete DFA Runner

The "ends-with-b" DFA has exactly two states: *not-ending-in-b* (start) and *just-saw-b* (accepting).  Its transition table is small enough to check by hand before you run it, so it is a good machine for practicing DFA tracing.  The runner below is the same `run_dfa` as Day 1's Model 3, applied to a new machine description.  The runner never changes; only the data does.

> *Adapted from [`end_with_b.py`](https://github.com/chuckallison/foundations-of-computing/blob/main/code/end_with_b.py) in *Foundations of Computing* by Chuck Allison (Fresh Sources, Inc.), used under the [MIT License](https://github.com/chuckallison/foundations-of-computing/blob/main/LICENSE).*

<!-- run: id=cs374-liascript-automata-day2-11 viz=env -->
```python
# DFA: strings over {a, b} that end with 'b'.
# State 0: start / "last char was not b"
# State 1: "last char was b"  <- accepting
# Adapted from Allison, Figure 2-1.

ENDS_WITH_B = {
    "start":  0,
    "accept": {1},
    "delta": {
        0: {"a": 0, "b": 1},
        1: {"a": 0, "b": 1},
    },
}

def run_dfa(machine, s, trace=False):
    state = machine["start"]
    if trace: print(f"  start: {state}")
    for ch in s:
        row = machine["delta"].get(state, {})
        if ch not in row:
            if trace: print(f"  '{ch}': DEAD STATE")
            return False
        state = row[ch]
        if trace: print(f"  '{ch}' -> {state}")
    ok = state in machine["accept"]
    if trace: print(f"  final: {state} -> {'ACCEPT' if ok else 'REJECT'}")
    return ok

tests = [("b",True),("ab",True),("ba",False),("abb",True),
         ("bba",False),("",False),("aaab",True),("abba",False)]
print("=== Ends-with-b DFA ===")
all_pass = True
for s, expected in tests:
    got = run_dfa(ENDS_WITH_B, s)
    ok  = (got == expected)
    all_pass = all_pass and ok
    print(f"  {'PASS' if ok else 'FAIL'}  {s!r:8} -> {got}")
print(f"\nAll {len(tests)} tests passed: {all_pass}")
print("\n=== Trace of 'aab' ===")
run_dfa(ENDS_WITH_B, "aab", trace=True)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-11) <!-- code-viz link -->

**CTQ M5.1** If you changed `"accept": {1}` to `"accept": {0, 1}`, which new strings would now be accepted?  Explain by tracing through `run_dfa` on the empty string `""`.

**CTQ M5.2** Extend this machine to accept strings ending in `"bb"`.  How many states do you need, and what does each state remember about the last two characters?

---

## Model 6: Is the Language Empty?  DFS Reachability

One basic question about any finite automaton is whether it accepts anything at all.  If no accepting state is reachable from the start state, the language is empty.  This is a graph-reachability question, and depth-first search (DFS) answers it.  Treat the NFA's transition graph as a directed graph and search for any accepting node.  Stop as soon as you find one.

> *Adapted from [`empty.py`](https://github.com/chuckallison/foundations-of-computing/blob/main/code/empty.py) in *Foundations of Computing* by Chuck Allison (Fresh Sources, Inc.), used under the [MIT License](https://github.com/chuckallison/foundations-of-computing/blob/main/LICENSE).*

<!-- run: id=cs374-liascript-automata-day2-12 viz=env -->
```python
# Is the language of an NFA empty?
# Empty iff no accepting state is reachable from the start state.
# Algorithm: DFS treating the transition graph as a directed graph.
# Adapted from Allison, Figure 2-9.

def language_is_empty(nfa):
    """Return True if no accepting state is reachable from start."""
    graph = {}
    for (src, _sym), dests in nfa["delta"].items():
        graph.setdefault(src, set()).update(dests)

    visited, stack = set(), list(nfa["start"])
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        if node in nfa["accept"]:
            return False     # accepting state found: NOT empty
        for neighbor in graph.get(node, set()):
            if neighbor not in visited:
                stack.append(neighbor)
    return True              # no accepting state reachable: IS empty

# Test 1: ends-in-ab NFA, language is NOT empty
ENDS_IN_AB = {
    "start":  frozenset({"q0"}),
    "accept": frozenset({"q2"}),
    "delta": {
        ("q0","a"): frozenset({"q0","q1"}),
        ("q0","b"): frozenset({"q0"}),
        ("q1","b"): frozenset({"q2"}),
    },
}
# Test 2: accepting state is unreachable, language IS empty
DEAD_ACCEPT = {
    "start":  frozenset({"s0"}),
    "accept": frozenset({"s2"}),
    "delta":  {("s0","a"): frozenset({"s1"})},
}
# Test 3: start state IS an accepting state, language contains the empty string
ACCEPTS_EPSILON = {
    "start":  frozenset({"q0"}),
    "accept": frozenset({"q0"}),
    "delta":  {},
}
print(f"ends-in-ab empty?      {language_is_empty(ENDS_IN_AB)}")
print(f"dead-accept empty?     {language_is_empty(DEAD_ACCEPT)}")
print(f"accepts-epsilon empty? {language_is_empty(ACCEPTS_EPSILON)}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-12) <!-- code-viz link -->

**CTQ M6.1** The DFS ignores *which symbol* labels each transition; it treats the NFA as a plain directed graph.  Why is this correct for the emptiness question?  What would need to change if we also wanted to find a *witness string* (the shortest string accepted)?

**CTQ M6.2** Replace the DFS stack with a `collections.deque` (breadth-first search, or BFS).  Does the emptiness answer change?  What does change, and when would BFS be preferable for finding a witness string?

**CTQ M6.3** Construct an NFA with 10 states whose language is empty.  Describe its structure in one sentence: what makes every accepting state unreachable?

---

## Model 7: Binary Addition as a Carry-State Machine

A finite automaton can compute, not only accept or reject, if it produces output on each transition instead of a single yes/no verdict at the end.  A machine that does this is a **Mealy machine**.  Binary addition fits this model well: the carry from one column is exactly one bit of state, so a 2-state machine adds numbers of any length.  Each step reads a pair of bits, outputs a sum bit, and moves to the next carry state.  Two $n$-bit numbers take $n$ steps.

> *Adapted from [`binadd.py`](https://github.com/chuckallison/foundations-of-computing/blob/main/code/binadd.py) in *Foundations of Computing* by Chuck Allison (Fresh Sources, Inc.), used under the [MIT License](https://github.com/chuckallison/foundations-of-computing/blob/main/LICENSE).*

<!-- run: id=cs374-liascript-automata-day2-13 viz=env -->
```python
# Binary addition via a 2-state carry automaton (Mealy machine).
# State  = carry-in bit (0 or 1).
# Input  = pair of bits from each operand, least-significant bit first.
# Output = sum bit for this position.
# Adapted from Allison, Figure 2-42.

def binary_add(x: int, y: int) -> int:
    def to_lsb(n):
        if n == 0: return [0]
        bits = []
        while n:
            bits.append(n & 1)
            n >>= 1
        return bits   # least-significant bit first

    a, b = to_lsb(x), to_lsb(y)
    length = max(len(a), len(b))
    a += [0] * (length - len(a))
    b += [0] * (length - len(b))

    carry = 0       # machine state
    result_bits = []
    for ba, bb in zip(a, b):
        total = ba + bb + carry
        result_bits.append(total % 2)   # output bit
        carry = total // 2              # next state
    if carry:
        result_bits.append(1)

    return sum(bit * (2**i) for i, bit in enumerate(result_bits))

print("=== Carry-state binary adder ===")
pairs = [(0,0),(1,0),(3,5),(7,1),(13,9),(255,1),(100,156)]
all_pass = True
for x, y in pairs:
    got = binary_add(x, y)
    ok  = (got == x + y)
    all_pass = all_pass and ok
    print(f"  {'PASS' if ok else 'FAIL'}  {x:3} + {y:3} = {got:4}  (expected {x+y})")
print(f"\nAll tests passed: {all_pass}")

print("\n=== Carry-state trace: 13 + 9 ===")
a_bits = [1,0,1,1]; b_bits = [1,0,0,1]; carry = 0
for i,(ba,bb) in enumerate(zip(a_bits, b_bits)):
    carry_in = carry
    total = ba + bb + carry_in
    out   = total % 2; carry = total // 2
    print(f"  col {i}: ({ba}+{bb}+carry_in={carry_in}) -> sum_bit={out}, carry_out={carry}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-automata-day2-13) <!-- code-viz link -->

**CTQ M7.1** The `carry` variable is the machine's only state and takes exactly two values.  Draw the Mealy machine: two nodes (labeled 0 and 1) with arrows labeled `(bit_a, bit_b) / sum_bit`.  How many arrows does the complete diagram have?

**CTQ M7.2** The machine handles numbers of any length using exactly 2 states.  What would change (in the *number of states*, not the implementation) if you extended the machine to base-10 addition?

**CTQ M7.3** The machine processes bits least-significant first, which is natural for carry propagation.  Redesign it to process most-significant first.  What additional data structure do you need, and why?

---

## Practice: Allison Readings 2.1 and 2.2

A DFA accepting binary strings representing multiples of 3 needs at minimum:

[(X)] 3 states, one per remainder mod 3
[( )] 4 states
[( )] 2 states (even/odd)
[( )] Infinitely many states (since there are infinitely many multiples of 3)

Which of the following languages has NO finite automaton that recognizes it?

[( )] Strings over {a,b} with an even number of `a`s
[( )] Strings over {a,b} ending with `bb`
[(X)] Strings over {a,b} with equal numbers of `a`s and `b`s
[( )] Strings over {a,b} not containing `aa` as a substring

An NFA with 5 states is converted to a DFA via the subset construction.  The DFA has at most:

[( )] 5 states
[( )] 10 states
[(X)] 32 states, one per subset of the 5 NFA states
[( )] 25 states

1.  *Divisibility DFA.* Draw a DFA over $\{0,1\}$ that accepts binary numbers divisible by 3.  Label each state with the remainder it represents.  Verify on: `0` (0), `11` (3), `110` (6), `101` (5).

2.  *Substring DFA.* Construct a DFA over $\{a,b\}$ that accepts strings containing both `aa` and `bb` as substrings.  How many states?  Label each with the combination it tracks (neither, only-aa, only-bb, both).

3.  *NFA for union.*  Draw an NFA for "strings over $\{a,b\}$ containing `ab` or `ba`."  Use nondeterminism to keep the state count low.  Then implement it in the dict format from Model 3 and test on `ab`, `ba`, `aaa`, `bbb`, `abba`.

4.  *Subset construction by hand.*  Apply the subset construction to: states $\{0,1,2\}$, start $\{0\}$, accept $\{2\}$, $\delta(0,a)=\{0,1\}$, $\delta(0,b)=\{0\}$, $\delta(1,b)=\{2\}$. List all DFA states (as subsets) and their transitions.  How many DFA states result?

---

## Reflection Prompt

In your notebook: a DFA's whole intelligence is choosing what little to remember (one parity bit, the last two characters).  Describe one situation in your own studying or work where deliberately remembering *less*, but the right less, made you more effective.  Also: the NFA/DFA equivalence says that nondeterminism is "free" at the cost of state explosion.  Does this idea appear elsewhere in computer science, as a conceptually clean but potentially expensive algorithm that compiles into a deterministic one?

---

## 5.  Further Reading

- Douglas Thain.  *Introduction to Compilers and Language Design*, Chapter 3.
- Michael Sipser.  *Introduction to the Theory of Computation*, Chapter 1.
- Russ Cox.  "Regular Expression Matching Can Be Simple And Fast" (online): Thompson's construction in production.
- [FSM Simulator](https://ivanzuzak.info/noam/webapps/fsm_simulator/): enter or draw a DFA, NFA, or ε-NFA and step it one input symbol at a time, watching the set of active states.  It writes ε as `$`.
- [FSM2Regex](https://ivanzuzak.info/noam/webapps/fsm2regex/): converts a regular expression to an automaton and an automaton back to a regular expression.
- [Automata Studio](https://reyescarlata0.github.io/automata-studio/): runs the subset construction on an NFA and prints the full subset table, then minimizes the resulting DFA round by round.  Use it to check a table you have already built by hand.

---

Up next: the *Tokens and Scanning* activity turns this machinery into a working lexer, and these constructions are the heart of the NFA Simulator lab.

# Answer Key

Work the models above with your team before reading these.  Each one answers a Critical Thinking Question the session poses.  Seeing the answer first turns the exercise into transcription.

### Worked Example: subset construction, worked to completion

Here is the NFA for "ends in `ba`" (CTQ 2's machine, built the easy way, with nondeterminism).  State `q0` loops on everything and guesses when to start matching:

![NFA for strings over a and b that end in ba. Three states: q0, q1, and q2. The start state is q0, and the only accepting state is q2. Transitions: q0 on a or b loops back to q0, q0 on b also goes to q1, q1 on a goes to q2. q2 has no outgoing transitions.](../../files/dotty/nfa_ends_in_ba.svg)

`q0` on `b` has two choices: stay in `q0` or move to `q1`.  That is the nondeterminism.  Subset construction removes it by making each DFA state a *set* of NFA states, "all the places the NFA could be right now."

Start from `{q0}` and repeatedly compute where each symbol leads:

| DFA state (set) | on `b` | on `a` | accepting? |
|---|---|---|---|
| `A = {q0}` | `{q0, q1}` = **B** | `{q0}` = A | no |
| `B = {q0, q1}` | `{q0, q1}` = B | `{q0, q2}` = **C** | no |
| `C = {q0, q2}` | `{q0, q1}` = B | `{q0}` = A | **yes** (contains `q2`) |

Here is the DFA the table describes:

![DFA built by subset construction from the ends-in-ba NFA. Three states: A, the set containing q0; B, the set containing q0 and q1; and C, the set containing q0 and q2. The start state is A, and the only accepting state is C. Transitions: A on b goes to B, A on a stays in A, B on b stays in B, B on a goes to C, C on b goes to B, C on a goes to A.](../../files/dotty/subset_dfa_ends_in_ba.svg)

No new sets appear, so the construction is done: **three DFA states**, from three NFA states.  Read the meaning off the sets: `A` = "have not just seen a `b`", `B` = "just saw a `b`, so an `a` would finish", `C` = "just finished a `ba`".  That is exactly the "what does each state remember?" answer CTQ 2 asks for, and you did not have to guess it.  The algorithm produced it.

> Subset construction can blow up: $n$ NFA states admit up to $2^n$ subsets.  Here we got 3 instead of 8 because most subsets were unreachable, which is the usual outcome in practice.

### Worked Example: DFA → regex by state elimination, two orders

This is Exercise 6.  Add $s \xrightarrow{\varepsilon} P$ and $P \xrightarrow{\varepsilon} f$.  The arrows are $P \xrightarrow{b} P$, $P \xrightarrow{a} Q$, $Q \xrightarrow{a} Q$, $Q \xrightarrow{b} P$.

**Order 1: eliminate $Q$, then $P$.**

- Eliminate $Q$ (loop `a`; in from $P$ on `a`; out to $P$ on `b`).  The only pair is $(P, P)$: $R'_{PP} = b \mid a\,a^*\,b$.
- Eliminate $P$ (loop $b \mid aa^*b$; in from $s$ on ε; out to $f$ on ε): $R'_{sf} = (b \mid aa^*b)^*$.

**Order 2: eliminate $P$, then $Q$.**

- Eliminate $P$ (loop `b`; in from $s$ on ε and from $Q$ on `b`; out to $Q$ on `a` and to $f$ on ε).  Four pairs:
  - $(s, Q)$: $b^*a$.
  - $(s, f)$: $b^*$.
  - $(Q, Q)$: the direct loop `a`, plus $b\,b^*\,a$, so $a \mid bb^*a$.
  - $(Q, f)$: $b\,b^*$.
- Eliminate $Q$ (loop $a \mid bb^*a$; in from $s$ on $b^*a$; out to $f$ on $bb^*$).  The direct $s \to f$ arrow is $b^*$, so

  $R'_{sf} = b^* \mid b^*a\,(a \mid bb^*a)^*\,bb^*$.

Both denote "empty, or ends in `b`."  Order 1 is shorter because $Q$ had a single arrow in and a single arrow out, so eliminating it first created only one new arrow; eliminating a state with many neighbors first makes many arrows and a longer regex.  A useful habit: eliminate the state with the fewest (in-arrows × out-arrows) first.

### Worked Example: Thompson's construction on `(x|y)*z`

Thompson's construction builds an NFA from a regex one operator at a time.  Every operator has one fixed gadget, and you glue the gadgets together.  Each fragment has exactly one start and one accepting state, which is what makes the gluing work.  Using `ε` for the empty transition:

**1.  Literals.** `x`, `y`, and `z` are each a two-state fragment:

![Three separate Thompson fragments. Fragment for x: start state 1 goes to accepting state 2 on x. Fragment for y: start state 3 goes to accepting state 4 on y. Fragment for z: start state 9 goes to accepting state 10 on z.](../../files/dotty/thompson_xyz_literals.svg)

**2.  Alternation `x|y`.**  Add a new start and a new accept, with `ε` branches into each side and `ε` exits out:

![Thompson fragment for x or y. New start state 5 has dashed epsilon arrows to 1 and 3. 1 goes to 2 on x, and 3 goes to 4 on y. 2 and 4 have dashed epsilon arrows to the new accepting state 6.](../../files/dotty/thompson_x_or_y.svg)

**3.  Star `(x|y)*`.**  Wrap it: `ε` to skip entirely, and `ε` from the old accept back to the old start to repeat:

![Thompson fragment for the star of x or y. New start state 7 has dashed epsilon arrows to 5 and to the new accepting state 8. Inside, 5 has dashed epsilon arrows to 1 and 3, 1 goes to 2 on x, 3 goes to 4 on y, and 2 and 4 have dashed epsilon arrows to 6. 6 has dashed epsilon arrows back to 5 and on to 8.](../../files/dotty/thompson_x_or_y_star.svg)

The outer `ε` from `7` straight to `8` is what makes zero repetitions legal.  The back edge from `6` to `5` is what makes many legal.

**4.  Concatenation `(x|y)*` then `z`.**  Join with an `ε` from the star's accept to `z`'s start:

![Complete ten-state Thompson NFA for the star of x or y, followed by z. The start state is 7, and the only accepting state is 10. 7 has dashed epsilon arrows to 5 and 8. 5 has dashed epsilon arrows to 1 and 3. 1 goes to 2 on x, 3 goes to 4 on y, and 2 and 4 have dashed epsilon arrows to 6. 6 has dashed epsilon arrows to 5 and 8. 8 has a dashed epsilon arrow to 9, and 9 goes to 10 on z.](../../files/dotty/thompson_x_or_y_star_z.svg)

Ten states, and every one of them is forced, no creativity anywhere.  That mechanical quality is the point: it is why a program can do this.  Count the `ε` transitions and notice how many are pure bookkeeping.  A real implementation usually removes them afterward with an ε-closure pass.


---

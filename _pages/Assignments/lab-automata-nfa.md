---
layout: assignment
permalink: /Assignments/AutomataNFA
title: "CS374: Principles of Programming Languages - Lab: NFA Simulator and Thompson's Construction"

info:
  coursenum: CS374
  purpose: "To extend a general simulator to nondeterministic finite automata (NFAs) with ε-moves, design an NFA of your own, and build Thompson's construction once by hand."
  tilt:
    task: "Individually or with a partner, extend your DFA lab simulator to NFAs with ε-moves, design one NFA, and build one Thompson's construction NFA by hand."
    criteria: "I grade a correct NFA simulator that handles ε-moves and cycles, one annotated NFA design that uses nondeterminism, and the by-hand Thompson construction.  The rubric below breaks this down in full."
  points: 8
  goals:
    - To implement a general NFA simulator over machine definitions loaded from JSON
    - To design one NFA for a specified language and encode it as data
    - To build a Thompson's construction NFA by hand
  rubric:
    - weight: 63.5
      description: "NFA Simulation and Design (Goals 1, 2)"
      preemerging: The NFA simulator is missing, or fails to compute epsilon-closures correctly
      beginning: The NFA simulator runs but produces incorrect results on several machines because of epsilon-closure errors or incorrect powerset tracking
      progressing: The NFA simulator passes the provided test cases but would fail on machines with epsilon cycles, or the designed NFA does not actually use nondeterminism
      proficient: A correct NFA simulator computes epsilon-closures with cycle detection, tracks the set of active states, and passes all provided test machines plus the designed NFA with traced execution paths
    - weight: 31.5
      description: "By-Hand Construction (Goal 3)"
      preemerging: The Thompson construction is not attempted, or is fundamentally incorrect
      beginning: The NFA for a(b|c)* is attempted but contains significant errors, such as a wrong or missing operator rule
      progressing: The NFA for a(b|c)* follows the rules with minor errors, such as a missing or misdirected epsilon arrow or an unnumbered state
      proficient: The finished Thompson NFA for a(b|c)* is correct, with every state numbered, every epsilon arrow marked, and the start and accepting states identified
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Finite Automata, Day 2: Nondeterminism and Equivalence"
      rlink: "Activities/liascript-automata-day2.md"
      liapage: true
    - rtitle: "FSM Simulator (step a DFA, NFA, or epsilon-NFA one symbol at a time; it writes epsilon as $)"
      rlink: "https://ivanzuzak.info/noam/webapps/fsm_simulator/"
    - rtitle: "FSM2Regex (convert a regular expression to an automaton and back)"
      rlink: "https://ivanzuzak.info/noam/webapps/fsm2regex/"

tags:
  - automata
  - theory
  - languages
  - lab

---

This lab continues the DFA lab: you extend the simulator you built there to NFAs with ε-moves, design one NFA of your own, and build Thompson's construction once by hand.  Below, Part 2 is code and Part 3 is paper work; the numbers continue from the DFA lab.

- **Build:** `nfa_move`, `run_nfa`, and `eps_closure` in your DFA lab `simulator.py`, plus one designed machine file.
- **Hand in:** a ZIP with the Python files, the machine files, and `writeup.md` (see Deliverables).
- **Run and test:** `python3 simulator.py <machine.json> <string> [--trace]`, plus one-line checks.  Every run below is a test your code must pass.
- **Graded on:** the Part 2 NFA simulator and design and the Part 3 Thompson NFA (weights 63.5/31.5 on this page).

> **Time budget.** About 2 to 3 hours: Part 2 about 1.5 to 2, and the Part 3 Thompson construction and write-up about 1.  It needs the DFA lab simulator running first.

> **If your DFA simulator does not run yet.** Rerun its checks until the good file passes silently and both bad files raise; this lab needs a working loader and `main`.  Bring a traceback to office hours if you are stuck.

**Pair policy.**  You may work in pairs or alone.  A pair can share one screen, or split the halves and review each other's work.  Both partners submit the same ZIP, name each other in the writeup, and earn the same grade.  This lab needs no individual-work certification.  The reflection asks who did what instead.

---

## Background in the Class Notes

The class notes cover every idea this lab uses.  Read the [day-two activity](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#3) before Part 2: NFAs, sets, move-then-close, ε-closure, Thompson's.  Stuck on a helper?  The activity teaches it; office hours unstick you.

---

## Part 2: NFA Simulation and Design

### Step 2.1: Read the NFA Machine Format

For an NFA, `delta` maps `"state,symbol"` keys to lists of targets.  `"eps"` marks an ε-move (no input read; keep it out of `alphabet`).  Any number of targets per symbol, including none.

Part of an NFA as a diagram and JSON (no accepting states shown):

![NFA fragment diagram; transitions match the JSON below.]({{ site.baseurl }}/files/dotty/lab_nfa_fragment.svg)

```json
"delta": {
  "q0,a": ["q0", "q1"],
  "q0,eps": ["q2"],
  "q1,b": ["q2"]
}
```

Your DFA lab loader already checks both `delta` shapes against this contract:

| Input | Check |
|-------|-------|
| `delta` key | `"state,symbol"`: state half declared; symbol half in alphabet or `eps` |
| `delta` value | a list of declared states; any number of targets, including none |
| missing key | no arrow: read with `.get(key, [])` |

The two `a` arrows out of `q0` are the nondeterminism; no arrow means no key.  Before writing NFA code, encode this ends-in-`ab` NFA ([class-notes trace of `aab`](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#12)); Step 2.2 checks your `run_nfa` against it.

![NFA diagram for ends-in-ab; transitions match the table above.]({{ site.baseurl }}/files/dotty/example_nfa_ends_in_ab.svg)

| state | on `a` | on `b` |
|---|---|---|
| q0 | {q0, q1} | {q0} |
| q1 | ∅ | {q2} |
| q2 | ∅ | ∅ |

A key reads as "from `q0` on `a`, go to `q0` or `q1`", and the machine sits in a set of states (`set`, `.update`, `in`, `sorted`, `frozenset`; [NFA example](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#10) and [set examples](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#11)).

**Build:** `machines/ends_in_ab_nfa.json` (a test file).  Run `python3 -c "import simulator; simulator.load_machine('machines/ends_in_ab_nfa.json')"`

> **Do this.** Start from the JSON below (`"q0,a"` is the `{q0, q1}` cell, done for you); add one key per other non-empty cell (∅ gets no key); run the loader command.  Silence means the file passed, and the NFA branch of your loader with it.

```json
{
  "states": ["q0", "q1", "q2"],
  "alphabet": ["a", "b"],
  "start": "q0",
  "accept": ["q2"],
  "delta": {
    "q0,a": ["q0", "q1"]
  }
}
```

> **If it fails.**  A `MachineError` about a symbol such as `'a"'` or `' b'` means a stray quote or space inside a key: each key is exactly state, comma, symbol, no spaces.  The finished file has three keys.

### Step 2.2: Write `run_nfa` Without ε-Moves

Get the set of states working first, on a machine with no ε-moves ([class-notes trace of `aab`](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#12)).

**Build / run:** `nfa_move` and `run_nfa` in `simulator.py`, below `run_dfa` and above `main`.  `run_nfa` has the same shape as your `run_dfa`, with a set of states where `run_dfa` had one; the trace prints stay as shown.

**One move is a union.** Every active state moves, and the next set keeps everything any of them can reach ([class-notes rule](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#12)).  Here is `{q0, q1}` reading `b`:

```text
active state     lookup                 targets
    q0     --->  "q0,b": ["q0"]   --->    q0  \
                                                union: {q0, q2}
    q1     --->  "q1,b": ["q2"]   --->    q2  /
```

Neither result can be dropped: keep only one state's targets and the machine strands, or never reaches `q2`.

```python
def nfa_move(machine, active, symbol):
    """Return every state reachable from active on one symbol."""
    ...
```

The NFA's acceptance rule: the string is in the language if at least one guess worked.

```python
def run_nfa(machine, s, trace=False):
    """Run the NFA on the string s.  Return True to accept, False to reject."""
    if trace:
        print(f"start: {sorted(active)}")
    for symbol in s:
        ...
        if trace:
            print(f"read {symbol} -> {sorted(active)}")
    ...
```

No special cases: an empty active set stays empty and rejects, and an out-of-alphabet symbol has no key so it empties the set too.  Run the whole program (`main` already calls `run_nfa` when `is_nfa` returns true):

```bash
python3 simulator.py machines/ends_in_ab_nfa.json aab --trace
python3 simulator.py machines/ends_in_ab_nfa.json aba
python3 simulator.py machines/ends_in_ab_nfa.json ""
```

> **You should see.** The same active sets as the class notes' trace of `aab`, and then two rejects:
```text
start: ['q0']
read a -> ['q0', 'q1']
read a -> ['q0', 'q1']
read b -> ['q0', 'q2']
accept
reject
reject
```

### Step 2.3: Add ε-Moves

Your `run_nfa` never takes an ε-move: it reads no input.  Watch it fail on [`ab?` from the class notes](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#12), an `a` optionally followed by a `b`.

```text
q0 --a--> q1 --b--> q2 (accepts)
           \        ^
            `---ε---'
```

**Build / run:** `machines/ab_optional.json` and `machines/eps_cycle.json`; `eps_closure` in `simulator.py`, below `run_nfa`; and two changed lines in `run_nfa`.

Save this as `machines/ab_optional.json`:

```json
{"states": ["q0", "q1", "q2"], "alphabet": ["a", "b"], "start": "q0", "accept": ["q2"],
 "delta": {"q0,a": ["q1"], "q1,b": ["q2"], "q1,eps": ["q2"]}}
```

```bash
python3 simulator.py machines/ab_optional.json a --trace
```

> **You should see this wrong answer.**  The machine should accept `a`, but the active set stops at `q1` instead of the correct `{q1, q2}`.
```text
start: ['q0']
read a -> ['q1']
reject
```

> **If it fails.**  A `MachineError` that mentions `eps` means your loader rejects `eps` as an unknown symbol.  Allow it for NFAs in `check_nfa_delta` (DFA lab, Step 1.2).

**Follow the free moves (`eps_closure`).** An ε-arrow is stored like any other arrow, with `eps` as the symbol; `eps` stays out of `alphabet`.  One lookup is not enough, because free moves chain:

```text
q0 --ε--> q1 --ε--> q2
```

If the machine can be in `q0`, it can also be in `q1`, and so in `q2`: look up each new state too.  Arrows can lead back, so remember what you already found or a cycle runs forever.

```python
def eps_closure(machine, states):
    """Return every state reachable from states by ε-moves alone, as a frozenset."""
    ...
```

Now test the hard case, a cycle.  Save this as `machines/eps_cycle.json`:

```json
{"states": ["q0", "q1", "q2"], "alphabet": ["a"], "start": "q0", "accept": ["q2"],
 "delta": {"q0,eps": ["q1"], "q1,eps": ["q2"], "q2,eps": ["q0"]}}
```

```bash
python3 -c "import simulator as s; m = s.load_machine('machines/eps_cycle.json'); print(sorted(s.eps_closure(m, {'q0'})))"
```

> **You should see.** `['q0', 'q1', 'q2']`.  One `while` pass per line: taking `q0` finds `q1`, taking `q1` finds `q2`, taking `q2` finds only `q0`, which is already in the closure.  A state with no ε-arrows closes to itself, as the `ab` machine runs below will confirm.

> **If it fails.**  The command never finishes: the `if` check is missing, so the cycle runs forever.  Press Ctrl+C to stop it.  Only `['q0']`: new states are not going onto the frontier.

**Close after each move, and at the start.** Free moves can happen at any time, so the active set must always include them ([the *move, then ε-close* rule](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md#12)).  Change the loop of `run_nfa`, then run all three:

```bash
python3 simulator.py machines/ab_optional.json a --trace
python3 simulator.py machines/ab_optional.json ab --trace
python3 simulator.py machines/ab_optional.json abb
```

> **You should see.** Both traces accept, and `abb` is rejected:
```text
start: ['q0']
read a -> ['q1', 'q2']
accept
start: ['q0']
read a -> ['q1', 'q2']
read b -> ['q2']
accept
reject
```

*Close at the start.*  The machine can also take free moves before it reads anything: the cycle machine should accept the empty string, but the loop never runs on `""`, so nothing has closed the start state yet.  Change the first line of `run_nfa` so that `active` starts as the `eps_closure` of the set holding the start state, then run the cycle machine and rerun the no-ε machine to confirm nothing broke:

```bash
python3 simulator.py machines/eps_cycle.json ""
python3 simulator.py machines/eps_cycle.json a
python3 simulator.py machines/ends_in_ab_nfa.json aab --trace
```

> **You should see.** `accept`, then `reject`, then the same `aab` trace as Step 2.2 (`a` has no arrow anywhere, and the no-ε trace is unchanged).

### Step 2.4: Design the Contains-aa NFA

An NFA can guess: here the guess is "the `aa` starts here."

> **Do this.** Design an NFA for **Contains aa**; encode it as `machines/contains_aa.json`; test four accepts and four rejects, recorded in `writeup.md`; include the `--trace` output for one accepted string.

Worked example: `"baaab"` accepts, `"ababab"` rejects.  Hint: the start state loops on every symbol until the guess, a chain spells out `aa`, and the accept state loops after it appears.  Your design must use nondeterminism; a DFA in disguise does not count.

**Build / run:** `machines/contains_aa.json`, plus a `writeup.md` heading with test strings and one `--trace` output.  No Python changes.  Run the two commands below, then your own eight.

Start from this skeleton (`q0` has not yet guessed, `q1` has read the first `a`, `q2` has seen `aa`); draw the arrows on paper first, then replace the placeholder key with one `"state,symbol"` key per arrow.  Your loader reports a forgotten placeholder, because `"TODO"` is not a declared state:

```json
{
  "states": ["q0", "q1", "q2"],
  "alphabet": ["a", "b"],
  "start": "q0",
  "accept": ["q2"],
  "delta": {
    "TODO,a": ["TODO"]
  }
}
```

> **Watch out.** At least one key should list two or more targets; if every list has one entry and there is no `eps` key, you wrote a DFA in NFA format.

```bash
python3 simulator.py machines/contains_aa.json baaab --trace
python3 simulator.py machines/contains_aa.json ababab
```

> **You should see.** A trace whose active set grows at the guessed `a`, ending in `accept`; and `reject` for `ababab`.  Your state names will differ:
```text
start: ['q0']
read b -> ['q0']
read a -> ['q0', 'q1']
read a -> ['q0', 'q1', 'q2']
read a -> ['q0', 'q1', 'q2']
read b -> ['q0', 'q2']
accept
```

---

## Part 3: Thompson's Construction by Hand

Part 3 is paper work for your writeup, with no code: Thompson's construction turns a regex into an NFA by fixed rules, joining pieces with ε-arrows.  First see the rules build two small machines, then build one yourself.

Below, `1 -x-> 2` means an arrow from 1 to 2 on `x`.  Number states in creation order, and keep the numbers when you reuse a fragment.

*A single symbol.*  Two new states and one arrow.  The union needs two symbols, so build both:

![Thompson single-symbol rule diagram; arrows listed below.]({{ site.baseurl }}/files/dotty/thompson_rule_symbol.svg)

```text
x:     1 -x-> 2                 start 1, accept 2
y:     3 -y-> 4                 start 3, accept 4
```

*Union.*  A new start with ε-arrows into both fragments, and a new accept with ε-arrows out of both:

![Thompson union rule diagram; arrows listed below.]({{ site.baseurl }}/files/dotty/thompson_rule_union.svg)

```text
x|y:   5 -ε-> 1    5 -ε-> 3     new start 5
       2 -ε-> 6    4 -ε-> 6     new accept 6
```

*Concatenation.*  One ε-arrow from the first accept to the second start, and no new states.  To build `(x|y)z`, join the `z` fragment to the union:

![Thompson concatenation rule diagram; arrow listed below.]({{ site.baseurl }}/files/dotty/thompson_rule_concat.svg)

```text
z:     7 -z-> 8                 start 7, accept 8
(x|y)z: 6 -ε-> 7                start 5, accept 8
```

States 2, 4, and 6 accepted in their own fragments, but now only the outermost does.  Here is the finished machine:

![Finished Thompson NFA for (x|y)z; arrows listed above.]({{ site.baseurl }}/files/dotty/thompson_xy_z.svg)

*Star.*  A new start, a new accept, and four ε-arrows: enter, stop, repeat, and straight past for zero.  To build `(ab)*`, first make `ab`, then wrap it:

![Thompson star rule diagram; arrows listed below.]({{ site.baseurl }}/files/dotty/thompson_rule_star.svg)

```text
a:     1 -a-> 2                 start 1, accept 2
b:     3 -b-> 4                 start 3, accept 4
ab:    2 -ε-> 3                 start 1, accept 4
(ab)*: 5 -ε-> 1                 enter
       4 -ε-> 6                 stop
       4 -ε-> 1                 go around again
       5 -ε-> 6                 zero times            start 5, accept 6
```

![Finished Thompson NFA for (ab)*; arrows listed above.]({{ site.baseurl }}/files/dotty/thompson_ab_star.svg)

### Step 3.1: Build `a(b|c)*`

**You write (in `writeup.md` under a `## Part 3: Thompson's Construction` heading):** the finished NFA for `a(b|c)*`, either as a drawing or as a list of arrows in the form above.  No code.

> **Do this.** Apply Thompson's construction to `a(b|c)*`, working inside out (symbols, union, star, concatenation); number every state, mark every ε-arrow, and name the start and accepting states.

---

## Deliverables

Submit a ZIP that contains the files below.  List your Python version in the writeup so I can reproduce your results.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `simulator.py` | your DFA lab simulator plus `nfa_move`, `run_nfa`, `eps_closure` | Part 2 |
| `machines/ends_in_ab_nfa.json` | the encoded ends-in-`ab` NFA | Part 2 |
| `machines/ab_optional.json`, `machines/eps_cycle.json` | test machines for ε-moves | Part 2 |
| `machines/contains_aa.json` | your designed NFA | Part 2 |
| `writeup.md` | your DFA lab writeup plus test strings and one trace for `contains_aa`, and your Thompson NFA for `a(b|c)*` | Parts 2 and 3 |

---

## Reflection Prompts

- In the DFA lab (Part 0) you converted an NFA to a DFA, and in Part 3 you built an NFA from a regular expression by following rules.  Compare the two tasks: which took more judgment, and why?
- If you worked in a pair, who did what?  Name one thing your partner caught that you would have missed.  If you worked alone, say so.

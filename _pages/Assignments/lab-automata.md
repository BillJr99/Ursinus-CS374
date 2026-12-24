---
layout: assignment
permalink: /Assignments/Automata
title: "CS374: Principles of Programming Languages - Lab: Finite Automata Simulators"

info:
  coursenum: CS374
  purpose: "To build general simulators for deterministic finite automata (DFAs) and nondeterministic finite automata (NFAs) that read machine definitions from data files, so the theory beneath every lexer becomes a program you can run, and to build Thompson's construction once by hand."
  tilt:
    task: "Individually or with a partner, build DFA and NFA simulators that read machines from JSON, design one machine of each kind, and build one Thompson's construction NFA by hand."
    criteria: "I grade correct simulators that handle the stated edge cases, two annotated machine designs, and a by-hand Thompson construction.  The rubric below breaks this down in full."
  points: 15
  goals:
    - To implement general DFA and NFA simulators over machine definitions loaded from JSON
    - To design one DFA and one NFA for specified languages and encode them as data
    - To trace a small subset construction and build a Thompson's construction NFA by hand
    - To connect automata to the regular expressions and lexer of the surrounding course
  rubric:
    - weight: 10
      description: "Part 0: Before You Start - Regular Expressions and Finite Automata"
      preemerging: Neither the regular expression nor the NFA is attempted
      beginning: A regular expression is written but no NFA is drawn, or the subset construction is not started
      progressing: A regex and a matching NFA are given and the subset construction is begun, but it stalls without the stalling step identified, or no accepted string is named
      proficient: A regular expression for a token class of your choice is given with an NFA that accepts the same language; a small NFA is converted to a DFA by hand over two or three input symbols; one string the DFA accepts is named; and if the state set stopped being obvious, that exact step is marked
    - weight: 36
      description: "DFA Simulation and Design (Goals 1, 2)"
      preemerging: The DFA simulator fails to run, or fails most provided machines because of major structural errors
      beginning: The DFA simulator runs but fails several test cases because of minor issues such as incorrect transition lookups or missing alphabet validation
      progressing: The DFA simulator passes the provided test cases but mishandles edge cases such as the empty string or symbols outside the alphabet, or the designed DFA lacks state annotations
      proficient: A correct DFA simulator passes all provided test machines, handles the empty string and out-of-alphabet symbols deliberately, supports trace mode, and runs the designed DFA with documented state meanings and passing tests
    - weight: 36
      description: "NFA Simulation and Design (Goals 1, 2)"
      preemerging: The NFA simulator is missing, or fails to compute epsilon-closures correctly
      beginning: The NFA simulator runs but produces incorrect results on several machines because of epsilon-closure errors or incorrect powerset tracking
      progressing: The NFA simulator passes the provided test cases but would fail on machines with epsilon cycles, or the designed NFA does not actually use nondeterminism
      proficient: A correct NFA simulator computes epsilon-closures with cycle detection, tracks the set of active states, and passes all provided test machines plus the designed NFA with traced execution paths
    - weight: 18
      description: "By-Hand Constructions (Goals 3, 4)"
      preemerging: The Thompson construction is not attempted, or is fundamentally incorrect
      beginning: The NFA for a(b|c)* is attempted but contains significant errors, such as a wrong or missing operator rule
      progressing: The NFA for a(b|c)* follows the rules with minor errors, such as a missing or misdirected epsilon arrow or an unnumbered state
      proficient: The finished Thompson NFA for a(b|c)* is correct, with every state numbered, every epsilon arrow marked, and the start and accepting states identified
  readings:
    - rtitle: "Finite Automata Activity"
      rlink: "Activities/liascript-automata.md"
      liapage: true
    - rtitle: "Grammars and the Chomsky Hierarchy Activity"
      rlink: "Activities/liascript-grammars.md"
      liapage: true
    - rtitle: "FSM Simulator (step a DFA, NFA, or epsilon-NFA one symbol at a time; it writes epsilon as $)"
      rlink: "https://ivanzuzak.info/noam/webapps/fsm_simulator/"
    - rtitle: "FSM2Regex (convert a regular expression to an automaton and back)"
      rlink: "https://ivanzuzak.info/noam/webapps/fsm2regex/"
    - rtitle: "Automata Studio (NFA to DFA by subset construction with the full subset table, and DFA minimization)"
      rlink: "https://reyescarlata0.github.io/automata-studio/"

tags:
  - automata
  - theory
  - languages
  - lab

---

In this lab you turn the class automata into **programs**: a DFA simulator and an NFA simulator that read machines from JSON files.  Parts 0 and 3 are paper work; Parts 1 and 2 are code.

- **Build:** `dfa_core.py`, then `simulator.py` (loader, `run_dfa`, `run_nfa`, `eps_closure`), plus two designed machine files.
- **Hand in:** a ZIP with the two Python files, the machine files, and `writeup.md` (see Deliverables).
- **Run and test:** `python3 simulator.py <machine.json> <string> [--trace]`, plus one-line checks.
- **Graded on:** the Part 0 paper work, the Parts 1 and 2 simulators and designs, and the Part 3 Thompson NFA (weights 10/36/36/18 on this page).

**Pair policy.**  You may work in pairs or alone.  A pair can share one screen, or split the halves and review each other's work.  Both partners submit the same ZIP, name each other in the writeup, and earn the same grade.  This lab needs no individual-work certification.  The reflection asks who did what instead.

---

## Background in the Class Notes

The class notes cover every idea this lab uses.  Read these before Part 0, and come back when a step points to one: [Python for Language Work]({{ site.baseurl }}/Tutorials/PythonForLanguageWork); the [automata activity](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata.md#5); and the [day-two activity](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#3).

---

## Part 0: Before You Start - Regular Expressions and Finite Automata

Do this part on paper before you write any code; you may do it alone.  A regex and a finite automaton describe the same strings; building both for one language shows they agree.

### Step 0.1: Write a Regular Expression and a Matching NFA

**You write (on paper, then in `writeup.md` under a `## Part 0` heading):** a regular expression, a drawn NFA, and four test strings.  No code.

*Example.*  An identifier is a letter followed by letters or digits (`L` a letter, `D` a digit): the regex is `L(L|D)*`, with this NFA:

![NFA diagram for identifiers; states and arrows match the regex above.]({{ site.baseurl }}/files/dotty/lab_identifier_nfa.svg)

On `x1` both accept; on `1x` both reject.  Choose a different token class for your own work.

> **Do this.** Pick a token class; write a regex; draw an NFA for the same language (start marked, accepts double-circled); test both on two strings each way.  Regex and NFA must agree on all four.

### Step 0.2: Convert a Small NFA to a DFA by Hand

**You write (on paper, then in `writeup.md` under the same `## Part 0` heading):** a partial subset-construction table and one accepted string.  No code.

The subset construction makes one DFA state per set of NFA states ([worked example](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#16)).

Use this NFA over `{a, b}` for strings whose second-to-last symbol is `a` (start `q0`, accept `q2`, no ε-moves); on each `a`, `q0` may guess that this is the second-to-last symbol:

![NFA diagram for second-to-last-symbol-a; transitions match the table below.]({{ site.baseurl }}/files/dotty/lab_second_to_last_nfa.svg)

| state | on `a` | on `b` |
|---|---|---|
| q0 | {q0, q1} | {q0} |
| q1 | {q2} | {q2} |
| q2 | ∅ | ∅ |

> **Do this.** Copy the NFA and its table (the first row is already worked); continue from `{q0, q1}` until no new sets appear, writing each state as its full set and each cell as the union you took; name one accepted string; circle where it stopped being obvious and write one line about what got hard.

> **Bring to class.** Bring your construction even if it stalled, with the stalling step marked.  A photo of the paper in `writeup.md` is fine.

---

## Set Up

You need Python 3.10 or newer, a terminal, and an editor; nothing to install (standard library only).  If the terminal is new to you, read the [dev environment tutorial]({{ site.baseurl }}/Tutorials/DevEnvironment) and the [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) first.

Check the version (`python3 --version`; try `python` if that is missing):

```bash
python3 --version
```

```text
Python 3.11.4
```

Make the project folder with `machines/` inside it, move into it, and create `writeup.md` (Part 0 work, test strings, Thompson NFA, reflection).  Each machine goes in `machines/` as its own JSON file; the steps say when to create the two Python files:

```bash
mkdir -p cs374-automata/machines
cd cs374-automata
```

| File | What it is |
|------|------------|
| `dfa_core.py`, `simulator.py` | the ten-line runner, then the full simulator |
| `machines/*.json` | one file per machine (provided, broken, and designed) |
| `writeup.md` | Part 0 work, test strings, state annotations, Thompson NFA, reflection |

> **Time budget.** Plan about three hours for Parts 1 and 2 and an hour for Parts 0 and 3; write the reflection as you go.  See the course schedule for the assigned dates, the midpoint check, and the due date.

---

## Part 1: DFA Simulation and Design

### Step 1.1: Read the Machine Format and Encode the Parity Machine

Every machine is a JSON (JavaScript Object Notation) file with these keys:

| Key | Type | Meaning |
|-----|------|---------|
| `states` | list of strings | all state names |
| `alphabet` | list of strings | all input symbols (each a single character) |
| `start` | string | the initial state |
| `accept` | list of strings | the accepting states |
| `delta` | object | transition function |

For a DFA, `delta` is a nested object: `delta[state][symbol]` gives the next state, and every (state, symbol) pair must exist.

Here is the two-state parity machine for "even number of 1s," as a diagram and then as JSON.  In the diagram, the arrow from nowhere marks the start, a double circle marks accept, and each arrow carries its symbol.

![DFA diagram for even parity; transitions match the JSON below.]({{ site.baseurl }}/files/dotty/even_ones.svg)

```json
{
  "states": ["even", "odd"],
  "alphabet": ["0", "1"],
  "start": "even",
  "accept": ["even"],
  "delta": {
    "even": {"0": "even", "1": "odd"},
    "odd":  {"0": "odd",  "1": "even"}
  }
}
```

Save the JSON as `machines/even_ones.json`, then trace both strings by hand before you trust the program:

| String | States visited | Result |
|---|---|---|
| `0110` | even → even → odd → even → even | accept |
| `100` | even → odd → odd → odd | reject |

#### Before You Code: How a DFA Lives in Python

`json.load` turns each JSON object into a dictionary, so `delta[state][symbol]` is two lookups ([walkthrough](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata.md#15)); each part of the file below matches one part of the diagram.

**Build / run:** `machines/even_ones.json` (above) and a new file, `dfa_core.py`.  Run `python3 dfa_core.py 0110` and `python3 dfa_core.py 100`.

The whole file is eleven lines:

```python
import json
import sys

with open("machines/even_ones.json") as f:
    machine = json.load(f)

state = machine["start"]
for symbol in sys.argv[1]:
    state = machine["delta"][state][symbol]

if state in machine["accept"]:
    print("accept")
else:
    print("reject")
```

> **Do this.** Type `dfa_core.py` piece by piece, run both commands above, and **predict** what `python3 dfa_core.py ""` prints, and why.

> **You should see.** `accept`, then `reject`; the empty string prints `accept`, because the loop never runs and the machine stays in the accepting start state.

> **If it fails.** `FileNotFoundError`: wrong folder; `cd` into `cs374-automata`.  `JSONDecodeError`: missing comma or quote.  `IndexError`: no input string.  `KeyError: '2'`: unknown symbol (Step 1.3 adds checks).

Leave `dfa_core.py` as it is; the rest of Part 1 fixes both problems in a new file, `simulator.py`.

### Step 1.2: Write the Loader

A wrong machine file is the most common bug in this lab.  Your loader checks the file once, up front, and reports every problem at the same time.

**Build / run:** `MachineError`, `is_nfa`, three checker helpers, and `load_machine` in a new file, `simulator.py`.  Do not edit `dfa_core.py`.  Run the one check block at the end.

`load_machine(path)` reads the JSON, checks every row of this contract, and raises one `MachineError` listing every problem one per line.  Write one helper per row: each takes the loaded dictionary (only `load_machine` opens files), returns a list of sentences, and never raises.  Word your messages like the output below.

| Input | Check | Message |
|---|---|---|
| start, accept | each is a declared state | `start state 'evn' is not a declared state` |
| DFA delta | every state-symbol pair exists with a declared target | `missing transition for state 'odd' on symbol '1'` |
| NFA delta | each key's state half declared; symbol half in alphabet or `eps`; every target declared | `target 'qx' is not a declared state` |

First save two deliberately broken machines.  `machines/broken.json`: misspelled start and accept states, and no arrow out of `odd` on `1`.

```json
{
  "states": ["even", "odd"],
  "alphabet": ["0", "1"],
  "start": "evn",
  "accept": ["od"],
  "delta": {
    "even": {"0": "even", "1": "odd"},
    "odd":  {"0": "odd"}
  }
}
```

`machines/broken_nfa.json`: an NFA whose `q1` arrow on `a` targets an undeclared state `qx`.

```json
{
  "states": ["q0", "q1", "q2"],
  "alphabet": ["a", "b"],
  "start": "q0",
  "accept": ["q2"],
  "delta": {"q0,a": ["q0", "q1"], "q1,a": ["qx"]}
}
```

Type the skeletons below into `simulator.py`, then write each body from its `# Step` comments.

**`MachineError` and `is_nfa`.**

```python
import json
import sys


class MachineError(Exception):
    """Raised by load_machine with every validation problem listed at once."""


def is_nfa(machine):
    """Return True if machine is an NFA and False if it is a DFA."""
    # Step 1: Look at the values stored in machine["delta"].  A DFA's values
    #         are dictionaries, one row per state.  An NFA's values are lists
    #         of target states (Part 2).
    # Step 2: Return True if at least one of those values is a list, and
    #         False otherwise.
    ...
```

**Check the start and accept states.**

```python
def check_start_and_accept(machine, states):
    """Return a list of error sentences about the start and accept states (empty if none)."""
    # Step 1: Start an empty list, errors.
    # Step 2: If the start state is not in states (the set of declared states),
    #         append an error that names it.
    # Step 3: For each accept state that is not in states, append an error
    #         that names it.
    # Step 4: Return errors.
    ...
```

**Check a DFA's transitions.**

```python
def check_dfa_delta(machine, states, alphabet):
    """Return a list of error sentences about a DFA's delta (empty if none)."""
    # Step 1: Start an empty list, errors.
    # Step 2: For every declared state and every alphabet symbol, the pair must
    #         appear in delta, and its target must be a declared state.  A
    #         missing pair and an undeclared target are two different errors.
    # Step 3: Return errors.
    ...
```

**Check an NFA's transitions.**

```python
def check_nfa_delta(machine, states, alphabet):
    """Return a list of error sentences about an NFA's delta (empty if none)."""
    # Step 1: Start an empty list, errors.
    # Step 2: Check every "state,symbol" key.  Its state half must be declared.
    #         Its symbol half must be in the alphabet or be the word "eps".
    #         Every target in its list must be declared.
    # Step 3: Return errors.
    ...
```

**Integrate the checks into `load_machine`.**

```python
def load_machine(path):
    """Read the JSON machine at path, check it, and return it as a dict.

    Raise one MachineError that lists every problem, one per line.
    """
    # Step 1: Open the file at path and parse it into a dictionary, machine.
    # Step 2: Build a set of the declared states and a set of the alphabet
    #         symbols, so each check is a quick membership test.
    # Step 3: Start the list errors with what check_start_and_accept returns.
    # Step 4: If is_nfa(machine) is true, add what check_nfa_delta returns.
    #         Otherwise the machine is a DFA: add what check_dfa_delta returns.
    # Step 5: If errors is not empty, raise one MachineError whose message is
    #         every error joined into one string, one per line.  Otherwise,
    #         return machine.
    ...
```

**One run: good file, two bad ones.** The good file passes silently; each bad file raises one `MachineError`, one line per problem.  Your wording may differ, but every problem must appear:

```bash
python3 -c "import simulator; simulator.load_machine('machines/even_ones.json')"
python3 -c "import simulator; simulator.load_machine('machines/broken.json')"
python3 -c "import simulator; simulator.load_machine('machines/broken_nfa.json')"
```

```text
simulator.MachineError: start state 'evn' is not a declared state
accept state 'od' is not a declared state
missing transition for state 'odd' on symbol '1'
simulator.MachineError: target 'qx' is not a declared state
```

> **If it fails.** Only the first line of a traceback: you raised inside a check instead of appending to `errors` and raising once.  A `MachineError` about `eps`: your loader rejects `eps` as unknown; allow it for NFAs.  Silence on a broken file: a helper returns `None` instead of a list, or the loader never calls it.

### Step 1.3: Write `run_dfa` and the Command Line

This step fixes both `dfa_core.py` problems (crash on an unknown symbol, hard-coded path) in `simulator.py` and adds trace mode, reusing the Step 1.1 loop with checks around it.

**Build / run:** `run_dfa` and `main` in `simulator.py`, below `load_machine`.  Build `run_dfa` in three passes, then run the three commands at the end of this step.

`run_dfa` does what `dfa_core.py` does, plus no crash on an unknown symbol, the empty string as valid input, and a trace mode.  Build it in three passes:

**The core loop.** A DFA has exactly one arrow per state and symbol, so one variable holds the state and each symbol takes one lookup.  Add this skeleton below `load_machine`, replacing each `TODO` with one line:

```python
def run_dfa(machine, s, trace=False):
    """Run the DFA on the string s.  Return True to accept, False to reject."""
    # TODO: set state to the machine's start state.
    for symbol in s:
        # TODO: follow one arrow.  Look up the row for state, then the arrow for symbol.
    # TODO: return whether state is in the machine's accept list.
```

The same lines as `dfa_core.py`.  Here is the run on `01`, so you can compare:

```text
state = even                        the start state
read 0: delta["even"]["0"] is even, so state = even
read 1: delta["even"]["1"] is odd,  so state = odd
"odd" is not in the accept list, so return False
```

Plain `[...]` lookups are safe here: the loader already proved every pair exists.

**Reject an unknown symbol.** The loader never sees the input string, so add this guard as the first thing inside the loop:

```python
    for symbol in s:
        # TODO: if symbol is not in the machine's alphabet, print the reason below and return False.
        #       reject: symbol '2' is not in the alphabet
```

`f"{symbol!r}"` prints the symbol with quotes.

**Add the trace.** Two prints, each under `if trace:`: the start state once, then the state after each move:

```python
    # TODO: after setting the start state, if trace is on, print:   start: even
    # TODO: after the move in the loop, if trace is on, print:      read 1 -> odd
```

**Integrate: add `main` and run the program.** Add a `main` taking the machine path and input string from the command line and honoring `--trace`; `main` and the `if __name__ == "__main__":` lines go last.  Type `main` exactly as shown; it is complete.

```python
def main(argv):
    # Usage: python3 simulator.py <machine.json> <string> [--trace]
    trace = "--trace" in argv
    args = [a for a in argv if a != "--trace"]
    machine = load_machine(args[0])
    s = args[1] if len(args) > 1 else ""
    run = run_nfa if is_nfa(machine) else run_dfa   # run_nfa arrives in Part 2
    print("accept" if run(machine, s, trace) else "reject")


if __name__ == "__main__":
    main(sys.argv[1:])
```

`main` mentions `run_nfa`, unwritten until Part 2; the line still works for a DFA, because Python evaluates only the branch it takes.  Your file now holds these pieces, top to bottom:

```text
import json, import sys
class MachineError, is_nfa, check_start_and_accept,
check_dfa_delta, check_nfa_delta, load_machine   (Step 1.2)
def run_dfa                 (this step, three passes)
def main                    (this step, last)
if __name__ == "__main__"   (always last)
```

Run all three:

```bash
python3 simulator.py machines/even_ones.json 0110 --trace
python3 simulator.py machines/even_ones.json ""
python3 simulator.py machines/even_ones.json 0120
```

> **You should see.** For the first command, one state per symbol and then the verdict:
```text
start: even
read 0 -> even
read 1 -> odd
read 1 -> even
read 0 -> even
accept
```
> For the empty string, `accept` alone.  For the third, a one-line reason such as `reject: symbol '2' is not in the alphabet`, then `reject`, no traceback.

> **If it fails.** `KeyError`: the guard is missing or after the lookup.  Trace on a normal run: a print slipped outside its `if trace:`.

> **Checkpoint.** Test the parity machine on at least four strings it accepts and four it rejects, recording each with its result in `writeup.md`.

### Step 1.4: Design the Ends-in-ab DFA

To design a DFA, decide what each state remembers: here, how much of the suffix `ab` the machine has just seen.  Each state stands for one fact about the input so far; every state needs an arrow on both `a` and `b`.  ([The class notes build the mirror image, ends in `ba`.](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#16))

> **Do this.** Design a DFA for **Ends in ab**; draw it on paper, then encode it as `machines/ends_in_ab.json`; annotate each state in `writeup.md` with what it remembers; test four accepts and four rejects, recorded next to the annotations.

**Build / run:** `machines/ends_in_ab.json`, plus a `writeup.md` heading with state annotations and test strings.  No Python changes.  Run the three commands below, then your own eight test strings.

Worked example: `"aab"` and `"ab"` accept; `"ba"` and `""` reject.  Hint: you need at least three states.  Start from this skeleton, replace each `"TODO"`, and decide which states accept:

```json
{
  "states": ["none", "a", "ab"],
  "alphabet": ["a", "b"],
  "start": "none",
  "accept": ["TODO"],
  "delta": {
    "none": {"a": "TODO", "b": "TODO"},
    "a":    {"a": "TODO", "b": "TODO"},
    "ab":   {"a": "TODO", "b": "TODO"}
  }
}
```

Your loader catches any `"TODO"` you forget to replace, because `"TODO"` is not a declared state.

```bash
python3 simulator.py machines/ends_in_ab.json aab
python3 simulator.py machines/ends_in_ab.json ba
python3 simulator.py machines/ends_in_ab.json ""
```

> **You should see.** `accept`, `reject`, `reject` (if `""` accepts, you marked the start as accepting; it does not end in `ab`).

> **If it fails.** `MachineError` on a missing pair: a DFA needs an arrow out of every state on both symbols.  `"abb"` accepts: after `ab`, `b` must forget the suffix entirely.  `"aab"` rejects: after `a`, another `a` must stay, since the newer `a` could still start the suffix.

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

The two `a` arrows out of `q0` are the nondeterminism; no arrow means no key (read with `.get(key, [])`).  Before writing NFA code, encode this ends-in-`ab` NFA ([class-notes trace of `aab`](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#12)); Step 2.2 checks your `run_nfa` against it.

![NFA diagram for ends-in-ab; transitions match the table above.]({{ site.baseurl }}/files/dotty/example_nfa_ends_in_ab.svg)

| state | on `a` | on `b` |
|---|---|---|
| q0 | {q0, q1} | {q0} |
| q1 | ∅ | {q2} |
| q2 | ∅ | ∅ |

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

#### Before You Code: Keys and Sets

A key reads as "from `q0` on `a`, go to `q0` or `q1`", and the machine sits in a set of states (`set`, `.update`, `in`, `sorted`, `frozenset`; [NFA example](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#10) and [set examples](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#11)).

### Step 2.2: Write `run_nfa` Without ε-Moves

Get the set of states working first, on a machine with no ε-moves ([class-notes trace of `aab`](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#12)).

**Build / run:** `nfa_move` and a first `run_nfa` in `simulator.py`, below `run_dfa` and above `main`.

**One move, and why it is a union.** Every active state moves, and the next set keeps everything any of them can reach ([class-notes rule](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#12)).  Here is `{q0, q1}` reading `b`:

```text
active state     lookup                 targets
    q0     --->  "q0,b": ["q0"]   --->    q0  \
                                                union: {q0, q2}
    q1     --->  "q1,b": ["q2"]   --->    q2  /
```

Neither result can be dropped: keep only one state's targets and the machine strands, or never reaches `q2`.  In pseudocode:

```text
move(active, symbol):
    moved = empty set
    for each state q in active:
        moved = moved ∪ delta(q, symbol)      # no arrow adds nothing
    return moved
```

Add this skeleton to `simulator.py`, and replace each `TODO` with one line:

```python
def nfa_move(machine, active, symbol):
    """Return every state reachable from active on one symbol."""
    moved = set()
    for state in active:
        # TODO: build this state's key, as in "q0,b".
        # TODO: look up its targets in machine["delta"], with [] if the key is missing.
        # TODO: add every target to moved.
    return moved
```

Start the set outside the loop and only add inside it; the full program run below proves it (a union reading `['q0', 'q2']` after `b`).

**One move per symbol.** `run_nfa` has the same shape as `run_dfa`, with a set of states where `run_dfa` had one:

```text
run(s):
    active = { start }
    for each symbol in s:
        active = move(active, symbol)
    accept if any state in active is an accepting state
```

The last line is the NFA's acceptance rule: the string is in the language if at least one guess worked.  Add this skeleton below `nfa_move`:

```python
def run_nfa(machine, s, trace=False):
    """Run the NFA on the string s.  Return True to accept, False to reject."""
    # TODO: set active to a set holding only the start state.
    if trace:
        print(f"start: {sorted(active)}")
    for symbol in s:
        # TODO: replace active with the result of one move on this symbol.
        if trace:
            print(f"read {symbol} -> {sorted(active)}")
    # TODO: return whether any accepting state is in active.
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

Your `run_nfa` never takes an ε-move: it reads no input.  Watch it fail on [`ab?` from the class notes](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#12), an `a` optionally followed by a `b`.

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

> **If it fails.**  A `MachineError` that mentions `eps` means your loader rejects `eps` as an unknown symbol.  Allow it for NFAs in `check_nfa_delta` (Step 1.2).

**Follow the free moves (`eps_closure`).** An ε-arrow is stored like any other arrow, with `eps` as the symbol; `eps` stays out of `alphabet`.  One lookup is not enough, because free moves chain:

```text
q0 --ε--> q1 --ε--> q2
```

If the machine can be in `q0`, it can also be in `q1`, and so in `q2`: look up each new state too.  Arrows can lead back, so remember what you already found or a cycle runs forever:

```text
closure(states):
    closure = states                     # zero moves count
    frontier = states                    # states whose ε-arrows we have not followed
    while frontier is not empty:
        q = take one state off frontier
        for each target r of an ε-arrow out of q:
            if r is not in closure:      # this check is what stops a cycle
                add r to closure
                add r to frontier
    return closure
```

Add this skeleton below `run_nfa`:

```python
def eps_closure(machine, states):
    """Return every state reachable from states by ε-moves alone, as a frozenset."""
    closure = set(states)
    frontier = list(states)
    while frontier:
        state = frontier.pop()
        # TODO: look up this state's ε-targets, with [] if the key is missing.
        # TODO: for each target not in closure, add it to closure and append it to frontier.
    return frozenset(closure)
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

**Close after each move, and at the start.** Free moves can happen at any time, so the active set must always include them ([the *move, then ε-close* rule](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata-day2.md#12)).  First, in the loop of `run_nfa`, close what `nfa_move` returns:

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

States 2, 4, and 6 accepted in their own fragments, but now only the outermost accept does.  Here is the finished machine:

![Finished Thompson NFA for (x|y)z; arrows listed above.]({{ site.baseurl }}/files/dotty/thompson_xy_z.svg)

*Star.*  A new start, a new accept, and four ε-arrows: enter, stop, repeat, and straight past for zero.  To build `(ab)*`, first make `ab`, then wrap it:

![Thompson star rule diagram; arrows listed below.]({{ site.baseurl }}/files/dotty/thompson_rule_star.svg)

![Finished Thompson NFA for (ab)*; arrows listed above.]({{ site.baseurl }}/files/dotty/thompson_ab_star.svg)

### Step 3.1: Build `a(b|c)*`

**You write (in `writeup.md` under a `## Part 3: Thompson's Construction` heading):** the finished NFA for `a(b|c)*`, either as a drawing or as a list of arrows in the form above.  No code.

> **Do this.** Apply Thompson's construction to `a(b|c)*`, working inside out (symbols, union, star, concatenation); number every state, mark every ε-arrow, and name the start and accepting states.

---

## Deliverables

Submit a ZIP that contains the files below.  List your Python version in the writeup so I can reproduce your results.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `dfa_core.py` | the ten-line DFA runner from Step 1.1, unchanged after that step | Part 1 |
| `simulator.py` | `load_machine`, `run_dfa`, `nfa_move`, `run_nfa`, `eps_closure`, and the command-line entry point | Parts 1 and 2 |
| `machines/even_ones.json` | the provided parity machine, unchanged | Part 1 |
| `machines/ends_in_ab.json` | your designed DFA | Part 1 |
| `machines/contains_aa.json` | your designed NFA | Part 2 |
| `writeup.md` | Part 0 paper work; state annotations and test strings for both designed machines; your Thompson NFA for `a(b|c)*`; your name (and your partner's, if you worked in a pair) | Parts 0, 1, 2, 3 |

---

## Reflection Prompts

- In Part 0 you converted an NFA to a DFA, and in Part 3 you built an NFA from a regular expression by following rules.  Compare the two tasks: which took more judgment, and why?
- Your simulators treat machines as data loaded from JSON.  Name one way this helped your testing that hard-coded machines would not have.
- If you worked in a pair, who did what?  Name one thing your partner caught that you would have missed.  If you worked alone, say so.

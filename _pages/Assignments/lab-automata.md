---
layout: assignment
permalink: /Assignments/Automata
title: "CS374: Principles of Programming Languages - Lab: DFA Simulator"

info:
  coursenum: CS374
  purpose: "To build a general simulator for deterministic finite automata (DFAs) that reads machine definitions from data files, so the theory beneath every lexer becomes a program you can run, and to design one DFA of your own."
  tilt:
    task: "Individually or with a partner, build a DFA simulator that reads machines from JSON, design one DFA, and trace one subset construction by hand."
    criteria: "I grade a correct DFA simulator that handles the stated edge cases, one annotated machine design, and the by-hand subset trace.  The rubric below breaks this down in full."
  points: 7
  goals:
    - To implement a general DFA simulator over machine definitions loaded from JSON
    - To design one DFA for a specified language and encode it as data
    - To trace a small subset construction by hand
    - To connect automata to the regular expressions and lexer of the surrounding course
  rubric:
    - weight: 22
      description: "Part 0: Before You Start - Regular Expressions and Finite Automata"
      preemerging: Neither the regular expression nor the NFA is attempted
      beginning: A regular expression is written but no NFA is drawn, or the subset construction is not started
      progressing: A regex and a matching NFA are given and the subset construction is begun, but it stalls without the stalling step identified, or no accepted string is named
      proficient: A regular expression for a token class of your choice is given with an NFA that accepts the same language; a small NFA is converted to a DFA by hand over two or three input symbols; one string the DFA accepts is named; and if the state set stopped being obvious, that exact step is marked
    - weight: 78
      description: "DFA Simulation and Design (Goals 1, 2)"
      preemerging: The DFA simulator fails to run, or fails most provided machines because of major structural errors
      beginning: The DFA simulator runs but fails several test cases because of minor issues such as incorrect transition lookups or missing alphabet validation
      progressing: The DFA simulator passes the provided test cases but mishandles edge cases such as the empty string or symbols outside the alphabet, or the designed DFA lacks state annotations
      proficient: A correct DFA simulator passes all provided test machines, handles the empty string and out-of-alphabet symbols deliberately, supports trace mode, and runs the designed DFA with documented state meanings and passing tests
  readings:
    - rtitle: "Finite Automata Activity"
      rlink: "Activities/liascript-automata.md"
      liapage: true
    - rtitle: "Automata Studio (NFA to DFA by subset construction with the full subset table, and DFA minimization)"
      rlink: "https://reyescarlata0.github.io/automata-studio/"

tags:
  - automata
  - theory
  - languages
  - lab

---

In this lab the class DFA becomes a **program**: a simulator that reads any DFA from a JSON file, plus one DFA of your own design.  The next lab extends your simulator to NFAs.

- **Build:** `dfa_core.py`, then `simulator.py` (loader, `run_dfa`), plus one designed machine file.
- **Hand in:** a ZIP with the two Python files, the machine files, and `writeup.md` (see Deliverables).
- **Run and test:** `python3 simulator.py <machine.json> <string> [--trace]`, plus one-line checks.
- **Graded on:** Part 0 paper work and the Part 1 simulator and design (weights 22/78).

**Pair policy.**  You may work in pairs or alone.  A pair can share one screen, or split the halves and review each other's work.  Both partners submit the same ZIP, name each other in the writeup, and earn the same grade.  This lab needs no individual-work certification.  The reflection asks who did what instead.

---

## Background in the Class Notes

The class notes cover every idea this lab uses.  Read these before Part 0: [Python for Language Work]({{ site.baseurl }}/Tutorials/PythonForLanguageWork) and the [automata activity](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata.md#5).

---

## Part 0: Before You Start - Regular Expressions and Finite Automata

Do this part on paper before you write any code; you may do it alone.  A regex and a finite automaton describe the same strings; building both for one language shows they agree.

### Step 0.1: Write a Regular Expression and a Matching NFA

**You write (on paper, then in `writeup.md` under a `## Part 0` heading):** a regular expression, a drawn NFA, and four test strings.  No code.

*Example.*  An identifier is a letter followed by letters or digits (`L` a letter, `D` a digit): the regex is `L(L|D)*`, with this NFA:

![NFA diagram for identifiers; states and arrows match the regex above.]({{ site.baseurl }}/files/dotty/lab_identifier_nfa.svg)

On `x1` both accept; on `1x` both reject.  Choose a different token class for your own work.

> **Do this.** Pick a token class; write a regex; draw an NFA for the same language; test both on two strings each way.  Regex and NFA must agree on all four.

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

> **Do this.** Copy the NFA and its table (the first row is already worked); continue from `{q0, q1}` until no new sets appear; name one accepted string; circle where it stopped being obvious and write one line about what got hard.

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

Make the project folder with `machines/` inside it, move into it, and create `writeup.md` (Part 0 work, test strings, reflection).  Each machine goes in `machines/` as its own JSON file; the steps say when to create the two Python files:

```bash
mkdir -p cs374-automata/machines
cd cs374-automata
```

| File | What it is |
|------|------------|
| `dfa_core.py`, `simulator.py` | the short runner, then the full simulator |
| `machines/*.json` | one file per machine (provided, broken, and designed) |
| `writeup.md` | Part 0 work, test strings, state annotations, reflection |

> **Time budget.** About 4 to 5 hours: Part 0 about 0.5, Parts 1 and 2 about 3, Part 3 about 1, and the reflection as you go.  The loader and simulator are the steps that can eat time.  See the course schedule for the assigned dates, the midpoint check, and the due date.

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

`json.load` turns each JSON object into a dictionary, so `delta[state][symbol]` is two lookups ([walkthrough](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-automata.md#15)).

**Build / run:** `machines/even_ones.json` (above) and a new file, `dfa_core.py`.  Run `python3 dfa_core.py 0110` and `python3 dfa_core.py 100`.

The whole file is short:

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
    # TODO: return True if at least one of machine["delta"]'s values is a list.
    ...
```

**Check the start and accept states.**

```python
def check_start_and_accept(machine, states):
    """Return a list of error sentences about the start and accept states (empty if none)."""
    # TODO: collect one error sentence for the start state and each accept state not in states.
    ...
```

**Check a DFA's transitions.**

```python
def check_dfa_delta(machine, states, alphabet):
    """Return a list of error sentences about a DFA's delta (empty if none)."""
    # TODO: collect one error sentence for each missing pair and each undeclared target.
    ...
```

**Check an NFA's transitions.**

```python
def check_nfa_delta(machine, states, alphabet):
    """Return a list of error sentences about an NFA's delta (empty if none)."""
    # TODO: collect one error sentence for each bad key half and each undeclared target.
    ...
```

**Integrate the checks into `load_machine`.**

```python
def load_machine(path):
    """Read the JSON machine at path, check it, and return it as a dict.

    Raise one MachineError that lists every problem, one per line.
    """
    # TODO: open and parse the file; collect errors from the helpers (NFA or DFA branch); raise one MachineError or return machine.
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

This step fixes both `dfa_core.py` problems (crash on an unknown symbol, hard-coded path) in `simulator.py` and adds trace mode.

**Build / run:** `run_dfa` and `main` in `simulator.py`, below `load_machine`.  Build `run_dfa` in the three passes below, then run the three commands at the end.

**The core loop.** One variable holds the state and each symbol takes one lookup.  Add this skeleton below `load_machine`, replacing each `TODO` with one line:

```python
def run_dfa(machine, s, trace=False):
    """Run the DFA on the string s.  Return True to accept, False to reject."""
    # TODO: set state to the machine's start state.
    for symbol in s:
        # TODO: follow one arrow.  Look up the row for state, then the arrow for symbol.
    # TODO: return whether state is in the machine's accept list.
```

The same lines as `dfa_core.py`; here is the run on `01` for comparison:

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

**Integrate: add `main` and run the program.** Add a `main` taking the machine path and input string from the command line and honoring `--trace`; `main` and the `if __name__` lines go last.  Type `main` exactly as shown; it is complete.

```python
def main(argv):
    # Usage: python3 simulator.py <machine.json> <string> [--trace]
    trace = "--trace" in argv
    args = [a for a in argv if a != "--trace"]
    machine = load_machine(args[0])
    s = args[1] if len(args) > 1 else ""
    run = run_nfa if is_nfa(machine) else run_dfa   # run_nfa arrives in the NFA lab
    print("accept" if run(machine, s, trace) else "reject")


if __name__ == "__main__":
    main(sys.argv[1:])
```

`main` mentions `run_nfa`, unwritten until the NFA lab, but the line still works for a DFA.  Your file now holds these pieces, top to bottom:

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

> **Do this.** Design a DFA for **Ends in ab**; draw it on paper, then encode it as `machines/ends_in_ab.json`; annotate each state in `writeup.md`; test four accepts and four rejects.

**Build / run:** `machines/ends_in_ab.json`, plus a `writeup.md` heading.  No Python changes.  Run the three commands below, then your own eight.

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

## Deliverables

Submit a ZIP that contains the files below.  List your Python version in the writeup so I can reproduce your results.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `dfa_core.py` | the short DFA runner from Step 1.1, unchanged after that step | Part 1 |
| `simulator.py` | `load_machine`, `run_dfa`, and the command-line entry point | Part 1 |
| `machines/even_ones.json` | the provided parity machine, unchanged | Part 1 |
| `machines/ends_in_ab.json` | your designed DFA | Part 1 |
| `writeup.md` | Part 0 paper work; state annotations and test strings for your designed DFA; your name (and your partner's, if you worked in a pair) | Parts 0 and 1 |

---

## Reflection Prompts

- Your simulator treats machines as data loaded from JSON.  Name one way this helped your testing that hard-coded machines would not have.
- If you worked in a pair, who did what?  Name one thing your partner caught that you would have missed.  If you worked alone, say so.


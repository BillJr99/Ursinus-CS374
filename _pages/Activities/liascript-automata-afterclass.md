<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-afterclass.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Finite Automata: After-Class Practice

These are the optional practice sections that close the [Finite Automata](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata.md) deck. The deck itself keeps the core reading and the Try It work.

# Check Your Understanding

A DFA's entire memory, at any moment during a run, consists of:

[(X)] Which state it is currently in
[( )] The state plus the input read so far
[( )] The state plus a stack of previously visited states
[( )] The whole input string, which it can re-read

---

In `THREE_AS_DFA`, the transition `q2 --b--> q0` (rather than staying in `q2`) is there because:

[(X)] The `b` ends the run, so the two `a`s before it can no longer be part of three in a row
[( )] `q0` is the start state, and every `b` must return there
[( )] Every non-accepting state must go to the start state on every symbol
[( )] It makes the machine smaller

---

Why can no DFA recognize $a^n b^n$?

[(X)] It would need a distinct state per possible count of a's, and the count is unbounded
[( )] The language is not context-free
[( )] DFAs cannot read the same symbol twice
[( )] `a` and `b` cannot both appear in one alphabet

---

A pattern of length $k$ needs roughly how many states in an "ends with" DFA?

[( )] $2^k$
[(X)] $k+1$, one per amount of the pattern currently completed
[( )] $k$, one per character
[( )] It depends on the size of the alphabet, not on $k$

---

# Exercises

**Exercise 1.**  Draw, then encode, a DFA over $\{0,1\}$ that accepts binary numbers divisible by 3, reading the most significant bit first.  Hint: apply the design question.  What must you remember about the number so far?

**Exercise 2.**  Start from `build_ends_with` and write the mirror function `build_contains`, which accepts any string that *contains* the pattern.  You can do it by changing one thing about the accepting state's transitions.  Say what and why.

**Exercise 3.**  The `run_dfa` in this deck returns early on a missing transition instead of using an explicit dead state.  Rewrite `EVEN_ONES` as a *complete* DFA over the alphabet `{0,1,a,b,c}` with a real trap state, and confirm it gives the same answers.  Which version would you rather debug, and which is closer to the definition?

**Exercise 4.**  For your project's lexer, pick one token class (identifiers, integer literals, or string literals) and draw its DFA.  How many states does it have, and what does each remember?  Then say whether you will implement it as a DFA or hand it to a regex engine, and why.

**Exercise 5.**  Instrument `run_dfa` to record the sequence of states it visits, then run it on a 1000-character random binary string with `EVEN_ONES`.  How much memory did the *machine* use, apart from your instrumentation?  Use the answer to explain the phrase "finite memory" precisely.

---

# Reflection

The design question for a DFA is "what is the least I must remember?"  That question is not really about automata.  It is the question behind every cache, every summary, and every progress bar, and behind every time you wrote something down so you could stop holding it in your head.

In your notebook, write a paragraph about a time you found the right thing to remember and the problem got easy.  Then write two sentences about $a^n b^n$: what does it feel like to prove that no amount of cleverness will work, rather than merely failing to find a solution?

---

# Answer Key

Worked answers to the *mechanical* questions.  The design questions (2, 3, 4, 7) are left open on purpose; bring your machines to class.

**CTQ 1.**  The trace is the table in the Examples section: `even`, `odd`, `odd`, `even`, `odd`.  Final state `odd` is not accepting, so `1011` is rejected.

**CTQ 6.**  In code, the `for` loop body never runs for `""`, so `state` is still `machine["start"]`, which is `"even"`, and `"even" in machine["accept"]` is `True`.  In the definition, $\varepsilon$ is accepted exactly when $q_0 \in F$.  It is correct: zero is an even number.

**CTQ 8.**  Four states, remembering: nothing, just saw `a`, just saw `ab`, just saw `abc`.

**CTQ 9.**  After `"abca"` the `"abcab"` machine is in state 4 (it has completed `abca`).  After one more `b` it is in state 5, which is accepting.  It does not reset to 0 mid-input because a partial match is still live information.

**CTQ 10.**  Yes, a self-loop.  For pattern `"aaa"`, state 3 on input `a` stays at 3: the last three characters are still `aaa`, so the machine has still "just completed" the pattern.

**CTQ 11.**  With `max_n = 500`, every short test is handled, but the witness `"a"*501 + "b"*501` is not.  The witness is always `"a"*(max_n+1) + "b"*(max_n+1)`, so for any finite `max_n` you can name a legal string the machine rejects.  That is the whole argument.

---

# Further Reading

- [Python for Language Work](https://www.billmongan.com/Ursinus-CS374/Tutorials/PythonForLanguageWork): dictionaries, sets, f-strings, and JSON, which this activity and the DFA Simulator lab use.

- Allison, Chapter 2 §2.1-2.2, on deterministic and non-deterministic finite automata.
- Allison, Chapter 2 §2.4, on machines with output and lexical analysis.
- Hopcroft, Motwani, and Ullman, *Introduction to Automata Theory*: the Myhill-Nerode theorem makes the "what must I remember" method into a precise statement about the minimum number of states.
- [FSM Simulator](https://ivanzuzak.info/noam/webapps/fsm_simulator/): enter or draw a DFA, NFA, or ε-NFA and step it one input symbol at a time, watching the set of active states.  It writes ε as `$`.
- [FSM2Regex](https://ivanzuzak.info/noam/webapps/fsm2regex/): converts a regular expression to an automaton and an automaton back to a regular expression.
- [Automata Studio](https://reyescarlata0.github.io/automata-studio/): runs the subset construction on an NFA and prints the full subset table, then minimizes the resulting DFA round by round.  Use it to check a table you have already built by hand.

---

> **Continued next session.**  Day 2 picks up from here: [Finite Automata, Day 2: Nondeterminism and Equivalence](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-automata-day2.md).

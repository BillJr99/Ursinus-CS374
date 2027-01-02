---
layout: assignment
permalink: /Assignments/RegexProblems
title: "CS374: Principles of Programming Languages - Written Problems: Regular Expressions"

info:
  coursenum: CS374
  points: 25
  purpose: "To check, on paper, the boundary between regular languages and the languages past them: derivations, ambiguity, the equivalence of regex and automata, and what a finite automaton cannot accept."
  tilt:
    task: "Answer six problems by hand: a derivation, a regex for a small language, a regex read off a DFA, one string traced through an NFA, an ambiguity proof by two trees, and one language no DFA accepts."
    criteria: "I grade each problem on correct steps, a correct result, and the reasons for one step. The rubric below spells out the four levels."
  goals:
    - To derive a string from a context-free grammar and say what each step used
    - To write a regular expression for a small language and say what it accepts
    - To read a regular expression off a deterministic finite automaton
    - To trace one string through a nondeterministic automaton as a set of states
    - To prove a grammar ambiguous with two parse trees
    - To explain, in words, why a language is not regular
  rubric:
    - weight: 95
      description: "Written Problems: Regular Expressions (Goals 1 to 6)"
      preemerging: Fewer than four problems are attempted, or the answers are results with no steps shown
      beginning: The derivation has a gap, the regex accepts a string it should not, or the trace keeps one state instead of the set
      progressing: All six are answered with steps, but one or two reasons are missing, or the non-regular argument is asserted, not explained
      proficient: Every problem shows its steps and a reason for one named step; the NFA trace reports a state set at each symbol; the ambiguity proof is two distinct trees for one string; and the non-regular argument names the memory a finite automaton lacks
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Regular Expressions Activity"
      rlink: Activities/liascript-regex.md
      liapage: true
    - rtitle: "Finite Automata, Day 2"
      rlink: Activities/liascript-automata-day2.md
      liapage: true
    - rtitle: "Derivations and Ambiguity"
      rlink: Activities/liascript-derivationsambiguity.md
      liapage: true

tags:
  - regex
  - written
  - automata

---

The Regular Expressions final code is 75 points and this set is 25 points: 100 in all. The first draft is 21 points on its own. Work alone, in writing, about 90 minutes. Write the steps, not only the answer: for each problem, add one sentence saying why a step is allowed. Typed or handwritten, both fine. Nothing here runs.

> **Time budget.** About 90 minutes: six paper questions, roughly 15 minutes each.

**Tools.** Work alone, no AI for the answers. I may ask you to explain one in the [one-on-one interview]({{ site.baseurl }}/Assignments/Interview).

---

## Problem 1: A grammar and a derivation

Consider this grammar, where `a` and `b` are terminals:

```text
<s>  ::= "a" <s> "b" | ""
```

Write the leftmost derivation of `aabb`, one production per line, citing the production used. Then say in one sentence which strings the grammar accepts.

**Why this step:** say what the empty alternative is for, and why the derivation cannot stop without it.

## Problem 2: A language and its regex

Write a regular expression, over `{a, b}`, for the strings with exactly two `b`s. List two it accepts and two it rejects, and say how the `a*` pieces do their work.

**Why this step:** explain why the pattern names the two `b`s in that order, and what goes wrong if a `b` repeats under a star.

## Problem 3: Read the regex off the DFA

A DFA has states 0, 1, 2. State 0 starts and state 2 alone accepts. From 0: `a` to 1, `b` to 0. From 1: `a` to 1, `b` to 2. From 2: `a` to 2, `b` to 2.

Write a regular expression for its language by state elimination. Remove state 1 first, and show the label of every new arrow. Test it on `aab` and `bbba`, and report whether each is accepted.

**Why this step:** say what each state remembers, and why that gives the expression this shape.

## Problem 4: Trace one string through an NFA

Trace `aabb` through the Thompson NFA for `(a|b)*abb` from the automata activity, states 0 to 10. Epsilon moves: 0 to 1 and 7; 1 to 2 and 4; 3 to 6; 5 to 6; 6 to 1 and 7. Ordinary moves: on `a`, 2 to 3 and 7 to 8; on `b`, 4 to 5, 8 to 9, 9 to 10. State 10 accepts.

For each symbol, write the move set and then its epsilon-closure. Report the final state set and whether the string is accepted.

**Why this step:** name the first row where the move set, before you close it, holds two states, and say what each state is guessing.

## Problem 5: Two parse trees, one string

Take the grammar `E -> E + E | E * E | num`. Draw two distinct parse trees for `num + num * num`. Then state the definition of ambiguity this proves, and whether the same language has an unambiguous grammar.

**Why this step:** mark where the two trees differ, and name that node's operator.

## Problem 6: A language no DFA accepts

Consider `{ a^n b^n | n >= 1 }`: some number of `a`s followed by the same number of `b`s. Explain in three to five sentences why no deterministic finite automaton accepts it. Name the thing a DFA lacks, and use the fact that the number of `a`s is unbounded. You do not need the pumping lemma.

**Why this step:** end with what would change your answer if `n` were bounded, say `n <= 4`.

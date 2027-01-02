<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars-afterclass.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Grammars and the Chomsky Hierarchy: After-Class Practice

These are the optional practice sections that close the [core reading](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars.md). The in-class deck is [Grammars and the Chomsky Hierarchy](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars.md).

# Check Your Understanding

A language requires that every `begin` token be matched by a later `end`, with arbitrary nesting.  The weakest grammar class that can express this requirement is:

[( )] Regular, because keywords are tokens
[(X)] Context-free, because matched nesting requires a stack's worth of memory
[( )] Context-sensitive, because two different keywords are involved
[( )] Unrestricted, because programs can be arbitrarily long

---

In Model 2, the finite-state machine rejects `aaaabbbb`.  What does that rejection tell you?

[( )] `aaaabbbb` is not in the language $a^n b^n$
[(X)] The machine has too little memory for that input; the string is perfectly legal
[( )] The stack machine must also reject it, for consistency
[( )] The grammar $S \rightarrow aSb \mid ab$ is ambiguous

---

Why do real compilers enforce "every variable must be declared before use" outside the grammar?

[(X)] The rule is not context-free, so no parser generator can express it; it goes in semantic analysis
[( )] It would make the grammar ambiguous
[( )] Parsers run before the lexer, so names are not available yet
[( )] It is a stylistic convention rather than a rule

---

In Model 1, the BFS is guaranteed to terminate because:

[(X)] No production of these grammars shortens a sentential form, so forms longer than the target are dead ends
[( )] Breadth-first search always terminates
[( )] The grammar has only one nonterminal
[( )] Python's `deque` has a maximum size

---

# Exercises

**Exercise 1.**  Write a context-free grammar for balanced parentheses over `(` and `)`, including the empty string.  Encode it in Model 1's dictionary format and confirm that it derives `(())()` and rejects `(()`.  You will need to remove or relax the length prune; say why.

**Exercise 2.**  The grammar $S \rightarrow aSb \mid ab$ generates $a^n b^n$ for $n \ge 1$.  Modify it to allow $n = 0$ as well, and derive the empty string.  What does this change do to Model 1's `derive`, and why?

**Exercise 3.**  Write a regular grammar for identifiers matching `[a-z][a-z0-9]*` in the Type 3 shape ($A \rightarrow aB$ or $A \rightarrow a$).  Then argue in two sentences why a regular grammar suffices here and a context-free one is unnecessary.

**Exercise 4.**  For your team's project language, list three constructs and classify each as regular, context-free, or neither.  For the "neither" one, say which pass of your implementation will enforce it.

**Exercise 5.**  Instrument Model 1's `derive` to count how many sentential forms it explores before it finds `aaaabbbb`.  Then try `aaaaabbbbb`.  Plot or tabulate the growth and explain, in one sentence, why nobody parses this way.

**Exercise 6.**  Write a right-linear grammar for the strings over $\{a, b\}$ that end in `bbbb`.  Start from the grammar for strings ending in a single `b`, namely $S \rightarrow aS \mid bS \mid b$, and change exactly one production.  Then answer three questions.

1.  Your one-production change leaves a right-hand side with four terminals on it, which the strict Type 3 shape from the table ($A \rightarrow aB$ or $A \rightarrow a$) does not allow.  Rewrite the grammar in that strict shape.  How many nonterminals does it need, and what does each one remember?
2.  How many states does the recognizing DFA need, and how do those states line up with your nonterminals?
3.  $\{a^n b^n\}$ needs unbounded memory and this language does not, even though `bbbb` is four symbols and $n$ might be one.  State the difference in one sentence.

> **The sentence to reach in Exercise 6.**  A language is regular when the grammar fixes how much the recognizer must remember, and it leaves the regular class when the **input** fixes that amount instead.  Ending in $b^k$ needs $k+1$ states.  That count stays finite however large $k$ grows, because the grammar names $k$.  $\{a^n b^n\}$ needs a distinct state for every value of $n$, and nothing names $n$ until the input arrives.

---

# Reflection

In your notebook: the whole hierarchy comes down to how much a machine is allowed to remember.  Finite states remember a fixed amount.  A stack remembers an unbounded amount, but only in last-in-first-out order.  A tape remembers everything.

Where else have you run into a problem that became easy the moment you could keep a little more state around, and was impossible before that?  Write a paragraph.  Then say which of the two recognizers in Model 2 you would have written if nobody had told you about the hierarchy first, and what that says about the value of knowing the boundary before you start coding.

---

# Further Reading

- Allison, Chapter 9 §9.3, on the Chomsky hierarchy.
- Allison, Chapter 6 §6.1, on context-free grammars and derivations.
- Hopcroft, Motwani, and Ullman.  *Introduction to Automata Theory, Languages, and Computation*: the standard treatment, with the pumping lemma proofs that make Part II's informal argument rigorous.
- [BNF/EBNF Tester](https://www.billmongan.com/Ursinus-CS374/Tools/BNFTester): the course's own grammar tester.  Test a grammar you have written against strings that should and should not be in its language; it also flags nonterminals that are undefined, unreachable, or can never finish.

---

> **Continued in the next reading.**  Day 2 picks up from here and turns these ideas into grammars you write yourself: [Grammars, Day 2: Writing Context-Free Grammars](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars-day2.md).

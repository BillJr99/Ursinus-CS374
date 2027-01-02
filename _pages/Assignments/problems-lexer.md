---
layout: assignment
permalink: /Assignments/LexerProblems
title: "CS374: Principles of Programming Languages - Written Problems: The Lexer"

info:
  coursenum: CS374
  points: 25
  purpose: "To check, on paper, the finite-automaton side of scanning: turning an NFA into a DFA, deciding token boundaries by longest match and rule order, and separating the errors the lexer owns from the errors the parser owns."
  tilt:
    task: "Answer six problems by hand: one NFA to DFA by subsets, one maximal munch case, one token stream for a tricky line, one AST under two precedences, one question about which stage rejects which error, and one judgement on error recovery."
    criteria: "I grade each problem on correct steps, a correct result, and the reasons for one step. The rubric below spells out the four levels."
  goals:
    - To convert an NFA to a DFA by the subset construction
    - To apply maximal munch and rule order to decide token boundaries
    - To produce a token stream for a line with awkward cases
    - To draw the AST of an expression under two precedence rules
    - To say which pipeline stage rejects which error
  rubric:
    - weight: 95
      description: "Written Problems: The Lexer (Goals 1 to 5)"
      preemerging: Fewer than four problems are attempted, or the answers are results with no steps shown
      beginning: The subset construction is missing a state, the token stream splits a token that should stay whole, or the AST ignores precedence
      progressing: All six problems are answered with steps, but one or two reasons are missing or restate the question
      proficient: Every problem shows its steps and a one-sentence reason for one named step; the DFA states are the reachable subsets; the token stream and both ASTs are correct; and the error assignment names a stage and the information that stage still has
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Tokens and Scanning Activity"
      rlink: Activities/liascript-tokensscanning.md
      liapage: true
    - rtitle: "Finite Automata, Day 2: Nondeterminism and Equivalence Activity"
      rlink: Activities/liascript-automata-day2.md
      liapage: true
    - rtitle: "Abstract Syntax Trees Activity"
      rlink: Activities/liascript-ast.md
      liapage: true

tags:
  - lexer
  - written
  - automata

---

The Lexer final code is 75 points and this set is 25 points: 100 in all. The first draft is 21 points on its own. Work alone, in writing, about 90 minutes. Write the steps, not only the answer: for each problem, add one sentence saying why a step is allowed. Typed or handwritten, both fine. Nothing here runs.

> **Time budget.** About 90 minutes: six paper questions, roughly 15 minutes each.

**Tools.** Work alone, no AI for the answers. I may ask you to explain one in the [one-on-one interview]({{ site.baseurl }}/Assignments/Interview).

---

## Problem 1: NFA to DFA by subsets

Convert this NFA to a DFA. States 0, 1, 2; state 0 starts and state 2 alone accepts. On `a`, 0 goes to 0 and 1, and 1 goes nowhere. On `b`, 0 goes to 0, 1 goes to 2, and 2 goes to 0. No epsilon moves.

Write the DFA states you reach, each as a set of NFA states, and the transition table. Say which DFA states accept, and state in one sentence what the NFA's state 1 remembers.

**Why this step:** name the subset that is the DFA's start state and explain why it is a set rather than one state.

## Problem 2: Longest match and rule order

A lexer has these rules, in this order: `ARROW` for `->`, `GE` for `>=`, `EQEQ` for `==`, `EQ` for `=`, `MINUS` for `-`, `GT` for `>`. Tokenize `->=` and name the rule that fires at each position. Then move `MINUS` above `ARROW` and tokenize it twice more: once for a scanner that takes the first rule that matches, as yours does, and once for a scanner that takes the longest match.

**Why this step:** say which of the two scanners depends on the order of these rules, and what kind of tie the other one still needs rule order for.

## Problem 3: Token stream for a tricky line

Tokenize this line by hand, using the class language's token classes: `IDENT`, `INT`, `FLOAT`, `STRING`, the keywords, the operators and punctuation. Report the type and lexeme of each token.

```text
total = total + 12.5 <= 42
```

**Why this step:** name one place where two rules could both match, and say which rule wins and why.

## Problem 4: One expression, two ASTs

Draw the AST for `1 + 2 * 3` under two precedence rules. First, the usual rule: `*` binds tighter than `+`. Second, a language where `*` and `+` have equal precedence and group to the left. Then draw the tree for `1 + 2 + 3` under the same two rules, and say what changes and whether any value changes.

**Why this step:** point at the node that moves, and name the operator that becomes its parent.

## Problem 5: Which stage rejects which error

For each program below, say whether the lexer or the parser rejects it, with the reason in one sentence. Then say which stage has the information to report the error well.

```text
x = 12abc;
y = ;
z = (1 + 2;
```

**Why this step:** for `12abc`, give the two defensible positions and the one you would choose for the class language.

## Problem 6: Where an error should be fixed

One student's lexer emits `INT` then `IDENT` for `12abc`, and the parser reports a syntax error at the identifier. Another's lexer rejects `12abc` on the spot, naming the column. Argue one side in three to five sentences: which gives the better error, and what does the other buy? End with what your team's language should choose.

**Why this step:** name the principle that decides it, and say what information is lost when the error is reported one stage later.

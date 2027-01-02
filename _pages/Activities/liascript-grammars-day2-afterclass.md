<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars-day2-afterclass.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Grammars, Day 2: After-Class Practice

These are the optional practice sections that close the [Day 2 core reading](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars-day2.md). The deck itself keeps Parts II and III, the left-recursion detector and the grammar workshop.

# Part IV: Synthesis and Practice

> **Common Mistakes**
>
> Before you attempt the exercises below, review these typical errors:
>
> - *Confusing terminals and nonterminals.*  Terminals are the actual symbols that appear in strings (like `+`, `3`, `int`, `(`).  Nonterminals are the grammar variables (like `E`, `T`, `stmt`) that get rewritten.  A finished derivation contains only terminals.
> - *Writing left-recursive rules without noticing that a recursive descent parser cannot handle them.*  `E -> E + T` is mathematically valid and is the standard textbook form, but a hand-written recursive descent parser will loop forever on it.  Always check for left recursion before you implement.
> - *Forgetting that ambiguous grammars are valid as mathematical objects but break parsers.*  An ambiguous grammar is not "wrong" in theory.  In practice it means your parser can produce different abstract syntax trees (ASTs) for the same input, which is a serious bug that is hard to diagnose.
> - *Thinking of grammars as "just syntax."*  The structure of a parse tree determines operator precedence and associativity.  `*` binds tighter than `+` in every language you have used because `T` is nested inside `E` in the grammar, not because a rule says "multiply first."  If you get the grammar structure wrong, your interpreter will compute wrong answers silently.
> - *Mixing up left recursion and right recursion when it comes to associativity.*  Left-recursive rules (`E -> E + T`) produce left-associative trees (correct for `+`, `-`, `*`, `/`).  Right-recursive rules produce right-associative trees (correct for `^` and assignment in many languages).  Choosing the wrong recursion direction is a silent semantic bug.

# Check Your Understanding

When writing a CFG for a construct, the first question to settle is:

[(X)] What the recursive case and the base case are, since every repeated or nested structure needs both
[( )] Which parsing algorithm you will use
[( )] How many tokens of lookahead you need
[( )] What the AST node classes will be called

---

A rule written `A -> A x | x` and one written `A -> x { x }` differ in:

[(X)] Parseability by recursive descent, not in the set of strings they accept
[( )] The language they generate
[( )] Whether they are context-free
[( )] Nothing at all

---

You want a list of one or more items separated by commas. The rule is:

[(X)] `list -> item { "," item }`: one required item, then zero or more comma-item pairs
[( )] `list -> { item "," }`: zero or more item-comma pairs
[( )] `list -> item "," list | ""`: which permits a trailing comma
[( )] `list -> { item } { "," }`

---

## 3.  Exercises

1.  *Hierarchy sorting.*  Classify each language into the weakest Chomsky class that can describe it, with one sentence of justification: binary strings with even parity; palindromes; strings of the form `ww` (a string repeated); legal Python indentation.
2.  *Grammar archaeology.*  Find one production in the official grammar of a language you use (Python's reference or Java's specification).  Translate it into the EBNF dialect from class, and annotate each construct.
3.  *Ambiguity hunting.*  The grammar $S \rightarrow S + S \mid S * S \mid \mathbf{num}$ is ambiguous.  Find two distinct parse trees for `1 + 2 * 3`.  For each tree, compute the value the interpreter would return.  Then state what grammar change would make the grammar unambiguous and still compute the conventional answer.
4.  *Project grammar, v0.*  As a team, draft the top three productions of your future language's grammar: `program`, `statement`, and `expression` (the last may be a stub).  These three lines are the seed of your final project.  Check each rule for left recursion and flag any that a recursive descent parser would not handle.

---

## Connections

The ideas in this activity lead directly into the next several topics in this course, and they appear in real systems you use every day.

In this course (coming soon):

- *Recursive descent parsing* (`recursivedescent` activity): You will implement `parse_expr()`, `parse_term()`, and `parse_factor()` as mutually recursive functions, one per level of the expression grammar.  Every rule in the grammar becomes a function.
- *Parser tables* (the `parsingexpressions` activity, *Parsing Expressions, Part 1*, and *Parsing, Part 2*): LL(1) and LR(0/1) tables are built mechanically from a grammar.  The `FIRST` and `FOLLOW` sets you will compute come directly from the production rules you practiced here.

Grammars in the wild:

- *JSON*: The [official JSON grammar](https://www.json.org/json-en.html) is a small context-free grammar with about 10 production rules.  It covers objects, arrays, strings, numbers, and the four literal values.  It is a real-world CFG you can read in five minutes.
- *Python*: The [Python reference grammar](https://docs.python.org/3/reference/grammar.html) uses PEG (Parsing Expression Grammars), a close cousin of CFGs.  You will see rules like `funcdef: 'def' NAME parameters ':' suite`, which is exactly the form you practiced.
- *HTML*: HTML is *not* context-free, because attribute values can reference IDs that appear elsewhere in the document.  That is part of why browsers have a hand-written parser rather than a generated one.  It is a real case of a semantic constraint that a CFG cannot express.

---

## Practice, Allison, Ch. 4 / Reading 4.2: Context-Free Languages

These exercises cover context-free grammars and the Chomsky hierarchy.  They draw on Allison, Ch. 4 §4.2 and Ch. 6 §6.1.

> *Exercises adapted from topics covered in *Foundations of Computing* by Chuck Allison (Fresh Sources, Inc.), used under the [MIT License](https://github.com/chuckallison/foundations-of-computing/blob/main/LICENSE).*

Which of the following languages is context-free but NOT regular?

[( )] Strings over {a,b} ending in `bb`
[( )] Strings over {a,b} with an even number of `a`s
[(X)] Strings of the form a^n b^n (equal numbers of a's then b's)
[( )] The empty language

In a context-free grammar, a production rule:

[( )] Maps a pair of nonterminals to a terminal
[(X)] Maps a single nonterminal to a string of terminals and/or nonterminals
[( )] Must have exactly two alternatives
[( )] Cannot contain the empty string (epsilon)

A derivation tree (parse tree) for a grammar:

[( )] Shows only the terminals, in left-to-right order
[(X)] Shows the nonterminals used at each step, with the final string as its leaves
[( )] Is always a binary tree
[( )] Is unique for every string in the language

1.  *Write a CFG.*  Write a context-free grammar (in BNF) for the language of properly nested parentheses: `()`, `(())`, `()()`, `((()))`, and so on.  Show a derivation tree for `(()())`.

2.  *Write a CFG for expressions.*  Write a CFG for arithmetic expressions with `+`, `*`, numbers, and parentheses.  The grammar must be unambiguous and must encode that `*` binds tighter than `+`.  Show the unique parse tree for `2 + 3 * 4`.

3.  *Identify the hierarchy level.*  For each language below, identify the *lowest* level of the Chomsky hierarchy that recognizes it (regular, context-free, context-sensitive, or recursively enumerable) and justify your answer:
   - (a) Binary strings ending in `0`
   - (b) Strings of the form $a^n b^n$
   - (c) Strings of the form $a^n b^n c^n$
   - (d) All Python programs that terminate

4.  *Ambiguity.*  Show that the grammar `S -> S + S | S * S | id` is ambiguous by giving two different parse trees for `id + id * id`.  Then write an unambiguous grammar for the same language.

5.  *Chomsky Normal Form.*  Convert the grammar `S -> aSb | ε` to Chomsky Normal Form (CNF), where every rule is either `A -> BC` or `A -> a`.  What does this reveal about the structure of $a^n b^n$?

---

## Reflection Prompt

In your notebook: the hierarchy says that more expressive power costs more recognition machinery.  Where else in computing (or in life) have you met this pattern, where the price of saying more is needing more memory to listen?  Give two concrete examples from different domains.

---

## 4.  Further Reading

- Douglas Thain.  *Introduction to Compilers and Language Design*, Chapters 3 and 4.
- Noam Chomsky.  "Three Models for the Description of Language."  *IRE Transactions on Information Theory* (1956).
- Michael Sipser.  *Introduction to the Theory of Computation*, Chapters 1 and 2, for the proofs we only sketched.
- [The JSON Grammar](https://www.json.org/json-en.html): a real, readable CFG you can finish in under 15 minutes.
- [The Python Reference Grammar](https://docs.python.org/3/reference/grammar.html): a PEG variant; compare it to what you wrote in Model 2.
- [BNF/EBNF Tester](https://www.billmongan.com/Ursinus-CS374/Tools/BNFTester): the course's own grammar tester.  Check the grammars you write here against strings you expect to be accepted and rejected, in either the angle-bracket notation or the token notation with UPPERCASE token names.

---

Up next: the *Derivations, Parse Trees, Ambiguity, and Precedence* activity puts these grammars to work generating (and mis-generating) programs.

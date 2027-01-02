---
layout: assignment
permalink: /Assignments/BNFWorkshop
title: "CS374: Principles of Programming Languages - Lab: BNF Workshop"

info:
  coursenum: CS374
  purpose: "To turn the four-production Scheme grammar from the Syntax and BNF/EBNF activity into a real EBNF grammar for the subset of Scheme you have been programming in, then to build a regular grammar from scratch and use the shape of both to place them on the Chomsky hierarchy.  Grammar writing is the skill the Parser stretch of the course leans on hardest, and this is the first practice at it, on a language you already know."
  tilt:
    task: "Individually or with a partner, grow a given four-production grammar into a complete EBNF grammar for a Scheme subset, build a right-linear grammar for even-parity binary strings, and classify six languages by Chomsky level using the shape of the grammars that generate them."
    criteria: "I grade your work on complete and correct EBNF productions with every nonterminal defined, a correct right-linear grammar for the warm-up language, and correct Chomsky classifications argued from the productions rather than asserted.  See the rubric below for the full breakdown."
  points: 15
  goals:
    - To extend a given grammar into complete EBNF productions for a subset of Scheme, with every nonterminal defined down to terminals
    - To construct a right-linear grammar for a regular language, starting from the finite memory its recognizer needs
    - To classify languages by Chomsky hierarchy level and justify each classification from the shape of the grammar that generates it
  rubric:
    - weight: 10
      description: "Part 0: Before You Start - Writing the Number and Symbol Rules"
      preemerging: Neither a number production nor a symbol production is written
      beginning: One of the two is written, or both are described in prose rather than as EBNF productions
      progressing: Both are written in EBNF, but one admits a string it should reject or rejects one it should accept, or the six test strings are not checked against the productions
      proficient: Both the number and symbol productions are complete EBNF down to terminals; the symbol production accepts a bare operator, a comparison operator, and a name ending in a question mark or an exclamation point, and rejects a name beginning with a digit; and every test string is checked with the deciding production named
    - weight: 43
      description: "Building the Scheme Grammar (Goal 1)"
      preemerging: The grammar is not extended past the four productions you were given
      beginning: The EBNF rewrite or the quote and boolean productions are present, but the special forms are not written, or the productions are prose rather than EBNF
      progressing: The grammar covers the special forms, but one production references an undefined nonterminal or does not derive the example it was written from, or the derivation is missing or skips steps
      proficient: The list production is rewritten with EBNF repetition; quote and the booleans are added; the define, lambda, and if productions are correct EBNF and each one derives the example beside it, with the parameter list of lambda parenthesized and the third expression of if optional; every nonterminal appearing on a right-hand side has its own production; the arithmetic expression is derived one cited production per line; and the verification names the blocking production for each rejected string
    - weight: 42
      description: "Grammar Construction and Chomsky Classification (Goals 2, 3)"
      preemerging: The warm-up grammar is not attempted and no classifications are given
      beginning: The warm-up grammar is attempted but generates strings with an odd number of ones, or classifications are assigned without reasons
      progressing: The warm-up grammar is correct and the classifications are correct, but the reasons restate the level name rather than pointing at the shape of the productions, or the empty alternative is placed without saying what would go wrong otherwise
      proficient: The warm-up grammar generates exactly the even-parity strings, with one nonterminal per parity, one terminal consumed per production, the empty alternative on the even nonterminal only, and a line saying what breaks if the odd nonterminal gets one too; every language is classified correctly with a one-sentence reason naming the structural property that forces its level; the regular classifications point at right-linear productions, the s-expression classification reuses the unmatched-parenthesis argument, and the a^n b^n and a^n b^n c^n classifications say what memory each one needs and what the stack can no longer supply for the third block; and the three closing sentences connect the level the atoms need, the level nested s-expressions need, and why a lexer and a parser are separate programs
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Syntax and BNF/EBNF Activity"
      rlink: "Activities/liascript-syntaxbnf.md"
      liapage: true
    - rtitle: "Grammars and the Chomsky Hierarchy Activity"
      rlink: "Activities/liascript-grammars.md"
      liapage: true
    - rtitle: "Functional Programming in Scheme, Part 2 Activity"
      rlink: "Activities/liascript-scheme.md"
      liapage: true
    - rtitle: "BNF/EBNF Tester (the course's own grammar tester: check a string against your grammar and see its parse tree and leftmost derivation)"
      rlink: "../Tools/BNFTester"

tags:
  - grammars
  - syntax
  - theory
  - languages
  - lab

---
This lab is your first practice at writing grammars. You grow four given productions into a real grammar for Scheme, then build a smaller grammar from scratch and place six languages on the Chomsky hierarchy. A grammar is a set of rules saying which strings belong to a language, BNF writes them, and EBNF adds repetition, optional parts, and grouping.

The four productions say nothing about `define`, `lambda`, `if`, or the quote mark, and closing those gaps is the whole lab; derivation trees, ambiguity, precedence, and associativity belong to the next lab. See the course schedule for dates, and the [BNF Workshop practice page]({{ site.baseurl }}/Assignments/BNFWorkshopPractice) for the worked derivation, answers, and reference material.

---

## Getting Started

Keep the [Syntax and BNF/EBNF]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-syntaxbnf.md), [Grammars and the Chomsky Hierarchy]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-grammars.md), and [Scheme, Part 2]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scheme.md) activities open. There is nothing to install.

> **Time budget.** About two and a half hours, plus the write-up: Part 0 half an hour, Part 1 an hour with Step 1.3 the longest, Part 2 forty to fifty minutes.

Use the course notation defined on the [slide](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-syntaxbnf.md#14). Every nonterminal on a right-hand side needs its own production, and the [BNF/EBNF Tester]({{ site.baseurl }}/Tools/BNFTester) reads it.

---

## Part 0: Before You Start

Until `<number>` and `<symbol>` are real productions, every derivation cheats where the worked derivation does.

### The Grammar You Are Extending

Model 1.5 from the *Syntax and BNF/EBNF* activity, in pure BNF:

```ebnf
<expr>  ::= <atom> | <list>
<list>  ::= "(" <exprs> ")"
<exprs> ::= <expr> <exprs> | <empty>
<atom>  ::= <number> | <symbol>
```

`<empty>` is the empty string. The [practice page]({{ site.baseurl }}/Assignments/BNFWorkshopPractice) carries the full leftmost derivation of `(+ 1 (* 2 3))`; five of its steps stand on a rule that does not exist, because no production defines `<symbol>` or `<number>`. Writing those two rules is your job here.

### How to Prepare and Submit Your Writeup

Submit `grammars.md` from the skeleton below, or a `grammars.pdf` if you worked on paper. Put one `## Part N` heading per part and every grammar in a fenced code block, because outside one Markdown treats `<name>` as an HTML tag and `*` as italics.

````text
# CS374 Lab: BNF Workshop
Partners: <your name> and <partner name>   (or: worked alone)

## Part 0: The Number and Symbol Rules
### The number production
```
<grammar here>
```
### The symbol production
### The six test strings
### Rule I am least sure about
## Part 1: Building the Scheme Grammar
### Step 1.1: The EBNF rewrite
### Step 1.2: Booleans and the quote
### Step 1.3: The special forms
### Step 1.4: Arithmetic, without a precedence ladder
### Step 1.5: Verification
## Part 2: Grammar Construction and Chomsky Classification
### Warm-up: the even-parity grammar
### Part 0 productions I am using
### The classification table
### Atoms, s-expressions, and the lexer/parser split
## Reflection
````

### Writing the Number and Symbol Rules

In Scheme `+` is an ordinary name, so `(define add +)` works. Your `<symbol>` must accept ordinary names, bare and comparison operators, and names ending in punctuation such as `null?` and `set!`, and reject anything that should be a number.

> **Do this.**
> 1. Write `<number>` in EBNF down to terminals: optional sign, one or more digits, optional fractional part. Define `<digit>` too.
> 2. Write `<symbol>` in EBNF down to terminals, built from smaller productions, with separate sets for the first character and the rest so a leading digit is impossible. The characters are the letters, the digits, and `+ - * / < > = ? !`.
> 3. Check both against `42`, `-3.5`, `null?`, `<=`, `+`, and `2x`, naming the deciding production for each. If all six come out as expected, look at `+` and `2x` again.
> 4. Name the rule you are least sure about and bring it to class marked uncertain.

A `<symbol>` that allows a digit first makes `42` ambiguous.

---

## Part 1: Building the Scheme Grammar

Work the five steps in order on one running grammar and show it again whenever it changes. By Step 1.5 it should generate the Scheme you write.

### Step 1.1: The EBNF Rewrite

A rule that mentions itself, plus an `<empty>` alternative, is BNF's way of saying "zero or more," and EBNF has an operator for that.

> **Do this.**
> 1. Rewrite `<list>` with EBNF repetition so `<exprs>` is no longer needed, and delete `<exprs>`.
> 2. Write one sentence naming what the EBNF bought you: which production disappeared, and which alternative collapsed.
> 3. Confirm the language is unchanged by naming one string the BNF version generates and checking the EBNF version generates it too, and say in one line why `()` is still legal.

### Step 1.2: Booleans and the Quote

The booleans `#t` and `#f` are atoms; adding them is a one-token change. The quote is more interesting.

> **Do this.**
> 1. Add the booleans to `<atom>`, and say in one line whether they are a new alternative or inside `<symbol>`. (`#t` cannot be a `<symbol>` under most reasonable Part 0 productions.)
> 2. Add a production for the quote: a quote mark followed by any expression, as a new alternative of `<expr>`.
> 3. Does your grammar reject `(1 2 3)`? Trace the string, name the production that accepts or rejects it, and write two or three sentences on what that says about what a grammar can rule out. The [practice page]({{ site.baseurl }}/Assignments/BNFWorkshopPractice) carries the answer.

### Step 1.3: The Special Forms

Check the grammar against code you wrote last week:

```scheme
(define square
  (lambda (n)
    (* n n)))
```

That derives fine, because `define` and `square` are `<symbol>`s and the `lambda` expression is a `<list>` whose first element is a `<symbol>`. Under the current grammar `(if)`, `(define 5 x)`, and `(lambda)` also derive. A grammar that knew these forms would reject all three. Do `define`, `lambda`, and `if`. The [practice page]({{ site.baseurl }}/Assignments/BNFWorkshopPractice) works the four-step method and the three shapes. An `<application>` is any list whose first element is not a reserved word.

> **Do this.**
> 1. Fill the skeleton: replace every `TODO` with an EBNF right-hand side, and make each one derive its example.
>
>    ```ebnf
>    <expr>        ::= <atom> | <quoted> | <special> | <application> | <list>
>    <special>     ::= <define> | <lambda> | <if>
>
>    (* (define square (lambda (n) (* n n)))   -- Scheme assignment, Example 2 *)
>    <define>      ::= TODO
>
>    (* (lambda (n k) (* n k))                 -- Example 2; zero parameters is legal *)
>    <lambda>      ::= TODO
>
>    (* (if (= k 0) 1 (* n (pow n (- k 1))))   -- Example 2; the last expression is optional *)
>    <if>          ::= TODO
>
>    (* (sumlist (list 1 2 3)), (+ 1 2), (map classify '(-3 0 7))  -- everything else *)
>    <application> ::= TODO
>    ```
>
> 2. Read each production against its example token by token, starting at the leftmost `(`, and confirm you run out of both together.
> 3. Name one string your tightened grammar now rejects that the four-production grammar accepted, and trace it to the blocking production.
> 4. Count your productions against the four you started with, and say what happens the next time the language gains a form such as `cond` or `let`.
> 5. `(define x 5)` matches `<define>` and also `<application>`. Say in one or two sentences how you would resolve that ambiguity.

### Step 1.4: Arithmetic, Without a Precedence Ladder

> **Do this.**
> 1. Write a leftmost derivation of `(* (+ 2 3) 4)`, one step per line, expanding the leftmost nonterminal and citing the production, in the format of the worked derivation on the practice page. You may stop at `<number>` and `<symbol>`.
> 2. Count how many productions in your grammar mention `+`, `-`, `*`, or `/` by name.
> 3. Name in one sentence what you would add to write `2 + 3 * 4` and have it mean 14. The activity's Derivation 2 shows the `<expr>`, `<term>`, `<factor>` ladder.

The answer is zero: prefix notation puts the operator where the grammar expects an expression, and the parentheses already said what groups with what.

### Step 1.5: Verify Your Grammar by Hand

> **Do this.**
> 1. Write out your final grammar in one code block, and confirm every name on a right-hand side has its own production.
> 2. Choose three strings your grammar accepts and note the path through the productions in a few words each. Make one hit a boundary: `()`, a `lambda` with no parameters, or an application nested three deep.
> 3. Choose two strings it rejects and name the blocking production for each. Use `(+ 3 4` as one, and argue from the rules: `<list>` is the only production that introduces a `)`, and it introduces exactly one for every `(`, so no derivation terminates without the closing parenthesis.

Confirm with the [BNF/EBNF Tester]({{ site.baseurl }}/Tools/BNFTester) under *Allow EBNF*; if it disagrees, find the production responsible.

---

## Part 2: Grammar Construction and Chomsky Classification

The [practice page]({{ site.baseurl }}/Assignments/BNFWorkshopPractice) explains the four levels of the Chomsky hierarchy and works the even-parity warm-up that exhibits a right-linear grammar. Write the warm-up grammar here, then use its shape for the classifications below.

### Warm-up: Write the Grammar for Even-Parity Binary Strings

The language is every string of `0`s and `1`s with an even number of `1`s; `0`, `11`, `1001`, and the empty string belong, and `1`, `10`, and `111` do not. Fill in the `TODO` and say what would go wrong if `<odd>` also got an `<empty>` alternative:

```ebnf
<even> ::= "0" <even>    (* a zero does not change the parity *)
         | "1" <odd>     (* a one flips it *)
         | TODO          (* the empty string is even *)
<odd>  ::= "0" <odd>
         | "1" <even>
```

Two of the languages below are your Part 0 productions, so check that each is right-linear or expands to it; the practice page works the character-class case (`<digit>`, `<initial>`, `<subseq>`) and carries reference productions.

### The Classification

For each language, name its lowest Chomsky level and the structural property that forces it.

1.  Binary strings with an even number of `1`s, as you built it.
2.  The language of your `<symbol>` production.
3.  The language of your `<number>` production.
4.  Well-formed s-expressions, as your `<list>` production defines them.
5.  Strings of the form `a^n b^n`: some number of `a`s followed by exactly as many `b`s.
6.  Strings of the form `a^n b^n c^n`: equal counts of all three.

The [practice page]({{ site.baseurl }}/Assignments/BNFWorkshopPractice) carries a hint for each of the last two.

> **Do this.**
> 1. Make a table with three columns: Language, Lowest level, Reason.
> 2. For each language, write the structural property a recognizer must remember as the reason, not the level name.
> 3. For languages 1, 2, and 3, point at the shape of the productions and say every one is right-linear, so a fixed number of states suffices. Name the specific rule.
> 4. For language 4, reuse your Step 1.5 rejection of `(+ 3 4`, and say why counting matched parentheses is something no fixed number of states can do when the nesting is arbitrarily deep.
> 5. For languages 5 and 6, work the two hints on the practice page: name what the recognizer must remember and when, which level supplies it, and what `a^n b^n c^n` asks for that `a^n b^n` does not.
> 6. Close with one sentence each: which level do Scheme's atoms need, which level do nested s-expressions need, and what does that split say about why a compiler has both a lexer and a parser? The third sentence connects the first two.

Those three sentences are the point: the lexer assignment asks for the level you named first, and the parser assignment the level you named second.

---

## Deliverables

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `## Part 0` section | Your `<number>` and `<symbol>` productions down to terminals, the six test strings with the deciding production named for each, and the rule you are least sure about | Part 0 |
| `## Part 1` section | The EBNF rewrite, the quote and boolean productions with your answer on `(1 2 3)`, the three special forms filled in with their cost and the `(define x 5)` question answered, the derivation of `(* (+ 2 3) 4)`, and the final grammar with three accepted and two rejected strings | Building the Scheme Grammar |
| `## Part 2` section | The even-parity grammar with its empty alternative justified, six classifications with structural reasons, and the three sentences on atoms, s-expressions, and the lexer/parser split | Grammar Construction and Chomsky Classification |
| `## Reflection` section | Your answers to the Reflection Prompts below | Not weighted; I read them |

## Self-Check Before You Submit

The checklist is on the [practice page]({{ site.baseurl }}/Assignments/BNFWorkshopPractice#self-check-before-you-submit).

## Reflection Prompts

- Which string broke your first draft of a production, and what change fixed it?
- Step 1.2 asked whether your grammar rejects `(1 2 3)`. What did you expect, and did tracing it change how you think about what a parser can catch?
- If you worked in a pair, who did what, and name one thing your partner caught that you would have missed. If you worked alone, note that instead.

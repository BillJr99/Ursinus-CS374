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
    - weight: 45
      description: "Building the Scheme Grammar (Goal 1)"
      preemerging: The grammar is not extended past the four productions you were given
      beginning: The EBNF rewrite or the quote and boolean productions are present, but the special forms are not written, or the productions are prose rather than EBNF
      progressing: The grammar covers the special forms, but one production references an undefined nonterminal or does not derive the example it was written from, or the derivation is missing or skips steps
      proficient: The list production is rewritten with EBNF repetition; quote and the booleans are added; the define, lambda, and if productions are correct EBNF and each one derives the example beside it, with the parameter list of lambda parenthesized and the third expression of if optional; every nonterminal appearing on a right-hand side has its own production; the arithmetic expression is derived one cited production per line; and the verification names the blocking production for each rejected string
    - weight: 45
      description: "Grammar Construction and Chomsky Classification (Goals 2, 3)"
      preemerging: The warm-up grammar is not attempted and no classifications are given
      beginning: The warm-up grammar is attempted but generates strings with an odd number of ones, or classifications are assigned without reasons
      progressing: The warm-up grammar is correct and the classifications are correct, but the reasons restate the level name rather than pointing at the shape of the productions, or the empty alternative is placed without saying what would go wrong otherwise
      proficient: The warm-up grammar generates exactly the even-parity strings, with one nonterminal per parity, one terminal consumed per production, the empty alternative on the even nonterminal only, and a line saying what breaks if the odd nonterminal gets one too; every language is classified correctly with a one-sentence reason naming the structural property that forces its level; the regular classifications point at right-linear productions, the s-expression classification reuses the unmatched-parenthesis argument, and the a^n b^n and a^n b^n c^n classifications say what memory each one needs and what the stack can no longer supply for the third block; and the three closing sentences connect the level the atoms need, the level nested s-expressions need, and why a lexer and a parser are separate programs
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

This **lab** is your first practice at writing grammars.  It is a walkthrough, not a problem set.  You start from four productions you have already seen, and you grow them one step at a time into a real grammar for Scheme.  Then you build a second, smaller grammar from scratch and place six languages on the Chomsky hierarchy.  You may work on paper or in a Markdown file, alone or with a partner.

Three words you need before you start:

- A **grammar** says which strings belong to a language; **BNF** is the notation; **EBNF** adds repetition, optionality and grouping.

The language here is the Scheme you have been writing.  The *Syntax and BNF/EBNF* activity claimed four productions describe every legal Scheme program; Part 0 finds the hole, and `define`, `lambda`, `if` and quote are missing entirely.  Closing those gaps is the whole lab.

**Pair policy.**  You may work in pairs: one partner proposes a production, the other tries to break it.  See the course schedule for dates.

**Left alone on purpose:** derivation trees, ambiguity, precedence and associativity belong to the next lab, the *Grammar and Derivations Workshop*.  Your only job here is productions that separate the language from everything outside it.

---

## Getting Started

Nothing to install or run.  Keep these open while you work:

- [Syntax and BNF/EBNF]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-syntaxbnf.md) (Model 1.5 is the grammar you extend)
- [Grammars and the Chomsky Hierarchy]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-grammars.md) (Part 2 draws on it)
- [Scheme, Part 2]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scheme.md)

Paper or an editor; see the [dev environment]({{ site.baseurl }}/Tutorials/DevEnvironment) for VS Code.  Budget: Part 0 half an hour, Part 1 an hour (Step 1.3 longest), Part 2 forty-five minutes, plus the write-up.

### The EBNF Shortcuts We Use

Notation: `::=`, `<name>`, `"x"`, `|`, `{ X }` zero-or-more, `[ X ]` optional, `( X | Y )`; the [slide](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-syntaxbnf.md#14) defines each.  Use brackets, define every right-hand-side nonterminal, and test with the [tester]({{ site.baseurl }}/Tools/BNFTester).

---

## Part 0: Before You Start

Do this part first, and alone if you like.  Until `<number>` and `<symbol>` are real productions, every derivation cheats exactly where the activity's does.  Read the grammar and the derivation, set your file up from the skeleton, then write the two rules.

### The Grammar You Are Extending

This is Model 1.5 from the *Syntax and BNF/EBNF* activity, pure BNF:

```ebnf
<expr>  ::= <atom> | <list>
<list>  ::= "(" <exprs> ")"
<exprs> ::= <expr> <exprs> | <empty>
<atom>  ::= <number> | <symbol>
```

`<empty>` ends an alternative; the terminals are `(`, `)`, numbers and symbols, and `<expr>` is the start symbol.

A leftmost derivation replaces the leftmost nonterminal at each step.  Here is `(+ 1 (* 2 3))` from the activity, production cited per line:

```text
<expr>
=> <list>                                    [<expr> ::= <list>]
=> ( <exprs> )                               [<list> ::= "(" <exprs> ")"]
=> ( <expr> <exprs> )                        [<exprs> ::= <expr> <exprs>]
=> ( <atom> <exprs> )                        [<expr> ::= <atom>]
=> ( <symbol> <exprs> )                      [<atom> ::= <symbol>]
=> ( + <exprs> )                             [<symbol> => +]
=> ( + <expr> <exprs> )                      [<exprs> ::= <expr> <exprs>]
=> ( + <atom> <exprs> )                      [<expr> ::= <atom>]
=> ( + <number> <exprs> )                    [<atom> ::= <number>]
=> ( + 1 <exprs> )                           [<number> => 1]
=> ( + 1 <expr> <exprs> )                    [<exprs> ::= <expr> <exprs>]
=> ( + 1 <list> <exprs> )                    [<expr> ::= <list>]
=> ( + 1 ( <exprs> ) <exprs> )               [<list> ::= "(" <exprs> ")"]
=> ( + 1 ( <expr> <exprs> ) <exprs> )        [<exprs> ::= <expr> <exprs>]
=> ( + 1 ( <atom> <exprs> ) <exprs> )        [<expr> ::= <atom>]
=> ( + 1 ( <symbol> <exprs> ) <exprs> )      [<atom> ::= <symbol>]
=> ( + 1 ( * <exprs> ) <exprs> )             [<symbol> => *]
=> ( + 1 ( * <expr> <exprs> ) <exprs> )      [<exprs> ::= <expr> <exprs>]
=> ( + 1 ( * <atom> <exprs> ) <exprs> )      [<expr> ::= <atom>]
=> ( + 1 ( * <number> <exprs> ) <exprs> )    [<atom> ::= <number>]
=> ( + 1 ( * 2 <exprs> ) <exprs> )           [<number> => 2]
=> ( + 1 ( * 2 <expr> <exprs> ) <exprs> )    [<exprs> ::= <expr> <exprs>]
=> ( + 1 ( * 2 <atom> <exprs> ) <exprs> )    [<expr> ::= <atom>]
=> ( + 1 ( * 2 <number> <exprs> ) <exprs> )  [<atom> ::= <number>]
=> ( + 1 ( * 2 3 <exprs> ) <exprs> )         [<number> => 3]
=> ( + 1 ( * 2 3 ) <exprs> )                 [<exprs> ::= <empty>]
=> ( + 1 ( * 2 3 ) )                         [<exprs> ::= <empty>]
```

Five steps (`<symbol> => +`, ...) stand on undefined rules; writing them is your job.  The trailing `<exprs>` is the outer list waiting for its `)`.

### How to Prepare and Submit Your Writeup

Submit `grammars.md` from the skeleton below (paper: scanned `grammars.pdf`).  One `## Part N` heading per part; grammars and derivations in fenced code blocks.  Each `> **Do this.**` list says what goes under its heading.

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

In Scheme `+` and `sum` are the same kind of thing: `<symbol>` accepts names, operators and `?`/`!` endings, and rejects numerics.

> **Do this.**
> 1. Write `<number>` to terminals: optional sign, digits, optional `.` plus digits; define `<digit>`.
> 2. Write `<symbol>` from smaller productions, starting characters separate from following ones so a leading digit is impossible (alphabet: letters, digits, `+ - * / < > = ? !`).
> 3. Check both against `42`, `-3.5`, `null?`, `<=`, `+`, `2x`: accepted or not, as what, which production decides.
> 4. Name your least-certain rule and bring it to class.

> **Watch out.** A leading digit in `<symbol>` makes `42` derivable as both `<number>` and `<symbol>`.

---

## Part 1: Building the Scheme Grammar

Work the five steps in order on one running grammar and show it again whenever it changes.  By Step 1.5 it should generate the Scheme you write.

### Step 1.1: The EBNF Rewrite

`<exprs>` plus `<empty>` is BNF for "zero or more"; EBNF's operator removes that production.

> **Do this.**
> 1. Rewrite `<list>` with `{ }`, delete `<exprs>`.
> 2. One sentence: which production disappeared and which alternative collapsed.
> 3. Name a string both versions generate and say why `()` stays legal.

### Step 1.2: Booleans and the Quote

Two things you type repeatedly are missing: `#t`/`#f` and quote.

> **Do this.**
> 1. Add booleans to `<atom>`; `#t` cannot be a `<symbol>` under reasonable Part 0 productions.
> 2. Add quote as an `<expr>` alternative: terminal `'` then any expression.
> 3. **Does your grammar reject `(1 2 3)`?**  Trace it, name the deciding production, write two sentences on what a grammar can rule out.

**No.**  `(1 2 3)` is a well-formed `<list>`; whether its first element is a procedure is a run-time fact, so no production sees it.  Hence separate lexer, parser and interpreter.

### Step 1.3: The Special Forms

Check it against real code:

```scheme
(define square
  (lambda (n)
    (* n n)))
```

It also accepts `(if)`, `(define 5 x)`, `(lambda)`; a form-aware grammar rejects them.  Write `define`, `lambda`, `if` (same method for `cond`/`let`).

**Method:** mark each piece *fixed* (quoted terminal) or *varies* (nonterminal); count one/`{ }`/`[ ]`.

**Form 1: `define`.**  Example `(define square (lambda (n) (* n n)))`; `(define x (+ 3 2))` is the same shape.

| Piece | Fixed or varies | How many |
|---|---|---|
| `(` and `)` | fixed | one each |
| the word `define` | fixed | exactly one |
| the name being defined (`square`, `x`) | varies, and it is always a name | exactly one |
| the value (`(lambda …)`, `(+ 3 2)`) | varies, and it can be any expression | exactly one |


**Form 2: `lambda`.**  Parameters are in their own required parentheses: `"(" { <symbol> } ")"`.

**Form 3: `if`.**  Test and then-branch required, else optional (`[ ]`).

Everything else is `<application>`.

> **Do this.**
> 1. Fill the skeleton: replace every `TODO` with an EBNF right-hand side; each must derive its example.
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
> 2. Check each production against its example token by token.
> 3. Name a rejected string (`(if)` or `(define 5 x)`) and its blocking production.
> 4. Count your productions against four; what happens when `cond`/`let` arrives?
> 5. `(define x 5)` matches both `<define>` and `<application>`; how would you resolve it?

> **Watch out.** No productions for `+ - * /`: `<application>` covers them because the operator is a symbol in first position.

### Step 1.4: Arithmetic, Without a Precedence Ladder

Derive `(* (+ 2 3) 4)`: Scheme source is already the parse tree.

> **Do this.**
> 1. Leftmost derivation against your grammar, one step per line, production cited; stop at `<number>`/`<symbol>`.
> 2. Count productions naming `+ - * /`: zero.
> 3. One sentence: what would make `2 + 3 * 4` mean 14?

Prefix notation puts the operator where an expression belongs and the parentheses say what groups with what: the parens are the parse tree.

### Step 1.5: Verify Your Grammar by Hand

> **Do this.**
> 1. Write the final grammar complete in one code block; confirm every right-hand-side name has its own production.
> 2. Three accepted strings, path noted; include `()` or zero-parameter `lambda`.
> 3. Two rejected strings and their blocking production.  For `(+ 3 4`: only `<list>` introduces `)`, one per `(`, so it cannot terminate.  Second: something Step 1.3 rejects and the old grammar accepted.

> **Confirm with the tester:** paste the grammar into the [BNF/EBNF Tester]({{ site.baseurl }}/Tools/BNFTester) (*Allow EBNF*), run your five strings, and reconcile disagreements before submitting.

---

## Part 2: Grammar Construction and Chomsky Classification

The Chomsky hierarchy ranks languages by recognizer memory; each level contains the one below.

- **Regular:** finitely many states, fixed before input.
- **Context-free:** adds a stack for nesting; regular ⊂ context-free.
- **Context-sensitive:** rewritable tape proportional to input, enough for three counts.
- **Recursively enumerable:** unbounded Turing tape.

Build one grammar first so "finite states" is pointable.

### Warm-up: Write the Grammar for Even-Parity Binary Strings

Strings over `0`/`1` with even parity of `1`s (`0`, `11`, `1001`, `''` belong; `1`, `10`, `111` do not).

1. Only the parity of the count so far matters: two states.
2. Give each its own nonterminal, `<even>`/`<odd>`; `0` stays, `1` flips.  Fill:

```ebnf
<even> ::= "0" <even>    (* a zero does not change the parity *)
         | "1" <odd>     (* a one flips it *)
         | TODO          (* question 4 fills this in *)
<odd>  ::= "0" <odd>
         | "1" <even>
```

4. Only `<even>` gets `<empty>`; say what breaks if `<odd>` does too.  Start symbol `<even>`.

Terminal plus at most one rightmost nonterminal is **right-linear**, and a language is regular exactly when such a grammar generates it.  Left-linear works equally; never mix them.

### Before You Classify: Check Your Part 0 Productions

Two languages below are your Part 0 productions; they must be right-linear or expand to it, with no nonterminal except at an alternative's end.

> **Character-class nonterminals cost nothing:** `<digit>`, `<initial>` and `<subseq>` name terminal sets, so substituting them leaves single characters plus a rightmost nonterminal.  `<expr>` inside `<list>` can contain another list, so expansion never removes it; hence `<list>` needs a stack.

If yours differ, use the reference versions below for Part 2 and say which you replaced; Part 0 was already graded.

```ebnf
<digit>   ::= "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
<number>  ::= [ "-" ] <digit> { <digit> } [ "." <digit> { <digit> } ]
<initial> ::= "a" | "b" | (* ... the rest of the letters ... *)
            | "+" | "-" | "*" | "/" | "<" | ">" | "=" | "?" | "!"
<subseq>  ::= <initial> | <digit>
<symbol>  ::= <initial> { <subseq> }
```

Expanded, those are right-linear; `<list>` is not, because `<expr>` has a `)` after it and can produce another `<list>`.

### The Classification

For each language, name the lowest Chomsky level and give a one-sentence reason naming the structural property.

1.  Even-parity binary strings.
2.  Your `<symbol>` language.
3.  Your `<number>` language.
4.  Well-formed s-expressions (`<list>`).
5.  `a^n b^n`.
6.  `a^n b^n c^n`.

> **Hints.** `a^n b^n`: at the first `b` you must remember an unbounded count of `a`s, which finite states cannot distinguish, so a stack is needed.  `a^n b^n c^n`: the stack count is consumed matching the `b`s, so comparing a third block needs a rewritable tape: context-sensitive.

> **Do this.**
> 1. Table: Language, Lowest level, Reason; reasons name the property, not the level name.
> 2. Languages 1-3 point at right-linear rules.
> 3. Language 4 reuses your `(+ 3 4` argument: depth is unbounded.
> 4. 5-6 use the hints; one sentence on what the third block adds.
> 5. Close with three sentences: atoms' level, s-expressions' level, lexer/parser split.

Those sentences explain why *Build a Lexer* and *Parser* are separate assignments.

---

## Deliverables

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `## Part 0` section | Your `<number>` and `<symbol>` productions down to terminals, the six test strings with the deciding production named for each, and the rule you are least sure about | Part 0 |
| `## Part 1` section | The EBNF rewrite, the quote and boolean productions with your answer on `(1 2 3)`, the three special forms filled in with their cost and the `(define x 5)` question answered, the derivation of `(* (+ 2 3) 4)`, and the final grammar with three accepted and two rejected strings | Building the Scheme Grammar |
| `## Part 2` section | The even-parity grammar with its empty alternative justified, six classifications with structural reasons, and the three sentences on atoms, s-expressions, and the lexer/parser split | Grammar Construction and Chomsky Classification |
| `## Reflection` section | Your answers to the Reflection Prompts below | Not weighted; I read them |

## Self-Check Before You Submit

- [ ] Partners named, or "worked alone".
- [ ] `<number>`/`<symbol>` reach terminals; symbol accepts `+`, `<=`, `null?`, rejects `2x`.
- [ ] Every right-hand-side name has a production; `{ }`/`[ ]` used; special forms derive their examples; derivation cites a production per line.
- [ ] Three accepted/two rejected strings checked; rejections name blocking productions.
- [ ] Even-parity generates `''`, `0`, `11`, `1001` but not `1`, `10`; odd-empty consequence stated.
- [ ] Part 2 reasons name property and memory; `a^n` answers state what is remembered; closing sentences and reflections answered.

## Reflection Prompts

- Which string broke your first production draft, and what fixed it?
- Before tracing `(1 2 3)`, what did you expect, and did it change how you see parser limits?
- Pair work: who did what, and what did your partner catch?

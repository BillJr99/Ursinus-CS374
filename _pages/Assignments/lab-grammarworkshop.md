---
layout: assignment
permalink: /Assignments/GrammarWorkshop
title: "CS374: Principles of Programming Languages - Lab: Grammar and Derivations Workshop"

info:
  coursenum: CS374
  purpose: "To close out the grammars and derivations unit, individually or with a partner: write a full EBNF grammar for the class language, derive programs that prove it produces what you expect, and settle precedence decisions you can defend."
  tilt:
    task: "Individually or with a partner, write a complete EBNF grammar for the class language, produce leftmost derivations and parse trees for two worked programs, and show how the grammar's shape enforces precedence and associativity."
    criteria: "I grade this on a complete and correct EBNF grammar, correct derivations with matching parse trees, and a demonstrated precedence and ambiguity analysis.  The rubric below has the details."
  points: 15
  goals:
    - To write a complete EBNF grammar for the class language's expressions and statements
    - To construct leftmost derivations and parse trees that verify the grammar against concrete programs
    - To explain how grammar structure (the expression ladder) enforces precedence and associativity and eliminates ambiguity
  rubric:
    - weight: 9.5
      description: "Part 0: Before You Start - Derivations, Ambiguity, and Precedence"
      preemerging: No parse trees are drawn
      beginning: One parse tree is drawn, so the ambiguity is asserted rather than shown
      progressing: Two distinct parse trees are drawn for one string, but the grammar is not rewritten to remove the ambiguity, or the associativity trees are missing
      proficient: Two distinct parse trees are drawn for one string of an ambiguous grammar; the grammar is rewritten so only one survives, with the place marked where encoding precedence made a rule harder to read; and both the left- and right-associative trees for 2 - 3 - 4 are drawn, with your language's actual choice confirmed in a REPL
    - weight: 42.5
      description: "EBNF Grammar (Goal 1)"
      preemerging: The grammar is missing most constructs or does not use EBNF notation
      beginning: The grammar covers expressions or statements but not both, or several productions reference undefined nonterminals
      progressing: The grammar is complete but flat, with no precedence levels, so it is ambiguous for arithmetic
      proficient: The grammar covers every expression and statement form of the class language in correct EBNF, with a tiered expression ladder (one production per precedence level) and no undefined nonterminals
    - weight: 22
      description: "Derivations and Parse Trees (Goal 2)"
      preemerging: No derivation is attempted, or the derivations do not follow the submitted grammar
      beginning: One program is derived but with skipped steps, or the parse tree does not match the derivation
      progressing: Both programs are derived with matching trees, but one derivation has a misapplied production
      proficient: Both worked programs have complete leftmost derivations, every step citing the production applied, with parse trees that match the derivations exactly
    - weight: 21
      description: "Precedence and Ambiguity Analysis (Goal 3)"
      preemerging: No analysis, or the analysis restates notes without using the submitted grammar
      beginning: The analysis asserts precedence works but shows no derivation-level evidence
      progressing: The analysis shows the correct tree for the precedence example but does not explain which grammar feature forces it
      proficient: The analysis derives the precedence example, names the exact productions that force multiplication to bind tighter than addition and subtraction to associate left, and shows what a flat one-level grammar would have permitted instead
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Recursive Descent Parsing Activity"
      rlink: "Activities/liascript-recursivedescent.md"
      liapage: true
    - rtitle: "Parsing Expressions and Table-Driven Parsing Activity"
      rlink: "Activities/liascript-parsingexpressions.md"
      liapage: true
    - rtitle: "Derivations, Parse Trees, Ambiguity, and Precedence Activity"
      rlink: "Activities/liascript-derivationsambiguity.md"
      liapage: true
    - rtitle: "BNF/EBNF Tester (the course's own grammar tester: check a string against your grammar and see its parse tree and leftmost derivation)"
      rlink: "../Tools/BNFTester"

tags:
  - grammars
  - parsing
  - languages
  - lab

---

You write the EBNF grammar for the class language, then prove it by deriving two real programs from it and drawing their parse trees.  Hand in one file, `grammar.md`.  Keep it: the [Parser assignment]({{ site.baseurl }}/Assignments/Parser) transcribes it function by function, one production per parsing function.

**Pair policy.**  Work alone or in a pair.  Both names go at the top of `grammar.md`, and you both get the same grade.  The Parser assignment stays individual.

- **Build:** a complete EBNF grammar, a disambiguation of a flat grammar, and derivations with trees for two programs.
- **Hand in:** `grammar.md`.  See [Deliverables](#deliverables).
- **Run:** `python3 --version` in `cs374-grammar`, and the [BNF/EBNF Tester]({{ site.baseurl }}/Tools/BNFTester) for your grammar.
- **Graded on:** the rubric on this page: Part 0 (9.5 points), the grammar (42.5), derivations and trees (22), and the precedence analysis (21).

Budget about three hours.  See the course schedule for the assigned and due dates.

---

## Before You Start

This is a paper lab.  Set up one folder:

```bash
mkdir -p cs374-grammar
cd cs374-grammar
python3 --version
```

Any Python 3.10 or newer is fine.  If your machine is not set up, follow the [dev environment page]({{ site.baseurl }}/Tutorials/DevEnvironment); if the terminal is new to you, read the [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) first.

Put everything in `grammar.md`: a title line, a `Partners:` line (or "worked alone"), and `## Part 0` through `## Part 3`, named as the parts of this page.  Write grammars in blocks labeled `ebnf` and derivations and trees in blocks labeled `text`:

````text
# CS374 Lab: Grammar and Derivations Workshop
Partners: <your name> and <partner name>   (or: worked alone)

## Part 0: Before You Start - Derivations, Ambiguity, and Precedence

```ebnf
expr ::= expr PLUS expr
       | INT
```
````

Outside a code block, Markdown reads `*` as italics and collapses the spacing that holds a tree together.

Repetition can be written `( X )*` or `{ X }` (zero or more) and option as `( X )?` or `[ X ]`; they mean the same thing.  Terminals are your Lexer's token names in all caps, except a name such as `x`, written `symbol` here and `IDENT` in the Lexer.  A name on a right-hand side that never appears on a left-hand side is undefined, the most common way to lose Part 1 points.

---

## Part 0: Derivations, Ambiguity, and Precedence

Do Part 0 first, and alone even if you do the rest in a pair.  A grammar is ambiguous when one string has two different parse trees.  Precedence says which operator binds tighter; associativity says how a chain of the same operator groups.

### Step 0.1: Show That a Flat Grammar Is Ambiguous

```ebnf
expr ::= expr PLUS expr
       | expr MINUS expr
       | expr STAR expr
       | INT
```

Pick a string with at least three operands and two different operators, for example one that mixes `-` and `*`.  Do not reuse the `a + b * c` string that Part 3 draws.

Draw two distinct parse trees for it in `text` blocks under `## Part 0`, each following the grammar above exactly.  If you can find only one tree, add a second, different operator.  Under each tree write the parenthesized expression and its value.

### Step 0.2: Rewrite the Grammar So Only One Tree Survives

Rewrite the grammar in an `ebnf` block so it encodes precedence and associativity: one production per level, each mentioning only itself and the level below.  A right-hand side with `expr` on both ends stays ambiguous.

Redraw your Step 0.1 string under the new grammar, try the second tree again, and write one sentence naming the production that now forbids it.  Mark the rule that got harder to read with a `//` comment saying what it used to say.  Part 3 asks you to defend that cost.

Check it with the [BNF/EBNF Tester]({{ site.baseurl }}/Tools/BNFTester) in *Token notation* with a stream such as `INT MINUS INT STAR INT`.  With *Allow EBNF* off it reports the flat grammar's two trees; ticked, your rewrite gives one.

### Step 0.3: Draw Both Associativities for 2 - 3 - 4

Draw the left-associative tree, which groups `(2 - 3) - 4`, and the right-associative tree, which groups `2 - (3 - 4)`, in two `text` blocks.  Compute both by hand and write the values under the trees.

Ask a language rather than guessing: from `cs374-grammar`, run `python3 -c "print(2 - 3 - 4)"` (or the same expression in another language's REPL).  `-5` means left grouping, `3` means right.  Paste the command and output into Part 0 with one sentence naming your language's associativity.

---

## Part 1: The EBNF Grammar

Write the complete EBNF grammar for the class language used in the Lexer and Parser assignments and available for interpreter work in the Team Language Project.  Cover:

- `let`, assignment, and `print` statements
- `if`/`else`
- `while` with blocks
- expressions over numbers, strings, booleans, identifiers, calls, and the arithmetic, comparison, and logical operators

Structure the expression productions as a ladder: one production per precedence level, from `or` at the top down through `and`, comparison, additive, multiplicative, unary, and primary.  The Parser assignment transcribes this shape into functions, one function per production, so its shape matters more than its length.

### Step 1.1: Write the Statement Productions

Open an `ebnf` block under `## Part 1`.  Write statements first: for each form, check a two-line program against your production token by token.  If your Lexer emits a token the production does not mention, the production is wrong.

A note on one decision you must make: how does an optional `else` attach, and to what?  Write a comment on that production saying what you chose.  Add a comment on any other production where you made a design decision, such as whether comparisons chain.

### Step 1.2: Write the Expression Ladder

Continue the same block with the ladder.  Each level is built out of the level below it and mentions only its own operators, so `or` sits at the top and `primary` at the bottom.  Two decisions are yours and the comments should say which you took:

- Where a call such as `f(x, 1)` belongs: its own level between `unary` and `primary`, or folded into `primary`.
- Where `unary` sits.  A prefix operator has no left operand and no `( ... )*` loop.  Put it below `multiplicative` (so `-2 * 3` groups as `(-2) * 3`) and above `primary` (so `-(1 + 2)` negates the whole sum).  The Lexer emits one `MINUS` token; position separates the two uses.

The tokens for the operators are the Lexer's: `OR`, `AND`, `LT`, `LE`, `GT`, `GE`, `EQEQ`, `NEQ`, `PLUS`, `MINUS`, `STAR`, `SLASH`, `NOT`.

> **Checkpoint: why does `and` bind tighter than `or`?**  Argue it in a short paragraph under `## Part 1` using `a or b and c`, after sketching a derivation that walks every level in order.

> **Checkpoint: try to break it.**  Write a five-token program the grammar derives wrongly or cannot derive.  Keep a tally of which production takes the most rounds; the first Reflection Prompt asks.

---

## Part 2: Derivations and Parse Trees

Produce a leftmost derivation and matching parse tree for two programs, citing the production at every step: program 1 `let x = 1 + 2 * 3;`, program 2 `while x < 10 { x = x + 1; }`.  Use your Part 1 grammar; a derivation that does not follow it earns nothing, so fix the grammar and note that you did.

Under `## Part 2`, write each program with its token sequence below it.  Program 1 is `LET symbol EQ INT PLUS INT STAR INT SEMICOLON`, nine terminals.  Derive from `program`, one `=>` line per step, rewriting the leftmost nonterminal and citing the production, including how many times a `( ... )*` group was used.  Walk every ladder level, even those with no operator at this input; expect somewhat over a dozen lines.

Draw the parse tree in a second `text` block: every internal node is a nonterminal from the derivation, every leaf a token, reading left to right as the sequence.  Program 2 exercises `while_stmt`, `block`, `assign_stmt`, and `comparison`, and its tree is wider; check it in the Markdown preview.

> **If it fails.**  The three usual problems:
> - The derivation skipped a ladder level.  Every level between `expr` and the leaf must appear, even when it has no operator at this input.
> - The tree has a node the derivation never produced, or is missing one it did.  They must match exactly.
> - The final line has the wrong number of terminals, which almost always means a `SEMICOLON` or a brace was dropped.

---

## Part 3: Precedence and Ambiguity

Using your derivation of program 1, explain which productions force `*` to bind tighter than `+`.  Show the wrong second tree that a flat single-level expression grammar would also permit.  Then state how your grammar makes `1 - 2 - 3` associate left, and verify with a three-line derivation sketch.

Here is what ambiguity looks like, so the "wrong second tree" has a model.  Under this flat grammar, the string `a + b * c` has two parse trees.

```ebnf
expr ::= expr PLUS expr
       | expr STAR expr
       | symbol
```

```text
   Tree A: a + (b * c)                      Tree B: (a + b) * c

               expr                                    expr
          _____/|\_____                           _____/|\_____
         /      |      \                         /      |      \
       expr    PLUS    expr                    expr    STAR    expr
        |          ____/|\____             ____/|\____          |
        |         /     |     \           /     |     \         |
    symbol(a)   expr   STAR   expr      expr   PLUS   expr  symbol(c)
                 |             |         |             |
             symbol(b)     symbol(c) symbol(a)     symbol(b)
```

Nothing in the flat grammar prefers Tree A, so a parser has no basis for choosing; that is ambiguity.  Your ladder fixes it: with `STAR` below `PLUS`, Tree B has no derivation.

### Step 3.1: Name the Productions That Force Precedence

In your Part 2 derivation, find the step where `1 + 2 * 3` split at `PLUS` and the later step where `2 * 3` split at `STAR`.  Name both productions and explain why the `STAR` step had to happen below the `PLUS` step.

Then write a flat one-level grammar for `1 + 2 * 3` (the Part 0 or the example grammar above will do; say which), draw the tree that groups `(1 + 2) * 3`, and write its value next to the correct tree's value.  State in one sentence which production of your ladder makes this tree impossible.

### Step 3.2: Show That 1 - 2 - 3 Associates Left

Associativity is decided by which side a production's own name sits on.  In `additive ::= additive MINUS multiplicative | multiplicative`, the name is on the *left*, so the rule is left-recursive and the operator left-associative: each new `MINUS` attaches above what was parsed, giving `(1 - 2) - 3 = -4`.  Move the name right, `additive ::= multiplicative MINUS additive | multiplicative`, and the top splits at the *first* `MINUS`, giving `1 - (2 - 3) = 2`.  Allow the name on both sides and both trees are legal, which is Part 0's ambiguity.

Write one or two sentences saying how your grammar makes `1 - 2 - 3` group as `(1 - 2) - 3`: name the production and the side its own name sits on, or, if you used the `( MINUS multiplicative )*` form, the parser loop that supplies the grouping (see the watch-out below).

Then explain in two or three sentences why this production must not be right-associative.  Write the right-recursive version, compute `1 - 2 - 3` under it, and say which answer a programmer would expect.  Say why addition alone would not have revealed the problem.

Verify with a three-line derivation sketch in a `text` block: start at your additive level, apply its production once to expose both `MINUS` tokens, and show where the left group forms.  Three lines is a sketch, not a full derivation down to tokens.

> **Watch out.**  A `( MINUS multiplicative )*` group yields a flat list, which by itself says nothing about grouping.  Say where your left grouping comes from: the grammar's shape, or the parser's left-fold loop the Parser assignment describes.  An analysis that does not say is not finished.

---

## Deliverables

Submit `grammar.md` containing all parts, with your name (and your partner's, if you worked in a pair) at the top.  The Parser assignment supplies its own arithmetic grammar, so you do not submit this one again there.  Keep it as an example for your Team Language Project, where your team writes and documents a grammar of its own.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `grammar.md`, `## Part 0` | Two trees for one string with their values, the disambiguated rewrite with the marked rule, both `2 - 3 - 4` trees, and the REPL command with its output | Part 0 |
| `grammar.md`, `## Part 1` | The complete EBNF grammar in one `ebnf` block, statements then ladder, with design decisions commented and no undefined nonterminals, followed by the `or`/`and` precedence paragraph | EBNF Grammar |
| `grammar.md`, `## Part 2` | Each program's token sequence, its leftmost derivation with a production cited on every line, and its matching parse tree | Derivations and Parse Trees |
| `grammar.md`, `## Part 3` | The precedence paragraph naming both productions, the flat grammar's wrong tree with both values, the associativity statement, the right-associative counterexample, and the three-line sketch | Precedence and Ambiguity Analysis |

---

## Reflection Prompts

- Which production did you revise most often, and what problem made you change it the last time?
- If you worked in a pair, who did what, and name one thing your partner caught that you would have missed.  If you worked alone, note that instead.

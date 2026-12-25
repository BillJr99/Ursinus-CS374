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
    - weight: 10
      description: "Part 0: Before You Start - Derivations, Ambiguity, and Precedence"
      preemerging: No parse trees are drawn
      beginning: One parse tree is drawn, so the ambiguity is asserted rather than shown
      progressing: Two distinct parse trees are drawn for one string, but the grammar is not rewritten to remove the ambiguity, or the associativity trees are missing
      proficient: Two distinct parse trees are drawn for one string of an ambiguous grammar; the grammar is rewritten so only one survives, with the place marked where encoding precedence made a rule harder to read; and both the left- and right-associative trees for 2 - 3 - 4 are drawn, with your language's actual choice confirmed in a REPL
    - weight: 45
      description: "EBNF Grammar (Goal 1)"
      preemerging: The grammar is missing most constructs or does not use EBNF notation
      beginning: The grammar covers expressions or statements but not both, or several productions reference undefined nonterminals
      progressing: The grammar is complete but flat, with no precedence levels, so it is ambiguous for arithmetic
      proficient: The grammar covers every expression and statement form of the class language in correct EBNF, with a tiered expression ladder (one production per precedence level) and no undefined nonterminals
    - weight: 23
      description: "Derivations and Parse Trees (Goal 2)"
      preemerging: No derivation is attempted, or the derivations do not follow the submitted grammar
      beginning: One program is derived but with skipped steps, or the parse tree does not match the derivation
      progressing: Both programs are derived with matching trees, but one derivation has a misapplied production
      proficient: Both worked programs have complete leftmost derivations, every step citing the production applied, with parse trees that match the derivations exactly
    - weight: 22
      description: "Precedence and Ambiguity Analysis (Goal 3)"
      preemerging: No analysis, or the analysis restates notes without using the submitted grammar
      beginning: The analysis asserts precedence works but shows no derivation-level evidence
      progressing: The analysis shows the correct tree for the precedence example but does not explain which grammar feature forces it
      proficient: The analysis derives the precedence example, names the exact productions that force multiplication to bind tighter than addition and subtraction to associate left, and shows what a flat one-level grammar would have permitted instead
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

**Pair policy.**  You may work alone or in a pair.  In a pair, one partner proposes a production and the other tries to break it with a program the rule derives wrongly.  Both names go at the top of `grammar.md`, and you both get the same grade.  The Parser assignment stays individual, though you may both build on this grammar.

- **Build:** a complete EBNF grammar, a disambiguation of a flat grammar, and derivations with trees for two programs.
- **Hand in:** `grammar.md`.  See [Deliverables](#deliverables).
- **Run:** `python3 --version` in `cs374-grammar`, and the [BNF/EBNF Tester]({{ site.baseurl }}/Tools/BNFTester) for your grammar.
- **Graded on:** the rubric on this page: Part 0 (10 points), the grammar (45), derivations and trees (23), and the precedence analysis (22).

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

Two notations for repetition are in use in this course and mean the same thing: `( X )*` and `{ X }` are zero or more, and `( X )?` and `[ X ]` are zero or one.  Use either.  Terminals are your Lexer's token names in all caps, except a name such as `x` or `count`, which is written `symbol` here and is the Lexer's `IDENT`.  A name on a right-hand side that never appears on a left-hand side is undefined, and it is the most common way to lose points on Part 1.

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

Draw two distinct parse trees for it in `text` blocks under `## Part 0`.  Both must follow the grammar above exactly: every node's children are one of its four right-hand sides.  If you can only find one tree, your string probably has a single operator; add a second, different one.  Under each tree, write the parenthesized expression it stands for and the value it computes.

### Step 0.2: Rewrite the Grammar So Only One Tree Survives

Rewrite the grammar in an `ebnf` block so it encodes precedence and associativity.  One production per precedence level, each mentioning only itself (at most on one side) and the level below it, is the shape to imitate.  A right-hand side that still has `expr` on both ends, such as `expr ::= expr PLUS expr`, stays ambiguous no matter how many levels you add.

Redraw your Step 0.1 string under the new grammar, try to draw the second tree again, and write one sentence saying which production now forbids it.  Mark the rule that got harder to read with a comment (`//` to the end of the line) saying what it used to say and why it changed.  Part 3 asks you to defend that readability cost.

Check it with the [BNF/EBNF Tester]({{ site.baseurl }}/Tools/BNFTester) after you have drawn the trees by hand.  Choose *Token notation*: bare rule names, UPPERCASE tokens, and a token stream such as `INT MINUS INT STAR INT` as the input.  Leave *Allow EBNF* off for the flat grammar and it reports the ambiguity with two trees; tick it for your rewrite and the same string comes back with one.  Its leftmost derivations also give you something to compare your Part 2 derivations against.

### Step 0.3: Draw Both Associativities for 2 - 3 - 4

Draw the left-associative tree, which groups `(2 - 3) - 4`, and the right-associative tree, which groups `2 - (3 - 4)`, in two `text` blocks.  Compute both by hand and write the values under the trees.

Then ask a language rather than guessing.  From the `cs374-grammar` folder, run `python3 -c "print(2 - 3 - 4)"`; in JavaScript, `node -e "console.log(2 - 3 - 4)"`; in another language, evaluate the same expression in its REPL.  You get one number: `-5` means the language grouped left and `3` means it grouped right.  Paste the command and its output into Part 0 with one sentence naming the associativity your language uses.

---

## Part 1: The EBNF Grammar

Write the complete EBNF grammar for the class language used in the Lexer and Parser assignments and available for interpreter work in the Team Language Project.  Cover:

- `let`, assignment, and `print` statements
- `if`/`else`
- `while` with blocks
- expressions over numbers, strings, booleans, identifiers, calls, and the arithmetic, comparison, and logical operators

Structure the expression productions as a ladder: one production per precedence level, from `or` at the top down through `and`, comparison, additive, multiplicative, unary, and primary.  The Parser assignment transcribes this shape into functions, one function per production, so its shape matters more than its length.

### Step 1.1: Write the Statement Productions

Open an `ebnf` block under `## Part 1`.  Statements are the easier half, and finishing them first gives you a `program` production to hang everything else on.  For each statement form, write a two-line program that uses it and read your production against it token by token.  If your Lexer would produce a token your production does not mention, the production is wrong.

A note on one decision you must make: how does an optional `else` attach, and to what?  Write a comment on that production saying what you chose.  Add a comment on any other production where you made a design decision, such as whether comparisons chain.

### Step 1.2: Write the Expression Ladder

Continue the same block with the ladder.  Each level is built out of the level below it and mentions only its own operators, so `or` sits at the top and `primary` at the bottom.  Two decisions are yours and the comments should say which you took:

- Where a call such as `f(x, 1)` belongs.  A call is a primary followed by an argument list in parentheses; give it its own level between `unary` and `primary`, or fold it into `primary`.
- Where `unary` sits.  A prefix operator comes before its operand, so `unary` has no left operand and no `( ... )*` loop.  Its place on the ladder sets its precedence: below `multiplicative`, so `-2 * 3` groups as `(-2) * 3`, and above `primary`, so `-(1 + 2)` negates the whole parenthesized sum.  The Lexer emits the same `MINUS` token for `a - b` and `-b`; the grammar tells them apart by position.

The tokens for the operators are the Lexer's: `OR`, `AND`, `LT`, `LE`, `GT`, `GE`, `EQEQ`, `NEQ`, `PLUS`, `MINUS`, `STAR`, `SLASH`, `NOT`.

> **Checkpoint: why does `and` bind tighter than `or`?**  Make that argument in a short paragraph under `## Part 1`, using `a or b and c`.  Before you write it, sketch the derivation of that string from `expr` and confirm that your grammar produces each level in order, `or_expr` to `and_expr` to `comparison` and on down to `primary`, never skipping one.

> **Checkpoint: try to break it.**  Hand the grammar to your partner, or attack it yourself.  Write a five-token program that the grammar derives wrongly or cannot derive at all.  Every production that survives a serious attempt at breaking it is one you will not have to reopen during the Parser assignment.  The first Reflection Prompt asks which production took the most rounds, so keep a tally.

---

## Part 2: Derivations and Parse Trees

Produce a leftmost derivation and the matching parse tree for two programs, citing the production applied at every step.  Program 1 is `let x = 1 + 2 * 3;` and program 2 is `while x < 10 { x = x + 1; }`.  These derivations use your Part 1 grammar, not the worked example's; they are the proof that the grammar produces what you expect.  A derivation that does not follow the submitted grammar earns nothing, so if a step needs a production you do not have, fix the grammar in Part 1 and note that you did.

Under `## Part 2`, write each program with its token sequence on the line below it, using your Lexer's token names.  Program 1's sequence is `LET symbol EQ INT PLUS INT STAR INT SEMICOLON`, nine terminals.  Derive from `program`, one `=>` line per step, rewriting the leftmost nonterminal only and citing the production at the right of each line, including how many times any `( ... )*` group was used.  Walk every level of the ladder: getting from `expr` down to an `INT` passes through every level in between, even the ones with no operator at this input, and each pass is one cited step.  Expect the derivation to run somewhat over a dozen lines because of the ladder; that length is correct.

Draw the parse tree in a second `text` block.  Every internal node is a nonterminal from your derivation, every leaf is a token, and the leaves read left to right as the token sequence.  Program 2 exercises `while_stmt`, `block`, `assign_stmt`, and the `comparison` level, and its tree is wider than program 1's, so leave room and check it in the Markdown preview.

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

Same string, same grammar, two trees, two meanings.  Nothing in the flat grammar prefers Tree A, so a parser built from it has no basis for choosing, and that is what ambiguous means.  Your ladder is the fix: with `STAR` confined to a lower level than `PLUS`, Tree B has no derivation at all, because no production ever puts a `STAR` node above a `PLUS` node.

### Step 3.1: Name the Productions That Force Precedence

In your Part 2 derivation of program 1, find the step where `1 + 2 * 3` split at the `PLUS`, and the later step where `2 * 3` split at the `STAR`.  Write a short paragraph naming those two productions and explaining why the `STAR` step had to happen below the `PLUS` step: which production contains `PLUS`, which contains `STAR`, and which one is built from the other.

Then write a flat one-level grammar for `1 + 2 * 3` (the Part 0 or the example grammar above will do; say which), draw the tree that groups `(1 + 2) * 3`, and write its value next to the correct tree's value.  State in one sentence which production of your ladder makes this tree impossible.

### Step 3.2: Show That 1 - 2 - 3 Associates Left

Associativity is decided by which side of a production its own name sits on.  In `additive ::= additive MINUS multiplicative | multiplicative`, the name `additive` appears on the *left* of `MINUS`, so the rule is left-recursive and the operator is left-associative.  The left operand is the only place a chain can keep growing, so each new `MINUS` attaches above everything parsed so far, and the earlier subtraction ends up deeper in the tree.  For `1 - 2 - 3`, the top `additive` splits at the second `MINUS`; its left child is itself an `additive` holding `1 - 2`.  That inner subtree is evaluated first, which gives `(1 - 2) - 3 = -4`.  Move the name to the right, as in `additive ::= multiplicative MINUS additive | multiplicative`, and the same reasoning tags the rule right-associative: the chain grows on the right, the top splits at the *first* `MINUS`, and you get `1 - (2 - 3) = 2`.  Allow the name on both sides, as in `additive ::= additive MINUS additive`, and both trees are legal, which is the ambiguity of Part 0.

Write one or two sentences saying how your grammar makes `1 - 2 - 3` group as `(1 - 2) - 3`: name the production and the side its own name sits on, or, if you used the `( MINUS multiplicative )*` form, the parser loop that supplies the grouping (see the watch-out below).

Then explain in two or three sentences why this production must not be right-associative.  Write the right-recursive version, compute `1 - 2 - 3` under it, and say which answer a programmer would expect.  Say why addition alone would not have revealed the problem.

Verify with a three-line derivation sketch in a `text` block: start at your additive level, apply its production once to expose both `MINUS` tokens, and show where the left group forms.  Three lines is a sketch, not a full derivation down to tokens.

> **Watch out.**  A `( MINUS multiplicative )*` group produces a flat list of three operands at one level, and a flat list by itself does not say which two group first.  Decide where the left grouping comes from and say so.  It can come from the grammar's shape, as in the left-recursive form above, or from the parser's left-fold loop that the Parser assignment describes for the `*` form.  Either is defensible, but an analysis that does not say which it relies on is not finished.

---

## Deliverables

Submit `grammar.md` containing all parts, with your name (and your partner's, if you worked in a pair) at the top.  Keep it: when the Parser assignment arrives, its Part 1 asks you to include this grammar and refine it if the coding surfaces issues.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `grammar.md`, `## Part 0` | Two trees for one string with their values, the disambiguated rewrite with the marked rule, both `2 - 3 - 4` trees, and the REPL command with its output | Part 0 |
| `grammar.md`, `## Part 1` | The complete EBNF grammar in one `ebnf` block, statements then ladder, with design decisions commented and no undefined nonterminals, followed by the `or`/`and` precedence paragraph | EBNF Grammar |
| `grammar.md`, `## Part 2` | Each program's token sequence, its leftmost derivation with a production cited on every line, and its matching parse tree | Derivations and Parse Trees |
| `grammar.md`, `## Part 3` | The precedence paragraph naming both productions, the flat grammar's wrong tree with both values, the associativity statement, the right-associative counterexample, and the three-line sketch | Precedence and Ambiguity Analysis |

---

## Self-Check Before You Submit

- [ ] Both partners are named at the top of `grammar.md`, or the top says you worked alone.
- [ ] Part 0 has two distinct trees for one string, a rewritten grammar with the harder-to-read rule marked, both `2 - 3 - 4` trees, and the REPL command with its output.
- [ ] The Part 1 ladder has one production per precedence level, `or` through `primary`; the grammar covers every statement form in the Part 1 list; every nonterminal on a right-hand side is defined on a left-hand side; and the `or`/`and` paragraph is written.
- [ ] Both Part 2 derivations rewrite the leftmost nonterminal at every step, cite a production on every line, end in exactly the program's token sequence, and match their parse trees node for node.
- [ ] Part 3 names the productions that force precedence, shows the flat grammar's wrong tree, and includes the `1 - 2 - 3` associativity statement, the right-associative counterexample, and the three-line sketch with a stated source of left grouping.
- [ ] Grammars are in `ebnf` blocks, derivations and trees are in `text` blocks, and the Markdown preview shows the trees intact.

---

## Reflection Prompts

- Which production did you revise most often, and what problem made you change it the last time?
- If you worked in a pair, who did what, and name one thing your partner caught that you would have missed.  If you worked alone, note that instead.

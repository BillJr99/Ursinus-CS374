<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-parsing2.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md
        https://raw.githubusercontent.com/liaTemplates/WebDev/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Parsing, Part 2: LR Tables, Conflicts, and Flex and Bison

Recursive descent is top-down: it predicts what comes next.  The industrial alternative works **bottom-up**.  An **LR parser** shifts tokens onto a stack, and when a whole right-hand side sits on top it reduces them to one nonterminal, following a table.  You need this picture for the [Parser assignment](https://www.billmongan.com/Ursinus-CS374-Fall2026/Assignments/Parser), which asks you to build that table for a calculator and then get the same machine from Flex and Bison.

## Learning Goals

By the end of this activity, you will be able to:

1. Execute a shift-reduce parse by hand, and read ACTION/GOTO tables a generator produced from a grammar
2. Explain why left-recursive rules that defeat recursive descent are natural to an LR parser
3. Identify shift-reduce and reduce-reduce conflicts, and name the restructuring or precedence declaration that resolves each
4. Choose between a hand-written descent parser and a generated table-driven one for a language design

> **Before You Begin:** the expression ladder from *Parsing Expressions, Part 1*, and what FIRST and FOLLOW mean informally: the tokens that can begin a phrase, and the tokens that can come right after one.  Allison, Chapter 5 (pushdown automata) is the background reading; an LR parser is a pushdown automaton driven by a table.

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Think each model and question through on your own first, then talk it over.  The Recorder posts your answers to the Class Activity Questions discussion board, and the Presenter reports out wherever you disagreed.

---

## How Today Runs

| Segment | What your team does |
|---------|---------------------|
| Part I: the shift-reduce idea | Trace `2 + 3`, build the ACTION/GOTO table by hand, drive the machine (CTQs 3.1-3.4) |
| Part II: conflicts and choices | Diagnose the dangling else and fill the technology matrix (CTQs 4.1-4.3) |
| Part III: Flex and Bison | Build the small grammar, break `%left` on purpose, read the conflict report (CTQs 5.1-5.6) |
| Part IV: canonical LR(1) | Follow FIRST, closure, every GOTO, the table (CTQs 8.1-10.4) |

---

# Part I: The Shift-Reduce Idea

An LR parser keeps a stack and looks at one input token.  Each step consults a table and makes one of two moves: **shift** pushes the next token, **reduce** pops a complete right-hand side and pushes its left-hand nonterminal.  It accepts when the stack holds exactly the start symbol and the input is exhausted.  This is a rightmost derivation discovered backwards, so the tree grows from the leaves up.  That is why left recursion is not merely tolerated but preferred: the parser simply reduces `E + T` to `E` whenever the completed handle appears.

Using the ladder (`E -> E + T | T`, `T -> T * F | F`, `F -> num | ( E )`), the parse of `2 + 3`:

| Stack | Input | Action |
|-------|-------|--------|
| | `2 + 3 $` | shift |
| `2` | `+ 3 $` | reduce `F -> num` |
| `F` | `+ 3 $` | reduce `T -> F` |
| `T` | `+ 3 $` | reduce `E -> T` |
| `E` | `+ 3 $` | shift |
| `E +` | `3 $` | shift |
| `E + 3` | `$` | reduce `F -> num`, then `T -> F` |
| `E + T` | `$` | reduce `E -> E + T` |
| `E` | `$` | **accept** |

The three reductions before the `+` are necessary because the production that will consume the `+` needs an `E` on the stack, not a bare `num`.

## Building the Table by Hand

A table is a finite automaton over **items**: a production with a dot showing how much of the right-hand side is already seen.  Augment the grammar with `0. E' -> E`, then apply two rules.

**Closure.**  If the dot sits before a nonterminal, add every production for it with the dot at the front, until nothing new appears.  From `E' -> . E` this gives seven items, and they are state `I0`.  Standing at the start, the parser is simultaneously about to parse an `E`, a `T`, an `F`, a `num`, and a `(`; it commits to nothing until it sees a token.

**GOTO.**  `GOTO(I, X)` advances the dot past `X` in every item with the dot before `X`, then closes.  `GOTO(I0, T)` advances `E -> . T` and `T -> . T * F` into `I2 = { E -> T . , T -> T . * F }`.  This one state decides precedence: it holds a completed item (reduce) and an item expecting `*` (shift), so the lookahead token chooses.

Reading every transition gives twelve states; the nine you need without parentheses:

| State | Items |
|---|---|
| `I0` | the seven items above |
| `I1` | `E' -> E .` , `E -> E . + T` |
| `I2` | `E -> T .` , `T -> T . * F` |
| `I3` | `T -> F .` |
| `I4` | `F -> num .` |
| `I6` | `E -> E + . T` , `T -> . T * F` , `T -> . F` , `F -> . num` , `F -> . ( E )` |
| `I7` | `T -> T * . F` , `F -> . num` , `F -> . ( E )` |
| `I8` | `E -> E + T .` , `T -> T . * F` |
| `I9` | `T -> T * F .` |

Now read the table off the states: a dot before a terminal means *shift*; a completed item means *reduce by that production* on every token in FOLLOW of its left side; `E' -> E .` on `$` means accept.  With `FOLLOW(E) = { + ) $ }` and `FOLLOW(T) = FOLLOW(F) = { * + ) $ }`:

| State | `num` | `*` | `+` | `$` | -> E | -> T | -> F |
|---|---|---|---|---|---|---|---|
| 0 | s4 | | | | 1 | 2 | 3 |
| 1 | | | s6 | **accept** | | | |
| 2 | | s7 | r2 | r2 | | | |
| 3 | | r4 | r4 | r4 | | | |
| 4 | | r5 | r5 | r5 | | | |
| 6 | s4 | | | | | 8 | 3 |
| 7 | s4 | | | | | | 9 |
| 8 | | s7 | r1 | r1 | | | |
| 9 | | r3 | r3 | r3 | | | |

Row 2 is where `*` binds tighter than `+`: on `*` it shifts, on `+` or `$` it reduces `E -> T`.  Nobody decided that at run time; it fell out of the item set.  In recursive descent the same fact lives in the shape of your function calls.  The [LR construction tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LRConstruction) carries the same construction through every state on a smaller grammar.

## From FOLLOW to Lookaheads

The table above reduces on FOLLOW, which is SLR.  Canonical **LR(1)** puts a lookahead in every item: `[A -> w . B z, a]` means "inside `A -> w B z`, having seen `w`; once done, `a` comes next."  Closure adds `[B -> . r, b]` for every `b` in `FIRST(z a)`, or `a` itself when `z` is empty.  On `0 S' -> S`, `1 S -> X y x`, `2 X -> x X`, `3 X -> y`:

```text
[S' -> . S, $]
[S  -> . X y x, $]      the dot is before X and y follows, so X gets lookahead y
[X  -> . x X, y]
[X  -> . y, y]
```

This grammar keeps eight states; only the reduce rows change.  Run both tables on `xyx`, which is not in the language:

<!-- run: id=cs374-liascript-parsing2-1 viz=env -->
```python
PROD = {1: ("S", ["X", "y", "x"]), 2: ("X", ["x", "X"]), 3: ("X", ["y"])}
GOTO = {(0, "S"): 1, (0, "X"): 2, (3, "X"): 6}

def parse(text, action):
    """Shift-reduce driven by ACTION only; GOTO picks the state after a reduce."""
    tokens, stack, pos = list(text) + ["$"], [0], 0
    while True:
        state, tok = stack[-1], tokens[pos]
        act = action.get((state, tok))
        if act is None:
            return f"reject at state {state}, token {tok}"
        if act == "acc":
            return "accept"
        if act[0] == "s":
            stack += [tok, int(act[1:])]
            pos += 1
        else:
            lhs, rhs = PROD[int(act[1:])]
            del stack[-2 * len(rhs):]
            stack += [lhs, GOTO[(stack[-1], lhs)]]

# Canonical LR(1): each completed item reduces on its own lookahead.
LR1 = {
    (0, "x"): "s3", (0, "y"): "s4", (1, "$"): "acc", (2, "y"): "s5",
    (3, "x"): "s3", (3, "y"): "s4", (4, "y"): "r3", (5, "x"): "s7",
    (6, "y"): "r2", (7, "$"): "r1",
}

# SLR: the same shifts, but every reduce fires on all of FOLLOW(A), so states 4 and 6
# reduce on x and $ as well. Those are the cells that emptied.
SLR = dict(LR1)
SLR.update({(4, "x"): "r3", (4, "$"): "r3", (6, "x"): "r2", (6, "$"): "r2"})

print("FIRST(X) = FIRST(S) = {x, y};  FOLLOW(X) = FOLLOW(S) = $, and FOLLOW(S') = $")
for text in ["xxyyx", "xyx"]:
    print(f"{text!r}:  SLR says {parse(text, SLR):<38}  LR(1) says {parse(text, LR1)}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-parsing2-1) <!-- code-viz link -->

Every cell that emptied was a place the parser used to keep going on bad input.

### Model 3: Drive the Machine

**CTQ 3.1** Execute the shift-reduce parse of `2 * 3 + 4` as a team, producing the full stack-input-action table.  The Recorder keeps the official copy; expect 12 to 14 rows.

**CTQ 3.2** At stack `E + T` with input `* 4 $` during a parse of `2 + 3 * 4`, the parser must NOT reduce `E -> E + T` yet.  Explain what would go wrong with precedence if it did, and what it does instead.

**CTQ 3.3** In your CTQ 3.1 table, identify the exact row where the subtree for `2 * 3` finished forming.  Bottom-up means the subtree existed before its parent; point to the evidence.

**CTQ 3.4** Recursive descent could not run `E -> E + T`; the LR machine prefers it.  One sentence each: where the memory of the left context lives in each technique.  Then say where Model 2's binding-power loop keeps it.

A reduction always fires on the *top* of the stack, not the leftmost symbols.  "LR" means Left-to-right scan, Rightmost derivation in reverse.

<!-- run: id=cs374-liascript-parsing2-2 viz=env -->
```python
# The ACTION/GOTO table transcribed EXACTLY from the table above.
PRODUCTIONS = {1: ("E", 3), 2: ("E", 1), 3: ("T", 3), 4: ("T", 1), 5: ("F", 1)}
RHS_TEXT = {1: "E + T", 2: "T", 3: "T * F", 4: "F", 5: "num"}
ACTION = {
    (0, "num"): ("s", 4),
    (1, "+"): ("s", 6),   (1, "$"): ("acc",),
    (2, "*"): ("s", 7),   (2, "+"): ("r", 2),  (2, "$"): ("r", 2),
    (3, "*"): ("r", 4),   (3, "+"): ("r", 4),  (3, "$"): ("r", 4),
    (4, "*"): ("r", 5),   (4, "+"): ("r", 5),  (4, "$"): ("r", 5),
    (6, "num"): ("s", 4),
    (7, "num"): ("s", 4),
    (8, "*"): ("s", 7),   (8, "+"): ("r", 1),  (8, "$"): ("r", 1),
    (9, "*"): ("r", 3),   (9, "+"): ("r", 3),  (9, "$"): ("r", 3),
}
GOTO = {(0, "E"): 1, (0, "T"): 2, (0, "F"): 3, (6, "T"): 8, (6, "F"): 3, (7, "F"): 9}

def parse(text, verbose=True):
    # the table's terminal is "num"; a run of digits is one token
    raw = text.replace(" ", "")
    tokens, i = [], 0
    while i < len(raw):
        if raw[i].isdigit():
            j = i
            while j < len(raw) and raw[j].isdigit():
                j += 1
            tokens.append("num"); i = j
        else:
            tokens.append(raw[i]); i += 1
    tokens.append("$")
    stack, pos = [0], 0
    rows = []
    while True:
        state, tok = stack[-1], tokens[pos]
        act = ACTION.get((state, tok))
        rows.append((" ".join(str(s) for s in stack), " ".join(tokens[pos:]), act))
        if act is None:
            if verbose:
                for n, (st, inp, a) in enumerate(rows, 1):
                    print(f"{n:2d}.  stack {st:<18} input {inp:<14} {a or 'ERROR'}")
            return False
        if act == ("acc",):
            if verbose:
                for n, (st, inp, a) in enumerate(rows, 1):
                    print(f"{n:2d}.  stack {st:<18} input {inp:<14} {a}")
                print("accepted")
            return True
        if act[0] == "s":
            stack += [tok, int(act[1])]
            pos += 1
        else:
            lhs, rhs = PRODUCTIONS[int(act[1])]
            del stack[-2 * rhs:]
            stack += [lhs, GOTO[(stack[-1], lhs)]]

print("=== 2 * 3 + 4, CTQ 3.1 ===")
parse("2 * 3 + 4")
print("\n=== 2 + 3 * 4, where the shift in row 8 matters ===")
parse("2 + 3 * 4")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-parsing2-2) <!-- code-viz link -->

Look for the step where the stack is `E + T` and the input begins with `*`: the table says `s7`, not reduce.  That is CTQ 3.2's answer as a line of output.

---

# Part II: Conflicts and Choices

A table cell with two entries is a **conflict**: the grammar offered two equally valid moves at the same point.  Conflicts are diagnostics, not crashes.  A **shift-reduce** conflict means extend the phrase or close it (the dangling else); a **reduce-reduce** conflict means two completed productions match the same stack top.

A generator reports a shift-reduce conflict on a grammar at `else`.  The most informative response is to recognize the dangling-else ambiguity and either restructure the grammar or accept the tool's default of shifting, documenting the choice.  Any cell with more than one entry means the grammar is outside the class the table was built for.  Diagnose why, never pick an entry at random.

## Two Small Grammars

**Shift-reduce.**  `E -> E + E | E * E | id` parses `id + id * id` two ways: reducing gives `(id + id) * id`, shifting gives `id + (id * id)`.  The fix gives each precedence level its own nonterminal (`E -> E + T | T`, `T -> T * F | F`, `F -> id`), so only one tree exists.

**Reduce-reduce.**  `S -> A B | C D` with `A, B, C, D` each deriving `id` cannot tell whether the first `id` closed an `A` or a `C`.  Make the next token decide: `A -> id_a`, `C -> id_c`, `B -> id_b`, `D -> id_d`.

The conflicting items, in the form the generator records them:

```text
shift/reduce, after E + E on '+':
    [E -> E + E ., +]   (reduce)
    [E -> E . + E, +]   (shift)

reduce/reduce, after id on '$':
    [A -> id ., $]
    [B -> id ., $]
```

The first is an associativity choice; the second needs a grammar change.  The [LR tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LRConstruction) runs both through Bison.

## Model 4: Technology Selection

Your project grammar contains the left-recursive list rule `args -> args "," expr | expr`.  A generated LR parser handles that rule as written; a hand-written recursive descent parser needs it rewritten as `args -> expr { "," expr }`.

**CTQ 4.1** Compare hand-written descent against a generated LR parser on four axes: error message quality you control, grammar restrictions, effort to change the grammar mid-project, and what you learn by writing it.  Fill the matrix as a team.

**CTQ 4.2** Python moved in 2020 from pgen (LL(1)) to a PEG-based generator; major C compilers use hand-written descent for error-message control.  What do those production choices suggest about your matrix?

**CTQ 4.3** Write your team's one-paragraph technology decision for the project, citing two cells of the matrix.  File it with your design documents.

---

# Part III: From the Table to Flex and Bison

Bison builds the table from the grammar; Flex writes the lexer.  Here is `+` and `*` over numbers, complete and runnable:

```
%{
#include <stdio.h>
#include <ctype.h>
int yylex(void);
void yyerror(const char *s) { fprintf(stderr, "error: %s\n", s); }
%}
%token NUM
%left '+'
%left '*'
%%
input: /* nothing */ | input expr '\n' { printf("%d\n", $2); } ;
expr:  expr '+' expr  { $$ = $1 + $3; }
     | expr '*' expr  { $$ = $1 * $3; }
     | NUM            { $$ = $1; }
     ;
%%
int yylex(void) {
    int c = getchar();
    while (c == ' ') c = getchar();
    if (isdigit(c)) { ungetc(c, stdin); scanf("%d", &yylval); return NUM; }
    return c == EOF ? 0 : c;
}
int main(void) { return yyparse(); }
```

Save it as `tiny.y`:

```bash
bison -d -v tiny.y
gcc tiny.tab.c -o tiny
printf '2 + 3 * 4\n2*3+4\n' | ./tiny
```

> **You should see** `14` and then `10`.  Open `tiny.output`: it lists every state and action, the same ACTION table you drove by hand.

The `%left` lines settle precedence, so the grammar can stay short and ambiguous on purpose.  Each rule's action runs at the moment of reduction, and `$1`/`$3` are values already on the stack.  No tree is needed: the value is computed bottom-up.

## Taking Out `%left`

Delete the two `%left` lines and rebuild.  Bison warns but still builds, and it resolves every conflict by shifting:

```text
tiny.y: warning: 4 shift/reduce conflicts [-Wconflicts-sr]
14
14
```

On `2*3+4` the stack holds `expr(2) * expr(3)` when `+` arrives, so the parser shifts and computes `2*(3+4)`.  The first `14` was right by luck.  `grep -n conflict tiny.output` points at the two conflicted states, and State 8 shows one cell with two entries: `'*' shift, and go to state 6` next to `'*' [reduce using rule 3 (expr)]`.  State 9 is the mirror image after `expr * expr`.

> **CTQ 5.1** Find a state with both `shift` and `reduce` on the same token without `%left`.  Which rule is it deciding about?
>
> **CTQ 5.2** Where does "`*` binds tighter than `+`" live in this file?  Where did it live in the ladder from Part 1?
>
> **CTQ 5.5** `tiny.l` returns `yytext[0]` for `+`, `*`, and the newline, and `tiny.y` never declares those three with `%token`.  How does the parser know which token it received, and what breaks if `tiny.l` skips the newline like blanks?
>
> **CTQ 5.6** Without `%left`, `2 + 3 * 4` still printed `14`.  Why did Bison's shift default work there but not for `2*3+4`?  What does that tell you about testing a grammar that has conflict warnings?

The [Flex and Bison tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/FlexAndBison) walks the two-file version, and the Parser assignment has you write a layered grammar so you see both ways of getting precedence.

---

# Part IV: Canonical LR(1), Built in Full

Part I reduced on FOLLOW (SLR).  The Parser assignment builds **canonical LR(1)**: FIRST by fixed point, closure with lookaheads, GOTO, the states in a fixed order, and a conflict-free table.  Work it on `0 S' -> S`, `1 S -> X y x`, `2 X -> x X`, `3 X -> y`.

**FIRST, by fixed point.**  No production is empty, so only the first symbol of each right-hand side matters.  Sweep in production order, adding the first token or the FIRST set of the first nonterminal, until a sweep changes nothing:

| Sweep | Result |
|---|---|
| 1 | `FIRST(X)` gains `x` and `y` |
| 2 | `FIRST(S)` gains `{x, y}` from `FIRST(X)` |
| 3 | `FIRST(S')` gains `{x, y}` |
| 4 | nothing changes: stop |

So `FIRST(X) = FIRST(S) = FIRST(S') = {x, y}`.  Information flows one production per sweep, which is why one pass is never enough.

**Closure with lookaheads.**  `[A -> w . B z, a]` says "inside `A -> w B z`, having seen `w`; once done, `a` follows."  Add `[B -> . r, b]` for every `b` in `FIRST(z a)`, or `a` itself when `z` is empty:

| Added because | Item |
|---|---|
| we start here | `[S' -> . S, $]` |
| dot before `S`; nothing follows | `[S -> . X y x, $]` |
| dot before `X`; `y x` follows | `[X -> . x X, y]`, `[X -> . y, y]` |

The `X` items get `y`, not `$`: an `X` at the start of the input is always followed by the `y` of `S -> X y x`.  These four items are `I0`.

**Every GOTO**, trying symbols in the order `S, X, x, y` and numbering each new state as it appears:

| From | On | Result |
|---|---|---|
| `I0` | `S` | `I1` = `[S' -> S ., $]` |
| `I0` | `X` | `I2` = `[S -> X . y x, $]` |
| `I0` | `x` | `I3` = `[X -> x . X, y]` + closure |
| `I0` | `y` | `I4` = `[X -> y ., y]` |
| `I2` | `y` | `I5` = `[S -> X y . x, $]` |
| `I3` | `X` | `I6` = `[X -> x X ., y]` |
| `I3` | `x` | the same set as `I3`, so the edge loops |
| `I3` | `y` | the same set as `I4` |
| `I5` | `x` | `I7` = `[S -> X y x ., $]` |

Eight states, nine edges.  Now fill the table: a dot before a token means shift; a completed item means reduce on its own lookahead only; `[S' -> S ., $]` means accept.

| State | `x` | `y` | `$` | GOTO `S` | GOTO `X` |
|---|---|---|---|---|---|
| 0 | s3 | s4 | | 1 | 2 |
| 1 | | | acc | | |
| 2 | | s5 | | | |
| 3 | s3 | s4 | | | 6 |
| 4 | | r3 | | | |
| 5 | s7 | | | | |
| 6 | | r2 | | | |
| 7 | | | r1 | | |

Every cell holds at most one action, so the grammar is LR(1).

<!-- run: id=cs374-liascript-parsing2-lr1-states viz=env -->
```python
PROD = {1: ("S", ["X", "y", "x"]), 2: ("X", ["x", "X"]), 3: ("X", ["y"])}
ITEMS = {
    0: "[S' -> . S, $]  [S -> . X y x, $]  [X -> . x X, y]  [X -> . y, y]",
    1: "[S' -> S ., $]",
    2: "[S -> X . y x, $]",
    3: "[X -> x . X, y]  [X -> . x X, y]  [X -> . y, y]",
    4: "[X -> y ., y]",
    5: "[S -> X y . x, $]",
    6: "[X -> x X ., y]",
    7: "[S -> X y x ., $]",
}
ACTION = {
    (0, "x"): "s3", (0, "y"): "s4", (1, "$"): "acc", (2, "y"): "s5",
    (3, "x"): "s3", (3, "y"): "s4", (4, "y"): "r3", (5, "x"): "s7",
    (6, "y"): "r2", (7, "$"): "r1",
}
GOTO = {(0, "S"): 1, (0, "X"): 2, (3, "X"): 6}

def parse(text):
    tokens = list(text) + ["$"]
    stack, pos = [0], 0
    while True:
        state, tok = stack[-1], tokens[pos]
        act = ACTION.get((state, tok))
        print(f"state {state}: {ITEMS[state]}")
        print(f"    next {tok}  ->  {act or 'ERROR: no item expects ' + tok}")
        if act is None:
            return False
        if act == "acc":
            return True
        if act[0] == "s":
            stack += [tok, int(act[1:])]
            pos += 1
        else:
            lhs, rhs = PROD[int(act[1:])]
            del stack[-2 * len(rhs):]
            stack += [lhs, GOTO[(stack[-1], lhs)]]

for text in ["xxyyx", "xyx"]:
    print(f"=== {text} ===")
    print("accepted" if parse(text) else "rejected")
    print()
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-parsing2-lr1-states) <!-- code-viz link -->

**CTQ 8.1** In `I0`, why do the two `X` items get lookahead `y` and not `$`?  Point to the part of the item that decided it.

**CTQ 8.2** `GOTO(I3, x)` is `I3` again.  What about the items makes the edge loop, and which inputs go around it more than once?

**CTQ 8.3** State 4 reduces `X -> y` only on `y`.  In the `xyx` run, where does the parser stop, and what would an LR(0) row 4 (reduce on every token) have done instead?

**CTQ 8.4** This grammar has the same eight states with or without lookaheads, so no core split.  The tutorial's `S -> C C` grammar does split (seven states without, ten with).  What is different about where its `C` can appear?

## Model 9: The Five Procedures, as Pseudocode

The Parser assignment turns each into Python.  An item is `(production, dot, lookahead)`; a state is a frozen set of items.

```text
first_sets():
    first[A] = { } for every non-terminal A
    repeat:
        changed = false
        for each production A -> X ...:
            add = { X } if X is a token, else first[X]
            if add has anything new for first[A]:
                first[A] = first[A] + add ; changed = true
    until changed is false

lookaheads(z, a):                      # the tokens that can follow B in [A -> w . B z, a]
    if z is empty:                  return { a }
    if z starts with a token t:     return { t }
    otherwise:                      return first[z[0]]

closure(items):
    result = items
    repeat:
        new = { }
        for each (p, dot, a) in result:
            if the symbol after the dot is a non-terminal B:
                z = the symbols after B in p
                for each b in lookaheads(z, a):
                    for each production q whose left side is B:
                        add (q, 0, b) to new
        if every item in new is already in result: return result
        result = result + new

goto(state, s):
    moved = { (p, dot + 1, a) for each (p, dot, a) in state
              where the symbol after the dot in p is s }
    return no state if moved is empty, else closure(moved)

build_states(symbols):
    states = [ closure({ (0, 0, $) }) ]
    number = { states[0]: 0 }
    worklist = [ 0 ]
    while worklist is not empty:
        i = remove the FRONT of worklist
        for each s in symbols, in order:
            g = goto(states[i], s)
            if there is no g: skip s
            if g is not in number:
                number[g] = len(states); append g to states; append number[g] to the BACK
            transitions[(i, s)] = number[g]
    return states, transitions

put(i, t, act):                        # never overwrite: a second move is a conflict
    if action[i][t] is empty:          action[i][t] = act
    else if action[i][t] is not act:   record the conflict

build_tables(states, transitions):
    for each (p, dot, a) in each state:
        dot before a token t  -> put (i, t, shift transitions[(i, t)])
        dot at the end, p = 0 -> put (i, $, accept)
        dot at the end         -> put (i, a, reduce p)
    for each (i, s) -> j where s is a non-terminal:  goto_table[i][s] = j
```

A first-in-first-out worklist and a fixed symbol order make the numbering identical for everyone, which is how a grader can ask for "state 4".

**CTQ 9.1** Closing `[S' -> . E, $]` needs more than one pass even though no new nonterminal appears in the second.  What does the second pass add, and which item causes it?

**CTQ 9.2** Why must `build_states` take states from the front and try symbols in a fixed order?  What stays correct, and what changes, if two students use different orders?

**CTQ 9.3** The builder puts a reduce on the item's lookahead `a`; an SLR builder puts it on every token in `FOLLOW(A)`.  Which pseudocode line changes, and why can LR(1) never put more reduces in a row than SLR?

**CTQ 9.4** How many times does `build_states` call `goto` for a grammar with `n` states and `k` symbols?  Estimate it for the Parser assignment's grammar (30 states, 10 symbols), and say which procedure does most of the work.

## Model 10: LALR(1), and What Bison Builds

Two LR(1) states share a **core** when their items match once you ignore lookaheads.  **LALR(1)** merges every group of same-core states and takes the union of their lookaheads, giving exactly the LR(0) state count with most of LR(1)'s precision: each reduce still fires only on the lookaheads that really reached it, not on all of FOLLOW.  Bison builds LALR(1) by default; `%define lr.type` selects `ielr` or `canonical-lr`.

| Grammar | LR(1) states | LALR(1) and SLR states |
|---|---|---|
| Model 8: `S -> X y x`, `X -> x X`, `X -> y` | 8 | 8 |
| the Parser assignment's calculator | 30 | 16 |

Merging never creates a shift-reduce conflict, because shift items do not depend on lookaheads.  It can create a **reduce-reduce** conflict:

```text
S -> a A d | b B d | a B e | b A e
A -> c
B -> c
```

After `a c` the state is `[A -> c ., d]  [B -> c ., e]`, no conflict.  After `b c` it is `[A -> c ., e]  [B -> c ., d]`, also fine.  Same core, so LALR merges them and both reductions now want both `d` and `e`.

<!-- run: id=cs374-liascript-parsing2-lalr-merge viz=env -->
```python
STATE_AFTER_A_C = {("A", "c", 1, "d"), ("B", "c", 1, "e")}
STATE_AFTER_B_C = {("A", "c", 1, "e"), ("B", "c", 1, "d")}

def core(state):
    return frozenset((lhs, rhs, dot) for lhs, rhs, dot, _ in state)

def reduce_conflicts(state):
    wants = {}
    for lhs, rhs, dot, look in state:
        if dot == len(rhs.split()):
            wants.setdefault(look, set()).add(f"{lhs} -> {rhs}")
    return {look: sorted(r) for look, r in wants.items() if len(r) > 1}

for name, st in [("after a c", STATE_AFTER_A_C), ("after b c", STATE_AFTER_B_C)]:
    print(f"LR(1) state {name}: conflicts {reduce_conflicts(st) or 'none'}")

print("same core?", core(STATE_AFTER_A_C) == core(STATE_AFTER_B_C))
merged = STATE_AFTER_A_C | STATE_AFTER_B_C
print("LALR(1) merged state: conflicts", reduce_conflicts(merged))
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-parsing2-lalr-merge) <!-- code-viz link -->

**CTQ 10.1** Why does merging same-core states never add a shift-reduce conflict but can add a reduce-reduce one?  Use the merged items above.

**CTQ 10.2** Find one pair of the calculator's 30 LR(1) states that LALR would merge.  Hint: follow `num` from the top level and from inside parentheses, as the Parser assignment's Step 1.5 does.

**CTQ 10.3** Run `bison -v` on `tiny.y` and count the states in `tiny.output`.  Is that the LR(0) count or a canonical LR(1) count, and how do you know without building both?

**CTQ 10.4** Your team's language will be parsed by Bison.  When would you change `lr.type`, and what would you check in the `.output` file before and after?

---

**In-class work stops here.**  Everything below is homework and going-deeper material.  Attempt the exercises before the Parser assignment, whose LR(1) construction is Part IV.

---

# Check Your Understanding

"Table-driven" parsing means:

[(X)] One fixed driver algorithm reads ACTION/GOTO tables that a generator produced from the grammar
[( )] The parser consults a precedence table at each operator
[( )] The grammar is stored as a table instead of as rules
[( )] Each nonterminal has a table of its alternatives

In the parse of `2 + 3 * 4`, the stack reaches `E + T` with `*` next and the table says shift.  That cell is where:

[(X)] `*` binds tighter than `+`; reducing there would have built `(2+3)*4`
[( )] The parser recovers from an error
[( )] The grammar's ambiguity is detected
[( )] Associativity is decided

A shift-reduce conflict means:

[(X)] Some table cell has both a shift and a reduce available, so the grammar is not LR(1) as written
[( )] The input contains a syntax error
[( )] The stack and the input disagree
[( )] Two productions have the same right-hand side

An LR parser reports an error the moment it reaches an empty table cell.  That gives it:

[(X)] The viable-prefix property: it never shifts a token that cannot start a legal continuation
[( )] Faster parsing on legal input
[( )] Better error messages by default
[( )] The ability to parse ambiguous grammars

## Exercises

1.  *Full trace.*  Produce the complete shift-reduce table for `( 2 + 3 ) * 4`, marking the row where each reduction's subtree completes.  Compare the final tree with the AST your descent parser builds for the same input.
2.  *Conflict construction.*  Write a three-rule grammar with a reduce-reduce conflict, demonstrate it with a concrete stack and lookahead, and repair the grammar.
3.  *Dangling else, LR edition.*  Show the exact stack and input configuration where the dangling else forces the shift-or-reduce choice, and state which choice gives nearest-if binding.
4.  *Generator field trip* (optional).  Feed the ladder grammar to an online ANTLR or lark playground, parse `2 + 3 * 4`, and compare the tree with your hand trace.  One paragraph: what did the tool hide, and was hiding it good?

## Practice: Pushdown Automata (Allison, Ch. 5.1 and 5.2)

A pushdown automaton (PDA) differs from a finite automaton primarily because:

[(X)] It has access to an unbounded stack in addition to finite states
[( )] It reads input from right to left
[( )] It can move without reading input

The connection between PDAs and context-free grammars is:

[(X)] They recognize exactly the same class of languages
[( )] Every PDA can be converted to a regular expression
[( )] CFGs are strictly more powerful than PDAs

In an LR(0) shift-reduce parser, the stack corresponds to:

[(X)] The portion of the input already read, organized as a PDA's stack contents
[( )] The remaining unconsumed input
[( )] The lookahead buffer

1.  *PDA design.*  Design a PDA for $\{a^n b^n \mid n \geq 0\}$: push `a`, pop one for each `b`, accept by empty stack.  Trace `aabb` and `aaabbb`.
2.  *Balanced parentheses.*  Design a PDA for properly nested parentheses and trace `(())` and `(()`.
3.  *Shift-reduce as PDA.*  For `E -> E + T | T`, `T -> id`, list every SHIFT and REDUCE with the stack after each, identify the two phases, and say what a reduction pushes and pops.

> *Exercises adapted from topics covered in *Foundations of Computing* by Chuck Allison (Fresh Sources, Inc.), used under the [MIT License](https://github.com/chuckallison/foundations-of-computing/blob/main/LICENSE).*

## Reflection Prompt

In your notebook: the LR table is compiled knowledge, decisions made once ahead of time, then executed mindlessly and fast, while your descent parser decides everything live.  Where in your own work do you prefer compiled-ahead decisions (checklists, routines) over live judgment, and what does each cost?

## Further Reading

- Douglas Thain.  *Introduction to Compilers and Language Design*, Chapters 4 and 5.
- Aho, Lam, Sethi, Ullman.  *Compilers*, sections 4.5 through 4.7, for canonical LR(1) and LALR(1).
- [Building an LR Parser from the Grammar Up](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/LRConstruction): closure, GOTO, the canonical collection, and SLR(1) tables built step by step with runnable code; the companion to the Parser assignment.
- [Flex and Bison from Zero to a Working Language](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/FlexAndBison): a complete `.l`/`.y` walkthrough with variables, plus an appendix on how Yacc builds and resolves its tables.

---

# Extension: More Lookahead Extends LL, Never LR (self-paced)

Nothing in class assumes this.  Read it when a conflict report tempts you to reach for a larger grammar class.

The LL($k$) *languages* form a strict infinite hierarchy: for every $k$, some language has an LL($k+1$) grammar and no LL($k$) grammar, because an LL parser commits to a production before it has generated that production's body.  LR behaves differently.  Knuth proved in 1965 that a language has an LR(1) grammar exactly when a deterministic pushdown automaton recognizes it, so the LR(1) languages are precisely the deterministic context-free languages.  Every LR($k$) language is therefore already LR(1).  Extra lookahead may spare you the work of rewriting a particular grammar, but it never enlarges the set of languages you can parse.

The commitment point explains it: LL decides at the *top* of a production, having seen $k$ tokens of what it will produce; LR decides at the *bottom*, having seen the entire right-hand side plus $k$ tokens.  Deciding later means deciding with more information.  That is also why left recursion is fatal to recursive descent while an LR table handles it comfortably, and even prefers it, since left recursion keeps the parse stack shallow.

Two containments, kept separate.  Among *grammars*, for a fixed $k$: LL($k$) $\subset$ LR($k$), and LALR(1) $\subset$ LR(1).  Among *languages*: the LR($k$) languages are all LR(1), while the LL($k$) languages keep growing with $k$.

---

# Extension: FIRST, FOLLOW, and LL(1) Tables (self-paced)

Useful if you want to see the LL side built the same way, since the Parser assignment also grades the construction.  Build FIRST and FOLLOW for the grammar, then an LL(1) table, then a table-driven parser, and read what the sets buy you.

<!-- run: id=cs374-liascript-parsing2-4 viz=env -->
```python
EPSILON = ''
EOF = '$'

def compute_first(grammar):
    """FIRST(X): terminals map to themselves, NTs accumulate."""
    first = {nt: set() for nt in grammar}
    changed = True
    while changed:
        changed = False
        for nt, productions in grammar.items():
            for prod in productions:
                if prod == [EPSILON]:
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON); changed = True
                    continue
                for sym in prod:
                    if sym not in grammar:
                        if sym not in first[nt]:
                            first[nt].add(sym); changed = True
                        break
                    new = first[sym] - {EPSILON}
                    if not new.issubset(first[nt]):
                        first[nt] |= new; changed = True
                    if EPSILON not in first[sym]:
                        break
                else:
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON); changed = True
    return first

def first_of_string(symbols, first_sets, nts):
    result = set()
    for sym in symbols:
        if sym == EPSILON:
            result.add(EPSILON); break
        if sym not in nts:
            result.add(sym); break
        result |= first_sets[sym] - {EPSILON}
        if EPSILON not in first_sets[sym]:
            break
    else:
        result.add(EPSILON)
    return result

def compute_follow(grammar, first):
    nts = set(grammar)
    start = next(iter(grammar))
    follow = {nt: set() for nt in nts}
    follow[start].add(EOF)
    changed = True
    while changed:
        changed = False
        for nt, productions in grammar.items():
            for prod in productions:
                if prod == [EPSILON]:
                    continue
                for i, sym in enumerate(prod):
                    if sym not in nts:
                        continue
                    beta = prod[i+1:]
                    first_beta = first_of_string(beta, first, nts) if beta else {EPSILON}
                    new_terms = first_beta - {EPSILON}
                    if not new_terms.issubset(follow[sym]):
                        follow[sym] |= new_terms; changed = True
                    if EPSILON in first_beta and not follow[nt].issubset(follow[sym]):
                        follow[sym] |= follow[nt]; changed = True
    return follow

# LL(1)-compatible rewrite of the ladder: E -> T E', E' -> + T E' | epsilon, ...
GRAMMAR = {
    "E":  [["T", "Ep"]],
    "Ep": [["+", "T", "Ep"], [EPSILON]],
    "T":  [["F", "Tp"]],
    "Tp": [["*", "F", "Tp"], [EPSILON]],
    "F":  [["(", "E", ")"], ["num"]],
}

first = compute_first(GRAMMAR)
follow = compute_follow(GRAMMAR, first)
for nt in GRAMMAR:
    print(f"FIRST({nt}) = {sorted(first[nt])}")
    print(f"FOLLOW({nt}) = {sorted(follow[nt])}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-parsing2-4) <!-- code-viz link -->

**CTQ 5.1** `FIRST(E')` contains `+` and `ε`.  Why is `ε` there?  What does the parser do on a lookahead in neither set?

**CTQ 5.2** Verify `FOLLOW(E') = FOLLOW(E)` from the output and justify it from `E -> T E'`.

**CTQ 5.3** Why can't the original `E -> E + T | T` be used for LL(1), in terms of the first token?

<!-- run: id=cs374-liascript-parsing2-5 viz=env -->
```python
# Run the previous cell first: this one uses its GRAMMAR, first, follow and
# first_of_string. Then build the LL(1) table from those sets.
from collections import defaultdict

def build_ll_table(grammar, first, follow):
    table = defaultdict(dict)
    for nt, productions in grammar.items():
        for prod in productions:
            first_prod = first_of_string(prod, first, set(grammar))
            for term in first_prod - {EPSILON}:
                table[nt][term] = prod
            if EPSILON in first_prod:
                for term in follow[nt]:
                    table[nt][term] = prod
    return table

table = build_ll_table(GRAMMAR, first, follow)
print("LL(1) table:")
for nt in GRAMMAR:
    for term, prod in sorted(table[nt].items(), key=lambda kv: kv[0]):
        print(f"  [{nt}, {term}] -> {' '.join(prod) if prod != [EPSILON] else 'epsilon'}")

def parse_ll(tokens, grammar, table):
    start = next(iter(grammar))
    stack, pos = [EOF, start], 0
    steps = []
    while stack:
        top, tok = stack[-1], tokens[pos]
        if top == tok == EOF:
            return steps, True
        if top == tok:
            stack.pop(); pos += 1
        elif top in grammar:
            prod = table.get(top, {}).get(tok)
            if prod is None:
                return steps, False
            stack.pop()
            for sym in reversed(prod):
                if sym != EPSILON:
                    stack.append(sym)
            steps.append(f"{top} -> {' '.join(prod) or 'epsilon'}")
        else:
            return steps, False
    return steps, False

# the grammar's terminal is "num", so a run of digits is one token
raw = "num + num * num".split()
tokens = raw + [EOF]
steps, ok = parse_ll(tokens, GRAMMAR, table)
print("\n".join(steps))
print("accepted" if ok else "rejected")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-liascript-parsing2-5) <!-- code-viz link -->

**CTQ 6.1** `table['E']['num']` is empty.  Given `FOLLOW(E')`, what should the parser do when the stack top is `E'` and the lookahead is in `FOLLOW(E')` but not `FIRST(E')`?

**CTQ 6.2** Trace `num + num * num` by hand before running, then compare.

**CTQ 6.3** An LL(1) grammar has at most one entry per cell.  Which cell would `E' -> - T E'` fill, and would any cell hold two entries?

---

# Answer Key

Work the models above with your team before reading these.  Reading an answer first turns the exercise into transcription.

### CTQ 3.1, the full parse of `2 * 3 + 4`

Fourteen rows, using the ACTION/GOTO table.  Stack entries are written `symbol(state)`; state 0 is at the bottom.

| # | Stack | Input | Action |
|---|-------|-------|--------|
| 1 | `0` | `2 * 3 + 4 $` | shift 4 |
| 2 | `0 2(4)` | `* 3 + 4 $` | reduce `F -> num`, goto 3 |
| 3 | `0 F(3)` | `* 3 + 4 $` | reduce `T -> F`, goto 2 |
| 4 | `0 T(2)` | `* 3 + 4 $` | **shift 7** (row 2, column `*`) |
| 5 | `0 T(2) *(7)` | `3 + 4 $` | shift 4 |
| 6 | `0 T(2) *(7) 3(4)` | `+ 4 $` | reduce `F -> num`, goto 9 |
| 7 | `0 T(2) *(7) F(9)` | `+ 4 $` | reduce `T -> T * F`, goto 2 |
| 8 | `0 T(2)` | `+ 4 $` | reduce `E -> T`, goto 1 |
| 9 | `0 E(1)` | `+ 4 $` | shift 6 |
| 10 | `0 E(1) +(6)` | `4 $` | shift 4 |
| 11 | `0 E(1) +(6) 4(4)` | `$` | reduce `F -> num`, goto 3 |
| 12 | `0 E(1) +(6) F(3)` | `$` | reduce `T -> F`, goto 8 |
| 13 | `0 E(1) +(6) T(8)` | `$` | reduce `E -> E + T`, goto 1 |
| 14 | `0 E(1)` | `$` | **accept** |

**CTQ 3.3 answered from this table:** the subtree for `2 * 3` finishes at **row 7**, where `T -> T * F` collapses three symbols into one `T`.  The parent `E -> E + T` does not reduce until row 13, six rows after its child existed.  **Contrast row 4:** had the parser reduced `E -> T` there, `2` would be a complete `E`, landing in state 1 with `*` next, and row 1 has no entry under `*`.  Shifting keeps `2` waiting as a `T` so `2 * 3` becomes one `T` first.  Precedence is decided in one cell.

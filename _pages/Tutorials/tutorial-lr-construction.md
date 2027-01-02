---
layout: textbook
permalink: /Tutorials/LRConstruction
title: "CS374: Building an LR Parser from the Grammar Up"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - To explain what an LR item is and why the dot carries all of the parser's state
    - To implement closure as a fixed-point computation and say why a single pass is wrong
    - To implement GOTO and build the canonical collection of item sets
    - To compute FOLLOW and explain why an SLR parser cannot fill in a reduce cell without it
    - To build ACTION and GOTO tables from three rules, and to record conflicts rather than overwrite them
    - To write the shift-reduce driver and read its stack-input-action trace
    - To diagnose a shift-reduce and a reduce-reduce conflict down to the state and the two items that disagree
    - To place SLR(1) against LALR(1) and LR(1), and to say which one Bison builds
    - To build a grammar's item NFA and turn it into the LR DFA with the subset construction
    - To find the next state after a reduce from the production number and the state the pop exposes
    - To build a top-down PDA from a grammar, and to describe the LR parser as a PDA

readings:
  - rtitle: "Allison, Ch. 5: Pushdown Automata, and Ch. 6 §6.3: Equivalence of PDAs and Context-Free Grammars"
  - rtitle: "Compilers: Principles, Techniques, and Tools (Aho, Lam, Sethi, Ullman), Chapter 4.6-4.7"
  - rtitle: "Bison Manual: Understanding Your Parser (the .output automaton)"
    rlink: "https://www.gnu.org/software/bison/manual/html_node/Understanding.html"

tags:
  - parser
  - lr
  - parsing
  - tables
  - pipeline
---

# Building an LR Parser from the Grammar Up

This tutorial is a companion to the **Parser assignment**, where you build LR(1) tables and a shift-reduce driver.  It builds SLR(1) on a smaller grammar, so you can read every line and take it apart; the assignment's work is still yours.  Section 10 says how SLR(1) and LR(1) differ.

You already know recursive descent from Part 2.  This tutorial takes you from "I wrote one function per non-terminal" to "I built the table a generator emits, and I know why each cell holds what it holds."

Two companions sit beside it: the [Parsing, Part 2 activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-parsing2.md) builds the assignment's larger grammar by hand (the answer key for the assignment's Part 1), and the [Flex and Bison tutorial]({{ site.baseurl }}/Tutorials/FlexAndBison) generates a parser with real tools.

Throughout, the grammar is:

```
0: S' -> E          the augmented start production
1: E  -> E + T
2: E  -> T
3: T  -> n
```

Four productions, one left-recursive rule, no precedence: the smallest grammar that shows every part of the algorithm.

---

## Section 1: Why a table at all

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain&tour=walkthrough#cs374-tutorial-lr-construction-1) <!-- code-viz walkthrough link -->

A recursive descent parser keeps its state in the Python call stack: "we are partway through an expression and expecting a term" lives in a stack frame.  That works, but left recursion loops forever, and the parser's knowledge is implicit, so there is nothing to inspect when it goes wrong.

An LR parser inverts both.  It keeps an explicit stack of states and decides by looking up one cell of a table, built once from the grammar alone.  Left recursion is natural here: the parser reduces `E + T` to `E` whenever it sees one completed on the stack.

Two moves are available at every step.  **Shift** pushes the next input token onto the stack.  **Reduce** pops a completed right-hand side and pushes its left-hand non-terminal.  Accept when the stack holds the start symbol and the input is exhausted.  The parse is a rightmost derivation discovered in reverse, so the tree grows from the leaves upward.

---

## Section 2: Items, and why the dot is the whole idea

An **item** is a production with a dot somewhere in its right-hand side.  The dot marks how much of that production the parser has already seen.

`E -> E . + T` says: we are working on production 1, we have an `E` on the stack, and we expect a `+` next.  `E -> E + T .` says: production 1 is complete, and a reduce is available.

A parser state is a *set* of items: several productions may be live at once, and the parser commits to none until the input decides.

Represent an item as `(production_index, dot_position)` and a state as a `frozenset` of items: states are compared and used as dictionary keys, and a mutable `set` cannot be either.

<!-- run: id=cs374-tutorial-lr-construction-3 viz=show -->
```python
PRODUCTIONS = [("S'", ["E"]), ("E", ["E", "+", "T"]), ("E", ["T"]), ("T", ["n"])]
NONTERMINALS = {"S'", "E", "T"}
TERMINALS = {"n", "+", "$"}

def show_item(item):
    """Render (prod, dot) as 'E -> E . + T'."""
    lhs, rhs = PRODUCTIONS[item[0]]
    body = rhs[:item[1]] + ["."] + rhs[item[1]:]
    return "%s -> %s" % (lhs, " ".join(body))
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lr-construction-3) <!-- code-viz link -->

---

## Section 3: Closure, and why one pass is wrong

**The rule.** If the dot sits immediately before a non-terminal, the parser is also about to begin parsing that non-terminal, so add every production for it with the dot at the front.

**Why it is a fixed point.** The rule feeds itself.  From `S' -> . E` you add `E -> . E + T` and `E -> . T`; the second has a dot before `T`, so the rule applies again and adds `T -> . n`.  A single pass stops after two additions and produces a wrong state.

So closure loops until a full pass adds nothing.  That is the definition of a fixed point, and it is the single most common place this algorithm is implemented incorrectly.

<!-- run: id=cs374-tutorial-lr-construction-4 viz=show -->
```python
def closure(items):
    """Close a set of items under the dot-before-a-nonterminal rule."""
    result, changed = set(items), True
    while changed:
        changed = False
        for p, dot in list(result):            # list(): we mutate while iterating
            lhs, rhs = PRODUCTIONS[p]
            if dot >= len(rhs) or rhs[dot] not in NONTERMINALS:
                continue                        # completed, or dot before a terminal
            for q, (qlhs, _) in enumerate(PRODUCTIONS):
                if qlhs == rhs[dot] and (q, 0) not in result:
                    result.add((q, 0))
                    changed = True              # only when the set actually grew
    return frozenset(result)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lr-construction-4) <!-- code-viz link -->

The `changed = True` under the `not in result` test is the fixed-point guard.  Setting it unconditionally loops forever; setting it only when `add` was new terminates.

---

## Section 4: GOTO, the transition function

`GOTO(I, X)` answers "if the parser is in state `I` and consumes `X`, where does it land?"  Advance the dot past `X` in every item that has the dot before `X`, then take the closure of the result.

<!-- run: id=cs374-tutorial-lr-construction-5 viz=show -->
```python
def goto(state, symbol):
    """Advance the dot past `symbol` in every item that has the dot before it."""
    moved = {(p, dot + 1) for p, dot in state
             if dot < len(PRODUCTIONS[p][1]) and PRODUCTIONS[p][1][dot] == symbol}
    return closure(moved) if moved else frozenset()
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lr-construction-5) <!-- code-viz link -->

The closure on the last line is not decoration.  After advancing past `+` in `E -> E . + T` you hold `E -> E + . T`, whose dot now sits before a non-terminal, so the `T` productions must come in.  Skip that closure and you get states that look almost right and a table that is quietly broken.

---

## Section 5: The canonical collection

Now enumerate every reachable state.  Start from `closure({(0, 0)})`, and for each state and each grammar symbol compute `GOTO`.  Each set you have not seen becomes a new state.  Stop when nothing new appears.

Two details decide whether your numbering matches anyone else's: walk the symbols in a fixed order and number states in discovery order.  Change either and the same machine gets different labels.

<!-- run: id=cs374-tutorial-lr-construction-6 viz=show -->
```python
SYMBOLS = ["n", "+", "E", "T"]          # fixed order fixes the numbering

def build_states():
    """Return (states, transitions): the canonical collection and the GOTO edges."""
    start = closure({(0, 0)})
    states, index, transitions, work = [start], {start: 0}, {}, [0]
    while work:
        i = work.pop(0)
        for sym in SYMBOLS:
            t = goto(states[i], sym)
            if not t:
                continue
            if t not in index:                  # a state we have not seen
                index[t] = len(states)
                states.append(t)
                work.append(index[t])
            transitions[(i, sym)] = index[t]
    return states, transitions
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-lr-construction-6) <!-- code-viz link -->

---

## Section 6: FOLLOW, and why SLR needs it

A completed item says a reduce is *available*, not that it is *correct*.  Consider `I3 = { E -> T . }`.  Should the parser reduce `E -> T` on every possible token?  No: reducing on a token that can never legally follow an `E` would accept nonsense.

An SLR(1) parser resolves this with the simplest rule available: reduce by a completed item exactly on the tokens in the FOLLOW set of its left-hand side.  Formally, for a completed item $$A \rightarrow \alpha\,.$$ in state $$i$$,

$$
\text{ACTION}[i][a] = \text{reduce } A \rightarrow \alpha \quad \text{for every } a \in \text{FOLLOW}(A)
$$

You cannot fill a reduce cell before computing FOLLOW.  FOLLOW needs FIRST, and both are fixed-point computations like closure: adding to one set can enable an addition to another.

Seed `FOLLOW(S')` with `$`, the end-of-input marker.  Then, for each production $$A \rightarrow \alpha B \beta$$: everything in $$\text{FIRST}(\beta)$$ goes into $$\text{FOLLOW}(B)$$, and if $$B$$ is last, everything in $$\text{FOLLOW}(A)$$ goes into $$\text{FOLLOW}(B)$$.

---

## Section 7: The table, from three rules and one refusal

Everything now reads straight off the states.

1. A dot before a **terminal** `a` in state `i`, with an edge to `j`, gives `ACTION[i][a] = ("s", j)`.
2. A **completed** item for production `p`, other than production 0, gives `ACTION[i][a] = ("r", p)` for every `a` in `FOLLOW` of its left-hand side.
3. The completed item `S' -> E .` gives `ACTION[i]["$"] = ("acc",)`.
4. If a cell already holds a *different* action, that is a **conflict**.  Record it and leave the existing entry alone.

Rule 4 is where a generator differs from a toy: a parser that keeps the last action silently parses an ambiguous grammar badly.  Recording the collision is what makes your code a diagnostic tool (Section 9).

---

## Section 8: The driver

The driver is smaller than the construction: keep a stack of state numbers beside a stack of symbols, read one token of lookahead, and loop on `ACTION[state][token]`:

- **Shift** pushes the token and the target state onto the two stacks, and advances the input.
- **Reduce** by $$A \rightarrow \alpha$$ pops $$|\alpha|$$ entries from both stacks, then pushes `A` with `GOTO[exposed_state][A]`.  Pop first, then read the newly exposed state; reading it before the pop is the classic off-by-one here.
- **Accept** ends the loop.
- Anything else is a syntax error.  Name the state and the token, because that pair is the whole diagnosis.

---

## Section 9: Conflicts, and what they look like from inside

A conflict is not an error message a tool invents.  It is two items in one state that disagree, and now you can see both.

**Shift-reduce.** Add `E -> T + E` beside `E -> E + T`, making `+` both left and right associative:

```
added production 4: E -> T + E
states: 8   conflicts: 2
  state 3, token '+': shift-reduce  (s5 vs r2)
    items in state 3:
      E -> T .
      E -> T . + E
```

Read the two items: `E -> T .` says reduce, `E -> T . + E` says shift.  On `+` both apply, and nothing in the grammar says which.  A precedence declaration (`%left` in Bison) tells the generator to prefer one action without changing the grammar.

**Reduce-reduce.** Instead add `E -> n` beside `T -> n`:

```
added production 4: E -> n
states: 7   conflicts: 2
  state 1, token '$': reduce-reduce  (r3 vs r4)
    items in state 1:
      E -> n .
      T -> n .
```

Both items are complete and `FOLLOW(E)` and `FOLLOW(T)` overlap, so on `$` the parser has two finished productions and no basis to choose.  No precedence declaration helps: an `n` is genuinely both a `T` and an `E`.  The grammar needs restructuring.

**Both kinds, as Bison reports them.**  Here are two small grammars you can run yourself.  The first is ambiguous about `id + id * id`:

```text
%token ID
%%
e : e '+' e
  | e '*' e
  | ID
  ;
```

```text
$ bison -v sr.y
sr.y: warning: 4 shift/reduce conflicts [-Wconflicts-sr]
```

After `e + e`, with `*` next, the parser can reduce or shift.  The `-v` flag writes `sr.output`, which lists each state and its conflicts.  Giving each precedence level its own nonterminal removes the ambiguity:

```text
%token ID
%%
e : e '+' t
  | t
  ;
t : t '*' f
  | f
  ;
f : ID
  ;
```

The second grammar is ambiguous about what one token *is*:

```text
%token ID
%%
s : a b
  | c d
  ;
a : ID ;
c : ID ;
b : ID ;
d : ID ;
```

```text
$ bison -v rr.y
rr.y: warning: 1 reduce/reduce conflict [-Wconflicts-rr]
rr.y:7.5-6: warning: rule useless in parser due to conflicts [-Wother]
```

After the first `ID`, both `a : ID` and `c : ID` are complete and the next token is `ID` either way.  Bison keeps the rule listed first, so `c : ID` can never fire.  Distinct tokens let the next token decide:

```text
%token ID_A ID_C ID_B ID_D
%%
s : a b
  | c d
  ;
a : ID_A ;
c : ID_C ;
b : ID_B ;
d : ID_D ;
```

That distinction is the practical lesson.  A shift-reduce conflict is often a precedence question you can declare your way out of.  A reduce-reduce conflict is usually a design problem in the grammar.

---

## Section 10: SLR, LALR, and what Bison actually builds

What you built is **SLR(1)**, the simplest useful member of the LR family.  Its one simplification is the one from Section 6: it reduces on all of `FOLLOW(A)`, regardless of which state it is in.

That is sometimes too coarse: a token can be in `FOLLOW(A)` globally while impossible at this point, and SLR places a reduce action there anyway, rejecting a grammar a stronger method accepts.

**LR(1)** fixes it by carrying a lookahead in each item, so `[A -> α . , a]` means "reduce only on `a`".  It is precise and its state count explodes.  **LALR(1)** merges LR(1) states that share the same items, keeping almost all of the precision at SLR's state count.  That is why **LALR(1) is what Bison and PLY build**, and why `bison -v` output repays reading.

### LR(1) items, by hand

Here is the move from SLR to LR(1) on the smallest grammar that shows it.

```text
0  S' -> S
1  S  -> C C
2  C  -> c C
3  C  -> d
```

An LR(1) item adds a lookahead: `[C -> d ., c]` means "reduce only if the next token is `c`."  Closure changes in one place: from `[A -> x . B y, a]`, add `[B -> . z, b]` for every production `B -> z`, where `b` is each token that can follow this `B` (what `y` begins with, or `a` if `y` is empty).

Start with `[S' -> . S, $]`: the dot is before `S`, so `S`'s item gets `$`.  In `[S -> . C C, $]` another `C` follows, so its lookaheads are `FIRST(C)` = `c`, `d`.  Those items have the dot before a terminal:

```text
[S' -> . S, $]
[S  -> . C C, $]
[C  -> . c C, c]   [C -> . c C, d]
[C  -> . d, c]     [C -> . d, d]
```

Goto moves the dot and keeps the lookahead, and then closes.  Move past the first `C`, and the second `C` now has nothing after it, so the lookahead `$` comes down from the item above it:

```text
[S -> C . C, $]
[C -> . c C, $]
[C -> . d, $]
```

Now follow `d` from both of those states.  The production is the same, and the states differ:

```text
from the first state:   [C -> d ., c]  [C -> d ., d]
from the second state:  [C -> d ., $]
```

The machine remembers which `C` it is reading.  After the first `C` another must come, so `$` is an error there and the table has no reduce on it.  After the second, only `$` can follow.  SLR would reduce on all of `FOLLOW(C)` in both places.  This precision is what LR(1) buys, and the price is the state count: this grammar has ten LR(1) states.

---

## Section 11: Taking this to the assignment's grammar

The Parser assignment has you write these functions for LR(1), on a grammar with two precedence levels and parentheses.  It computes about thirty states, which is too many to do by hand, so three habits save time.

Compute one small result and check it before you go on; the assignment gives you a check after each function.

Keep every piece that repeats until nothing changes in the same shape, because FIRST sets, closure, and the set of states are all *fixed points*: you start small and keep going until a whole pass adds nothing.

When the table is done, read one row: the state holding both `E -> T .` and `T -> T . * F` shifts on `*` and reduces on `+`.  That row is where `*` binds tighter than `+`; nothing decided it at parse time.  It fell out of the item sets.

---

## Section 12: A second grammar, by hand

Here is the whole construction once more on a small grammar with no arithmetic in it, so you can see every state.  References: [LR parsing, part 1](https://www.youtube.com/watch?v=APJ_Eh60Qwo) and [part 2](https://www.youtube.com/watch?v=0kiTNN2kHyY).

```text
S' -> S        (production 0, the augmented start)
S  -> X y x    (production 1)
X  -> x X      (production 2)
X  -> y        (production 3)
```

```text
State 0:  S' -> .S
          S  -> .X y x
          X  -> .x X
          X  -> .y
```

```text
State 1 (0 on S):  S' -> S .
State 2 (0 on X):  S  -> X . y x
State 3 (0 on x):  X  -> x . X
                   X  -> .x X
                   X  -> .y
State 4 (0 on y):  X  -> y .
State 5 (2 on y):  S  -> X y . x
State 6 (3 on X):  X  -> x X .
State 7 (5 on x):  S  -> X y x .
```

The LR(0) table fills each reduce row on every token:

| State | `x` | `y` | `$` | `S` | `X` |
|---|---|---|---|---|---|
| 0 | s3 | s4 | | 1 | 2 |
| 1 | | | acc | | |
| 2 | | s5 | | | |
| 3 | s3 | s4 | | | 6 |
| 4 | r3 | r3 | r3 | | |
| 5 | s7 | | | | |
| 6 | r2 | r2 | r2 | | |
| 7 | r1 | r1 | r1 | | |

### Where the eight states come from: an NFA of items

A second route to the same eight states uses the DFA Simulator lab's subset construction: build an NFA from the grammar, then turn it into a DFA.

**Step 1: every item is an NFA state.**  Put the dot in every place in every production: eleven items, eleven states `i0`..`i10`, starting at `S' -> . S`.

**Step 2: two kinds of arrow.**

- *Moving the dot over a symbol is an arrow on that symbol:* `S -> X . y x` goes to `S -> X y . x` on `y`.
- *A dot before a nonterminal `B` gets an ε arrow to every item `B -> . w`*: the parser tries all of them for free.  This is the nondeterminism.
- An item with the dot at the far right has no arrows out.  It is finished, and it is where a reduce will happen.

| NFA state | Item | Arrows out |
|---|---|---|
| `i0` | `S' -> . S` | on `S` to `i1`; ε to `i2` |
| `i1` | `S' -> S .` | none |
| `i2` | `S -> . X y x` | on `X` to `i3`; ε to `i6` and `i9` |
| `i3` | `S -> X . y x` | on `y` to `i4` |
| `i4` | `S -> X y . x` | on `x` to `i5` |
| `i5` | `S -> X y x .` | none |
| `i6` | `X -> . x X` | on `x` to `i7` |
| `i7` | `X -> x . X` | on `X` to `i8`; ε to `i6` and `i9` |
| `i8` | `X -> x X .` | none |
| `i9` | `X -> . y` | on `y` to `i10` |
| `i10` | `X -> y .` | none |

**Step 3: the subset construction.**  Start with the ε-closure of the start state, then follow each symbol and close again, as in `run_nfa`.  Closure *is* the ε-closure, and GOTO *is* "move on the symbol, then close."

| DFA state | How it is built | NFA states in it |
|---|---|---|
| 0 | ε-closure of `{i0}`: `i0` reaches `i2`, and `i2` reaches `i6` and `i9` | `i0`, `i2`, `i6`, `i9` |
| 1 | state 0 on `S`: move to `i1`; nothing to close | `i1` |
| 2 | state 0 on `X`: move to `i3` | `i3` |
| 3 | state 0 on `x`: move to `i7`, and `i7`'s ε arrows add `i6` and `i9` | `i6`, `i7`, `i9` |
| 4 | state 0 on `y`, and also state 3 on `y`: move to `i10` | `i10` |
| 5 | state 2 on `y`: move to `i4` | `i4` |
| 6 | state 3 on `X`: move to `i8` | `i8` |
| 7 | state 5 on `x`: move to `i5` | `i5` |

<!-- run: id=cs374-tutorial-lr-construction-1 viz=env -->
```python
# items_nfa.py: the grammar's item NFA, and the subset construction that turns it into the LR(0) DFA.
PRODS = [("S'", ["S"]), ("S", ["X", "y", "x"]), ("X", ["x", "X"]), ("X", ["y"])]
NONTERMINALS = {"S'", "S", "X"}

# Every item is one NFA state: (production, dot position).
ITEMS = [(p, d) for p, (lhs, rhs) in enumerate(PRODS) for d in range(len(rhs) + 1)]

def show(item):
    lhs, rhs = PRODS[item[0]]
    return lhs + " -> " + " ".join(rhs[:item[1]] + ["."] + rhs[item[1]:])

def edges(item):
    """The NFA's arrows out of one item: one on the symbol after the dot,
    and an epsilon arrow to each production of that symbol if it is a nonterminal."""
    p, d = item
    rhs = PRODS[p][1]
    if d == len(rhs):
        return []                                   # dot at the end: no arrows out
    out = [(rhs[d], (p, d + 1))]                    # move the dot over the next symbol
    if rhs[d] in NONTERMINALS:
        out += [("eps", (q, 0)) for q, (lhs, _) in enumerate(PRODS) if lhs == rhs[d]]
    return out

print("NFA states and arrows:")
for i, item in enumerate(ITEMS):
    arrows = ", ".join("%s -> i%d" % (sym, ITEMS.index(dst)) for sym, dst in edges(item))
    print("  i%-2d %-16s %s" % (i, show(item), arrows or "(none)"))

def eps_closure(states):
    """Follow epsilon arrows until nothing new appears (a visited set, as in the DFA Simulator lab)."""
    result, frontier = set(states), list(states)
    while frontier:
        for sym, dst in edges(frontier.pop()):
            if sym == "eps" and dst not in result:
                result.add(dst)
                frontier.append(dst)
    return frozenset(result)

def move(states, symbol):
    return {dst for s in states for sym, dst in edges(s) if sym == symbol}

# Subset construction: each DFA state is the epsilon closure of a set of items.
start = eps_closure({(0, 0)})
dfa, order, work = {}, [start], [start]
while work:
    S = work.pop(0)
    for symbol in ["S", "X", "x", "y"]:
        T = move(S, symbol)
        if T:
            T = eps_closure(T)
            if T not in order:
                order.append(T)
                work.append(T)
            dfa[(order.index(S), symbol)] = order.index(T)

print("\nDFA states (subset construction):")
for n, S in enumerate(order):
    names = ", ".join("i%d" % ITEMS.index(it) for it in sorted(S))
    print("  state %d = [%s]: %s" % (n, names, "; ".join(show(it) for it in sorted(S))))
print("\nDFA arrows:")
for (src, sym), dst in sorted(dfa.items()):
    print("  state %d on %s -> state %d" % (src, sym, dst))
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lr-construction-1) <!-- code-viz link -->

It prints:

```text
NFA states and arrows:
  i0  S' -> . S        S -> i1, eps -> i2
  i1  S' -> S .        (none)
  i2  S -> . X y x     X -> i3, eps -> i6, eps -> i9
  i3  S -> X . y x     y -> i4
  i4  S -> X y . x     x -> i5
  i5  S -> X y x .     (none)
  i6  X -> . x X       x -> i7
  i7  X -> x . X       X -> i8, eps -> i6, eps -> i9
  i8  X -> x X .       (none)
  i9  X -> . y         y -> i10
  i10 X -> y .         (none)

DFA states (subset construction):
  state 0 = [i0, i2, i6, i9]: S' -> . S; S -> . X y x; X -> . x X; X -> . y
  state 1 = [i1]: S' -> S .
  state 2 = [i3]: S -> X . y x
  state 3 = [i6, i7, i9]: X -> . x X; X -> x . X; X -> . y
  state 4 = [i10]: X -> y .
  state 5 = [i4]: S -> X y . x
  state 6 = [i8]: X -> x X .
  state 7 = [i5]: S -> X y x .

DFA arrows:
  state 0 on S -> state 1
  state 0 on X -> state 2
  state 0 on x -> state 3
  state 0 on y -> state 4
  state 2 on y -> state 5
  state 3 on X -> state 6
  state 3 on x -> state 3
  state 3 on y -> state 4
  state 5 on x -> state 7
```

The DFA's state numbers match the hand construction, because both take the symbols in the same order.

### After a reduce: the production number, then the state the pop exposes

**The rule for every reduce.**

1. **`rn` names production `n`, not state `n`.**  Look `n` up in the numbered list of productions.  `r2` means `X -> x X`, and state 2 has nothing to do with it.
2. **Pop twice the length of the right-hand side.**  Each symbol on the stack has its state above it.  `X -> x X` has two symbols, so pop 4 items.
3. **Read the state that is now on top.**  Call it the *exposed state*.  It is the state the parser was in just before it started reading this right-hand side.
4. **Push the left-hand side, then push GOTO[exposed state, left-hand side].**  The reduce entry never says where to go next.  The GOTO column of the exposed state's row does.
5. **Leave the input where it is.**  Look up the same next character again, now in the new top state.

**Build the string first.**  Each step rewrites the rightmost nonterminal:

```text
S  =>  X y x        production 1
   =>  x X y x      production 2
   =>  x x X y x    production 2
   =>  x x y y x    production 3
```

The parser finds these four productions in reverse order: 3, then 2, then 2 again, then 1.

**The trace, on the LR(1) table.**

| Stack before the move | Next | Cell | What the parser does |
|---|---|---|---|
| `[0]` | `x` | row 0, `x`: `s3` | Shift: push `x` and state 3.  Move to the next character. |
| `[0 x 3]` | `x` | row 3, `x`: `s3` | Shift: push `x` and state 3.  Move to the next character. |
| `[0 x 3 x 3]` | `y` | row 3, `y`: `s4` | Shift: push `y` and state 4.  Move to the next character. |
| `[0 x 3 x 3 y 4]` | `y` | row 4, `y`: `r3` | Production 3 is `X -> y`.  Pop 2, which exposes state **3**.  Push `X`.  Row 3, column `X` holds 6, so push **6**.  The next character is still `y`. |
| `[0 x 3 x 3 X 6]` | `y` | row 6, `y`: `r2` | Production 2 is `X -> x X`.  Pop 4, which exposes state **3**.  Push `X`.  Row 3, column `X` holds 6, so push **6**.  The next character is still `y`. |
| `[0 x 3 X 6]` | `y` | row 6, `y`: `r2` | Production 2 again.  Pop 4, which this time exposes state **0**.  Push `X`.  Row 0, column `X` holds 2, so push **2**.  The next character is still `y`. |
| `[0 X 2]` | `y` | row 2, `y`: `s5` | Shift: push `y` and state 5.  Move to the next character. |
| `[0 X 2 y 5]` | `x` | row 5, `x`: `s7` | Shift: push `x` and state 7.  Move to the next character. |
| `[0 X 2 y 5 x 7]` | `$` | row 7, `$`: `r1` | Production 1 is `S -> X y x`.  Pop 6, which exposes state **0**.  Push `S`.  Row 0, column `S` holds 1, so push **1**. |
| `[0 S 1]` | `$` | row 1, `$`: `acc` | Accept. |

**Look at the two `r2` moves.**  Both happen in state 6 on `y`, and both apply production 2.  The first goes to state 6, the second to state 2.  The only difference is the state the pop exposes: the first `X` is inside another `x X`, so the pop lands in state 3; the second is at the front of `S -> X y x`, so the pop lands in state 0.

This is why the next state cannot be stored in the reduce entry: a reduce knows *what* it built, but only the exposed state knows *where it fits*.

Here is every reduce in this grammar, and where it can go:

| Reduce | Production | Items popped | If the pop exposes state 0 | If the pop exposes state 3 |
|---|---|---|---|---|
| `r3` | `X -> y` | 2 | GOTO[0, `X`] = 2 | GOTO[3, `X`] = 6 |
| `r2` | `X -> x X` | 4 | GOTO[0, `X`] = 2 | GOTO[3, `X`] = 6 |
| `r1` | `S -> X y x` | 6 | GOTO[0, `S`] = 1 | cannot happen: an `S` is only ever built from state 0 |

<!-- run: id=cs374-tutorial-lr-construction-2 viz=env -->
```python
# reduce_trace.py: the LR(1) table, and a driver that says out loud what each reduce does.
PROD = {1: ("S", ["X", "y", "x"]), 2: ("X", ["x", "X"]), 3: ("X", ["y"])}
ACTION = {
    (0, "x"): "s3", (0, "y"): "s4",
    (1, "$"): "acc",
    (2, "y"): "s5",
    (3, "x"): "s3", (3, "y"): "s4",
    (4, "y"): "r3",
    (5, "x"): "s7",
    (6, "y"): "r2",
    (7, "$"): "r1",
}
GOTO = {(0, "S"): 1, (0, "X"): 2, (3, "X"): 6}

def parse(text):
    tokens = list(text) + ["$"]
    stack, pos = [0], 0
    while True:
        state, tok = stack[-1], tokens[pos]
        act = ACTION.get((state, tok))
        print("%-24s next %s  %s" % (" ".join(map(str, stack)), tok, act or "ERROR"))
        if act is None or act == "acc":
            return act == "acc"
        n = int(act[1:])
        if act[0] == "s":                      # s n: n is a STATE
            stack += [tok, n]
            pos += 1
        else:                                  # r n: n is a PRODUCTION
            lhs, rhs = PROD[n]
            del stack[-2 * len(rhs):]          # pop each symbol and the state above it
            exposed = stack[-1]                # where we were before reading the rhs
            nxt = GOTO[(exposed, lhs)]
            print("%24s   production %d is %s -> %s: pop %d, exposed state %d, GOTO[%d, %s] = %d"
                  % ("", n, lhs, " ".join(rhs), 2 * len(rhs), exposed, exposed, lhs, nxt))
            stack += [lhs, nxt]                # the input does not move

print(parse("xxyyx"))
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-lr-construction-2) <!-- code-viz link -->

It prints:

```text
0                        next x  s3
0 x 3                    next x  s3
0 x 3 x 3                next y  s4
0 x 3 x 3 y 4            next y  r3
                           production 3 is X -> y: pop 2, exposed state 3, GOTO[3, X] = 6
0 x 3 x 3 X 6            next y  r2
                           production 2 is X -> x X: pop 4, exposed state 3, GOTO[3, X] = 6
0 x 3 X 6                next y  r2
                           production 2 is X -> x X: pop 4, exposed state 0, GOTO[0, X] = 2
0 X 2                    next y  s5
0 X 2 y 5                next x  s7
0 X 2 y 5 x 7            next $  r1
                           production 1 is S -> X y x: pop 6, exposed state 0, GOTO[0, S] = 1
0 S 1                    next $  acc
True
```

### The grammar as a pushdown automaton

Allison §6.3: every context-free grammar has a pushdown automaton (PDA) that accepts the same language.  There are two standard constructions, both parsers: top-down like recursive descent, and the LR parser above.

**The top-down PDA, built straight from the grammar.**  It needs only one state.  The stack holds the part of the sentence that still has to be matched, with the top on the left.

- Start with `S` on the stack, above a bottom marker `$`.
- For each production `A -> w`, add an ε move: pop `A` and push `w`, with `w`'s first symbol on top.  This grammar gives three: pop `S` and push `X y x`; pop `X` and push `x X`; pop `X` and push `y`.
- For each terminal `a`, add a move that reads `a` from the input and pops `a` from the stack.  This grammar gives two, for `x` and `y`.
- Accept when the input is used up and only `$` is left on the stack.

Here it is on `xyyx`:

| Stack (top on the left) | Input left | Move |
|---|---|---|
| `S $` | `x y y x` | Expand `S -> X y x`. |
| `X y x $` | `x y y x` | Expand `X -> x X`.  The other choice was `X -> y`, so this is a guess. |
| `x X y x $` | `x y y x` | Match `x`. |
| `X y x $` | `y y x` | Expand `X -> y`.  Another guess. |
| `y y x $` | `y y x` | Match `y`. |
| `y x $` | `y x` | Match `y`. |
| `x $` | `x` | Match `x`. |
| `$` | (empty) | Accept. |

This PDA is nondeterministic: with `X` on top it must guess.  One character of lookahead removes the guess (`x` means `X -> x X`, `y` means `X -> y`), which is LL(1), what recursive descent did.

**The bottom-up PDA is the LR parser.**  Its finite control is the DFA built above, and its stack holds states, with the grammar symbols between them so we can read it.

- A shift reads one character and pushes it and its state.
- A reduce by `A -> w` is an ε move.  It pops `w` with its states, exposing a state `e`, and pushes `A` and GOTO[`e`, `A`].
- It accepts when state 1 sees `$`.

It finds the same productions in the opposite order (3, 2, 1, a rightmost derivation in reverse), and the table makes every move deterministic, so it never guesses.

The language is regular, but the parser needs the stack to report which productions built the string; for real nesting it is needed even to say yes or no.

---

---

## Restored code

Code examples cut from this page are restored on the [restored code practice deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-restored-code-practice.md).

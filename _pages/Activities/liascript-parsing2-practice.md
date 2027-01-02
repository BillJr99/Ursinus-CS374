<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-parsing2-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md
        https://raw.githubusercontent.com/liaTemplates/WebDev/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Parsing, Part 2 Practice: the LR(1) Table Generator and Tracer

This is the practice companion to [Parsing, Part 2](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-parsing2.md).  It restores the interactive canonical LR(1) table generator and step-through tracer that the December concision pass removed, word for word, for you to run after class.

> **Read the two stacks together.** On a reduction, first pop the symbols and their states. Only then use the newly exposed state in GOTO. An LR(1) reduce action occupies only its item's lookahead column.  If that cell is empty, reject the input without reducing.

```html
<section id="cs374-lr1-tracer" style="font-family:system-ui,sans-serif;max-width:760px;margin:auto;border:1px solid #bccbdc;border-radius:12px;padding:16px;color:#17283e;background:#fff">
  <label for="lr1-input"><strong>Input string</strong> (x and y only)</label>
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">
    <input id="lr1-input" value="x x y y x" aria-label="LR(1) input tokens" style="flex:1;min-width:150px;padding:8px;border:1px solid #7b8fa6;border-radius:6px"/>
    <button id="lr1-load" type="button">Load input</button>
  </div>
  <p id="lr1-progress" aria-live="polite" style="font-weight:600"></p>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
    <div style="background:#eef4fb;padding:10px;border-radius:7px"><small>State stack</small><pre id="lr1-states" style="white-space:pre-wrap;font-size:1.05em"></pre></div>
    <div style="background:#eef4fb;padding:10px;border-radius:7px"><small>Symbol stack</small><pre id="lr1-symbols" style="white-space:pre-wrap;font-size:1.05em"></pre></div>
  </div>
  <p><small>Remaining input</small><br/><strong id="lr1-remaining" style="font-family:monospace"></strong></p>
  <div style="border-top:1px solid #bccbdc;padding-top:10px">
    <strong id="lr1-action"></strong>
    <p id="lr1-why" aria-live="polite"></p>
  </div>
  <div style="display:flex;gap:8px;justify-content:space-between;flex-wrap:wrap">
    <button id="lr1-prev" type="button">Previous</button>
    <button id="lr1-reset" type="button">Restart</button>
    <button id="lr1-next" type="button">Next step</button>
  </div>
</section>
```
```javascript
(function () {
  "use strict";
  const root = document.getElementById("cs374-lr1-tracer");
  if (!root) return;
  const el = (id) => root.querySelector("#" + id);
  function buildLR1(grammar, start, symbolOrder) {
    const nonterminals = new Set(grammar.map(p => p.lhs));
    let augmented = start + "'";
    while (nonterminals.has(augmented)) augmented += "'";
    const productions = [{lhs: augmented, rhs: [start]}].concat(grammar);
    nonterminals.add(augmented);
    const terminals = new Set(["$"]);
    grammar.forEach(p => p.rhs.forEach(x => {
      if (!nonterminals.has(x)) terminals.add(x);
    }));
    const first = new Map();
    terminals.forEach(t => first.set(t, new Set([t])));
    nonterminals.forEach(n => first.set(n, new Set()));
    // null denotes epsilon, including FIRST of an empty sequence.
    function firstSequence(sequence) {
      const result = new Set();
      for (const x of sequence) {
        for (const t of first.get(x)) if (t !== null) result.add(t);
        if (!first.get(x).has(null)) return result;
      }
      result.add(null);
      return result;
    }
    let changed;
    do {
      changed = false;
      for (const p of productions) {
        for (const t of firstSequence(p.rhs)) {
          if (!first.get(p.lhs).has(t)) {
            first.get(p.lhs).add(t); changed = true;
          }
        }
      }
    } while (changed);
    const itemKey = item => JSON.stringify(item);
    function closure(items) {
      const result = new Map(items.map(item => [itemKey(item), item]));
      do {
        changed = false;
        for (const [number, dot, lookahead] of Array.from(result.values())) {
          const p = productions[number], next = p.rhs[dot];
          if (!nonterminals.has(next)) continue;
          const following = firstSequence(p.rhs.slice(dot + 1).concat(lookahead));
          productions.forEach((q, index) => {
            if (q.lhs !== next) return;
            for (const token of following) {
              const item = [index, 0, token], key = itemKey(item);
              if (!result.has(key)) { result.set(key, item); changed = true; }
            }
          });
        }
      } while (changed);
      return Array.from(result.values()).sort((a, b) =>
        a[0] - b[0] || a[1] - b[1] || a[2].localeCompare(b[2]));
    }
    function gotoItems(items, symbol) {
      return closure(items.filter(([n, dot]) => productions[n].rhs[dot] === symbol)
        .map(([n, dot, token]) => [n, dot + 1, token]));
    }
    const symbols = symbolOrder || Array.from(nonterminals).filter(n => n !== augmented)
      .concat(Array.from(terminals).filter(t => t !== "$"));
    const states = [closure([[0, 0, "$"]])];
    const numbers = new Map([[JSON.stringify(states[0]), 0]]);
    const transitions = {};
    for (let i = 0; i < states.length; i++) {
      for (const symbol of symbols) {
        const target = gotoItems(states[i], symbol);
        if (!target.length) continue;
        const key = JSON.stringify(target);
        if (!numbers.has(key)) { numbers.set(key, states.length); states.push(target); }
        transitions[i + "," + symbol] = numbers.get(key);
      }
    }
    const action = {}, go = {}, conflicts = [];
    function putAction(state, terminal, entry) {
      const key = state + "," + terminal, cell = action[key] || (action[key] = []);
      if (cell.includes(entry)) return;
      cell.push(entry);
      if (cell.length > 1) conflicts.push({state, terminal, actions: cell.slice()});
    }
    states.forEach((items, i) => {
      for (const t of terminals) {
        const target = transitions[i + "," + t];
        if (target !== undefined) putAction(i, t, "s" + target);
      }
      for (const [n, dot, token] of items) {
        if (dot !== productions[n].rhs.length) continue;
        if (n === 0 && token === "$") putAction(i, "$", "acc");
        else if (n !== 0) putAction(i, token, "r" + n);
      }
      for (const n of nonterminals) {
        const target = transitions[i + "," + n];
        if (n !== augmented && target !== undefined) go[i + "," + n] = target;
      }
    });
    return {productions, first, states, action, go, conflicts};
  }
  // This symbol order gives the same breadth-first numbering as the deck.
  const table = buildLR1([
    {lhs: "S", rhs: ["X", "y", "x"]},
    {lhs: "X", rhs: ["x", "X"]},
    {lhs: "X", rhs: ["y"]}
  ], "S", ["S", "X", "x", "y"]);
  const {productions, action, go} = table;
  let trace = [], current = 0;
  function build(source) {
    if (!/^[xy\s]*$/.test(source)) throw new Error("Use x and y only, separated by optional spaces.");
    const tokens = source.replace(/\s+/g, "").split("").filter(Boolean).concat("$");
    let states = [0], symbols = [], pos = 0;
    const result = [];
    for (let counter = 0; counter < 1000; counter++) {
      const state = states[states.length - 1], lookahead = tokens[pos];
      const cell = action[String(state) + "," + lookahead] || [];
      const entry = cell[0];
      const snap = (title, why, terminal) => result.push({
        states: states.slice(), symbols: symbols.slice(),
        remaining: tokens.slice(pos).join(" "), title: title, why: why,
        terminal: !!terminal
      });
      if (cell.length > 1) {
        snap("Conflict", "ACTION[" + state + ", " + lookahead + "] contains " + cell.join(" / ") + ". Resolve the grammar before parsing.", true);
        return result;
      }
      if (!entry) {
        snap("Syntax error", "No ACTION[" + state + ", " + lookahead + "] entry. The parser rejects this input.", true);
        return result;
      }
      if (entry === "acc") {
        snap("Accept", "ACTION[1, $] = accept. The entire string reduced to S.", true);
        return result;
      }
      if (entry[0] === "s") {
        const target = Number(entry.slice(1));
        snap("Shift " + lookahead + " → state " + target,
             "ACTION[" + state + ", " + lookahead + "] = " + entry +
             ". Push the token and state " + target + "; advance the input.", false);
        symbols.push(lookahead);
        states.push(target);
        pos++;
      } else {
        const p = productions[Number(entry.slice(1))], len = p.rhs.length;
        const popped = len ? symbols.slice(-len).join(" ") : "";
        const exposed = states[states.length - 1 - len];
        const target = go[String(exposed) + "," + p.lhs];
        if (target === undefined) throw new Error("Missing GOTO[" + exposed + ", " + p.lhs + "]");
        snap("Reduce " + entry + ": " + p.lhs + " → " + p.rhs.join(" "),
             "ACTION[" + state + ", " + lookahead + "] = " + entry +
             ". Pop " + len + " symbol(s) (" + popped + ") and " + len +
             " state(s); exposed state " + exposed + ". GOTO[" + exposed +
             ", " + p.lhs + "] = " + target + ". The input does not advance.", false);
        symbols.splice(symbols.length - len, len);
        states.splice(states.length - len, len);
        symbols.push(p.lhs);
        states.push(target);
      }
    }
    throw new Error("Step limit reached");
  }
  function render() {
    const step = trace[current];
    el("lr1-progress").textContent = "Step " + (current + 1) + " of " + trace.length;
    el("lr1-states").textContent = step.states.join(" ");
    el("lr1-symbols").textContent = step.symbols.join(" ") || "∅";
    el("lr1-remaining").textContent = step.remaining || "(empty)";
    el("lr1-action").textContent = step.title;
    el("lr1-why").textContent = step.why;
    el("lr1-prev").disabled = current === 0;
    el("lr1-next").disabled = current === trace.length - 1;
  }
  el("lr1-next").addEventListener("click", function () {
    current = Math.min(current + 1, trace.length - 1); render();
  });
  el("lr1-prev").addEventListener("click", function () {
    current = Math.max(0, current - 1); render();
  });
  el("lr1-reset").addEventListener("click", function () {
    current = 0; render();
  });
  el("lr1-load").addEventListener("click", function () {
    try {
      trace = build(el("lr1-input").value); current = 0; render();
    } catch (e) {
      console.error("LR(1) tracer load:", e);
      el("lr1-progress").textContent = "Input error: " + e.message;
    }
  });
  trace = build(el("lr1-input").value);
  render();
}());
```
@WebDev.HTML_JS

**Try:** After tracing `x x y y x`, load `x y x`. The LR(1) table rejects it in state 4 on lookahead `x`, before any reduction, because ACTION[4, x] is empty.  In LR(0), state 4 could reduce on `x` and reject later.  Explain why the item's lookahead prevents that reduction.

---

## Restored code blocks from Part IV and the extensions

These blocks were cut from the class deck on December 25; they are copied word for word from before that pass.

### 0.  E' -> E

```
0.  E' -> E
1.  E  -> E + T
2.  E  -> T
3.  T  -> T * F
4.  T  -> F
5.  F  -> num
6.  F  -> ( E )
```

### INPUT: grammar G, start symbol S

```text
INPUT: grammar G, start symbol S
OUTPUT: canonical LR(1) item sets C, ACTION, GOTO, conflicts

augment G with fresh start symbol S' and production (0) S' -> S
number all productions 0..m
terminals := terminals(G) union {$}
nonterminals := nonterminals(G) excluding S'

FIRST_SEQUENCE(sequence):
    result := empty set
    for each symbol X in sequence:
        add FIRST(X) except epsilon to result
        if epsilon is not in FIRST(X): return result
    add epsilon to result
    return result

FIRST(t) := {t} for each terminal t
FIRST(A) := empty set for each nonterminal A, including S'
repeat:
    for each production A -> gamma:
        add FIRST_SEQUENCE(gamma) to FIRST(A)
until no FIRST set changes

CLOSURE(items):
    result := set(items)
    repeat:
        old_size := size(result)
        for each [A -> alpha . B beta, a] in snapshot(result):
            if B is a nonterminal:
                for each b in FIRST_SEQUENCE(beta followed by a):
                    for each production (p) B -> gamma:
                        insert [B -> . gamma, b] labeled p into result
    until size(result) = old_size
    return result

GOTO_ITEMS(I, X):
    moved := { [A -> alpha X . beta, a]
               for [A -> alpha . X beta, a] in I }
    return CLOSURE(moved) if moved is nonempty, else empty set

C := [CLOSURE({[S' -> . S, $]})]
transitions := empty map
for each unprocessed state I_i in C:
    for each grammar symbol X except $, in a fixed order:
        J := GOTO_ITEMS(I_i, X)
        if J is nonempty:
            if J is new, append it to C
            transitions[i, X] := index(J)

ACTION, GOTO := empty tables
conflicts := empty list

PUT_ACTION(i, terminal, action):
    cell := ACTION[i, terminal], initially an empty set
    if action is not in cell:
        add action to cell
        if size(cell) > 1: record (i, terminal, copy(cell)) in conflicts

for each state I_i in C:
    for each terminal t with transitions[i, t] = j:
        PUT_ACTION(i, t, shift j)
    for each completed item [A -> alpha ., a] with production number p:
        if A = S' and a = $:
            PUT_ACTION(i, $, accept)
        else if A is not S':
            PUT_ACTION(i, a, reduce p)
    for each nonterminal A other than S':
        if transitions[i, A] = j:
            GOTO[i, A] := j

report every conflict; do not declare a conflicted table deterministic
return C, ACTION, GOTO, conflicts
```

### S -> A B | C D

```text
S -> A B | C D
A -> id_a
C -> id_c
B -> id_b
D -> id_d
```

### S' -> S

```text
S' -> S
S  -> E
E  -> E + E
E  -> id

Reachable state after E + E:
    [E -> E + E ., +]   (reduce by E -> E + E on '+')
    [E -> E . + E, +]   (shift on '+')

Input: id + id + id
Reduce first: (id + id) + id
Shift first:  id + (id + id)
```

### S' -> S

```text
S' -> S
S  -> A | B
A  -> id
B  -> id

Reachable state after id:
    [A -> id ., $]    (reduce by A -> id on '$')
    [B -> id ., $]    (reduce by B -> id on '$')

On '$', both reductions are available.
```

### # Compute FIRST and FOLLOW sets for a context-free grammar.

```python
# Compute FIRST and FOLLOW sets for a context-free grammar.
# Grammar is represented as a dict: NT -> list of productions (lists of symbols).
# Use '' (empty string) to represent epsilon.

EPSILON = ''
EOF     = '$'

def compute_first(grammar):
    """
    Compute FIRST(X) for every symbol X in the grammar.
    FIRST(terminal) = {terminal}
    FIRST(NT)       = union over all productions of FIRST of each RHS
    """
    first = {}
    # Initialize: terminals map to themselves, NTs start empty
    all_symbols = set(grammar.keys())
    for nt in grammar:
        first[nt] = set()

    changed = True
    while changed:
        changed = False
        for nt, productions in grammar.items():
            for prod in productions:
                if prod == [EPSILON]:
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON)
                        changed = True
                    continue
                for sym in prod:
                    if sym not in all_symbols:
                        # sym is a terminal
                        if sym not in first[nt]:
                            first[nt].add(sym)
                            changed = True
                        break   # terminals don't derive epsilon
                    else:
                        # sym is a nonterminal: add FIRST(sym) - {epsilon}
                        new = first[sym] - {EPSILON}
                        if not new.issubset(first[nt]):
                            first[nt] |= new
                            changed = True
                        if EPSILON not in first[sym]:
                            break   # can't skip past sym
                else:
                    # All symbols can derive epsilon
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON)
                        changed = True
    return first

def first_of_string(symbols, first_sets, grammar_nts):
    """Compute FIRST of a sequence of symbols."""
    result = set()
    for sym in symbols:
        if sym == EPSILON:
            result.add(EPSILON)
            break
        if sym not in grammar_nts:
            result.add(sym)   # terminal
            break
        result |= (first_sets[sym] - {EPSILON})
        if EPSILON not in first_sets[sym]:
            break
    else:
        result.add(EPSILON)
    return result

def compute_follow(grammar, first):
    """Compute FOLLOW(A) for each nonterminal A."""
    nts = set(grammar.keys())
    start = next(iter(grammar))   # first NT is the start symbol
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
                        continue   # only track NTs
                    beta = prod[i+1:]
                    first_beta = first_of_string(beta, first, nts) if beta else {EPSILON}
                    # Add FIRST(beta) - {epsilon} to FOLLOW(sym)
                    new_terms = first_beta - {EPSILON}
                    if not new_terms.issubset(follow[sym]):
                        follow[sym] |= new_terms
                        changed = True
                    # If epsilon in FIRST(beta), add FOLLOW(nt) to FOLLOW(sym)
                    if EPSILON in first_beta:
                        if not follow[nt].issubset(follow[sym]):
                            follow[sym] |= follow[nt]
                            changed = True
    return follow

# Grammar: E -> E + T | T,  T -> T * F | F,  F -> ( E ) | num
# (Left-recursive - fine for LR; LL(1) needs a rewritten version)
# LL(1)-compatible version:
#   E  -> T E'
#   E' -> + T E' | epsilon
#   T  -> F T'
#   T' -> * F T' | epsilon
#   F  -> ( E ) | num

grammar = {
    'E':  [['T', "E'"]],
    "E'": [['+', 'T', "E'"], [EPSILON]],
    'T':  [['F', "T'"]],
    "T'": [['*', 'F', "T'"], [EPSILON]],
    'F':  [['(', 'E', ')'], ['num']],
}

first  = compute_first(grammar)
follow = compute_follow(grammar, first)

print("FIRST sets:")
for nt in grammar:
    symbols = sorted(x if x else 'ε' for x in first[nt])
    print(f"  FIRST({nt:<4}) = " + "{ " + ", ".join(symbols) + " }")

print()
print("FOLLOW sets:")
for nt in grammar:
    symbols = sorted(follow[nt])
    print(f"  FOLLOW({nt:<4}) = " + "{ " + ", ".join(symbols) + " }")
```

### # Build the LL(1) parse table and run a table-driven LL(1) parser.

```python
# Build the LL(1) parse table and run a table-driven LL(1) parser.

EPSILON = ''
EOF     = '$'

# Reuse the grammar and set-computation functions from the previous cell.
def compute_first(grammar):
    first = {nt: set() for nt in grammar}
    nts = set(grammar.keys())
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
                    if sym not in nts:
                        if sym not in first[nt]:
                            first[nt].add(sym); changed = True
                        break
                    else:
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
        result |= (first_sets[sym] - {EPSILON})
        if EPSILON not in first_sets[sym]:
            break
    else:
        result.add(EPSILON)
    return result

def compute_follow(grammar, first):
    nts = set(grammar.keys())
    start = next(iter(grammar))
    follow = {nt: set() for nt in nts}
    follow[start].add(EOF)
    changed = True
    while changed:
        changed = False
        for nt, productions in grammar.items():
            for prod in productions:
                if prod == [EPSILON]: continue
                for i, sym in enumerate(prod):
                    if sym not in nts: continue
                    beta = prod[i+1:]
                    fb = first_of_string(beta, first, nts) if beta else {EPSILON}
                    new = fb - {EPSILON}
                    if not new.issubset(follow[sym]):
                        follow[sym] |= new; changed = True
                    if EPSILON in fb:
                        if not follow[nt].issubset(follow[sym]):
                            follow[sym] |= follow[nt]; changed = True
    return follow

def build_ll1_table(grammar, first, follow):
    """
    Build the LL(1) parse table.
    Returns (table, conflicts) where table[NT][terminal] = production (list),
    and conflicts is a list of (NT, terminal) cells with multiple entries.
    """
    nts = set(grammar.keys())
    table = {nt: {} for nt in nts}
    conflicts = []

    for nt, productions in grammar.items():
        for prod in productions:
            if prod == [EPSILON]:
                first_alpha = {EPSILON}
            else:
                first_alpha = first_of_string(prod, first, nts)

            for t in first_alpha - {EPSILON}:
                if t in table[nt]:
                    conflicts.append((nt, t, table[nt][t], prod))
                table[nt][t] = prod

            if EPSILON in first_alpha:
                for t in follow[nt]:
                    if t in table[nt]:
                        conflicts.append((nt, t, table[nt][t], [EPSILON]))
                    table[nt][t] = [EPSILON]
    return table, conflicts

def ll1_parse(tokens, grammar, table, start='E'):
    """
    Table-driven LL(1) parser.
    tokens: list of terminal strings, ending with '$'.
    Returns a trace of (stack, input, action) triples.
    """
    nts = set(grammar.keys())
    stack = [EOF, start]
    pos = 0
    trace = []

    while stack:
        top = stack[-1]
        current = tokens[pos] if pos < len(tokens) else EOF
        stack_str = ' '.join(reversed(stack))
        input_str = ' '.join(tokens[pos:])

        if top == EOF and current == EOF:
            trace.append((stack_str, input_str, 'ACCEPT'))
            return trace, True
        elif top == current:
            trace.append((stack_str, input_str, f'match {current!r}'))
            stack.pop()
            pos += 1
        elif top in nts:
            if current in table[top]:
                production = table[top][current]
                prod_str = ' '.join(production) if production != [EPSILON] else 'ε'
                trace.append((stack_str, input_str, f'{top} -> {prod_str}'))
                stack.pop()
                if production != [EPSILON]:
                    for sym in reversed(production):
                        stack.append(sym)
            else:
                trace.append((stack_str, input_str, f'ERROR: no entry for {top} on {current!r}'))
                return trace, False
        else:
            trace.append((stack_str, input_str, f'ERROR: expected {top!r}, got {current!r}'))
            return trace, False

    return trace, False

grammar = {
    'E':  [['T', "E'"]],
    "E'": [['+', 'T', "E'"], [EPSILON]],
    'T':  [['F', "T'"]],
    "T'": [['*', 'F', "T'"], [EPSILON]],
    'F':  [['(', 'E', ')'], ['num']],
}

first  = compute_first(grammar)
follow = compute_follow(grammar, first)
table, conflicts = build_ll1_table(grammar, first, follow)

print("LL(1) Parse Table (non-empty cells):")
for nt in grammar:
    for term, prod in sorted(table[nt].items()):
        prod_str = ' '.join(prod) if prod != [EPSILON] else 'ε'
        print(f"  table[{nt}][{term!r}] = {prod_str}")

if conflicts:
    print("\nCONFLICTS (grammar is NOT LL(1)):")
    for c in conflicts:
        print(f"  {c}")
else:
    print("\nNo conflicts - grammar is LL(1).")

# Run the parser on 'num + num * num $'
tokens_input = ['num', '+', 'num', '*', 'num', '$']
print(f"\nParsing: {' '.join(tokens_input[:-1])}")
print(f"{'Stack':<35} {'Input':<25} Action")
print("-" * 75)
trace, accepted = ll1_parse(tokens_input, grammar, table)
for stack, inp, action in trace:
    print(f"{stack:<35} {inp:<25} {action}")
print(f"\nResult: {'ACCEPTED' if accepted else 'REJECTED'}")
```

### /* a.c */                        /* b.c */

```c
/* a.c */                        /* b.c */
#include <stdio.h>               #include <stdio.h>
int counter;                     int counter;
int main(void) {                 void show(void) {
    counter = 5;                     printf("b sees %d\n", counter);
    show();                          counter = 99;
    printf("a sees %d\n", counter);
    return 0;
}                                }
```

### # Paste the obj/link/report definitions from the Model above this line

```python
# Paste the obj/link/report definitions from the Model above this line.

# TODO 1: add a size to every symbol, so 'defines' entries look like
#         ("counter", "GLOBAL", 4). Then make link() report a warning when a
#         'uses' hole and its matching 'defines' tab disagree about size.
#
# TODO 2: now try to catch a 'float' in one file declared as an 'int' in
#         another. Both are 4 bytes. Show that your size check cannot see it,
#         and say what a symbol entry would have to carry in order to.
#
# TODO 3: 'static' hid a name from the linker entirely. Add a fourth scenario
#         where a.o marks 'counter' LOCAL but b.o says it uses 'counter'.
#         What should the linker do, and what does your link() actually do?
```

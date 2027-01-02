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

This is the practice companion to [Parsing, Part 2](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-parsing2.md). It builds the LR(1) table for that deck's grammar and steps through the parse of an input you type, so you can check a trace you did by hand.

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

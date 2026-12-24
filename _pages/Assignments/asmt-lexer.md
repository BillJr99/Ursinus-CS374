---
layout: assignment
permalink: /Assignments/Lexer
title: "CS374: Principles of Programming Languages - The Lexer"

info:
  coursenum: CS374
  purpose: "To turn the class tokenizer into the first permanent component of your language pipeline: a reusable Lexer with a stable peek/advance/expect interface."
  tilt:
    task: "Specify an ordered token grammar.  Build a reusable Lexer component with peek/advance/expect, string escapes, and a configurable token specification, either hand-rolled in Python or in the generator-toolchain direction (Flex or PLY).  Then add positioned error reporting and a full test suite."
    criteria: "I assess your work on a correctly ordered token spec, an idempotent side-effect-free Lexer interface, and precise error reporting with a full test suite.  The rubric applies the same way to whichever direction you choose.  The full breakdown is in the rubric below."
  points: 100
  goals:
    - To specify a complete token grammar for the project language using ordered regular-expression rules
    - To harden the class tokenizer into a reusable Lexer component with peek, advance, and expect interface methods
    - To implement string literals with escape sequences and JSON-configurable token specifications
    - To report lexical errors with precise line and column positions and support both fail-fast and collect-all error modes
    - To deliver a fully tested component that other code can import unchanged
  rubric:
    - weight: 10
      description: "Part 0: Before You Start - Tokens and Scanning"
      preemerging: The line is not tokenized and no token-class patterns are written
      beginning: The line is tokenized but tokens carry no types, or the awkward cases are not addressed
      progressing: The line is hand-tokenized with types and values and three patterns are written, but no overlapping pair is identified, or the 12foo and == cases are answered without reasoning
      proficient: x = 12 + foo(3) is hand-tokenized with a type and value per token; 12foo and = = versus == are each answered with a defended position; three token-class patterns are written and one overlapping pair is identified with a statement of which rule wins and why order matters
    - weight: 27
      description: "Token Specification (Goal 1: specify a complete token grammar using ordered regular-expression rules)"
      preemerging: Fewer than half the token types in the specification table are defined, or the patterns are so incorrect that the lexer cannot tokenize even simple programs
      beginning: Most token types are defined but several patterns are wrong (e.g., keywords not prioritized over identifiers, or operators missing from the spec)
      progressing: All required token types are defined with correct patterns, but the specification has a minor ordering or coverage gap (e.g., multi-character operators not listed before single-character ones)
      proficient: Every token type in the specification table is defined in the correct priority order (keywords before IDENT, multi-character operators before their single-character prefixes, whitespace and comments skipped), showing command of ordered regular-expression rules; the spec is externalized in a loadable JSON file (or, in the generator-toolchain direction, expressed as an ordered Flex/PLY rule specification); and the lexing theory questions (Step 1d) are answered with mechanism-level reasoning about maximal munch, keyword handling, and the lexer/parser division of labor
    - weight: 36
      description: "Lexer Implementation (Goal 2: harden the tokenizer into a reusable Lexer component with peek, advance, and expect)"
      preemerging: The Lexer class does not exist or the peek/advance interface is fundamentally broken
      beginning: The Lexer class exists with peek and advance, but one or both are incorrect (e.g., peek consumes input, or advance skips tokens)
      progressing: peek and advance work correctly for most inputs, but edge cases fail (e.g., repeated peek calls return different tokens, or EOF is not handled gracefully)
      proficient: The Lexer class implements peek, advance, and expect correctly; peek is idempotent, both return an EOF token at end of input, and expect raises a located LexError on mismatch, showing that the component is ready to be imported unchanged by the parser; the lexer has no side effects at import time
    - weight: 27
      description: "Error Handling, Positions, and Test Suite (Goals 3-5: escape sequences, precise error positions, collect-all mode, and a fully tested deliverable)"
      preemerging: Lexical errors crash Python with an unhandled exception, positions are absent, and no test suite exists
      beginning: Errors are caught and reported, but positions are missing or incorrect, and the test suite covers only a handful of token types
      progressing: Errors include line and column and the test suite covers most token types, but error recovery (collect-all mode) is missing or incorrect, and escape sequences are not fully tested
      proficient: Every error includes line, column, and the offending text; collect-all mode gathers every error in a single pass without stopping; string-literal escape sequences are fully implemented; and the test suite covers all token types, all escape sequences, all maximal-munch cases, and at least five deliberate error programs with expected messages verified, showing a deliverable that the team project can import unchanged
  readings:
    - rtitle: "Tokens and Scanning Activity"
      rlink: "Activities/liascript-tokensscanning.md"
      liapage: true
    - rtitle: "Python for Language Work: generators and yield, behind the tokenize generator"
      rlink: "../Tutorials/PythonForLanguageWork#generators-and-yield"
    - rtitle: "regex101 (interactive regex tester; set the Flavor to Python, and switch to PCRE only to use its step-by-step debugger)"
      rlink: "https://regex101.com/"
    - rtitle: "pythex (tests patterns with Python's own re module, in your browser)"
      rlink: "https://pythex.org/"

tags:
  - lexer
  - languages
  - pipeline

---
In this assignment you turn the class tokenizer into a **component**: a module that other code imports and uses without changing it.  You leave with a `Lexer` class behind a three-method contract (`peek`, `advance`, and `expect`), a token specification you can swap out with a JSON file, and a test suite that proves both.

- **Build:** Parts 1-3 step by step (hand-rolled direction), or the same component from a generator specification.
- **Hand in:** one ZIP with `lexer.py`, `token_spec.json`, `token_spec_alt.json`, `test_lexer.py`, `test_output.txt`, and `readme.md`.  See [Deliverables](#deliverables).
- **Run and test:** `python3 test_lexer.py`, from your project folder, after each test class.
- **Graded on:** the token spec (27 points), the `Lexer` class (36 points), errors, positions, and the test suite (27 points), and the warm-up below (10 points).  The rubric is on this page.

Read the direction you build and skip the other one.  Test after each step before you move on.

---

## Part 0: Before You Start (Tokens and Scanning)

Do this part on paper (about twenty minutes) before you write any lexer code.  Hand-tokenize `x = 12 + foo(3)` with a type and a value per token, predict what your scanner should do with `12foo` and with `= =` versus `==`, write the regexes for three token classes, and name one pair of patterns that overlap: which rule wins, and why does order matter?

> **Bring to class.** Your answer for `12foo`: one token, two tokens, or an error.  Disagreement is the point; Part 1's ordered `TOKEN_SPEC` turns your answer into a design decision.

---

## Choose Your Direction

One assignment, one deliverable, one rubric, two directions.  Most students take the hand-rolled one.

| Direction | What you build | What you need | Pick this if |
|-----------|----------------|---------------|--------------|
| **Hand-rolled Python** (the core direction) | The `Lexer` yourself, in Python, on top of the `re` module, following Parts 1-3 step by step | Python 3.10 or newer and the standard library | You want step-by-step guidance through Parts 1-3: worked code at the start, then algorithms, then specifications you implement on your own.  Most students take this direction. |
| **Generator toolchain** (Flex or PLY) | The same component from a generator specification: a Flex `.l` file (for C) or a PLY `tokens`/`t_*` module (for Python), wrapped behind the same `peek`/`advance`/`expect` contract | Flex with a C compiler and `make`, or the PLY package for Python | You want hands-on time with the tools that produce the scanners inside major compilers, and you are comfortable mapping Parts 1-3 onto a generator yourself. |

The generator direction swaps the *vehicle* of Parts 1 and 2 for a generator specification; the interface contract, Part 3, the deliverables, and the rubric apply the same way.  See **[The Generator-Toolchain Direction](#the-generator-toolchain-direction-flex-or-ply)** for the mapping.

---

## Getting Started

You need Python 3.10 or newer with only the standard library, your class tokenizer and its tested Regex patterns, and a terminal and an editor (see the [dev environment]({{ site.baseurl }}/Tutorials/DevEnvironment) and [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) pages if either is new to you).  Record your Python version in your readme.

Make one folder (`mkdir cs374-lexer`, then `cd cs374-lexer`), create the five deliverable files in it up front (`lexer.py`, `token_spec.json` and `token_spec_alt.json`, `test_lexer.py`, and `readme.md`), and run every command from inside it (`python3 --version` should report 3.10 or newer).

The three scratch files are for trying things out; you do not submit them.

| Step | File you work in | What you do there |
|---|---|---|
| Before You Code | `explore_lexer.py` (scratch) | run a short tour of `re`, generators, and dataclasses |
| 1a | `lexer.py` | fill in the full `TOKEN_SPEC` |
| 1b | `lexer.py` | define the `Token` dataclass |
| 1c.1, 1c.2 | `lexer.py` | add the `advance_position` and `match_rule` helpers (with `LexError` and `COMPILED_SPEC`), each checked on its own |
| 1c.3 | `lexer.py` | integrate the helpers into the `tokenize` generator |
| 1a to 3b | `scratch.py` (scratch) | print tokens and probe each new feature |
| 1d | `readme.md` | answer the three theory questions under `Lexing Theory` |
| 2a.1 to 2a.5, 2b | `lexer.py` | add the `Lexer` class one method at a time (`_fill`, `peek`, `advance`, `expect`), then run the full probe |
| 2c.1 to 2c.4 | `lexer.py` | add the decoded-value field, the `STRING` rule, and `decode`, each checked on its own, then integrate them into `tokenize` |
| 2d.1 to 2d.5 | `token_spec.json`, `token_spec_alt.json`, `lexer.py` | move the rules to JSON, write `load_spec`, add the `spec` and `config_path` parameters, then run the alternate dialect |
| 3a, 3b.1 to 3b.3 | `lexer.py` | add error positions, then `LexErrorList`, the `error_mode` parameter, and the `collect_all` branch |
| 3c.1 to 3c.5 | `test_lexer.py`, then `test_output.txt` | write the test suite one test class at a time, then save its output |

> **Time budget.** Part 0 takes twenty minutes on paper; budget roughly ten to twelve hours in total (Part 3's test suite takes longer than it looks).  The first thirty minutes at the keyboard get you a six-rule lexer printing tokens: the Step 1b dataclass with six rules, the Step 1c helpers and generator, and `python3 scratch.py` on `tokenize("let x = 42;")`.

> **If the first run fails.** `lets` comes out as `LET` plus `IDENT("s")`: the keyword pattern needs its `(?!\w)` boundary check.  `ModuleNotFoundError`: run from inside `cs374-lexer`.

### Your First 30 Minutes

Do this first: the Step 1b dataclass with six rules (`WHITESPACE`, `LET`, `IDENT`, `EQ`, `INT`, `SEMICOLON`), the Step 1c helpers and generator under it, and a two-line `scratch.py` that prints each token of `tokenize("let x = 42;")`.  Change the source to `"lets x = 42;"` and run again: `lets` must come out as a single `IDENT`.  Learn the boundary check now with six rules, not later with thirty-seven.

### Suggested Pacing

See the course schedule for the assigned and due dates.  Your starting point is the class tokenizer, together with the tested patterns from the **Regular Expressions** assignment.  The Finite Automata Simulators lab falls inside this window and builds the state-machine reasoning Part 1 asks for.

| Checkpoint | You should have |
|------------|----------------|
| On assignment | `Token` dataclass and a six-rule `tokenize` generator working (grown from the class tokenizer) |
| Checkpoint 1 | Parts 1-2a: full `TOKEN_SPEC` passing all maximal-munch cases, and the core `Lexer` class with `peek`/`advance`/`expect` working |
| Automata lab due | Parts 2b-2c: string escapes and JSON configuration (both dialects) |
| Due date | Part 3 error modes with precise positions and the full test suite complete; readme written; ZIP assembled and submitted |

---

## Part 1: Token Specification

> **Why this matters.** This lexer gets *maximal munch* from rule order: the `tokenize` loop in Step 1c takes the *first* rule that matches, so keywords go before identifiers and longer operators before their prefixes.  (Flex instead takes the longest match and uses rule order only for ties; Step 1d's first question asks about both rules.)

### Before You Code: How a Lexer Lives in Python

Part 1 uses `(name, pattern)` tuples, `re.compile` with `.match(source, pos)`, a generator, and a dataclass.  [A Lexer's Tools]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#a-lexers-tools) shows each one with a short script, `explore_lexer.py`, to run before you start.

### Step 1a: Define the TOKEN_SPEC

**Run:** the seven cases below, once Step 1c's `tokenize` works.

Each rule is a `(token_name, regex_pattern)` pair in a raw string.  The tokenizer takes the first rule that matches, so order the list the way the "Why this matters" box says.  Replace your six-rule `TOKEN_SPEC` with this list and fill in each `TODO`; the comments give each token's lexemes, with a few rules worked for you.

```python
TOKEN_SPEC = [
    # Skipped tokens.  tokenize drops these after counting their newlines.
    ("COMMENT",    r"#[^\n]*"),                 # "# note", through the end of the line
    ("WHITESPACE", r"[ \t\n]+"),                # spaces, tabs, and newlines

    # Literals.
    # TODO: STRING   "hello".  A double quote, any run of characters that are neither a
    #                double quote nor a newline, and a double quote.  Step 2c adds escapes.
    # TODO: FLOAT    3.14, 0.5.  Digits, a dot, digits.  Escape the dot, because a bare .
    #                matches any character.
    # TODO: INT      42, 0.  Digits only, and after FLOAT so that 3.14 is not cut off at 3.
    #                There is no sign, because the parser handles unary minus.

    # Keywords, all before IDENT.  (?!\w) means "not followed by a letter, digit, or
    # underscore," so iffy fails this rule and falls through to IDENT.
    ("IF",         r"if(?!\w)"),
    # TODO: ELSE, WHILE, LET, PRINT, TRUE, FALSE, in the same form as IF.
    # TODO: AND, OR, NOT.
    # TODO: FUN.  Function definitions use this.

    ("IDENT",      r"[a-zA-Z_][a-zA-Z0-9_]*"),  # foo, my_var, x1

    # Two-character operators, each above the one-character operator it starts with.
    ("LE",         r"<="),
    # TODO: GE >=, EQEQ ==, NEQ !=, and ARROW ->, the return-type annotation.

    # One-character operators and punctuation.  Six of them mean something in a regex and
    # need a backslash: + * ( ) { }.  The others need none.
    ("LT",         r"<"),
    ("PLUS",       r"\+"),
    # TODO: GT >, EQ =, BANG ! (logical negation), MINUS -, STAR *, SLASH /
    # TODO: LPAREN (, RPAREN ), LBRACE {, RBRACE }
    # TODO: SEMICOLON ;, COLON : (as in let x: Num = 42;), COMMA , (parameter and argument lists)
]
```

When you finish, the list has thirty-seven rules.  Once Step 1c's `tokenize` works, run these seven maximal-munch cases through `scratch.py`: `iffy` -> `IDENT("iffy")`; `<=` -> `LE`; `==` -> `EQEQ`; `whiles` -> `IDENT("whiles")`; `notable` -> `IDENT("notable")`; `->` -> `ARROW`; `!=` -> `NEQ`.  If one splits, the fix is the order of two rules, never the loop.

### Step 1b: Token Dataclass

**Run:** nothing yet; Step 1c prints your first tokens.

A `Token` is one labeled piece of source text plus where it came from: four fields (`type`, `value`, `line`, `col`).  EOF has type `"EOF"`, value `""`, and the position just past the last character consumed (`"let x = 42;"` ends with EOF at col 12).  Step 2c adds the decoded-value field.

```python
from dataclasses import dataclass

@dataclass
class Token:
    type: str     # e.g. "IDENT"
    value: str    # the raw lexeme, e.g. "foo"
    line: int     # 1-indexed line of the first character
    col: int      # 1-indexed column of the first character
    # TODO (Step 2c): add a field for the decoded value of a STRING token
```

### Step 1c: Baseline Tokenize Generator

**Run:** the one-line check after each helper, then `python3 scratch.py`.

`tokenize(source: str) -> Iterator[Token]` finds the first matching rule, yields a token unless it is WHITESPACE or COMMENT, and moves past the match.  Build it in three pieces: two helpers you test on their own, then Step 1c.3 integrates them.  If `yield` is new to you, start with [Generators and `yield`]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#generators-and-yield) and the deck's [What `yield` Does]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-tokensscanning.md#13) slide.

#### Step 1c.1: Track the line and column (`advance_position`)

Add the function below to `lexer.py`, write its body from its `# Step` comments, and run the check.

```python
def advance_position(text: str, line: int, col: int) -> tuple[int, int]:
    """Return the (line, col) just past text, given that text starts at (line, col)."""
    # Step 1: count the newlines in text.
    # Step 2: with no newline, the line stays the same and the column grows by the length of text.
    # Step 3: with one or more, the line grows by that count, and the column is the number of
    #         characters after the LAST newline, plus one.
    ...
```

| Step | How to think about it |
|---|---|
| Step 1 | `str.count("\n")` tells you how many lines to add. |
| Steps 2 and 3 | With no newline, the column grows by the length of the text.  With one or more, the column is the number of characters after the *last* newline, plus one, and `str.rfind("\n")` tells you where that last newline sits. |

*The column rule, worked once.*  For the whitespace `"\n  "`, `text.rfind("\n")` is 0 and two characters follow it, so the next token sits in column 3 of the new line.

```bash
python3 -c "from lexer import advance_position as a; print(a('let', 1, 1), a('\n  ', 1, 4), a('x\ny\n', 2, 3))"
```

> **Expected:** `(1, 4) (2, 3) (4, 1)`.
>
> ```text
> (1, 4) (2, 3) (4, 1)
> ```

> **If it fails.** `(2, 6)` in the middle: after a newline you kept adding to the old column; compute `col` fresh with the column rule above.

#### Step 1c.2: Find the first rule that matches (`match_rule`)

Add the three pieces below (each pattern compiles once, up front, into `COMPILED_SPEC`), write the body of `match_rule` from its `# Step` comments, and run the check.

```python
import re
from typing import Iterator

class LexError(Exception):
    """A lexical error.  Part 3 adds line, col, and the offending text.  An empty body is enough for now."""

# COMPILED_SPEC: one (name, compiled pattern) pair per TOKEN_SPEC rule, in the same order.

def match_rule(spec, source: str, pos: int):
    """Return (name, match) for the FIRST rule in spec that matches at pos, or None if none does."""
    # Step 1: try each (name, compiled pattern) pair in spec, in order, at pos.
    # Step 2: on the FIRST rule that matches, return its name and the match object.
    # Step 3: if no rule matched, return None.
    ...
```

| Step | How to think about it |
|---|---|
| Steps 1 and 3 | You need to know, after trying every rule, whether any of them matched.  Here the early `return` inside the loop does that: the line after the loop runs only when nothing matched.  If you later fold this loop into `tokenize`, a flag variable works, and so does Python's `for` ... `else`: the `else` block runs only when the loop finishes without a `break`. |
| Step 2 | Use `.match(source, pos)`, never `.search`; Before You Code explains why. |

```bash
python3 -c "from lexer import match_rule, COMPILED_SPEC as S; n, m = match_rule(S, 'let x', 0); print(n, repr(m.group()), m.end()); print(match_rule(S, 'let x', 3)[0]); print(match_rule(S, '@', 0))"
```

> **Expected:** `m.end()` is 3 (the space after `let`); no rule matches `@`, so the helper returns `None`, which Step 1c.3 turns into a `LexError`.
>
> ```text
> LET 'let' 3
> WHITESPACE
> None
> ```

#### Step 1c.3: Integrate the pieces into `tokenize`

Add the `tokenize` generator below `match_rule` and fill in the three `TODO`s (each a line or two), then run `python3 scratch.py` to print every token of `tokenize("let x = 42;")`.

```python
def tokenize(source: str) -> Iterator[Token]:
    """Yield one Token per lexeme in source, skipping WHITESPACE and COMMENT, then one EOF token."""
    # Step 1: start at position 0, on line 1, in column 1.
    pos, line, col = 0, 1, 1
    # Step 2: repeat while the position is still inside source.
    while pos < len(source):
        # Step 3: ask match_rule for the first rule that matches here.
        found = match_rule(COMPILED_SPEC, source, pos)
        # Step 4: if no rule matched, raise LexError naming the unexpected character.
        #         TODO (Part 3): pass the line and col as well.
        if found is None:
            ...  # TODO
        name, m = found
        text = m.group()
        # Step 5: unless the rule is WHITESPACE or COMMENT, yield a Token built from the
        #         rule name, the text, and the current line and col.
        if ...:  # TODO: the rule is not one of the two skipped names
            yield Token(name, text, line, col)
        # Step 6: move pos past the match, and update line and col with advance_position.
        ...  # TODO
    # Step 7: after the loop, yield the EOF token at the current line and col.
    yield Token("EOF", "", line, col)
```

Each pass consumes one match, skipped or not, so the loop ends once the matches cover `source`; EOF is always last:

| Step | How to think about it |
|---|---|
| Steps 3 and 4 | `match_rule` already answers "did any rule match?": a `None` means no, and Step 4 raises before the unpacking line can fail on `None`. |
| Step 5, skip | A membership test against the two skipped names decides whether to yield.  Skipped text still moves the position, line, and column forward, so Step 6 runs for every match. |
| Step 5, yield | The skeleton yields *before* it advances.  At that moment `line` and `col` still describe where this token starts. |
| Step 6, advance | The match object already knows where the next token begins (the `m.end()` you met in Before You Code), and `advance_position` from Step 1c.1 computes the new line and column from the matched text. |

> **Expected output** (after Step 2c, each line also ends with the decoded-value field):
>
> ```text
> Token(type='LET', value='let', line=1, col=1)
> Token(type='IDENT', value='x', line=1, col=5)
> Token(type='EQ', value='=', line=1, col=7)
> Token(type='INT', value='42', line=1, col=9)
> Token(type='SEMICOLON', value=';', line=1, col=11)
> Token(type='EOF', value='', line=1, col=12)
> ```

> **If it fails.**
> - The loop never ends: the position does not move.  Check that Step 6 runs for skipped tokens too, not only inside the branch that yields.
> - `LET` reports `col=4` instead of `col=1`: you advanced `col` before you yielded, so each token reports where the *next* one starts.  Yield first, then advance.
> - `x` on the second line of `"let\nx"` reports `col=5` instead of `col=1`: the newline branch kept adding to the old column.  Rerun the Step 1c.1 check; `advance_position` must compute `col` fresh after a newline.

### Step 1d: Lexing Theory Questions (in your readme)

Answer three written questions from the Tokens and Scanning session in `readme.md` under a `Lexing Theory` heading (no code; graded within Part 1's rubric row):

1.  **Maximal munch, precisely.**  Your spec tokenizes `<==` as `LE` then `EQ`.  State the two rules (longest match, then rule order) that force this outcome, and give one input where the two rules would *disagree* if you applied them in the other priority.
2.  **Why keywords aren't the lexer's problem twice.**  Explain the two mechanisms that keep `iffy` one `IDENT`: rule ordering with boundary-aware patterns, versus lexing as an identifier and then reclassifying against a keyword table.  Name one cost of each.
3.  **The division of labor.**  `let 42 = x;` lexes without a single error.  In one sentence per stage, state why the lexer *must* accept it and which later pipeline stage rejects it, and say what this tells you about what a token stream does and does not promise.

---

## Part 2: Lexer Class Implementation

> **Why this matters.** The parser assumes the three methods behave exactly as the table says.  At end of input, `peek` and `advance` return the EOF token repeatedly; they never raise `StopIteration` or return `None`.

| Method | Behavior |
|--------|----------|
| `peek() -> Token` | Return the next token *without consuming it*. Idempotent: calling it ten times in a row must return the same token. |
| `advance() -> Token` | Consume and return the next token. After calling advance, the next peek/advance returns the token after the one just returned. |
| `expect(token_type: str) -> Token` | If the next token matches `token_type`, consume and return it. Otherwise raise `LexError` with the expected type, found type, and position. |

```python
class Lexer:
    def __init__(self, source: str, config_path: str = None): ...
    def _fill(self) -> None: ...
    def peek(self) -> Token: ...
    def advance(self) -> Token: ...
    def expect(self, token_type: str) -> Token: ...
```

### Step 2a: Implement the Lexer Class

**Run:** `python3 scratch.py` after each method, then the full probe in Step 2a.5.

The class holds the generator from Step 1c and a one-token *buffer*: `peek` looks at it, `advance` hands it over and empties it, and an empty buffer is refilled from the generator.  Add the skeleton above to `lexer.py`, then write the methods one at a time in the order `__init__`, `_fill`, `peek`, `advance`, `expect`, testing each before the next.

#### Step 2a.1: `__init__` and `_fill`

**`__init__(source, config_path=None)`** stores `tokenize(source)` in `_tokens` (nothing is lexed yet) and sets `_buffer` to `None`.  Ignore `config_path` for now; Step 2d uses it.  **`_fill()`** asks the generator for one token only when the buffer is empty, which is what makes `peek` idempotent.  Implement both, then run this probe in `scratch.py` (it reaches into `_buffer` only to watch it work; the parser never will):

```python
from lexer import Lexer
lx = Lexer("let x")
print(lx._buffer)     # empty: nothing has been lexed yet
lx._fill()
print(lx._buffer)     # the first token
lx._fill()
print(lx._buffer)     # still the first token: a full buffer is left alone
```

> **Expected:** `None`, then the `LET` token twice (`IDENT` third means `_fill` asked the generator with a full buffer).

#### Step 2a.2: `peek`

Fill the buffer and return the token in it, leaving the buffer alone.  Implement `peek`, then run this probe:

```python
from lexer import Lexer
lx = Lexer("let x")
print(lx.peek())
print(lx.peek())      # same token again: peek is idempotent
```

> **Expected:** the `LET` token twice (`IDENT` second means `peek` consumes input).

#### Step 2a.3: `advance`

Fill the buffer, remember its token, empty the buffer *unless* that token is EOF, and return the remembered token.  Keep EOF in the buffer for good, so every later call returns EOF again instead of raising `StopIteration`.  Implement `advance`, then run this probe:

```python
from lexer import Lexer
lx = Lexer("x")
print(lx.advance())   # the only real token
print(lx.advance())   # EOF
print(lx.advance())   # EOF again, never StopIteration
```

#### Step 2a.4: `expect`

`expect(token_type)` peeks; on a type match it advances and returns that token, otherwise it raises `LexError` naming the expected type, the found type, and the found token's line and column.  Implement it, then run this probe (a mismatch consumes nothing):

```python
from lexer import Lexer, LexError
lx = Lexer("let x")
print(lx.expect("LET"))
try:
    lx.expect("INT")
except LexError as e:
    print("LexError:", e)
print(lx.peek())      # the mismatch consumed nothing
```

> **Expected output:**
>
> ```text
> Token(type='LET', value='let', line=1, col=1)
> LexError: expected INT, found IDENT at line 1, col 5
> Token(type='IDENT', value='x', line=1, col=5)
> ```

#### Step 2a.5: Integrate and run the full probe

Check that all five methods are in place, then run this probe in `scratch.py`:

```python
from lexer import Lexer
lx = Lexer("let x = 42;")
print(lx.peek())
print(lx.peek())      # same token again: peek is idempotent
print(lx.advance())   # same token a third time, now consumed
print(lx.expect("IDENT"))
for _ in range(4):
    print(lx.advance())   # EQ, INT, SEMICOLON, then EOF
print(lx.advance())       # EOF again, never StopIteration
```

> **Expected output:**
>
> ```text
> Token(type='LET', value='let', line=1, col=1)
> Token(type='LET', value='let', line=1, col=1)
> Token(type='LET', value='let', line=1, col=1)
> Token(type='IDENT', value='x', line=1, col=5)
> Token(type='EQ', value='=', line=1, col=7)
> Token(type='INT', value='42', line=1, col=9)
> Token(type='SEMICOLON', value=';', line=1, col=11)
> Token(type='EOF', value='', line=1, col=12)
> Token(type='EOF', value='', line=1, col=12)
> ```

> **If it fails.** Second line `IDENT`: `peek` is consuming input.  `StopIteration`: `advance` cleared the buffer after EOF.  `AttributeError` on `.type`: `peek` or `advance` returned the buffer before `_fill`.

### Step 2b: Verify Two Consumption Patterns

Both ways of reading must agree.  Build `lexer_a` and `lexer_b` over the same source in `scratch.py`, paste the two loops below under them, and run `python3 scratch.py`.

```python
from lexer import Lexer

source = "let total = x1 <= 42; # done\nprint total;"
lexer_a = Lexer(source)                    # two separate lexers: each has its own buffer
lexer_b = Lexer(source)

tokens_a = []                              # Pattern A: peek-driven
while lexer_a.peek().type != "EOF":
    tokens_a.append(lexer_a.advance())

tokens_b = []                              # Pattern B: advance-driven
tok = lexer_b.advance()
while tok.type != "EOF":
    tokens_b.append(tok)
    tok = lexer_b.advance()

assert tokens_a == tokens_b, "Consumption patterns disagree!"
```

Silent run means the assertion passed (`==` works field by field only because `@dataclass` wrote `__eq__`).

### Before Step 2c: Capture Groups

Step 2c matches a whole string literal as one token and then takes its body apart; both jobs use capture groups.  Review [Part III of the Regular Expressions activity](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-regex.md#21) before you start.

### Step 2c: String Literals with Escapes

Extend the STRING pattern to support four escape sequences: `\"`, `\\`, `\n` (newline, ASCII 10), and `\t` (tab, ASCII 9).

**Run:** the check after each of the first three pieces, then `python3 scratch.py`.

#### Step 2c.1: The decoded-value field

Add a fifth `Token` field for the decoded value (the Step 1b TODO), defaulting to `None` so every other token is still built with four arguments; only `STRING` tokens set it.  Re-run the Step 1c token printer: every token now ends with the new field set to `None`.

#### Step 2c.2: The `STRING` rule

> **Backslashes in a pattern, and what `r"..."` does.**  A backslash passes through two readers: Python reads the literal first, then the engine reads what Python built.  To match one real backslash, the engine must see two; in an ordinary string you would type four, but an `r` prefix turns off Python's step.  A raw string cannot end in a single backslash, and `print` shows real characters while `repr` doubles each backslash.
>
> ```python
> print(len("\\"), len(r"\\"))      # 1 2: Python halved the first; the raw string kept both
> print(r"\n" == "\\n")             # True: each is a backslash and then the letter n, not a newline
> ```

Replace the middle of your `STRING` rule with an escape-aware body (a backslash plus the next character counts as one unit, so `\"` does not end the string early), then check the rule on its own before you touch `tokenize`:
>
> ```python
> import re
> from lexer import TOKEN_SPEC
>
> STRING = re.compile(dict(TOKEN_SPEC)["STRING"])   # just your STRING rule
> for lexeme in [r'"no escapes"', r'"quote\"end"', r'"c:\\new"', r'""', r'"open', r'"a" "b"']:
>     print(f"{lexeme:14}", bool(STRING.fullmatch(lexeme)))
> ```

> **Expected output** (`"open` never closes; `"a" "b"` is two literals).
>
> ```text
> "no escapes"   True
> "quote\"end"   True
> "c:\\new"      True
> ""             True
> "open          False
> "a" "b"        False
> ```

> **If it fails.** `False` on `"quote\"end"`: the string ended at the escaped quote; the backslash branch is missing or comes after a branch that already accepts `\`.

#### Step 2c.3: The decoder

Write `decode(body: str) -> str`: one left-to-right pass replacing each of the four escapes with the character it stands for (so `c:\\new` becomes a backslash plus the letter `n`, never a newline; `""` decodes to `""`).  Check it on its own before `tokenize` calls it:
>
> ```python
> from lexer import decode
>
> for body in [r"no escapes", r"tab\there", r"line\nbreak", r"quote\"end", r"back\\slash", r"c:\\new", ""]:
>     print(f"{body:14} -> '{decode(body)}'")
> ```

> **Expected output:**
>
> ```text
> no escapes     -> 'no escapes'
> tab\there      -> 'tab	here'
> line\nbreak    -> 'line
> break'
> quote\"end     -> 'quote"end'
> back\\slash    -> 'back\slash'
> c:\\new        -> 'c:\new'
>                -> ''
> ```

> **If it fails.** `c:\\new` breaks across two lines: the decoder used two passes instead of one.  `KeyError`: the table is missing an escape, or the lookup used the backslash and the letter instead of the letter alone.

#### Step 2c.4: Integrate the string pieces into `tokenize`

When `tokenize` matches a `STRING`, it sets the new field to `decode` of the body and leaves `value` as the raw lexeme.  Raise `LexError` on an unterminated string at the *opening* quote's position with a message that says so; check with `list(tokenize('let s = "open;'))`.  Then run this self-test in `scratch.py`, with `DECODED_FIELD` set to your field name; every line prints `ok` once the rule and the decoder are right:

```python
from lexer import tokenize

DECODED_FIELD = "decoded"   # TODO: the name you gave the decoded-value field in Step 2c

STRING_CASES = [
    (r'"no escapes"',    "no escapes"),
    (r'"tab\there"',     "tab\there"),     # a real tab
    (r'"line\nbreak"',   "line\nbreak"),   # a real newline
    (r'"quote\"end"',    'quote"end'),     # the \" did not end the string
    (r'"back\\slash"',   "back\\slash"),   # one real backslash
    (r'"c:\\new"',       "c:\\new"),       # a backslash, then the letter n: NOT a newline
    (r'""',              ""),              # the empty string
]

for lexeme, expected in STRING_CASES:
    tok = next(tokenize(lexeme + " after"))
    got = getattr(tok, DECODED_FIELD, None)
    good = tok.type == "STRING" and tok.value == lexeme and got == expected
    print("ok      " if good else "MISMATCH", f"{lexeme:16} -> {tok.type} raw={tok.value!r} decoded={got!r}")
```

> **If it fails.** `MISMATCH` on an escaped quote: the string ended there; rerun the Step 2c.2 check.  `"c:\\new"` with a real newline: the decoder used two passes.  `KeyError`: the table is missing an escape.  `TypeError` on an `INT`: the new field has no default.  `decoded=None` everywhere: `DECODED_FIELD` mismatches your field name, or the `STRING` branch never sets it.

### Step 2d: JSON Configuration

**Run:** the check after each piece, then `python3 scratch.py`.

Move `TOKEN_SPEC` to a JSON file with this structure (five pieces: the file, the loader, the `tokenize` parameter, the `Lexer` parameter, then the second dialect):

```json
{
  "comment_char": "#",
  "tokens": [
    ["COMMENT",    "#[^\n]*"],
    ["WHITESPACE", "[ \t\n]+"],
    ["STRING",     "\"(?:[^\"\\\\]|\\\\.)*\""],
    ...
  ]
}
```

#### Step 2d.1: Write `token_spec.json`

Create `token_spec.json` and copy every rule from your `TOKEN_SPEC` into it, in the same order.  JSON has no raw strings, so double every regex backslash (`\.` becomes `"\\."`; the `STRING` line above shows the doubled form).  Check that the file parses and holds every rule:

```bash
python3 -c "import json; spec = json.load(open('token_spec.json'))['tokens']; print(len(spec), spec[0][0])"
```

> **Expected:** `37 COMMENT` (the count must match your `TOKEN_SPEC`).

#### Step 2d.2: Write the loader (`load_spec`)

Write `load_spec(path: str) -> list`: one `(name, compiled pattern)` pair per entry in `"tokens"`, in file order; on a pattern that does not compile, raise a `LexError` naming the rule or pattern, never a bare `re.error`.  Check it on the good file:

```bash
python3 -c "from lexer import load_spec; s = load_spec('token_spec.json'); print(len(s), s[0][0], type(s[0][1]).__name__)"
```

> **Expected:** `37 COMMENT Pattern`.  Then, in a copy of the file, change a pattern to `"("` and confirm `load_spec` raises a `LexError` naming that pattern.

#### Step 2d.3: Give `tokenize` a `spec` parameter

Give `tokenize` a second parameter, `spec`, defaulting to `COMPILED_SPEC`, and try the rules in `spec` instead of the global (every call you already wrote still works unchanged).  Check that the JSON-loaded rules tokenize exactly as the built-in ones do:

```bash
python3 -c "from lexer import tokenize, load_spec; src = 'let total = x1 <= 42; # done\nprint total;'; print(list(tokenize(src, load_spec('token_spec.json'))) == list(tokenize(src)))"
```

> **Expected:** `True` (`False` means the JSON file and `TOKEN_SPEC` disagree, usually in rule order or a doubled backslash).

#### Step 2d.4: Give `Lexer` its `config_path`

In `Lexer.__init__`, when `config_path` is given, lex with the rules from `load_spec(config_path)`; without it, use `COMPILED_SPEC`.  Check it: `python3 -c "from lexer import Lexer; print(Lexer('let x = 1;', 'token_spec.json').advance())"` prints the `LET` token at line 1, col 1.

#### Step 2d.5: Integrate: the alternate dialect

Create `token_spec_alt.json`: the same rules with `//` as the comment marker and `:=` as the assignment operator.  In `scratch.py`, build `Lexer(program, "token_spec_alt.json")` on a short program in that dialect and print its tokens.

Line order is still the priority: list the `EQ` rule (now `:=`) *above* `COLON`, or `:=` lexes as `COLON` plus an `=` that no rule matches.  For example:

```python
from lexer import Lexer

lx = Lexer("let n := 10; // start\nprint n;", "token_spec_alt.json")
tok = lx.advance()
while True:
    print(tok.type, repr(tok.value), tok.line, tok.col)
    if tok.type == "EOF":
        break
    tok = lx.advance()
```

> **Expected output:**
>
> ```text
> LET 'let' 1 1
> IDENT 'n' 1 5
> EQ ':=' 1 7
> INT '10' 1 10
> SEMICOLON ';' 1 12
> PRINT 'print' 2 1
> IDENT 'n' 2 7
> SEMICOLON ';' 2 8
> EOF '' 2 9
> ```
>
> Then change a pattern to `"("` and confirm the constructor raises a `LexError` naming that pattern, not a bare `re.error`.

> **If it fails.** `COLON` then `LexError` at `=`: `EQ` sits below `COLON`; move it up.  `//` as two `SLASH` tokens: the `COMMENT` rule still reads `#[^\n]*`, or it sits below `SLASH`.

---

## Part 3: Error Handling, Positions, and Test Suite

### Step 3a: Precise Error Positions

**Run:** `python3 scratch.py` on the three-line program below.

Exceptions carry data the way `Token` does: store the facts as attributes for tests to assert on, and let people read the message.

Give `LexError` the constructor `__init__(self, message: str, line: int = 0, col: int = 0, text: str = "")`, storing `line`, `col`, and `text` (1-indexed; the defaults let the position-less Step 2d error use the same class).  `str(e)` must read `LexError at line L, col C: message`.  Fill in the `TODO (Part 3)` in `tokenize` so the "no rule matched" branch passes the current line, column, and offending character.  Then tokenize a three-line program with `@` on line 3 in `scratch.py` and confirm the message names line 3 and the right column.

```python
from lexer import tokenize, LexError

program = "let a = 1;\nlet b = 2;\nlet c @ 3;"
try:
    list(tokenize(program))
except LexError as e:
    print(e)
    print(e.line, e.col, repr(e.text))
```

> **Expected:**
>
> ```text
> LexError at line 3, col 7: unexpected character '@'
> 3 7 '@'
> ```

> **If it fails.** `line 1` on the third line: the Step 1c newline counting must run for skipped tokens too.  `AttributeError` on `.line`: the constructor never stored the line.

### Step 3b: Two Error Modes

With `error_mode="fail_fast"` (the default), raise `LexError` on the first unrecognized character.  With `error_mode="collect_all"`, skip each bad character, record its error, then raise one `LexErrorList` holding all the errors.

**Run:** the check after the first two pieces, then `python3 scratch.py`.

#### Step 3b.1: The `LexErrorList` exception

Define `LexErrorList(errors: list)`: an exception keeping the list in an `errors` attribute, with a short summary message such as `2 lexical errors`.  Check it: `python3 -c "from lexer import LexError, LexErrorList as L; el = L([LexError('a', 1, 2, '@')]); print(len(el.errors), el.errors[0].col)"` prints `1 2`.

#### Step 3b.2: Plumb `error_mode` through

Add an `error_mode` keyword argument, defaulting to `"fail_fast"`, to both `tokenize` and `Lexer.__init__` (`Lexer` passes its value through).  In `fail_fast` mode nothing changes: rerun your Step 3a probe; it must print exactly what it printed before.

#### Step 3b.3: Integrate: the `collect_all` branch

In `collect_all` mode, each unrecognized character produces one `LexError` with its own line and column, and is then skipped; lexing resumes at the very next character.  Every good token still comes out, in order.  Raise the `LexErrorList` where EOF would have been yielded, and only if at least one error was recorded.  Try it with this probe in `scratch.py`:

```python
from lexer import Lexer, LexErrorList

lx = Lexer("let @ = $;", error_mode="collect_all")
try:
    while lx.peek().type != "EOF":
        print(lx.advance().type)
except LexErrorList as el:
    print(len(el.errors), "errors")
    for e in el.errors:
        print(" ", e)
```

> **Expected output:**
>
> ```text
> LET
> EQ
> SEMICOLON
> 2 errors
>   LexError at line 1, col 5: unexpected character '@'
>   LexError at line 1, col 9: unexpected character '$'
> ```

> **If it fails.** The run hangs: the branch appended the error but never moved `pos` past the bad character.  Only one error: the branch still raised instead of appending; check that `error_mode` reaches `tokenize`.  Second error at col 8: `col` was not advanced with `pos` when you skipped the `@`.

### Step 3c: Test Suite

Build `test_lexer.py` from the test cases below.  Each test asserts the token types in order and, for selected tokens, the value, line, and col; write one test class at a time, run after each, and name each method after its case (`test_munch_iffy`).

#### Step 3c.1: The frame and `TestTokenTypes`

Create `test_lexer.py` from the frame below (the `types` helper and one example test are given; every other test is yours).  Run it once on the frame alone (one test, `test_int`, ending in `OK`), then fill in `TestTokenTypes` and run again.

```python
import unittest
from lexer import Lexer, LexError, LexErrorList

def types(source: str, **kwargs) -> list:   # token types for source, excluding EOF
    lx = Lexer(source, **kwargs)
    out = []
    while lx.peek().type != "EOF":
        out.append(lx.advance().type)
    return out

class TestTokenTypes(unittest.TestCase):
    def test_int(self):
        self.assertEqual(types("42"), ["INT"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
```

- **Token type coverage (one test per type in Step 1a's `TOKEN_SPEC`):** the literals INT, FLOAT, STRING (with escape), and IDENT; every keyword; and every operator and punctuation token.  For COMMENT and WHITESPACE, assert that they produce no token (`x # note` lexes to just IDENT; the newline in `x\ny` advances `line` on the second IDENT).

#### Step 3c.2: `TestMaximalMunch`

- **Maximal-munch cases (one method each; run after adding):** `iffy` -> single IDENT, not IF + IDENT; `whiles` -> single IDENT; `<=` -> LE, not LT + EQ; `==` -> EQEQ, not EQ + EQ; `!=` -> NEQ, not two tokens.

#### Step 3c.3: `TestStringEscapes`

- **String escape cases (one method each; run after adding):** `"no escapes"` -> value equals `no escapes`; `"tab\there"` -> value contains a real tab; `"line\nbreak"` -> value contains a real newline; `"quote\"end"` -> value contains a double-quote.

Write the `r` before a test's source string whenever it contains a backslash; without it, Python turns `"\t"` into a real tab before your lexer ever sees the backslash.  If a `TestStringEscapes` test fails on `"tab\there"`, you compared against the raw lexeme instead of the decoded value.

#### Step 3c.4: `TestErrors`

- **Deliberate error programs, one method each (five required; run after adding):**
  1. A program with `@`: expect `LexError at line 1, col ...`
  2. An unterminated string `"hello`: expect `LexError` at the opening quote
  3. A program with `$` in the middle: check position is mid-program, not line 1
  4. A collect-all run with two errors: verify both are reported
  5. A program with a valid token immediately after an error: verify recovery in collect-all mode

Assert on the exception's `line` and `col` attributes, not its message; `unittest`'s `assertRaises` documentation shows how to get the raised exception back.

#### Step 3c.5: Integrate: run the whole suite and save it

Check that `test_lexer.py` holds all four test classes.  Run `python3 test_lexer.py`; when everything passes, save the output with `python3 test_lexer.py > test_output.txt 2>&1` (`unittest` writes to standard error, so redirect both streams).

> **Expected:** one line per test ending in `ok`, then a summary.  The number of tests is yours; the last word must be `OK`.

```text
----------------------------------------------------------------------
Ran 47 tests in 0.012s

OK
```

> **If it fails.**
> - A test in `TestStringEscapes` fails on `"tab\there"`: you compared against the raw lexeme (which still has a backslash and a `t`) instead of the decoded value.
> - The suite passes when run, but `test_output.txt` is empty: you forgot `2>&1`.

---

## The Generator-Toolchain Direction (Flex or PLY)

### What you build

In this direction, you build the same component with a lexer generator instead of a hand-rolled `re` loop.  Part 0 and Getting Started apply as written, with your rule file in place of `TOKEN_SPEC`; Part 1 becomes a rule specification, Part 2 a wrapper around the generated scanner, and Part 3 applies unchanged.  You still submit a `test_lexer.py`, a `test_output.txt`, and a readme; the readme also records your toolchain versions and explains the keyword-table idiom.

### Part 1 equivalent: the rule specification

Write a Flex `.l` file (or a PLY `tokens`/`t_*` module) covering every token in Step 1a's `TOKEN_SPEC`.  Generators resolve ties by rule order (Flex) or by definition order and pattern length (PLY), so keywords trailing `IDENT` or `<` preceding `<=` break here too.  Your specification must handle:

- **Numeric literals**: integers and floats (`[0-9]+\.[0-9]*` and `[0-9]*\.[0-9]+`), with FLOAT tried before INT.
- **String literals** in double quotes with `\"`, `\\`, `\n`, `\t` escape sequences, decoded at scan time (in Flex, store the decoded string via `strdup`; in PLY, set `t.value` to the decoded text while keeping the raw lexeme available).
- **Identifiers vs. keywords**: match `[a-zA-Z_][a-zA-Z0-9_]*` and check a keyword table, returning the keyword's own token type.  This is the generator idiom for "keywords before IDENT"; your readme must explain why the two approaches are equivalent.
- **Multi-character operators**: `<=`, `>=`, `==`, `!=` as single tokens, listed so they win over their single-character prefixes.
- **Comments and whitespace**: `#` to end of line, skipped; whitespace skipped with newlines counted (`%option yylineno` in Flex; track `t.lexer.lineno` in PLY).

The pass criteria are the same maximal-munch cases from Step 1a.

### Part 2 equivalent: the component wrapper

Wrap the generated scanner's next-token function (`yylex()` in Flex, `lexer.token()` in PLY) in a `Lexer` class (PLY) or a small driver module (Flex) exposing `peek`, `advance`, and `expect` with exactly the contract behaviors above; the one-token buffer from the Part 2 skeleton is the same idea, only the source of the next token changes.  Show the same two consumption patterns from Step 2b agreeing.

In place of Step 2d's JSON configuration, provide a second rule specification implementing the alternate dialect (`//` comments, `:=` assignment), and show the same wrapper driving both.

### Part 3 applies unchanged

This direction requires precise line and column positions on every error, the fail-fast and collect-all modes, and the full test suite of Step 3c, exactly as written.  (In Flex, collect-all means your error rule records the offense and continues scanning rather than exiting.)

### Walkthrough: A Small Flex Scanner

This walkthrough scans a small language with one keyword, so you can see how a `.l` file works before you write yours; it is practice, not a deliverable.  A `.l` file has three sections, separated by `%%` lines: definitions, rules, and your own C code.  Save this as `small.l` (check the tools first with `flex --version` and `gcc --version`):

```lex
%option noyywrap yylineno
%{
#include <stdio.h>
#include <string.h>
enum { LET = 1, IDENT, INT, LE, LT, EQ, SEMICOLON };
%}

DIGIT   [0-9]
ALPHA   [a-zA-Z_]

%%
#[^\n]*                     { /* comment: no return, so the scanner keeps going */ }
[ \t\n]+                    { /* whitespace: yylineno already counts the newlines */ }
{DIGIT}+                    { return INT; }
{ALPHA}({ALPHA}|{DIGIT})*   { return strcmp(yytext, "let") == 0 ? LET : IDENT; }
"<"                         { return LT; }
"<="                        { return LE; }
"="                         { return EQ; }
";"                         { return SEMICOLON; }
.                           { printf("line %d: unexpected character '%s'\n", yylineno, yytext); }
%%

int main(void) {
    const char *names[] = {"", "LET", "IDENT", "INT", "LE", "LT", "EQ", "SEMICOLON"};
    int t;
    while ((t = yylex()) != 0) {
        printf("%-9s %-6s line %d\n", names[t], yytext, yylineno);
    }
    return 0;
}
```

Each rule is a pattern plus a C action: returning gives a token, not returning skips the text.  `yylex()` returns the next token's number (0 at end of input) with the lexeme in `yytext`; the last `.` rule catches anything unmatched.  Flex takes the longest match, so `<=` wins even though `"<"` comes first; on ties the earlier rule wins.  That is why one rule matches every word and the action checks the keyword.  Build it and run it:

```bash
flex small.l
gcc lex.yy.c -o small
printf 'let x1 <= 42; # note\nletter = 7 < 8;\n@' | ./small
```

> **Expected:**
>
> ```text
> LET       let    line 1
> IDENT     x1     line 1
> LE        <=     line 1
> INT       42     line 1
> SEMICOLON ;      line 1
> IDENT     letter line 2
> EQ        =      line 2
> INT       7      line 2
> LT        <      line 2
> INT       8      line 2
> SEMICOLON ;      line 2
> line 3: unexpected character '@'
> ```
>
> `letter` is an `IDENT`, because the keyword check compares the whole word.

Extend this for your scanner: add your remaining token types, rules, and the Part 2 wrapper in place of `main`.  For PLY, the [PLY tutorial]({{ site.baseurl }}/Tutorials/PLYLexerAndParser) walks through the same steps in Python.

### Where the toolchain goes next

Flex pairs with Bison (or PLY's `yacc` module); that half is out of scope here.  The Team Language Project's Interpreter route shows the two working together.

---

## Deliverables

Submit a ZIP with the files below; list your Python version (`python --version`) in the readme.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `lexer.py` | The Lexer module, importable with no side effects | Token Specification; Lexer Implementation |
| `token_spec.json` | The default token specification, in priority order | Token Specification |
| `token_spec_alt.json` | The alternate dialect specification (`//` comments, `:=` assignment) | Token Specification; Lexer Implementation |
| `test_lexer.py` | The test suite with documented test cases | Error Handling, Positions, and Test Suite |
| `test_output.txt` | The output of running `python test_lexer.py` (all tests passing) | Error Handling, Positions, and Test Suite |
| `readme.md` | Approximately one page documenting the Lexer interface for the parser author (future you), including the TOKEN_SPEC ordering rationale, the two error modes, and the Step 1d answers | Token Specification; Lexer Implementation |
| Part 0 answers (in `readme.md` under a `Part 0` heading) | Your hand-tokenization, the `12foo` and `==` positions, and the three patterns with the overlapping pair | Part 0: Tokens and Scanning |

**Generator-toolchain direction:** the structure is identical with the vehicle swapped.  Submit the `.l` file (plus a `Makefile` that builds the scanner from scratch) or the PLY lexer module; the default and alternate-dialect rule specifications; the wrapper exposing `peek`/`advance`/`expect`; the same test suite and `test_output.txt`; and a readme that also records your toolchain versions and explains the keyword-table idiom.

---

## Self-Check Before You Submit

- [ ] Every token type is in my spec, keywords before `IDENT`, longer operators before their prefixes.
- [ ] All seven maximal-munch cases from Step 1a pass, including `notable` and `->`.
- [ ] `import lexer` in a fresh Python session prints and runs nothing.
- [ ] Ten `peek()` calls return the same token; `advance()` at end of input returns EOF every time.
- [ ] `expect()` on a mismatch raises a `LexError` naming the expected type, the found type, and the position.
- [ ] Every `LexError` carries a 1-indexed line and column and the offending text; an unterminated string points at its opening quote.
- [ ] `collect_all` reports every error from one pass, and tokens after an error still come out.
- [ ] `test_output.txt` ends in `OK`; the readme lists my Python version, the ordering rationale, the error modes, and the Step 1d answers.

---

## Reflection Prompts

- Which scanning rule (maximal munch or priority) caused you a real bug, and how did your tests catch it?
- The `expect` method was designed for the parser's benefit.  Explain why the parser needs `expect` rather than just calling `advance` and checking the type afterward.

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
In this assignment you turn the class tokenizer into a **component**: a module that other code imports and uses without changing it.  You leave with a `Lexer` class behind a three-method contract (`peek`, `advance`, and `expect`), a token specification you can swap out with a JSON file, and a test suite that proves both.  This assignment stands alone: the later assignments give you the lexer they need.  Test after each step before you move on.

---

## Part 0: Before You Start (Tokens and Scanning)

Do this part first, on paper, before you write any lexer code.  A scanner (the program that splits source text into tokens) is easy to write for input that behaves and interesting to write for input that does not.  The awkward cases below are the ones this assignment turns on, so form an opinion about them before you implement anything.  It takes about twenty minutes.

> **Do this.**
> 1. Hand-tokenize the line `x = 12 + foo(3)` into a token stream.  Give each token a type and a value.
> 2. Predict what your scanner should do with `12foo`, and with `= =` versus `==`.
> 3. Write the regular expressions your lexer would use for three token classes.
> 4. Identify one pair of those patterns that overlap.  Which rule wins, and why does order matter?

> **Bring to class.** Your answer for `12foo`: one token, two tokens, or an error.  Bring it even if you are not confident.  Disagreement about these cases is the point, and Part 1's ordered `TOKEN_SPEC` is where your answer becomes a design decision you have to live with.

---

## Choose Your Direction

This is one assignment with one deliverable and one rubric.  You build it in one of two directions.

| Direction | What you build | What you need | Pick this if |
|-----------|----------------|---------------|--------------|
| **Hand-rolled Python** (the core direction) | The `Lexer` yourself, in Python, on top of the `re` module, following Parts 1-3 step by step | Python 3.10 or newer and the standard library | You want step-by-step guidance through Parts 1-3: worked code at the start, then algorithms, then specifications you implement on your own.  Most students take this direction. |
| **Generator toolchain** (Flex or PLY) | The same component from a generator specification: a Flex `.l` file (for C) or a PLY `tokens`/`t_*` module (for Python), wrapped behind the same `peek`/`advance`/`expect` contract | Flex with a C compiler and `make`, or the PLY package for Python | You want hands-on time with the tools that produce the scanners inside major compilers, and you are comfortable mapping Parts 1-3 onto a generator yourself. |

The generator direction replaces the *vehicle* of Parts 1 and 2 (the `TOKEN_SPEC` list, the `tokenize` generator, and the hand-written class internals) with a generator specification.  The interface contract, Part 3's error, position, and test requirements, the deliverables, and the rubric apply the same way in both directions.  See **[The Generator-Toolchain Direction](#the-generator-toolchain-direction-flex-or-ply)** below for the full mapping.

---

## Getting Started

You need:

- Python 3.10 or newer, with only the standard library (`re`, `json`, and `dataclasses`).  There is nothing to install.  Record the version in your readme.
- Your class tokenizer.  This assignment grows it into a component, and the patterns you tested in the Regex assignment's `patterns.py` are a good source for its rules.
- A terminal and an editor.  If either is new to you, work through the [dev environment page]({{ site.baseurl }}/Tutorials/DevEnvironment) and the [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) first.

Confirm your Python version from the terminal.  On some machines the command is `python` rather than `python3`; use whichever one reports 3.10 or newer.

```bash
python3 --version
```

```text
Python 3.11.4
```

Make one folder for the assignment (`mkdir cs374-lexer`, then `cd cs374-lexer`) and create the five deliverable files in it up front so each part has a home: `lexer.py` (the Lexer module), `token_spec.json` and `token_spec_alt.json` (the two specifications from Step 2d), `test_lexer.py` (the test suite), and `readme.md` (interface notes and the Step 1d answers).  Run every command in this assignment from inside that folder.

This table shows which file each step works in, so you always know where new code goes.  The three scratch files are for trying things out, and you do not submit them.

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

> **Time budget.** Part 0 takes about twenty minutes on paper.  The first thirty minutes at the keyboard get you a six-rule lexer printing tokens.  Plan the rest across the checkpoints in the pacing table below and budget roughly ten to twelve hours in total; Part 3's test suite takes longer than it looks.

### Your First 30 Minutes

> **Do this.**
> 1. In `lexer.py`, define the `Token` dataclass from Step 1b and a `TOKEN_SPEC` with just six rules: `WHITESPACE`, `LET`, `IDENT`, `EQ`, `INT`, `SEMICOLON`.
> 2. Write the two helpers and the `tokenize` generator from Step 1c (Steps 1c.1 to 1c.3) under it.
> 3. Create `scratch.py` in the same folder with two lines: `from lexer import tokenize`, then a loop that prints each token of `tokenize("let x = 42;")`.  Keeping the demo out of `lexer.py` is what "no side effects at import time" means.
> 4. Run `python3 scratch.py` from the `cs374-lexer` folder.  You should see six lines, one per token, matching the listing in Step 1c, with line and column numbers.  The "Before You Code" section below explains every Python feature these two steps use.
> 5. Change the source to `"lets x = 42;"` and run again: `lets` must come out as a single `IDENT`.

> **If it fails.**
> - `lets` comes out as `LET` followed by `IDENT("s")`: your keyword pattern is missing its boundary check.  Add a negative lookahead such as `(?!\w)` after the keyword.  Learn that now with six rules, not later with thirty-seven.
> - `ModuleNotFoundError: No module named 'lexer'`: you ran the command from a different folder.  `cd` into `cs374-lexer` and run it again.

### Suggested Pacing

See the course schedule for the assigned and due dates.  Your starting point is the class tokenizer, together with the tested patterns from the **Regular Expressions** assignment.  Bring both with you and Part 1 becomes an extension rather than a blank page.  The Finite Automata Simulators lab falls inside this window and builds the state-machine reasoning Part 1 asks for.

| Checkpoint | You should have |
|------------|----------------|
| On assignment | `Token` dataclass and a six-rule `tokenize` generator working (grown from the class tokenizer) |
| Checkpoint 1 | Parts 1-2a: full `TOKEN_SPEC` passing all maximal-munch cases, and the core `Lexer` class with `peek`/`advance`/`expect` working |
| Automata lab due | Parts 2b-2c: string escapes and JSON configuration (both dialects) |
| Due date | Part 3 error modes with precise positions and the full test suite complete; readme written; ZIP assembled and submitted |

---

## Part 1: Token Specification

> **Why this matters.** The lexer you want follows *maximal munch*: at each position, it takes the longest token it can.  The `tokenize` loop in Step 1c does not search for the longest match, though: it tries the rules in order and takes the *first* one that matches.  So rule order is how this lexer gets maximal munch, and order the rules wrong and you get bugs: if `IDENT` appears before `IF`, then `if` lexes as an identifier named `"if"`; if `LT` (`<`) appears before `LE` (`<=`), then `<=` lexes as `LT` followed by `EQ`.  Keywords go before identifiers, and longer operators before their prefixes.  (A generator such as Flex works the other way around: it takes the longest match across all rules and uses rule order only to break ties.  Step 1d's first question asks you to reason about both rules.)

### Before You Code: How a Lexer Lives in Python

Part 1 uses a list of `(name, pattern)` tuples, `re.compile` with `.match(source, pos)`, a generator, and a dataclass.  [A Lexer's Tools]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#a-lexers-tools) shows each one and its job, with a short script, `explore_lexer.py`, to run before you start.  `.match(source, pos)` succeeds only at `pos`, and that's why a lexer uses it and not `.search`.  If you have not used dictionaries, classes, exceptions, or `unittest`, the rest of [Python for Language Work]({{ site.baseurl }}/Tutorials/PythonForLanguageWork) covers them.

### Step 1a: Define the TOKEN_SPEC

**You write:** `lexer.py` - the full `TOKEN_SPEC` list.
**You run:** `python3 scratch.py` on each of the seven maximal-munch cases below, once Step 1c's `tokenize` works.

Each rule is a `(token_name, regex_pattern)` pair, and each pattern is a raw string (`r"..."`), so that backslashes reach the regex engine.  The tokenizer takes the first rule that matches, so two ordering rules follow from maximal munch.  A keyword goes before `IDENT`, or `if` becomes an identifier.  A longer operator goes before the operator it starts with, or `<=` becomes `<` and `=`.

Two of these rules describe a token by what it cannot contain.  `COMMENT` runs until a newline, and `STRING` runs until the closing quote.  Both use a negated class such as `[^\n]`, which [Excluding Characters and Substrings](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-regex.md#20) in the Regular Expressions activity explains.

Replace your six-rule `TOKEN_SPEC` with this list, and replace each `TODO` with its rules.  The comments give each token's lexemes and what its pattern needs, and a few rules are done for you as worked examples.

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

When you finish, the list has thirty-seven rules.

**Maximal-munch test cases you must pass:** `iffy` -> `IDENT("iffy")` (not `IF` + `IDENT("fy")`); `<=` -> `LE` (not `LT` + `EQ`); `==` -> `EQEQ` (not two `EQ`s); `whiles` -> `IDENT("whiles")`; `notable` -> `IDENT("notable")` (not `NOT` + `IDENT("able")`); `->` -> `ARROW` (not `MINUS` + `GT`); `!=` -> `NEQ` (not `BANG` + `EQ`).  Once Step 1c's `tokenize` works, run each of the seven through `scratch.py`.  If any one of them splits, the fix is the order of two rules in `TOKEN_SPEC`, never the loop.

### Step 1b: Token Dataclass

**You write:** `lexer.py` - the `Token` dataclass, at the top of the file.
**You run:** nothing yet; Step 1c prints your first tokens.

A `Token` is one labeled piece of source text together with where it came from.  Define it at the top of `lexer.py` as a dataclass (or namedtuple) with four fields: `type` (string), `value` (string, the raw lexeme), `line` (int), and `col` (int).  The EOF (end-of-file) token has type `"EOF"`, value `""`, and the line and column just past the last character consumed (where the next character would have been), so `"let x = 42;"` ends with EOF at col 12.  Step 2c adds one more field for the decoded value of a string literal.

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

**You write:** `lexer.py` - `LexError`, `COMPILED_SPEC`, two helpers (`advance_position` and `match_rule`), and the `tokenize` generator, below `TOKEN_SPEC`.
**You run:** a one-line check after each helper, then `python3 scratch.py`, with `scratch.py` printing every token of `tokenize("let x = 42;")`.

The `tokenize(source: str) -> Iterator[Token]` generator does three jobs at each position: it finds the first `TOKEN_SPEC` rule that matches, it decides whether to yield a token (WHITESPACE and COMMENT are skipped), and it moves the position, line, and column past the match.  Skipping, yielding, and the line and column bookkeeping are the whole job.  You build it in three pieces.  The two jobs that need the most thought, the line and column bookkeeping and the rule search, each become a small helper that you write and test on its own.  Then Step 1c.3 integrates them into the generator.  Verify the generator against the provided test programs before you wrap it in a class.

If `yield` is new to you, start with [Generators and `yield`]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#generators-and-yield), which shows how a generator pauses and resumes, and with the deck's [What `yield` Does]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-tokensscanning.md#13) slide, which traces one token at a time.

#### Step 1c.1: Track the line and column (`advance_position`)

**You write:** `lexer.py` - `advance_position`, below `TOKEN_SPEC`.
**You run:** the one-line check below.

> **Do this.**
> 1. Add the function below to `lexer.py` and write its body from its `# Step` comments.  It takes the text of one match and the line and column where that text starts, and it returns the line and column just past it, which is where the next token starts.
> 2. Run the check.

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

*The column rule, worked once.*  Suppose `text` is the whitespace `"\n  "`: a newline, then two spaces, three characters in all.  `text.rfind("\n")` is 0.  Two characters follow it, so the next token sits in column 3 of the new line, after the two spaces in columns 1 and 2.

```bash
python3 -c "from lexer import advance_position as a; print(a('let', 1, 1), a('\n  ', 1, 4), a('x\ny\n', 2, 3))"
```

> **You should see.**
>
> ```text
> (1, 4) (2, 3) (4, 1)
> ```
>
> The first call has no newline, so only the column moves.  The second is the worked example above.  The third ends in a newline, so nothing follows the last newline and the column is 1.

> **If it fails.** `(2, 6)` in the middle: after a newline you kept adding to the old column.  After a newline, compute `col` fresh with the column rule above.

#### Step 1c.2: Find the first rule that matches (`match_rule`)

**You write:** `lexer.py` - `LexError`, `COMPILED_SPEC`, and `match_rule`, below `advance_position`.
**You run:** the one-line check below.

> **Do this.**
> 1. Add the three pieces below.  Each pattern is compiled once, up front, into `COMPILED_SPEC`, because a compiled pattern's `.match(source, pos)` starts matching at `pos` without copying the string.
> 2. Write the body of `match_rule` from its `# Step` comments.  It tries the rules in order and stops at the *first* one that matches, which is how rule order becomes priority.
> 3. Run the check.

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

> **You should see.**
>
> ```text
> LET 'let' 3
> WHITESPACE
> None
> ```
>
> The match object already knows where the next token begins: `m.end()` is 3, the space after `let`.  Position 3 is that space, so `WHITESPACE` wins there.  No rule matches `@`, so the helper returns `None`, and Step 1c.3 turns that `None` into a `LexError`.

#### Step 1c.3: Integrate the pieces into `tokenize`

**You write:** `lexer.py` - the `tokenize` generator, below `match_rule`.
**You run:** `python3 scratch.py`, with `scratch.py` printing every token of `tokenize("let x = 42;")`.

> **Do this.**
> 1. Below `match_rule` in `lexer.py`, add the `tokenize(source: str) -> Iterator[Token]` generator from the skeleton below.  At the current position it asks `match_rule` for the first `TOKEN_SPEC` rule that matches, skips WHITESPACE and COMMENT tokens, and advances the position by the match length with `advance_position`.
> 2. Fill in the three `TODO`s: Step 4, the skip test in Step 5, and Step 6.  Each one is a line or two, because the two helpers do the hard parts.
> 3. Verify it against the provided test programs before you wrap it in a class.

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

The skeleton gives you the loop and both `yield` lines.  `pos` is the index in `source` where the next token starts, and each pass through the loop consumes one match, skipped or not, so the loop ends once the matches have covered all of `source`.  The `yield` inside the loop hands one token to whoever asked for it and pauses right there.  The next request resumes on the line after it, at Step 6.  The `yield` after the loop runs once, when the loop finishes, so EOF is always the last token.  [Generators and `yield`]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#generators-and-yield) walks through this pause and resume on a smaller scanner.

The table covers the steps that need the most thought:

| Step | How to think about it |
|---|---|
| Steps 3 and 4 | `match_rule` already answers "did any rule match?": a `None` means no, and Step 4 raises before the unpacking line can fail on `None`. |
| Step 5, skip | A membership test against the two skipped names decides whether to yield.  Skipped text still moves the position, line, and column forward, so Step 6 runs for every match. |
| Step 5, yield | The skeleton yields *before* it advances.  At that moment `line` and `col` still describe where this token starts. |
| Step 6, advance | The match object already knows where the next token begins (the `m.end()` you met in Before You Code), and `advance_position` from Step 1c.1 computes the new line and column from the matched text. |

> **You should see.** For the source `"let x = 42;"`, one token per line.  `@dataclass` writes the `Token(type=..., ...)` format for you:
>
> ```text
> Token(type='LET', value='let', line=1, col=1)
> Token(type='IDENT', value='x', line=1, col=5)
> Token(type='EQ', value='=', line=1, col=7)
> Token(type='INT', value='42', line=1, col=9)
> Token(type='SEMICOLON', value=';', line=1, col=11)
> Token(type='EOF', value='', line=1, col=12)
> ```
>
> After Step 2c adds the decoded-value field, each line also ends with that field, for example `decoded=None)`.

> **If it fails.**
> - The loop never ends: the position does not move.  Check that Step 6 runs for skipped tokens too, not only inside the branch that yields.
> - `LET` reports `col=4` instead of `col=1`: you advanced `col` before you yielded, so each token reports where the *next* one starts.  Yield first, then advance.
> - `x` on the second line of `"let\nx"` reports `col=5` instead of `col=1`: the newline branch kept adding to the old column.  Rerun the Step 1c.1 check; `advance_position` must compute `col` fresh after a newline.

### Step 1d: Lexing Theory Questions (in your readme)

**You write (in `readme.md` under a `Lexing Theory` heading):** three short answers.  No code.

Answer three written questions from the Tokens and Scanning session.  They are graded within Part 1's rubric row.

1.  **Maximal munch, precisely.**  Your spec tokenizes `<==` as `LE` then `EQ`, not `LT` then `EQEQ`, and not three single-character tokens.  State the two rules (longest match, then rule order) that force this outcome.  Then give one input where the two rules would *disagree* about the result if you applied them in the other priority.
2.  **Why keywords aren't the lexer's problem twice.**  `iffy` must lex as one `IDENT`, never `IF` + `IDENT("fy")`.  Explain the two different mechanisms that can enforce this: rule ordering with boundary-aware patterns, versus lexing as an identifier and then reclassifying against a keyword table.  Name one cost of each.
3.  **The division of labor.**  `let 42 = x;` lexes without a single error.  In one sentence per stage, state why the lexer *must* accept it and which later pipeline stage rejects it.  Then say what this tells you about what a token stream does and does not promise.

> **Paste into your submission.** Put all three answers in `readme.md` under a heading named `Lexing Theory`, so I can find them next to your interface notes.

---

## Part 2: Lexer Class Implementation

> **Why this matters.** The parser will use exactly three methods, and it will assume they behave exactly as the table below says.  This is the interface contract: the promise your component makes to code you have not written yet.  If `peek` quietly consumes a token, the parser's lookahead logic breaks in ways that show up three assignments from now.  At end of input, both `peek` and `advance` return the EOF token repeatedly; they never raise `StopIteration` or return `None`.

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

**You write:** `lexer.py` - the `Lexer` class, below `tokenize`, one method at a time.
**You run:** `python3 scratch.py` after each method, with the small probe given in each sub-step, and then the full probe in Step 2a.5.

The class holds two things: the generator from Step 1c, and a one-token *buffer*.  The buffer is the lookahead.  `peek` looks at it, `advance` hands it over and empties it, and an empty buffer is refilled by asking the generator for its next token.  The attribute names `_tokens` and `_buffer` are suggestions.  You write the methods one at a time, in the order `__init__`, `_fill`, `peek`, `advance`, and `expect`, and test each one before you write the next, because each method leans on the one before it.  Start by adding the class skeleton above (from the Part 2 introduction) to `lexer.py`, below `tokenize`.

#### Step 2a.1: `__init__` and `_fill`

**`__init__(source, config_path=None)`**
1. Call `tokenize(source)` and keep the generator it returns in `_tokens`.  Nothing is lexed yet; the generator waits until it is asked ([Generators and `yield`]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#generators-and-yield) shows why).
2. Set `_buffer` to `None`, which means "empty."
3. Ignore `config_path` for now.  Step 2d uses it.

**`_fill()`**
1. If the buffer is empty, ask the generator for one token with `next` and store it in the buffer.
2. If the buffer already holds a token, do nothing.  This is what makes `peek` idempotent.

> **Do this.** Implement the two methods, then replace the body of `scratch.py` with this probe and run `python3 scratch.py`.  The probe reaches into `_buffer` only to watch it work; the parser never will.  If you named the buffer attribute something else, use your name in the probe.
>
> ```python
> from lexer import Lexer
> lx = Lexer("let x")
> print(lx._buffer)     # empty: nothing has been lexed yet
> lx._fill()
> print(lx._buffer)     # the first token
> lx._fill()
> print(lx._buffer)     # still the first token: a full buffer is left alone
> ```

> **You should see.**
>
> ```text
> None
> Token(type='LET', value='let', line=1, col=1)
> Token(type='LET', value='let', line=1, col=1)
> ```
>
> If the third line is `IDENT`, `_fill` asked the generator for a token even though the buffer was full.

#### Step 2a.2: `peek`

**`peek()`**
1. Fill the buffer.
2. Return the token in the buffer.  Leave the buffer alone.

> **Do this.** Implement `peek`, then run this probe in `scratch.py`:
>
> ```python
> from lexer import Lexer
> lx = Lexer("let x")
> print(lx.peek())
> print(lx.peek())      # same token again: peek is idempotent
> ```

> **You should see.** The `LET` token twice.  If the second line is `IDENT`, your `peek` is consuming input.  `peek` must never set the buffer back to `None`.

#### Step 2a.3: `advance`

**`advance()`**
1. Fill the buffer.
2. Remember the token in the buffer.
3. Empty the buffer, *unless* that token is EOF.
4. Return the token you remembered.

The EOF exception in step 3 is the edge case to get right.  The generator yields EOF last and then stops.  If you emptied the buffer after EOF, the next `_fill` would ask a finished generator for a token, and Python would raise `StopIteration`.  Keeping EOF in the buffer for good means every later call returns EOF again.

> **Do this.** Implement `advance`, then run this probe in `scratch.py`:
>
> ```python
> from lexer import Lexer
> lx = Lexer("x")
> print(lx.advance())   # the only real token
> print(lx.advance())   # EOF
> print(lx.advance())   # EOF again, never StopIteration
> ```

> **You should see.**
>
> ```text
> Token(type='IDENT', value='x', line=1, col=1)
> Token(type='EOF', value='', line=1, col=2)
> Token(type='EOF', value='', line=1, col=2)
> ```
>
> `StopIteration` on the last line means `advance` cleared the buffer after handing out EOF, so `_fill` called `next` on a finished generator.  Keep EOF in the buffer.

#### Step 2a.4: `expect`

**`expect(token_type)`**
1. Peek at the next token.
2. If its type equals `token_type`, advance and return that token.
3. Otherwise raise `LexError` with a message that names the expected type, the found type, and the found token's line and column.

`expect` is two short steps once the other three work.

> **Do this.** Implement `expect`, then run this probe in `scratch.py`:
>
> ```python
> from lexer import Lexer, LexError
> lx = Lexer("let x")
> print(lx.expect("LET"))
> try:
>     lx.expect("INT")
> except LexError as e:
>     print("LexError:", e)
> print(lx.peek())      # the mismatch consumed nothing
> ```

> **You should see.** The `LET` token, then your error message, then the `IDENT` token that was not consumed.  The wording of the message is yours; it must name `INT`, `IDENT`, line 1, and column 5:
>
> ```text
> Token(type='LET', value='let', line=1, col=1)
> LexError: expected INT, found IDENT at line 1, col 5
> Token(type='IDENT', value='x', line=1, col=5)
> ```

#### Step 2a.5: Integrate and run the full probe

> **Do this.**
> 1. Check that the class in `lexer.py` now has all five methods, `__init__`, `_fill`, `peek`, `advance`, and `expect`, implemented in that order and following the algorithms above.
> 2. Replace the body of `scratch.py` with this probe and run `python3 scratch.py`:
>
> ```python
> from lexer import Lexer
> lx = Lexer("let x = 42;")
> print(lx.peek())
> print(lx.peek())      # same token again: peek is idempotent
> print(lx.advance())   # same token a third time, now consumed
> print(lx.expect("IDENT"))
> for _ in range(4):
>     print(lx.advance())   # EQ, INT, SEMICOLON, then EOF
> print(lx.advance())       # EOF again, never StopIteration
> ```

> **You should see.** The `LET` token printed three times, then `IDENT`, `EQ`, `INT`, `SEMICOLON`, and two `EOF` tokens in a row:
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

> **If it fails.**
> - The second line is `IDENT`: your `peek` is consuming input.  `peek` must never set the buffer back to `None`.
> - `StopIteration` on the last line: `advance` cleared the buffer after handing out EOF, so `_fill` called `next` on a finished generator.  Keep EOF in the buffer.
> - `AttributeError: 'NoneType' object has no attribute 'type'`: `peek` or `advance` returned the buffer before calling `_fill`.

### Step 2b: Verify Two Consumption Patterns

**You write:** `scratch.py` - two lexers over one source, and the two loops below.
**You run:** `python3 scratch.py`

> **Do this.**
> 1. A parser sometimes drives the lexer with `peek` and sometimes with `advance`, so show that both produce identical token streams: in `scratch.py`, build `lexer_a` and `lexer_b` over the same source string, paste the two loops below under them, and run `python3 scratch.py`.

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

The `==` in the `assert` compares two lists of `Token` objects field by field.  It works only because `@dataclass` wrote `__eq__` for you.  A plain class would compare object identity, and the assertion would fail even when every field matched.

> **You should see.** No output at all; a silent run means the assertion passed.  If you see `AssertionError: Consumption patterns disagree!`, print both lists and find the first index where they differ.  The culprit is almost always `advance` failing to clear the buffer, or `peek` clearing it.

### Before Step 2c: Capture Groups

Step 2c matches a whole string literal as one token, and then takes its body apart to decode the escapes.  Both jobs use capture groups, so review [Part III: Capture Groups and Replacement](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-regex.md#21) in the Regular Expressions activity before you start: group numbering, `(?:...)`, group references, and replacement functions in `re.sub`.

### Step 2c: String Literals with Escapes

Extend the STRING pattern (or handle strings as a special case) to support four escape sequences: `\"` (a double-quote character), `\\` (a backslash), `\n` (newline, ASCII 10), and `\t` (tab, ASCII 9).

**You write:** `lexer.py` - the decoded-value field on `Token`, the new `STRING` rule, a `decode` helper, a `STRING` branch in `tokenize`, and the unterminated-string check.
**You run:** a short check after each of the first three pieces, then `python3 scratch.py`, with the self-test in Step 2c.4.

You build this in four pieces: the field, the rule, and the decoder each get written and checked on their own, and Step 2c.4 integrates them into `tokenize`.  Part III of the Regular Expressions activity shows every regex move this step needs.

#### Step 2c.1: The decoded-value field

> **Do this.**
> 1. Add a fifth field to `Token` for the decoded value (the TODO you left in Step 1b).  Only `STRING` tokens set it.  Give it a default of `None`, so every other token is still built with four arguments.  A token stores both the raw lexeme (e.g., `"a\nb"` with a backslash-n) in `value` and the decoded value (with a real newline) in the new field.
> 2. Put the Step 1c token printer back in `scratch.py` (the Lexer probes replaced it) and run `python3 scratch.py`.  Every token now ends with the new field set to `None`, for example `decoded=None)`.

> **If it fails.** `TypeError` about a missing argument when an `INT` or `IDENT` token is built: the new field has no default.

#### Step 2c.2: The `STRING` rule

> **Backslashes in a pattern, and what `r"..."` does.**  Your `STRING` rule has to match a real backslash.  A backslash in your pattern passes through two readers before it matches anything.  Python reads your string literal first, and then the regex engine reads the string Python built.  Both treat `\` as an escape character.
>
> - **The regex engine.**  A backslash means "the next character is special" (as in `\d`) or "the next character is literal" (as in `\.`).  To match one real backslash, the engine has to see two: `\\`.  So the pattern for "a backslash, then any one character" is `\\.`.
> - **Python.**  In an ordinary string literal, Python turns `\n` into a newline and `\\` into one backslash before your program runs.  To hand the engine `\\.` from an ordinary string, you would have to type `"\\\\."`: four backslashes, which Python halves to two.
> - **A raw string turns off Python's step.**  An `r` before the opening quote makes a *raw string*, and Python keeps every backslash exactly as you typed it.  `r"\\."` is the three characters `\`, `\`, and `.`, which is what the engine needs.  A raw string is still an ordinary `str`.  The `r` changes only how Python reads the literal in your source file, not the kind of value it builds.
>
> ```python
> print(len("\\"), len(r"\\"))      # 1 2: Python halved the first; the raw string kept both
> print(r"\n" == "\\n")             # True: each is a backslash and then the letter n, not a newline
> print(r"\\." == "\\\\.")          # True: the same three characters, typed two ways
> ```
>
> Two details catch people.  First, a raw string cannot end in a single backslash.  `r"\"` is a `SyntaxError`, because the backslash still keeps the quote after it from closing the string (and then stays in the string itself).  The same rule is why `r'"quote\"end"'` in the check below is one string: the `\"` inside it is the two characters `\` and `"`.  Second, `print` shows a string's real characters, but `repr` (and the interactive prompt) shows each real backslash doubled.  So `print(r"\\.")` shows `\\.`, while `repr(r"\\.")` is `'\\\\.'`.
>
> The other half of the body is "any one character that is neither a double quote nor a backslash," which is a negated class.  [Excluding Characters and Substrings](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-regex.md#20) in the Regular Expressions activity shows how `[^...]` works, and how to exclude a whole substring when one character is not enough.

> **Do this.**
> 1. Replace the middle of your `STRING` rule in `TOKEN_SPEC` with an escape-aware body.  The `STRING` rule matches a whole double-quoted literal, quotes included, and a backslash together with the one character after it counts as a single unit.  So `\"` does not end the string early, and `"quote\"end"` is one token.
> 2. Before you touch `tokenize`, check the rule on its own.  Paste this into `scratch.py` and run it:
>
> ```python
> import re
> from lexer import TOKEN_SPEC
>
> STRING = re.compile(dict(TOKEN_SPEC)["STRING"])   # just your STRING rule
> for lexeme in [r'"no escapes"', r'"quote\"end"', r'"c:\\new"', r'""', r'"open', r'"a" "b"']:
>     print(f"{lexeme:14}", bool(STRING.fullmatch(lexeme)))
> ```

> **You should see.** `True` for the first four, which are each one whole literal, and `False` for the last two: `"open` never closes, and `"a" "b"` is two literals, not one.
>
> ```text
> "no escapes"   True
> "quote\"end"   True
> "c:\\new"      True
> ""             True
> "open          False
> "a" "b"        False
> ```

> **If it fails.** `False` on `"quote\"end"`: the string ended at the escaped quote.  The backslash branch of the body is missing, or it comes *after* a branch that already accepts `\`.

#### Step 2c.3: The decoder

> **Do this.**
> 1. Write `decode(body: str) -> str`.  It takes the raw text between the quotes and returns that text with each of the four escapes replaced by the character it stands for.  It works in one left-to-right pass, so `c:\\new` decodes to a backslash followed by the letter `n`, never to a newline.  The empty body decodes to the empty string.
> 2. Check it on its own, before `tokenize` calls it.  Paste this into `scratch.py` and run it:
>
> ```python
> from lexer import decode
>
> for body in [r"no escapes", r"tab\there", r"line\nbreak", r"quote\"end", r"back\\slash", r"c:\\new", ""]:
>     print(f"{body:14} -> '{decode(body)}'")
> ```

> **You should see.** The raw body on the left and its decoded characters on the right, between single quotes.  The decoded tab is an actual tab, and the decoded newline puts `break` on the next line.  Each decoded backslash appears once; `c:\new` contains a backslash followed by the letter `n`, not a newline.  The added quotes make the empty string visible as `''`:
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

> **If it fails.**
> - The decoded `c:\\new` result breaks across two lines instead of showing `c:\new` on one line: the decoder handled `\\` and `\n` in two separate passes.  One pass that pairs each backslash with exactly one following character avoids this.
> - `KeyError` inside the decoder: the table is missing one of the four escapes, or the lookup used the whole match (the backslash *and* the letter) instead of the letter alone.

#### Step 2c.4: Integrate the string pieces into `tokenize`

> **Do this.**
> 1. **The branch.**  When `tokenize` matches a `STRING`, it sets the new field to `decode` of the body and leaves `value` as the raw lexeme.
> 2. **Unterminated strings.**  An unterminated string reaches end-of-line or end-of-file without a closing `"`.  Raise `LexError` at the *opening* quote's position, with a message that says the string is unterminated, not at the end of input.  Otherwise the loop falls through to the "no rule matched" branch and reports the `"` as an unexpected character: the right position but the wrong message.  Check it with `list(tokenize('let s = "open;'))` in `scratch.py`: the `LexError` must say the string is unterminated.
> 3. Run the self-test below.

> **You should see.** This worked example:

```text
source: "hello\nworld"
raw lexeme:    "hello\nworld"   (14 chars including quotes)
decoded value: hello           (with a real newline between)
               world
```

Paste this self-test into `scratch.py`, set `DECODED_FIELD` to the name of your new field, and run `python3 scratch.py`.  Every line prints `ok` once the rule and the decoder are right.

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

> **If it fails.**
> - `MISMATCH` with type `IDENT` or a raw value that stops early (for example `"quote\"`), or a `LexError` on the escaped quote: the string ended at the escaped quote.  The backslash branch of the body is missing, or it comes *after* a branch that already accepts `\`.  Rerun the Step 2c.2 check.
> - The `"c:\\new"` case decodes with a real newline: the decoder handled `\\` and `\n` in two separate passes.  One pass that pairs each backslash with exactly one following character avoids this.
> - `KeyError` inside the decoder: the table is missing one of the four escapes, or the lookup used the whole match (the backslash *and* the letter) instead of the letter alone.
> - `TypeError` about a missing argument when an `INT` or `IDENT` token is built: the new field has no default.
> - `decoded=None` on every line: `DECODED_FIELD` does not match the field name you added to `Token`, or the `STRING` branch in `tokenize` never sets it.

### Step 2d: JSON Configuration

**You write:** `token_spec.json`, `token_spec_alt.json`, and in `lexer.py` a `load_spec` helper, a `spec` parameter on `tokenize`, and the `config_path` branch of `Lexer.__init__`.
**You run:** a short check after each piece, then `python3 scratch.py`, building `Lexer(program, "token_spec_alt.json")`.

Move TOKEN_SPEC to a JSON file with this structure:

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

You do this in five pieces: the file, the loader, the `tokenize` parameter, the `Lexer` parameter, and then the second dialect, which integrates all of them.

#### Step 2d.1: Write `token_spec.json`

> **Do this.**
> 1. Create `token_spec.json` in `cs374-lexer` and copy every rule from your `TOKEN_SPEC` into it, in the same order.  JSON has its own escaping and no raw strings, so a regex backslash becomes two characters in the file: the pattern `\.` is written `"\\."`, and a regex backslash that must itself be escaped becomes `\\\\`.  The `STRING` line above shows the doubled form.
> 2. Check that the file parses and holds every rule:
>
> ```bash
> python3 -c "import json; spec = json.load(open('token_spec.json'))['tokens']; print(len(spec), spec[0][0])"
> ```

> **You should see.** `37 COMMENT` if your spec has the thirty-seven rules of Step 1a with `COMMENT` first.  The count must match the number of rules in your `TOKEN_SPEC`.

> **If it fails.** `json.decoder.JSONDecodeError: Invalid \escape`: a regex backslash was written once.  In JSON, `\.` must be `"\\."`.

#### Step 2d.2: Write the loader (`load_spec`)

> **Do this.**
> 1. Write `load_spec(path: str) -> list`.  It reads the JSON file at `path` and returns a list of `(name, compiled pattern)` pairs, one per entry in `"tokens"`, in file order.  If a pattern does not compile, it raises a `LexError` that names the rule or the pattern, never a bare `re.error`.
> 2. Check it on the good file:
>
> ```bash
> python3 -c "from lexer import load_spec; s = load_spec('token_spec.json'); print(len(s), s[0][0], type(s[0][1]).__name__)"
> ```

> **You should see.** `37 COMMENT Pattern`: the same count, the same first rule, and a compiled pattern rather than a string.  Then, in a copy of the file, change a pattern to something invalid such as `"("` and confirm `load_spec` on the copy raises a `LexError` naming that pattern, not a bare `re.error`.  The wording of the message is yours; it must name the rule or the pattern.

#### Step 2d.3: Give `tokenize` a `spec` parameter

> **Do this.**
> 1. Give `tokenize` a second parameter, `spec`, that defaults to `COMPILED_SPEC`, and have it try the rules in `spec` instead of always reading the global.  Because Step 1c.3 already passes the rules to `match_rule`, this is a change to the signature and to that one call.  Every call you already wrote still works unchanged.
> 2. Check that the rules loaded from JSON tokenize exactly as the built-in ones do:
>
> ```bash
> python3 -c "from lexer import tokenize, load_spec; src = 'let total = x1 <= 42; # done\nprint total;'; print(list(tokenize(src, load_spec('token_spec.json'))) == list(tokenize(src)))"
> ```

> **You should see.** `True`.  `False` means the JSON file and `TOKEN_SPEC` disagree somewhere, usually in rule order or in a backslash that was doubled once too often.

#### Step 2d.4: Give `Lexer` its `config_path`

> **Do this.**
> 1. In `Lexer.__init__`, when `config_path` is given, lex with the rules from `load_spec(config_path)`.  Without it, use `COMPILED_SPEC`.
> 2. Check it: `python3 -c "from lexer import Lexer; print(Lexer('let x = 1;', 'token_spec.json').advance())"` prints the `LET` token at line 1, col 1.

#### Step 2d.5: Integrate: the alternate dialect

> **Do this.**
> 1. Create `token_spec_alt.json`: the same rules with `//` as the comment marker and `:=` as the assignment operator.
> 2. In `scratch.py`, build `Lexer(program, "token_spec_alt.json")` on a short program written in that dialect and print its tokens.

A JSON file has no rule order of its own beyond the order you write the lines in, and that order is still the priority.  In the alternate dialect this matters in one place, so follow this rule: `:=` starts with `:`, so list the `EQ` rule (now `:=`) *above* `COLON` in `token_spec_alt.json`.  If `COLON` comes first, `:=` lexes as `COLON` followed by an `=` that no rule matches anymore.

For example, this program in the alternate dialect:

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

> **You should see.** The dialect program tokenizes with `EQ` tokens whose value is `:=`, and any `// ...` text disappears as a comment:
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
> Then change a pattern to something invalid such as `"("` and confirm the constructor raises a `LexError` naming that pattern, not a bare `re.error`.  The wording of the message is yours; it must name the rule or the pattern.

> **If it fails.**
> - `COLON` then `LexError` at `=`: `EQ` (now `:=`) sits below `COLON` in `token_spec_alt.json`.  Move it up.
> - `json.decoder.JSONDecodeError: Invalid \escape`: a regex backslash was written once.  In JSON, `\.` must be `"\\."`.
> - The `//` comment comes out as two `SLASH` tokens: the `COMMENT` rule still reads `#[^\n]*`, or it sits below `SLASH`.

---

## Part 3: Error Handling, Positions, and Test Suite

### Step 3a: Precise Error Positions

**You write:** `lexer.py` - a `LexError` constructor that stores `line`, `col`, and `text`, and the `TODO (Part 3)` in `tokenize`.
**You run:** `python3 scratch.py`, on the three-line program below.

An exception is an ordinary class, so it can carry data the way `Token` does.  Store the three facts as attributes, then build the message from them.  Tests read the attributes, and people read the message.

> **Do this.**
> 1. Every `LexError` must include the line number (1-indexed) and column number (1-indexed) of the offending character, and the offending text itself (the unrecognized character or the unterminated string lexeme).
> 2. Give `LexError` the constructor `__init__(self, message: str, line: int = 0, col: int = 0, text: str = "")`.  It stores `line`, `col`, and `text` as attributes of the same names.  Tests in Step 3c assert on the attributes, not on the string.
> 3. `str(e)` (and so `print(e)`) must read `LexError at line L, col C: message`, with the stored line and column in place of `L` and `C`.  The defaults let Step 2d's bad-pattern error, which has no position, use the same class.
> 4. Fill in the `TODO (Part 3)` you left in `tokenize`, so the "no rule matched" branch passes the current line, the current column, and the offending character.  The unterminated-string error from Step 2c passes the opening quote's position the same way.
> 5. In `scratch.py`, tokenize a three-line program with `@` on line 3 and confirm the message names line 3 and the right column.

```python
from lexer import tokenize, LexError

program = "let a = 1;\nlet b = 2;\nlet c @ 3;"
try:
    list(tokenize(program))
except LexError as e:
    print(e)
    print(e.line, e.col, repr(e.text))
```

> **You should see.**
>
> ```text
> LexError at line 3, col 7: unexpected character '@'
> 3 7 '@'
> ```

> **If it fails.**
> - `line 1` on the third line: `line` never grew.  Whitespace is where newlines live, so the newline counting from Step 1c must run for skipped tokens too.
> - `AttributeError: 'LexError' object has no attribute 'line'`: the constructor passed the message to `Exception` but never stored the line on the object.

### Step 3b: Two Error Modes

Implement two modes, chosen at construction time.  With `error_mode="fail_fast"` (the default), raise `LexError` on the first unrecognized character.  With `error_mode="collect_all"`, skip each unrecognized character and record its error, finish tokenizing, then raise a single `LexErrorList` that holds all the errors, so the programmer sees every mistake in one pass instead of fixing them one at a time.

**You write:** `lexer.py` - a `LexErrorList` class, an `error_mode` parameter on `tokenize` and `Lexer`, and the `collect_all` branch.
**You run:** a short check after the first two pieces, then `python3 scratch.py`, on `let @ = $;` in `collect_all` mode.

#### Step 3b.1: The `LexErrorList` exception

> **Do this.**
> 1. Define `LexErrorList(errors: list)`, an exception that keeps the list of `LexError` objects in an `errors` attribute.  Its message is a short summary such as `2 lexical errors`.
> 2. Check it on its own: `python3 -c "from lexer import LexError, LexErrorList as L; el = L([LexError('a', 1, 2, '@')]); print(len(el.errors), el.errors[0].col)"` prints `1 2`.

#### Step 3b.2: Plumb `error_mode` through

> **Do this.**
> 1. Add an `error_mode` keyword argument, defaulting to `"fail_fast"`, to both `tokenize` and `Lexer.__init__`.  `Lexer` passes its value through to `tokenize`.
> 2. In `fail_fast` mode, nothing changes from Step 3a.  Rerun your Step 3a probe; it must print exactly what it printed before.

#### Step 3b.3: Integrate: the `collect_all` branch

> **Do this.**
> 1. In `collect_all` mode, each unrecognized character produces one `LexError` with its own line and column, and is then skipped.  Lexing resumes at the very next character, and later columns stay correct.
> 2. Every good token still comes out, in order.  The `LexErrorList` is raised at the point where the EOF token would have been yielded, and only if at least one error was recorded.  A clean source in `collect_all` mode ends with EOF as usual.

Try it with this probe in `scratch.py`:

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

> **You should see.** With `error_mode="collect_all"`, the source `let @ = $;` produces a `LexErrorList` holding two errors (col 5 and col 9), and the tokens between them (`EQ`, `SEMICOLON`) still come out:
>
> ```text
> LET
> EQ
> SEMICOLON
> 2 errors
>   LexError at line 1, col 5: unexpected character '@'
>   LexError at line 1, col 9: unexpected character '$'
> ```

> **If it fails.**
> - The run hangs: the `collect_all` branch appended the error but never moved `pos` past the bad character.
> - Only one error, at col 5: the branch still raised instead of appending.  Check that `error_mode` reaches `tokenize` from `Lexer.__init__`.
> - The second error says col 8: `col` was not advanced along with `pos` when you skipped the `@`.

### Step 3c: Test Suite

Build `test_lexer.py` with at least the test cases below.  Each test must assert the token types in order and, for selected tokens, the value, line, and col.

**You write:** `test_lexer.py` - one test method per case below, grouped into test classes.
**You run:** `python3 test_lexer.py` after each test class, then `python3 test_lexer.py > test_output.txt 2>&1` once everything passes.

You write the suite one test class at a time and run it after each one, so a failure points at the feature you just covered rather than at the whole lexer.  Step 3c.5 then runs the complete suite and saves its output.  Name each method after the case it covers (`test_munch_iffy`, `test_escape_tab`) so a failure tells you what broke.

#### Step 3c.1: The frame and `TestTokenTypes`

> **Do this.**
> 1. Create `test_lexer.py` in `cs374-lexer`, starting from the frame below.  It uses `unittest` from the standard library, so there is nothing to install.  The `types` helper and the one example test are given; every other test is yours.
> 2. Run `python3 test_lexer.py` once on the frame alone: it runs one test, `test_int`, and ends in `OK`.
> 3. Fill in `TestTokenTypes` and run again.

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

- **Token type coverage (one test per type in Step 1a's `TOKEN_SPEC`):** every token type in the list, as the rubric requires.  That is the literals INT, FLOAT, STRING (with escape), and IDENT; every keyword: IF, ELSE, WHILE, LET, PRINT, TRUE, FALSE, AND, OR, NOT, FUN; and every operator and punctuation token: PLUS, MINUS, STAR, SLASH, EQ, EQEQ, NEQ, BANG, ARROW, LT, LE, GT, GE, LPAREN, RPAREN, LBRACE, RBRACE, SEMICOLON, COLON, COMMA.  For the two skipped types, COMMENT and WHITESPACE, assert that they produce no token (for example, `x # note` lexes to just IDENT, and the newline in `x\ny` advances `line` on the second IDENT).

#### Step 3c.2: `TestMaximalMunch`

> **Do this.** Add a `TestMaximalMunch` class with one method per case below, and run `python3 test_lexer.py`.

- **Maximal-munch cases:** `iffy` -> single IDENT, not IF + IDENT; `whiles` -> single IDENT; `<=` -> LE, not LT + EQ; `==` -> EQEQ, not EQ + EQ; `!=` -> NEQ, not two tokens.

#### Step 3c.3: `TestStringEscapes`

> **Do this.** Add a `TestStringEscapes` class with one method per case below, and run `python3 test_lexer.py`.

- **String escape cases:** `"no escapes"` -> value equals `no escapes`; `"tab\there"` -> value contains a real tab; `"line\nbreak"` -> value contains a real newline; `"quote\"end"` -> value contains a double-quote.

Write the `r` before a test's source string whenever it contains a backslash.  Without it, Python turns `"\t"` into a real tab before your lexer ever sees the backslash.

> **If it fails.** A test in `TestStringEscapes` fails on `"tab\there"`: you compared against the raw lexeme (which still has a backslash and a `t`) instead of the decoded value.

#### Step 3c.4: `TestErrors`

> **Do this.** Add a `TestErrors` class with one method per deliberate error program below, and run `python3 test_lexer.py`.

- **Deliberate error programs (five required):**
  1. A program with `@`: expect `LexError at line 1, col ...`
  2. An unterminated string `"hello`: expect `LexError` at the opening quote
  3. A program with `$` in the middle: check position is mid-program, not line 1
  4. A collect-all run with two errors: verify both are reported
  5. A program with a valid token immediately after an error: verify recovery in collect-all mode

The error tests check *where* an error happened, so assert on the exception's `line` and `col` attributes, not on its message; `unittest`'s `assertRaises` documentation shows how to get the raised exception back.

#### Step 3c.5: Integrate: run the whole suite and save it

> **Do this.**
> 1. Check that `test_lexer.py` now holds all four test classes (`TestTokenTypes`, `TestMaximalMunch`, `TestStringEscapes`, and `TestErrors`), with every case above covered.
> 2. Run `python3 test_lexer.py`.  When everything passes, save the output for your submission with `python3 test_lexer.py > test_output.txt 2>&1` (`unittest` writes its report to standard error, so you must redirect both streams).

> **You should see.** One line per test ending in `ok`, then a summary like the one below.  The number of tests is yours; the last word must be `OK`.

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

In this direction, you build the same component with a lexer generator instead of a hand-rolled `re` loop.  The generator handles the maximal-munch machinery for you.  Your job shifts to three things: write the rule specification correctly, wrap the generated scanner behind the interface contract, and prove the same properties with the same tests.  The three parts above map onto this direction as follows.  The course tutorials on [Flex and Bison]({{ site.baseurl }}/Tutorials/FlexAndBison) and on the [PLY lexer and parser]({{ site.baseurl }}/Tutorials/PLYLexerAndParser) cover the tools' own mechanics.

> **What this direction requires.** Part 0 and the Getting Started ramp apply as written, with your rule file in place of `lexer.py`'s `TOKEN_SPEC`.  Part 1 becomes a rule specification, Part 2 becomes a wrapper around the generated scanner, and Part 3 applies unchanged.  You still submit a `test_lexer.py`, a `test_output.txt`, and a readme; the readme also records your toolchain versions and explains the keyword-table idiom.

### Part 1 equivalent: the rule specification

Write a Flex `.l` file (or a PLY `tokens`/`t_*` module) that covers every token in Step 1a's `TOKEN_SPEC`.  The ordering discipline is the same.  Generators resolve ties by rule order (Flex) or by function definition order and pattern length (PLY), so the same bugs await you if keywords trail `IDENT` or `<` precedes `<=`.  Your specification must handle:

- **Numeric literals**: integers and floats (`[0-9]+\.[0-9]*` and `[0-9]*\.[0-9]+`), with FLOAT tried before INT.
- **String literals** in double quotes with `\"`, `\\`, `\n`, `\t` escape sequences, decoded at scan time (in Flex, store the decoded string via `strdup`; in PLY, set `t.value` to the decoded text while keeping the raw lexeme available).
- **Identifiers vs. keywords**: match `[a-zA-Z_][a-zA-Z0-9_]*` and check a keyword table, returning the keyword's own token type for `if`, `else`, `while`, `let`, `print`, `true`, `false`, `and`, `or`, `not`, `fun`.  This is the generator idiom for "keywords before IDENT."  Your readme must explain why the keyword-table approach and the rule-ordering approach are equivalent.
- **Multi-character operators**: `<=`, `>=`, `==`, `!=` as single tokens, listed so they win over their single-character prefixes.
- **Comments and whitespace**: `#` to end of line, skipped; whitespace skipped with newlines counted (`%option yylineno` in Flex; track `t.lexer.lineno` in PLY).

The pass criteria are the same maximal-munch cases from Step 1a: `iffy` -> `IDENT`, `whiles` -> `IDENT`, `<=` -> `LE`, `==` -> `EQEQ`.

### Part 2 equivalent: the component wrapper

The generated scanner hands you a next-token function: `yylex()` in Flex, `lexer.token()` in PLY.  Your deliverable is still a component with the interface contract.  Wrap the generated scanner in a `Lexer` class (PLY) or a small driver module (Flex) that exposes `peek`, `advance`, and `expect` with exactly the behaviors in the table above: an idempotent `peek`, EOF tokens forever at end of input, and a located `LexError` from `expect` on mismatch.  The one-token buffer from the skeleton in Part 2 is the same idea; only the source of the next token changes.  Show the same two consumption patterns from Step 2b agreeing.

In place of Step 2d's JSON configuration, provide a second rule specification that implements the alternate dialect (`//` comments, `:=` assignment), and show the same wrapper driving both.  This meets the configurability requirement using the tools' own configuration medium.

### Part 3 applies unchanged

This direction requires precise line and column positions on every error, the fail-fast and collect-all modes, and the full test suite of Step 3c (token type coverage, maximal-munch cases, string escapes, and the five deliberate error programs), exactly as written.  (In Flex, collect-all means your error rule records the offense and continues scanning rather than exiting.)

### Walkthrough: A Small Flex Scanner

This walkthrough scans a small language with one keyword, so you can see how a `.l` file works before you write yours.  It is practice and is not a deliverable.  Check that you have the tools with `flex --version` and `gcc --version`.  (On Ubuntu, run `sudo apt update` and then `sudo apt install flex libfl-dev gcc` to install them.)

A `.l` file has three sections, separated by `%%` lines: definitions, rules, and your own C code.  Flex turns the file into a C scanner, `lex.yy.c`.  Save this as `small.l`:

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

Here is what each part does, and how it maps onto the Python you would otherwise write:

- `%option noyywrap yylineno` says there is only one input file, and asks Flex to count lines for you.  The `%{ ... %}` block is copied straight into the C file, so the token numbers go there.
- `DIGIT` and `ALPHA` are named patterns, which the rules use as `{DIGIT}` and `{ALPHA}`.
- Each rule is a pattern and a C action, and together the rules play the role of `TOKEN_SPEC`.  An action that returns gives a token to the caller.  An action that does not return skips the text, as your `tokenize` skips `COMMENT` and `WHITESPACE`.
- `yylex()` plays the role of `next(tokens)`.  It returns the next token's number, or 0 at the end of the input, and `yytext` holds the lexeme.
- The `.` rule is last, and it catches anything no other rule matched.  This is the place for your error handling.

Two details differ from your Python tokenizer, because Flex builds a DFA from these rules.  Flex always takes the longest match, so `<=` wins even though the `"<"` rule is listed first.  When two rules match the same length, the earlier rule wins.  That is why keywords need care here too.  This file uses the other common approach: it matches every word with one rule, and it checks the keyword in the action.

Build it and run it:

```bash
flex small.l
gcc lex.yy.c -o small
printf 'let x1 <= 42; # note\nletter = 7 < 8;\n@' | ./small
```

> **You should see.**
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
> `letter` is an `IDENT`, because the keyword check compares the whole word.  `<=` is one `LE`, even though `"<"` comes first in the file.

To build on this for your own scanner, add your remaining token types to the `enum` and the `names` array, add the rest of the Step 1a rules, and replace `main` with the wrapper that Part 2 asks for.  For PLY, the [PLY tutorial]({{ site.baseurl }}/Tutorials/PLYLexerAndParser) walks through the same steps in Python.

### Where the toolchain goes next

Flex is one half of a pair.  Its companion parser generator, Bison (or PLY's `yacc` module), turns a context-free grammar with precedence declarations into an LALR (look-ahead LR) parser.  That half is deliberately out of scope here.  It is the natural continuation of this direction, and the Team Language Project's Interpreter route shows the two working together.

---

## Deliverables

Submit a ZIP containing the files below, and list your Python version (`python --version`) in the readme so that I can reproduce your results.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `lexer.py` | The Lexer module, importable with no side effects | Token Specification; Lexer Implementation |
| `token_spec.json` | The default token specification, in priority order | Token Specification |
| `token_spec_alt.json` | The alternate dialect specification (`//` comments, `:=` assignment) | Token Specification; Lexer Implementation |
| `test_lexer.py` | The test suite with documented test cases | Error Handling, Positions, and Test Suite |
| `test_output.txt` | The output of running `python test_lexer.py` (all tests passing) | Error Handling, Positions, and Test Suite |
| `readme.md` | Approximately one page documenting the Lexer interface for the parser author (future you), including the TOKEN_SPEC ordering rationale, the two error modes, and the Step 1d answers | Token Specification; Lexer Implementation |
| Part 0 answers (in `readme.md` under a `Part 0` heading) | Your hand-tokenization, the `12foo` and `==` positions, and the three patterns with the overlapping pair | Part 0: Tokens and Scanning |

**Generator-toolchain direction:** the deliverable structure is identical with the vehicle swapped.  Submit the `.l` file (plus a `Makefile` that builds the scanner from scratch) or the PLY lexer module in place of the hand-rolled internals; the default and alternate-dialect rule specifications in place of the two JSON files; the wrapper exposing `peek`/`advance`/`expect`; the same test suite and `test_output.txt`; and a readme that also records your toolchain versions (`flex --version`, or your PLY version) and explains the keyword-table idiom.

---

## Self-Check Before You Submit

- [ ] Every token type in Step 1a's `TOKEN_SPEC` is in my spec, keywords come before `IDENT`, and every multi-character operator comes before its single-character prefix.
- [ ] All seven maximal-munch cases from Step 1a pass, including `notable` and `->`.
- [ ] `import lexer` in a fresh Python session prints nothing and runs nothing.
- [ ] Calling `peek()` ten times in a row returns the same token, and `advance()` at end of input returns EOF every time without raising.
- [ ] `expect()` on a mismatch raises a `LexError` that names the expected type, the found type, and the position.
- [ ] Every `LexError` carries a 1-indexed line, a 1-indexed column, and the offending text; an unterminated string points at its opening quote.
- [ ] `collect_all` mode reports every error from one pass, and tokens after an error still come out.
- [ ] `test_output.txt` ends in `OK`, and the readme lists my Python version, the ordering rationale, the two error modes, and the Step 1d answers.

---

## Reflection Prompts

- Which scanning rule (maximal munch or priority) caused you a real bug, and how did your tests catch it?
- Which direction did you choose, and what did that choice make easier or harder than you expected?  If you took the generator toolchain: what did Flex or PLY do for you that you would otherwise have written by hand, and what did it hide that you had to recover?
- What about your lexer would you change if your language used significant indentation like Python?
- The `expect` method was designed for the parser's benefit.  Explain why the parser needs `expect` rather than just calling `advance` and checking the type afterward.

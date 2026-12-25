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
  points: 75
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
      progressing: All required token types are defined with correct patterns, but the specification has a minor ordering or coverage gap (e.g., multi-character operators not listed before their single-character ones)
      proficient: Every token type in the specification table is defined in the correct priority order (keywords before IDENT, multi-character operators before their single-character prefixes, whitespace and comments skipped), showing command of ordered regular-expression rules; the spec is externalized in a loadable JSON file (or, in the generator-toolchain direction, expressed as an ordered Flex/PLY rule specification); and the lexing theory questions are answered with mechanism-level reasoning about maximal munch, keyword handling, and the lexer/parser division of labor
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

You turn the class tokenizer into a **component**: a module that other code imports unchanged.  You leave with a `Lexer` class behind a three-method contract (`peek`, `advance`, and `expect`), a token specification you can swap out with a JSON file, and a test suite that proves both.

- **Build:** Parts 1-3 step by step (hand-rolled direction), or the same component from a generator specification.
- **Hand in:** one ZIP with `lexer.py`, `token_spec.json`, `token_spec_alt.json`, `test_lexer.py`, `test_output.txt`, and `readme.md`.  See [Deliverables](#deliverables).
- **Run and test:** `python3 test_lexer.py`, from your project folder, after each test class.
- **Graded on:** 75 points in all: the token spec (27 points), the `Lexer` class (36 points), errors, positions, and the test suite (27 points), and the warm-up below (10 points). Another 25 points are the [written problems]({{ site.baseurl }}/Assignments/LexerProblems).

Build one direction; skip the other.

---

## Choose Your Direction

Two directions, one deliverable.

| Direction | What you build | What you need | Pick this if |
|-----------|----------------|---------------|--------------|
| **Hand-rolled Python** (the core direction) | The `Lexer` yourself, in Python, on top of the `re` module, following Parts 1-3 | Python 3.10 or newer and the standard library | You want the component built directly on `re`, following Parts 1-3.  Most students take this direction. |
| **Generator toolchain** (Flex or PLY) | The same component from a generator specification: a Flex `.l` file (for C) or a PLY `tokens`/`t_*` module (for Python), wrapped behind the same `peek`/`advance`/`expect` contract | Flex with a C compiler and `make`, or the PLY package for Python | You want hands-on time with the tools that produce the scanners inside major compilers, and you are comfortable mapping Parts 1-3 onto a generator yourself. |

The generator direction swaps the *vehicle* of Parts 1 and 2 for a generator specification; Part 3, the deliverables, and the rubric apply the same way.  See **[The Generator-Toolchain Direction](#the-generator-toolchain-direction-flex-or-ply)** for the mapping.

---

## Set Up

You need Python 3.10 or newer with only the standard library, your class tokenizer and its tested Regex patterns, and a terminal and an editor (see the [dev environment]({{ site.baseurl }}/Tutorials/DevEnvironment) and [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) pages if either is new to you).

Make one folder (`mkdir cs374-lexer`, then `cd cs374-lexer`), create the six deliverable files in it up front, and run every command from inside it (`python3 --version` should report 3.10 or newer).

| File | What it is |
|------|------------|
| `lexer.py` | the Lexer module |
| `token_spec.json`, `token_spec_alt.json` | the default and alternate-dialect specifications |
| `test_lexer.py` | the test suite; save what it prints as `test_output.txt` |
| `readme.md` | interface notes, your Python version, and the theory answers |
| `explore_lexer.py`, `scratch.py` (scratch) | tour script and probe playground; not submitted |

There is no starter kit: this assignment is built from the code you write, following the contracts in Parts 1-3.

See the course schedule for the assigned and due dates.

| Checkpoint | You should have |
|------------|----------------|
| On assignment | `Token` dataclass and the token specification working |
| Checkpoint 1 | Full `TOKEN_SPEC` passing all maximal-munch cases, and the core `Lexer` class with `peek`/`advance`/`expect` working |
| NFA lab due | String escapes and JSON configuration (both dialects) |
| Due date | Error modes with precise positions and the full test suite complete; readme written; ZIP assembled and submitted |

---

## Part 0: Before You Start (Tokens and Scanning)

Do this part on paper (about twenty minutes): hand-tokenize `x = 12 + foo(3)` with a type and value per token; predict `12foo` and `= =` versus `==`; write regexes for three token classes; name one overlapping pair and which rule wins.  Bring your `12foo` answer to class.

---

## Part 1: Token Specification

> **Why this matters.** This lexer gets *maximal munch* from rule order: the scanner takes the *first* rule that matches, so keywords go before identifiers and longer operators before their prefixes.

### The interface you build

`lexer.py` is yours to write.  These are its parts; each name is a contract, not a fill-in.

| Piece | Contract |
| --- | --- |
| `Token` | a dataclass with `type`, `value`, `line`, `col`; EOF has type `"EOF"`, value `""`, and the position just past the last character consumed. A fifth field for a decoded string value is added in Part 2. |
| `TOKEN_SPEC` | a list of `(token_name, regex_pattern)` pairs in raw strings, ordered by priority |
| `COMPILED_SPEC` | one compiled pattern per entry, in the same order |
| `LexError` | an exception; Part 3 adds `line`, `col`, and the offending text |
| `advance_position(text, line, col) -> (line, col)` | the position just past `text`, given it starts at `(line, col)` |
| `match_rule(spec, source, pos) -> (name, match) or None` | the first rule in `spec` that matches at `pos` |
| `tokenize(source, spec=COMPILED_SPEC) -> Iterator[Token]` | one token per lexeme, skipping WHITESPACE and COMMENT, then one EOF token |

Two rules hold across them:

- `.match(source, pos)`, never `.search`: a rule must begin exactly where the scanner stands.
- The line and column count *all* matched text, including skipped whitespace and comments.

[A Lexer's Tools]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#a-lexers-tools) covers `re.compile`, `.match(source, pos)`, generators, and dataclasses with the short tour script `explore_lexer.py`.

### The specification

Here is the token vocabulary, in priority order.  Write the patterns yourself.

| Priority | Token | Lexemes |
| --- | --- | --- |
| skipped | `COMMENT` | `# note`, through the end of the line |
| skipped | `WHITESPACE` | spaces, tabs, and newlines |
| literals | `STRING` | `"hello"`; a double quote, any run of characters that are neither a double quote nor a newline, and a double quote.  Part 2 adds escapes. |
| literals | `FLOAT` | `3.14`, `0.5`.  Digits, a dot, digits.  Escape the dot. |
| literals | `INT` | `42`, `0`.  Digits only.  There is no sign; the parser handles unary minus. |
| keywords | `IF`, `ELSE`, `WHILE`, `LET`, `PRINT`, `TRUE`, `FALSE` | each word, and not when it is followed by a letter, digit, or underscore, so `iffy` falls through to `IDENT` |
| keywords | `AND`, `OR`, `NOT` | three-letter operators, same form as the words above |
| keyword | `FUN` | function definitions use this |
| identifier | `IDENT` | `foo`, `my_var`, `x1` |
| two-character operators | `LE`, `GE`, `EQEQ`, `NEQ`, `ARROW` | `<=`, `>=`, `==`, `!=`, `->` |
| one-character operators | `LT`, `GT`, `EQ`, `BANG`, `MINUS`, `PLUS`, `STAR`, `SLASH` | `<`, `>`, `=`, `!`, `-`, `+`, `*`, `/` |
| punctuation | `LPAREN`, `RPAREN`, `LBRACE`, `RBRACE`, `SEMICOLON`, `COLON`, `COMMA` | `(`, `)`, `{`, `}`, `;`, `:`, `,` |

Six of those one-character names mean something in a regex (`+`, `*`, `(`, `)`, `{`, `}`) and need a backslash.  FLOAT sits above INT so that `3.14` is not cut off at `3`.  Each two-character operator sits above the one-character operator it starts with.  When you finish, `TOKEN_SPEC` has thirty-seven entries.

Run these seven cases through your scanner once `tokenize` works: `iffy` yields `IDENT("iffy")`; `<=` yields `LE`; `==` yields `EQEQ`; `whiles` yields `IDENT("whiles")`; `notable` yields `IDENT("notable")`; `->` yields `ARROW`; `!=` yields `NEQ`.  If one splits into two tokens, the fix is the order of two rules, never the loop.

```python
from lexer import tokenize

for src in ["iffy", "<=", "==", "whiles", "notable", "->", "!="]:
    print(src, "->", [(t.type, t.value) for t in tokenize(src)])
```

> **If it fails.** `lets` comes out as `LET` plus `IDENT("s")`: the keyword pattern needs a boundary check so it does not match inside a longer word.

**The position helper, checked.** Your `advance_position` must satisfy these three calls before you build anything on it.

```bash
python3 -c "from lexer import advance_position as a; print(a('let', 1, 1), a('\n  ', 1, 4), a('x\ny\n', 2, 3))"
```

> ```text
> (1, 4) (2, 3) (4, 1)
> ```

**`match_rule`, checked.** With `let x` as the source, the first rule at position 0 is `LET` ending at 3, position 3 matches `WHITESPACE`, and `@` matches nothing.

```bash
python3 -c "from lexer import match_rule, COMPILED_SPEC as S; n, m = match_rule(S, 'let x', 0); print(n, repr(m.group()), m.end()); print(match_rule(S, 'let x', 3)[0]); print(match_rule(S, '@', 0))"
```

> ```text
> LET 'let' 3
> WHITESPACE
> None
> ```

**`tokenize`, checked.** The six real tokens of `let x = 42;` and the EOF that follows them.

```python
from lexer import tokenize
for t in tokenize("let x = 42;"):
    print(t)
```

> ```text
> Token(type='LET', value='let', line=1, col=1)
> Token(type='IDENT', value='x', line=1, col=5)
> Token(type='EQ', value='=', line=1, col=7)
> Token(type='INT', value='42', line=1, col=9)
> Token(type='SEMICOLON', value=';', line=1, col=11)
> Token(type='EOF', value='', line=1, col=12)
> ```

> **If it fails.**
> - The loop never ends: the position did not move.  It must move for every match, skipped or not.
> - A token reports the column where the *next* one begins: you advanced before yielding.  Yield first, then advance.
> - A token on a later line reports the previous line's column: after a newline the column is computed fresh, not added to the old one.

### Theory questions (in your readme)

Answer three written questions from the Tokens and Scanning session in `readme.md` under a `Lexing Theory` heading (no code; graded within Part 1's rubric row):

1.  **Maximal munch, precisely.**  Your spec tokenizes `<==` as `LE` then `EQ`.  State the two rules (longest match, then rule order) that force this outcome, and give one input where the two rules would *disagree* if you applied them in the other priority.
2.  **Why keywords aren't the lexer's problem twice.**  Explain the two mechanisms that keep `iffy` one `IDENT`: rule ordering with boundary-aware patterns, versus lexing as an identifier and then reclassifying against a keyword table.  Name one cost of each.
3.  **The division of labor.**  `let 42 = x;` lexes without a single error.  In one sentence per stage, state why the lexer *must* accept it and which later pipeline stage rejects it, and say what this tells you about what a token stream does and does not promise.

---

## Part 2: Lexer Class Implementation

`lexer.py` gains a `Lexer` class and two pieces of configuration.

| Piece | Contract |
| --- | --- |
| `Lexer(source, config_path=None, error_mode="fail_fast")` | holds the token stream; no lexing happens at construction |
| `_fill()` | asks the generator for one token only when the buffer is empty |
| `peek() -> Token` | the next token, without consuming it.  Idempotent: ten calls in a row return the same token. |
| `advance() -> Token` | consume and return the next token.  After EOF, every call returns EOF again. |
| `expect(token_type) -> Token` | consume and return the next token when its type matches, else raise a located `LexError`.  A mismatch consumes nothing. |
| `decode(body) -> str` | the decoded body of a string literal |
| `load_spec(path)` | the `(name, compiled pattern)` pairs from a JSON specification file |

### The three methods, checked

The buffer is what makes `peek` idempotent and keeps `StopIteration` out of the caller's way.

```python
from lexer import Lexer
lx = Lexer("let x")
print(lx._buffer)     # nothing has been lexed yet
lx._fill()
print(lx._buffer)     # the first token
lx._fill()
print(lx._buffer)     # still the first token
```

> **Expected:** `None`, then the `LET` token twice.

```python
from lexer import Lexer
lx = Lexer("x")
print(lx.advance())   # the only real token
print(lx.advance())   # EOF
print(lx.advance())   # EOF again, never StopIteration
```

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

> **Expected:**
>
> ```text
> Token(type='LET', value='let', line=1, col=1)
> LexError: expected INT, found IDENT at line 1, col 5
> Token(type='IDENT', value='x', line=1, col=5)
> ```

**Full probe** (check that all five methods are in place):

```python
from lexer import Lexer
lx = Lexer("let x = 42;")
print(lx.peek())
print(lx.peek())      # same token again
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

> **If it fails.** Second line `IDENT`: `peek` is consuming input.  `StopIteration`: `advance` cleared the buffer after EOF.  `AttributeError` on `.type`: a method returned the buffer before filling it.

### Two consumption patterns agree

A consumer may drive the component either by peeking until EOF or by advancing until EOF.  Both must produce the same token list; this is the check the parser author relies on.

```python
from lexer import Lexer

source = "let total = x1 <= 42; # done\nprint total;"
lexer_a = Lexer(source)
lexer_b = Lexer(source)

tokens_a = []
while lexer_a.peek().type != "EOF":
    tokens_a.append(lexer_a.advance())

tokens_b = []
tok = lexer_b.advance()
while tok.type != "EOF":
    tokens_b.append(tok)
    tok = lexer_b.advance()

assert tokens_a == tokens_b, "Consumption patterns disagree!"
```

Silent run means the assertion passed (`==` works field by field because `@dataclass` wrote `__eq__`).

### String literals with escapes

Extend the STRING rule to support four escape sequences: `\"`, `\\`, `\n` (newline, ASCII 10), and `\t` (tab, ASCII 9).  A backslash plus the character after it counts as one unit inside the string, so `\"` does not end it early.

Add the fifth `Token` field for the decoded value, defaulting to `None` so every other token is still built with four arguments; only STRING sets it.

Check the rule on its own before you touch `tokenize`:

```python
import re
from lexer import TOKEN_SPEC

STRING = re.compile(dict(TOKEN_SPEC)["STRING"])   # just your STRING rule
for lexeme in [r'"no escapes"', r'"quote\"end"', r'"c:\\new"', r'""', r'"open', r'"a" "b"']:
    print(f"{lexeme:14}", bool(STRING.fullmatch(lexeme)))
```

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

`decode(body)` makes one left-to-right pass replacing each of the four escapes with the character it stands for, so `c:\\new` becomes a backslash plus the letter `n`, never a newline, and `""` decodes to `""`.

```python
from lexer import decode

for body in [r"no escapes", r"tab\there", r"line\nbreak", r"quote\"end", r"back\\slash", r"c:\\new", ""]:
    print(f"{body:14} -> '{decode(body)}'")
```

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

Then make `tokenize` set the new field to `decode` of the matched body while leaving `value` as the raw lexeme, and raise `LexError` on an unterminated string at the *opening* quote's position.  Run this self-test:

```python
from lexer import tokenize

DECODED_FIELD = "decoded"   # the name you gave the decoded-value field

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

> **If it fails.** `c:\\new` breaks across two lines: the decoder used two passes instead of one.  `False` on `"quote\"end"`: the string ended there; the escape branch is missing or sits after a branch that already accepts `\`.  Write the `r` prefix on a test source string whenever it contains a backslash, or Python turns `"\t"` into a real tab before your lexer sees it.

### JSON configuration

Move the specification out of the code.  `token_spec.json` has this shape:

```json
{
  "comment_char": "#",
  "tokens": [
    ["COMMENT",    "#[^\n]*"],
    ["WHITESPACE", "[ \t\n]+"],
    ["STRING",     "\"(?:[^\"\\\\]|\\\\.)*\""]
  ]
}
```

JSON has no raw strings, so double every regex backslash (`\.` becomes `"\\."`).  Copy every rule from `TOKEN_SPEC` in the same order.

`load_spec(path)` returns one `(name, compiled pattern)` pair per entry in `"tokens"`, in file order.  On a pattern that does not compile, raise a `LexError` naming the rule or pattern, never a bare `re.error`.

`tokenize` takes the specification as a parameter, defaulting to `COMPILED_SPEC`, and tries those rules instead of the global.  `Lexer.__init__` uses `load_spec(config_path)` when `config_path` is given and `COMPILED_SPEC` otherwise.

Check the three layers against each other:

```bash
python3 -c "import json; spec = json.load(open('token_spec.json'))['tokens']; print(len(spec), spec[0][0])"
python3 -c "from lexer import load_spec; s = load_spec('token_spec.json'); print(len(s), s[0][0], type(s[0][1]).__name__)"
python3 -c "from lexer import tokenize, load_spec; src = 'let total = x1 <= 42; # done\nprint total;'; print(list(tokenize(src, load_spec('token_spec.json'))) == list(tokenize(src)))"
```

> **Expected:** `37 COMMENT`, then `37 COMMENT Pattern`, then `True`.  Then change a pattern in a copy of the file to `"("` and confirm `load_spec` raises a `LexError` naming that pattern.

Create `token_spec_alt.json`: the same rules with `//` as the comment marker and `:=` as the assignment operator.  Rule order is still the priority, so the `EQ` rule (`:=`) sits above `COLON` or `:=` lexes as `COLON` plus an unmatched `=`.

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

---

## Part 3: Error Handling, Positions, and Test Suite

### Precise error positions

`LexError` carries `__init__(self, message, line=0, col=0, text="")`, stores `line`, `col`, and `text` (1-indexed), and renders as `LexError at line L, col C: message`.  The defaults keep the position-less errors from earlier parts on the same class.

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

### Two error modes

With `error_mode="fail_fast"` (the default), raise `LexError` on the first unrecognized character.  With `error_mode="collect_all"`, skip each bad character, record its error, then raise one `LexErrorList` holding all of them.  Add the keyword argument to both `tokenize` and `Lexer.__init__`.

`LexErrorList(errors)` is an exception keeping the list in an `errors` attribute, with a short summary message such as `2 lexical errors`.

In collect-all mode every good token still comes out in order, each bad character contributes exactly one error with its own position, lexing resumes at the very next character, and the `LexErrorList` is raised where EOF would have been yielded, only if at least one error was recorded.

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

> **If it fails.** The run hangs: the branch recorded the error but never moved the position past the bad character.  Only one error: the branch still raised instead of recording; check that `error_mode` reaches `tokenize`.

### Test suite

Build `test_lexer.py` from these cases, one test class at a time.  Each test asserts types in order and, for selected tokens, value, line, and col.  Name each method after its case.

```python
import unittest
from lexer import Lexer, LexError, LexErrorList

def types(source: str, **kwargs) -> list:   # token types for source, excluding EOF
    lx = Lexer(source, **kwargs)
    out = []
    while lx.peek().type != "EOF":
        out.append(lx.advance().type)
    return out

if __name__ == "__main__":
    unittest.main(verbosity=2)
```

Four classes, in this order:

- **`TestTokenTypes`**: one test per type in the specification.  The literals INT, FLOAT, STRING (with escape), and IDENT; every keyword; every operator and punctuation token.  For COMMENT and WHITESPACE, assert that they produce no token (`x # note` lexes to just IDENT; the newline in `x\ny` advances `line` on the second IDENT).
- **`TestMaximalMunch`**, one method per case: `iffy` yields a single IDENT, not IF plus IDENT; `whiles` a single IDENT; `<=` yields LE, not LT plus EQ; `==` yields EQEQ, not EQ plus EQ; `!=` yields NEQ, not two tokens.
- **`TestStringEscapes`**, one method per case: `"no escapes"` has decoded value `no escapes`; `"tab\there"` contains a real tab; `"line\nbreak"` contains a real newline; `"quote\"end"` contains a double quote.  Compare against the decoded field, not the raw lexeme.
- **`TestErrors`**, one method per program; five are required: a program with `@`, expecting the reported position; an unterminated string `"hello`, expecting the error at the opening quote; a `$` mid-program, expecting a mid-program position rather than line 1; a collect-all run with two errors, expecting both; and a program with a valid token right after an error, expecting recovery.  Assert on the exception's `line` and `col` attributes.

**Run the whole suite and save it.**  Check that `test_lexer.py` holds all four test classes.  Run `python3 test_lexer.py`; when everything passes, save the output with `python3 test_lexer.py > test_output.txt 2>&1` (`unittest` writes to standard error, so redirect both streams).

> **Expected:** one line per test ending in `ok`, then a summary ending in `OK`.  The number of tests is yours.

---

## The Generator-Toolchain Direction (Flex or PLY)

### What you build

This direction is optional.  It carries the same deliverables and the same rubric as the
hand-rolled route above; only the vehicle changes.

Same component, built with a lexer generator instead of a hand-rolled `re` loop.  Part 0 and Set Up apply as written, with your rule file in place of `TOKEN_SPEC`; Part 1 becomes a rule specification, Part 2 a wrapper around the generated scanner, and Part 3 applies unchanged.  You still submit a `test_lexer.py`, a `test_output.txt`, and a readme; the readme also records your toolchain versions and explains the keyword-table idiom.

### Part 1 equivalent: the rule specification

Write a Flex `.l` file (or a PLY `tokens`/`t_*` module) covering every token in the table above.  Generators resolve ties by rule order (Flex) or by definition order and pattern length (PLY), so keywords trailing `IDENT` or `<` preceding `<=` break here too.  Your specification must handle:

- **Numeric literals**: integers and floats (`[0-9]+\.[0-9]*` and `[0-9]*\.[0-9]+`), with FLOAT tried before INT.
- **String literals** in double quotes with `\"`, `\\`, `\n`, `\t` escape sequences, decoded at scan time (in Flex, store the decoded string via `strdup`; in PLY, set `t.value` to the decoded text while keeping the raw lexeme available).
- **Identifiers vs. keywords**: match `[a-zA-Z_][a-zA-Z0-9_]*` and check a keyword table, returning the keyword's own token type.  This is the generator idiom for "keywords before IDENT"; your readme must explain why the two approaches are equivalent.
- **Multi-character operators**: `<=`, `>=`, `==`, `!=` as single tokens, listed so they win over their single-character prefixes.
- **Comments and whitespace**: `#` to end of line, skipped; whitespace skipped with newlines counted (`%option yylineno` in Flex; track `t.lexer.lineno` in PLY).

The pass criteria are the same maximal-munch cases from Part 1.

### Part 2 equivalent: the component wrapper

Wrap the generated scanner's next-token function (`yylex()` in Flex, `lexer.token()` in PLY) in a `Lexer` class (PLY) or a small driver module (Flex) exposing `peek`, `advance`, and `expect` with exactly the contract above; the one-token buffer is the same idea, only the source of the next token changes.  Show the same two consumption patterns agreeing.

In place of JSON configuration, provide a second rule specification implementing the alternate dialect (`//` comments, `:=` assignment), and show the same wrapper driving both.

### Part 3 applies unchanged

Precise line and column positions on every error, the fail-fast and collect-all modes, and the full test suite, exactly as written.  In Flex, collect-all means your error rule records the offense and continues scanning rather than exiting.

### A small Flex scanner, for practice

This walkthrough scans a small language with one keyword, so you can see how a `.l` file works before you write yours; it is practice, not a deliverable.  A `.l` file has three sections separated by `%%` lines: definitions, rules, and your own C code.  Save this as `small.l` (check the tools first with `flex --version` and `gcc --version`):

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

Each rule is a pattern plus a C action: returning gives a token, not returning skips the text.  `yylex()` returns the next token's number (0 at end of input) with the lexeme in `yytext`; the last `.` rule catches anything unmatched.  Flex takes the longest match, so `<=` wins even though `"<"` comes first; on ties the earlier rule wins.  That is why one rule matches every word and the action checks the keyword.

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
> `letter` is an IDENT, because the keyword check compares the whole word.

Extend this for your scanner: add your remaining token types and rules, and the Part 2 wrapper in place of `main`.  For PLY, the [PLY tutorial]({{ site.baseurl }}/Tutorials/PLYLexerAndParser) walks through the same steps in Python.

### Where the toolchain goes next

Flex pairs with Bison (or PLY's `yacc` module); that half is out of scope here.  The Team Language Project's Interpreter route shows the two working together.

---

This assignment is 75 points and the [written problems]({{ site.baseurl }}/Assignments/LexerProblems) are 25 points: 100 in all. The problems are six paper questions, due with this assignment.

## Deliverables

Submit a ZIP with the files below.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `lexer.py` | The Lexer module, importable with no side effects | Token Specification; Lexer Implementation |
| `token_spec.json` | The default token specification, in priority order | Token Specification |
| `token_spec_alt.json` | The alternate dialect specification (`//` comments, `:=` assignment) | Token Specification; Lexer Implementation |
| `test_lexer.py` | The test suite with documented test cases | Error Handling, Positions, and Test Suite |
| `test_output.txt` | The output of running `python test_lexer.py` (all tests passing) | Error Handling, Positions, and Test Suite |
| `readme.md` | Approximately one page documenting the Lexer interface for the parser author (future you), including the TOKEN_SPEC ordering rationale, the two error modes, and the theory answers | Token Specification; Lexer Implementation |
| Part 0 answers (in `readme.md` under a `Part 0` heading) | Your hand-tokenization, the `12foo` and `==` positions, and the three patterns with the overlapping pair | Part 0: Tokens and Scanning |

**Generator-toolchain direction:** the structure is identical with the vehicle swapped.  Submit the `.l` file (plus a `Makefile` that builds the scanner from scratch) or the PLY lexer module; the default and alternate-dialect rule specifications; the wrapper exposing `peek`/`advance`/`expect`; the same test suite and `test_output.txt`; and a readme that also records your toolchain versions and explains the keyword-table idiom.

---

## Reflection Prompts

- Which scanning rule (maximal munch or priority) caused you a real bug, and how did your tests catch it?
- Which direction did you choose, and what did that choice make easier or harder than you expected?  If you took the generator toolchain: what did Flex or PLY do for you that you would otherwise have written by hand, and what did it hide that you had to recover?
- What about your lexer would you change if your language used significant indentation like Python?
- The `expect` method was designed for the parser's benefit.  Explain why the parser needs `expect` rather than just calling `advance` and checking the type afterward.

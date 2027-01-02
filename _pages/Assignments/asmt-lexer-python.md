---
layout: assignment
permalink: /Assignments/LexerPython
title: "CS374: Principles of Programming Languages - The Lexer, Hand-Rolled Python Direction"

info:
  coursenum: CS374
  points: 75
  purpose: "The hand-rolled Python pathway through the Lexer assignment: build the token specification and the Lexer class yourself on top of the re module."
  goals:
    - To write the ordered TOKEN_SPEC and its JSON configuration files
    - To implement tokenize, the Lexer class, and its two error modes
    - To build the test suite and answer the theory questions
  readings:
    - rtitle: "Python for Language Work: generators and yield, behind the tokenize generator"
      rlink: "../Tutorials/PythonForLanguageWork#generators-and-yield"
    - rtitle: "regex101 (interactive regex tester; set the Flavor to Python)"
      rlink: "https://regex101.com/"

tags:
  - lexer
  - languages
  - pipeline
---
This is the **hand-rolled Python** direction, the core path through the [Lexer assignment]({{ site.baseurl }}/Assignments/Lexer). It covers Part 1, Part 2, and Part 3 as written on this page. The shared contract, the file list, the checkpoints, the theory questions, the deliverables table, and the rubric are on the main page; this page carries the steps you write code against.

You need Python 3.10 or newer with only the standard library, your class tokenizer and its tested Regex patterns, and a terminal and an editor (see the [dev environment]({{ site.baseurl }}/Tutorials/DevEnvironment) and [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) pages if either is new to you). Make one folder (`mkdir cs374-lexer`, then `cd cs374-lexer`) and run every command from inside it.

> **Time budget.** The whole assignment carries one budget on the [main Lexer page]({{ site.baseurl }}/Assignments/Lexer); this route spends its hours in Parts 1, 2, and 3 as broken out there.

Do Part 0 from the main page first; it takes about twenty minutes on paper and the `12foo` answer comes to class.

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

Create `token_spec_alt.json`: the same rules with `//` as the comment marker and `:=` as the assignment operator.  Rule order is still the priority, so the `EQ` rule (`:=`) sits above `COLON`; without that order, `:=` would lex as `COLON` plus an unmatched `=`.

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

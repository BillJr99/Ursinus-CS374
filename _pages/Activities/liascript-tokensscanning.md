<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Tokens and Scanning: Building a Lexer

A compiler reads your program as one long stream of characters.  Its first job is to decide where one meaningful piece of text ends and the next begins, the way a spell-checker splits a sentence into words before it can flag any of them.  The program that does this job is the **lexer**, also called the scanner.  It groups characters into tokens, the smallest named units of a program: a number, a keyword, an operator.  Every later stage of the compiler works on tokens, not on characters, so nothing else can start until this step is done.

## Learning Goals

By the end of this activity, you will be able to:

- Define the structure of a token (type, lexeme, position) and explain the lexer's contract with the parser downstream
- Apply the maximal munch rule and priority ordering to resolve ambiguous tokenizations by hand and predict the output token stream for a given input string
- Implement a table-driven lexer in Python that uses an ordered token specification, a master regex, and `re.finditer` to emit a typed token stream with line and column positions
- Identify and handle lexer error conditions (illegal characters, unterminated strings) and explain why an error recovery strategy must be chosen deliberately
- Construct a token specification (TOKEN_SPEC) for a new language, ordering rules correctly to enforce keyword priority over identifier patterns

Today you build a working lexer, the first stage of your project pipeline.  It turns raw characters into a stream of typed tokens using only the regular-language tools from the *Regular Expressions* and *Finite Automata* activities.  The activity runs in four steps: what a token is, the two scanning rules (maximal munch and priority), a complete Python lexer, and finally error handling and positions.

> **Before You Begin:** This activity assumes you can:
> - Write Python classes with `__init__` and methods
> - Use Python's `re` module for regular expressions at a basic level
> - Understand what a token is (a named unit of source text like INT or IDENT)
> If any of these feel shaky, review them first.

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Think each model and question through on your own first, then talk it over with your group.  The Recorder posts your answers to the Class Activity Questions discussion board.  The Presenter reports out wherever you disagreed or found another approach.  After class, respond to the reflection prompt on your own in your notebook.

---

# Part I: Tokens and Rules

## 1.  The Lexer's Contract

A token has three parts: a type, a lexeme, and a position.  The type names the kind of thing the lexer found, such as `INT` or `IDENT`.  The lexeme is the exact text it matched.  The position says where that text sits in the source file.  Put together, `(INT, "42", line 3)` is one token.  Each token type is described by a regular expression, which is why a lexer has exactly the power of a finite automaton and no more.

The lexer's contract with the parser (the stage that comes next) has two halves.  The lexer delivers a stream of tokens.  It also absorbs everything the parser should never see: whitespace, comments, and the raggedness of raw characters.

Two rules settle every case where more than one pattern could match at the current position.  The first rule is **maximal munch**: take the longest match.  So `<=` is one token, not `<` followed by `=`, and `forty` is one identifier, not the keyword `for` followed by `ty`.  The second rule is priority: when two matches have the same length, the pattern listed first wins.  A keyword is a word the language reserves, like `if` or `while`.  An identifier is a name the programmer chose, like `count2` or `limit`.  The lexeme `if` matches both the keyword pattern and the identifier pattern at the same length.  It becomes a keyword either because keywords are listed before identifiers, or because the lexer matches it as an identifier and then looks it up in a keyword table.

---

## Model 1: Be the Lexer

Before you write any code, play the lexer yourself on one line of source text.  Walk through the text character by character and decide where each token begins and ends.  The challenge is finding token boundaries rather than interpreting the text: is `count2` one token or two, and is `>=` one token or two?  Deciding these cases by hand shows why the regex rules you write later have to be the way they are.

Tokenize by hand: `count2 = count2 + 12 >= limit`

### Critical Thinking Questions

1.  Produce the token list (type and lexeme for each).  How many tokens did you get?  Where did teams differ?
2.  Apply maximal munch to `count2`.  Why is it one identifier rather than the identifier `count` followed by the number `2`?  Which rule decides, and what identifier regex makes it so?
3.  `>=` must not become `>` then `=`.  Describe the bug a parser would face downstream if the lexer split it, and state the general principle about where to fix errors in a pipeline.
4.  Should the lexer reject `12abc`, or emit `12` then `abc` and let the parser complain?  Defend a position.  Real languages differ, and your project must choose.



# Part II: The Lexer in Code

## 2.  A Complete Tokenizer

The master-alternation trick rests on named groups, which the next cell shows on one line: a name on each alternative lets one pattern carry many alternatives and still report which one matched.  Here it becomes a real lexer: a token specification stored as data, one master pattern built from that data, and a generator that yields typed tokens with positions, plus an error path.  Positions and errors are what separate a regex demo from a lexer.  The parser needs both when it has to tell a student where their program went wrong.

This code is the seed of your Lexer assignment and of your project.

---

<!-- run: id=cs374-liascript-tokensscanning-1 viz=env -->
```python
import re
import traceback

# Two named groups: key and value, around an equals sign.
SETTING = re.compile(r"(?P<key>[A-Za-z_]\w*)\s*=\s*(?P<value>\S+)")

try:
    m = SETTING.fullmatch("port = 8080")
    print(m.group("key"), "|", m.group("value"), "|", m.lastgroup)
    print(m.groupdict())
except Exception as e:
    print(f"[tokens:named_groups] {e}")
    traceback.print_exc()
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-1) <!-- code-viz link -->
## Code Cell

A named group, `(?P<name>…)`, captures what a plain group captures and lets you read it back by name: `group("key")` reads one capture, `groupdict()` returns every capture, and `lastgroup` gives the name of the alternative that matched.


The lexer below turns the hand rules from Model 1 into Python.  It joins every token regex into one big alternation with `|`.  Python's regex engine then scans the source in a single left-to-right pass: at each position it tries the alternatives in order, takes the first one that matches, and moves on.  The order of entries in `TOKEN_SPEC` decides priority, and nothing else does.

> **Watch out!**  Whitespace is listed in `TOKEN_SPEC` as `SKIP` and is consumed without producing a token.  If you leave out the whitespace pattern, the `MISMATCH` catch-all fires on every space and buries your real error messages in noise.  Check that spaces and tabs are handled before you test with real programs.

<!-- run: id=cs374-liascript-tokensscanning-2 viz=env -->
```python
import re
from collections import namedtuple

Token = namedtuple("Token", ["type", "lexeme", "line", "col"])

# Order encodes priority: keywords before IDENT, two-char operators before one-char.
TOKEN_SPEC = [
    ("FLOAT",    r"\d+\.\d+"),
    ("INT",      r"\d+"),
    ("KEYWORD",  r"\b(if|else|while|let|print)\b"),
    ("IDENT",    r"[A-Za-z_][A-Za-z0-9_]*"),
    ("GE",       r">="), ("LE", r"<="), ("EQEQ", r"=="), ("NE", r"!="),
    ("EQ",       r"="),
    ("GT",       r">"), ("LT", r"<"),
    ("PLUS",     r"\+"), ("MINUS", r"-"), ("STAR", r"\*"), ("SLASH", r"/"),
    ("LPAREN",   r"\("), ("RPAREN", r"\)"),
    ("LBRACE",   r"\{"), ("RBRACE", r"\}"),
    ("SEMICOLON", r";"),
    ("NEWLINE",  r"\n"),
    ("SKIP",     r"[ \t]+"),
    ("COMMENT",  r"#[^\n]*"),
    ("MISMATCH", r"."),                      # anything else: a lexical error
]
MASTER = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in TOKEN_SPEC))

def tokenize(source):
    line, line_start = 1, 0
    try:
        for m in MASTER.finditer(source):
            kind, lexeme = m.lastgroup, m.group()
            col = m.start() - line_start + 1
            if kind == "NEWLINE":
                line += 1; line_start = m.end()
            elif kind in ("SKIP", "COMMENT"):
                continue
            elif kind == "MISMATCH":
                raise SyntaxError(f"line {line}, col {col}: unexpected character {lexeme!r}")
            else:
                yield Token(kind, lexeme, line, col)
    except SyntaxError:
        raise
    except Exception as e:
        print(f"[lexer:tokenize] {e}")
        import traceback; traceback.print_exc()

code = """let count2 = 0;   # initialize
while (count2 <= 10) {
    count2 = count2 + 1;
}
print count2;
"""

for tok in tokenize(code):
    print(tok)
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-2) <!-- code-viz link -->

### Reading the Code

- `TOKEN_SPEC` is an ordered list, and that order is the priority rule from Part I made executable: `KEYWORD` before `IDENT`, two-character operators before their one-character prefixes, `FLOAT` before `INT`.
- Python's alternation is *first match*, not longest match. The engine does not measure lengths, so maximal munch here comes from the order of the patterns: put `LT` before `LE` and `<=` quietly becomes two tokens.
- `m.lastgroup` names the alternative that fired. That one attribute is the whole type dispatch of the lexer.
- `col` is `m.start() - line_start + 1`, which is why the column resets at each newline. Track this yourself and error messages become actionable.
- `tokenize` is a generator: it yields one token at a time, so the parser can start before the file is scanned and a syntax error can stop the scan early.
- `MISMATCH` is last and matches `.`, so the scanner always makes progress and always has something specific to complain about.

> **Watch out!**  A helper group written as plain `(...)` is a capture too.  In `(?P<NUM>\d+(\.\d+)?)` it does no harm, because the named group closes last and `m.lastgroup` still says `NUM`.  Put the same group *after* the named one, as in `(?P<NUM>\d+)(\.\d+)?`, and `m.lastgroup` is `None`, so the token has no type.  Write helper groups as `(?:…)` and the question never comes up.


### What `yield` Does

`tokenize` has no `return` for its tokens.  It uses `yield`, which pauses the function instead of ending it.  This cell uses the same `finditer` loop as the lexer above, with prints added so that you can watch it pause.  **Before you run it, predict:** does `started` print before or after `gen exists`?

<!-- run: id=cs374-liascript-tokensscanning-3 viz=env -->
```python
import re
import traceback

def tokens(source):
    print("  started")
    for m in re.finditer(r"\w+", source):
        print(f"  found {m.group()!r}, pausing")
        yield m.group()
        print("  resumed")
    print("  finished")

try:
    gen = tokens("let x")
    print("gen exists")
    print("parser got", next(gen))
    print("parser got", next(gen))
    try:
        next(gen)
    except StopIteration:
        print("StopIteration: no tokens left")
except Exception as e:
    print(f"[tokens:yield] {e}")
    traceback.print_exc()
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-3) <!-- code-viz link -->

You should see:

```text
gen exists
  started
  found 'let', pausing
parser got let
  resumed
  found 'x', pausing
parser got x
  resumed
  finished
StopIteration: no tokens left
```

Three rules explain that output:

1. Calling `tokens("let x")` runs none of the function.  It returns a *generator object*, an iterator that waits to be asked.
2. `next(gen)` runs the function up to its next `yield`, hands back that value, and pauses there.  The local variables stay as they were, so the next `next(gen)` resumes with the scan's position intact.  A `return` would end the function and lose them.
3. When the function ends, the next `next(gen)` raises `StopIteration`.

The `for tok in tokenize(code)` loop above calls `next` for you and stops quietly at `StopIteration`.  A parser does not want a `for` loop, though, since it has to look at one token before deciding what to do.  Model 3 calls `next` directly and keeps the token in a buffer, and that is why the lexer is a generator: it scans only as far as the parser has asked.

[Generators and `yield`](https://www.billmongan.com/Ursinus-CS374/Tutorials/PythonForLanguageWork#generators-and-yield) has more to try, with a small scanner you can change and run.

### Try It Yourself

This `TOKEN_SPEC` is missing a token type your language needs.  Run the tests and
watch what a missing pattern does to a perfectly reasonable line of source.  Then add
the pattern in the right place.

<!-- run: id=cs374-liascript-tokensscanning-4 viz=env -->
```python
import re
from collections import namedtuple

Token = namedtuple("Token", ["type", "lexeme", "line", "col"])

TOKEN_SPEC = [
    ("FLOAT",    r"\d+\.\d+"),
    ("INT",      r"\d+"),
    ("KEYWORD",  r"\b(?:if|else|while|let|print)\b"),
    ("IDENT",    r"[A-Za-z_][A-Za-z0-9_]*"),
    # TODO 1: a STRING token, a double quote to the next double quote.
    #         Where must it go in this list, and why does it matter?
    ("GE", r">="), ("LE", r"<="), ("EQEQ", r"=="), ("NE", r"!="),
    ("EQ", r"="), ("GT", r">"), ("LT", r"<"),
    ("PLUS", r"\+"), ("MINUS", r"-"), ("STAR", r"\*"), ("SLASH", r"/"),
    ("LPAREN", r"\("), ("RPAREN", r"\)"),
    ("SEMICOLON", r";"), ("NEWLINE", r"\n"), ("SKIP", r"[ \t]+"),
    ("COMMENT", r"#[^\n]*"),
    ("MISMATCH", r"."),
]
MASTER = re.compile("|".join(f"(?P<{n}>{p})" for n, p in TOKEN_SPEC))

def tokenize(source):
    line, line_start = 1, 0
    for m in MASTER.finditer(source):
        kind, lexeme = m.lastgroup, m.group()
        col = m.start() - line_start + 1
        if kind == "NEWLINE":
            line += 1; line_start = m.end()
        elif kind in ("SKIP", "COMMENT"):
            continue
        elif kind == "MISMATCH":
            yield Token("ERROR", lexeme, line, col)
        else:
            yield Token(kind, lexeme, line, col)

CASES = [
    ('let x = 1;',              "the baseline: should scan cleanly"),
    ('let s = "hi there";',     "needs STRING; without it, watch it shatter"),
    ('if x != 1 print x;',      "!= must stay one token"),
    ('let n = 3.14;',           "a float is ONE number token"),
]

for src, note in CASES:
    print(f"\n{src!r}   ({note})")
    for t in tokenize(src):
        flag = "   <-- ERROR" if t.type == "ERROR" else ""
        print(f"    line {t.line} col {t.col:2}  {t.type:9} {t.lexeme!r}{flag}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-4) <!-- code-viz link -->

Expected output before your edit: the second case shatters.  It emits `ERROR '"'`,
then `IDENT 'hi'`, `IDENT 'there'`, then another `ERROR`.  After you add `STRING` in
the right place, that line is one token.  Keep this `TOKEN_SPEC`; the Lexer assignment
starts from it.

---

## Model 2: Read the Machine You Built

The lexer runs.  Now read it as a system and connect each design decision back to the theory.  You already know the code works.  The goal here is to understand why it is built the way it is, so you can change it with confidence when the rules change on your project.

### Critical Thinking Questions

5.  The master pattern joins every token regex with `|` into one alternation.  Connect this single move to Thompson's construction from the automata module: what machine, conceptually, does `finditer` run?
6.  Why must `GE` (`>=`) appear before `GT` (`>`) in the spec, given how Python's `re` alternation chooses among same-position matches?  Design the two-character experiment that proves the necessity, run it, and report.
7.  Keywords are matched with `\b(if|else|...)\b` *before* `IDENT`.  Remove the `\b` anchors mentally: what goes wrong with the identifier `iffy`?  Which scanning rule did the anchors enforce?

> **Watch out!**  Keywords must always appear *before* the general identifier pattern in your `TOKEN_SPEC`.  If `IDENT` comes first, the regex engine matches `if` as an identifier and never reaches the KEYWORD rule, because Python's `re` alternation returns the first match, not the longest.  Get this order wrong and your lexer accepts `if` as a variable name, which breaks every conditional in your language without any error message.

8.  The `MISMATCH` catch-all turns unknown characters into a `SyntaxError` with line and column.  Feed the lexer a `$` and verify the message.  Why is reporting *position* a kindness worth the bookkeeping?

Answer CTQ 6 and CTQ 7 before you run this: the same input goes through two specs that differ only in order, and through two keyword patterns that differ only in the `\b` anchors.

<!-- run: id=cs374-liascript-tokensscanning-5 viz=env -->
```python
import re
import traceback

try:
    GOOD = re.compile(r"(?P<GE>>=)|(?P<GT>>)|(?P<EQ>=)|(?P<IDENT>[A-Za-z_]\w*)|(?P<INT>\d+)|(?P<SKIP>\s+)")
    BAD  = re.compile(r"(?P<GT>>)|(?P<GE>>=)|(?P<EQ>=)|(?P<IDENT>[A-Za-z_]\w*)|(?P<INT>\d+)|(?P<SKIP>\s+)")
    for name, pat in (("GE first", GOOD), ("GT first", BAD)):
        print(name, [(m.lastgroup, m.group()) for m in pat.finditer("x >= 5") if m.lastgroup != "SKIP"])

    NOB = re.compile(r"(?P<KEYWORD>if|else|while)|(?P<IDENT>[A-Za-z_]\w*)|(?P<SKIP>\s+)")
    WB  = re.compile(r"(?P<KEYWORD>\b(?:if|else|while)\b)|(?P<IDENT>[A-Za-z_]\w*)|(?P<SKIP>\s+)")
    for name, pat in (("no \\b", NOB), ("with \\b", WB)):
        print(name, [(m.lastgroup, m.group()) for m in pat.finditer("iffy")])
except Exception as e:
    print(f"[tokens:order_priority] {e}")
    traceback.print_exc()
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-5) <!-- code-viz link -->
## Model 3: Peek/Advance Lexer Interface

The raw `tokenize()` generator is fine for printing, but a parser needs more control.  It must look at the next token before it decides whether to consume it.  A parser therefore never calls `tokenize()` directly.  It uses three operations: **peek** returns the next token without consuming it, **advance** consumes the next token and returns it, and **expect** consumes the next token and raises an error if its type is not the one the parser asked for.  The `Lexer` class below wraps the generator and buffers exactly one token to provide these three methods.  The parser will use only this interface, and the generator becomes an implementation detail.

<!-- run: id=cs374-liascript-tokensscanning-6 viz=env -->
```python
import re
from collections import namedtuple

Token = namedtuple("Token", ["type", "lexeme", "line", "col"])

TOKEN_SPEC = [
    ("FLOAT",    r"\d+\.\d+"),
    ("INT",      r"\d+"),
    ("KEYWORD",  r"\b(if|else|while|let|print)\b"),
    ("IDENT",    r"[A-Za-z_][A-Za-z0-9_]*"),
    ("GE",       r">="), ("LE", r"<="), ("EQEQ", r"=="), ("NE", r"!="),
    ("EQ",       r"="),
    ("GT",       r">"), ("LT", r"<"),
    ("PLUS",     r"\+"), ("MINUS", r"-"), ("STAR", r"\*"), ("SLASH", r"/"),
    ("LPAREN",   r"\("), ("RPAREN", r"\)"),
    ("LBRACE",   r"\{"), ("RBRACE", r"\}"),
    ("SEMICOLON", r";"),
    ("NEWLINE",  r"\n"),
    ("SKIP",     r"[ \t]+"),
    ("COMMENT",  r"#[^\n]*"),
    ("MISMATCH", r"."),
]
MASTER = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in TOKEN_SPEC))
EOF_TOKEN = Token("EOF", "", -1, -1)

def _tokenize(source):
    line, line_start = 1, 0
    for m in MASTER.finditer(source):
        kind, lexeme = m.lastgroup, m.group()
        col = m.start() - line_start + 1
        if kind == "NEWLINE":
            line += 1; line_start = m.end()
        elif kind in ("SKIP", "COMMENT"):
            continue
        elif kind == "MISMATCH":
            raise SyntaxError(f"line {line}, col {col}: unexpected {lexeme!r}")
        else:
            yield Token(kind, lexeme, line, col)

class Lexer:
    """Wraps the tokenize generator with peek/advance/expect."""

    def __init__(self, source):
        self._gen = _tokenize(source)
        self._buf = None          # one-token lookahead buffer
        self._advance_buf()       # prime the buffer

    def _advance_buf(self):
        try:
            self._buf = next(self._gen)
        except StopIteration:
            self._buf = EOF_TOKEN

    def peek(self):
        """Return the next token without consuming it."""
        return self._buf

    def advance(self):
        """Consume and return the next token."""
        tok = self._buf
        self._advance_buf()
        return tok

    def expect(self, *types):
        """Consume the next token; raise SyntaxError if its type is not in types."""
        tok = self.advance()
        if tok.type not in types:
            raise SyntaxError(
                f"line {tok.line}, col {tok.col}: "
                f"expected {types}, got {tok.type!r} ({tok.lexeme!r})"
            )
        return tok

    def at_end(self):
        return self._buf.type == "EOF"

# --- Demo: two traversal styles producing identical streams ---

source = "let x = 42 + y;"

print("=== Style 1: advance until EOF ===")
lx = Lexer(source)
while not lx.at_end():
    print(lx.advance())

print()
print("=== Style 2: peek then advance (decision before consuming) ===")
lx = Lexer(source)
while not lx.at_end():
    tok = lx.peek()
    consumed = lx.advance()
    print(f"peeked {tok.type:9} -> consumed {consumed.lexeme!r}")

print()
print("=== Style 3: expect a specific sequence ===")
lx = Lexer(source)
kw   = lx.expect("KEYWORD")
name = lx.expect("IDENT")
eq   = lx.expect("EQ")
val  = lx.expect("INT")
print(f"let-binding: {kw.lexeme} {name.lexeme} {eq.lexeme} {val.lexeme}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-6) <!-- code-viz link -->

### Critical Thinking Questions

9.  The `Lexer` class stores exactly one token in `_buf`.  Why is one token enough?  Describe a parsing situation that would require *two* tokens of lookahead and explain how you would extend `_buf` to handle it.
10. `peek()` is a pure read: it does not change the lexer's state.  Why is that guarantee important for a parser that makes decisions (for example, "is the next token a `(`?") before consuming?
11. `expect()` raises `SyntaxError` if the type does not match.  Compare this to a design where `expect()` returns `None` on mismatch instead of raising.  What does the raising version give the parser author that the silent-return version does not?

---

## Model 4: Real-World Lexer Features, String Literals

The lexer so far handles numbers, keywords, and operators.  Real programs also contain **string literals** such as `"hello world"`, and strings bring a new problem: the text inside the quotes can contain almost anything, including characters that normally end a token.  An escape sequence is a backslash followed by one character that stands for something else, such as `\"` for a quote, `\\` for a backslash, or `\n` for a newline.  A naive pattern like `"[^"]*"` stops at the first quote it sees, so it breaks on `"say \"hi\""`.  The correct pattern uses a negative lookbehind or a two-alternative trick: inside the delimiters, match either an escaped character or any character that is neither a quote nor a backslash.  This model adds that STRING pattern and then looks at what happens when a string is never closed.

<!-- run: id=cs374-liascript-tokensscanning-7 viz=env -->
```python
import re
from collections import namedtuple

Token = namedtuple("Token", ["type", "lexeme", "line", "col"])

# STRING pattern: opening quote, then zero or more of (escape-seq | safe-char), closing quote.
TOKEN_SPEC = [
    ("FLOAT",    r"\d+\.\d+"),
    ("INT",      r"\d+"),
    ("STRING",   r'"(?:[^"\\]|\\.)*"'),      # <-- new: handles escape sequences
    ("KEYWORD",  r"\b(if|else|while|let|print)\b"),
    ("IDENT",    r"[A-Za-z_][A-Za-z0-9_]*"),
    ("GE",       r">="), ("LE", r"<="), ("EQEQ", r"=="), ("NE", r"!="),
    ("EQ",       r"="),
    ("GT",       r">"), ("LT", r"<"),
    ("PLUS",     r"\+"), ("MINUS", r"-"), ("STAR", r"\*"), ("SLASH", r"/"),
    ("LPAREN",   r"\("), ("RPAREN", r"\)"),
    ("LBRACE",   r"\{"), ("RBRACE", r"\}"),
    ("SEMICOLON", r";"),
    ("NEWLINE",  r"\n"),
    ("SKIP",     r"[ \t]+"),
    ("COMMENT",  r"#[^\n]*"),
    ("MISMATCH", r"."),
]
MASTER = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in TOKEN_SPEC))

def tokenize(source):
    line, line_start = 1, 0
    for m in MASTER.finditer(source):
        kind, lexeme = m.lastgroup, m.group()
        col = m.start() - line_start + 1
        if kind == "NEWLINE":
            line += 1; line_start = m.end()
        elif kind in ("SKIP", "COMMENT"):
            continue
        elif kind == "MISMATCH":
            raise SyntaxError(f"line {line}, col {col}: unexpected {lexeme!r}")
        else:
            yield Token(kind, lexeme, line, col)

ESCAPES = {'"': '"', "\\": "\\", "n": "\n", "t": "\t"}

def unescape(raw):
    """Strip surrounding quotes and decode escapes in ONE left-to-right pass."""
    body = raw[1:-1]
    return re.sub(r"\\(.)", lambda m: ESCAPES.get(m.group(1), m.group(0)), body)

program = r'''
let greeting = "hello, world";
let escaped  = "say \"hi\" now";
let newlines = "line1\nline2";
print greeting;
'''

print("=== All tokens ===")
for tok in tokenize(program):
    print(tok)

print()
print("=== String values after unescaping ===")
for tok in tokenize(program):
    if tok.type == "STRING":
        print(f"  raw:       {tok.lexeme}")
        print(f"  unescaped: {unescape(tok.lexeme)!r}")

print()
print("=== One pass versus chained replace on c:\\\\new ===")
try:
    path = r'"c:\\new"'
    print("one pass:       ", repr(unescape(path)))
    print("chained replace:", repr(path[1:-1].replace("\\\\", "\\").replace("\\n", "\n")))
except Exception as e:
    print(f"[tokens:unescape] {e}")
    import traceback; traceback.print_exc()

print()
print("=== What happens with an unterminated string? ===")
bad = 'let x = "oops;'
try:
    tokens = list(tokenize(bad))
    print("Tokens produced:", tokens)
except SyntaxError as e:
    print(f"SyntaxError: {e}")
    print("No STRING pattern matched, so the quote fell through to MISMATCH:")
    print("the error names a stray character, not an unterminated string.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-7) <!-- code-viz link -->

You should see:

```text
=== All tokens ===
Token(type='KEYWORD', lexeme='let', line=2, col=1)
Token(type='IDENT', lexeme='greeting', line=2, col=5)
Token(type='EQ', lexeme='=', line=2, col=14)
Token(type='STRING', lexeme='"hello, world"', line=2, col=16)
Token(type='SEMICOLON', lexeme=';', line=2, col=30)
Token(type='KEYWORD', lexeme='let', line=3, col=1)
Token(type='IDENT', lexeme='escaped', line=3, col=5)
Token(type='EQ', lexeme='=', line=3, col=14)
Token(type='STRING', lexeme='"say \\"hi\\" now"', line=3, col=16)
Token(type='SEMICOLON', lexeme=';', line=3, col=32)
Token(type='KEYWORD', lexeme='let', line=4, col=1)
Token(type='IDENT', lexeme='newlines', line=4, col=5)
Token(type='EQ', lexeme='=', line=4, col=14)
Token(type='STRING', lexeme='"line1\\nline2"', line=4, col=16)
Token(type='SEMICOLON', lexeme=';', line=4, col=30)
Token(type='KEYWORD', lexeme='print', line=5, col=1)
Token(type='IDENT', lexeme='greeting', line=5, col=7)
Token(type='SEMICOLON', lexeme=';', line=5, col=15)

=== String values after unescaping ===
  raw:       "hello, world"
  unescaped: 'hello, world'
  raw:       "say \"hi\" now"
  unescaped: 'say "hi" now'
  raw:       "line1\nline2"
  unescaped: 'line1\nline2'

=== One pass versus chained replace on c:\\new ===
one pass:        'c:\\new'
chained replace: 'c:\new'

=== What happens with an unterminated string? ===
SyntaxError: line 1, col 9: unexpected '"'
No STRING pattern matched, so the quote fell through to MISMATCH:
the error names a stray character, not an unterminated string.
```

> **Watch out!**  The chained version is not wrong because of a typo.  Its first `replace` turns `\\` into one real backslash, and its second `replace` then reads that new backslash, plus the `n` after it, as the start of `\n`.  One replacement fed the next.  The one-pass `re.sub` consumes each backslash together with the character after it, so nothing it produces is ever scanned again.  When you read the output, remember that `repr` shows a real backslash doubled.  So `'c:\\new'` is `c`, `:`, one backslash, then `new`, which is correct, while `'c:\new'` holds a real newline character.

### Critical Thinking Questions

12.  The STRING pattern is `"(?:[^"\\]|\\.)*"`.  The two alternatives inside the group are `[^"\\]` (any char except quote or backslash) and `\\.` (backslash followed by any char).  Explain in your own words why both alternatives are needed: what string would fail if only the first alternative existed?
13.  Run the unterminated-string test.  The lexer does raise, but at the stray quote and with a generic message, because the quote fell through to `MISMATCH`.  Propose a pattern change or post-processing step that would detect an unterminated string and report it as one, with line and column.
14. `unescape()` processes `\"`, `\\`, `\n`, and `\t`.  List two other escape sequences that a production language would need, and describe any ordering constraint that matters when applying multiple replacements.  A single `re.sub` pass, as in the cell above, avoids the ordering problem entirely.

---

**In-class work stops here.**  Parts I and II are the class.  The at-home build that feeds the Lexer assignment is now the [Build the Lexer](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning-build.md) and [Specs, Tests and the Contract](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning-spec.md) practice decks, with the [PLY, Lexer and Parser](https://www.billmongan.com/Ursinus-CS374/Tutorials/PLYLexerAndParser) tutorial beside them.

# Going Further (at home)

Build the lexer yourself with [PLY, Lexer and Parser](https://www.billmongan.com/Ursinus-CS374/Tutorials/PLYLexerAndParser), or study the regex and dataclass tools in [Python for Language Work](https://www.billmongan.com/Ursinus-CS374/Tutorials/PythonForLanguageWork#a-lexers-tools). The Lexer assignment carries the full contract and test suite.


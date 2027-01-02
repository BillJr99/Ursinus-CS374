<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning-build.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Tokens and Scanning: Build the Lexer, Steps 1 to 18

This deck goes with the in-class [Tokens and Scanning](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning.md) slides.  Work through it after class, at your own pace: turn the demo tokenizer into a component, one build step at a time, from the `Token` type through string escapes and decoded text.  The Lexer assignment builds on these steps.

# Part III: Hardening and Handoff (at home)

## 3.  From Demo to Component

Your assignment turns this lexer into a component that your team's language will import unchanged.  It adds string literals with escapes, token specifications loaded from JSON, a `peek`/`advance` interface for the parser, and a test suite.  The interface matters as much as the code.  The parser you write later in the course will call `peek()` to look at the next token without consuming it and `advance()` to consume it, and nothing else.

The parser asks the lexer for the next token and receives `Token(INT, "12", 4, 7)`.  The information the parser will use for its *grammar* decisions is:

[(X)] The type INT; the lexeme and position ride along for evaluation and error messages
[( )] The lexeme "12" alone
[( )] The line number, to enforce indentation
[( )] All fields equally, at every decision

### Build It Yourself: How the Steps Work

The in-class demos each ran in their own box, and each box started over.  A component cannot work that way, so from here on you build one real set of files on your own machine.  Each step below adds one small piece, you type that piece in, and you run one check before you move on.  When you finish, you have a working lexer that you wrote: `lexer.py`, `token_spec.json`, `token_spec_alt.json`, and `test_lexer.py`.  These are the code files the Lexer assignment asks for, so you are building your assignment as you go.

Make a folder for the work and run every command from inside it:

```bash
mkdir cs374-lexer
cd cs374-lexer
```

How to read each step: the first comment in a code block is a direction, not code, so do not type it.  A blank such as `____1____` is yours to work out; compare it with **Lexer Build: Blanks** in the Answer Key.  These blocks have no run button: they depend on the file you have built so far, so run the commands in your terminal.  `scratch.py` is for checks only, and you do not submit it.  Stop when a check does not match: each one tests only what its step added, so the bug is almost always in the lines you just typed.

Your component uses the assignment's names, so a few things change from the Part II demo:

| Part II demo | Your component | Why it changes |
|--------------|----------------|----------------|
| `Token` namedtuple with a `lexeme` field | `Token` dataclass with a `value` field | The Lexer assignment's tokens use `value` |
| One `KEYWORD` type | One type per keyword, such as `IF` and `LET` | The parser can ask for `expect("LET")` directly |
| `NE`, `SKIP`, `NEWLINE`, `MISMATCH` | `NEQ`, `WHITESPACE`, and no catch-all rule | Whitespace absorbs newlines, and no rule matching at all is now the error case |
| A master pattern and `finditer` | A loop that tries each rule with `.match(source, pos)` | The loop can name a broken rule in a JSON file and can resume after a bad character |

The demo's ideas all carry over: rule order is priority, a generator yields the tokens, and one buffered token gives you lookahead.

### Build Step 1: The Token

A token is one labeled piece of source text and where it came from.  Part II used a namedtuple.  Here you use a dataclass, because the next assignments read its fields by name and because it gives you a printout and an `==` for free.  You use `json` and `Optional` in later steps, so you can leave them in the imports now.

```python
# lexer.py: start the file with these lines
import json
import re
from dataclasses import dataclass
from typing import Iterator, Optional


@dataclass(frozen=True)
class Token:
    type: str    # the rule name, such as "IDENT"
    value: str   # the raw lexeme, exactly as it appears in the source
    line: int    # 1-indexed line of the first character
    col: int     # 1-indexed column of the first character
```

Check it.

```python
# scratch.py
from lexer import Token

a = Token("INT", "42", 1, 5)
print(a)
print(a == Token("INT", "42", 1, 5), a.type, a.col)
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
Token(type='INT', value='42', line=1, col=5)
True INT 5
```

15. `frozen=True` makes a token read-only.  Add `a.col = 9` to `scratch.py` and predict what happens before you run it.  `peek()` will hand the same token object to every caller who asks.  Why does that make read-only tokens a good idea?

### Build Step 2: The First Six Rules

Let's start small.  With six rules you can lex `let x = 42;`, and every later rule is one more line in this list.  `(?!\w)` means "not followed by a letter, digit, or underscore."  It does the same job here as the trailing `\b` from CTQ 7.  The `\r` in `WHITESPACE` lets you lex a file saved with Windows line endings.

```python
# lexer.py: add at the end of the file
TOKEN_SPEC = [
    ("WHITESPACE", r"[ \t\r\n]+"),
    ("INT",        r"\d+"),
    ("LET",        r"let(?!\w)"),
    ("IDENT",      r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("EQ",         r"="),
    ("SEMICOLON",  r";"),
]

# One (name, compiled pattern) pair per rule, in the same order.
____1____
```

Check it.

```python
# scratch.py
from lexer import TOKEN_SPEC, COMPILED_SPEC

print(len(COMPILED_SPEC), COMPILED_SPEC[2][0])
LET = COMPILED_SPEC[2][1]
print(LET.match("let x"))
print(LET.match("lets x"))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
6 LET
<re.Match object; span=(0, 3), match='let'>
None
```

16. Model 2's keyword pattern put `\b` on both ends of the keyword.  This rule guards only the end.  Why can it leave off the front?  Think about where `.match(source, pos)` starts and what the previous token already consumed.

### Build Step 3: Track the Line and Column

Part II kept a `line_start` variable and handled newlines as tokens of their own.  Now one `WHITESPACE` match can hold several newlines, so you need a helper that takes any matched text and works out where the next token starts.  Suppose the text is a newline and then two spaces.  The next token sits in column 3 of the new line, after the spaces in columns 1 and 2.

```python
# lexer.py: add at the end of the file
def advance_position(text: str, line: int, col: int) -> tuple[int, int]:
    """Return the (line, col) just past text, given that text starts at (line, col)."""
    newlines = text.count("\n")
    if newlines == 0:
        return line, col + len(text)
    # The new column counts the characters after the LAST newline, plus one.
    return line + newlines, ____2____
```

Check it.

```python
# scratch.py
from lexer import advance_position as a

print(a("let", 1, 1), a("\n  ", 1, 4), a("x\ny\n", 2, 3))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
(1, 4) (2, 3) (4, 1)
```

17. This helper must also run for text the lexer skips, such as whitespace and comments.  What goes wrong in your error messages if it runs only for tokens you yield?

### Build Step 4: Find the First Rule That Matches

This helper is the priority rule from Part I, written as a loop.  It stops at the first rule that matches, so list order decides.  The earlier `finditer` demo did this inside one big alternation, and now you can see it happen.

```python
# lexer.py: add at the end of the file
def match_rule(spec, source: str, pos: int):
    """Return (name, match) for the FIRST rule in spec that matches at pos, or None."""
    for name, pattern in spec:
        m = pattern.match(source, pos)
        if m and m.end() > pos:
            return name, m
    return None
```

Check it.

```python
# scratch.py
from lexer import match_rule, COMPILED_SPEC as S

name, m = match_rule(S, "let x", 0)
print(name, repr(m.group()), m.end())
print(match_rule(S, "let x", 3)[0])
print(match_rule(S, "@", 0))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
LET 'let' 3
WHITESPACE
None
```

18. Look at `m.end() > pos`.  Your own rules never match empty text, but a JSON file can hold any pattern, and you load those in a later step.  Suppose a rule's pattern is `a*` and the next character is `b`.  What would the lexer do without this test?

### Build Step 5: An Error That Knows Where It Happened

The Part II lexer raised a `SyntaxError` with the position folded into its message.  A parser or a test that wants the column would have to pick it back out of a string.  Here the error stores its facts as attributes and builds the message from them.  The defaults let an error with no position, such as a broken JSON file, use the same class.

```python
# lexer.py: add just above the line with `TOKEN_SPEC = [`
class LexError(Exception):
    """A lexical error, with its position in the source."""

    def __init__(self, message: str, line: int = 0, col: int = 0, text: str = ""):
        self.message = message
        self.line = line
        self.col = col
        self.text = text
        super().__init__(message)

    def __str__(self) -> str:
        return ____3____
```

Your message must read `LexError at line L, col C: message`, with the stored values in place of `L`, `C`, and `message`.  Check it.

```python
# scratch.py
from lexer import LexError

e = LexError("unexpected character '@'", 3, 7, "@")
print(e)
print(e.line, e.col, repr(e.text))
print(LexError("no position"))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
LexError at line 3, col 7: unexpected character '@'
3 7 '@'
LexError at line 0, col 0: no position
```

19. Suppose an interpreter prints `Lexical error at line L, col C: <message>`.  Which attributes does it read to build that line, and what would it have to do if `LexError` held only one formatted string?

### Build Step 6: Scan One Token

Now put the helpers to work at a single position.  `scan_one` asks `match_rule` for a rule, turns no match into a `LexError`, and decides whether the text becomes a token.  It always hands back the text it consumed, because the caller must move past skipped text too.

```python
# lexer.py: add at the end of the file
SKIPPED = {"COMMENT", "WHITESPACE"}


def scan_one(spec, source: str, pos: int, line: int, col: int):
    """Return (text consumed at pos, Token or None if that text is skipped)."""
    found = match_rule(spec, source, pos)
    if found is None:
        ch = source[pos]
        raise LexError(f"unexpected character {ch!r}", line, col, ch)
    name, m = found
    text = m.group()
    if name in SKIPPED:
        return text, None
    return text, Token(name, text, line, col)
```

Check it.

```python
# scratch.py
from lexer import scan_one, COMPILED_SPEC as S, LexError

print(scan_one(S, "let x", 0, 1, 1))
print(scan_one(S, "let x", 3, 1, 4))
try:
    scan_one(S, "let @", 4, 1, 5)
except LexError as e:
    print(e)
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
('let', Token(type='LET', value='let', line=1, col=1))
(' ', None)
LexError at line 1, col 5: unexpected character '@'
```

20. Part II ended its spec with a `MISMATCH` rule that matched any character.  What did you gain by removing that rule and treating "no rule matched" as the error?  Think about what happens when someone loads a JSON spec and forgets the catch-all.

### Build Step 7: The tokenize Generator

The generator is short because the helpers hold the hard parts.  It starts at line 1, column 1, scans one piece at a time, and ends with an `EOF` token placed just past the last character.  Each `yield` hands one token to the caller and pauses, as you saw in What `yield` Does, so the function's `pos`, `line`, and `col` are still there when the caller asks for the next one.  Printing stays in `scratch.py`, so importing `lexer.py` runs nothing.

```python
# lexer.py: add at the end of the file
def tokenize(source: str) -> Iterator[Token]:
    """Yield one Token per lexeme in source, then one EOF token."""
    pos, line, col = 0, 1, 1
    while pos < len(source):
        text, tok = scan_one(COMPILED_SPEC, source, pos, line, col)
        if tok is not None:
            yield tok
        pos += len(text)
        ____4____
    yield Token("EOF", "", line, col)
```

Check it.

```python
# scratch.py
from lexer import tokenize

for tok in tokenize("let x = 42;"):
    print(tok)
print([t.type for t in tokenize("lets")])
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
Token(type='LET', value='let', line=1, col=1)
Token(type='IDENT', value='x', line=1, col=5)
Token(type='EQ', value='=', line=1, col=7)
Token(type='INT', value='42', line=1, col=9)
Token(type='SEMICOLON', value=';', line=1, col=11)
Token(type='EOF', value='', line=1, col=12)
['IDENT', 'EOF']
```

21. The generator yields before it updates `line` and `col`.  Swap those two steps in your head.  What would `LET` report as its column, and why?

### Build Step 8: Every Keyword

Let's grow the table.  The Lexer assignment requires `IF`, `ELSE`, `WHILE`, `LET`, `PRINT`, `TRUE`, `FALSE`, `AND`, `OR`, `NOT`, and `FUN`.  A language with loops also wants `BREAK` and `CONTINUE`, so you add those now.  Each keyword gets its own type and its own boundary check, and every one of them goes above `IDENT`.  You already have `LET`.  Two more are shown here, and Blank 5 stands for the other ten.

```python
# lexer.py: add just above the line with `("IDENT",`
    ("IF",         r"if(?!\w)"),
    ("ELSE",       r"else(?!\w)"),
    ____5____
```

Check it.

```python
# scratch.py
from lexer import tokenize

src = "if else while let print true false and or not fun break continue"
print(" ".join(t.type for t in tokenize(src)))
for word in ["iffy", "whiles", "notable", "lets", "continued"]:
    print(word, [t.type for t in tokenize(word)])
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
IF ELSE WHILE LET PRINT TRUE FALSE AND OR NOT FUN BREAK CONTINUE EOF
iffy ['IDENT', 'EOF']
whiles ['IDENT', 'EOF']
notable ['IDENT', 'EOF']
lets ['IDENT', 'EOF']
continued ['IDENT', 'EOF']
```

22. Suppose you kept Part II's single `KEYWORD` type.  What would the parser have to do with each keyword token that `expect("LET")` lets it skip?

<!-- run: id=cs374-liascript-tokensscanning-9 viz=env -->
```python
("WHILE",      r"while(?!\w)"),
("PRINT",      r"print(?!\w)"),
("TRUE",       r"true(?!\w)"),
("FALSE",      r"false(?!\w)"),
("AND",        r"and(?!\w)"),
("OR",         r"or(?!\w)"),
("NOT",        r"not(?!\w)"),
("FUN",        r"fun(?!\w)"),
("BREAK",      r"break(?!\w)"),
("CONTINUE",   r"continue(?!\w)"),
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-tokensscanning-9) <!-- code-viz link -->

### Build Step 9: Two-Character Operators

Python's alternation and your loop both take the first rule that matches, so a longer operator must come before any shorter operator it starts with.  These five go above `EQ`, and the next step adds the one-character operators below them.  Blank 6 stands for the rules for `!=` and `->`, named `NEQ` and `ARROW`.

```python
# lexer.py: add just above the line with `("EQ",`
    ("LE",         r"<="),
    ("GE",         r">="),
    ("EQEQ",       r"=="),
    ____6____
```

Check it.

```python
# scratch.py
from lexer import tokenize

print(" ".join(t.type for t in tokenize("<= >= == != ->")))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
LE GE EQEQ NEQ ARROW EOF
```

23. CTQ 6 had you test `GE` against `GT`.  Name every other pair of operators in the Lexer assignment's table where the order of the two rules can change the result.  You should find five pairs in all, counting `GE` and `GT`.

### Build Step 10: One-Character Operators and Punctuation

This step finishes the operators.  Six of these characters mean something in a regex, so they need a backslash: `+`, `*`, `(`, `)`, `{`, and `}`.  `COLON` carries type annotations such as `let x: Num = 42;`, `COMMA` separates parameters and arguments, and `BANG` is the Parser grammar's other negation.  Blank 7 stands for `STAR`.  Blank 8 stands for the four bracket rules, `LPAREN`, `RPAREN`, `LBRACE`, and `RBRACE`.

```python
# lexer.py: add just above the line with `("SEMICOLON",`
    ("LT",         r"<"),
    ("GT",         r">"),
    ("BANG",       r"!"),
    ("PLUS",       r"\+"),
    ("MINUS",      r"-"),
    ____7____
    ("SLASH",      r"/"),
    ____8____
    ("COLON",      r":"),
    ("COMMA",      r","),
```

Check it.

```python
# scratch.py
from lexer import tokenize

src = "fun f(a: Num, b: Num) -> Num { print !a + -b * (a / b); }"
print(" ".join(t.type for t in tokenize(src)))
for op in ["<=", "==", "->", "!="]:
    print(op, [t.type for t in tokenize(op)])
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
FUN IDENT LPAREN IDENT COLON IDENT COMMA IDENT COLON IDENT RPAREN ARROW IDENT LBRACE PRINT BANG IDENT PLUS MINUS IDENT STAR LPAREN IDENT SLASH IDENT RPAREN SEMICOLON RBRACE EOF
<= ['LE', 'EOF']
== ['EQEQ', 'EOF']
-> ['ARROW', 'EOF']
!= ['NEQ', 'EOF']
```

24. Move your `ARROW` rule below `MINUS` for a moment and predict what `->` prints.  Run it to confirm, and then move the rule back.  What would a parser see at a return-type annotation if you had shipped that order?

### Build Step 11: Comments and Floats

`COMMENT` goes first, so it sits at the top of the table as the assignment shows it.  `FLOAT` goes above `INT` for the reason Part II gave: listed after it, `3.14` would lex as `INT 3` and leave `.14` behind.  This time you write `FLOAT` yourself, as digits, a literal dot, and digits.

```python
# lexer.py: add just above the line with `("WHITESPACE",`
    ("COMMENT",    r"#[^\n]*"),
```

Then:

```python
# lexer.py: add just above the line with `("INT",`
    ____9____
```

Check it.  The table now has 38 rules.  The one still missing is `STRING`.

```python
# scratch.py
from lexer import tokenize, TOKEN_SPEC

print(len(TOKEN_SPEC), TOKEN_SPEC[0][0])
src = "# a comment\nlet pi = 3.14; # trailing\nprint pi;"
for t in tokenize(src):
    print(t.type, repr(t.value), t.line, t.col)
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
38 COMMENT
LET 'let' 2 1
IDENT 'pi' 2 5
EQ '=' 2 8
FLOAT '3.14' 2 10
SEMICOLON ';' 2 14
PRINT 'print' 3 1
IDENT 'pi' 3 7
SEMICOLON ';' 3 9
EOF '' 3 10
```

25. Your `FLOAT` needs digits on both sides of the dot.  What does your lexer do with `3.` and with `.5`?  Try both, and say whether you would keep that behavior for your language.

### Build Step 12: The Lexer Class, from Model 3

Model 3 gave you the idea: wrap the generator, buffer one token, and let the parser use `peek`, `advance`, and `expect`.  Three changes for the assignment's contract: the buffer fills on demand (`None` means empty, so Model 3's refill-after-consume is gone), `EOF` comes from the generator rather than a fixed token, and `expect` takes one type and consumes nothing on a mismatch.  You write `expect` in Build Step 14.  `at_end` goes away: `peek().type == "EOF"` says the same thing.

```python
# lexer.py: add at the end of the file
class Lexer:
    """One token of lookahead over tokenize: peek, advance, and expect."""

    def __init__(self, source: str):
        self._tokens = tokenize(source)   # nothing is lexed yet
        self._buffer = None               # None means empty

    def _fill(self) -> None:
        if self._buffer is None:
            ____10____

    def peek(self) -> Token:
        self._fill()
        return self._buffer
```

Check it.  The first line reaches into `_buffer` only to watch it work.  The parser never will.

```python
# scratch.py
from lexer import Lexer

lx = Lexer("let x")
print(lx._buffer)
print(lx.peek())
print(lx.peek())
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
None
Token(type='LET', value='let', line=1, col=1)
Token(type='LET', value='let', line=1, col=1)
```

26. Take the source `let @` and Model 3's refill-after-consume design.  The parser calls `advance()` to get `let`.  What happens, and why is that the wrong moment to report the `@`?  What does filling on demand change?

### Build Step 13: Advance, and EOF Forever

`advance` hands over the buffered token and empties the buffer.  There is one edge case to get right.  The generator yields `EOF` last and then stops.  If you empty the buffer after `EOF`, the next `_fill` calls `next` on a finished generator, and Python raises `StopIteration`.  The contract says `peek` and `advance` return `EOF` forever, so `EOF` stays in the buffer for good.

```python
# lexer.py: add at the end of the file

    def advance(self) -> Token:
        self._fill()
        tok = self._buffer
        # Empty the buffer, unless this token is EOF.
        ____11____
        return tok
```

Check it.

```python
# scratch.py
from lexer import Lexer

lx = Lexer("x")
print(lx.advance())
print(lx.advance())
print(lx.advance())
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
Token(type='IDENT', value='x', line=1, col=1)
Token(type='EOF', value='', line=1, col=2)
Token(type='EOF', value='', line=1, col=2)
```

27. CTQ 10 asked why `peek` must be a pure read.  Now look at `_fill`, which `peek` calls and which changes `_buffer`.  In what sense is `peek` still a pure read from the parser's point of view?

### Build Step 14: Expect

Model 3's `expect` advanced first and then checked the type, so a mismatch had already consumed the token.  The contract asks for the opposite order: look first, and consume only on a match.  It raises a `LexError` that names the expected type, the found type, and the position.  Blank 12 is the mismatch check, and it is yours to write.

```python
# lexer.py: add at the end of the file

    def expect(self, token_type: str) -> Token:
        """Consume and return the next token if its type matches; otherwise raise."""
        tok = self.peek()
        ____12____
        return self.advance()
```

Check it.  Word your message the same way as the output below, because a later test reads it.

```python
# scratch.py
from lexer import Lexer, LexError

lx = Lexer("let x")
print(lx.expect("LET"))
try:
    lx.expect("INT")
except LexError as e:
    print(e)
print(lx.peek())
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
Token(type='LET', value='let', line=1, col=1)
LexError at line 1, col 5: expected INT, found IDENT
Token(type='IDENT', value='x', line=1, col=5)
```

That completes the contract.  A parser can now run on your lexer for any program without string literals.

28. CTQ 11 compared raising to returning `None`.  Here is a different comparison: why does it help a parser's error message if a failed `expect` leaves the token in place?

### Build Step 15: The STRING Rule

Model 4's pattern accepts a raw newline in its first alternative, so a forgotten closing quote swallows the following lines up to the next quote.  Start from it and add `\n` to the characters that alternative excludes.  Write the rule as a raw string in single quotes, because the pattern holds double quotes.

```python
# lexer.py: add just above the line with `("FLOAT",`
    ____13____
```

Check it on its own, before `tokenize` does anything new with it.  `True` means the text is one whole literal.

```python
# scratch.py
import re
from lexer import TOKEN_SPEC

STRING = re.compile(dict(TOKEN_SPEC)["STRING"])
for lexeme in [r'"no escapes"', r'"quote\"end"', r'"c:\\new"', r'""', r'"open', r'"a" "b"', '"a\nb"']:
    print(f"{lexeme!r:18}", bool(STRING.fullmatch(lexeme)))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
'"no escapes"'     True
'"quote\\"end"'    True
'"c:\\\\new"'      True
'""'               True
'"open'            False
'"a" "b"'          False
'"a\nb"'           False
```

29. CTQ 12 explained why the pattern needs both alternatives.  Now take the source `let a = "open` and, on the next line, `let b = "x";`.  With Model 4's pattern, which text becomes the `STRING` token, and where would the programmer's first error message point?

### Build Step 16: Decode the Escapes

The token keeps the raw lexeme in `value`; your program wants the text the literal stands for.  Model 4's `unescape` does that in one left-to-right `re.sub` pass, and its Watch Out showed why one pass is right.  Your change: Model 4 left an unknown escape as written, so `\q` passes silently.  Here it raises a `LexError`.  `decode` takes the body, the text between the quotes, and the position of the opening quote.

```python
# lexer.py: add just above the line with `SKIPPED = `
ESCAPES = {'"': '"', "\\": "\\", "n": "\n", "t": "\t"}


def decode(body: str, line: int = 0, col: int = 0) -> str:
    """Resolve the escapes in a string body in one left-to-right pass."""

    def replace(m):
        if m.group(1) not in ESCAPES:
            message = f"unsupported escape sequence \\{m.group(1)} in string literal"
            raise LexError(message, line, col, f'"{body}"')
        ____14____

    return re.sub(r"\\(.)", replace, body)
```

Check it.  `repr` shows a real tab as `\t`, a real newline as `\n`, and one real backslash as `\\`.

```python
# scratch.py
from lexer import decode, LexError

for body in [r"no escapes", r"tab\there", r"line\nbreak", r"quote\"end", r"c:\\new", ""]:
    print(f"{body:12} -> {decode(body)!r}")
try:
    decode(r"bad\qescape", 2, 9)
except LexError as e:
    print(e)
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
no escapes   -> 'no escapes'
tab\there    -> 'tab\there'
line\nbreak  -> 'line\nbreak'
quote\"end   -> 'quote"end'
c:\\new      -> 'c:\\new'
             -> ''
LexError at line 2, col 9: unsupported escape sequence \q in string literal
```

30. `decode` is a pure function of its input, and only `tokenize` will call it for real.  Why check it on its own first?  What would a wrong answer on the `c:\\new` line tell you that a wrong token from `tokenize` could not?

### Build Step 17: Put the Decoded Text on the Token

Two small edits connect the pieces.  `Token` gains a fifth field that only `STRING` tokens set.  Its default of `None` means every other token is still built with four arguments.  Then `scan_one` fills it in, passing the body without its quotes.  Every token now prints with `decoded=None` at the end, unless it is a string.

```python
# lexer.py: add just below the line with `1-indexed column`
    decoded: Optional[str] = None   # the resolved text, on STRING tokens only
```

Then:

```python
# lexer.py: replace the line with `return text, Token(name, text, line, col)`
    if name == "STRING":
        return text, Token(name, text, line, col, ____15____)
    return text, Token(name, text, line, col)
```

Check it.

```python
# scratch.py
from lexer import tokenize

tok = next(tokenize(r'"hello\nworld" after'))
print(tok)
print(len(tok.value), len(tok.decoded))
print(tok.decoded)
print(next(tokenize("after")))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
Token(type='STRING', value='"hello\\nworld"', line=1, col=1, decoded='hello\nworld')
14 11
hello
world
Token(type='IDENT', value='after', line=1, col=1, decoded=None)
```

31. A parser builds its `Str` node from `tok.decoded`, not from `tok.value`.  What would end up inside your string values if it used `tok.value`?  Then name one use for `tok.value` on a string token.

### Build Step 18: Unterminated Strings

Run `let s = "open;` through your lexer right now and you get `unexpected character '"'`.  That is the right place but the wrong message, the same weakness you saw in Model 4 and CTQ 13.  No rule matches a quote that never closes, so the new check goes in the "no rule matched" branch.  There a quote at the current position can only mean one thing.  The error's `text` holds the unterminated lexeme, from the quote to the end of its line.

```python
# lexer.py: replace the line with `raise LexError(f"unexpected character {ch!r}", line, col, ch)`
        if ch == '"':
            lexeme = source[pos:].split("\n")[0]
            ____16____
        raise LexError(f"unexpected character {ch!r}", line, col, ch)
```

Your message must include the words `unterminated string`.  Check it.

```python
# scratch.py
from lexer import tokenize, LexError

for src in ['let s = "open;', 'let a = 1;\nlet s = "open\nlet b = 2;', "let c @ 3;"]:
    try:
        list(tokenize(src))
    except LexError as e:
        print(e, "|", repr(e.text))
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
LexError at line 1, col 9: unterminated string literal | '"open;'
LexError at line 2, col 9: unterminated string literal | '"open'
LexError at line 1, col 7: unexpected character '@' | '@'
```

32. The error points at the opening quote, not at the end of the line where the lexer gave up.  Why is the opening quote more useful to the person fixing the program?

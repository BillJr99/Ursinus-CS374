<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning-spec.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Tokens and Scanning: Specs, Tests and the Contract

This deck goes with the in-class [Tokens and Scanning](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning.md) slides and the [build deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-tokensscanning-build.md).  Work through it after class, at your own pace: move the rules to JSON, load a spec, the alternate dialect, error modes, the test frame, maximal munch, the contract, and the finished answer key.

### Build Step 19: Move the Rules to JSON

So far your rules live in Python.  The assignment also wants them in a file, so a new dialect means a new file rather than new code.  The shape is `{"comment_char": "#", "tokens": [[name, pattern], ...]}`; JSON has no raw strings, so every backslash doubles.  A short script writes the file from your `TOKEN_SPEC`, so you never retype 39 rules.

```python
# make_spec.py: start the file with these lines
import json

from lexer import TOKEN_SPEC


def write_spec(path, comment_char, rules):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"comment_char": comment_char, "tokens": rules}, f, indent=2)


write_spec("token_spec.json", "#", TOKEN_SPEC)
```

Check it.  The last two lines of output are the `STRING` and `FLOAT` patterns as the file stores them.

```python
# scratch.py
import json

with open("token_spec.json", encoding="utf-8") as f:
    config = json.load(f)
print(len(config["tokens"]), config["tokens"][0][0], config["comment_char"])
with open("token_spec.json", encoding="utf-8") as f:
    for row in f:
        if "\\." in row:
            print(row.strip())
```

Run it:

```bash
python3 make_spec.py
python3 scratch.py
```

You should see:

```text
39 COMMENT #
"\"(?:[^\"\\\\\\n]|\\\\.)*\""
"\\d+\\.\\d+"
```

You submit `token_spec.json`.  `make_spec.py` is a helper, and you can include it or not.  The assignment's table has 37 rules, and yours has 39 because of `BREAK` and `CONTINUE`.

33. Your `TOKEN_SPEC` and `token_spec.json` now hold the same rules in two places.  What happens if you add a rule to the list and forget to run `make_spec.py`?  Which later step will catch it?

### Build Step 20: Load a Spec

`load_spec` reads the file and compiles each rule into the `(name, compiled pattern)` pairs that `match_rule` already takes.  A person edits this file by hand, so a broken pattern is a normal mistake, and it should come back as a `LexError` that names the rule.  This is why you compile each rule on its own.

```python
# lexer.py: add just above the line with `class Lexer:`
def load_spec(path: str) -> list:
    """Read a JSON token spec and return its (name, compiled pattern) pairs, in file order."""
    with open(path, encoding="utf-8") as f:
        config = json.load(f)
    if "tokens" not in config:
        raise LexError(f"config {path!r} is missing a 'tokens' list")
    compiled = []
    for name, pattern in config["tokens"]:
        try:
            ____17____
        except re.error as err:
            raise LexError(f"invalid pattern for token {name}: {pattern!r} ({err})") from err
    return compiled
```

Check it.

```python
# scratch.py
from lexer import load_spec, LexError

s = load_spec("token_spec.json")
print(len(s), s[0][0], type(s[0][1]).__name__)
with open("bad_spec.json", "w", encoding="utf-8") as f:
    f.write('{"tokens": [["BROKEN", "("]]}')
try:
    load_spec("bad_spec.json")
except LexError as e:
    print(e)
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
39 COMMENT Pattern
LexError at line 0, col 0: invalid pattern for token BROKEN: '(' (missing ), unterminated subpattern at position 0)
```

34. Suppose you joined these patterns into a Part II style master pattern and one of them was broken.  What could your error message say about which rule was at fault?

### Build Step 21: Let tokenize and Lexer Take a Spec

Your helpers already accept a spec, so this is a matter of passing one through.  `tokenize` gets a `spec` parameter that defaults to your built-in rules, so every call you already wrote still works.  `Lexer` gets the `config_path` parameter from the contract.

```python
# lexer.py: replace the line with `def tokenize(source: str) -> Iterator[Token]:`
def tokenize(source: str, spec=COMPILED_SPEC) -> Iterator[Token]:
```

Then:

```python
# lexer.py: replace the line with `text, tok = scan_one(COMPILED_SPEC, source, pos, line, col)`
        text, tok = scan_one(spec, source, pos, line, col)
```

Then:

```python
# lexer.py: replace the whole `def __init__(self, source: str):` definition
    def __init__(self, source: str, config_path: Optional[str] = None):
        spec = ____18____
        self._tokens = tokenize(source, spec)   # nothing is lexed yet
        self._buffer = None                     # None means empty
```

Check it.

```python
# scratch.py
from lexer import Lexer, tokenize, load_spec

src = "let total = x1 <= 42; # done\nprint total;"
print(list(tokenize(src, load_spec("token_spec.json"))) == list(tokenize(src)))
print(Lexer("let x = 1;", "token_spec.json").advance())
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
True
Token(type='LET', value='let', line=1, col=1, decoded=None)
```

35. `Lexer(source)` with no path uses `TOKEN_SPEC` and never opens `token_spec.json`.  If you fix a pattern only in the JSON file, which of these two runs sees the fix: `Lexer(source)` or `Lexer(source, "token_spec.json")`?

### Build Step 22: The Alternate Dialect

The alternate dialect uses `//` for comments and `:=` for assignment, and it needs no change to `lexer.py`.  Only two patterns differ, and the token type names stay the same, so `:=` is still an `EQ` and a parser would never notice.  Add these lines to your helper script.

```python
# make_spec.py: add at the end of the file

ALT_PATTERNS = {"COMMENT": r"//[^\n]*", "EQ": r":="}
____19____
write_spec("token_spec_alt.json", "//", alt_rules)
```

Blank 19 builds `alt_rules`: the same rules in the same order, with each name found in `ALT_PATTERNS` taking its new pattern.  Check it.

```python
# scratch.py
from lexer import Lexer

lx = Lexer("let n := 10; // start\nprint n;", "token_spec_alt.json")
tok = lx.advance()
while True:
    print(tok.type, repr(tok.value), tok.line, tok.col)
    if tok.type == "EOF":
        break
    tok = lx.advance()
```

Run it:

```bash
python3 make_spec.py
python3 scratch.py
```

You should see:

```text
LET 'let' 1 1
IDENT 'n' 1 5
EQ ':=' 1 7
INT '10' 1 10
SEMICOLON ';' 1 12
PRINT 'print' 2 1
IDENT 'n' 2 7
SEMICOLON ';' 2 8
EOF '' 2 9
```

36. Order still matters in the dialect.  `:=` starts with `:`, and `//` starts with `/`.  Which rule must sit above `COLON`, and which must sit above `SLASH`?  Does your table already have them in that order?

37. Nothing in your lexer reads `comment_char`.  Which rule does the real work of recognizing a comment?  What would you have to change for `comment_char` to control it?

### Build Step 23: Two Error Modes

A programmer with three typos should not have to run the lexer three times.  In `collect_all` mode it records each error, keeps going, and raises them together at the end; `fail_fast` stays the default.  This step adds the exception and passes the mode through, so nothing changes yet.

```python
# lexer.py: add just above the line with `TOKEN_SPEC = [`
class LexErrorList(Exception):
    """Every error from one collect_all pass, in source order."""

    def __init__(self, errors: list):
        self.errors = errors
        super().__init__(f"{len(errors)} lexical error(s)")
```

Then:

```python
# lexer.py: replace the line with `def tokenize(source: str, spec=COMPILED_SPEC) -> Iterator[Token]:`
def tokenize(source: str, spec=COMPILED_SPEC, error_mode: str = "fail_fast") -> Iterator[Token]:
```

Then:

```python
# lexer.py: replace the whole `def __init__(self, source: str, config_path` definition
    def __init__(self, source: str, config_path: Optional[str] = None, error_mode: str = "fail_fast"):
        if error_mode not in ("fail_fast", "collect_all"):
            raise ValueError(f"unknown error_mode: {error_mode!r}")
        spec = ____18____
        self._tokens = tokenize(source, spec, error_mode)   # nothing is lexed yet
        self._buffer = None                                 # None means empty
```

Blank 18 is the same line you wrote in Build Step 21.  Check it.

```python
# scratch.py
from lexer import Lexer, LexError, LexErrorList

el = LexErrorList([LexError("a", 1, 2, "@")])
print(el, "|", len(el.errors), el.errors[0].col)
print(Lexer("x", error_mode="collect_all").peek())
try:
    Lexer("x", error_mode="sometimes")
except ValueError as e:
    print(e)
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
1 lexical error(s) | 1 2
Token(type='IDENT', value='x', line=1, col=1, decoded=None)
unknown error_mode: 'sometimes'
```

38. `Lexer` checks `error_mode` itself rather than leaving the check to `tokenize`.  `tokenize` is a generator.  If only `tokenize` checked, when would a misspelled mode finally raise?

### Build Step 24: The `collect_all` Branch

`scan_one` already raises a `LexError` for every kind of lexical error, so `tokenize` can catch them all in one place.  In `fail_fast` mode it raises the error again.  In `collect_all` mode it records the error, skips the offending text, and continues.  `err.text` is exactly the text to skip: one bad character, one unterminated string, or one string with a bad escape.  The list is raised at the point where `EOF` would have been yielded, and only if something went wrong.  Three small edits to `tokenize` do it.

```python
# lexer.py: add just below the line with `pos, line, col = 0, 1, 1`
    errors = []
```

Then:

```python
# lexer.py: replace the line with `text, tok = scan_one(spec, source, pos, line, col)`
        try:
            text, tok = scan_one(spec, source, pos, line, col)
        except LexError as err:
            if error_mode == "fail_fast":
                raise
            errors.append(err)
            ____20____
```

Then:

```python
# lexer.py: add just above the line with `yield Token("EOF", "", line, col)`
    if errors:
        raise LexErrorList(errors)
```

Blank 20 sets `text` and `tok` so that the rest of the loop skips the bad text and yields nothing.  Check it.

```python
# scratch.py
from lexer import Lexer, LexErrorList

for src in ["let @ = $;", 'let s = "bad\\q" @\nlet t = "open;\nprint t;']:
    lx = Lexer(src, error_mode="collect_all")
    try:
        while lx.peek().type != "EOF":
            print(lx.advance().type, end=" ")
    except LexErrorList as el:
        print("\n" + str(el))
        for e in el.errors:
            print(" ", e)
```

Run it:

```bash
python3 scratch.py
```

You should see:

```text
LET EQ SEMICOLON 
2 lexical error(s)
  LexError at line 1, col 5: unexpected character '@'
  LexError at line 1, col 9: unexpected character '$'
LET IDENT EQ LET IDENT EQ PRINT IDENT SEMICOLON 
3 lexical error(s)
  LexError at line 1, col 9: unsupported escape sequence \q in string literal
  LexError at line 1, col 17: unexpected character '@'
  LexError at line 2, col 9: unterminated string literal
```

39. After a `LexError` or a `LexErrorList` escapes, the generator is finished.  What does one more call to `peek()` do?  Why does the parser not need this case to behave any better?

### Build Step 25: The Test Frame

The checks so far proved each piece once, and you replaced them as you went.  A test suite keeps them, so a later change cannot quietly break something that works today.  `unittest` comes with Python.  The `types` helper gives the token types for a source string, without `EOF`, and every class below uses it.

```python
# test_lexer.py: start the file with these lines
import os
import tempfile
import unittest

from lexer import Lexer, LexError, LexErrorList, tokenize


def types(source: str, **kwargs) -> list:
    lx = Lexer(source, **kwargs)
    out = []
    ____21____
    return out


class TestTokenTypes(unittest.TestCase):
    def test_int(self):
        self.assertEqual(types("42"), ["INT"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

Blank 21 is the loop that peeks for `EOF` and appends the type of each token it consumes.  Check it.

```bash
python3 test_lexer.py
```

You should see the output below.  The time on the `Ran` line will differ, here and in every test run that follows, and Python 3.10 prints a slightly shorter name in parentheses on each test line.

```text
test_int (__main__.TestTokenTypes.test_int) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK
```

40. `types` drives the lexer through `peek` and `advance`, not through `tokenize`.  Why is that the better choice for tests of a component the parser will use?

### Build Step 26: Token Types

New tests go above the `if __name__` line, and these two belong to `TestTokenTypes`, the last class in the file.  The first pins the worked example down to its columns.  The second puts every token type in one source string, so a missing or misplaced rule shows up at once.

```python
# test_lexer.py: add just above the line with `if __name__`
    def test_worked_example(self):
        got = [(t.type, t.line, t.col) for t in tokenize("let x = 42;")]
        self.assertEqual(got, [("LET", 1, 1), ("IDENT", 1, 5), ("EQ", 1, 7), ("INT", 1, 9),
                               ("SEMICOLON", 1, 11), ("EOF", 1, 12)])

    def test_every_type_at_once(self):
        src = ('if else while let print true false and or not fun break continue foo '
               '3.14 42 "s" <= >= == != ! -> = < > + - * / ( ) { } ; : ,')
        self.assertEqual(" ".join(types(src)),
                         "IF ELSE WHILE LET PRINT TRUE FALSE AND OR NOT FUN BREAK CONTINUE IDENT "
                         "FLOAT INT STRING LE GE EQEQ NEQ BANG ARROW EQ LT GT PLUS MINUS STAR "
                         "SLASH LPAREN RPAREN LBRACE RBRACE SEMICOLON COLON COMMA")
```

Check it.  A class name after the file name runs just that class.

```bash
python3 test_lexer.py TestTokenTypes
```

You should see:

```text
test_every_type_at_once (__main__.TestTokenTypes.test_every_type_at_once) ... ok
test_int (__main__.TestTokenTypes.test_int) ... ok
test_worked_example (__main__.TestTokenTypes.test_worked_example) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

**You write:** the assignment's rubric asks for one test per token type, so `test_every_type_at_once` is a safety net and not the whole job.  Add one short method per type to this class, in the shape of `test_int`.  Include `COMMENT` and `WHITESPACE`, which should produce no token.

### Build Step 27: Maximal Munch

These are the seven cases the assignment requires.  If one of them ever splits, the fix is the order of two rules in `TOKEN_SPEC`, not the loop.

```python
# test_lexer.py: add just above the line with `if __name__`
class TestMaximalMunch(unittest.TestCase):
    def test_munch_iffy(self):
        self.assertEqual(types("iffy"), ["IDENT"])
    def test_munch_whiles(self):
        self.assertEqual(types("whiles"), ["IDENT"])
    def test_munch_notable(self):
        self.assertEqual(types("notable"), ["IDENT"])
    def test_munch_le(self):
        self.assertEqual(types("<="), ["LE"])
    def test_munch_eqeq(self):
        self.assertEqual(types("=="), ["EQEQ"])
    def test_munch_neq(self):
        self.assertEqual(types("!="), ["NEQ"])
    ____22____
```

Blank 22 is the seventh case, a method named `test_munch_arrow`.  Check it.

```bash
python3 test_lexer.py TestMaximalMunch
```

You should see:

```text
test_munch_arrow (__main__.TestMaximalMunch.test_munch_arrow) ... ok
test_munch_eqeq (__main__.TestMaximalMunch.test_munch_eqeq) ... ok
test_munch_iffy (__main__.TestMaximalMunch.test_munch_iffy) ... ok
test_munch_le (__main__.TestMaximalMunch.test_munch_le) ... ok
test_munch_neq (__main__.TestMaximalMunch.test_munch_neq) ... ok
test_munch_notable (__main__.TestMaximalMunch.test_munch_notable) ... ok
test_munch_whiles (__main__.TestMaximalMunch.test_munch_whiles) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.000s

OK
```

41. These tests all pass today.  Pick one and describe the exact edit to `TOKEN_SPEC` that would make it fail.  Try the edit, watch the test catch it, and put the rule back.

### Build Step 28: Floats, Comments, and Positions

A float must stay one token, and a comment must disappear without throwing off the line count.  Both of these failures would look fine in a one-line demo, so they earn their own tests.

```python
# test_lexer.py: add just above the line with `if __name__`
class TestPositions(unittest.TestCase):
    def test_float_before_int(self):
        self.assertEqual(types("3.14 42 0.5"), ["FLOAT", "INT", "FLOAT"])

    def test_comments_skipped_and_lines_tracked(self):
        toks = list(tokenize("# a comment\nlet x = 1; # trailing\nprint x;"))
        self.assertEqual((toks[0].type, toks[0].line, toks[0].col), ("LET", 2, 1))
        last = toks[-3]
        self.assertEqual((last.type, last.line, last.col), ("IDENT", 3, 7))
```

Check it.

```bash
python3 test_lexer.py TestPositions
```

You should see:

```text
test_comments_skipped_and_lines_tracked (__main__.TestPositions.test_comments_skipped_and_lines_tracked) ... ok
test_float_before_int (__main__.TestPositions.test_float_before_int) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

**You write:** add a test that a tab counts as one column and that the column resets after a newline.  For example, `y` in `"x\n\ty"` should report line 2, column 2.

### Build Step 29: String Escapes

Write the `r` before a test's source string whenever it contains a backslash.  Without it, Python turns `"\t"` into a real tab before your lexer ever sees the backslash.  The helper `decoded` reads the resolved text of the first token.

```python
# test_lexer.py: add just above the line with `if __name__`
class TestStringEscapes(unittest.TestCase):
    def decoded(self, lexeme):
        return Lexer(lexeme).peek().decoded

    def test_escape_none(self):
        self.assertEqual(self.decoded('"no escapes"'), "no escapes")
    def test_escape_tab(self):
        self.assertEqual(self.decoded(r'"tab\there"'), "tab\there")
    def test_escape_newline(self):
        self.assertEqual(self.decoded(r'"line\nbreak"'), "line\nbreak")
    def test_escape_quote(self):
        self.assertEqual(self.decoded(r'"quote\"end"'), 'quote"end')
    def test_escape_backslash_then_n(self):
        self.assertEqual(self.decoded(r'"c:\\new"'), "c:\\new")
    ____23____
```

Blank 23 is two more methods.  `test_raw_and_decoded_differ` checks that `r'"a\nb"'` keeps 6 characters in `value` and has 3 in `decoded`.  `test_unknown_escape_raises` checks that `r'"bad\qescape"'` raises a `LexError` whose text contains `\q`.  Check it.

```bash
python3 test_lexer.py TestStringEscapes
```

You should see:

```text
test_escape_backslash_then_n (__main__.TestStringEscapes.test_escape_backslash_then_n) ... ok
test_escape_newline (__main__.TestStringEscapes.test_escape_newline) ... ok
test_escape_none (__main__.TestStringEscapes.test_escape_none) ... ok
test_escape_quote (__main__.TestStringEscapes.test_escape_quote) ... ok
test_escape_tab (__main__.TestStringEscapes.test_escape_tab) ... ok
test_raw_and_decoded_differ (__main__.TestStringEscapes.test_raw_and_decoded_differ) ... ok
test_unknown_escape_raises (__main__.TestStringEscapes.test_unknown_escape_raises) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.001s

OK
```

42. Delete the `r` from the source string in `test_escape_tab` and predict the result.  Does the test still pass?  If it does, what has it stopped testing?

### Build Step 30: The Contract, Part One

The contract is a promise to code you have not written yet.  These tests are how you keep it.  Calling `peek` ten times must change nothing, and `EOF` must keep coming.

```python
# test_lexer.py: add just above the line with `if __name__`
class TestInterface(unittest.TestCase):
    def test_peek_is_idempotent(self):
        lx = Lexer("let x = 1;")
        first = lx.peek()
        for _ in range(10):
            self.assertEqual(lx.peek(), first)
        self.assertEqual(lx.advance(), first)
        self.assertEqual(lx.peek().type, "IDENT")

    def test_eof_forever(self):
        lx = Lexer("x")
        lx.advance()
        for _ in range(5):
            self.assertEqual(lx.peek().type, "EOF")
            self.assertEqual(lx.advance().type, "EOF")
```

Check it.

```bash
python3 test_lexer.py TestInterface
```

You should see:

```text
test_eof_forever (__main__.TestInterface.test_eof_forever) ... ok
test_peek_is_idempotent (__main__.TestInterface.test_peek_is_idempotent) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

43. `assertEqual(lx.peek(), first)` compares two `Token` objects.  Which line of your `Token` definition makes that comparison look at the fields, and what would a plain class compare instead?

### Build Step 31: The Contract, Part Two

A parser sometimes drives the lexer with `peek` and sometimes with `advance`, so show that both produce the same stream.  This is the two-way check you saw as Style 1 and Style 2 in Model 3, and now it runs every time.  Both tests go in `TestInterface`, which is still the last class in the file.

```python
# test_lexer.py: add just above the line with `if __name__`
    def test_expect_mismatch_consumes_nothing(self):
        lx = Lexer("let x")
        self.assertEqual(lx.expect("LET").value, "let")
        with self.assertRaises(LexError) as cm:
            lx.expect("SEMICOLON")
        self.assertIn("expected SEMICOLON, found IDENT", cm.exception.message)
        self.assertEqual((cm.exception.line, cm.exception.col), (1, 5))
        self.assertEqual(lx.peek().type, "IDENT")

    def test_two_consumption_patterns_agree(self):
        src = 'let x = 10; while x > 0 { print "hi\\n"; x = x - 1; }'
        self.assertEqual(self.peek_driven(src), self.advance_driven(src))

    ____24____
```

Blank 24 is two helper methods, `peek_driven` and `advance_driven`.  Each builds its own `Lexer` and returns the list of tokens before `EOF`.  `peek_driven` loops while `peek` is not `EOF`.  `advance_driven` calls `advance` and stops when the token it got is `EOF`.  Check it.

```bash
python3 test_lexer.py TestInterface
```

You should see:

```text
test_eof_forever (__main__.TestInterface.test_eof_forever) ... ok
test_expect_mismatch_consumes_nothing (__main__.TestInterface.test_expect_mismatch_consumes_nothing) ... ok
test_peek_is_idempotent (__main__.TestInterface.test_peek_is_idempotent) ... ok
test_two_consumption_patterns_agree (__main__.TestInterface.test_two_consumption_patterns_agree) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

44. The two helpers must each build their own `Lexer`.  What would happen if they shared one?

### Build Step 32: JSON Specs

These tests read the JSON files you generated, so run them from your project folder.  The first test catches the drift from CTQ 33.  The third writes a broken spec into a temporary folder that disappears when the test ends.

```python
# test_lexer.py: add just above the line with `if __name__`
class TestJSONConfig(unittest.TestCase):
    def test_default_file_matches_builtin(self):
        src = "let x = 42; # comment\nprint x;"
        self.assertEqual(types(src), types(src, config_path="token_spec.json"))

    def test_alternate_dialect(self):
        got = types("let x := 42; // a comment\nprint x;", config_path="token_spec_alt.json")
        self.assertEqual(got, ["LET", "IDENT", "EQ", "INT", "SEMICOLON", "PRINT", "IDENT", "SEMICOLON"])

    def test_bad_pattern_raises_lexerror(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "bad.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"tokens": [["BROKEN", "("]]}')
            with self.assertRaises(LexError) as cm:
                Lexer("x", config_path=path)
        self.assertIn("BROKEN", str(cm.exception))
```

Check it.

```bash
python3 test_lexer.py TestJSONConfig
```

You should see:

```text
test_alternate_dialect (__main__.TestJSONConfig.test_alternate_dialect) ... ok
test_bad_pattern_raises_lexerror (__main__.TestJSONConfig.test_bad_pattern_raises_lexerror) ... ok
test_default_file_matches_builtin (__main__.TestJSONConfig.test_default_file_matches_builtin) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

**You write:** add a test that a JSON file with no `tokens` key raises a `LexError`, using the same temporary-folder pattern.

### Build Step 33: Errors That Stop

The assignment requires five deliberate error programs.  The error tests check where an error happened, so they read the `line`, `col`, and `text` attributes rather than the wording of the message.  Here are the three `fail_fast` programs.  Each uses `list(tokenize(...))`, which runs the generator to its end.

```python
# test_lexer.py: add just above the line with `if __name__`
class TestErrors(unittest.TestCase):
    def located(self, source):
        with self.assertRaises(LexError) as cm:
            list(tokenize(source))
        return cm.exception.line, cm.exception.col, cm.exception.text

    def test_error_at_sign(self):
        self.assertEqual(self.located("@"), (1, 1, "@"))

    def test_error_unterminated_string_at_opening_quote(self):
        self.assertEqual(self.located('let s = "hello'), (1, 9, '"hello'))

    def test_error_dollar_mid_program(self):
        self.assertEqual(self.located("let x = 1;\nlet y = $ + 2;"), (2, 9, "$"))
```

Check it.

```bash
python3 test_lexer.py TestErrors
```

You should see:

```text
test_error_at_sign (__main__.TestErrors.test_error_at_sign) ... ok
test_error_dollar_mid_program (__main__.TestErrors.test_error_dollar_mid_program) ... ok
test_error_unterminated_string_at_opening_quote (__main__.TestErrors.test_error_unterminated_string_at_opening_quote) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

45. `test_error_dollar_mid_program` expects line 2, and the lexer reached the `$` by way of line 1.  Which line of `lexer.py` would have to be broken for this test to report line 1?

### Build Step 34: Errors That Keep Going

The last two required programs use `collect_all`.  One shows that the list holds every error.  The other shows recovery: a valid token right after an error still comes out.  A third test pins down a promise from Build Step 12, that `fail_fast` reports a bad character only when the parser reaches it.  These tests stay in `TestErrors`.

```python
# test_lexer.py: add just above the line with `if __name__`
    def test_collect_all_reports_every_error(self):
        with self.assertRaises(LexErrorList) as cm:
            types("let @ = 1;\nlet $ = 2;", error_mode="collect_all")
        got = [(e.line, e.col) for e in cm.exception.errors]
        self.assertEqual(got, [(1, 5), (2, 5)])

    def test_collect_all_recovers_the_next_token(self):
        lx = Lexer("@ let", error_mode="collect_all")
        self.assertEqual(lx.advance().type, "LET")
        with self.assertRaises(LexErrorList):
            lx.advance()

    def test_fail_fast_waits_until_the_error_is_reached(self):
        lx = Lexer("let @")
        ____25____
```

Blank 25 checks that the first `advance` returns `LET` and that the next `peek` raises a `LexError`.  Check it.

```bash
python3 test_lexer.py TestErrors
```

You should see:

```text
test_collect_all_recovers_the_next_token (__main__.TestErrors.test_collect_all_recovers_the_next_token) ... ok
test_collect_all_reports_every_error (__main__.TestErrors.test_collect_all_reports_every_error) ... ok
test_error_at_sign (__main__.TestErrors.test_error_at_sign) ... ok
test_error_dollar_mid_program (__main__.TestErrors.test_error_dollar_mid_program) ... ok
test_error_unterminated_string_at_opening_quote (__main__.TestErrors.test_error_unterminated_string_at_opening_quote) ... ok
test_fail_fast_waits_until_the_error_is_reached (__main__.TestErrors.test_fail_fast_waits_until_the_error_is_reached) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.001s

OK
```

46. In `test_collect_all_recovers_the_next_token`, the `LexErrorList` comes from the second `advance`, not from the line that builds the `Lexer`.  What did that design cost a parser in `collect_all` mode, and what did it gain?

### Build Step 35: Run It All

You are done building.  One last pass checks the whole component the way a parser would use it.  Importing `lexer.py` must print nothing, and the full suite must pass.  The command below also saves the suite's report for your submission.  `unittest` writes its report to standard error, so the `2>&1` is required.

```bash
python3 -c "import lexer"
python3 test_lexer.py
python3 test_lexer.py > test_output.txt 2>&1
```

You should see the output below, plus any tests you added under **You write**, which raise the count.

```text
test_alternate_dialect (__main__.TestJSONConfig.test_alternate_dialect) ... ok
...
----------------------------------------------------------------------
Ran 32 tests in 0.003s

OK
```

Your lexer is finished, and you typed all of it.  To complete the Lexer assignment you still need `readme.md`, with your Part 0 answers, your Lexing Theory answers, the ordering rationale, and the two error modes, as the assignment's Deliverables table lists.

47. Build Step 8 added `BREAK` and `CONTINUE` before anything used them.  Build Step 22 added a whole dialect with no change to `lexer.py`.  Compare the two.  Which future changes does your design make cheap, and which would still need new Python?

---

### Lexer Build: Blanks

Answers for the blanks that carry a rule.  The rest are the code the step just had you type, so the step's own check is the answer.  Try each one first; your version may differ and still be right, as long as the step's check prints the same output.

**Blank 1 (Build Step 2).**  Compile each rule once, up front.

```python
COMPILED_SPEC = [(name, re.compile(pattern)) for name, pattern in TOKEN_SPEC]
```

**Blank 2 (Build Step 3).**  `rfind` gives the index of the last newline, so the subtraction counts the characters after it, plus one.

```python
len(text) - text.rfind("\n")
```

**Blank 3 (Build Step 5).**  The message comes from the stored attributes.

```python
f"LexError at line {self.line}, col {self.col}: {self.message}"
```

**Blank 4 (Build Step 7).**  This line runs for skipped text too, which is why it sits outside the `if`.

```python
line, col = advance_position(text, line, col)
```

**Blank 5 (Build Step 8).**  These are the other ten keywords, in the same shape as `IF`.

# Answer Key

Work the models above with your team before reading these.  Each answer matches a Critical Thinking Question the session poses.  Seeing the answer first turns the exercise into transcription.

### Worked Example: maximal munch, position by position

Do CTQ 1 as a team before reading this.  Then check the boundaries.  The interesting rows are the ones where more than one pattern matches and the *longest* wins.

Input: `count2 = count2 + 12 >= limit`

| Pos | Remaining input | Patterns that match here | Longest wins | Token emitted |
|-----|-----------------|--------------------------|--------------|---------------|
| 0 | `count2 = ...` | `IDENT` -> `count2` (6 chars) | `count2` | `IDENT("count2")` |
| 6 | `_= count2 ...` | `WHITESPACE` -> `' '` | `' '` | *(skipped)* |
| 7 | `= count2 ...` | `EQ` -> `=` (1). `EQEQ` needs `==`, fails | `=` | `EQ("=")` |
| 8 | `_count2 + ...` | `WHITESPACE` | `' '` | *(skipped)* |
| 9 | `count2 + 12 ...` | `IDENT` -> `count2` (6) | `count2` | `IDENT("count2")` |
| 15 | `_+ 12 ...` | `WHITESPACE` | `' '` | *(skipped)* |
| 16 | `+ 12 >= ...` | `PLUS` -> `+` (1) | `+` | `PLUS("+")` |
| 17 | `_12 >= ...` | `WHITESPACE` | `' '` | *(skipped)* |
| 18 | `12 >= limit` | `INT` -> `12` (2). `FLOAT` needs a `.`, fails | `12` | `INT("12")` |
| 20 | `_>= limit` | `WHITESPACE` | `' '` | *(skipped)* |
| 21 | `>= limit` | **`GE` -> `>=` (2)** and `GT` -> `>` (1) | `>=` (longer) | `GE(">=")` |
| 23 | `_limit` | `WHITESPACE` | `' '` | *(skipped)* |
| 24 | `limit` | `IDENT` -> `limit` (5) | `limit` | `IDENT("limit")` |
| 29 | *(end)* | - | - | `EOF` |

**Seven tokens** plus `EOF`: `IDENT EQ IDENT PLUS INT GE IDENT`.

Two rows carry the whole lesson:

- Position 21 is maximal munch doing real work.  Both `GT` and `GE` match at that position.  Take the *longest*, and `>=` stays whole.  (The Part II lexer gets the same result a different way: Python's alternation takes the first pattern that matches, so `TOKEN_SPEC` lists `GE` before `GT`.)  This is CTQ 3.  Had the lexer emitted `GT` then `EQ`, the parser would see `a > = b`, which matches no production.  The error would surface as a confusing *parse* error several stages away from the real bug.  Fix errors where the information still exists.
- Position 0 is CTQ 2.  The identifier pattern is `[A-Za-z_][A-Za-z0-9_]*`.  Its second half admits digits, so the match runs to the end of `count2`: six characters, not four.  The scanner never "notices" the `2` and stops, because stopping early would not be the longest match.  The same mechanism is why `iffy` is one `IDENT` and not `IF` followed by `IDENT("fy")`: `IDENT` matches four characters where `IF` matches only two.

Notice what the table does *not* contain: any decision about meaning.  The scanner never asks whether `count2` was declared, or whether adding an `INT` to an `IDENT` type-checks.  It only asks "how far does a pattern reach from here?"  That is why a regular expression is enough to do this job, and why the next stage needs a grammar instead.


> **Watch out!**  The maximal munch rule always takes the *longest* possible match at the current position.  So `>=` is always one token, never two, and `iffy` is always one identifier, never the keyword `if` followed by `fy`.  When you trace by hand, compare lengths.  When you write the regex lexer, Python's alternation takes the *first* pattern that matches, so you get maximal munch by listing longer patterns first (`GE` before `GT`) and anchoring keywords with `\b`.  If your hand tokenization ever splits a run of identifier-legal characters mid-stream, you have violated maximal munch.

---

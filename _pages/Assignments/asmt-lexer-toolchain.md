---
layout: assignment
permalink: /Assignments/LexerToolchain
title: "CS374: Principles of Programming Languages - The Lexer, Generator Toolchain Direction (Flex or PLY)"

info:
  coursenum: CS374
  points: 65
  purpose: "The generator-toolchain pathway through the Lexer assignment: the same Lexer component, built from a Flex .l file or a PLY tokens module and wrapped behind the peek/advance/expect contract."
  goals:
    - To write an ordered rule specification covering every token type
    - To wrap the generated scanner behind the Lexer contract
    - To carry the error modes, the test suite, and the theory answers across
  readings:
    - rtitle: "Flex and Bison"
      rlink: "../Tutorials/FlexAndBison"
    - rtitle: "PLY Lexer and Parser in Python"
      rlink: "../Tutorials/PLYLexerAndParser"

tags:
  - lexer
  - languages
  - pipeline
---
This is the **generator-toolchain** direction through the [Lexer assignment]({{ site.baseurl }}/Assignments/Lexer): the same component, built with a lexer generator instead of a hand-rolled `re` loop. The direction table, the file list, the checkpoints, Part 0, the interface contract, the theory questions, the deliverables table, and the rubric are all on the main page; this page carries the generator mapping.

Part 0 and Set Up apply as written on the main page, with your rule file in place of `TOKEN_SPEC`; Part 1 becomes a rule specification, Part 2 a wrapper around the generated scanner, and Part 3 applies unchanged. You still submit a `test_lexer.py`, a `test_output.txt`, and a readme; the readme also records your toolchain versions and explains the keyword-table idiom.

> **Time budget.** The whole assignment carries one budget on the [main Lexer page]({{ site.baseurl }}/Assignments/Lexer).  This route differs in two places: installing flex and a C compiler costs up to half an hour, and the wrapper around the generated scanner takes about the same time as Part 2 by hand.

---

## The Generator-Toolchain Direction (Flex or PLY)

### What you build

Same component, built with a lexer generator instead of a hand-rolled `re` loop.  Part 0 and Set Up apply as written, with your rule file in place of `TOKEN_SPEC`; Part 1 becomes a rule specification, Part 2 a wrapper around the generated scanner, and Part 3 applies unchanged.  You still submit a `test_lexer.py`, a `test_output.txt`, and a readme; the readme also records your toolchain versions and explains the keyword-table idiom.

### Part 1 equivalent: the rule specification

Write a Flex `.l` file (or a PLY `tokens`/`t_*` module) covering every token in the specification table on the [hand-rolled Python page]({{ site.baseurl }}/Assignments/LexerPython).  Generators resolve ties by rule order (Flex) or by definition order and pattern length (PLY), so keywords trailing `IDENT` or `<` preceding `<=` break here too.  Your specification must handle:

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

The final code is 65 points, the [first draft]({{ site.baseurl }}/Assignments/Draft) is 10 points, and the [written problems]({{ site.baseurl }}/Assignments/LexerProblems) are 25 points: 100 in all. The problems are six paper questions, due with the final.

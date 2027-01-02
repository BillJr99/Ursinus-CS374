---
layout: assignment
permalink: /Assignments/ParserFlexBison
title: "CS374: Principles of Programming Languages - Parser 2: Flex, Bison, and Variables"

info:
  coursenum: CS374
  purpose: "To get the same calculator from Flex and Bison, whose tables Bison builds from your grammar, and then to add variable assignment and lookup to both versions."
  tilt:
    task: "Build the same calculator in Flex and Bison, then add variable assignment and lookup to both the Flex and Bison version and the Python one from Parser 1."
    criteria: "I grade a Flex and Bison calculator with no conflicts, and variables that work in both versions. The rubric below breaks this down in full."
  points: 37
  goals:
    - To write the same calculator in Flex and Bison
    - To add variable assignment and lookup with a symbol table, in both versions
  rubric:
    - weight: 47.5
      description: "Flex and Bison Calculator (Goal 1)"
      preemerging: The calculator does not build
      beginning: It builds, but most operators are missing or compute wrong answers
      progressing: Most operators work, but one rule is wrong, such as parentheses or subtraction
      proficient: The calculator builds with the Makefile and no conflict warnings, and it computes correct answers for all four operators and parentheses, with each action computing its value directly
    - weight: 47.5
      description: "Variables in Both (Goal 2)"
      preemerging: No variables are added
      beginning: Variables work in only one version, or assignment or lookup is missing
      progressing: Both versions work, but reassignment or chained assignment is wrong, or an undefined name does not report an error
      proficient: In both versions, assignment stores and updates a value, lookup finds it, chained assignment works, the grammar has no conflicts, and an undefined name reports an error with its name
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Flex and Bison"
      rlink: ../Tutorials/FlexAndBison
    - rtitle: "C for Flex and Bison"
      rlink: ../Tutorials/CForFlexAndBison

tags:
  - parser
  - languages
---

This is the second half of the Parser assignment: **Parser 2: Flex, Bison, and Variables**. It covers Part 2 and Part 3. The first half, [Parser 1: An LR(1) Calculator in Python]({{ site.baseurl }}/Assignments/Parser), covered Part 1.

Part 2 gets the same calculator from Flex and Bison, so Bison builds the tables from your grammar instead of your code. Part 3 adds variable assignment and lookup to both, and Step 3.1 extends the Python calculator you wrote in Parser 1. If a check there failed, fix it from the feedback first; the Python edits below assume that file runs. There are no solution files for either half.

> **Time budget.** About 5 to 6 hours, plus 90 minutes for the [written problems]({{ site.baseurl }}/Assignments/ParserProblems): the flex, bison, gcc, and make install about 0.5 (the step that can eat time), Part 2 about 2, Part 3 about 2.5, and the write-up about 0.5.

- **Build:** `flexbison/calc.l` and `flexbison/calc.y`, plus the Part 3 edits to `python/calculator.py`.
- **Hand in:** a ZIP of those three files (see Deliverables).
- **Graded on:** the Flex and Bison calculator, and variables in both versions (weights 47.5/47.5).
- **With this half:** the [written problems]({{ site.baseurl }}/Assignments/ParserProblems) (25 points), due the same day.

**This is individual work.** Talk to each other about ideas and error messages as much as you like; the code and the write-up are yours.

---

## Before You Start

You need Python 3.10 or newer, `flex`, `bison`, `gcc`, and `make`. On Ubuntu, run `sudo apt update` and then `sudo apt install flex libfl-dev bison gcc make` to install the last four (`libfl-dev` is the library that `-lfl` links against). Check them:

```bash
python3 --version
flex --version
bison --version
gcc --version
make --version
```

Copy the `flexbison` folder from the [starter kit]({{ site.baseurl }}/files/starters/parser/) into your `cs374-parser` folder, keeping its filenames and layout. Keep the `python` folder from Parser 1: Step 3.1 edits it. You can also copy the complete file blocks on this page. The smaller excerpts show where to edit the full files; do not save them as separate files. Run each check after finishing its TODOs.

## Part 2: The Same Calculator in Flex and Bison

**You write:** the three Part 2 TODOs in [`calc.y`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.y).

**You run:** `make`, then the calculator, from inside `flexbison`. Leave the Part 3 templates inactive for this part.

### Read the scanner and build once

Flex generates the scanner from [`calc.l`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.l). Between the `%%` lines, each pattern has a C action. For `12 + 3`, `[0-9]+` matches `12`, `atof(yytext)` converts the matched text to a `double`, and the action puts that number in `yylval.number` before returning `NUM`. For `+`, the single-character rule returns `yytext[0]`; Bison's grammar writes that token as `'+'`. The same rule returns `'\n'` at the end of the line. The scanner skips spaces and tabs and reports unrecognized characters. `%option noyywrap noinput nounput` tells Flex not to require an end-of-input callback or generate the unused input and pushback helpers.

The [complete `calc.l` skeleton](#scan-the-names-and-the-equals-sign) is shown in one block in Step 3.2. For Part 2, use it as supplied, including both `%%` separators. Don't enable the variable rules yet.

The supplied [`Makefile`]({{ site.baseurl }}/files/starters/parser/flexbison/Makefile) runs the generators before compiling:

```makefile
calc: calc.tab.c lex.yy.c
	gcc -o calc calc.tab.c lex.yy.c

calc.tab.c: calc.y
	bison -d calc.y

lex.yy.c: calc.l calc.tab.c
	flex calc.l

clean:
	rm -f calc calc.tab.c calc.tab.h lex.yy.c
```

`bison -d calc.y` writes the parser in `calc.tab.c` and its declarations in `calc.tab.h`. `calc.l` includes that header to get `NUM` and the shape of `yylval`. `flex calc.l` writes `lex.yy.c`, which defines `yylex`; `gcc` links the generated files into `calc`. You edit the `.l` and `.y` sources, not the generated files. `make clean` removes the generated sources, header, and executable.

For an optional build check before editing, run `make` and `printf '1 + 2\n' | ./calc`. The starter prints `3`. The full arithmetic check needs all three TODOs.

### Add the missing alternatives

In [`calc.y`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.y), `%%` separates declarations, grammar rules, and trailing C code. The C prologue between `%{` and `%}` contains the declaration of `yylex` and the supplied `yyerror`, which prints syntax errors. The trailing `main` calls Bison's `yyparse`. `input` accepts zero or more `line`s; `line` accepts a blank newline or prints the expression's value when the newline completes the line. The declarations give `NUM` and the non-terminals `expr`, `term`, and `factor` the `number` member of `%union`, a `double`. Those non-terminals are `E`, `T`, and `F` from Part 1.

```yacc
%{
/* CS374 Parser assignment, Part 2: the calculator's grammar.
   Every action computes its value directly, with no tree. */
#include <stdio.h>
#include <stdlib.h>

/* TODO 3.2.3 (Part 3): Remove the #if 0 and its #endif. */
#if 0
#include <string.h>

typedef struct Binding {
    char *name;
    double value;
    struct Binding *next;
} Binding;

static Binding *table = NULL;

static double lookup(const char *name) {
    /* TODO 3.2.4 (Part 3): Walk the list; return the value on a name match. */
    fprintf(stderr, "error: undefined name %s\n", name);
    exit(1);
}

static void set(char *name, double value) {
    /* TODO 3.2.5 (Part 3): Update a match or insert a new binding. */
}
#endif

int yylex(void);
void yyerror(const char *message) { fprintf(stderr, "error: %s\n", message); }
%}

%union {
    double number;
    /* TODO 3.2.6 (Part 3): Enable the identifier's value member.
    char *name;
    */
}

%token <number> NUM
%type  <number> expr term factor
/* TODO 3.2.7 (Part 3): Enable these declarations with the new rules.
%token <name> T_ID
%token T_ASSIGN
%type <number> assign
*/

%%

input:
      /* nothing */
    | input line
    ;

line:
      '\n'
    | expr '\n'             { printf("%g\n", $1); }
    /* TODO 3.2.8 (Part 3): Replace expr above with assign. */
    ;

/* TODO 3.2.9 (Part 3): Enable assign; replace each ... with an action.
assign:
      T_ID T_ASSIGN assign   { ... }
    | expr                   { ... }
    ;
*/

expr:
      expr '+' term         { $$ = $1 + $3; }
    /* TODO 2.1 (Part 2): Add the subtraction alternative.
    | expr '-' term          { ... }
    */
    | term                  { $$ = $1; }
    ;

term:
      factor                { $$ = $1; }
    /* TODO 2.2 (Part 2): Add multiplication and division alternatives.
    | term '*' factor        { ... }
    | term '/' factor        { ... }
    */
    ;

factor:
      NUM                   { $$ = $1; }
    /* TODO 2.3 (Part 2): Add the parenthesized expression alternative.
    | '(' expr ')'           { ... }
    */
    /* TODO 3.2.10 (Part 3): Add the identifier alternative.
    | T_ID                   { ... }
    */
    ;

%%

int main(void) {
    return yyparse();
}
```

The complete `calc.y` above is the file you edit. Start with the three Part 2 TODOs between the `%%` separators. Leave the Part 3 comments and the disabled C prologue alone until Step 3.2.

A rule's action runs on reduction. In `expr '+' term`, `$1` is the value of `expr`, `$2` corresponds to the `'+'` token (it has no numeric value to read), and `$3` is the value of `term`. `$$` is the value the action sets for the left side. Read the surrounding alternatives before moving each commented rule into the grammar; replace its `...` with the action.

1. **2.1**, in `expr`: subtraction uses `$1 - $3`; the left recursion gives `8 - 3 - 2 = 3`.
2. **2.2**, in `term`: add `*` and `/` with `term` on the left and `factor` on the right, so `8 / 2 / 2 = 2` and `1 + 2 * 3 = 7`.
3. **2.3**, in `factor`: the parenthesized alternative passes through `$2`; `(1 + 2) * 3 = 9`. Leave `T_ID` inactive.

[Flex and Bison]({{ site.baseurl }}/Tutorials/FlexAndBison) has more examples. [From the Table to Flex and Bison](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-parsing2.md#14) connects Bison's work to Part 1.

```bash
make
printf '1 + 2 * 3\n(1 + 2) * 3\n8 - 3 - 2\n8 / 2 / 2\n' | ./calc
```

> **You should see.** No conflict warnings, and then:
>
> ```text
> 7
> 9
> 3
> 2
> ```

> **If it fails.** If Bison reports conflicts, check the levels on both sides of each operator. For example, `expr '*' expr` permits more than one grouping. If generated declarations look stale, use `make clean` and then `make`. If a link error remains, check the name and signature in the source against the reported symbol.

---

## Part 3: Add Variable Assignment and Lookup

The *symbol table* holds name bindings between lines: `a = b = 2` stores both names, and `a + b` reads them. Give assignment its own level above arithmetic (`A` above `E`, `assign` above `expr`). Folding `id = E` into `E` would leave a `+` after `x = 1` ambiguous; the separate level keeps the choices apart. Assignment is right-recursive, so `b = 2` finishes before the outer `a = ...`.

### Step 3.1: Variables in Python

**You write:** the Part 3 edits in [`calculator.py`]({{ site.baseurl }}/files/starters/parser/python/calculator.py).

**You run:** the check at the end of this step, from inside `python`.

The supplied [`lexer.py`]({{ site.baseurl }}/files/starters/parser/python/lexer.py) already returns `id` with the name as its value and returns `=` as its own token type. In `a = b = 2`, the types are `id`, `=`, `id`, `=`, `num`, `$`; the two name tokens carry the distinct texts `'a'` and `'b'`.

```python
# Part 1 uses this arithmetic grammar. Production 0 is the augmented start.
# TODO 3.1.1 (Part 3): Change production 0 to start from A, then append the
# three variable productions from Step 3.1. Leave production numbers 1-8 alone.
PRODUCTIONS = [
    ("S'", ["E"]),               # 0
    ("E",  ["E", "+", "T"]),     # 1
    ("E",  ["E", "-", "T"]),     # 2
    ("E",  ["T"]),               # 3
    ("T",  ["T", "*", "F"]),     # 4
    ("T",  ["T", "/", "F"]),     # 5
    ("T",  ["F"]),               # 6
    ("F",  ["(", "E", ")"]),     # 7
    ("F",  ["num"]),             # 8
    # ("A", ["id", "=", "A"]),   # 9, Part 3 only
    # ("A", ["E"]),              # 10, Part 3 only
    # ("F", ["id"]),             # 11, Part 3 only
]
# TODO 3.1.2 (Part 3): Add the new non-terminal to NONTERMINALS and append
# the symbols from Step 3.1 to SYMBOLS without reordering the old ones.
NONTERMINALS = {"S'", "E", "T", "F"}
# The order build_states tries symbols, so that everyone gets the same state numbers.
SYMBOLS = ["E", "T", "F", "num", "+", "-", "*", "/", "(", ")"]
```

- **3.1.1:** Change production 0 to start from `A` and enable productions 9 (`A -> id = A`, right-recursive), 10 (`A -> E`), and 11 (`F -> id`) at the end.
- **3.1.2:** Add `A` to `NONTERMINALS`; append `A`, `id`, `=` in that order to `SYMBOLS`. Expect 36 states and no conflicts.

The other edit site is `reduce_value` and the lines just above it. Keep the arithmetic cases you added in Part 1. The excerpt below shows how the file was supplied.

```python
# TODO 3.1.3 (Part 3): Add the symbol table here so names persist across
# calls to calculate, then use it in the new reduce_value cases below.
# VARIABLES = {}

def reduce_value(p, v):
    """Return the value of production p's left side, given the values v of its right side."""
    if p == 1:              # E -> E + T
        return v[0] + v[2]
    if p == 3:              # E -> T
        return v[0]
    if p == 8:              # F -> num
        return int(v[0])
    # TODO 1.8.1: Add productions 2, 4, 5, 6, and 7. Use each right side
    # to identify the operands or the value to pass through.
    # TODO 3.1.4 (Part 3): Add productions 9, 10, and 11. Store and return
    # the assignment value, pass through E, and look up a name, respectively.
    # If lookup fails, raise NameError with the missing name as in Step 3.1.
    raise NotImplementedError(f"production {p}")
```

- **3.1.3:** Uncomment `VARIABLES = {}` above `reduce_value`, outside the functions, so one process shares it.
- **3.1.4:** Production 9 stores `v[2]` under `v[0]` and returns it; 10 passes through; 11 looks up `v[0]` and raises `NameError("undefined name <name>")` when absent. Do not treat a stored zero as missing.

`calculate` rebuilds the tables from the new grammar without changing `first_sets`, `lookaheads`, `closure`, `goto`, `build_states`, `build_tables`, or `run`. The check keeps the calls in one process so `VARIABLES` persists. `x = x + 1` first reads the old `x` and then stores the new one. `a + b` checks that both names from the chain can be read afterward.

```bash
python3 -c "from calculator import *; print(len(build_states()[0]), build_tables(*build_states())[2]); [print(calculate(x)) for x in ['x = 3', 'y = x * 2 + 1', 'y', 'x = x + 1', 'x * y', 'a = b = 2', 'a + b']]"
python3 -c "from calculator import *; calculate('z')"
```

> **You should see.** The new state count, no conflicts, and the answers.  The second command ends in `NameError: undefined name z`.
>
> ```text
> 36 []
> 3
> 7
> 7
> 4
> 28
> 2
> 4
> ```

### Step 3.2: Variables in Flex and Bison

**You write:** the Part 3 edits in [`calc.l`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.l) and [`calc.y`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.y).

**You run:** `make`, then the check, from inside `flexbison`.

For `a = b = 2`, the scanner returns names and tokens, the declarations tell Bison which values those tokens carry, and the grammar actions store the values. Follow TODOs 3.2.1 through 3.2.10 below. Enable the related scanner, declaration, and grammar changes before building: `calc.l` needs the header that Bison generates from `calc.y`.

#### Scan the names and the equals sign

In [`calc.l`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.l), work in the C prologue and at the pattern list between `%%` markers. Copy this entire block as `calc.l`, including both `%%` lines. Then make only the changes described below:

```lex
%{
/* CS374 Parser assignment, Part 2: the calculator's scanner.
   This file is complete for Part 2.  Part 3 adds two rules. */
#include <stdio.h>
#include <stdlib.h>
/* TODO 3.2.1 (Part 3): Uncomment the header for strdup.
#include <string.h>
*/
#include "calc.tab.h"
%}

%option noyywrap noinput nounput

%%

[0-9]+      { yylval.number = atof(yytext); return NUM; }
    /* TODO 3.2.2 (Part 3): Move these two rules out of the comment.
[a-zA-Z_][a-zA-Z0-9_]*  { ...; return T_ID; }
"="                    { return T_ASSIGN; }
       Replace ... with the stable copy into yylval.name. */
[-+*/()\n]  { return yytext[0]; }
[ \t]+      { /* skip spaces and tabs */ }
.           { fprintf(stderr, "unexpected character: %s\n", yytext); exit(1); }

%%
```

- **3.2.1:** Enable `<string.h>` to get the declaration for `strdup` before the scanner uses it. `calc.tab.h` is a different header: Bison generates it and the scanner includes it for token and value declarations.
- **3.2.2:** Enable the two patterns ahead of the catch-all `.`. Match `[a-zA-Z_][a-zA-Z0-9_]*`, `strdup(yytext)` into `yylval.name` (Flex reuses `yytext`, so a bare pointer could lose `a` while scanning `b`), and return `T_ID`. For `"="`, return `T_ASSIGN` with no semantic value.

#### Keep one binding per name

At the top of [`calc.y`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.y), inside the C prologue, enable the supplied C block. The first binding is at `table`, initially `NULL`. Each `Binding` holds a name, its `double` value, and a `next` pointer to the next binding.

```yacc
/* TODO 3.2.3 (Part 3): Remove the #if 0 and its #endif. */
#if 0
#include <string.h>

typedef struct Binding {
    char *name;
    double value;
    struct Binding *next;
} Binding;

static Binding *table = NULL;

static double lookup(const char *name) {
    /* TODO 3.2.4 (Part 3): Walk the list; return the value on a name match. */
    fprintf(stderr, "error: undefined name %s\n", name);
    exit(1);
}

static void set(char *name, double value) {
    /* TODO 3.2.5 (Part 3): Update a match or insert a new binding. */
}
#endif
```

- **3.2.3:** Remove the `#if 0` and `#endif` around the block in Part 3. Leave the helpers above the grammar actions so the generated parser can call them. Here `<string.h>` declares `strcmp`, and the existing `<stdlib.h>` declares `malloc` and `exit`.
- **3.2.4:** In `lookup`, walk `table` via `next` until `NULL` or `strcmp` is zero; compare text, not addresses. Return the binding's value, or fall through to the supplied error.
- **3.2.5:** In `set`, update a match's `value` or insert a new `Binding` at the head, using the scanner's stable pointer. First assignment inserts; `x = x + 1` updates; `x * y` reads.

[C for Flex and Bison]({{ site.baseurl }}/Tutorials/CForFlexAndBison) gives a separate example of using pointers and a linked list.

#### Connect the scanner's values to the parser

In [`calc.y`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.y), edit the declarations before the first `%%`:

```yacc
%union {
    double number;
    /* TODO 3.2.6 (Part 3): Enable the identifier's value member.
    char *name;
    */
}

%token <number> NUM
%type  <number> expr term factor
/* TODO 3.2.7 (Part 3): Enable these declarations with the new rules.
%token <name> T_ID
%token T_ASSIGN
%type <number> assign
*/
```

- **3.2.6:** Enable `char *name;` in `%union`. `number` and `name` are alternatives for a single semantic value; use the one declared for the symbol you are reading.
- **3.2.7:** Enable the three declarations. `%token <name> T_ID` gives `T_ID` the scanner's string pointer. `%token T_ASSIGN` names the token without a value type; no action should read its value. `%type <number> assign` gives the result of `assign` a numeric value, like `expr`. After `make` regenerates `calc.tab.h`, it supplies these token names and value members to `calc.l`. A build error about `T_ID` or `yylval.name` points to this connection.

#### Choose which reductions read or write a name

In the rules section of [`calc.y`]({{ site.baseurl }}/files/starters/parser/flexbison/calc.y), `input` still collects lines. Edit `line`, enable `assign` between `line` and `expr`, and enable the name alternative at the end of `factor`. Keep the parentheses alternative that you completed in Part 2.

```yacc
input:
      /* nothing */
    | input line
    ;

line:
      '\n'
    | expr '\n'             { printf("%g\n", $1); }
    /* TODO 3.2.8 (Part 3): Replace expr above with assign. */
    ;

/* TODO 3.2.9 (Part 3): Enable assign; replace each ... with an action.
assign:
      T_ID T_ASSIGN assign   { ... }
    | expr                   { ... }
    ;
*/

expr:
      expr '+' term         { $$ = $1 + $3; }
    /* TODO 2.1 (Part 2): Add the subtraction alternative.
    | expr '-' term          { ... }
    */
    | term                  { $$ = $1; }
    ;

term:
      factor                { $$ = $1; }
    /* TODO 2.2 (Part 2): Add multiplication and division alternatives.
    | term '*' factor        { ... }
    | term '/' factor        { ... }
    */
    ;

factor:
      NUM                   { $$ = $1; }
    /* TODO 2.3 (Part 2): Add the parenthesized expression alternative.
    | '(' expr ')'           { ... }
    */
    /* TODO 3.2.10 (Part 3): Add the identifier alternative.
    | T_ID                   { ... }
    */
    ;
```

- **3.2.8:** In `line`, replace `expr` before the newline with `assign`, so `$1` is an assignment or expression value.
- **3.2.9:** In `T_ID T_ASSIGN assign`, call `set($1, $3)` and set `$$` to that value; the `expr` alternative passes its value through. For `a = b = 2`, the inner action stores `b` and returns `2`, then the outer stores `a` and returns `2`.
- **3.2.10:** In `factor: ... | T_ID`, set `$$` to `lookup($1)`. `a + b` uses this alternative; the targets in `a = b = 2` do not.

With those actions in place, use the existing check to exercise insertion, lookup, reassignment, and the chain in one run.

```bash
make clean && make
printf 'x = 3\ny = x * 2 + 1\ny\nx = x + 1\nx * y\na = b = 2\na + b\nz\n' | ./calc
```

> **You should see.** No conflict warnings, and then:
>
> ```text
> 3
> 7
> 7
> 4
> 28
> 2
> 4
> error: undefined name z
> ```

The values go to standard output and the error goes to standard error. When the two streams are shown together, buffering can put the error before the values.

---

This assignment is 75 points and the [written problems]({{ site.baseurl }}/Assignments/ParserProblems) are 25 points: 100 in all. The problems are six paper questions, due with this assignment.

---

## Deliverables

Submit a ZIP of your `cs374-parser` folder, with the build products removed (`make clean` in `flexbison`), containing:

- `flexbison/calc.l` and `flexbison/calc.y`, with variables added
- `python/calculator.py`, with variables added, and `notes.md` from Parser 1 if you updated the trace

This half is 37 points and the [written problems]({{ site.baseurl }}/Assignments/ParserProblems) are 25 points, due the same day. With Parser 1's 38 points, that is 100 in all.

## Self-Check Before You Submit

- [ ] `make clean && make` in `flexbison` shows no conflict warnings.
- [ ] Both versions handle `a = b = 2`, and in both an undefined name reports an error with its name.
- [ ] The Parser 1 checks still pass on your edited `python/calculator.py`.

## Reflection Prompts

- What did Bison do for you that you wrote by hand in Part 1, and what did you still have to write?
- When you added variables in Python, which functions did you not have to change, and why?

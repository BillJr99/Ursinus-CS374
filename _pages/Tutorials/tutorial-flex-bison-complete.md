---
layout: textbook
permalink: /Tutorials/FlexAndBison
title: "CS374: Flex and Bison from Zero to a Working Language"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Written a working Flex lexer file (`.l`) that tokenizes arithmetic expressions including integers, floats, identifiers, and operators"
    - "Written a working Bison grammar file (`.y`) that parses expressions with correct operator precedence and associativity"
    - "Built and run a complete calculator language that evaluates arithmetic expressions and stores variables"
    - "Extended the calculator grammar with at least one new construct (e.g., comparison operators or a print statement)"
    - "Connected the Flex/Bison toolchain to the hand-written lexer and recursive-descent parser you built in earlier assignments"

tags:
  - flex
  - bison
  - toolchain

---
# Tutorial: Flex and Bison from Zero to a Working Language

## Learning Goals

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain&tour=walkthrough#cs374-tutorial-flex-bison-complete-5) <!-- code-viz walkthrough link -->

By the end of this tutorial, you will have:

- Written a working Flex lexer file (`.l`) that tokenizes arithmetic expressions including integers, floats, identifiers, and operators
- Written a working Bison grammar file (`.y`) that parses expressions with correct operator precedence and associativity
- Built and run a complete calculator language that evaluates arithmetic expressions and stores variables
- Extended the calculator grammar with at least one new construct (e.g., comparison operators or a print statement)
- Connected the Flex/Bison toolchain to the hand-written lexer and recursive-descent parser you built in earlier assignments

This tutorial builds a complete, running calculator language step by step using **Flex** (fast lexer generator) and **Bison** (parser generator).  No prior knowledge of either tool is assumed.  By the end you will have:

1.  A working `flex` lexer that tokenizes arithmetic expressions
2.  A working `bison` grammar that parses them with correct precedence
3.  A complete calculator that evaluates expressions including variables
4.  The knowledge to extend this into a full language

**Why Flex and Bison?**  Your hand-written lexer and recursive-descent parser give you deep understanding, but real languages use generated parsers for reliability and speed.  GCC used Bison until recently; PostgreSQL uses Bison for SQL; PHP, Ruby, and many other interpreters were born from Flex/Bison grammars.

---

# Part 1: Installation and "Hello, Flex"

## 1.1 Check Your Installation

<!-- run: id=cs374-tutorial-flex-bison-complete-1 viz=show -->
```bash
flex --version    # should show 2.6.x or later
bison --version   # should show 3.x or later
gcc --version     # any recent version
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-1) <!-- code-viz link -->

[Simulate this session](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=simulate#cs374-tut-flex-bison-hello-calc) <!-- code-viz simulate link -->



### Demo: Build and run the first Flex scanner

Recorded output from the tutorial scanner build. The source file is shown before Flex and GCC run.
The demo plays once when you scroll it into view. You can pause it. Reduced-motion settings show the finished transcript.

<iframe title="Build and run the first Flex scanner" loading="lazy"
  src="{{ site.baseurl }}/viz/?mode=terminal&embed=1#cs374-demo-first-scanner-build"
  style="width:100%;height:640px;border:1px solid #888"></iframe>

[Open this demo]({{ site.baseurl }}/viz/?mode=terminal#cs374-demo-first-scanner-build)

### Recorded terminal session

Play the commands and their recorded output. Pause to inspect a result, or choose a marker to revisit a step.
Build logs and version strings are sample output.

<iframe title="A flex scanner, then the bison calculator" loading="lazy"
  src="{{ site.baseurl }}/viz/?mode=terminal&embed=1#cs374-tut-flex-bison-hello-calc-terminal"
  style="width:100%;height:740px;border:1px solid #888"></iframe>

[Open the terminal recording]({{ site.baseurl }}/viz/?mode=terminal#cs374-tut-flex-bison-hello-calc-terminal)


On Debian/Ubuntu, run these as two separate commands (`libfl-dev` provides the library for `-lfl`):

```bash
sudo apt update
sudo apt install flex libfl-dev bison gcc
```

On macOS: `brew install flex bison`

## 1.2 The Simplest Flex File

Create `hello.l`:

<!-- run: id=cs374-tutorial-flex-bison-complete-2 viz=show -->
```c
/* hello.l - the simplest possible flex file */
%%
[0-9]+   printf("NUMBER: %s\n", yytext);
[a-z]+   printf("WORD: %s\n",   yytext);
.        /* ignore everything else */
%%
int main() { return yylex(); }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-2) <!-- code-viz link -->

A flex file has three sections separated by `%%`:
1.  **Definitions**: `%option` directives, named patterns, C headers
2.  **Rules**: pattern -> action pairs
3.  **User code**: C functions, including `main` if desired

Build and test:

<!-- run: id=cs374-tutorial-flex-bison-complete-3 viz=show -->
```bash
flex -o hello.c hello.l
gcc -o hello hello.c -lfl
echo "hello 42 world 99" | ./hello
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-3) <!-- code-viz link -->

Expected output:

```
WORD: hello
NUMBER: 42
WORD: world
NUMBER: 99
```

## 1.3 Key Flex Variables and Functions

| Variable/Function | Meaning |
|---|---|
| `yytext` | The matched text as a C string |
| `yyleng` | Length of the match |
| `yylex()` | Call to get the next token |
| `yylval` | The semantic value passed to Bison |
| `yylineno` | Current line number (with `%option yylineno`) |
| `ECHO` | Default action: print the match |
| `BEGIN(state)` | Switch to a named start condition |

---

# Part 2: Flex for a Calculator

## 2.1 The Lexer File `calc.l`

<!-- run: id=cs374-tutorial-flex-bison-complete-4 viz=show -->
```c
/* calc.l - lexer for a simple calculator */
%{
/* C code in %{ ... %} is copied verbatim to the output */
#include <stdio.h>
#include <stdlib.h>
#include "calc.tab.h"   /* Bison-generated header: defines token codes */
%}

%option yylineno
/* noyywrap: don't try to open more files after EOF */
%option noyywrap

%%

[ \t\r]+        { /* skip whitespace */ }
\n              { return '\n'; }            /* newlines matter (end of expression) */
[0-9]+          { yylval.ival = atoi(yytext); return NUMBER; }
[0-9]*\.[0-9]+  { yylval.dval = atof(yytext); return FLOAT;  }
[a-zA-Z_][a-zA-Z0-9_]*  { yylval.sval = strdup(yytext); return IDENT; }
"+"             { return '+'; }
"-"             { return '-'; }
"*"             { return '*'; }
"/"             { return '/'; }
"^"             { return '^'; }
"("             { return '('; }
")"             { return ')'; }
"="             { return '='; }
.               { fprintf(stderr, "[lexer:%d] Unexpected char: %c\n",
                           yylineno, yytext[0]); }

%%
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-4) <!-- code-viz link -->

**Important pattern rules:**
- Patterns are tried in order; the *longest match* wins (if ties, first rule wins)
- `[0-9]+` matches one or more digits; `[0-9]*` matches zero or more
- `.` matches any character except newline: use it as a catch-all error handler

---

# Part 3: Bison Grammar

## 3.1 The Grammar File `calc.y`

```c
/* calc.y - Bison grammar for the calculator */
%{
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

/* Forward declarations */
void yyerror(const char *msg);
int  yylex(void);
extern int yylineno;

/* Symbol table: a simple fixed-size array for demo purposes */
#define MAX_VARS 64
typedef struct { char *name; double value; } Var;
Var symtable[MAX_VARS];
int num_vars = 0;

double var_get(char *name) {
    for (int i = 0; i < num_vars; i++)
        if (strcmp(symtable[i].name, name) == 0)
            return symtable[i].value;
    fprintf(stderr, "[eval] Undefined variable: %s\n", name);
    return 0.0;
}

void var_set(char *name, double value) {
    for (int i = 0; i < num_vars; i++)
        if (strcmp(symtable[i].name, name) == 0) {
            symtable[i].value = value;
            return;
        }
    if (num_vars >= MAX_VARS) { fprintf(stderr, "Symbol table full\n"); return; }
    symtable[num_vars].name  = strdup(name);
    symtable[num_vars].value = value;
    num_vars++;
}
%}

/* === Type declarations === */
/* yylval can hold any of these types */
%union {
    int     ival;
    double  dval;
    char   *sval;
}

/* === Token declarations === */
/* %token <type> name - associates a union member with a token */
%token <ival>  NUMBER
%token <dval>  FLOAT
%token <sval>  IDENT

/* === Precedence and associativity ===
   Lower declarations = lower precedence.
   These resolve all shift-reduce conflicts for the usual rules. */
%left  '+' '-'
%left  '*' '/'
%right '^'         /* exponentiation: right-associative (a^b^c = a^(b^c)) */
%right UMINUS      /* unary minus: a pseudo-token for %prec */

/* === Result type for non-terminals === */
%type <dval> expr

%%

/* === Grammar rules === */
program:
    /* empty */
  | program stmt '\n'
  ;

stmt:
    expr              { printf("= %g\n", $1); }
  | IDENT '=' expr    { var_set($1, $3); printf("%s = %g\n", $1, $3); free($1); }
  | /* empty */
  ;

expr:
    NUMBER              { $$ = (double)$1; }
  | FLOAT               { $$ = $1; }
  | IDENT               { $$ = var_get($1); free($1); }
  | expr '+' expr       { $$ = $1 + $3; }
  | expr '-' expr       { $$ = $1 - $3; }
  | expr '*' expr       { $$ = $1 * $3; }
  | expr '/' expr       {
        if ($3 == 0.0) { yyerror("division by zero"); $$ = 0; }
        else           { $$ = $1 / $3; }
    }
  | expr '^' expr       { $$ = pow($1, $3); }
  | '-' expr %prec UMINUS  { $$ = -$2; }
  | '(' expr ')'        { $$ = $2; }
  ;

%%

/* === User code section === */
void yyerror(const char *msg) {
    fprintf(stderr, "[parser:%d] %s\n", yylineno, msg);
}

int main(void) {
    printf("Mini Calculator. Enter expressions (Ctrl-D to quit).\n");
    return yyparse();
}
```

---

## 3.2 The Makefile

<!-- run: id=cs374-tutorial-flex-bison-complete-7 viz=show -->
```makefile
# Makefile for the calculator

CC      = gcc
CFLAGS  = -Wall -g
LDFLAGS = -lfl -lm

calc: calc.tab.c lex.yy.c
	$(CC) $(CFLAGS) -o calc calc.tab.c lex.yy.c $(LDFLAGS)

calc.tab.c calc.tab.h: calc.y
	bison -d calc.y           # -d generates the header file calc.tab.h

lex.yy.c: calc.l calc.tab.h
	flex calc.l

clean:
	rm -f calc calc.tab.c calc.tab.h lex.yy.c
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-7) <!-- code-viz link -->

Build:

```bash
make
```

Test:

```bash
echo "3 + 4 * 2" | ./calc          # = 11
echo "x = 5" | ./calc              # x = 5
echo -e "x = 5\nx * x" | ./calc    # x = 5, = 25
echo "2 ^ 10" | ./calc             # = 1024
echo "-3 * -4" | ./calc            # = 12
```

---

## 3.3 The Smallest Grammar, Two Ways: `tiny.y` With and Without a Flex Lexer

The calculator above is a lot to take in at once.  Let's step back to the smallest useful Bison grammar, the course's own [`tiny.y`]({{ site.baseurl }}/files/examples/tiny/tiny.y): `+` and `*` over numbers, from Part III of *Parsing, Part 2*.  We will build it two ways.  First, as it is now, with the lexer written by hand inside `tiny.y`.  Then with the lexer broken out into a Flex file, `tiny.l`, so that `tiny.y` holds only the grammar.  The grammar is the same both times, and so is the output.  After that, we will break the grammar on purpose and read the conflict Bison reports.

### Version 1: one file, with `yylex` written by hand

Here is [`files/examples/tiny/tiny.y`]({{ site.baseurl }}/files/examples/tiny/tiny.y), unchanged:

```c
%{
#include <stdio.h>
#include <ctype.h>
int yylex(void);
void yyerror(const char *s) { fprintf(stderr, "error: %s\n", s); }
%}
%token NUM
%left '+'
%left '*'
%%
input: /* nothing */ | input expr '\n' { printf("%d\n", $2); } ;
expr:  expr '+' expr  { $$ = $1 + $3; }
     | expr '*' expr  { $$ = $1 * $3; }
     | NUM            { $$ = $1; }
     ;
%%
int yylex(void) {
    int c = getchar();
    while (c == ' ') c = getchar();
    if (isdigit(c)) { ungetc(c, stdin); scanf("%d", &yylval); return NUM; }
    return c == EOF ? 0 : c;
}
int main(void) { return yyparse(); }
```

Bison's parser is a C function called `yyparse`.  Every time `yyparse` needs the next token, it calls a function named `yylex`.  Here we wrote `yylex` ourselves at the bottom of the file: it skips spaces, reads a whole number with `scanf` and returns `NUM`, and returns any other character as its own token code (or `0` at the end of the input).  Notice that nothing builds a list of tokens: the parser pulls one token at a time, on demand.

Build and run it.  There is no `.l` file, so there is no `flex` step:

```bash
bison -d -v tiny.y
gcc -o tiny tiny.tab.c
printf '2 + 3 * 4\n2*3+4\n' | ./tiny
```

Output:

```text
14
10
```

**Predict before you run it:** at the moment the stack holds `expr + expr` and `*` is the next token, does the parser shift or reduce?  What about `expr * expr` with `+` next?

### Version 2: two files, with the lexer broken out into `tiny.l`

Now move `yylex` into Flex.  [`tiny.y`]({{ site.baseurl }}/files/examples/tiny/two-file/tiny.y) loses its hand-written `yylex` (and the `#include <ctype.h>` that only `yylex` needed); everything else stays as it was:

```c
%{
/* tiny.y - the same grammar as the course's tiny.y, with yylex now coming from tiny.l */
#include <stdio.h>
int yylex(void);
void yyerror(const char *s) { fprintf(stderr, "error: %s\n", s); }
%}
%token NUM
%left '+'
%left '*'
%%
input: /* nothing */ | input expr '\n' { printf("%d\n", $2); } ;
expr:  expr '+' expr  { $$ = $1 + $3; }
     | expr '*' expr  { $$ = $1 * $3; }
     | NUM            { $$ = $1; }
     ;
%%
int main(void) { return yyparse(); }
```

The scanner, [`tiny.l`]({{ site.baseurl }}/files/examples/tiny/two-file/tiny.l), does the same job as the old `yylex`, written as Flex rules:

```c
%{
/* tiny.l - the scanner for tiny.y, written in flex instead of by hand */
#include <stdio.h>
#include <stdlib.h>
#include "tiny.tab.h"
%}
%option noyywrap noinput nounput
%%
[0-9]+     { yylval = atoi(yytext); return NUM; }
[+*\n]     { return yytext[0]; }
[ \t]+     { /* skip blanks */ }
.          { fprintf(stderr, "unexpected character: %s\n", yytext); }
%%
```

| Piece of `tiny.l` | What it does |
|---|---|
| `#include "tiny.tab.h"` | Pulls in the header that `bison -d` writes, which defines `NUM` and declares `yylval`. |
| `%option noyywrap` | Tells Flex not to look for more input files at the end of the input, so you do not need `-lfl`.  `noinput nounput` silence two warnings about helper functions this file never uses. |
| `[0-9]+ { yylval = atoi(yytext); return NUM; }` | The handoff to the parser: the number's value goes in `yylval`, and the token code `NUM` is the return value.  This value is the `$1` that `expr: NUM { $$ = $1; }` reads. |
| `[+*\n] { return yytext[0]; }` | A single character is its own token code: `'+'` is 43, `'*'` is 42, and `'\n'` is 10.  That is why `tiny.y` writes `'+'` in quotes and never declares it with `%token`.  The newline matters, because it ends a line of `input`. |
| `[ \t]+ { }` | No `return`, so Flex keeps scanning, and blanks never reach the parser. |
| `.` | Any other character: report it and keep going. |
| (no `main`) | `yyparse` in `tiny.y` is the caller now. |

Build it.  Run Bison first, because `tiny.l` includes the `tiny.tab.h` that `bison -d` writes:

```bash
bison -d -v tiny.y
flex tiny.l
gcc -o tiny tiny.tab.c lex.yy.c
printf '2 + 3 * 4\n2*3+4\n' | ./tiny
```

Output (none of the three build commands prints a warning):

```text
14
10
```

That is the same output as Version 1.  These are the lines of the generated `tiny.tab.h` that join the two files:

```c
    YYEOF = 0,                     /* "end of file"  */
    NUM = 258                      /* NUM  */
extern YYSTYPE yylval;
```

Bison numbers named tokens from 258 up, so they never collide with a single character's code.  Both files agree on what `NUM` means because both see this header, and the token's value travels between them in the global `yylval`.  In classic yacc this header is called `y.tab.h`; Bison names it after your grammar file.

### Version 3: take out `%left` and read the conflict

Start from the two-file version and delete exactly these two lines from `tiny.y` (this is `diff` of the original against the edited copy):

```text
8,9d7
< %left '+'
< %left '*'
```

Leave `tiny.l` alone and rebuild with the same commands:

```bash
bison -d -v tiny.y
flex tiny.l
gcc -o tiny tiny.tab.c lex.yy.c
printf '2 + 3 * 4\n2*3+4\n' | ./tiny
```

Bison warns, but it still builds the parser:

```text
tiny.y: warning: 4 shift/reduce conflicts [-Wconflicts-sr]
tiny.y: note: rerun with option '-Wcounterexamples' to generate conflict counterexamples
14
14
```

The second line changed from `10` to `14`.  When nothing else says how to settle a shift/reduce conflict, Bison shifts (Part 7.1).  On `2*3+4`, the stack holds `expr(2) * expr(3)` when the `+` arrives, and the parser shifts the `+` instead of reducing.  At the newline, `3 + 4` reduces to `7`, then `2 * 7` gives `14`: the parser computed `2*(3+4)`.  The first line, `14`, is right only by luck, because shifting happens to be what `*` needed there.  This is why a conflict warning deserves your attention even when your first test passes.

To find the conflicts, search the report that `-v` wrote:

```bash
grep -n conflict tiny.output
```

```text
1:State 8 conflicts: 2 shift/reduce
2:State 9 conflicts: 2 shift/reduce
```

Here is State 8 from `tiny.output`:

```text
State 8

    3 expr: expr . '+' expr
    3     | expr '+' expr .
    4     | expr . '*' expr

    '+'  shift, and go to state 6
    '*'  shift, and go to state 7

    '+'       [reduce using rule 3 (expr)]
    '*'       [reduce using rule 3 (expr)]
    $default  reduce using rule 3 (expr)
```

Read it one line at a time:

| Line | What it says |
|---|---|
| `State 8` | The state the parser is in after it has seen `expr + expr`. |
| `3 expr: expr . '+' expr` | An item from rule 3, with the dot after the first `expr`.  If a `+` comes next, this could be the start of a longer sum, so this item wants to shift `+`. |
| `3     \| expr '+' expr .` | The same rule with the dot at the far right: a complete handle.  This item wants to reduce by rule 3.  A dot at the far right always means a reduce. |
| `4     \| expr . '*' expr` | An item from rule 4: the second `expr` might be the left side of a product, so this item wants to shift `*`. |
| `'+'  shift, and go to state 6` | The move Bison kept for `+`: shift. |
| `'*'  shift, and go to state 7` | The move Bison kept for `*`: shift. |
| `'+'       [reduce using rule 3 (expr)]` | The brackets mark a move Bison threw away.  On `+`, reducing was also legal, and two legal moves on one token in one state make a conflict. |
| `'*'       [reduce using rule 3 (expr)]` | The same for `*`: this state's second conflict. |
| `$default  reduce using rule 3 (expr)` | Any other token (here, the newline): reduce. |

State 9 is the same situation after `expr * expr`, with rule 4 in place of rule 3, which accounts for the other two conflicts.  Its `'+'` row is the one that made `2*3+4` come out as `14`.

For contrast, here is State 8 with the `%left` lines put back:

```text
State 8

    3 expr: expr . '+' expr
    3     | expr '+' expr .
    4     | expr . '*' expr

    '*'  shift, and go to state 6

    $default  reduce using rule 3 (expr)
```

There is one shift, on `*`, and every other token reduces.  There are no brackets, so there is no conflict.  (Bison numbers the states it shifts to a little differently here, so `*` goes to state 6 instead of 7.)  The fact that `*` binds tighter than `+` lives in the order of the two `%left` lines: a later line binds tighter, and `%left` makes two operators at the same level group to the left, so `2+3+4` is `(2+3)+4`.  In recursive descent, the same fact lived in which function calls which.

**Try it:** put the `%left` lines back in the opposite order (`'*'` first, then `'+'`).  Predict what `2 + 3 * 4` prints before you rebuild, then check State 8 to see which move Bison kept.

The three versions are in the course examples: [`files/examples/tiny/`]({{ site.baseurl }}/files/examples/tiny/tiny.y) holds Version 1, and [`files/examples/tiny/two-file/`]({{ site.baseurl }}/files/examples/tiny/two-file/README.md) holds Version 2, with a README that walks through Version 3.

---

# Part 4: Building an Abstract Syntax Tree

## 4.1 Why Build an AST?

The calculator above evaluates expressions *during parsing* (embedded actions).  For a real language, you want to:
- Check for errors across the whole program before running anything
- Optimize the tree before evaluating
- Generate code rather than evaluate directly

To do this, the grammar rules must **build a tree** rather than compute a value.

## 4.2 AST in C

<!-- run: id=cs374-tutorial-flex-bison-complete-8 viz=show -->
```c
/* ast.h */
#ifndef AST_H
#define AST_H

typedef enum {
    AST_NUM, AST_VAR,
    AST_BINOP, AST_UNARY,
    AST_ASSIGN, AST_SEQ
} AstKind;

typedef struct Ast {
    AstKind kind;
    union {
        double       num;
        char        *var;
        struct { char op; struct Ast *left, *right; } binop;
        struct { char op; struct Ast *operand; }      unary;
        struct { char *name; struct Ast *value; }     assign;
        struct { struct Ast *first, *rest; }          seq;
    };
} Ast;

Ast *ast_num(double val);
Ast *ast_var(char *name);
Ast *ast_binop(char op, Ast *left, Ast *right);
Ast *ast_unary(char op, Ast *operand);
Ast *ast_assign(char *name, Ast *value);

void ast_print(Ast *node, int indent);
double ast_eval(Ast *node);
void ast_free(Ast *node);

#endif
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-8) <!-- code-viz link -->

<!-- run: id=cs374-tutorial-flex-bison-complete-9 viz=show -->
```c
/* ast.c - implementation */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "ast.h"

Ast *ast_num(double val) {
    Ast *n = malloc(sizeof(Ast));
    n->kind = AST_NUM; n->num = val; return n;
}

Ast *ast_var(char *name) {
    Ast *n = malloc(sizeof(Ast));
    n->kind = AST_VAR; n->var = strdup(name); return n;
}

Ast *ast_binop(char op, Ast *left, Ast *right) {
    Ast *n = malloc(sizeof(Ast));
    n->kind = AST_BINOP; n->binop.op = op;
    n->binop.left = left; n->binop.right = right; return n;
}

void ast_print(Ast *node, int indent) {
    if (!node) return;
    for (int i = 0; i < indent; i++) printf("  ");
    switch (node->kind) {
        case AST_NUM:   printf("Num(%g)\n", node->num); break;
        case AST_VAR:   printf("Var(%s)\n", node->var); break;
        case AST_BINOP: printf("BinOp(%c)\n", node->binop.op);
                        ast_print(node->binop.left,  indent+1);
                        ast_print(node->binop.right, indent+1); break;
        default:        printf("???\n");
    }
}
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-9) <!-- code-viz link -->

## 4.3 Grammar Rules That Build Trees

<!-- run: id=cs374-tutorial-flex-bison-complete-10 viz=show -->
```c
/* In the .y file, change the expr rules: */

%type <ast_ptr> expr stmt

expr:
    NUMBER              { $$ = ast_num((double)$1); }
  | FLOAT               { $$ = ast_num($1); }
  | IDENT               { $$ = ast_var($1); free($1); }
  | expr '+' expr       { $$ = ast_binop('+', $1, $3); }
  | expr '-' expr       { $$ = ast_binop('-', $1, $3); }
  | expr '*' expr       { $$ = ast_binop('*', $1, $3); }
  | expr '/' expr       { $$ = ast_binop('/', $1, $3); }
  | expr '^' expr       { $$ = ast_binop('^', $1, $3); }
  | '-' expr %prec UMINUS  { $$ = ast_unary('-', $2); }
  | '(' expr ')'        { $$ = $2; }
  ;
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-10) <!-- code-viz link -->

## 4.4 A Complete Calculator: Build a Tree, Print It, Evaluate It

Here is the whole idea in one small program.  The grammar builds a tree as it reduces, and only then do we print the tree and evaluate it.  The precedence here comes from the grammar levels (`expression`, `term`, `factor`), not from `%left` declarations, so you can compare it with the recursive descent parser, which has the same three levels.

The tree, in `calc.h`:

<!-- run: id=cs374-tutorial-flex-bison-complete-11 viz=show -->
```c
#ifndef CALC_H
#define CALC_H

typedef enum {
    NODE_NUMBER, NODE_ADD, NODE_SUBTRACT, NODE_MULTIPLY, NODE_DIVIDE
} NodeType;

typedef struct Node {
    NodeType type;
    struct Node *left;
    struct Node *right;
    double value;              /* used only by NODE_NUMBER */
} Node;

Node *create_node(NodeType type, Node *left, Node *right, double value);
double eval(Node *node);
void print_tree(Node *node, int depth);

#endif
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-11) <!-- code-viz link -->

Creating, evaluating, and printing nodes, in `calc.c`.  `eval` and `print_tree` are both recursive walks of the tree:

<!-- run: id=cs374-tutorial-flex-bison-complete-12 viz=show -->
```c
#include <stdio.h>
#include <stdlib.h>
#include "calc.h"

Node *create_node(NodeType type, Node *left, Node *right, double value) {
    Node *node = malloc(sizeof(Node));
    node->type = type;
    node->left = left;
    node->right = right;
    node->value = value;
    return node;
}

double eval(Node *node) {
    switch (node->type) {
        case NODE_NUMBER:   return node->value;
        case NODE_ADD:      return eval(node->left) + eval(node->right);
        case NODE_SUBTRACT: return eval(node->left) - eval(node->right);
        case NODE_MULTIPLY: return eval(node->left) * eval(node->right);
        case NODE_DIVIDE:   return eval(node->left) / eval(node->right);
    }
    return 0;
}

void print_tree(Node *node, int depth) {
    if (!node) return;
    for (int i = 0; i < depth; i++) printf("  ");
    switch (node->type) {
        case NODE_NUMBER:   printf("Number: %f\n", node->value); break;
        case NODE_ADD:      printf("Add:\n"); break;
        case NODE_SUBTRACT: printf("Subtract:\n"); break;
        case NODE_MULTIPLY: printf("Multiply:\n"); break;
        case NODE_DIVIDE:   printf("Divide:\n"); break;
    }
    print_tree(node->left, depth + 1);
    print_tree(node->right, depth + 1);
}
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-12) <!-- code-viz link -->

The lexer, `calc.l`.  With a `%union`, the lexer stores into the union member that the token declares, `yylval.number`, and not into `yylval` itself:

<!-- run: id=cs374-tutorial-flex-bison-complete-13 viz=show -->
```c
%{
#include <stdio.h>
#include <stdlib.h>
#include "calc.h"
#include "calc.tab.h"
%}
%option noyywrap

%%
[0-9]+(\.[0-9]+)?  { yylval.number = atof(yytext); return NUMBER; }
"+"                { return ADD; }
"-"                { return SUBTRACT; }
"*"                { return MULTIPLY; }
"/"                { return DIVIDE; }
"("                { return LPAREN; }
")"                { return RPAREN; }
\n                 { return '\n'; }
[ \t]+             { /* skip */ }
.                  { fprintf(stderr, "Unexpected character: %s\n", yytext); exit(1); }
%%
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-13) <!-- code-viz link -->

The grammar, `calc.y`.  Each action builds one node from the nodes of its children, and the `line` rule is what uses the finished tree:

```c
%{
#include <stdio.h>
#include "calc.h"
int yylex(void);
void yyerror(const char *msg) { fprintf(stderr, "%s\n", msg); }
%}

%union {
    double number;
    Node *node;
}

%token <number> NUMBER
%token ADD SUBTRACT MULTIPLY DIVIDE LPAREN RPAREN
%type <node> expression term factor

%%
program:
      /* empty */
    | program line
    ;

line:
      '\n'
    | expression '\n'  {
          printf("Syntax Tree:\n");
          print_tree($1, 0);
          printf("Result: %f\n", eval($1));
      }
    ;

expression:
      expression ADD term       { $$ = create_node(NODE_ADD, $1, $3, 0); }
    | expression SUBTRACT term  { $$ = create_node(NODE_SUBTRACT, $1, $3, 0); }
    | term                      { $$ = $1; }
    ;

term:
      term MULTIPLY factor      { $$ = create_node(NODE_MULTIPLY, $1, $3, 0); }
    | term DIVIDE factor        { $$ = create_node(NODE_DIVIDE, $1, $3, 0); }
    | factor                    { $$ = $1; }
    ;

factor:
      NUMBER                    { $$ = create_node(NODE_NUMBER, NULL, NULL, $1); }
    | LPAREN expression RPAREN  { $$ = $2; }
    ;
%%

int main(void) {
    return yyparse();
}
```

Build and run it:

<!-- run: id=cs374-tutorial-flex-bison-complete-14 viz=show -->
```bash
bison -d calc.y
flex calc.l
gcc calc.tab.c lex.yy.c calc.c -o calc
echo '3 + 5 * (2 - 8)' | ./calc
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-14) <!-- code-viz link -->

> **You should see.**
>
> ```text
> Syntax Tree:
> Add:
>   Number: 3.000000
>   Multiply:
>     Number: 5.000000
>     Subtract:
>       Number: 2.000000
>       Number: 8.000000
> Result: -27.000000
> ```

The shape of the tree is the precedence: `Multiply` sits below `Add`, so it runs first.

## 4.5 Variables: Assignment and Lookup

If C is new to you, [C for Flex and Bison]({{ site.baseurl }}/Tutorials/CForFlexAndBison) covers the structs, pointers, and strings used from here on.

A variable needs two new tokens and two new grammar rules.  `x = 3` stores a value under a name, and `x` reads it back.  The place that holds the names is the *symbol table*.

```c
expr: T_ID T_ASSIGN expr line
expr: T_ID
```

In a calculator that computes as it parses, as in Part 3, the `T_ID` action looks up `$1` in the symbol table and sets `$$` to the value it finds there.  The `T_ASSIGN` action inserts `$1` into the symbol table with the value `$3`.  Our tree version waits: the `T_ID` action makes a variable node, and `eval` looks the name up when it reaches that node.

Add these to the program in Section 4.4.  In `calc.l`, above the `"+"` rule, along with `#include <string.h>` at the top:

```c
[a-zA-Z_][a-zA-Z0-9_]*  { yylval.name = strdup(yytext); return T_ID; }
"="                { return T_ASSIGN; }
```

In `calc.y`, add `char *name;` to the `%union`, then:

<!-- run: id=cs374-tutorial-flex-bison-complete-15 viz=show -->
```c
%token <name> T_ID
%token T_ASSIGN

/* a new alternative of line */
    | T_ID T_ASSIGN expression '\n'  { set_var($1, eval($3)); }

/* a new alternative of factor */
    | T_ID                      { $$ = create_var($1); }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-15) <!-- code-viz link -->

In `calc.h`, add `NODE_VAR` to the enum and `char *name;` to `Node`, and declare the three new functions.  In `calc.c`, include `<string.h>`, add `case NODE_VAR: return get_var(node->name);` to `eval`, add a matching `case` to `print_tree`, and add the symbol table.  C has no dictionary, so a short linked list of name and value pairs stands in for one:

<!-- run: id=cs374-tutorial-flex-bison-complete-16 viz=show -->
```c
Node *create_var(char *name) {
    Node *node = create_node(NODE_VAR, NULL, NULL, 0);
    node->name = name;
    return node;
}

/* The symbol table: an array of name and value pairs. */
static struct { char *name; double value; } table[100];
static int table_size = 0;

void set_var(char *name, double value) {
    for (int i = 0; i < table_size; i++) {
        if (strcmp(table[i].name, name) == 0) {   /* already there: update it */
            table[i].value = value;
            return;
        }
    }
    table[table_size].name = name;                /* new name: add it */
    table[table_size].value = value;
    table_size++;
}

double get_var(char *name) {
    for (int i = 0; i < table_size; i++) {
        if (strcmp(table[i].name, name) == 0) return table[i].value;
    }
    fprintf(stderr, "undefined variable: %s\n", name);
    exit(1);
}
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-16) <!-- code-viz link -->

```bash
printf 'x = 3\nx = x + 4\nx * 2\n' | ./calc
```

> **You should see** a tree with `Variable: x` in it, and `Result: 14.000000`.  The Bison rule lives at the `line` level because making assignment an `expression` here would add a shift-reduce conflict on `+`.

## 4.6 Scope: A Linked List of Symbol Tables

One symbol table has only one `x`, so a block cannot have its own `x` and then give the old one back.  The fix is one table per scope, with each table linked to the scope around it:

```text
current --> [ x = 10 ]          the block's scope
                |  parent
                v
            [ x = 1, y = 20 ]   the global scope
```

A lookup checks the current table, then follows the links outward, and stops at the first match.  That first match is why the inner `x` shadows the outer one.  Leaving a block moves `current` back to the parent, and the outer `x` is visible again.

We now need to tell a new variable from an update, so `let x = 3` defines `x` in the current scope, and `x = 3` walks outward and updates the `x` it finds.  Replace the symbol table in `calc.c` from Section 4.5 with this, and declare `define_var`, `push_scope`, and `pop_scope` in `calc.h`:

<!-- run: id=cs374-tutorial-flex-bison-complete-17 viz=show -->
```c
/* One scope: its own list of names, and a link to the enclosing scope. */
typedef struct Var {
    char *name;
    double value;
    struct Var *next;
} Var;

typedef struct Scope {
    Var *vars;
    struct Scope *parent;
} Scope;

static Scope global = { NULL, NULL };
static Scope *current = &global;

void push_scope(void) {
    Scope *s = malloc(sizeof(Scope));
    s->vars = NULL;
    s->parent = current;
    current = s;
}

void pop_scope(void) {
    current = current->parent;
}

/* Find a name in one scope, or return NULL. */
static Var *find(Scope *s, char *name) {
    for (Var *v = s->vars; v; v = v->next) {
        if (strcmp(v->name, name) == 0) return v;
    }
    return NULL;
}

/* let x = 3: create x in the current scope only. */
void define_var(char *name, double value) {
    Var *v = malloc(sizeof(Var));
    v->name = name;
    v->value = value;
    v->next = current->vars;
    current->vars = v;
}

/* x = 3: walk outward and update the x we find. */
void set_var(char *name, double value) {
    for (Scope *s = current; s; s = s->parent) {
        Var *v = find(s, name);
        if (v) { v->value = value; return; }
    }
    fprintf(stderr, "undefined variable: %s\n", name);
    exit(1);
}

/* x: walk outward and read the first x we find. */
double get_var(char *name) {
    for (Scope *s = current; s; s = s->parent) {
        Var *v = find(s, name);
        if (v) return v->value;
    }
    fprintf(stderr, "undefined variable: %s\n", name);
    exit(1);
}
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-17) <!-- code-viz link -->

In `calc.l`, above the `T_ID` rule, because `let` must win the tie against `T_ID`:

<!-- run: id=cs374-tutorial-flex-bison-complete-18 viz=show -->
```c
"let"              { return T_LET; }
"{"                { return LBRACE; }
"}"                { return RBRACE; }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-18) <!-- code-viz link -->

In `calc.y`, declare the tokens with `%token T_ASSIGN T_LET LBRACE RBRACE`, and make these the alternatives of `line`.  `push_scope()` is an action in the middle of a rule, so it runs as soon as the parser reads `{`.  This calculator runs each line as soon as it reduces, so the scope is correct when the block's lines run:

<!-- run: id=cs374-tutorial-flex-bison-complete-19 viz=show -->
```c
    | T_LET T_ID T_ASSIGN expression '\n'  { define_var($2, eval($4)); }
    | T_ID T_ASSIGN expression '\n'        { set_var($1, eval($3)); }
    | LBRACE { push_scope(); } program RBRACE '\n'  { pop_scope(); }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-19) <!-- code-viz link -->

Save this as `scope.txt`:

```text
let x = 1
let y = 2
{
  let x = 10
  y = 20
  x + y
}
x + y
```

```bash
./calc < scope.txt | grep Result
```

> **You should see.**
>
> ```text
> Result: 30.000000
> Result: 21.000000
> ```
>
> Inside the block, `x` is the inner 10 and `y` is the outer `y`, now 20.  After the block, the inner `x` is gone, the outer `x` is 1 again, and the update to `y` remains.  The [Scope Chains and Closures activity]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-scope-chains.md) builds the same chain in Python.

---

# Part 5: Error Recovery

## 5.1 The `error` Token

Bison provides a special `error` token for error recovery.  When a syntax error occurs, Bison pops the stack until it finds a state where `error` can shift, then discards tokens until it finds one the grammar expects.

<!-- run: id=cs374-tutorial-flex-bison-complete-20 viz=show -->
```c
stmt:
    expr '\n'           { printf("= %g\n", $1); }
  | error '\n'          {
        /* Recover at end of line: discard the bad expression */
        fprintf(stderr, "[parser] Skipping bad expression\n");
        yyerrok;         /* reset error state */
    }
  ;
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-20) <!-- code-viz link -->

With this rule, a syntax error on one line does not abort the entire session; the parser recovers and tries the next line.

---

# Part 6: Adding More Language Features

## 6.1 Comparison Operators

<!-- run: id=cs374-tutorial-flex-bison-complete-21 viz=show -->
```c
/* Add to the .y precedence declarations: */
%left  '<' '>' LE GE EQ NEQ
%token LE GEQ EQ NEQ       /* two-character operators */

/* Add to grammar rules: */
| expr '<'  expr  { $$ = ($1 <  $3) ? 1.0 : 0.0; }
| expr '>'  expr  { $$ = ($1 >  $3) ? 1.0 : 0.0; }
| expr LE   expr  { $$ = ($1 <= $3) ? 1.0 : 0.0; }
| expr GEQ  expr  { $$ = ($1 >= $3) ? 1.0 : 0.0; }
| expr EQ   expr  { $$ = ($1 == $3) ? 1.0 : 0.0; }
| expr NEQ  expr  { $$ = ($1 != $3) ? 1.0 : 0.0; }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-21) <!-- code-viz link -->

## 6.2 If-Then-Else

<!-- run: id=cs374-tutorial-flex-bison-complete-22 viz=show -->
```c
%token IF THEN ELSE

/* Add to grammar: */
| IF expr THEN expr ELSE expr  { $$ = ($2 != 0.0) ? $4 : $6; }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-22) <!-- code-viz link -->

## 6.3 While Loops (with AST approach)

<!-- run: id=cs374-tutorial-flex-bison-complete-23 viz=show -->
```c
/* AST node for while: */
typedef struct { Ast *cond; Ast *body; } WhileNode;

/* Grammar: */
| WHILE expr DO stmt_list END  {
    $$ = ast_while($2, $4);
}
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-23) <!-- code-viz link -->

---

# Part 7: Common Pitfalls and Debugging

## 7.1 Shift-Reduce Conflicts

When Bison reports "N shift/reduce conflicts", it means the grammar is ambiguous in a way that one token of lookahead cannot resolve.  Bison's default is to **shift** (which is usually right for operator precedence, left recursion, and dangling else).

**To see what's happening:** add `--report=all` to your bison command; it generates a `.output` file showing every state and every conflict.

```bash
bison -d --report=all calc.y
cat calc.output | grep -A5 "State "
```

## 7.2 Dangling Else

The grammar `if expr then stmt | if expr then stmt else stmt` has a classic shift-reduce conflict at `else`.  Bison's shift default is the right behavior (match else with nearest if), but it is cleaner to make it explicit:

```c
%precedence THEN
%precedence ELSE    /* higher: shifts else before reducing the inner if */
```

## 7.3 Memory in Semantic Values

When you `strdup` a string in the lexer (`yylval.sval = strdup(yytext)`), the grammar rules that consume it are responsible for `free`-ing it.  Failing to do so is a memory leak.  In the AST approach, the AST takes ownership and `ast_free` handles deallocation.

## 7.4 Debugging Flex Rules

Add `%option debug` to your flex file and set the environment variable `FLEXDBG=1` before running.  This prints every rule that fires.

---

# Part 8: Complete Example Makefile and Directory Layout

```
mylan/
|-- Makefile
|-- lexer.l      (Flex)
|-- parser.y     (Bison)
|-- ast.h
|-- ast.c
|-- eval.c
|-- symtable.h
|-- symtable.c
`-- main.c       (optional: if main is not in parser.y)
```

<!-- run: id=cs374-tutorial-flex-bison-complete-24 viz=show -->
```makefile
CC      = gcc
CFLAGS  = -Wall -Wextra -g -I.
LDFLAGS = -lfl -lm

SRCS    = parser.tab.c lex.yy.c ast.c symtable.c
TARGET  = mylan

$(TARGET): $(SRCS)
	$(CC) $(CFLAGS) -o $@ $^ $(LDFLAGS)

parser.tab.c parser.tab.h: parser.y
	bison -d -o parser.tab.c parser.y

lex.yy.c: lexer.l parser.tab.h
	flex -o lex.yy.c lexer.l

clean:
	rm -f $(TARGET) parser.tab.c parser.tab.h lex.yy.c
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-24) <!-- code-viz link -->

---

# Part 9: From Calculator to Language

The calculator is one step from a complete language.  The progression:

| Addition | Flex Change | Bison Change |
|---|---|---|
| String literals | `\"[^\"]*\"` rule | `STRING` token type, `%token <sval>` |
| Boolean literals | `"true"` / `"false"` rules | `BOOL` token, separate type |
| Function definitions | `"fun"`, `"->"` | `fun_def` production, AST node |
| Function calls | no change | `expr expr` (left-associative `app`) |
| Blocks / sequencing | `";"` or newline | `stmt_list` production |
| Lists | `"["`, `"]"`, `","` | `list_expr` production |

Each addition requires: (1) updating the lexer rules, (2) updating the grammar, (3) adding AST node types, (4) adding eval cases.  The structure remains the same.

---

# Part 10: A Tiny Scheme in Flex and Bison

Scheme's syntax is nearly all parentheses, so a small piece of it makes a good second grammar.  This one has arithmetic, `define`, and variable lookup, computes as it parses, and stores definitions in a linked list.

Save this as `scheme.l`:

```text
%option noyywrap noinput nounput
%{
#include <stdlib.h>
#include <string.h>
#include "parser.tab.h"
%}

%%
[ \t\r\n]+             { /* skip whitespace */ }
;.*                    { /* a comment runs to the end of the line */ }
"define"               { return DEFINE; }
-?[0-9]+               { yylval.num = atoi(yytext); return NUMBER; }
[a-zA-Z_][a-zA-Z0-9_]* { yylval.sym = strdup(yytext); return SYMBOL; }
.                      { return yytext[0]; }
%%
```

Single-character tokens such as `(` and `+` come through the last rule, which returns the character itself.  The minus sign needs no special case, because `-?[0-9]+` only matches when a digit follows.  Save this as `scheme.y`:

```text
%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int yylex(void);
void yyerror(const char *s) { fprintf(stderr, "error: %s\n", s); }

/* The symbol table is a linked list: a new definition goes on the front. */
typedef struct Symbol {
    char *name;
    int value;
    struct Symbol *next;
} Symbol;

static Symbol *table = NULL;

static void define(char *name, int value) {
    Symbol *s = malloc(sizeof(Symbol));
    s->name = name;
    s->value = value;
    s->next = table;
    table = s;
}

static int lookup(const char *name) {
    for (Symbol *s = table; s != NULL; s = s->next)
        if (strcmp(s->name, name) == 0)
            return s->value;
    fprintf(stderr, "error: undefined symbol '%s'\n", name);
    return 0;
}
%}

%union {
    int num;
    char *sym;
}
%token <num> NUMBER
%token <sym> SYMBOL
%token DEFINE
%type <num> expr

%%
program
    : %empty
    | program form
    ;
form
    : '(' DEFINE SYMBOL expr ')'  { define($3, $4); printf("%s = %d\n", $3, $4); }
    | expr                        { printf("%d\n", $1); }
    ;
expr
    : NUMBER                { $$ = $1; }
    | SYMBOL                { $$ = lookup($1); }
    | '(' '+' expr expr ')' { $$ = $3 + $4; }
    | '(' '-' expr expr ')' { $$ = $3 - $4; }
    | '(' '*' expr expr ')' { $$ = $3 * $4; }
    | '(' '/' expr expr ')' {
          if ($4 == 0) { yyerror("division by zero"); $$ = 0; }
          else $$ = $3 / $4;
      }
    ;
%%

int main(void) { return yyparse(); }
```

Two details are easy to get wrong.  Every token that carries a value needs its type, as in `%token <num> NUMBER`, or Bison stops with "`$1` of 'expr' has no declared type."  And a `form` is either a definition or an `expr`, with no extra parentheses of its own, so that `(+ 1 2)` works at the top level.

The symbol table has the same shape as one scope in [section 4.6](#46-scope-a-linked-list-of-symbol-tables).  `define` puts a new entry on the front of the list, and `lookup` walks from the front, so the newest definition of a name wins.

Save this as `Makefile`, with a tab at the start of each command line:

<!-- run: id=cs374-tutorial-flex-bison-complete-25 viz=show -->
```make
all: scheme

scheme: scheme.y scheme.l
	bison -d -o parser.tab.c scheme.y
	flex scheme.l
	gcc parser.tab.c lex.yy.c -o scheme

clean:
	rm -f parser.tab.c parser.tab.h lex.yy.c scheme
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/?mode=explain#cs374-tutorial-flex-bison-complete-25) <!-- code-viz link -->

Save this as `tests.scm`:

```text
; arithmetic with no definitions
(+ 1 2)
(* (+ 1 2) (- 10 4))
; a definition, then a lookup
(define x 5)
(+ x 2)
; a later definition goes on the front of the list, so it wins
(define x 100)
(+ x 2)
y
(/ 7 0)
```

```bash
make
./scheme < tests.scm
```

```text
3
18
x = 5
7
x = 100
102
error: undefined symbol 'y'
0
error: division by zero
0
```

---

## Further Reading

- Levine, John.  *Flex & Bison* (O'Reilly, 2009).  The definitive practical reference; covers everything in this tutorial and much more.
- The Bison manual: `info bison` or online.  Covers LALR, GLR, push parsers, named references, and error recovery in depth.
- The Flex manual: `info flex` or online.  Covers start conditions, multiple input files, `%option`, and C++ lexers.
- Johnson, Stephen C. "Yacc: Yet Another Compiler-Compiler."  Bell Labs, 1975.  The original yacc paper; still readable and historically illuminating.
- Aho, Lam, Sethi, Ullman.  *Compilers* (Dragon Book), Chapter 4: the theory behind what flex/bison generate.

---

# Appendix: How Bison Builds Its Tables, LR(0) Items and the Canonical Collection

This appendix is the theory behind the `--report=all` output you met in Part 7 and behind the Lexer assignment's generator-toolchain direction and the Team Language Project's Interpreter route: how Bison turns your grammar into the ACTION and GOTO tables that drive `yyparse`.

## A.1 How Yacc Parses: LR Items, States, and the LALR(1) Idea

Yacc builds a shift-reduce parser driven by a finite automaton over grammar items.  An **LR(0) item** is a production with a dot marking parsing progress, such as

$$
\texttt{expr} \rightarrow \texttt{expr} \cdot \texttt{'*'}\ \texttt{expr}
$$

which reads "we have parsed the left operand and will accept this production if `'*'` and another `expr` come next."  The parser generator closes sets of items into **states**, connects them with transitions on grammar symbols, and emits two tables: an **action** table (shift, reduce, accept, or error, indexed by state and lookahead token) and a **goto** table (next state after a reduction).  At run time the parser itself is tiny, which is the point: a loop, a stack, and table lookups, running in $O(n)$ time and using stack space proportional to the deepest nesting in the input.

### Pseudocode

```
function LR-PARSE(tokens):
    push state 0
    a = first token
    loop:
        s = state on top of stack
        if ACTION[s, a] = shift t:
            push a, push state t
            a = next token
        else if ACTION[s, a] = reduce (A -> beta):
            pop 2 * |beta| entries
            t = state now on top
            push A, push GOTO[t, A]
            (run the semantic action for A -> beta here)
        else if ACTION[s, a] = accept:
            return the finished parse
        else:
            report syntax error at a
```

## A.2 A Shift-Reduce Parse You Can Watch

**What you are about to see:** The pseudocode above describes LR parsing in the abstract; this model makes it concrete by running it step by step for a small arithmetic grammar.  You will see the two-stack (state stack + symbol stack) loop in action and read a printed trace of every shift and reduce decision.  Pay attention to the moment when the parser chooses to shift `*` rather than reducing an already-complete `+` expression; that single decision is where operator precedence lives in an LR parser, and spotting it in the trace will make the conflict discussion that follows much easier to understand.

Before reading the bison output, run the algorithm yourself on a tiny grammar.  The code below simulates a shift-reduce parser for simple arithmetic expressions (`n + n * n`) with an explicit stack and action trace, the same algorithm bison generates for the calculator, just with a hand-written action table instead of a generated one.

<!-- run: id=cs374-tutorial-flex-bison-complete-5 viz=env -->
```python
# Shift-reduce parser trace for: E -> E+T | T,  T -> T*F | F,  F -> (E) | n
# ACTION table and GOTO table are encoded as dicts (state, symbol) -> action.
# Actions: ("shift", next_state), ("reduce", rule), "accept", "error"

# Grammar rules: name -> (symbols_to_pop, nonterminal_to_push)
RULES = {
    "E->E+T": (3, "E"),  # pop E, +, T  -> push E
    "E->T":   (1, "E"),
    "T->T*F": (3, "T"),
    "T->F":   (1, "T"),
    "F->n":   (1, "F"),
    "F->(E)": (3, "F"),  # pop (, E, )  -> push F
}

# Minimal LR(0) action table for this grammar (hand-constructed, state 0-11)
ACTION = {
    (0,"n"):  ("shift",5),  (0,"("):  ("shift",4),
    (1,"+"):  ("shift",6),  (1,"$"):  "accept",
    (2,"+"):  ("reduce","E->T"), (2,"*"): ("shift",7), (2,"$"): ("reduce","E->T"),
    (3,"+"):  ("reduce","T->F"), (3,"*"): ("reduce","T->F"), (3,"$"): ("reduce","T->F"),
    (4,"n"):  ("shift",5),  (4,"("):  ("shift",4),
    (5,"+"):  ("reduce","F->n"), (5,"*"): ("reduce","F->n"), (5,"$"): ("reduce","F->n"),
    (6,"n"):  ("shift",5),  (6,"("):  ("shift",4),
    (7,"n"):  ("shift",5),  (7,"("):  ("shift",4),
    (8,"+"):  ("shift",6),  (8,")"):  ("shift",11),
    (9,"+"):  ("reduce","E->E+T"), (9,"*"): ("shift",7),
              (9,")"): ("reduce","E->E+T"), (9,"$"): ("reduce","E->E+T"),
    (10,"+"): ("reduce","T->T*F"), (10,"*"): ("reduce","T->T*F"),
              (10,")"): ("reduce","T->T*F"), (10,"$"): ("reduce","T->T*F"),
    (11,"+"): ("reduce","F->(E)"), (11,"*"): ("reduce","F->(E)"),
              (11,")"): ("reduce","F->(E)"), (11,"$"): ("reduce","F->(E)"),
}
GOTO = {
    (0,"E"):1, (0,"T"):2, (0,"F"):3,
    (4,"E"):8, (4,"T"):2, (4,"F"):3,
    (6,"T"):9, (6,"F"):3,
    (7,"F"):10,
}

def lr_parse(tokens):
    tokens = tokens + ["$"]
    stack = [0]        # state stack
    sym_stack = []     # symbol stack (for display)
    pos = 0

    print(f"{'Stack':35} {'Remaining':18} Action")
    print("-" * 75)

    while True:
        state = stack[-1]
        tok   = tokens[pos]
        disp_stack = " ".join(str(x) for x in sym_stack) or "⊥"
        disp_rest  = " ".join(tokens[pos:])
        action = ACTION.get((state, tok), "error")

        if action == "accept":
            print(f"{disp_stack:35} {disp_rest:18} ACCEPT OK")
            return
        elif action == "error":
            print(f"{disp_stack:35} {disp_rest:18} ERROR at {tok!r}")
            return
        elif action[0] == "shift":
            _, next_state = action
            print(f"{disp_stack:35} {disp_rest:18} SHIFT  {tok} -> state {next_state}")
            sym_stack.append(tok); stack.append(next_state); pos += 1
        elif action[0] == "reduce":
            rule = action[1]
            pop_n, lhs = RULES[rule]
            for _ in range(pop_n): sym_stack.pop(); stack.pop()
            top = stack[-1]
            goto_state = GOTO[(top, lhs)]
            sym_stack.append(lhs); stack.append(goto_state)
            print(f"{disp_stack:35} {disp_rest:18} REDUCE {rule}")

print("=== n + n * n (right operand tighter) ===")
lr_parse(["n", "+", "n", "*", "n"])
print()
print("=== n * n + n (left operand tighter) ===")
lr_parse(["n", "*", "n", "+", "n"])
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-tutorial-flex-bison-complete-5) <!-- code-viz link -->

### Questions to Consider

- In the first trace (`n + n * n`), at what point does the parser shift `*` instead of reducing the first `n + n`?  What state and lookahead determine this decision?
- In the RULES table, `"E->E+T": (3, "E")` pops 3 symbols.  What are those 3 symbols, and why does popping them from the stack correspond to "recognizing a complete E+T"?
- If you added `"E->E+E"` to the grammar (making addition left-recursive in a second way), which `ACTION` table entry would conflict with an existing one?  This is a shift/reduce conflict; identify the state and the competing actions.

---

LALR(1) is LR(1) with merged states.  Full LR(1) tables distinguish states by lookahead and grow large; LALR(1) merges LR(1) states that share the same item cores, keeping the table compact at the cost of accepting a slightly smaller family of grammars.  The calculator grammar from Part 3 builds cleanly under LALR(1): the grammar is deliberately ambiguous (`expr '+' expr` and friends), but every conflict is resolved by the `%left`/`%right` precedence declarations.  You can verify with `bison -v calc.y`, which writes the full automaton, every state and item set, to `calc.output`, the same report `--report=all` produces in Part 7.1.  Reading that file once, slowly, will teach you more about LR parsing than any lecture, and the experiment below has you do exactly that.

Conflicts are the diagnostic signal.  A **shift/reduce conflict** means some state sees a lookahead for which both shifting and reducing are table-legal; a **reduce/reduce conflict** means two completed productions compete.  (Part 7.1 covers Bison's default resolution, shift, and how to inspect conflicts with `--report=all`.)  The calculator grammar produces no unresolved conflicts, but you will manufacture one, deliberately, in a moment, because learning to read conflict reports is the practical skill that separates people who can use parser generators from people who fight them.

> **Watch out!**  Bison resolves shift/reduce conflicts silently by defaulting to *shift*, but it still prints a warning.  Never ignore that warning: if your grammar has a conflict you did not anticipate, the silent default resolution may produce parse trees that are subtly wrong and very difficult to debug downstream.  Always read the `.output` file and confirm that the chosen resolution matches your intent.

---

### Try It: Manufacture a Conflict

Make exactly one of the following edits to `calc.y` from Part 3, then rebuild with `bison -v calc.y`:

1.  Comment out the `%left '+' '-'` and `%left '*' '/'` precedence declarations.
2.  Add a redundant second copy of the production `expr : '(' expr ')'`.

Using only bison's stderr output and the `.output` file, identify which conflict type each edit produces (shift/reduce or reduce/reduce), and point to the state and item set where it arises.  Record the state number and one sentence of explanation, then undo the edit and confirm the conflicts disappear.

---

## A.3 LR(0) Items and the Canonical Collection

An LR(0) item is a production with a bookmark (the dot) that says "I have seen this much of the right-hand side so far."  The set of all possible bookmarked states the parser could be in, connected by transitions, forms a finite automaton, the "canonical collection."  Understanding this automaton is the key to understanding what shift-reduce conflicts mean and why some grammars are hard to parse.

Two item positions matter most:

$$
E' \to E\ \bullet \qquad \text{(E has been seen; we might reduce)}
$$
$$
E' \to \bullet\ E \qquad \text{(we are about to see E)}
$$

The **closure** of a set of items: if $$[A \to \alpha \bullet B \beta]$$ is in the set and $$B \to \gamma$$ is a production, add $$[B \to \bullet \gamma]$$.

The **goto** function: $$\mathrm{goto}(I, X)$$ = closure of all items in $$I$$ where the dot is advanced over $$X$$.

> **Watch out!**  The closure operation adds items for every production of each nonterminal that appears after a dot, including transitively.  A single starting item can generate a large closure.  Students often compute closure for only the directly referenced nonterminal and miss the transitive additions.

<!-- run: id=cs374-tutorial-flex-bison-complete-6 viz=env -->
```python
# LR(0) item construction for a simpler grammar: S' -> S, S -> ( S ) | x
simple_grammar = {
    "S'": [["S"]],
    "S":  [["(", "S", ")"], ["x"]],
}

def closure(items, grammar):
    result = set(items)
    changed = True
    while changed:
        changed = False
        for (nt, prod, dot) in list(result):
            if dot < len(prod):
                sym = prod[dot]
                if sym in grammar:
                    for p in grammar[sym]:
                        item = (sym, tuple(p), 0)
                        if item not in result:
                            result.add(item)
                            changed = True
    return frozenset(result)

def goto_set(items, sym, grammar):
    advanced = set()
    for (nt, prod, dot) in items:
        if dot < len(prod) and prod[dot] == sym:
            advanced.add((nt, prod, dot + 1))
    return closure(advanced, grammar) if advanced else frozenset()

# Build all item sets
start_item = ("S'", tuple(simple_grammar["S'"][0]), 0)
start_set  = closure({start_item}, simple_grammar)
states     = [start_set]
state_map  = {start_set: 0}
transitions= {}

to_process = [start_set]
all_syms   = list(simple_grammar.keys()) + ['(', ')', 'x']

while to_process:
    current = to_process.pop()
    s_id    = state_map[current]
    for sym in all_syms:
        g = goto_set(current, sym, simple_grammar)
        if g:
            if g not in state_map:
                state_map[g] = len(states)
                states.append(g)
                to_process.append(g)
            transitions[(s_id, sym)] = state_map[g]

print(f"LR(0) automaton: {len(states)} states")
for sid, items in enumerate(states):
    print(f"\nState {sid}:")
    for nt, prod, dot in sorted(items):
        before = " ".join(prod[:dot])
        after  = " ".join(prod[dot:])
        print(f"  {nt} -> {before} . {after}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374-Fall2026/viz/#cs374-tutorial-flex-bison-complete-6) <!-- code-viz link -->

The ACTION and GOTO tables Bison emits are read straight off this automaton: transitions on terminals become shift entries, transitions on nonterminals become goto entries, and any state containing a dot-at-the-end item becomes a reduce, with the LALR(1) lookahead sets deciding *which* lookahead tokens trigger each reduction.  When two of those rules claim the same table cell, you get exactly the shift/reduce and reduce/reduce conflicts described in Part 7.1 and manufactured in the experiment above.

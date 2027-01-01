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

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain&tour=walkthrough#cs374-tutorial-flex-bison-complete-5) <!-- code-viz walkthrough link -->

By the end of this tutorial, you will have:

- A working Flex lexer (`.l`) for integers, floats, identifiers and operators
- A working Bison grammar (`.y`) with correct precedence and associativity
- A calculator that evaluates expressions and stores variables
- One extension of your own (comparison operators or a print statement)
- The link back to your hand-written lexer and recursive-descent parser

This tutorial builds a running calculator with **Flex** (lexer generator) and **Bison** (parser generator), then grows it toward a full language.  Your hand-written lexer and parser gave you understanding; real languages use generated parsers for reliability and speed (GCC, PostgreSQL, PHP and Ruby all used Flex/Bison grammars).

---

# Part 1: Installation and "Hello, Flex"

## 1.1 Check Your Installation

<!-- run: id=cs374-tutorial-flex-bison-complete-1 viz=show -->
```bash
flex --version    # should show 2.6.x or later
bison --version   # should show 3.x or later
gcc --version     # any recent version
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-1) <!-- code-viz link -->

[Simulate this session](https://billjr99.github.io/Ursinus-CS374/viz/?mode=simulate#cs374-tut-flex-bison-hello-calc) <!-- code-viz simulate link -->



### Demo: Build and run the first Flex scanner

Recorded build and output.  The demo plays once when it scrolls into view, and you can pause it.

<iframe title="Build and run the first Flex scanner" loading="lazy"
  src="{{ site.baseurl }}/viz/?mode=terminal&embed=1#cs374-demo-first-scanner-build"
  style="width:100%;height:640px;border:1px solid #888"></iframe>

[Open this demo]({{ site.baseurl }}/viz/?mode=terminal#cs374-demo-first-scanner-build)

### Recorded terminal session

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-2) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-3) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-4) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-7) <!-- code-viz link -->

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

The calculator above is a lot at once.  Step back to the course's [`tiny.y`]({{ site.baseurl }}/files/examples/tiny/tiny.y), the smallest useful Bison grammar (`+` and `*` over numbers, from *Parsing, Part 2*).  Build it twice: first with the hand-written `yylex`, then with the lexer broken out into `tiny.l`.  Same grammar, same output.  Then delete `%left` on purpose and read Bison's conflict report.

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

Bison's parser is `yyparse`; whenever it needs a token it calls `yylex`.  Here `yylex` is handwritten at the bottom: skip spaces, `scanf` a whole number and return `NUM`, return any other character as its own token code (`0` at end of input).  The parser pulls one token at a time; no token list is built.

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
| `#include "tiny.tab.h"` | Header written by `bison -d`: defines `NUM`, declares `yylval`. |
| `%option noyywrap` | No extra input files at EOF, so `-lfl` is unnecessary. `noinput nounput` silence unused-helper warnings. |
| `[0-9]+ { yylval = atoi(yytext); return NUM; }` | Handoff to the parser: value in `yylval`, token code returned. This is the `$1` in `expr: NUM`. |
| `[+*\n] { return yytext[0]; }` | A single character is its own token code (`'+'` 43, `'*'` 42, newline 10), which is why `tiny.y` quotes them and never declares `%token`. The newline ends a line of `input`. |
| `[ \t]+ { }` | No `return`, so blanks never reach the parser. |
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

Bison numbers named tokens from 258 up, so they cannot collide with a character code.  Both files see this header, and the token's value travels in the global `yylval`.  Classic yacc calls it `y.tab.h`; Bison names it after your grammar file.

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

The second line changed from `10` to `14`.  With no precedence, Bison shifts a shift/reduce conflict (Part 7.1).  On `2*3+4` it shifts the `+`, then reduces `3+4=7` and computes `2*7=14`: it computed `2*(3+4)`.  The first `14` is right only by luck.  A conflict warning deserves attention even when the first test passes.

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
| `State 8` | The state after `expr + expr`. |
| `3 expr: expr . '+' expr` | Dot before `'+'`: this item wants to shift `+`. |
| `3     \| expr '+' expr .` | Dot at the far right: a complete handle, so reduce by rule 3. |
| `4     \| expr . '*' expr` | Dot before `'*'`: this item wants to shift `*`. |
| `'+'  shift, and go to state 6` | The move Bison kept for `+`: shift. |
| `'*'  shift, and go to state 7` | The move Bison kept for `*`: shift. |
| `'+'       [reduce using rule 3 (expr)]` | Brackets mark the discarded move. Two legal moves on one token make a conflict. |
| `'*'       [reduce using rule 3 (expr)]` | The same for `*`: this state's second conflict. |
| `$default  reduce using rule 3 (expr)` | Any other token (the newline): reduce. |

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

With `%left` back there is one shift, on `*`, and every other token reduces: no conflict.  A later `%left` line binds tighter, and `%left` groups same-level operators to the left, so `2+3+4` is `(2+3)+4`.  Recursive descent encoded the same fact in which function calls which.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-8) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-9) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-10) <!-- code-viz link -->

## 4.4 A Complete Calculator: Build a Tree, Print It, Evaluate It

One small program: the grammar builds a tree as it reduces, then prints and evaluates it.  Precedence comes from grammar levels (`expression`, `term`, `factor`), like the recursive-descent parser.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-11) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-12) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-13) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-14) <!-- code-viz link -->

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

A variable needs two tokens and two rules: `x = 3` stores a value under a name, `x` reads it back.  Names live in a *symbol table*.

```c
expr: T_ID T_ASSIGN expr line
expr: T_ID
```

In Part 3 the actions looked values up while parsing.  The tree version instead makes a variable node, and `eval` looks the name up when it reaches that node.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-15) <!-- code-viz link -->

In `calc.h`, add `NODE_VAR` and `char *name;` to `Node` and declare the new functions.  In `calc.c`, include `<string.h>`, add the `NODE_VAR` cases to `eval` and `print_tree`, and add the symbol table: a short linked list of name and value pairs, standing in for a dictionary.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-16) <!-- code-viz link -->

```bash
printf 'x = 3\nx = x + 4\nx * 2\n' | ./calc
```

> **You should see** a tree with `Variable: x` in it, and `Result: 14.000000`.  The Bison rule lives at the `line` level because making assignment an `expression` here would add a shift-reduce conflict on `+`.

## 4.6 Scope: A Linked List of Symbol Tables

One symbol table holds only one `x`, so a block cannot shadow it and restore it later.  Use one table per scope, each linked to the scope around it:

```text
current --> [ x = 10 ]          the block's scope
                |  parent
                v
            [ x = 1, y = 20 ]   the global scope
```

Lookup checks the current table, then walks outward and stops at the first match; that is why the inner `x` shadows the outer.  Leaving a block moves `current` back to the parent.

`let x = 3` defines in the current scope; `x = 3` walks outward and updates the `x` it finds.  Replace the Section 4.5 table with this and declare `define_var`, `push_scope` and `pop_scope` in `calc.h`:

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-17) <!-- code-viz link -->

In `calc.l`, above the `T_ID` rule, because `let` must win the tie against `T_ID`:

<!-- run: id=cs374-tutorial-flex-bison-complete-18 viz=show -->
```c
"let"              { return T_LET; }
"{"                { return LBRACE; }
"}"                { return RBRACE; }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-18) <!-- code-viz link -->

In `calc.y`, declare `%token T_ASSIGN T_LET LBRACE RBRACE` and make these alternatives of `line`.  `push_scope()` sits mid-rule, so it runs as soon as `{` is read; lines run as they reduce, so the scope is correct.

<!-- run: id=cs374-tutorial-flex-bison-complete-19 viz=show -->
```c
    | T_LET T_ID T_ASSIGN expression '\n'  { define_var($2, eval($4)); }
    | T_ID T_ASSIGN expression '\n'        { set_var($1, eval($3)); }
    | LBRACE { push_scope(); } program RBRACE '\n'  { pop_scope(); }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-19) <!-- code-viz link -->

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

Bison provides an `error` token.  On a syntax error it pops the stack to a state that can shift `error`, then discards tokens until the grammar can continue.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-20) <!-- code-viz link -->

With this rule, one bad line does not abort the session; the parser recovers and tries the next line.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-21) <!-- code-viz link -->

## 6.2 If-Then-Else

<!-- run: id=cs374-tutorial-flex-bison-complete-22 viz=show -->
```c
%token IF THEN ELSE

/* Add to grammar: */
| IF expr THEN expr ELSE expr  { $$ = ($2 != 0.0) ? $4 : $6; }
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-22) <!-- code-viz link -->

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-23) <!-- code-viz link -->

---

# Part 7: Common Pitfalls and Debugging

## 7.1 Shift-Reduce Conflicts

"N shift/reduce conflicts" means the grammar is ambiguous in a way one token of lookahead cannot resolve.  Bison's default is to **shift**.  That is right for the dangling else, but it ignores operator precedence, as the `2*3+4` experiment with `tiny.y` showed, so declare precedence with `%left` and `%right`.  Add `--report=all` to write `.output` with every state and conflict.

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

A string `strdup`-ed in the lexer is owned by the grammar rules that consume it; forgetting to `free` it leaks. In the AST approach, `ast_free` owns deallocation.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-24) <!-- code-viz link -->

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

Each addition needs lexer rules, grammar rules, AST nodes and eval cases; the structure stays the same.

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
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-flex-bison-complete-25) <!-- code-viz link -->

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

- Levine, John.  *Flex & Bison* (O'Reilly, 2009).  The definitive practical reference.
- The Bison manual (`info bison`): LALR, GLR, push parsers, named references, error recovery.
- The Flex manual (`info flex`): start conditions, multiple input files, `%option`, C++ lexers.
- Johnson, Stephen C. "Yacc: Yet Another Compiler-Compiler" (Bell Labs, 1975).
- Aho, Lam, Sethi, Ullman.  *Compilers* (Dragon Book), Chapter 4: the theory behind flex/bison.

---

# Appendix: How Bison Builds Its Tables, LR(0) Items and the Canonical Collection

This appendix is the theory behind the `--report=all` output you met in Part 7 and behind the Lexer assignment's generator-toolchain direction and the Team Language Project's Interpreter route: how Bison turns your grammar into the ACTION and GOTO tables that drive `yyparse`.

## A.1 How Yacc Parses: LR Items, States, and the LALR(1) Idea

Yacc builds a shift-reduce parser as a finite automaton over grammar items.  An **LR(0) item** is a production with a dot marking progress, such as

$$
\texttt{expr} \rightarrow \texttt{expr} \cdot \texttt{'*'}\ \texttt{expr}
$$

which reads "we have parsed the left operand and will accept this production if `'*'` and another `expr` come next."  The generator closes item sets into **states**, connects them on grammar symbols, and emits an **action** table (shift, reduce, accept or error, indexed by state and lookahead) and a **goto** table (next state after a reduction).  At run time the parser is tiny: a loop, a stack and table lookups, in $O(n)$ time with stack space proportional to nesting depth.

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

**What you are about to see:** the pseudocode is abstract; this model runs it step by step on `n + n * n`, printing every shift and reduce.  Watch the moment the parser shifts `*` instead of reducing the completed `+`; that single decision is where operator precedence lives in an LR parser.

Run the algorithm yourself first.  The cell simulates a shift-reduce parser for `n + n * n` with a hand-written action table, the same algorithm Bison generates for the calculator.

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-flex-bison-complete-5) <!-- code-viz link -->

### Questions to Consider

- In the first trace (`n + n * n`), when does the parser shift `*` instead of reducing `n + n`?  What state and lookahead decide it?
- In `"E->E+T": (3, "E")`, which three symbols are popped, and why is that "recognizing a complete E+T"?
- Adding `"E->E+E"` creates which shift/reduce conflict?  Name the state and the competing actions.

---

LALR(1) merges LR(1) states that share item cores, keeping tables compact at the cost of a slightly smaller grammar family.  The Part 3 calculator builds cleanly: its ambiguity is resolved by the `%left`/`%right` declarations.  Run `bison -v calc.y` and read `calc.output` once, slowly.

A **shift/reduce conflict** means one state and lookahead admit both shifting and reducing; a **reduce/reduce conflict** means two completed productions compete.  The calculator has no unresolved conflict, but you will manufacture one below to practice reading reports.

> **Watch out!** Bison resolves shift/reduce conflicts by defaulting to *shift* but still warns.  Never ignore the warning: an unexpected conflict can produce subtly wrong parse trees.  Read `.output` and confirm the resolution matches your intent.

---

### Try It: Manufacture a Conflict

Make one edit to `calc.y` from Part 3, then rebuild with `bison -v calc.y`:

1.  Comment out the `%left '+' '-'` and `%left '*' '/'` declarations.
2.  Add a redundant second copy of `expr : '(' expr ')'`.

From stderr and `.output`, identify each conflict type (shift/reduce or reduce/reduce) and the state and item set where it arises.  Record the state number and one sentence, then undo the edit and confirm the conflicts disappear.

---

## A.3 LR(0) Items and the Canonical Collection

An LR(0) item is a production with a dot bookmark.  The set of all reachable bookmarked states, connected by transitions, is the canonical collection: a finite automaton that explains what shift-reduce conflicts mean and why some grammars are hard to parse.

Two item positions matter most:

$$
E' \to E\ \bullet \qquad \text{(E has been seen; we might reduce)}
$$
$$
E' \to \bullet\ E \qquad \text{(we are about to see E)}
$$

The **closure** of a set of items: if $$[A \to \alpha \bullet B \beta]$$ is in the set and $$B \to \gamma$$ is a production, add $$[B \to \bullet \gamma]$$.

The **goto** function: $$\mathrm{goto}(I, X)$$ = closure of all items in $$I$$ where the dot is advanced over $$X$$.

> **Watch out!** Closure adds every production of each nonterminal after a dot, transitively, so one starting item can generate a large closure.  Students often add only the directly referenced nonterminal.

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
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-flex-bison-complete-6) <!-- code-viz link -->

Bison's ACTION and GOTO tables come straight off this automaton: terminal transitions become shifts, nonterminal transitions become gotos, and a dot-at-end item becomes a reduce keyed by LALR(1) lookahead.  Two rules claiming the same cell are exactly the shift/reduce and reduce/reduce conflicts described above.

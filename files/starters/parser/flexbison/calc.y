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

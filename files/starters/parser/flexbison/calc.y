%{
/* CS374 Parser assignment, Part 2: the calculator's grammar.
   Every action computes its value directly, with no tree. */
#include <stdio.h>
#include <stdlib.h>

/* TODO 3.2.3 (Part 3): Include string.h and add the Binding type, table,
   lookup, and set from Step 3.2 here, before the grammar actions use them. */
/* TODO 3.2.4 (Part 3): In lookup, walk the list and use strcmp to find the
   matching name. Return its value or report the missing name as shown. */
/* TODO 3.2.5 (Part 3): In set, update a matching binding and return. If no
   name matches, allocate and initialize a Binding and link it at the front. */

int yylex(void);
void yyerror(const char *message) { fprintf(stderr, "error: %s\n", message); }
%}

%union {
    double number;
    /* TODO 3.2.6 (Part 3): Add the member for the identifier's name. */
}

%token <number> NUM
%type  <number> expr term factor
/* TODO 3.2.7 (Part 3): Declare T_ID and T_ASSIGN. Give assign a number type. */

%%

input:
      /* nothing */
    | input line
    ;

line:
      '\n'
    | expr '\n'             { printf("%g\n", $1); }
    /* TODO 3.2.8 (Part 3): Use assign instead of expr for nonblank lines. */
    ;

/* TODO 3.2.9 (Part 3): Add the assign level here. One alternative stores
   and returns the right-hand value; the other passes through expr. */

expr:
      expr '+' term         { $$ = $1 + $3; }
    /* TODO 2.1 (Part 2): Add subtraction at the expr level. Use the addition
       rule to see where the left and right operand values are. */
    | term                  { $$ = $1; }
    ;

term:
      /* TODO 2.2 (Part 2): Add multiplication and division at the term level.
         Keep factor as an alternative and term on the left of each operator. */
      factor                { $$ = $1; }
    ;

factor:
      NUM                   { $$ = $1; }
    /* TODO 2.3 (Part 2): Add the parenthesized expression and pass through
       the value of the expression between the parentheses. */
    /* TODO 3.2.10 (Part 3): Add T_ID as an alternative and look up its name. */
    ;

%%

int main(void) {
    return yyparse();
}

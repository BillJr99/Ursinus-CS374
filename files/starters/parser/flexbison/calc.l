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

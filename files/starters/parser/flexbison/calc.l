%{
/* CS374 Parser assignment, Part 2: the calculator's scanner.
   This file is complete for Part 2.  Part 3 adds two rules. */
#include <stdio.h>
#include <stdlib.h>
/* TODO 3.2.1 (Part 3): Include string.h for strdup. */
#include "calc.tab.h"
%}

%option noyywrap noinput nounput

%%

[0-9]+      { yylval.number = atof(yytext); return NUM; }
    /* TODO 3.2.2 (Part 3): Insert the identifier and assignment rules here.
       Copy yytext into yylval.name for T_ID before the scanner reuses yytext.
       Return T_ASSIGN for "=". See Step 3.2 for the patterns. */
[-+*/()\n]  { return yytext[0]; }
[ \t]+      { /* skip spaces and tabs */ }
.           { fprintf(stderr, "unexpected character: %s\n", yytext); exit(1); }

%%

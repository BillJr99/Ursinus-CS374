<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-recursivedescent-afterclass.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Recursive Descent Parsing: After-Class Practice

These are the practice sections that follow the [core recursive-descent reading](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-recursivedescent.md). The class deck keeps Parts I and II, and its Part III and Part IV builds are untouched.

# Check Your Understanding

In recursive descent, one grammar nonterminal becomes:

[(X)] One function, whose body mirrors the production's structure
[( )] One entry in a parse table
[( )] One token type in the lexer
[( )] One AST node class

---

`E -> T { "+" T }` translates to a `while` loop rather than a recursive call. The loop must fold as `node = ("+", node, right)` because:

[(X)] Folding the accumulated tree on the left keeps `+` left-associative, so `1+2+3` is `(1+2)+3`
[( )] Python loops cannot build right-leaning trees
[( )] It is faster than the other order
[( )] Otherwise the loop would not terminate

---

Model 2b's version 1 fails after twenty calls with `pos` still 0. The diagnosis is:

[(X)] The recursive call happens before any input is consumed, so no base case is reachable
[( )] The tokenizer produced the wrong tokens
[( )] Python's recursion limit is set too low
[( )] The grammar is ambiguous

---

A grammar rule `stmt -> IDENT "=" expr | IDENT "(" args ")"` cannot be parsed with one token of lookahead. The standard repair is:

[(X)] Left-factor it: `stmt -> IDENT stmt_tail` with `stmt_tail -> "=" expr | "(" args ")"`
[( )] Add `peek_ahead(2)` to the parser
[( )] Make the lexer merge `IDENT =` into a single token
[( )] Rewrite it right-recursively

---

## Exercises

1.  *Extend the statement set.*  Add `whilestmt` and a brace-delimited `block -> "{" { stmt } "}"` to the parser, following the table mechanically.  Demonstrate on a two-statement loop body, and show the nested tuple structure you get.
2.  *Repair drill.*  Rewrite each as descent-ready EBNF: `L -> L "," x | x` (comma lists) and `S -> "if" E "then" S | "if" E "then" S "else" S | other` (left factor the shared prefix).  State which repair was which.
3.  *Error olympics.*  Construct five syntactically broken inputs and grade your parser's messages A through F on the 2 AM standard.  Fix the worst one and show before and after.
4.  *Lookahead limits.*  Invent a tiny grammar where one token of lookahead cannot decide an alternation but two tokens can.  What would `peek(2)` cost, and why do language designers prefer to redesign the grammar instead?

---

## Practice, Parser Tracing: Hand-Simulate a Descent Parser

These exercises give you practice with the grammar-to-code mapping and the call structure of a recursive descent parser.  You hand-simulate the exact sequence of function calls and token consumption.  They prepare you for the assignments ahead by showing the execution you will later trace in a debugger.

> *Exercises adapted from the recursive descent parsing technique covered in standard compiler texts, including Douglas Thain's *Introduction to Compilers and Language Design* (Chapter 4).*

A recursive descent parser for `expr -> term { '+' term }` will call `parse_term()` how many times for input `1 + 2 + 3`?

[( )] Once (parse_term is called one time total)
[( )] Twice (once per `+` operator)
[(X)] Three times (one for each number in the sum)
[( )] Unboundedly many (until end of input)

When parsing a statement like `if ( cond ) stmt`, the parser's call sequence is:

[( )] `parse_if_stmt()` -> `parse_cond()` -> `parse_stmt()`
[( )] `parse_stmt()` -> `parse_cond()` -> `parse_if_stmt()`
[(X)] `parse_stmt()` calls `parse_if_stmt()` when it sees `if` at the start; `parse_if_stmt()` then calls `parse_cond()` and `parse_stmt()` for its sub-parts
[( )] All three functions are called in parallel by the lexer

1.  **Hand-trace a parser call stack (simple grammar).**
   
   Grammar:
   ```
   expr -> term { '+' term }
   term -> INT
   ```
   
   Input tokens: `1 + 2`
   
   Trace the call stack step by step:
   ```
   call parse_expr()
     pos=0, peek()='1'
     call parse_term()
       consume INT('1')
       pos=1, return 1
     pos=1, peek()='+' -> loop condition true
     consume '+'
     pos=2, peek()='2'
     call parse_term()
       consume INT('2')
       pos=3, return 2
     pos=3, peek()=EOF -> loop condition false
     return tree for (1 + 2)
   ```
   
   Draw the call stack diagram: show which function called which, and in what order tokens were consumed.

2.  **Hand-trace a parser with nested alternatives (statement parser).**
   
   Grammar:
   ```
   stmt -> 'print' expr | 'let' IDENT '=' expr
   expr -> INT
   ```
   
   Input: `let x = 42`
   
   Trace:
   - `parse_stmt()` is called
   - `peek()` is `'let'` -> the first alternative ('print') fails because the lookahead is 'let', not 'print'
   - The second alternative ('let') succeeds because the lookahead matches
   - The parser follows the path for 'let IDENT = expr'
   - Show which function made which token consumption decision
   - Final tree structure (as a tuple or object)

3.  **Hand-trace a parser with repetition (zero times).**
   
   Grammar:
   ```
   stmt_list -> { stmt }
   stmt -> 'print' expr
   expr -> INT
   ```
   
   Input: empty (only EOF)
   
   Question: Does `parse_stmt_list()` on empty input:
   - Return an empty list (the `{ }` allows zero statements)?
   - Raise an error (at least one statement required)?
   
   Trace through a while loop implementation:
   ```python
   def parse_stmt_list(pos):
       stmts = []
       while pos < len(tokens) and tokens[pos].type == 'PRINT':
           new_pos = parse_stmt(tokens, pos)
           stmts.append(new_pos[0])
           pos = new_pos[1]
       return stmts, pos
   ```
   
   Show: how the loop's condition prevents any calls to `parse_stmt()` when input is empty, and what is returned.

4.  **Understand left-recursion failure (by hand).**
   
   **Bad grammar** (left-recursive):
   ```
   expr -> expr '+' term | term
   ```
   
   **Corresponding (broken) code:**
   ```python
   def parse_expr(pos):
       expr_node = parse_expr(pos)  # BUG: call parse_expr immediately, before consuming anything
       ...
   ```
   
   Trace what happens when you call `parse_expr(0)` on input `1`:
   - `parse_expr(0)` calls `parse_expr(0)` (recursion with no progress)
   - This recurses infinitely
   
   Now show the **fixed grammar** (using a while loop):
   ```
   expr -> term { '+' term }
   ```
   
   Trace the same input `1`:
   - `parse_expr(0)` calls `parse_term(0)`
   - Token consumed; the while loop condition checks for `+` -> not found
   - Loop exits and returns
   
   Explain: why does the fixed version consume a token before recursing, avoiding infinite recursion?

5.  **Integration trace: full statement parse.**
   
   Grammar:
   ```
   program -> stmt*
   stmt -> 'let' IDENT '=' expr ';'
   expr -> INT { '+' INT }
   ```
   
   Input: `let x = 1 + 2 ;`
   
   Produce a full execution trace showing:
   - Every function call (in order)
   - Every token consumed (and the position after)
   - The resulting AST tree (as nested tuples or objects)
   - Annotations explaining *why* each function was called (e.g., "called because stmt starts with 'let'")

---

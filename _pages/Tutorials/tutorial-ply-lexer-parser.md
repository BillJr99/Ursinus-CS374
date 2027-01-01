---
layout: textbook
permalink: /Tutorials/PLYLexerAndParser
title: "CS374: Lexing and Parsing with PLY (Python Lex-Yacc)"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - "Write PLY lexer rules using regular-expression strings and docstring-regex functions, and explain how PLY selects among competing rules"
    - "Write PLY parser rules as LALR(1) grammar productions with semantic actions that construct an AST"
    - "Declare operator precedence and associativity in PLY to resolve shift-reduce conflicts without rewriting the grammar"
    - "Trace a PLY-generated parser on a given input token stream and predict the AST it produces"
    - "Translate an equivalent Flex/Bison grammar into its PLY form and identify the structural correspondences between the two tools"
    - "Implement error recovery in a PLY parser and explain how error tokens allow parsing to resume after a syntax error"

tags:
  - ply
  - lexer
  - parser
  - toolchain

---
# Lexing and Parsing with PLY (Python Lex-Yacc)

> **Note:** this activity's code cells install PLY at runtime.  In the browser CodeRunner this may fail without network access, so if a cell errors, download the code and run it locally.  This activity is a companion to the [Flex and Bison tutorial](https://www.billmongan.com/Ursinus-CS374/Tutorials/FlexAndBison).

PLY (Python Lex-Yacc) is Flex and Bison reimplemented in pure Python: the same declarative rules and LALR(1) parsing power, without a C toolchain, build step or generated `.c` files.  Every rule here has a direct counterpart in a `.l` or `.y` file, which makes PLY good for trying a grammar idea instantly before committing to C.

## Learning Goals

By the end of this activity, you will be able to:

- Write lexer rules as regex strings and docstring-regex functions, and explain how PLY picks among competing rules
- Write parser rules as LALR(1) productions whose actions build an AST
- Declare precedence and associativity to resolve shift-reduce conflicts
- Trace a parser on a token stream and predict its AST
- Translate an equivalent Flex/Bison grammar into PLY
- Implement error recovery with `error` tokens

## What You Need to Know Before Starting

Make sure you are comfortable with **Python decorators and docstrings** (PLY uses a function's docstring as its rule), **BNF/EBNF notation** (`expr : expr PLUS term | term`), and **what a token is**: a `(type, value)` pair such as `(NUMBER, 42.0)`, never raw characters.

## How to Work Through This Activity

This POGIL activity teaches lexical analysis and parsing with PLY.  Work in groups of 3-4: read each Model, run the code, observe the output, then answer its CTQs before moving on.  The Exercises at the end ask you to write new code.

---

## Model 1: Lexer Basics, Token Recognition

A **lexer** (scanner) turns a raw character stream into **tokens**.  In Flex the rules live in a `.l` file; in PLY they are string variables and docstring functions in a `.py` file.  String variables (`t_PLUS = r'\+'`) handle simple tokens; docstring functions (`def t_NUMBER(t): r'\d+(\.\d+)?'`) transform the matched value or take a special action.

> **Watch out!** PLY uses a function's **docstring** as its regex: `def t_NUMBER(t): r'\d+'` means the docstring *is* the pattern.  A pattern in a comment or plain string variable is silently ignored.

PLY does not simply take the longest match.  It combines all rules into one master regex in a fixed order: function rules first in definition order, then string rules by decreasing length.  At each position the first matching rule wins, which is what lets `==` beat `=`.

<!-- run: id=cs374-tutorial-ply-lexer-parser-1 viz=show -->
```python
import subprocess
subprocess.run(["pip", "install", "ply", "-q"], capture_output=True)
import ply.lex as lex

# All token names must appear in the tokens tuple
reserved = {
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'return': 'RETURN',
}

tokens = (
    'NUMBER', 'ID',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'LPAREN', 'RPAREN', 'ASSIGN',
) + tuple(reserved.values())

# Simple string rules - PLY compiles these into the master regex
t_PLUS   = r'\+'
t_MINUS  = r'-'
t_TIMES  = r'\*'
t_DIVIDE = r'/'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_ASSIGN = r'='

# t_ignore is a special string: characters to silently skip
t_ignore = ' \t'

# Function rule: docstring is the regex; gives us a chance to convert the value
def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value)   # convert matched string to a Python float
    return t

# Function rule for identifiers - checks against the reserved word dict
def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')   # promote reserved words to their own type
    return t

# Error handler - called when no rule matches the current character
def t_error(t):
    print(f"Illegal character {t.value[0]!r} at position {t.lexpos}")
    t.lexer.skip(1)

lexer = lex.lex()

# Tokenize a sample expression
source = 'x = 3 + 4.5 * (y - 1)'
lexer.input(source)

print(f"Tokenizing: {source!r}\n")
print(f"{'TYPE':<12} {'VALUE'}")
print("-" * 25)
for tok in lexer:
    print(f"{tok.type:<12} {repr(tok.value)}")
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ply-lexer-parser-1) <!-- code-viz link -->

### CTQs, Model 1

1.  In Flex a rule is `pattern   { action }`.  How does PLY represent the same information, and where does the action live?

2.  When would you use a function rule instead of a string variable?

3.  What does the `reserved` dictionary inside `t_ID` do?  Without it, how would PLY treat the word `if`?

4.  What does `t_error` let you do with an illegal character?  What happens without `t.lexer.skip(1)`?

---

## Model 2: Handling Whitespace, Comments, and Strings

Real source files contain text the parser should never see: spaces, newlines, comments and quote marks.  A lexer consumes it without crashing or leaking junk tokens.  Three mechanisms do that, and none of them manages line numbers for you: you update `t.lexer.lineno` yourself so later errors can name a line.

- `t_ignore`: a string of single characters, skipped with no function call.
- A function rule that returns `None` (or falls off the end): consumed, not emitted.
- A function rule that modifies `t.value`: useful for stripping string delimiters.

> **Watch out!** Always define both `t_error` and `p_error`.  Without `t_error`, an illegal character raises `LexError`; without `p_error`, the parser prints a terse `yacc: Syntax error ...` and stumbles on.  Define both, even if the body is just a `print` (and `t.lexer.skip(1)` in `t_error`).

Observe how the code below tracks line numbers using the `t.lexer.lineno` attribute, which PLY does *not* manage automatically.

<!-- run: id=cs374-tutorial-ply-lexer-parser-2 viz=show -->
```python
import subprocess
subprocess.run(["pip", "install", "ply", "-q"], capture_output=True)
import ply.lex as lex

reserved = {'if': 'IF', 'else': 'ELSE', 'def': 'DEF', 'return': 'RETURN'}
tokens = ('NUMBER', 'STRING', 'ID', 'PLUS', 'MINUS', 'EQ', 'NEWLINE') + tuple(reserved.values())

t_PLUS   = r'\+'
t_MINUS  = r'-'
t_EQ     = r'='
t_ignore = ' \t'

def t_NEWLINE(t):
    r'\n+'
    t.lexer.lineno += len(t.value)
    # No return statement - the token is consumed but not emitted to the parser

def t_COMMENT(t):
    r'\#[^\n]*'
    pass   # discard: return None implicitly

def t_STRING(t):
    r'"[^"]*"'
    t.value = t.value[1:-1]   # strip the surrounding double-quotes
    return t

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value)
    return t

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_error(t):
    print(f"Illegal character {t.value[0]!r} at line {t.lexer.lineno}")
    t.lexer.skip(1)

lexer = lex.lex()

source = '''
# This is a comment
x = 42
message = "hello world"  # inline comment
if x
'''

lexer.input(source)
print(f"{'LINE':>4}  {'TYPE':<12} {'VALUE'}")
print("-" * 35)
for tok in lexer:
    print(f"{tok.lineno:>4}  {tok.type:<12} {repr(tok.value)}")
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ply-lexer-parser-2) <!-- code-viz link -->

### CTQs, Model 2

1.  How does `t_ignore` simplify whitespace handling, and which characters are *not* suitable for it?

2.  Why does `pass` in `t_COMMENT` remove the comment from the token stream?  What would `return t` do instead?

3.  For input `42`, how does PLY decide whether `t_ID` or `t_NUMBER` runs first?

4.  Why track line numbers for error messages produced during parsing?

---

## Model 3: An LALR(1) Parser in PLY, Arithmetic Expressions

A **parser** checks a token stream against a grammar and optionally computes a value or builds a data structure.  PLY works exactly like Bison: productions as docstrings, precedence declarations, and LALR(1) tables generated behind the scenes.  This model evaluates arithmetic directly, so the grammar and precedence are clear before Model 4 adds an AST.

Each rule is a function whose **docstring** is the production; the body sets `p[0]` from `p[1]`, `p[2]`, ... .  **Operator precedence** is a tuple of tuples: earlier entries bind looser, later entries tighter, mirroring `%left`/`%right`/`%nonassoc`.

> **Watch out!** Token names are case-sensitive and must match exactly between lexer and parser.  `Plus` in `tokens` and `t_PLUS` in the lexer define two different tokens and the rules never fire.  Use ALL_CAPS throughout.

<!-- run: id=cs374-tutorial-ply-lexer-parser-3 viz=show -->
```python
import subprocess
subprocess.run(["pip", "install", "ply", "-q"], capture_output=True)
import ply.lex as lex
import ply.yacc as yacc

# --- Lexer ---
tokens = ('NUMBER', 'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'LPAREN', 'RPAREN')
t_PLUS    = r'\+'
t_MINUS   = r'-'
t_TIMES   = r'\*'
t_DIVIDE  = r'/'
t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_ignore  = ' \t\n'

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value)
    return t

def t_error(t):
    t.lexer.skip(1)

lexer = lex.lex()

# --- Precedence (low -> high) ---
precedence = (
    ('left', 'PLUS', 'MINUS'),      # lowest
    ('left', 'TIMES', 'DIVIDE'),    # higher
    ('right', 'UMINUS'),            # highest (phantom token for unary minus)
)

# --- Parser rules ---
def p_expr_binop(p):
    '''expr : expr PLUS expr
            | expr MINUS expr
            | expr TIMES expr
            | expr DIVIDE expr'''
    ops = {'+': p[1] + p[3], '-': p[1] - p[3],
           '*': p[1] * p[3], '/': p[1] / p[3]}
    p[0] = ops[p[2]]

def p_expr_uminus(p):
    'expr : MINUS expr %prec UMINUS'
    p[0] = -p[2]

def p_expr_number(p):
    'expr : NUMBER'
    p[0] = p[1]

def p_expr_group(p):
    'expr : LPAREN expr RPAREN'
    p[0] = p[2]

def p_error(p):
    if p:
        print(f"Syntax error at token {p.type!r} ({p.value!r})")
    else:
        print("Syntax error at end of input")

parser = yacc.yacc(debug=False, write_tables=False, errorlog=yacc.NullLogger())

# --- Run tests ---
tests = [
    "3 + 4 * 2",          # precedence: 3 + (4*2) = 11
    "(3 + 4) * 2",        # grouping overrides: 7 * 2 = 14
    "10 / 2 - 1",         # left-assoc: (10/2) - 1 = 4
    "-(3 + 4)",           # unary minus: -7
    "2 * 3 + 4 * 5",      # 6 + 20 = 26
]

print(f"{'Expression':<24} {'Result'}")
print("-" * 35)
for expr in tests:
    result = parser.parse(expr)
    print(f"{expr:<24} {result}")
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ply-lexer-parser-3) <!-- code-viz link -->

### CTQs, Model 3

1.  In `expr : expr PLUS expr`, how does PLY tell the left operand from the right?  Why is the rule ambiguous without `precedence`?

2.  What does `%prec UMINUS` do, and why is a phantom token needed for unary minus?

3.  Trace `3 + 4` on the stack followed by `*`: how do the two precedence rows resolve it?

4.  What do "LALR" and the "(1)" mean in practical terms?

---

## Model 4: Building an AST with PLY

Direct evaluation in parser actions throws away structure as soon as it computes a number.  Compilers and interpreters need a tree they can analyze, optimize or interpret later.  An **Abstract Syntax Tree (AST)** captures hierarchical structure without concrete syntax details.  Replacing `p[0] = p[1] + p[3]` with `p[0] = BinOp('+', p[1], p[3])` is a tiny code change that changes what you can do downstream.

PLY suits this: each `p_*` function sets `p[0]` to any Python object, including a dataclass node, and parent rules receive it through their own `p[i]` slot.

<!-- run: id=cs374-tutorial-ply-lexer-parser-4 viz=show -->
```python
import subprocess
subprocess.run(["pip", "install", "ply", "-q"], capture_output=True)
import ply.lex as lex
import ply.yacc as yacc
from dataclasses import dataclass
from typing import Any

# --- AST node types ---
@dataclass
class Num:
    value: float

@dataclass
class Var:
    name: str

@dataclass
class BinOp:
    op: str
    left: Any
    right: Any

@dataclass
class Assign:
    name: str
    expr: Any

# --- Pretty-printer ---
def pprint_ast(node, indent=0):
    pad = "  " * indent
    if isinstance(node, Num):
        print(f"{pad}Num({node.value})")
    elif isinstance(node, Var):
        print(f"{pad}Var({node.name!r})")
    elif isinstance(node, BinOp):
        print(f"{pad}BinOp({node.op!r})")
        pprint_ast(node.left,  indent + 1)
        pprint_ast(node.right, indent + 1)
    elif isinstance(node, Assign):
        print(f"{pad}Assign({node.name!r})")
        pprint_ast(node.expr, indent + 1)

# --- Lexer ---
tokens = ('NUMBER', 'ID', 'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
          'LPAREN', 'RPAREN', 'ASSIGN')

t_PLUS   = r'\+'
t_MINUS  = r'-'
t_TIMES  = r'\*'
t_DIVIDE = r'/'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_ASSIGN = r'='
t_ignore = ' \t\n'

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value)
    return t

def t_ID(t):
    r'[a-zA-Z_]\w*'
    return t

def t_error(t):
    t.lexer.skip(1)

lexer = lex.lex()

# --- Parser (builds AST nodes instead of evaluating) ---
precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
)

def p_stmt_assign(p):
    'stmt : ID ASSIGN expr'
    p[0] = Assign(p[1], p[3])

def p_stmt_expr(p):
    'stmt : expr'
    p[0] = p[1]

def p_expr_binop(p):
    '''expr : expr PLUS expr
            | expr MINUS expr
            | expr TIMES expr
            | expr DIVIDE expr'''
    p[0] = BinOp(p[2], p[1], p[3])

def p_expr_num(p):
    'expr : NUMBER'
    p[0] = Num(p[1])

def p_expr_var(p):
    'expr : ID'
    p[0] = Var(p[1])

def p_expr_group(p):
    'expr : LPAREN expr RPAREN'
    p[0] = p[2]

def p_error(p):
    print(f"Syntax error near {p}")

parser = yacc.yacc(debug=False, write_tables=False, errorlog=yacc.NullLogger())

# --- Parse and display trees ---
sources = ["x = 3 + 4 * 2", "(a + b) * c", "y = (x - 1) / 2"]
for src in sources:
    print(f"\nAST for: {src!r}")
    ast = parser.parse(src)
    pprint_ast(ast)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ply-lexer-parser-4) <!-- code-viz link -->

### CTQs, Model 4

1.  Give two reasons an AST beats evaluating immediately in parser actions.

2.  How does a `BinOp` assigned to `p[0]` reach a parent rule through its `p[i]` slot?

3.  For `x = 3 + 4 * 2`, which sub-tree is constructed first, and why?

4.  What lexer tokens, parser rules and AST nodes would `if cond then a else b` need?

---

## Model 5: A Complete Mini Language, Flex/Bison -> PLY Translation

This model builds a small but complete language (lexer, parser, AST, evaluator) whose main job is making the Flex/Bison-to-PLY translation concrete.  Comments label each PLY construct with its Bison or Flex counterpart, so you can port a `.l`/`.y` grammar either direction.

The language supports variables, `let`, `if-else` and `print`; an evaluator walks the AST after parsing.

<!-- run: id=cs374-tutorial-ply-lexer-parser-5 viz=show -->
```python
import subprocess
subprocess.run(["pip", "install", "ply", "-q"], capture_output=True)
import ply.lex as lex
import ply.yacc as yacc
from dataclasses import dataclass
from typing import Any, Optional

# ===== AST NODES =====
@dataclass
class Num:   value: float
@dataclass
class Var:   name: str
@dataclass
class BinOp: op: str; left: Any; right: Any
@dataclass
class IfExpr: cond: Any; then_e: Any; else_e: Any
@dataclass
class Let:   name: str; val: Any; body: Any
@dataclass
class Print: expr: Any

# ===== LEXER =====
# Flex equivalent:
#   "let"         { return LET; }
#   "if"          { return IF; }
#   "else"        { return ELSE; }
#   "in"          { return IN; }
#   "print"       { return PRINT; }
#   [0-9]+        { yylval.fval = atof(yytext); return NUMBER; }
#   [a-zA-Z_]\w*  { yylval.sval = strdup(yytext); return ID; }
# PLY equivalent: (reserved dict + t_ID below)
reserved = {
    'let':   'LET',
    'if':    'IF',
    'else':  'ELSE',
    'in':    'IN',
    'print': 'PRINT',
}
tokens = ['NUMBER', 'ID', 'PLUS', 'MINUS', 'TIMES',
          'EQ', 'EQEQ', 'LT', 'LPAREN', 'RPAREN'] + list(reserved.values())

# Flex: "+"  { return PLUS; }    PLY:
t_PLUS   = r'\+'
t_MINUS  = r'-'
t_TIMES  = r'\*'
t_EQEQ   = r'=='    # string rules are sorted longest first, so == is tried before =
t_EQ     = r'='
t_LT     = r'<'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_ignore = ' \t\n'

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    # Flex: yylval.fval = atof(yytext);
    t.value = float(t.value)
    return t

def t_ID(t):
    r'[a-zA-Z_]\w*'
    # Flex handles this with separate rules per keyword;
    # PLY uses a single rule + dict lookup:
    t.type = reserved.get(t.value, 'ID')
    return t

def t_error(t):
    t.lexer.skip(1)

lexer = lex.lex()

# ===== PARSER =====
# Bison equivalent:
#   %left  PLUS MINUS
#   %left  TIMES
#   %left  EQEQ LT
# PLY equivalent:
precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES'),
    ('left', 'EQEQ', 'LT'),
)

# Bison: stmt : PRINT expr  { $$ = make_print($2); }
def p_stmt_print(p):
    'stmt : PRINT expr'
    p[0] = Print(p[2])

def p_stmt_expr(p):
    'stmt : expr'
    p[0] = p[1]

# Bison: expr : LET ID '=' expr IN expr  { $$ = make_let($2,$4,$6); }
def p_expr_let(p):
    'expr : LET ID EQ expr IN expr'
    p[0] = Let(p[2], p[4], p[6])

# Bison: expr : IF expr expr ELSE expr  { $$ = make_if($2,$3,$5); }
def p_expr_if(p):
    'expr : IF expr expr ELSE expr'
    p[0] = IfExpr(p[2], p[3], p[5])

def p_expr_binop(p):
    '''expr : expr PLUS  expr
            | expr MINUS expr
            | expr TIMES expr
            | expr EQEQ  expr
            | expr LT    expr'''
    p[0] = BinOp(p[2], p[1], p[3])

def p_expr_num(p):
    'expr : NUMBER'
    p[0] = Num(p[1])

def p_expr_var(p):
    'expr : ID'
    p[0] = Var(p[1])

def p_expr_paren(p):
    'expr : LPAREN expr RPAREN'
    p[0] = p[2]

def p_error(p):
    print(f"Syntax error: {p}")

# yacc.NullLogger() suppresses the conflict warnings printed to stderr
parser = yacc.yacc(debug=False, write_tables=False, errorlog=yacc.NullLogger())

# ===== EVALUATOR =====
def evaluate(node, env=None):
    if env is None:
        env = {}
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Var):
        if node.name not in env:
            raise NameError(f"Unbound variable: {node.name!r}")
        return env[node.name]
    if isinstance(node, BinOp):
        l, r = evaluate(node.left, env), evaluate(node.right, env)
        return {'+': l+r, '-': l-r, '*': l*r,
                '==': float(l == r), '<': float(l < r)}[node.op]
    if isinstance(node, IfExpr):
        return (evaluate(node.then_e, env)
                if evaluate(node.cond, env)
                else evaluate(node.else_e, env))
    if isinstance(node, Let):
        v = evaluate(node.val, env)
        return evaluate(node.body, {**env, node.name: v})
    if isinstance(node, Print):
        v = evaluate(node.expr, env)
        print(v)
        return v
    raise ValueError(f"Unknown node type: {type(node)}")

# ===== TEST PROGRAMS =====
tests = [
    "let x = 3 in let y = 4 in x + y",      # nested let -> 7.0
    "if 5 < 10 6 else 0",                    # if-else -> 6.0
    "print 3 + 4 * 2",                       # print -> 11.0
    "let a = 2 in let b = 3 in a * b + 1",  # -> 7.0
]

for prog in tests:
    try:
        ast = parser.parse(prog)
        result = evaluate(ast)
        print(f"  {prog!r}")
        print(f"    => {result}\n")
    except Exception as e:
        print(f"  {prog!r} => Error: {e}\n")
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ply-lexer-parser-5) <!-- code-viz link -->

### CTQs, Model 5

1.  Map the Bison action `$$ = make_let($2,$4,$6)` to PLY: what are `$2`, `$4` and `$6` as `p[i]` indices?

2.  In `'expr : IF expr expr ELSE expr'`, how does PLY find the end of the condition?  When is this ambiguous?

3.  What does `yacc.NullLogger()` suppress, and when is suppressing it a bad idea?

4.  Write the PLY rule for `fun x -> body` and name the new tokens.

---

## Model 6: Error Recovery and Diagnostics

Real programs contain typos and missing parentheses.  A production compiler does not stop at the first error; it **recovers** and keeps parsing to report several at once.  PLY uses the same special `error` token as Bison.

On an unexpected token: (1) `p_error(p)` runs; (2) PLY pops states until one can shift `error`; (3) a rule such as `'expr : error'` matches and parsing resumes; (4) `parser.errok()` resets error state so the next error is also reported.  `errok` lives on the parser you built, not on `p`.

<!-- run: id=cs374-tutorial-ply-lexer-parser-6 viz=show -->
```python
import subprocess
subprocess.run(["pip", "install", "ply", "-q"], capture_output=True)
import ply.lex as lex
import ply.yacc as yacc

tokens = ('NUMBER', 'PLUS', 'MINUS', 'TIMES',
          'LPAREN', 'RPAREN', 'SEMICOLON', 'ID')

t_PLUS      = r'\+'
t_MINUS     = r'-'
t_TIMES     = r'\*'
t_LPAREN    = r'\('
t_RPAREN    = r'\)'
t_SEMICOLON = r';'
t_ignore    = ' \t\n'

errors_found = []

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value)
    return t

def t_ID(t):
    r'[a-zA-Z_]\w*'
    return t

def t_error(t):
    errors_found.append(
        f"Illegal character {t.value[0]!r} at position {t.lexpos}"
    )
    t.lexer.skip(1)

lexer = lex.lex()

precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES'),
)

def p_program_multi(p):
    'program : program SEMICOLON stmt'
    p[0] = (p[1] or []) + p[3]

def p_program_single(p):
    'program : stmt'
    p[0] = p[1]

def p_stmt(p):
    'stmt : expr'
    p[0] = [p[1]]

def p_expr_binop(p):
    '''expr : expr PLUS  expr
            | expr MINUS expr
            | expr TIMES expr'''
    ops = {'+': p[1] + p[3], '-': p[1] - p[3], '*': p[1] * p[3]}
    p[0] = ops[p[2]]

def p_expr_num(p):
    'expr : NUMBER'
    p[0] = p[1]

def p_expr_group(p):
    'expr : LPAREN expr RPAREN'
    p[0] = p[2]

def p_expr_error(p):
    'expr : error'
    # Error recovery: use 0 as a placeholder so parsing can continue
    errors_found.append(f"Bad expression (recovered with placeholder 0)")
    p[0] = 0

def p_error(p):
    if p:
        errors_found.append(
            f"Syntax error at token {p.type!r} ({p.value!r})"
        )
        parser.errok()     # allow the next error to be reported too
    else:
        errors_found.append("Syntax error at end of input")

parser = yacc.yacc(debug=False, write_tables=False, errorlog=yacc.NullLogger())

programs = [
    "3 + 4 ; 10 * 2",        # valid - two statements
    "3 + ; 5 * 2",            # syntax error: missing right operand
    "3 + 4 ; @ ; 5",          # lex error (@), then valid statement
    "( 1 + 2",                # unmatched parenthesis
]

for prog in programs:
    errors_found.clear()
    result = parser.parse(prog, lexer=lexer.clone())
    print(f"Input:  {prog!r}")
    print(f"Result: {result}")
    if errors_found:
        for e in errors_found:
            print(f"  ERROR: {e}")
    else:
        print("  (no errors)")
    print()
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ply-lexer-parser-6) <!-- code-viz link -->

### CTQs, Model 6

1.  What is error recovery, and why prefer it over stopping at the first error?

2.  What does PLY do internally when a rule's right-hand side contains the special `error` token?

3.  What does `parser.errok()` do?  Remove it and observe the difference.

4.  When should a parser stop at the first error instead of recovering?

---

## Multiple Choice

Which statement best describes what `t_ignore = ' \t'` does in a PLY lexer?

- It raises an error whenever a space or tab is found in the input.
- It silently discards space and tab characters without calling any rule function.
- It converts spaces and tabs into WHITESPACE tokens.
- It causes PLY to report an illegal-character warning for spaces and tabs.

<details><summary>Answer</summary>

It silently discards space and tab characters without calling any rule function.

</details>

---

Given the PLY declaration `precedence = (('left', 'PLUS', 'MINUS'), ('left', 'TIMES', 'DIVIDE'))`, what does PLY do when parsing `3 + 4 * 2` and the parser has `3 + 4` on its stack with `*` as the lookahead token?

- It reduces `3 + 4` immediately because `+` was seen first.
- It shifts `*` because `TIMES` has higher precedence than `PLUS`.
- It reports a shift-reduce conflict and halts.
- It shifts `*` because all tokens shift before any reduction.

<details><summary>Answer</summary>

It shifts `*` because `TIMES` has higher precedence than `PLUS`.

</details>

---

Why is building an Abstract Syntax Tree (AST) in the parser generally better than evaluating expressions directly in parser actions?

- ASTs are faster to build than direct evaluation.
- Direct evaluation in parser actions is impossible in PLY.
- An AST can be traversed multiple times for different purposes (type checking, optimization, code generation), while direct evaluation discards structure immediately.
- ASTs are required by the LALR(1) algorithm.

<details><summary>Answer</summary>

An AST can be traversed multiple times for different purposes (type checking, optimization, code generation), while direct evaluation discards structure immediately.

</details>

---

## Exercises

### Exercise 1: Add a `while` Loop

The mini language from Model 5 has `let` and `if-else` but no loop.  Add `while cond do body`, changing only Model 5 code:

1.  Add `'while': 'WHILE'` and `'do': 'DO'` to `reserved`; no new `t_` rule is needed.
2.  Add a `While(cond, body)` dataclass next to `IfExpr` and `Let`.
3.  Add `p_expr_while` with docstring `'expr : WHILE expr DO expr'`, building `While(p[2], p[4])`.  Like `let ... in body`, the body extends as far right as it can, so parenthesize to end it sooner: `(while c do x) + 1`.
4.  Add the `While` case to `evaluate`, using the same truth test as `IfExpr`; it returns the last body value, or `0.0` if the condition was false immediately.

Test: `let x = 7 in while x < 5 do x` -> `0.0`; `while 0 do 1 + 2` -> `0.0`; `let x = 7 in (while x < 5 do x) + 1` -> `1.0`.  Do not test a loop whose condition starts true, such as `let x = 1 in while x < 5 do x`: explain why it never ends (`let` binds rather than updates, and nothing else changes `x`), and what the language would need for a useful `while`.

### Exercise 2: Strings and Concatenation

Starting from Model 5, add:

1.  A string literal token `STRING` matching `"[^"]*"` (strip the quotes in the action).
2.  A `CONCAT` operator `++` that concatenates two strings.
3.  A `STREQ` operator `~=` that tests string equality (returns `1.0` if equal, `0.0` otherwise).
4.  A `StrLit` AST node and the corresponding evaluator case.

Test with: `let s = "hello" in s ++ " world"` and `"abc" ~= "abc"`.

### Exercise 3: A Type-Checking Pass

The Model 4 AST has `Num`, `Var`, `BinOp` and `Assign`.  Write `type_check(node, env=None)` that walks the tree, raises `TypeError` when a `+`, `-`, `*` or `/` operand is non-numeric or a `Var` is not in `env`, and returns the expression's Python type (`float` or `str`) so the parent can check compatibility.

Demonstrate on `x = 3 + 4 * 2` (passes) and a manually built AST applying `+` to a `StrLit` and a `Num` (raises).

### Exercise 4: Collect All Errors

The error-recovery code in Model 6 already collects errors in `errors_found`.  Extend the approach so that:

1.  Each error entry in `errors_found` is a dictionary with keys `type` (`'lex'` or `'parse'`), `message` (string), and `position` (the character offset or token position from PLY).
2.  After parsing, print a summary in the form:

   ```
   Found 2 error(s):
     [lex]   pos 12: Illegal character '@'
     [parse] pos 18: Syntax error at token 'SEMICOLON'
   ```

3.  Test your solution on at least three input strings that contain a mix of lexer and parser errors.

---

## Reflection

PLY uses the same LALR(1) algorithm as Bison, but expressed entirely in Python using functions and docstrings instead of a separate specification language compiled by a dedicated tool.  What does this tell you about the relationship between the algorithm and the implementation language?  Consider: does the choice of Python vs. C vs. a custom domain-specific language change what grammars you can express, or only how you express them?  How does the interactive, browser-runnable nature of PLY change your ability to experiment with and understand the parsing algorithm compared to the Flex/Bison workflow?

---

## Further Reading

- PLY Documentation: https://ply.readthedocs.io/en/latest/ply.html
- Flex Manual: https://westes.github.io/flex/manual/
- Bison Manual: https://www.gnu.org/software/bison/manual/
- This course's companion activity: [Parsing, Part 2]({{ site.lia_viewer_url }}{{ site.raw_pages_url }}Activities/liascript-parsing2.md), where you implement the LALR family's tables and driver yourself
- This course's flex/bison companion: [Flex and Bison from Zero to a Working Language]({{ site.baseurl }}/Tutorials/FlexAndBison), whose appendix reads a real `bison -v` automaton
- Compilers: Principles, Techniques, and Tools (Dragon Book), Chapter 4: Syntax Analysis
- Modern Compiler Implementation in ML/Java/C (Appel), Chapter 3: Parsing


## Step Through an Example

**Follow tokens into a small parser.** Read the lexer output and see what the parser consumes. This model uses fixed tokens so you can isolate the parsing step.

<!-- run: id=cs374-tutorial-ply-lexer-parser-practice-viz viz=env -->
```python
tokens = iter([("NUMBER", 2), ("PLUS", "+"), ("NUMBER", 3)])
left = next(tokens)
operator = next(tokens)
right = next(tokens)
assert (left[0], operator[0], right[0]) == ("NUMBER", "PLUS", "NUMBER")
print(left[1] + right[1])
```

[Step through the code]({{ site.baseurl }}/viz/?mode=run#cs374-tutorial-ply-lexer-parser-practice-viz) <!-- code-viz link -->

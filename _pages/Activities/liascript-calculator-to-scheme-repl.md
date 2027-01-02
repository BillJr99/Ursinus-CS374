<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-repl.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# From Calculator to Scheme: Statements, State and the REPL

This deck goes with the in-class [From Calculator to Scheme](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme.md) slides and the [errors, truth and iteration deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-calculator-to-scheme-practice.md).  Work through it after class, at your own pace: executing statements, the complete statement executor, the REPL, and the control-flow check questions, exercises and further reading.

# Extension: Statements, State, and the REPL (self-paced)

## 4.  Theory: Executing Statements

An expression produces a value.  A statement produces an effect.  An `Assign` updates the environment, a `Print` writes output, a `Block` (a list of statements) executes its children in order, and a `While` re-evaluates its condition.  The executor therefore passes the environment through every call:

```python
def execute(stmt, env):
    Assign(name, e)   -> env[name] = evaluate(e, env)
    Print(e)          -> print(evaluate(e, env))
    Block(stmts)      -> for s in stmts: execute(s, env)
    If(c, t, o)       -> execute(t if truthy(evaluate(c, env)) else o, env)
    While(c, body)    -> while truthy(evaluate(c, env)): execute(body, env)
```

Notice `truthy`.  Your language must decide what counts as true (only a boolean? any nonzero number? an empty string?).  That semantics decision has daily consequences.

In a tree-walking interpreter, executing the program's `while` loop one million times will re-walk the loop body's subtree one million times.  The principal cost this design accepts, relative to compilation, is:

[( )] Incorrect results on large inputs
[(X)] Repeated traversal and dispatch overhead per execution of the same code
[( )] Loss of operator precedence
[( )] The inability to support variables

---

**Model 5 preview:** Where expressions return values, statements change the world.  They update the environment, produce output, or repeat a block.  This model introduces `execute`, a sibling function to `evaluate` that handles the statement layer.  The most important design rule is that `execute` must always pass the same `env` dictionary through every recursive call, so that assignments made inside a loop body are visible after the loop ends.

> **Watch out!**  A common mistake is for `execute` to return `None` (implicitly) for every branch, and for a caller to use that `None` as if it were a language value.  For example, a caller might print the result of `execute(Print(...), env)` instead of relying on the output already printed inside `execute`.  Statements produce effects, not values.  Callers of `execute` should never inspect its return value.

## Model 5: Complete Statement Executor

<!-- run: id=cs374-liascript-calculator-to-scheme-20 viz=env -->
```python
from dataclasses import dataclass, field
from typing import Any, List, Optional

# --- AST nodes ----------------------------------------------------------------
@dataclass
class Num:     value: float
@dataclass
class Var:     name: str
@dataclass
class BinOp:   op: str; left: Any; right: Any
@dataclass
class Assign:  name: str; expr: Any
@dataclass
class Print:   expr: Any
@dataclass
class Block:   stmts: List[Any]
@dataclass
class If:      cond: Any; then_: Any; else_: Any = None
@dataclass
class While:   cond: Any; body: Any

# --- Evaluator ----------------------------------------------------------------
def evaluate(node, env):
    if isinstance(node, Num):   return node.value
    if isinstance(node, Var):
        if node.name not in env: raise NameError(f"undefined: {node.name!r}")
        return env[node.name]
    if isinstance(node, BinOp):
        L, R = evaluate(node.left, env), evaluate(node.right, env)
        return {"+":  lambda: L+R,
                "-":  lambda: L-R,
                "*":  lambda: L*R,
                "/":  lambda: L/R,
                ">":  lambda: L>R,
                "<":  lambda: L<R,
                ">=": lambda: L>=R,
                "<=": lambda: L<=R,
                "==": lambda: L==R,
                "!=": lambda: L!=R}[node.op]()
    raise TypeError(f"unknown expr node: {node!r}")

def truthy(val):
    if isinstance(val, bool): return val
    if isinstance(val, (int, float)): return val != 0
    return val is not None

# --- Executor ----------------------------------------------------------------
def execute(stmt, env):
    if isinstance(stmt, Assign):
        env[stmt.name] = evaluate(stmt.expr, env)
    elif isinstance(stmt, Print):
        print(evaluate(stmt.expr, env))
    elif isinstance(stmt, Block):
        for s in stmt.stmts:
            execute(s, env)
    elif isinstance(stmt, If):
        cond = evaluate(stmt.cond, env)
        if truthy(cond):
            execute(stmt.then_, env)
        elif stmt.else_ is not None:
            execute(stmt.else_, env)
    elif isinstance(stmt, While):
        while truthy(evaluate(stmt.cond, env)):
            execute(stmt.body, env)
    else:
        raise TypeError(f"unknown stmt node: {stmt!r}")

# --- Test: n = 5; total = 0; while n > 0: total += n; n -= 1; print total ---
env = {}
program = Block([
    Assign("n",     Num(5)),
    Assign("total", Num(0)),
    While(BinOp(">", Var("n"), Num(0)),
          Block([
              Assign("total", BinOp("+", Var("total"), Var("n"))),
              Assign("n",     BinOp("-", Var("n"),     Num(1))),
          ])),
    Print(Var("total")),        # should print 15
])
execute(program, env)
print(f"env after: {env}")     # n=0, total=15
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-20) <!-- code-viz link -->

### Critical Thinking Questions

14.  Predict the output before running; then run.  If they differ, the bug hunt order is: lexer -> parser tree (use pretty-printer!) -> evaluator.  Why that order?
15.  Print the environment after execution.  Should `n` still exist after the loop?  Defend your language's answer; both choices are defensible.
16.  Add a `truthy(0.0)` call and a `truthy(None)` call to the test.  What do they return?  How does your `truthy` definition match Python's?  Where do they differ?

---

### Reading the Code

- `execute` returns nothing.  Every branch works by effect: writing to `env`, printing, or looping.  It differs structurally from `evaluate`, which returns a value and touches nothing.
- The same `env` dictionary is passed to every recursive call, never copied.  That is what makes an assignment inside a loop body visible after the loop ends, and it is the opposite of the fresh-frame-per-call discipline that closures need.
- `While` re-evaluates its condition expression on every pass.  It does not cache it.  If it did, `while n > 0` would run forever.
- `Block` executes its children in order and discards each result.  Order matters here in a way it never did for expressions.

### Try It Yourself

Add the two statements the executor is missing, using the trick real interpreters use.

<!-- run: id=cs374-liascript-calculator-to-scheme-21 viz=env -->
```python
from dataclasses import dataclass
from typing import Any, List

@dataclass
class Num:    value: float
@dataclass
class Var:    name: str
@dataclass
class BinOp:  op: str; left: Any; right: Any
@dataclass
class Assign: name: str; expr: Any
@dataclass
class Print:  expr: Any
@dataclass
class Block:  stmts: List[Any]
@dataclass
class While:  cond: Any; body: Any
@dataclass
class Break:  pass
@dataclass
class Continue: pass

class BreakSignal(Exception):    pass
class ContinueSignal(Exception): pass

def evaluate(node, env):
    if isinstance(node, Num): return node.value
    if isinstance(node, Var): return env.get(node.name, 0)
    if isinstance(node, BinOp):
        L, R = evaluate(node.left, env), evaluate(node.right, env)
        return {"+": lambda: L+R, "-": lambda: L-R, "*": lambda: L*R,
                "/": lambda: L/R, ">": lambda: L>R, "<": lambda: L<R,
                "==": lambda: L==R, "%": lambda: L%R}[node.op]()
    raise TypeError(node)

def execute(stmt, env):
    if isinstance(stmt, Assign): env[stmt.name] = evaluate(stmt.expr, env)
    elif isinstance(stmt, Print): print("   ", evaluate(stmt.expr, env))
    elif isinstance(stmt, Block):
        for s in stmt.stmts: execute(s, env)
    elif isinstance(stmt, While):
        while evaluate(stmt.cond, env):
            execute(stmt.body, env)
            # TODO 1: catch BreakSignal here and stop the loop.
            # TODO 2: catch ContinueSignal and go to the next iteration.
            #         Careful: where exactly does the try/except go for
            #         continue to skip the REST of the body but still
            #         re-check the condition?
    elif isinstance(stmt, Break):    raise BreakSignal()
    elif isinstance(stmt, Continue): raise ContinueSignal()
    else: raise TypeError(stmt)

#  n = 0; while n < 10 { n = n + 1; if n % 2 == 0 continue; if n > 7 break; print n }
# Written without If for now: just exercise break.
prog = Block([
    Assign("n", Num(0)),
    While(BinOp("<", Var("n"), Num(10)),
          Block([Assign("n", BinOp("+", Var("n"), Num(1))),
                 Print(Var("n"))])),
])
print("Counting to 10 with no break yet:")
try:
    execute(prog, {})
except (BreakSignal, ContinueSignal) as sig:
    print(f"  {type(sig).__name__} escaped the loop -- that is TODO 1/2.")

# TODO 3: once break works, put a Break in the body and show the loop
#         stopping early. Then answer: why is an EXCEPTION the natural
#         mechanism here, when break is not an error?
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-21) <!-- code-viz link -->

Expected output as written: the numbers 1 through 10.  Add a `Break` and, until TODO 1 is done, the signal escapes the loop entirely and the outer handler catches it.  That is the bug the `except` inside `While` prevents.

## Model 6: The REPL

The REPL (Read-Eval-Print Loop) lets someone type your language one line at a time.  It runs the whole pipeline (tokenize, parse, evaluate) inside a loop that keeps a single `env` across lines, so earlier assignments are visible in later ones.  This model uses a simulated REPL (a list of inputs instead of real keyboard input) so it can run here without interaction.  The structure is the same as what you would wire up with Python's `input()`.

> **Watch out!**  Because the REPL's `env` dictionary persists across lines, a variable assigned on line 1 is still live on line 100.  So the order in which the user types lines matters, and re-running the REPL from scratch starts with an empty environment.  Students sometimes expect the REPL to behave like a script (isolated, top-to-bottom) rather than a stateful session.  They are different execution models.  State in your language documentation which one your REPL provides.

<!-- run: id=cs374-liascript-calculator-to-scheme-22 viz=env -->
```python
from dataclasses import dataclass
from typing import Any
import re

# Minimal tokenizer -> parser -> evaluator pipeline for the REPL
@dataclass
class Num:  value: float
@dataclass
class Var:  name: str
@dataclass
class BinOp: op: str; left: Any; right: Any
@dataclass
class Assign: name: str; expr: Any

def tokenize(src):
    return re.findall(r"\d+\.?\d*|[A-Za-z_]\w*|[=+\-*/()]|;", src)

def parse_expr(tokens, pos):
    lhs, pos = parse_term(tokens, pos)
    while pos < len(tokens) and tokens[pos] in ("+", "-"):
        op, pos = tokens[pos], pos+1
        rhs, pos = parse_term(tokens, pos)
        lhs = BinOp(op, lhs, rhs)
    return lhs, pos

def parse_term(tokens, pos):
    lhs, pos = parse_primary(tokens, pos)
    while pos < len(tokens) and tokens[pos] in ("*", "/"):
        op, pos = tokens[pos], pos+1
        rhs, pos = parse_primary(tokens, pos)
        lhs = BinOp(op, lhs, rhs)
    return lhs, pos

def parse_primary(tokens, pos):
    tok = tokens[pos]
    if tok == "(":
        expr, pos = parse_expr(tokens, pos+1)
        assert tokens[pos] == ")", "expected ')'"
        return expr, pos+1
    if re.match(r"\d", tok):
        return Num(float(tok)), pos+1
    return Var(tok), pos+1

def parse(src):
    tokens = tokenize(src.strip().rstrip(";"))
    if len(tokens) >= 2 and re.match(r"[A-Za-z_]", tokens[0]) and tokens[1] == "=":
        expr, _ = parse_expr(tokens, 2)
        return Assign(tokens[0], expr)
    expr, _ = parse_expr(tokens, 0)
    return expr

def evaluate(node, env):
    if isinstance(node, Num):    return node.value
    if isinstance(node, Var):    return env.get(node.name, 0.0)
    if isinstance(node, Assign):
        val = evaluate(node.expr, env)
        env[node.name] = val
        return val
    if isinstance(node, BinOp):
        L, R = evaluate(node.left, env), evaluate(node.right, env)
        return {"+": lambda: L+R,
                "-": lambda: L-R,
                "*": lambda: L*R,
                "/": lambda: L/R}[node.op]()

# --- Simulate a REPL session ------------------------------------------------
env = {}
repl_input = [
    "x = 10",
    "y = 3",
    "x * y + 2",
    "z = (x - y) * 4",
    "z",
]

print("Mini-REPL session:")
for line in repl_input:
    try:
        result = evaluate(parse(line), env)
        print(f"  >>> {line}")
        print(f"  {result}")
    except Exception as e:
        print(f"  Error: {e}")

print(f"\nFinal environment: {env}")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-liascript-calculator-to-scheme-22) <!-- code-viz link -->

### Reading the Code

- The REPL is a loop around the same three stages the whole session has been building: tokenize, parse, evaluate (here `evaluate` also handles `Assign`, so one function covers both expressions and assignments).  To make a language interactive, you read from the user in place of a file, and nothing else is new.
- `env` lives outside the loop, which is what makes the session stateful.  A variable defined on one line is visible on the next.  Move it inside the loop and every line would start from nothing.
- Errors are caught per line rather than ending the session.  This is the `LangError` discipline from the AST evaluator extension at work: a user's typo prints a message and the prompt comes back.

### Critical Thinking Questions

17.  A real REPL must handle errors without dying: if the user types `1/0` or `undefined_var`, the REPL should print an error and continue.  The session loop above already wraps each line in `try/except Exception`.  Add `"1/0"` and `"undefined_var"` to `repl_input` and run it.  Which line reaches the `except`, and why does the other one never raise (look at the `Var` case of `evaluate`)?  What would happen to the rest of the session without the `try/except`?  Catching every `Exception` lumps all failures together; identify the three error classes you would catch instead (one per stage: lex, parse, eval).
18.  The REPL above has a persistent `env` dictionary.  If a user types `x = 10` and then `x = 20`, what should happen?  Should the language allow rebinding?
19.  REPLs for functional languages (Haskell's `ghci`, Scheme's REPL) do not allow mutation.  How would you implement a purely functional REPL where each "assignment" introduces a new immutable binding rather than updating an old one?

---



---

Remember two things from the extensions above.  `while` re-checks its condition before every pass, and `break` and `continue` unwind to the loop by raising signal exceptions.  `execute` works by effect and threads one shared `env` through every call, and the REPL is that same pipeline wrapped in a loop that keeps `env` alive between lines.

---

## Check Your Understanding: Control Flow

`if` cannot be written as an ordinary function in a strict language because:

[(X)] A function call evaluates all its arguments first, so both branches would run before the function did
[( )] Functions cannot return different types from different branches
[( )] The condition would be evaluated twice
[( )] `if` needs access to the environment and functions do not

---

In Python, `0 or "fallback"` evaluates to `"fallback"`. This shows that Python's `or` is:

[(X)] Short-circuiting *and* value-preserving: it returns an operand, not a boolean
[( )] Short-circuiting only: it returns `True` or `False`
[( )] Neither: it evaluates both sides and returns the second
[( )] Coercing `0` to a string

---

`execute` returns nothing and `evaluate` returns a value. That difference exists because:

[(X)] Statements produce effects on the environment and output; expressions produce values
[( )] Python functions cannot return from inside a `while`
[( )] `execute` is called for its speed, not its result
[( )] Statements are evaluated lazily

---

`break` is implemented by raising an exception caught in the `While` executor. Why is that natural even though `break` is not an error?

[(X)] It needs to unwind out of arbitrarily nested statement execution to one known place, which is exactly what exceptions do
[( )] Python offers no other way to leave a loop
[( )] It makes `break` slower, which discourages its use
[( )] Exceptions are the only values `execute` can return

---

## Exercises: Control Flow
1.  *Implement the trio.*  Add `LogicOp` with short-circuit `and`/`or` and a unary `not` to your lexer, parser (new tier), and evaluator.  Reproduce the Bomb test inside your language: a right operand that would raise (divide by zero) but is never reached.
2.  *Break and continue.*  Implement both using custom exception classes (`BreakSignal`, `ContinueSignal`) raised by the statements and caught by the `While` executor.  Demonstrate a search loop that exits early on finding a value.
3.  *Desugaring.*  Implement `for (let i = 0; i < n; i = i + 1) { ... }` purely in the parser, producing the AST of the equivalent block-plus-while with no new evaluator code.  Show the `pretty` output proving the rewrite.
4.  *Truthiness differential.*  Write one program whose output differs under booleans-only versus Python-style truthiness, and confirm your interpreter follows your documented policy.
5.  *Step limit.*  Add a `max_steps` parameter to your `While` executor that raises `RuntimeError` after N iterations.  This protects against infinite loops in student programs.  Test it with `while 1 > 0: print 1` and a limit of 100.
6.  *Complete the executor.*  Implement `execute` for all your statement nodes with the exception pattern from class, define and document `truthy` for your language, and demonstrate the summation program plus an `if/else` program.
7.  *The REPL.* Write the read-evaluate-print loop: prompt, read a line, tokenize, parse, execute against a persistent environment, repeat, catching and printing every error class without dying.  Your language now has an interactive shell; transcript required.
8.  *Error taxonomy.*  Construct one program each that fails in the lexer, the parser, and the evaluator.  Verify each error message names its stage and location; improve the worst one.
9.  *Semantics memo.*  Document three semantics decisions your team made today (truthiness, division by zero, loop variable persistence) in a `SEMANTICS.md` your project will grow all semester.
10.  *Loop counter.*  Modify the `While` executor to count the number of times the loop body executes, and report the count after the loop ends (for example, add it to a statistics dictionary your interpreter prints at the end of a run).  Show the count for the summation program and for a loop whose condition is false the first time (count 0).  If you also did Exercise 5, let the step limit read this same counter rather than keeping a second one.

---

---

## Further Reading

- Douglas Thain.  *Introduction to Compilers and Language Design*, Chapter 5 and interpretation notes.
- Robert Nystrom.  *Crafting Interpreters*, "Evaluating Expressions" and "Statements and State" (online): our exact path, expanded.
- Shriram Krishnamurthi.  *PLAI*, the interpreter chapters, for the denotational view.
- Python's `ast.NodeVisitor`: the standard library's version of the visitor pattern you just wrote by hand.
- [Build a Complete Interpreter in Python](https://www.billmongan.com/Ursinus-CS374/Tutorials/BuildAnInterpreter): the whole pipeline assembled as one program, covering tokenizer, parser, evaluator, statement executor, error reporting, closures, and a REPL.  The start-to-finish companion for interpreter work in the Team Language Project.
- Operational semantics: specifying a language with inference rules, big-step and small-step judgments, and derivation trees.  Chapter 3 of Benjamin Pierce's *Types and Programming Languages*.
- Douglas Thain.  *Introduction to Compilers and Language Design*, Chapter 6 and 7 notes on control flow.
- Robert Nystrom.  *Crafting Interpreters*, "Control Flow" (online), including the break-via-exception trick.
- Robert Sebesta.  *Concepts of Programming Languages*, the statement-level control structures chapter.
- Python docs on [short-circuit evaluation](https://docs.python.org/3/reference/expressions.html#boolean-operations): the return-operand semantics documented precisely.

---

**Up next:** *Type Systems* asks what the language should refuse before a program runs.

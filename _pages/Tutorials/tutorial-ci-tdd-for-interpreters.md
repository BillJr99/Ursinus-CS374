---
layout: textbook
permalink: /Tutorials/CITDDForInterpreters
title: "CS374: CI/CD and TDD for Language Projects"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - To write a pytest test suite that tests your language interpreter end-to-end
    - "To apply test-driven development: write a failing test, then implement the feature to pass it"
    - To set up a GitHub Actions workflow that runs your test suite on every push
    - To use coverage reporting to identify untested interpreter paths
    - To structure your interpreter for testability (separating lexer, parser, evaluator)

readings:
  - rtitle: "pytest Documentation"
    rlink: "https://docs.pytest.org/"
  - rtitle: "GitHub Actions Documentation"
    rlink: "https://docs.github.com/en/actions"
  - rtitle: "coverage.py Documentation"
    rlink: "https://coverage.readthedocs.io/"

tags:
  - testing
  - ci-cd
  - tdd
  - final-project
---


<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Tutorials/tutorial-ci-tdd-for-interpreters.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Tutorial: CI/CD and Test-Driven Development for Language Projects

## Learning Goals

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain&tour=walkthrough#cs374-tutorial-ci-tdd-for-interpreters-1) <!-- code-viz walkthrough link -->

By the end of this tutorial, you will have:

- A `pytest` suite that tests the interpreter end-to-end: arithmetic, variables, functions, closures, recursion and error cases
- Test-driven development: a failing test for a new feature, then the implementation until it passes
- A GitHub Actions workflow that runs the full suite on every push
- `coverage.py` HTML reports that reveal untested evaluator paths
- An interpreter structured as independent, testable lexer, parser and evaluator functions

Interpreters are hard to debug by hand; the bug could live in any stage.  A good test suite isolates each stage and catches regressions; CI then runs those tests on every push.  This tutorial covers CI, the foundation for delivery too.

**What you need:**

- Python 3.10+
- A terminal with `pip` available
- A GitHub repository containing your interpreter (or the Mini interpreter from the Build-an-Interpreter tutorial)
- `pip install pytest pytest-cov`

---

# Part 1: Why Test Your Interpreter?

## 1.1 The Manual Testing Problem

Consider the typical debugging loop without automated tests:

```
Edit interpreter -> run one example program -> see wrong output -> guess what changed -> repeat
```

This breaks with more than a handful of features: adding closures should not break arithmetic, and a `while` loop should not break `let`.  Without tests, those regressions surface at a demo.

An interpreter is pure-ish functions (`tokenize`, `parse`, `evaluate`) with clear inputs and outputs, which makes it easy to test.

---

## 1.2 The TDD Mindset for Language Features

TDD inverts the usual order:

1.  **Red**: write a test for a feature that does not exist yet; watch it fail.
2.  **Green**: write the minimum code to make it pass.
3.  **Refactor**: clean up, then confirm it still passes.

For language work the "feature" is a new construct (a loop, a list literal, pattern matching).  The test first fixes exactly what it should do, like an operational semantics rule before the implementation.

---

## 1.3 What Continuous Integration Buys You

GitHub Actions runs your suite on every push:

- No merged branch breaks existing test cases.
- Health is visible at a glance, and a green check can gate merges.
- `--cov-fail-under` fails the build when coverage drops, so large untested areas cannot pile up.

---

# Part 2: Structuring Your Interpreter for Testability

## 2.1 The Three-Stage Pipeline

The most important architectural decision for testability is keeping the three stages of interpretation as separate, stateless functions:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-6 viz=show -->
```python
# lexer.py  - source text -> token list
def tokenize(source: str) -> list[Token]: ...

# parser.py - token list -> AST
def parse(tokens: list[Token]) -> ASTNode: ...

# evaluator.py - AST + environment -> value
def evaluate(ast: ASTNode, env: Environment) -> Value: ...

# mylang.py - convenience entry point
def run(source: str) -> Value:
    return evaluate(parse(tokenize(source)), Environment())
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-6) <!-- code-viz link -->

If each function is pure (no global state, no mutation of shared objects) then every test is two lines: call the function, check the result.

---

## 2.2 The Global-State Trap

The most common cause of intermittent failures is shared mutable state.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-7 viz=show -->
```python
# BAD - global state leaks between tests
_global_env = {}

def evaluate(ast):
    # uses _global_env directly
    ...
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-7) <!-- code-viz link -->

If test A binds `x = 5` and test B reads `x`, B may pass when it should raise `NameError`, and the result depends on execution order.

The fix is always the same: create a fresh `Environment()` per test.  When `run(source)` builds one every call, isolation is automatic.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-8 viz=show -->
```python
# GOOD - each test starts clean
class Environment:
    def __init__(self, parent=None):
        self.bindings = {}
        self.parent   = parent

    def extend(self, name, value):
        child = Environment(parent=self)
        child.bindings[name] = value
        return child

    def lookup(self, name):
        if name in self.bindings:
            return self.bindings[name]
        if self.parent:
            return self.parent.lookup(name)
        raise LangNameError(f"Undefined variable: {name}")
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-8) <!-- code-viz link -->

When `run(source)` creates a fresh `Environment()` on every call, every test is isolated automatically.

---

## 2.3 Return Values vs. Printed Output

A second common problem: if your interpreter prints via `print()` instead of returning a value, tests must capture `sys.stdout`.  The better design is to make `evaluate` return a Python value and keep printing in a thin wrapper used only by the REPL and file-runner.  Then every test is `assert run("1 + 1") == 2`.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-9 viz=show -->
```python
# evaluator.py
def evaluate(ast: ASTNode, env: Environment) -> Value:
    ...  # pure computation, no print

# repl.py
from evaluator import evaluate
from parser   import parse
from lexer    import tokenize

def repl():
    while True:
        src    = input(">>> ")
        result = evaluate(parse(tokenize(src)), Environment())
        print(result)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-9) <!-- code-viz link -->

Now every test is `assert run("1 + 1") == 2`.  No output capture needed.

---

# Part 3: Writing pytest Tests for Your Interpreter

## 3.1 Installing pytest

```bash
pip install pytest pytest-cov
```

Verify the installation:

```bash
pytest --version
# pytest 8.x.x
```

Create a `tests/` directory at the top level of your project:

```
my-interpreter/
    lexer.py
    parser.py
    evaluator.py
    mylang.py
    tests/
        __init__.py          # empty file; makes tests/ a package
        test_mylang.py
```

---

## 3.2 A Complete Test File

The following `test_mylang.py` covers the core features of the Mini interpreter from class.  Adapt the imports and the language syntax to match your own project.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-10 viz=show -->
```python
# tests/test_mylang.py
import pytest
from mylang import run, tokenize, parse
from lexer   import LexError
from parser  import ParseError
from evaluator import LangNameError, LangTypeError

# ---------------------------------------------------------------------------
# Arithmetic
# ---------------------------------------------------------------------------

class TestArithmetic:
    def test_integer_literal(self):
        assert run("42") == 42

    def test_negative_literal(self):
        assert run("-7") == -7

    def test_addition(self):
        assert run("1 + 2") == 3

    def test_subtraction(self):
        assert run("10 - 3") == 7

    def test_multiplication(self):
        assert run("4 * 5") == 20

    def test_division(self):
        assert run("10 / 2") == 5

    def test_operator_precedence(self):
        # Multiplication binds tighter than addition: 2 + (3 * 4) = 14
        assert run("2 + 3 * 4") == 14

    def test_left_associativity(self):
        # Subtraction is left-associative: (10 - 3) - 2 = 5
        assert run("10 - 3 - 2") == 5

    def test_parentheses_override_precedence(self):
        assert run("(2 + 3) * 4") == 20

    def test_nested_parens(self):
        assert run("((1 + 2) * (3 + 4))") == 21

# ---------------------------------------------------------------------------
# Booleans and comparisons
# ---------------------------------------------------------------------------

class TestBooleans:
    def test_true_literal(self):
        assert run("true") is True

    def test_false_literal(self):
        assert run("false") is False

    def test_equality_true(self):
        assert run("3 == 3") is True

    def test_equality_false(self):
        assert run("3 == 4") is False

    def test_less_than(self):
        assert run("2 < 5") is True

    def test_greater_than(self):
        assert run("5 > 2") is True

    def test_if_true_branch(self):
        assert run("if true then 1 else 2") == 1

    def test_if_false_branch(self):
        assert run("if false then 1 else 2") == 2

    def test_if_condition_is_expression(self):
        assert run("if 3 < 5 then 10 else 20") == 10

# ---------------------------------------------------------------------------
# Variables and let-bindings
# ---------------------------------------------------------------------------

class TestVariables:
    def test_let_binding_used_in_body(self):
        assert run("let x = 5 in x + 1") == 6

    def test_nested_let(self):
        assert run("let x = 3 in let y = 4 in x + y") == 7

    def test_let_shadows_outer(self):
        assert run("let x = 1 in let x = 2 in x") == 2

    def test_outer_binding_restored_after_shadow(self):
        # The outer x should still be 1 in the outer scope
        assert run("let x = 1 in (let x = 2 in 0) + x") == 1

    def test_undefined_variable_raises(self):
        with pytest.raises(LangNameError):
            run("x + 1")

    def test_undefined_variable_message(self):
        with pytest.raises(LangNameError, match="x"):
            run("x + 1")

# ---------------------------------------------------------------------------
# Functions and closures
# ---------------------------------------------------------------------------

class TestFunctions:
    def test_identity_function(self):
        assert run("(fun x -> x) 42") == 42

    def test_constant_function(self):
        assert run("(fun x -> 7) 99") == 7

    def test_function_uses_argument(self):
        assert run("(fun x -> x + 1) 5") == 6

    def test_curried_addition(self):
        assert run("""
            let add = fun x -> fun y -> x + y in
            add 3 4
        """) == 7

    def test_closure_captures_outer_variable(self):
        assert run("""
            let add5 = let n = 5 in fun x -> x + n in
            add5 3
        """) == 8

    def test_closure_in_let(self):
        assert run("""
            let add = fun x -> fun y -> x + y in
            let add5 = add 5 in
            add5 3
        """) == 8

    def test_higher_order_function(self):
        assert run("""
            let apply = fun f -> fun x -> f x in
            apply (fun x -> x * 2) 6
        """) == 12

    def test_function_returned_from_function(self):
        assert run("""
            let make_adder = fun n -> fun x -> x + n in
            let add10 = make_adder 10 in
            add10 32
        """) == 42

# ---------------------------------------------------------------------------
# Recursion via letrec
# ---------------------------------------------------------------------------

class TestRecursion:
    def test_factorial_base_case(self):
        assert run("""
            letrec fact = fun n ->
                if n == 0 then 1 else n * fact (n - 1) in
            fact 0
        """) == 1

    def test_factorial_five(self):
        assert run("""
            letrec fact = fun n ->
                if n == 0 then 1 else n * fact (n - 1) in
            fact 5
        """) == 120

    def test_fibonacci(self):
        assert run("""
            letrec fib = fun n ->
                if n == 0 then 0
                else if n == 1 then 1
                else fib (n - 1) + fib (n - 2) in
            fib 7
        """) == 13

    def test_mutual_even_odd(self):
        # Requires your interpreter to support mutual recursion via letrec-and or similar
        # Skip this test if your language does not support mutual recursion yet
        pytest.skip("mutual recursion not yet implemented")

# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

class TestErrors:
    def test_lex_error_on_unknown_character(self):
        with pytest.raises(LexError):
            run("1 @ 2")

    def test_parse_error_on_missing_in(self):
        with pytest.raises(ParseError):
            run("let x = 5 x")

    def test_parse_error_on_incomplete_if(self):
        with pytest.raises(ParseError):
            run("if true then 1")

    def test_type_error_on_adding_bool(self):
        with pytest.raises(LangTypeError):
            run("1 + true")

    def test_type_error_on_calling_non_function(self):
        with pytest.raises(LangTypeError):
            run("42 7")

    def test_name_error_in_function_body(self):
        with pytest.raises(LangNameError):
            run("(fun x -> y) 1")

# ---------------------------------------------------------------------------
# Lexer-level tests (stage isolation)
# ---------------------------------------------------------------------------

class TestLexer:
    def test_single_number(self):
        tokens = tokenize("42")
        assert tokens[0].type == "NUMBER"
        assert tokens[0].value == 42

    def test_keywords_recognized(self):
        tokens = tokenize("let x = 5 in x")
        types = [t.type for t in tokens]
        assert "LET" in types
        assert "IN"  in types

    def test_eof_token_present(self):
        tokens = tokenize("1")
        assert tokens[-1].type == "EOF"

    def test_empty_source(self):
        tokens = tokenize("")
        assert tokens[0].type == "EOF"
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-10) <!-- code-viz link -->

---

## 3.3 Parametrized Tests

When you have a table of input-output pairs that all exercise the same code path, use `@pytest.mark.parametrize` instead of copying the same test body:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-11 viz=show -->
```python
import pytest
from mylang import run

@pytest.mark.parametrize("src,expected", [
    ("1 + 1",   2),
    ("10 - 3",  7),
    ("2 * 6",  12),
    ("10 / 2",  5),
    ("3 + 4 * 2", 11),
    ("(3 + 4) * 2", 14),
])
def test_arithmetic_ops(src, expected):
    assert run(src) == expected

@pytest.mark.parametrize("src,expected", [
    ("if true  then 1 else 2", 1),
    ("if false then 1 else 2", 2),
    ("if 1 < 2 then 10 else 20", 10),
    ("if 2 < 1 then 10 else 20", 20),
])
def test_conditionals(src, expected):
    assert run(src) == expected
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-11) <!-- code-viz link -->

pytest will report each combination as a separate test case, so you see exactly which input failed:

```
FAILED tests/test_mylang.py::test_arithmetic_ops[3 + 4 * 2-11]
```

---

## 3.4 Running Your Tests

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-12 viz=show -->
```bash
# Run all tests, verbose output
pytest tests/ -v

# Run only one class
pytest tests/test_mylang.py::TestFunctions -v

# Run tests whose name contains "closure"
pytest tests/ -k "closure" -v

# Stop at the first failure
pytest tests/ -x
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-12) <!-- code-viz link -->

A passing run looks like this:

```
tests/test_mylang.py::TestArithmetic::test_integer_literal     PASSED
tests/test_mylang.py::TestArithmetic::test_addition            PASSED
tests/test_mylang.py::TestFunctions::test_closure_in_let       PASSED
...
===================== 42 passed in 0.31s =====================
```

---

# Part 4: Test-Driven Development, Adding a Feature

## 4.1 The Red-Green-Refactor Cycle in Practice

We add a `while` loop to the Mini interpreter using strict TDD.  The loop evaluates `body` repeatedly while `condition` is `true`; because Mini is expression-oriented, it returns `0` when the condition becomes false.

```
while <condition> do <body> done
```

---

## 4.2 Step 1: Write the Failing Test (Red)

Add this test to `tests/test_mylang.py` before any interpreter code:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-13 viz=show -->
```python
class TestWhileLoop:
    def test_while_counts_to_three(self):
        # Uses mutable state; assumes your interpreter supports assignment
        assert run("""
            let x = 0 in
            while x < 3 do
                x = x + 1
            done;
            x
        """) == 3

    def test_while_body_never_runs(self):
        assert run("""
            let x = 0 in
            while false do
                x = x + 1
            done;
            x
        """) == 0

    def test_while_returns_zero(self):
        assert run("while false do 1 done") == 0
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-13) <!-- code-viz link -->

Run pytest:

```bash
pytest tests/test_mylang.py::TestWhileLoop -v
```

Expected output:

```
FAILED tests/test_mylang.py::TestWhileLoop::test_while_counts_to_three
  ParseError: unexpected token 'while'
```

The test is **Red**: it fails with a `ParseError` because the parser does not yet know about `while`.

---

## 4.3 Step 2: Add the AST Node and Token

In `lexer.py`, register `while`, `do`, and `done` as keywords:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-14 viz=show -->
```python
KEYWORDS = {
    # ... existing keywords ...
    "while": "WHILE",
    "do":    "DO",
    "done":  "DONE",
}
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-14) <!-- code-viz link -->

In `ast_nodes.py` (or your AST module), add:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-15 viz=show -->
```python
@dataclass
class WhileExpr:
    cond: ASTNode
    body: ASTNode
    line: int
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-15) <!-- code-viz link -->

Run pytest again: the `ParseError` for `while` is gone; the parser still produces no `WhileExpr`, so a new error appears.

---

## 4.4 Step 3: Parse the `while` Expression

In `parser.py`, add a top-level expression branch:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-16 viz=show -->
```python
def parse_expr(self) -> ASTNode:
    if self.current().type == "WHILE":
        return self.parse_while()
    # ... existing branches ...

def parse_while(self) -> WhileExpr:
    line = self.current().line
    self.expect("WHILE")
    cond = self.parse_expr()
    self.expect("DO")
    body = self.parse_expr()
    self.expect("DONE")
    return WhileExpr(cond=cond, body=body, line=line)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-16) <!-- code-viz link -->

Run pytest:

```bash
pytest tests/test_mylang.py::TestWhileLoop -v
```

Now you get a different error:

```
FAILED tests/test_mylang.py::TestWhileLoop::test_while_counts_to_three
  AttributeError: Evaluator has no method eval_WhileExpr
```

Progress: parsing works, evaluation is missing.

---

## 4.5 Step 4: Evaluate the `while` Expression (Green)

In `evaluator.py`, add:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-17 viz=show -->
```python
def eval_WhileExpr(self, node: WhileExpr, env: Environment) -> Value:
    while True:
        cond = self.evaluate(node.cond, env)
        if not isinstance(cond, bool):
            raise LangTypeError(
                f"while condition must be boolean, got {type(cond).__name__}",
                node.line,
            )
        if not cond:
            return 0
        self.evaluate(node.body, env)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-17) <!-- code-viz link -->

Run pytest:

```bash
pytest tests/test_mylang.py::TestWhileLoop -v
```

```
PASSED tests/test_mylang.py::TestWhileLoop::test_while_counts_to_three
PASSED tests/test_mylang.py::TestWhileLoop::test_while_body_never_runs
PASSED tests/test_mylang.py::TestWhileLoop::test_while_returns_zero
```

All three tests are **Green**.  Run the full suite to confirm no regressions; the feature ships.

```bash
pytest tests/ -v
```


---

## 4.6 Step 5: Refactor

Now the tests are green, so cleanup is safe.  If `eval_WhileExpr` duplicates the type check in `eval_IfExpr`, extract a helper.  Re-run pytest after: refactor structure, not behavior, and let tests catch a slip.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-18 viz=show -->
```python
def _assert_bool(self, value, construct_name: str, line: int) -> None:
    if not isinstance(value, bool):
        raise LangTypeError(
            f"{construct_name} condition must be boolean, got {type(value).__name__}",
            line,
        )
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-18) <!-- code-viz link -->

Run pytest after the refactor to confirm nothing broke.  This is the refactor step: change structure, not behavior, and let the tests catch you if you slip.

---

# Part 5: GitHub Actions CI

## 5.1 Creating the Workflow File

Create the directory `.github/workflows/` at the root of your repository, then create the file `test.yml` inside it:

```bash
mkdir -p .github/workflows
```

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-19 viz=show -->
```yaml
# .github/workflows/test.yml
name: Test Interpreter

on:
  push:
    branches:
      - main
      - "claude/**"
  pull_request:
    branches:
      - main

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - name: Check out source
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: pip install pytest pytest-cov

      - name: Run test suite
        run: pytest tests/ -v --tb=short

      - name: Enforce coverage threshold
        run: pytest tests/ --cov=. --cov-report=term-missing --cov-fail-under=70
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-19) <!-- code-viz link -->

---

## 5.2 What Each Section Does

**`on`**: `push` to `main` or any `claude/` branch runs immediately; `pull_request` targeting `main` runs on every PR update.

**`jobs`**: one `test` job on a fresh `ubuntu-latest` VM.

**`steps`**: sequential commands inside the job:

| Step | What it does |
|---|---|
| `actions/checkout@v4` | Clones your repository into the VM |
| `actions/setup-python@v5` | Installs Python 3.12 and adds it to `PATH` |
| `pip install pytest pytest-cov` | Installs your test toolchain |
| `pytest tests/ -v --tb=short` | Runs all tests; `--tb=short` prints concise tracebacks |
| `pytest ... --cov-fail-under=70` | Fails the job if coverage drops below 70% |

**`--cov-fail-under=70`** - below 70% coverage the job fails and GitHub marks the commit red, so overall coverage cannot slide.  The threshold applies to the total, so also read the `term-missing` report for untested lines, and raise it over time.

---

## 5.3 Adding a Status Badge

After your first CI run completes, add a badge to your repository's `README.md`:

```markdown
![Tests](https://github.com/YOUR_USERNAME/YOUR_REPO/actions/workflows/test.yml/badge.svg)
```

Replace `YOUR_USERNAME` and `YOUR_REPO`; the badge is green on pass, red on fail.

---

## 5.4 Dependencies File (Optional but Recommended)

If your interpreter needs more than the standard library (e.g., `ply`), add `requirements.txt` and install it in the workflow so CI matches your local environment.

```
pytest>=8.0
pytest-cov>=5.0
ply>=3.11
```

Then change the install step in `test.yml`:

```yaml
      - name: Install dependencies
        run: pip install -r requirements.txt
```


---

# Part 6: Coverage Reporting

## 6.1 Running Coverage Locally

```bash
# Collect coverage data and print a per-file summary
pytest tests/ --cov=. --cov-report=term-missing
```

Sample output:

```
---------- coverage: platform linux, python 3.12 ----------
Name             Stmts   Miss  Cover   Missing
------------------------------------------------
evaluator.py        94     18    81%   47, 112-118, 203-210
lexer.py            61      4    93%   88-91
parser.py           80      7    91%   144-150
mylang.py           12      0   100%
------------------------------------------------
TOTAL              247     29    88%
```

The `Missing` column shows the exact line numbers not covered by any test.

---

## 6.2 HTML Report

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-20 viz=show -->
```bash
pytest tests/ --cov=. --cov-report=html
open htmlcov/index.html   # macOS
xdg-open htmlcov/index.html   # Linux
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-20) <!-- code-viz link -->

The HTML report color-codes covered (green) and uncovered (red) lines, so untested branches stand out.

---

## 6.3 Common Blind Spots

On a typical Mini interpreter these areas tend to show up red:

**Error recovery paths**

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-21 viz=show -->
```python
def eval_BinOp(self, node, env):
    left  = self.evaluate(node.left,  env)
    right = self.evaluate(node.right, env)
    if node.op == "+":
        if not (isinstance(left, int) and isinstance(right, int)):
            raise LangTypeError(...)   # <-- often untested
        return left + right
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-21) <!-- code-viz link -->

Fix: add a test like `test_type_error_on_adding_bool` in `TestErrors`.

**The `else` branch of every conditional in the evaluator**

Happy-path-only tests leave every `else raise RuntimeError` red.  Add one test per error type.

**The EOF / empty-input case in the lexer**

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-22 viz=show -->
```python
def tokenize(source: str) -> list[Token]:
    if not source.strip():      # <-- easy to miss
        return [Token("EOF", None, 1, 1)]
    ...
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-22) <!-- code-viz link -->

Fix: `test_empty_source` in `TestLexer` above.

**Recursion base cases**

Test `factorial(0)` as well as `factorial(5)`.

---

## 6.4 Excluding Generated or Boilerplate Code

If files should not count toward coverage (REPL, file-runner, generated parser tables), add `.coveragerc`:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-23 viz=show -->
```ini
# .coveragerc
[run]
omit =
    repl.py
    tests/*
    setup.py
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-23) <!-- code-viz link -->

Coverage then grades only the core modules.

---

# Part 7: Common Pitfalls

## 7.1 Global State Breaks Test Isolation

Already covered in Part 2, but worth repeating: it is the most common cause of mysterious, order-dependent test failures.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-24 viz=show -->
```python
# BAD
_env = {}

def run(source):
    # modifies _env in place
    ...

# GOOD
def run(source):
    env = Environment()   # fresh for every call
    return evaluate(parse(tokenize(source)), env)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-24) <!-- code-viz link -->

Tests that pass alone but fail together almost always mean global state.  If `pytest-randomly` shuffles your order, run `pytest -p no:randomly` while isolating the problem.

---

## 7.2 Testing Output Instead of Return Values

If your evaluator calls `print()` and returns `None`, every test must capture stdout:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-25 viz=show -->
```python
# Painful
import sys
from io import StringIO

def test_print_statement(capsys):
    run('print 42')
    captured = capsys.readouterr()
    assert captured.out.strip() == "42"
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-25) <!-- code-viz link -->

Tedious at scale.  Better: `evaluate` returns the value and the REPL prints, so tests read `assert run("42") == 42`.  If you are committed to printing, pytest's `capsys` fixture is the clean route.

---

## 7.3 Floating-Point Comparison

If your language supports floating-point:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-26 viz=show -->
```python
# BAD; may fail due to floating-point rounding
assert run("0.1 + 0.2") == 0.3

# GOOD
import math
assert math.isclose(run("0.1 + 0.2"), 0.3, rel_tol=1e-9)

# or with pytest
assert run("0.1 + 0.2") == pytest.approx(0.3)
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-26) <!-- code-viz link -->

---

## 7.4 Dict Ordering in Environment Display

If your interpreter has a `debug` or `print-env` display, do not compare the raw string.  Insertion order is preserved in Python 3.7+, but semantically arbitrary order should not be asserted:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-27 viz=show -->
```python
# BAD
assert run("debug-env") == "{'x': 1, 'y': 2}"

# GOOD, parse the output and compare as a set of pairs
result = run("debug-env")
pairs  = set(result.strip("{}").split(", "))
assert pairs == {"'x': 1", "'y': 2"}
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-27) <!-- code-viz link -->

---

## 7.5 Skipping Unimplemented Features Cleanly

When you write tests for a feature before implementing it, use `pytest.skip` or `pytest.mark.xfail` rather than commenting out the test:

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-28 viz=show -->
```python
@pytest.mark.xfail(reason="list literals not yet implemented", strict=True)
def test_list_literal():
    assert run("[1, 2, 3]") == [1, 2, 3]
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-ci-tdd-for-interpreters-28) <!-- code-viz link -->

`strict=True` fails if the test unexpectedly passes, reminding you to remove the marker once the feature ships.

---

## Exercises

### Exercise 1: Bootstrap Your Test Suite (30 min)

Take your interpreter (or Mini from Build an Interpreter).  Create `tests/__init__.py` and `tests/test_mylang.py`, copy `TestArithmetic` and `TestVariables` from Section 3.2, adjust imports and syntax, and get all tests green.

### Exercise 2: TDD: Add String Literals (45 min)

Using strict TDD:

1.  Red: `assert run('"hello"') == "hello"` and `assert run('"a" + "b"') == "ab"`.
2.  Add string tokens, a `StringLit` node and `eval_StringLit`; confirm Green.
3.  Run the full suite for regressions.

### Exercise 3: Set Up GitHub Actions (20 min)

Create `.github/workflows/test.yml` from Section 5.1, push, and watch the first run; if it fails, read the log and fix it.

### Exercise 4: Coverage Hunt (30 min)

Run `pytest tests/ --cov=. --cov-report=html`, open `htmlcov/index.html`, find the three largest uncovered blocks, write a test for each, then re-run and confirm green.

### Exercise 5: Parametrize a Test Class (15 min)

Pick `TestArithmetic` or `TestBooleans`, replace its methods with one `@pytest.mark.parametrize` test, and confirm the same results.

---

## Further Reading

- Krekel, Holger, et al. *pytest: helps you write better programs*. https://docs.pytest.org/
- GitHub. *GitHub Actions Documentation*. https://docs.github.com/en/actions
- Batchelder, Ned. *coverage.py*. https://coverage.readthedocs.io/
- Beck, Kent. *Test Driven Development: By Example* (Addison-Wesley, 2002): the source of Red-Green-Refactor.
- Fowler, Martin. *Refactoring*, 2nd ed. (Addison-Wesley, 2018), Chapter 4 on test strategy.

# Velocity and Red-Green Discipline

Two tools for your team's sprints: measuring what "done" means across sprints, and writing the test before the code.

## Model 1: Sprint Velocity; Measuring What "Done" Looks Like

A sprint velocity is a *measurement*, not a feeling.  The Evaluator tracks **stories completed** (AST nodes with passing tests) and **tests passing**; the dashboard turns each into a percentage.  A flat trend three sprints before Demo Day is a crisis nobody has named, and the number is how you name it.  The cell simulates three sprints so you can read a healthy trajectory against a warning one.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-1 viz=env -->
```python
# Sprint health dashboard: velocity, test coverage, and projection.
# Edit the DATA dict to reflect your team's actual numbers each sprint.

DATA = {
    "Sprint 1": {
        "nodes_planned": 8,
        "nodes_done":    6,
        "tests_passing": 14,
        "tests_total":   18,
        "sample_programs_running": 1,
        "known_failures": ["string concatenation crashes", "nested if not parsed"],
    },
    "Sprint 2": {
        "nodes_planned": 6,
        "nodes_done":    5,
        "tests_passing": 22,
        "tests_total":   26,
        "sample_programs_running": 3,
        "known_failures": ["function return value sometimes None"],
    },
    "Sprint 3": {
        "nodes_planned": 4,
        "nodes_done":    4,
        "tests_passing": 30,
        "tests_total":   30,
        "sample_programs_running": 5,
        "known_failures": [],
    },
}

TOTAL_NODES = 18  # total nodes in the node inventory

print("=" * 60)
print("SPRINT HEALTH DASHBOARD")
print("=" * 60)
print()

completed_so_far = 0
for sprint, d in DATA.items():
    velocity = d["nodes_done"] / d["nodes_planned"] if d["nodes_planned"] else 0
    test_pct  = d["tests_passing"] / d["tests_total"] * 100 if d["tests_total"] else 0
    bar_v     = "#" * d["nodes_done"] + "." * (d["nodes_planned"] - d["nodes_done"])
    bar_t     = "#" * (d["tests_passing"] // 2) + "." * ((d["tests_total"] - d["tests_passing"]) // 2)

    print(f"-- {sprint} ----------------------------------")
    print(f"  Nodes:   [{bar_v}]  {d['nodes_done']}/{d['nodes_planned']} ({velocity*100:.0f}%)")
    print(f"  Tests:   [{bar_t}]  {d['tests_passing']}/{d['tests_total']} ({test_pct:.0f}%)")
    print(f"  Samples: {d['sample_programs_running']} running")
    if d["known_failures"]:
        print(f"  Known failures ({len(d['known_failures'])}):")
        for f in d["known_failures"]:
            print(f"    * {f}")
    else:
        print(f"  Known failures: none OK")
    completed_so_far += d["nodes_done"]
    print()

remaining = TOTAL_NODES - completed_so_far
last_velocity = DATA["Sprint 3"]["nodes_done"] / DATA["Sprint 3"]["nodes_planned"]
sprints_needed = remaining / (last_velocity * DATA["Sprint 3"]["nodes_planned"]) if last_velocity > 0 else float("inf")

print("-- Projection -------------------------------------")
print(f"  Total nodes:        {TOTAL_NODES}")
print(f"  Completed so far:   {completed_so_far}")
print(f"  Remaining:          {remaining}")
print(f"  Last sprint rate:   {last_velocity*100:.0f}% ({DATA['Sprint 3']['nodes_done']}/{DATA['Sprint 3']['nodes_planned']})")
if remaining == 0:
    print(f"  -> All nodes complete! Ready for Demo Day polish. OK")
elif sprints_needed <= 1:
    print(f"  -> On track: ~{sprints_needed:.1f} sprints to clear remaining nodes.")
else:
    print(f"  -> WARNING: at current rate, ~{sprints_needed:.1f} more sprints needed. Re-scope now.")

print()
print("  Rule: a sprint with more than 2 known failures is not done.")
print("  Rule: test_pct < 80% triggers a test-debt sprint before new features.")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ci-tdd-for-interpreters-1) <!-- code-viz link -->

> **Watch out!** The projection assumes last sprint's velocity holds constant.  Real velocity often drops in the final sprint during integration and debugging, so at 80% the projection is optimistic: treat it as a floor, not a ceiling.

### Critical Thinking Questions

1.  Why list known failures instead of omitting them?  Connect this to the peer review rule that every host shows at least one failure.
2.  The projection says "2.3 more sprints" and only 1 remains.  What are the two legitimate responses, and which is harder?
3.  Rewrite each non-status measurably: "the parser is almost done," "tests are passing," "the niche feature is nearly complete."

---

## Model 2: The Red-Green Discipline - Writing Tests Before Code

The Evaluator writes **failing tests** before the Builder writes the code they test.  A failing test is a specification, so the set of failing tests is the literal sprint backlog.  The cell runs a suite against a deliberately incomplete interpreter to show red, green and the gap between them.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-2 viz=env -->
```python
# Demonstrate red-green testing: tests written first, implementation following.
# Edit the 'implemented' set to simulate different sprint states.

# -- Sprint State --------------------------------------------------------------
# Set each feature to True when it is implemented in your interpreter.
IMPLEMENTED = {
    "NumLit":     True,
    "StrLit":     True,
    "BoolLit":    True,
    "BinOp_arith": True,
    "BinOp_compare": True,
    "LetStmt":    True,
    "VarRef":     True,
    "IfStmt":     True,
    "WhileStmt":  False,   # <- not yet implemented
    "FunDecl":    False,   # <- not yet implemented
    "Call":       False,   # <- not yet implemented
    "ReturnStmt": False,
    "PrintStmt":  True,
    "LogicOp":    False,   # short-circuit
    "StringConcat": False, # "a" + "b"
}

# -- Test Registry -------------------------------------------------------------
# Each test: (description, required_feature, expected_output)
TESTS = [
    ("Integer literal",          "NumLit",       "42"),
    ("String literal",           "StrLit",       "hello"),
    ("Boolean literal",          "BoolLit",      "true"),
    ("Addition 2+3",             "BinOp_arith",  "5"),
    ("Subtraction 10-4",         "BinOp_arith",  "6"),
    ("Multiplication 3*4",       "BinOp_arith",  "12"),
    ("Division 10/4",            "BinOp_arith",  "2.5"),
    ("Comparison 3 < 5",         "BinOp_compare","true"),
    ("Equality 5 == 5",          "BinOp_compare","true"),
    ("Let x = 5; print x",       "LetStmt",      "5"),
    ("Variable reference",       "VarRef",       "10"),
    ("If true print yes",        "IfStmt",       "yes"),
    ("If false print no",        "IfStmt",       "no"),
    ("While count down",         "WhileStmt",    "0"),
    ("Function declaration",     "FunDecl",      None),
    ("Function call",            "Call",         "42"),
    ("Return statement",         "ReturnStmt",   "7"),
    ("Print statement",          "PrintStmt",    "hello world"),
    ("Short-circuit: and",       "LogicOp",      "false"),
    ("Short-circuit: or",        "LogicOp",      "true"),
    ("String concat 'a'+'b'",    "StringConcat", "ab"),
]

# -- Run and Report -------------------------------------------------------------
passing = [t for t in TESTS if IMPLEMENTED.get(t[1], False)]
failing = [t for t in TESTS if not IMPLEMENTED.get(t[1], False)]

print("=" * 55)
print(f"  TEST RESULTS, Sprint {sum(IMPLEMENTED.values())}/{len(IMPLEMENTED)} features")
print("=" * 55)
print()
print("  OK PASSING")
for desc, feat, expected in passing:
    print(f"    OK  {desc}")

print()
print("  FAIL FAILING (specification written, not yet implemented)")
for desc, feat, expected in failing:
    label = f"[{feat}]"
    print(f"    FAIL  {desc:<35} {label}")

print()
print(f"  Summary: {len(passing)}/{len(TESTS)} tests passing ({len(passing)/len(TESTS)*100:.0f}%)")
print()
if len(failing) == 0:
    print("  All tests green. Sprint goal met. OK")
elif len(failing) <= 3:
    print(f"  {len(failing)} test(s) remaining. Sprint finish is this session.")
else:
    print(f"  {len(failing)} tests still failing. Evaluate sprint scope with Coordinator.")
print()
print("  Key: failing tests ARE the sprint backlog. Each FAIL is the next task.")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ci-tdd-for-interpreters-2) <!-- code-viz link -->

### Critical Thinking Questions

{:start="4"}
4.  The `FunDecl` test has `expected_output = None`: a known requirement with no output yet.  What does that represent, and why write the test now?
5.  The Evaluator writes 5 failing tests and the Builder closes 3: what is velocity, and is a sprint with 2 failing tests "done"?
6.  When a passing test and `SEMANTICS.md` disagree, which wins, and what do you do?
{: start="4"}

---

---

# Peer Review Triage and a Release Checklist

## Model 3: Feedback Triage, Turning Peer Review Cards into Backlog

Raw peer review feedback is valuable but unusable until refined.  Triage converts each card into a decision: fix before Demo Day, disclose honestly, or put on the future-work list.  The middle bucket is the discipline.

> **Watch out!** "Disclose" is not "hide": have a rehearsed one-sentence description of the limitation ready for Demo Day.  An unprepared bug surfacing live costs far more than a candid limitation.

The Scribe collects all peer review cards and triages them live.  The cell below simulates that triage: it takes each card, classifies it into a bucket, and produces a backlog sorted by priority that you can assign on the spot.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-3 viz=env -->
```python
# Peer review feedback triage simulator.
# FEEDBACK: list of (team, type, text) where type is "strength"|"question"|"risk"
# Edit FEEDBACK to reflect what your team actually received today.

FEEDBACK = [
    ("Team Amber", "strength", "Error message names the exact line and column for undefined variable"),
    ("Team Amber", "question", "What does the loop variable contain after the while exits?"),
    ("Team Amber", "risk",     "Function with no return statement: silently returns None or crashes?"),

    ("Team Cobalt", "strength", "Niche feature (dice rolls) parses cleanly in three contexts"),
    ("Team Cobalt", "question", "Can you pass a function as an argument to another function?"),
    ("Team Cobalt", "risk",     "REPL does not recover from a parse error - requires restart"),

    ("Team Jade",   "strength", "Sample programs are polished and diverse (five different patterns)"),
    ("Team Jade",   "question", "String equality: == or a separate 'equals' operator?"),
    ("Team Jade",   "risk",     "Nested function calls crash on more than two levels of nesting"),

    ("Instructor",  "question", "Does your scoping rule apply inside while loop bodies?"),
    ("Instructor",  "risk",     "SEMANTICS.md says null returns default-value, but the code raises"),
]

# -- Triage rules --------------------------------------------------------------
# Each "risk" and "question" becomes a backlog item.
# Classify into: FIX (blocks demo), DISCLOSE (acknowledged, out of scope), FUTURE

def triage_item(text):
    """Heuristic classifier - replace with your team's actual judgment."""
    crash_words = ["crash", "restart", "None", "raises", "fails", "breaks"]
    if any(w.lower() in text.lower() for w in crash_words):
        return "FIX"
    scope_words = ["first-class", "pass a function", "nested", "two levels"]
    if any(w.lower() in text.lower() for w in scope_words):
        return "FUTURE"
    return "DISCLOSE"

print("=" * 60)
print("  PEER REVIEW TRIAGE REPORT")
print("=" * 60)
print()

buckets = {"FIX": [], "DISCLOSE": [], "FUTURE": [], "STRENGTH": []}
for team, kind, text in FEEDBACK:
    if kind == "strength":
        buckets["STRENGTH"].append((team, text))
    else:
        bucket = triage_item(text)
        buckets[bucket].append((team, kind, text))

print("  OK STRENGTHS (keep and amplify)")
for team, text in buckets["STRENGTH"]:
    print(f"    [{team}] {text}")

print()
print(f"  FIX BEFORE DEMO DAY ({len(buckets['FIX'])} items)")
for team, kind, text in buckets["FIX"]:
    print(f"    [{team}] {text}")
    print(f"           -> Assign to: ___  Due: ___  Done when: ___")

print()
print(f"  DISCLOSE AT DEMO DAY ({len(buckets['DISCLOSE'])} items)")
for team, kind, text in buckets["DISCLOSE"]:
    print(f"    [{team}] {text}")
    print(f"           -> Disclosure wording: ___")

print()
print(f"  FUTURE WORK ({len(buckets['FUTURE'])} items)")
for team, kind, text in buckets["FUTURE"]:
    print(f"    [{team}] {text}")

print()
print(f"  Totals: {len(buckets['FIX'])} fix / {len(buckets['DISCLOSE'])} disclose / {len(buckets['FUTURE'])} future")
print()
print("  Scribe: fill in the blanks above and commit BACKLOG.md before end of day.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ci-tdd-for-interpreters-3) <!-- code-viz link -->

### Reading the Code

- Every risk or question becomes exactly one item (FIX, DISCLOSE or FUTURE); unclassified feedback evaporates.
- DISCLOSE is the mature bucket: a named limitation costs a sentence, an unnamed one costs credibility.
- Strengths generate no items but show what design not to disturb.

### Try It Yourself

Run the triage on the cards your team actually received today.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-4 viz=env -->
```python
# TODO 1: replace this with the REAL cards from your peer review.
#         (reviewer, type, text) where type is strength | question | risk
FEEDBACK = [
    ("Team B",     "strength", "Error messages name the line and column"),
    ("Team B",     "risk",     "Parser crashes on an unclosed string literal"),
    ("Team C",     "question", "What happens when you divide by zero?"),
    ("Team C",     "risk",     "SEMANTICS.md says lexical scope, the code does dynamic"),
    ("Instructor", "risk",     "No test covers the while loop"),
    ("Team D",     "strength", "The REPL keeps state between lines"),
    ("Team D",     "question", "Can functions be passed as arguments yet?"),
]

# TODO 2: classify each risk and question yourself. The rule of thumb:
#         FIX      -- breaks the core demo story
#         DISCLOSE -- real, acknowledged, out of scope for this sprint
#         FUTURE   -- report material, not this term's work
CLASSIFICATION = {
    "Parser crashes on an unclosed string literal": "FIX",
    "What happens when you divide by zero?":        "DISCLOSE",
    "SEMANTICS.md says lexical scope, the code does dynamic": "FIX",
    "No test covers the while loop":                "FIX",
    "Can functions be passed as arguments yet?":    "FUTURE",
}

buckets = {"FIX": [], "DISCLOSE": [], "FUTURE": [], "UNCLASSIFIED": []}
strengths = []
for who, kind, text in FEEDBACK:
    if kind == "strength":
        strengths.append((who, text)); continue
    buckets[CLASSIFICATION.get(text, "UNCLASSIFIED")].append((who, text))

print("=== Strengths (no action, but do not disturb these) ===")
for who, text in strengths:
    print("  " + who.ljust(11) + text)

for name in ("FIX", "DISCLOSE", "FUTURE", "UNCLASSIFIED"):
    print("\n=== " + name + " (" + str(len(buckets[name])) + ") ===")
    for who, text in buckets[name]:
        print("  " + who.ljust(11) + text)

print("\n  Backlog items to assign before anyone leaves: " + str(len(buckets["FIX"])))
if buckets["UNCLASSIFIED"]:
    print("  UNCLASSIFIED is not a bucket. Sort these before you close the session.")

# TODO 3: every FIX item needs an owner and a date, today, in the room.
#         Print them as assignable lines and paste into your issue tracker.
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ci-tdd-for-interpreters-4) <!-- code-viz link -->

Expected: three FIX, one DISCLOSE, one FUTURE and no UNCLASSIFIED.  Anything left unclassified is the session's real work.

---

## Demo Day Release Checklist

Before Demo Day, the Evaluator verifies and signs each line:

1.  REPL and file-runner work from a fresh clone in under three minutes.
2.  Five samples, one for the niche, run with committed expected outputs.
3.  Tests pass; results table current.
4.  `SEMANTICS.md` and the grammar match the implementation.
5.  One failure case rehearsed and its disclosure worded.
6.  Every teammate can run the demo solo.
7.  Python version listed, dependencies pinned, setup tested by someone who did not write it.

The script below turns that checklist into code.  Each check must return True to pass.

<!-- run: id=cs374-tutorial-ci-tdd-for-interpreters-5 viz=env -->
```python
# Release checklist automator: enforces the 7-item checklist as code.
# Run this before Demo Day. Each check must return True to pass.

import os, subprocess, sys

def check(label, result, guidance=""):
    status = "OK" if result else "FAIL"
    print(f"  {status}  {label}")
    if not result and guidance:
        print(f"        -> {guidance}")
    return result

print("=" * 55)
print("  DEMO DAY RELEASE CHECKLIST")
print("=" * 55)
print()

results = []

# Check 1: README exists and contains setup instructions
readme_ok = os.path.exists("README.md") or os.path.exists("readme.md")
results.append(check("README exists with setup instructions", readme_ok,
    "Create README.md with: Python version, install steps, 'python main.py' usage"))

# Check 2: sample programs exist
samples = [f for f in os.listdir(".") if f.startswith("sample") and f.endswith(".lang")]
results.append(check(f"Sample programs present ({len(samples)} found, 5 required)",
    len(samples) >= 5,
    "Add sample_01.lang through sample_05.lang; one must show the niche feature"))

# Check 3: test suite file exists
test_file = os.path.exists("test_lang.py") or os.path.exists("tests.py")
results.append(check("Test suite file exists", test_file,
    "Create test_lang.py; run it; commit passing output"))

# Check 4: SEMANTICS.md exists and is non-empty
sem_ok = os.path.exists("SEMANTICS.md") and os.path.getsize("SEMANTICS.md") > 500
results.append(check("SEMANTICS.md exists and is non-trivial (>500 bytes)", sem_ok,
    "Must cover: scoping, truthiness, division, strings, null/absent-value policy"))

# Check 5: grammar file exists
grammar_ok = os.path.exists("grammar.ebnf") or os.path.exists("GRAMMAR.md")
results.append(check("Grammar document present", grammar_ok,
    "grammar.ebnf or GRAMMAR.md must match current implementation"))

# Check 6: main entry point is runnable
entry_ok = os.path.exists("main.py") or os.path.exists("lang.py")
results.append(check("Entry point (main.py or lang.py) exists", entry_ok,
    "python main.py --repl and python main.py program.lang must both work"))

# Check 7: no Python syntax errors in main entry point
if entry_ok:
    entry_file = "main.py" if os.path.exists("main.py") else "lang.py"
    try:
        result = subprocess.run([sys.executable, "-m", "py_compile", entry_file],
                                capture_output=True)
        syntax_ok = result.returncode == 0
    except Exception:
        syntax_ok = False
    results.append(check(f"Entry point has no Python syntax errors", syntax_ok,
        f"Run: python -m py_compile {entry_file}"))
else:
    results.append(check("Entry point syntax check (skipped: no entry file)", False,
        "Create main.py first"))

print()
passed = sum(results)
total  = len(results)
print(f"  {passed}/{total} checks passed")
if passed == total:
    print("  -> Ready for Demo Day. OK")
elif passed >= total - 1:
    print("  -> One item remaining. Fix it today.")
else:
    print(f"  -> {total - passed} items remaining. Triage them now.")
```
@LIA.eval(`["main.py"]`, `none`, `python3 main.py`)
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-ci-tdd-for-interpreters-5) <!-- code-viz link -->

## Terminal Walkthrough

Install pytest in an isolated environment and run two tests against synthetic values.

[Watch: Run a small pytest check]({{ site.baseurl }}/viz/?mode=terminal#cs374-tutorial-ci-tdd-for-interpreters-terminal-walkthrough) · [Inspect the simulator]({{ site.baseurl }}/viz/?mode=simulate#cs374-tutorial-ci-tdd-for-interpreters-terminal-walkthrough)

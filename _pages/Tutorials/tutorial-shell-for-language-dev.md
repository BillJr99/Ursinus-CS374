---
layout: textbook
permalink: /Tutorials/ShellForLanguageDev
title: "CS374: Shell Skills for Language Development"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - To use the terminal to run, test, and debug your language interpreter
    - To pipe interpreter output and compare it against expected output
    - To write a shell test harness that runs all test programs and reports PASS/FAIL
    - To use environment variables and exit codes to integrate with CI pipelines
    - To create a Makefile or run.sh that standardizes how your language is invoked

readings:
  - rtitle: "The Missing Semester of Your CS Education (Shell)"
    rlink: "https://missing.csail.mit.edu/2020/shell-tools/"
  - rtitle: "GNU Make Manual"
    rlink: "https://www.gnu.org/software/make/manual/make.html"

tags:
  - shell
  - tools
  - testing
  - final-project
---

# Shell Skills for Language Development

This tutorial teaches the shell skills to build, test and ship your CS374 interpreter: run it, capture output, write a PASS/FAIL harness, standardize it with a Makefile, and wire it into CI.  Work through it at a terminal; each step ends with a **Try it** box.

**What you need before you start.**  Step 0 needs only a terminal.  Steps 1 through 6 need an interpreter you can run (even one that only prints a token stream) and the [course development environment]({{ site.baseurl }}/Tutorials/DevEnvironment).

## If you are here from the Overview assignment

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain&tour=walkthrough#cs374-tutorial-shell-for-language-dev-7) <!-- code-viz walkthrough link -->

Part 1.5 of the [Overview assignment]({{ site.baseurl }}/Assignments/Overview) needs only **Step 0**: open a terminal, move between folders, save a file, search it with `grep`.  Step 0 needs no interpreter, and its *Try it* box is the Overview's Part 1.5, Step 1.  Come back for Steps 1 through 6 when your first programming assignment gives you an interpreter to test.

**The running example.**  Your interpreter runs as `python3 mylang.py <sourcefile>`; sources end in `.ml`, tests live in `tests/`, expected output in `expected/`.  Adapt paths to your layout.

| Step | You will build | Time |
|---|---|---|
| 0 | Terminal footing: open a shell, move around, save a file, search it with `grep` | 15 min |
| 1 | An interpreter you can run directly, with meaningful exit codes | 15 min |
| 2 | Output captured and diffed against expected results | 15 min |
| 3 | `test_runner.sh`, a harness that runs every test and reports PASS/FAIL | 30 min |
| 4 | A `Makefile` so `make test` is the only command anyone needs | 20 min |
| 5 | A debugging toolkit of shell one-liners | 20 min |
| 6 | Environment-variable configuration and a CI job | 25 min |

---

## Step 0: Open a Terminal, Move Around, and Save a File

This step needs no interpreter.  It is the terminal footing that Part 1.5 of the Overview assignment checks, and everything after it assumes.

### Open a terminal

| System | How to open it | What the prompt looks like |
|---|---|---|
| macOS | Cmd+Space, type `Terminal`, Enter | `you@laptop ~ %` |
| Windows, PowerShell | Start menu, type `PowerShell`, Enter (not "Command Prompt") | `PS C:\Users\you>` |
| Windows, WSL2 Ubuntu | Start menu, type `Ubuntu`, Enter (installed by Dev Environment Step 1) | `you@laptop:~$` |
| Linux | Ctrl+Alt+T, or Terminal from the apps menu | `you@laptop:~$` |
| VS Code, any system | Ctrl+` (backtick) or **View > Terminal**; opens in the current folder | one of the above |
| Course container | `docker compose run --rm cs374` from `cs374-work/.devcontainer/`, or **Reopen in Container** | `student@a1b2c3d4e5f6:/workspace$` |

We assume `bash` or `zsh`.  PowerShell aliases most command names (`pwd`, `ls`, `cd`, `cat`, `mkdir`, `rm`, `echo`); the differences that matter are noted as they come up.  WSL2 or Git Bash keeps every command on this page as written.

### Find where you are, and move

The terminal always has a current folder, and every relative path is measured from it.  These commands work the same in every shell above, including PowerShell:

<!-- run: id=cs374-tutorial-shell-for-language-dev-1 viz=show -->
```bash
pwd               # print the folder you are in
ls                # list what is here (ls -la also shows hidden files; in PowerShell, plain ls)
cd ~              # go to your home folder
mkdir -p ~/cs374  # make a folder for this course (in PowerShell: mkdir ~/cs374)
cd ~/cs374        # go into it
cd ..             # go up one level
cd tests          # go into a folder named tests, relative to where you are
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-1) <!-- code-viz link -->

`~` is home (`/Users/you`, `C:\Users\you`, `/home/you`); WSL2 sees Windows files under `/mnt/c/Users/you`.  `/`-paths are absolute, others relative; `.` is here, `..` its parent.  **Tab** completes; the up arrow recalls the previous command.

### Save a file from the terminal

When a step says "save this as `sample.txt`," first `cd` into the folder the file belongs in, then use one of these:

- **nano** (macOS, Linux, WSL2, container): `nano sample.txt`, paste, **Ctrl+O**, **Enter**, **Ctrl+X**.
- **vim**: `vim sample.txt`, **i**, paste, **Esc**, `:wq` **Enter**.  Stuck?  **Esc** then `:q!` **Enter**.
- **VS Code**: `code .`, **File > New File**, paste, **Ctrl+S**.  Check the name kept its extension and gained no extra `.txt`.
- **A redirect**, for a line or two: `printf 'let x = 1;\n' > sample.txt`; `>` overwrites, `>>` appends (Step 2).
- **PowerShell without nano**: `notepad sample.txt`, or `Set-Content sample.txt "let x = 1;"`.

Confirm it landed: `ls` shows the name and `cat` shows the contents.  If not, you saved into a different folder; `pwd` tells you which.

### Search a file with grep

`grep` prints every matching line; `-n` adds line numbers.  In PowerShell use `Select-String let sample.txt`.  The Appendix covers character classes, anchors and `-E`.

```bash
grep -n "let" sample.txt          # lines containing let, with line numbers
grep -rn "def eval_" src/         # the same, recursively through a folder
grep -c "TODO" interpreter.py     # count matching lines instead of printing them
```

In PowerShell, `Select-String let sample.txt` does the same.  The Appendix covers character classes, anchors and the `-E` flag.

---

> **Try it.**  This is the Overview assignment's Part 1.5, Step 1:
>
> ```bash
> mkdir -p ~/cs374 && cd ~/cs374 && pwd && ls -la
> printf 'let x = 1;\nlet y = x + 2;\nprint y;\n' > sample.txt
> cat sample.txt
> grep -n "let" sample.txt
> ```
>
> Expected: `pwd` ends in `cs374`, `cat` shows three lines, and `grep -n` shows lines 1 and 2.  In PowerShell: `mkdir ~/cs374; cd ~/cs374; pwd; ls`, then `Set-Content sample.txt "let x = 1;","let y = x + 2;","print y;"`, then `Select-String let sample.txt`.  If `grep` prints nothing, `cat` first: an empty file matches nothing.

---

## Step 1: Run Your Interpreter from the Terminal

### Basic invocation

The simplest way to run your interpreter on a source file:

```bash
python3 mylang.py tests/fibonacci.ml
```

If your project is a Python package (`__init__.py`), run it as a module instead; that resolves the package root regardless of where you `cd`.

```bash
python3 -m mylang tests/fibonacci.ml
```

Both forms work; the module form resolves the package root regardless of where you `cd`.

### Making your interpreter executable directly

Add a **shebang line** as the very first line of `mylang.py`:

```python
#!/usr/bin/env python3
```

Then mark the file executable:

```bash
chmod +x mylang.py
```

Now you can invoke it without spelling out `python3`:

```bash
./mylang.py tests/fibonacci.ml
```

`./` is required because the current directory is not on `PATH`; copy the file to `~/.local/bin/` to drop it.

### Exit codes, why they matter

Your interpreter should call `sys.exit()` with a meaningful code before it terminates:

<!-- run: id=cs374-tutorial-shell-for-language-dev-2 viz=show -->
```python
import sys

def main():
    # ... run the interpreter ...
    if error_occurred:
        sys.exit(1)   # non-zero = failure
    else:
        sys.exit(0)   # zero = success
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-2) <!-- code-viz link -->

Exit code `0` means success; non-zero means failure.  The shell, CI and your harness read it.  Without it Python exits `0` even after a crash, so every run reports as a pass.

Check the exit code of the last command with `$?`:

```bash
python3 mylang.py tests/bad_syntax.ml
echo $?          # prints 1 if your interpreter exited with sys.exit(1)
```

---

> **Try it.**  Add a shebang, `chmod +x`, and run `./mylang.py` on a test program.  Run it on a syntax error and check `echo $?`; if it prints `0`, fix it with `sys.exit(1)`.

---

## Step 2: Capture and Compare Output with Redirection

### Capturing output to a file

Redirect standard output to a file with `>`:

```bash
python3 mylang.py tests/fibonacci.ml > output.txt
```

The file `output.txt` is created (or overwritten) with everything the interpreter printed to stdout.  This is how you build your `expected/` directory in the first place.

### Capturing stderr alongside stdout

By default `>` only redirects stdout.  If your interpreter writes error messages to stderr, capture both streams with `2>&1`:

```bash
python3 mylang.py tests/bad.ml > output.txt 2>&1
```

`2>&1` means "redirect file descriptor 2 (stderr) to wherever file descriptor 1 (stdout) currently points."  Order matters: write `> file 2>&1`, not `2>&1 > file`.

### Comparing output with diff

`diff` reports differing lines.  Exit `0` means identical; non-zero means different.

```bash
diff expected/fibonacci.txt output.txt
```

`<( ... )` runs in a subshell and presents its stdout as a file.  This is the pattern your harness uses for every test.

```bash
diff expected/fibonacci.txt <(python3 mylang.py tests/fibonacci.ml)
```

### Appending vs overwriting

`>` overwrites. `>>` appends:

```bash
python3 mylang.py tests/case1.ml >> all_output.txt
python3 mylang.py tests/case2.ml >> all_output.txt
```

### Piping output through other commands

`|` sends the stdout of one command to the stdin of the next:

<!-- run: id=cs374-tutorial-shell-for-language-dev-3 viz=show -->
```bash
python3 mylang.py tests/fibonacci.ml | head -5    # first five lines of output
python3 mylang.py tests/fibonacci.ml | wc -l      # count output lines
python3 mylang.py tests/fibonacci.ml | sort        # sort output lines
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-3) <!-- code-viz link -->

---

> **Try it.**  Pick one test program, run it, and save the output as its expected file.  Now change one line of your evaluator so the result is wrong, and run the `diff` again; you should see exactly what changed.  Undo the change.  That diff is the whole idea behind Step 3.

---

## Step 3: Write a Shell Test Harness

Once you have more than two or three test cases, running them by hand becomes impractical.  A shell script can run all of them automatically and print a summary.

### Complete test_runner.sh

Save this as `test_runner.sh` at the root of your project:

<!-- run: id=cs374-tutorial-shell-for-language-dev-4 viz=show -->
```bash
#!/bin/bash
PASS=0; FAIL=0
for test in tests/*.ml; do
    name=$(basename "$test" .ml)
    expected="expected/${name}.txt"
    actual=$(python3 mylang.py "$test" 2>&1)
    if [ -f "$expected" ] && diff -q <(echo "$actual") "$expected" > /dev/null 2>&1; then
        echo "PASS: $name"
        ((PASS++))
    else
        echo "FAIL: $name"
        if [ -f "$expected" ]; then
            diff <(echo "$actual") "$expected"
        fi
        ((FAIL++))
    fi
done
echo "Results: $PASS passed, $FAIL failed"
[ $FAIL -eq 0 ]  # exit 0 if all pass, 1 if any fail
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-4) <!-- code-viz link -->

Make it executable:

```bash
chmod +x test_runner.sh
./test_runner.sh
```

### Line-by-line explanation

**`for test in tests/*.ml`**: the glob expands to matching paths before the loop; each iteration binds one to `test`.

**`name=$(basename "$test" .ml)`**: `$()` captures a command's stdout.  `basename` strips the directory and, with a second argument, the suffix: `tests/fibonacci.ml` becomes `fibonacci`.

**`actual=$(python3 mylang.py "$test" 2>&1)`**: run the interpreter and capture stdout and stderr; the quotes prevent word-splitting on filenames with spaces.

**`diff -q <(echo "$actual") "$expected" > /dev/null 2>&1`**: `diff -q` exits `0` when identical and `1` when different, printing nothing.  `[ -f "$expected" ]` skips tests with no expected file.

**`((PASS++))`**: `(( ))` is bash arithmetic.

**`[ $FAIL -eq 0 ]`**: the script's last command sets its exit code: `0` when `FAIL` is zero, `1` otherwise.  CI reads it.

### Creating the expected/ directory

Run this once when your interpreter output is correct:

<!-- run: id=cs374-tutorial-shell-for-language-dev-5 viz=show -->
```bash
mkdir -p expected
for f in tests/*.ml; do
    name=$(basename "$f" .ml)
    python3 mylang.py "$f" > "expected/${name}.txt" 2>&1
done
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-5) <!-- code-viz link -->

Commit `tests/` and `expected/` to git.

---

> **Try it.**  Save `test_runner.sh`, `chmod +x` it, and run it.  Every test should report PASS. Now break one on purpose and confirm the harness reports FAIL *and* exits non-zero (`echo $?`); a harness that always exits `0` will make CI green no matter what.

---

## Step 4: Standardize the Commands with a Makefile

A `Makefile` gives every contributor (including you after a vacation) a single consistent interface: `make run FILE=tests/fib.ml`, `make test`, and `make clean` work the same way for everyone.

### Complete Makefile

Save this as `Makefile` at the root of your project.  **Indented lines must use a real tab character, not spaces**; Make requires this.

<!-- run: id=cs374-tutorial-shell-for-language-dev-6 viz=show -->
```makefile
INTERP = python3 mylang.py
EXT    = .ml
TESTS  = $(wildcard tests/*$(EXT))
NAMES  = $(basename $(notdir $(TESTS)))

run:
	$(INTERP) $(FILE)

test: $(addprefix test-, $(NAMES))

test-%:
	@echo -n "Testing $*... "
	@diff <($(INTERP) tests/$*$(EXT) 2>&1) expected/$*.txt && echo PASS || echo FAIL

generate-expected:
	@for f in tests/*$(EXT); do \
		name=$$(basename $$f $(EXT)); \
		python3 mylang.py $$f > expected/$$name.txt 2>&1; \
	done

clean:
	find . -name __pycache__ -exec rm -rf {} + 2>/dev/null; true

.PHONY: run test generate-expected clean
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-6) <!-- code-viz link -->

### Usage

<!-- run: id=cs374-tutorial-shell-for-language-dev-9 viz=show -->
```bash
make run FILE=tests/fibonacci.ml    # run one file
make test                           # run all tests
make generate-expected              # regenerate expected/ directory
make clean                          # remove __pycache__ directories
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-9) <!-- code-viz link -->

### Makefile concept reference

**`$(wildcard pattern)`**: expands to all matches, including inside variable assignments.

**`$(notdir paths)`**: strips the directory: `tests/fibonacci.ml` -> `fibonacci.ml`.

**`$(basename paths)`**: strips the extension: `fibonacci.ml` -> `fibonacci`.  With `notdir`, bare test names.

**`$(addprefix prefix, list)`**: prepends `prefix`: `$(addprefix test-, fibonacci sorting)` -> `test-fibonacci test-sorting`.

**Pattern rule `test-%`**: `%` matches any stem; `$*` is that stem in the recipe.

**`@` prefix**: hides the command echo.

**`.PHONY`**: marks targets that are not files, so `make test` runs even if a file named `test` exists.

---

> **Try it.**  Run `make test`, then `make clean`.  Hand the command to a teammate who has never run your project and see whether it works on their machine without further explanation.  That is the bar the Makefile has to clear.

---

## Step 5: Build a Debugging Toolkit of One-Liners

### Count lines in your test suite

```bash
wc -l tests/*.ml
```

Line counts of every test file plus a total; a quick sanity check.

### Find all evaluator functions

```bash
grep -rn "def eval_" src/
```

`-r` searches recursively and prefixes each match with file and line.  Replace `src/` with `.` to search the whole project.

### Quick inline REPL

```bash
python3 -c "import mylang; print(mylang.tokenize('1+2'))"
```

`-c` runs a Python expression without opening a file.

### Measure interpreter performance

```bash
time python3 mylang.py tests/fibonacci.ml
```

Prints real (wall-clock), user (CPU) and sys (kernel) time.  If fibonacci takes more than a second, look for an accidental O(n²) algorithm.

### Syntax-check a module without running it

```bash
python3 -m py_compile lexer.py
```

Parses `lexer.py` and reports syntax errors without executing it; a fast typo check before the full suite.

### Step through an interpreter crash with pdb

```bash
python3 -m pdb mylang.py tests/crash.ml
```

Launches Python's built-in debugger.  Useful commands inside pdb:

| Command | Effect |
|---------|--------|
| `n` | Execute next line (step over) |
| `s` | Step into a function call |
| `c` | Continue running until the next breakpoint or crash |
| `p expr` | Print the value of `expr` |
| `l` | List source lines around the current position |
| `q` | Quit pdb |

On an unhandled exception, pdb opens a post-mortem prompt at the crashing line.  Type `p` and a variable name to inspect its value.

### Search for a keyword across all test programs

```bash
grep -l "letrec" tests/*.ml
```

`-l` prints only file names.  Use it to find which tests exercise a language feature.

### Show differences between two runs

```bash
diff <(python3 mylang.py tests/scoping.ml) <(python3 mylang_old.py tests/scoping.ml)
```

The two substitutions run in parallel and are compared directly; no temporary files.

---

> **Try it.**  Use `grep -rn` to find every place your evaluator dispatches on a node type.  Then run your interpreter on a program that crashes it, under `python3 -m pdb`, and walk to the failing frame.  Both are faster than adding print statements, and neither requires an IDE.

---

## Step 6: Configure with Environment Variables and Wire Up CI

Environment variables let you add debug flags to your interpreter without changing any source file or command-line argument parsing.

### Passing a variable for one command

Prefix the assignment directly before the command:

```bash
DEBUG=1 python3 mylang.py tests/scoping.ml
```

The variable `DEBUG` is set to `"1"` for that single invocation only.  It does not persist in your shell session after the command finishes.

### Reading env vars in Python

<!-- run: id=cs374-tutorial-shell-for-language-dev-10 viz=show -->
```python
import os
import sys

DEBUG = os.environ.get("DEBUG", "0") == "1"

def eval_expr(expr, env):
    if DEBUG:
        print(f"[eval] {expr}", file=sys.stderr)
    # ... rest of evaluator ...
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-10) <!-- code-viz link -->

`os.environ.get("DEBUG", "0")` returns the value of the `DEBUG` variable if it is set, or `"0"` if it is not.  Comparing to `"1"` gives you a boolean.  Writing debug output to `sys.stderr` keeps it separate from program output so your diff-based tests still work correctly.

### Combining multiple flags

```bash
DEBUG=1 TRACE_ENV=1 python3 mylang.py tests/closures.ml
```

<!-- run: id=cs374-tutorial-shell-for-language-dev-11 viz=show -->
```python
DEBUG     = os.environ.get("DEBUG",     "0") == "1"
TRACE_ENV = os.environ.get("TRACE_ENV", "0") == "1"

def lookup(name, env):
    if TRACE_ENV:
        print(f"[env] looking up {name!r} in {list(env.keys())}", file=sys.stderr)
    # ... rest of lookup ...
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-11) <!-- code-viz link -->

### Exporting variables for the whole session

If you want a flag active for every command in your terminal session, use `export`:

<!-- run: id=cs374-tutorial-shell-for-language-dev-12 viz=show -->
```bash
export DEBUG=1
python3 mylang.py tests/fibonacci.ml   # DEBUG is set
python3 mylang.py tests/scoping.ml     # DEBUG is still set
unset DEBUG                             # remove it when done
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-12) <!-- code-viz link -->

### Using env vars in your Makefile

```makefile
debug:
	DEBUG=1 $(INTERP) $(FILE)
```

Now `make debug FILE=tests/scoping.ml` runs the interpreter with debug output enabled.

### CI integration with exit codes and env vars

Most CI systems treat any non-zero exit code as a build failure.  `test_runner.sh` exits `1` when a test fails, so wire it straight into a job; no extra configuration.

<!-- run: id=cs374-tutorial-shell-for-language-dev-13 viz=show -->
```yaml
# .github/workflows/test.yml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: chmod +x test_runner.sh && ./test_runner.sh
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-shell-for-language-dev-13) <!-- code-viz link -->


---

> **Try it.**  Make `DEBUG=1` print the token stream, compare it with the plain run, commit the CI workflow, and watch one deliberately broken push fail.

---

## Quick Reference

| Task | Command |
|------|---------|
| Run interpreter | `python3 mylang.py tests/fib.ml` |
| Capture output | `python3 mylang.py tests/fib.ml > out.txt` |
| Capture stdout + stderr | `python3 mylang.py tests/fib.ml > out.txt 2>&1` |
| Inline diff (no temp file) | `diff expected/fib.txt <(python3 mylang.py tests/fib.ml)` |
| Check last exit code | `echo $?` |
| Run all tests | `./test_runner.sh` or `make test` |
| Regenerate expected output | `make generate-expected` |
| Run with debug flag | `DEBUG=1 python3 mylang.py tests/scoping.ml` |
| Syntax-check a module | `python3 -m py_compile lexer.py` |
| Debug a crash | `python3 -m pdb mylang.py tests/crash.ml` |
| Time a run | `time python3 mylang.py tests/fibonacci.ml` |
| Search for a pattern | `grep -rn "def eval_" src/` |
| Search, extended regex | `grep -rnE "parse_(expr\|term)" src/` |
| Search, whole word only | `grep -rnw "eval" src/` |
| Count matches | `grep -c "TODO" interpreter.py` |
| Print only the match | `grep -rnoE "[A-Z]+_[A-Z]+" lexer.py` |
| List matching files only | `grep -rl "Environment" src/` |
| Invert (lines *without*) | `grep -v "^#" grammar.bnf` |
| Clean caches | `make clean` |

## Appendix: grep in Depth and Capture Groups

The *Regular Expressions* session keeps a compact grep primer (flag table and the BRE-vs-ERE trap) because the Overview assignment grades a grep transcript.  The longer material lives here: character classes and anchors, then log triage with capture groups, then the named-group lexer.

### Character classes and anchors behave as you expect

```bash
grep -nE "^def "        parser.py   # ^ anchors to start of line
grep -nE "return$"      parser.py   # $ anchors to end of line
grep -nE "\bnum\b"      lexer.py    # \b is a word boundary: num, not number
grep -nE "[0-9]+\.[0-9]+" lexer.py   # a float literal; note the escaped dot
grep -nE "[[:alpha:]_][[:alnum:]_]*" lexer.py   # POSIX class = an identifier
```

Two portability notes: `\d` and `\w` are **not** POSIX; use `[0-9]` and `[[:alnum:]_]`.  `.` means any character, so escape a literal dot: `[0-9]+\.[0-9]+` matches `3.14`, while `[0-9]+.[0-9]+` would also match `3x14`.

> **Watch out!** `grep` is line-oriented, so it cannot match a pattern that spans a newline.  Wanting that means you have left regular-language territory and need a parser, the same boundary the *Regular Expressions* session draws between regular expressions and context-free grammars.

---

Capture groups turn a regex from a yes/no detector into a *parser of flat records*: each group carves out one field, and named groups label the fields.  Log triage turns thousands of text lines into structured data you can count, filter and sort.

### Log Triage: A Capture-Group Walkthrough

**Worked example.**  Take one log line and the triage pattern:

```
line:    2026-09-18 08:10:22 WARN disk usage 91%
pattern: (?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{2}:\d{2}:\d{2}) (?P<level>[A-Z]+) (?P<msg>.*)
```

The engine walks left to right, and each group records the *span* of text it consumed.  Character positions (0-indexed):

```
2026-09-18 08:10:22 WARN disk usage 91%
0.........1.........2.........3........
`--date--+ `-time-+ `lv+ `-----msg----+
```

| Group | Sub-pattern | Text captured | Span (start, end) |
|-------|-------------|---------------|-------------------|
| `date` | `\d{4}-\d{2}-\d{2}` | `2026-09-18` | (0, 10) |
| `time` | `\d{2}:\d{2}:\d{2}` | `08:10:22` | (11, 19) |
| `level` | `[A-Z]+` | `WARN` | (20, 24) |
| `msg` | `.*` | `disk usage 91%` | (25, 39) |

`[A-Z]+` stops cleanly after `WARN` because the next character is a space, outside the class, so the greedy quantifier has nothing more it may take.  `.*` in `msg` does swallow spaces and runs to end of line, because `.` matches everything except newline.

<!-- run: id=cs374-tutorial-shell-for-language-dev-7 viz=env -->
```python
import re
from collections import Counter

LOG = """\
2026-09-18 08:10:22 WARN disk usage 91%
2026-09-18 08:10:41 INFO backup started
2026-09-18 08:12:03 ERROR backup failed: disk full
2026-09-18 08:12:04 WARN retrying backup
2026-09-18 08:15:59 ERROR backup failed: disk full
2026-09-18 08:16:10 INFO alert emailed to admin
"""

PATTERN = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>[A-Z]+) (?P<msg>.*)")

records = []
for m in PATTERN.finditer(LOG):
    records.append(m.groupdict())
    if len(records) == 1:
        # show the spans for the first line, matching the walkthrough table
        for g in ("date", "time", "level", "msg"):
            print(f"  {g:5} = {m.group(g)!r:20} span {m.span(g)}")

print("\nTriage report:")
counts = Counter(r["level"] for r in records)
for level, n in counts.most_common():
    print(f"  {level:5} x{n}")

print("\nAll ERROR messages:")
for r in records:
    if r["level"] == "ERROR":
        print(f"  {r['time']}  {r['msg']}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-shell-for-language-dev-7) <!-- code-viz link -->

### Critical Thinking Questions

1.  State the rule that predicts where any greedy quantifier stops.
2.  A lowercase `warning` line: which group fails first, what does `finditer` do, and what smallest pattern change accepts both spellings?
3.  Relate `m.span(g)` and `m.groupdict()` to your lexer: what plays token types, and what plays the token stream?
4.  `.*` matches an empty message.  Bug or feature?  What one-character change rejects it?

---

### Named Groups and the Lexer Connection

**Named groups make a mini-lexer readable:**

<!-- run: id=cs374-tutorial-shell-for-language-dev-8 viz=env -->
```python
import re

# Named groups: each token type is a named group
TOKEN_SPEC = [
    ("NUMBER",   r"\d+(?:\.\d+)?"),
    ("KEYWORD",  r"\b(?:if|else|while|let|print|true|false)\b"),
    ("IDENT",    r"[A-Za-z_]\w*"),
    ("GE",       r">="), ("LE", r"<="), ("EQ", r"=="), ("NE", r"!="),
    ("ASSIGN",   r"="),
    ("GT",       r">"),  ("LT", r"<"),
    ("PLUS",     r"\+"), ("MINUS", r"-"), ("STAR", r"\*"), ("SLASH", r"/"),
    ("LPAREN",   r"\("), ("RPAREN", r"\)"),
    ("LBRACE",   r"\{"), ("RBRACE", r"\}"),
    ("SEMI",     r";"),
    ("SKIP",     r"[ \t\n]+"),
    ("COMMENT",  r"#[^\n]*"),
    ("ERROR",    r"."),
]

MASTER = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in TOKEN_SPEC))

def lex(source):
    line, line_start = 1, 0
    for m in MASTER.finditer(source):
        kind = m.lastgroup
        lexeme = m.group()
        col = m.start() - line_start + 1
        if kind == "SKIP":
            line += lexeme.count("\n")
            if "\n" in lexeme:
                line_start = m.end() - len(lexeme) + lexeme.rfind("\n") + 1
            continue
        if kind == "COMMENT":
            continue
        if kind == "ERROR":
            raise SyntaxError(f"line {line}, col {col}: unexpected {lexeme!r}")
        yield (kind, lexeme, line, col)

src = """let count = 0;
while (count <= 10) {
    count = count + 1;
}
print count;"""

for tok in lex(src):
    print(tok)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-shell-for-language-dev-8) <!-- code-viz link -->

### Critical Thinking Questions

{:start="5"}
5.  Why must multi-character operators like `>=` appear before single-character `>`?  What happens if you swap them?
6.  What would happen to the identifier `iffy` without the `\b` boundaries in `KEYWORD`?
7.  Why is the `ERROR` catch-all the *last* pattern, and what role does it play in error reporting?
8.  Why does accurate line and column tracking matter to a language learner?

---

Two lessons: a greedy quantifier stops where its character class stops allowing it, and regular expressions run out of power because a finite automaton has no stack and cannot count nesting.

> **Watch out!** Regular expressions **cannot match balanced (nested) parentheses** in general: $$\{(^n)^n \mid n \geq 0\}$$ is context-free, not regular, and for any regex there is a depth that fools it.  Nested structure needs a parser built from a context-free grammar, as the Parser assignment builds.

## Terminal Walkthrough

Use the tutorial’s exit-status pattern with a toy program. This records both a successful run and an expected error.

[Watch: Run a sample program and check its exit code]({{ site.baseurl }}/viz/?mode=terminal#cs374-tutorial-shell-for-language-dev-terminal-walkthrough) · [Inspect the simulator]({{ site.baseurl }}/viz/?mode=simulate#cs374-tutorial-shell-for-language-dev-terminal-walkthrough)

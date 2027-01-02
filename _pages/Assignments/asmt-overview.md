---
layout: assignment
permalink: /Assignments/Overview
title: "CS374: Principles of Programming Languages - Overview"

info:
  coursenum: CS374
  purpose: "To confirm your Python toolchain, judge two languages you already use against the course's evaluation criteria, and capture a baseline of your relationship with languages before the build begins."
  tilt:
    task: "Argue readability and writability tradeoffs in two languages you already know and translate a snippet across paradigms, verify your environment with the starter script, and write a short Language Autobiography."
    criteria: "I assess your work on a defended pair of language judgments and an honest paradigm translation, a verified environment, and a specific, reflective autobiography.  The rubric below has the details."
  points: 100
  goals:
    - To turn the reading's evaluation criteria into judgments you can defend about languages you already use
    - To classify a snippet's paradigm and name what it costs to translate it into another
    - To verify a working Python development environment for the semester's build
    - To demonstrate baseline command-line, git, and Python-environment fluency by navigating a shell, authenticating to GitHub with an SSH key, cloning and committing to a repository, and creating a reproducible environment with uv
    - To reflect on your language background as a baseline for the course
    - To run the provided starter script that exercises the libraries used throughout the semester
  rubric:
    - weight: 9.5
      description: "Part 0: Evaluating Languages and Paradigms"
      preemerging: Neither the language comparison nor the paradigm translation is attempted
      beginning: Two languages are named and a snippet is classified, but the claims are asserted without a design choice pointed to in either language
      progressing: Each language is tied to a specific design choice and the snippet is translated, but the write-up does not say what the translation cost, or does not commit to which criterion you value more
      proficient: Each of the two languages is tied to a named design choice that makes it more readable or more writable; the paradigm of the snippet is classified and it is translated (or the write-up argues concretely why it cannot be); the translation cost is named; and you say which criterion you would give up and why
    - weight: 34.5
      description: Environment Setup and Verification
      preemerging: Little or no evidence that the environment was attempted
      beginning: Some components verified, but the transcript is missing or incomplete, or only one or two of the three verification steps are completed
      progressing: Python environment verified with a complete transcript including version information; the starter script ran but with a minor failure (missing library, wrong Python version) documented with a hypothesis and fix attempt, or the command-line and git checkpoint is incomplete
      proficient: Python 3.10 or later verified; the starter script produces the expected banner; editor/IDE identified; all three verification steps produce transcript evidence; the command-line and git checkpoint (Part 1.5) is complete, showing shell navigation and search, an SSH key registered with GitHub and verified with `ssh -T`, a git commit pushed to a remote over SSH, and a uv environment; any failure is documented with error text, hypothesis, and resolution
    - weight: 34
      description: Language Autobiography
      preemerging: The autobiography is missing or does not address any of the four prompts
      beginning: The autobiography addresses some prompts superficially, without specific examples
      progressing: All four prompts are addressed with specific examples drawn from the student's own experience, with limited connection to course themes (parsing, semantics, scoping)
      proficient: All four prompts are addressed with specific examples; the "language fought you" entry uses precise vocabulary (syntax, semantics, type, scope, evaluation order); the reflection question is stated as an open question, not a question whose answer the student already knows
    - weight: 17
      description: Submission
      preemerging: No submission, or the submission is missing major components
      beginning: The submission is present but disorganized, transcript and autobiography are hard to tell apart, or one is missing
      progressing: All required components are present in one file, with a minor omission such as an unlabeled transcript section
      proficient: A single, well-organized PDF (or Markdown) containing a complete labeled transcript for every verification step and all four autobiography prompts, with the collaboration and time questions answered
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Welcome Activity"
      rlink: "https://www.billmongan.com/Ursinus-CS374-Overview"
    - rtitle: "Thain, Chapter 1"
    - rtitle: "uv: the Python environment manager we standardize on (Part 1.5)"
      rlink: "https://docs.astral.sh/uv/"
    - rtitle: "Setup (Route A): The Course Development Environment - Docker, Git, and GitHub"
      rlink: "../Tutorials/DevEnvironment"
    - rtitle: "Setup (Part 1.5): Shell Skills for Language Development, the step-by-step tutorial article this assignment's shell work follows"
      rlink: "../Tutorials/ShellForLanguageDev"
    - rtitle: "GitHub: Connecting to GitHub with SSH (generate a key, add it to your account, and test it)"
      rlink: "https://docs.github.com/en/authentication/connecting-to-github-with-ssh"

tags:
  - intro
  - languages

---
Welcome to CS374!  This warmup has two jobs: to confirm your tools before the build begins, and to capture your current relationship with programming languages as a baseline you'll come back to at the end of the semester.

> **Time budget.** About 3 to 4 hours: the container or local setup about 1.5, the shell work about 1, and the Language Autobiography about 1.  The install is the step that can eat time; if Docker will not start, come to office hours rather than fighting it alone.

One pointer before you begin.  Several assignments this semester offer **directions**, which are equivalent ways of meeting the same deliverable, and some of those directions build toward live-coded music.  If a language that makes music appeals to you, please skim the [Music and Live-Coding guide]({{ site.baseurl }}/Tutorials/MusicLiveCodingPath) this week.  You choose directions later, inside each assignment, so nothing is committed now.

---

## Start Here: What This Assignment Covers

This assignment is nine stages.  Each stage ends with one command whose output you paste into your submission, so you can always tell whether a stage is done.  Work down the table in order, and use the last column to find the steps.

| Stage | What you do | The command that proves it | What you paste | Where to find the steps |
|---|---|---|---|---|
| 0 | Judge two languages and translate a snippet, with a pencil | none | Your two judgments and the translation, under a `Part 0` heading | Part 0 |
| 1 | Open a terminal, learn to move around and save a file, and confirm Python 3.10 or later, installing Python and pip if you have to | `python3 --version` | The version line, and the pip version line if you installed Python here | Part 1, *Terminal Basics*, Step 1, and *Installing Python and pip* |
| 2 | Save and run the starter script | `python3 warmup_check.py` | The script's banner, and the container prompt if you ran it there | Part 1, Step 2 |
| 3 | Name your editor and prove it can run and debug a file | none | One sentence per bullet | Part 1, Step 3 |
| 4 | Navigate a shell and search a file | `grep -n "let" sample.txt` | The commands and their output | Part 1.5, Step 1 |
| 5 | Authenticate to GitHub with an SSH key | `ssh -T git@github.com` | The greeting that names your username | Part 1.5, Step 2 |
| 6 | Clone or create a repository, then commit and push | `git log --oneline` | The log showing a pushed commit | Part 1.5, Step 3 |
| 7 | Create a reproducible Python environment | `uv run python --version` | The output of the uv commands | Part 1.5, Step 4 |
| 8 | Write the Language Autobiography | none | Four labeled prompts, about a page | Part 2 |

### Three things to know before you begin

- **Do the stages in order.**  Stage 0 comes first, and it needs no computer.  Stages 1 through 3 are the environment; Stages 4 through 7 use that environment; Stage 8 needs no tools and can be written while anything downloads.
- **If a stage fails, document it and move on.**  A documented failure earns full credit for that stage: quote the error verbatim, state your hypothesis about the cause, and say what you tried to fix it.  Work down the Troubleshooting table at the end of this page before you post in the course channel.
- **You need** a laptop you can install software on, a GitHub account, and a few gigabytes of free disk.  If any of those is a problem, say so this week rather than in week four.

---

## Part 0: Thinking About Languages You Already Know

> **In this part:** Stage 0.  Two judgments about languages you use, and a snippet translated across paradigms.  No computer needed; do it first, in about fifteen minutes.

Readability and writability only get sharp when pointed at code you have written.

### 1. Two languages you already know

Pick two.  Write **one sentence each** naming a concrete *design choice* making one more **readable** and the other more **writable** (significant whitespace, type annotations, operator overloading, list comprehensions, semicolons, `null`), not a mood.  Then say which criterion you would give up, and why.

### 2. A snippet across paradigms

Take five lines in any language, classify their paradigm (imperative, OO, functional, declarative), rewrite them in a different paradigm, and name what the translation cost.  An unfinished translation with a precise statement of where it broke earns full credit.  Bring the sticking point to class.  Paste both parts under `Part 0`.

---

## Part 1: Getting Your Python Toolchain Working

> **In this part:** Stages 1 to 3 of the map.  You will pick a route, learn (or refresh) a few terminal basics, check your Python version, run the starter script, and name the editor you'll use all semester.

The course builds a language implementation in Python across six assignments.  Every stage uses `re`, `json` and `match`/`case` (Python 3.10+), so verify all three before the build begins.

### Which route should I take?

A route decides *where* Steps 1-3 run; the steps are identical either way.

| | Route A (recommended): the course dev container | Route B: native install |
|---|---|---|
| Who it is for | Anyone whose laptop can run Docker Desktop | Anyone whose laptop cannot run Docker |
| What you install | Docker Desktop and the course container, by following the [Development Environment tutorial]({{ site.baseurl }}/Tutorials/DevEnvironment) through its Step 4 | Python 3.10 or later, with pip (see *Installing Python and pip* under Step 1) |
| Where Step 2 runs | Inside the container, at the `student@...:/workspace$` prompt | In your own terminal |
| What you skip | Nothing; the tutorial's Step 4 toolchain checks go in your transcript as well | The tutorial |

**Decide at Step 2:** if Docker Desktop runs `hello-world`, use the container; otherwise go native and say so.  Route A is recommended because it carries the whole toolchain.

### Terminal Basics

Every step below happens at a terminal.  [Step 0 of Shell Skills]({{ site.baseurl }}/Tutorials/ShellForLanguageDev#step-0-open-a-terminal-move-around-and-save-a-file) covers opening one, moving around and saving a file on every supported system.  Work in `~/cs374` (or the Route A `cs374-work` clone) so the `cd` paths below agree.

### Step 1: Checking your Python version

**Do this.**  Open a terminal and run the version command.  On Windows in PowerShell the command is `python --version`, because a Windows Python installs itself as `python`.

```bash
python3 --version
```

**You should see.**  `Python 3.10.x` or later.  Inside the course container, `Python 3.11.x`.

**If it goes wrong.**

- `command not found` on Windows usually means you typed `python3` where PowerShell wants `python`.
- A version earlier than 3.10 means an older Python is first on your PATH.  Install 3.11 or later as below and open a new terminal.
- Right after an install, `command not found` again means the terminal predates the install.  Open a new one.

**Paste into your submission.**  The version line, and the `python3 -m pip --version` line as well if you installed Python below.

#### Installing Python and pip

Only do this if Step 1 came up short.  Install **Python 3.11 or later**; 3.10 is the hard floor, because the course uses `match`/`case`.  Run `brew install python@3.12` on macOS with Homebrew, use the [python.org](https://www.python.org/downloads/) installer elsewhere (check **Add Python to PATH** on Windows), or run `sudo apt install python3 python3-pip python3-venv` on Ubuntu or WSL2.  Then open a new terminal and rerun `python3 --version` and `python3 -m pip --version` (PowerShell: `python` and `python -m pip`).

**You should see.**  `python3 --version` prints the version you just installed, and `python3 -m pip --version` prints a pip version followed by the path of the Python it belongs to.  Check that the path points at the Python you just installed.

Always write `python3 -m pip` rather than a bare `pip`: a machine can hold several Pythons, and that form runs pip from inside the one you name, so the library lands where that Python looks for it.  Install a system Python first even though `uv` below can fetch a Python of its own, so that `python3` works in every terminal and every editor.

### Step 2: Saving and running the starter script

**Do this.**  Save the script as `warmup_check.py` ([Step 0 of Shell Skills]({{ site.baseurl }}/Tutorials/ShellForLanguageDev#step-0-open-a-terminal-move-around-and-save-a-file)): Route A in `cs374-work` (`/workspace`), Route B in `~/cs374`.

```python
# warmup_check.py: CS374 environment verification script
# Run with: python3 warmup_check.py

import sys, re, json

EXPECTED_PYTHON = (3, 10)

def check_python_version():
    v = sys.version_info
    ok = (v.major, v.minor) >= EXPECTED_PYTHON
    print(f"[{'OK' if ok else 'FAIL'}] Python {v.major}.{v.minor}.{v.micro}  "
          f"(need >= {EXPECTED_PYTHON[0]}.{EXPECTED_PYTHON[1]})")
    return ok

def check_re():
    # Test: tokenize a tiny expression
    pattern = re.compile(r"(?P<NUM>\d+)|(?P<PLUS>\+)|(?P<WS>\s+)")
    tokens = [(m.lastgroup, m.group()) for m in pattern.finditer("1 + 2")
              if m.lastgroup != "WS"]
    ok = tokens == [("NUM", "1"), ("PLUS", "+"), ("NUM", "2")]
    print(f"[{'OK' if ok else 'FAIL'}] re module: tokenized '1 + 2' -> {tokens}")
    return ok

def check_json():
    data = json.loads('{"language": "Mini", "version": 1, "strict": true}')
    ok = data["language"] == "Mini" and data["version"] == 1
    print(f"[{'OK' if ok else 'FAIL'}] json module: parsed {data}")
    return ok

def check_match_case():
    # Requires Python 3.10+
    def classify(x):
        match x:
            case int(n) if n < 0:  return "negative int"
            case int(n):           return "non-negative int"
            case str(s):           return f"string '{s}'"
            case _:                return "other"
    tests = [(-1, "negative int"), (5, "non-negative int"), ("hi", "string 'hi'")]
    ok = all(classify(v) == expected for v, expected in tests)
    print(f"[{'OK' if ok else 'FAIL'}] match/case: all {len(tests)} structural tests passed")
    return ok

def check_dataclasses():
    from dataclasses import dataclass
    @dataclass
    class Token:
        type: str
        value: str
        line: int = 1
    t = Token("NUM", "42")
    ok = t.type == "NUM" and t.line == 1
    print(f"[{'OK' if ok else 'FAIL'}] dataclasses: Token{t} constructed correctly")
    return ok

results = [
    check_python_version(),
    check_re(),
    check_json(),
    check_match_case(),
    check_dataclasses(),
]

print()
if all(results):
    print("=" * 50)
    print("  CS374 environment verified. OK")
    print("  You are ready to build a language.")
    print("=" * 50)
else:
    failed = sum(1 for r in results if not r)
    print(f"  {failed} check(s) failed. See above for details.")
    print("  Document each failure verbatim and bring it to class.")
```
Run it from that directory:

| Route | Where you run it | The commands |
|---|---|---|
| A | At the container prompt | `cd /workspace`, then `python3 --version`, then `python3 warmup_check.py` |
| B, macOS, Linux, or WSL2 | In your own terminal | `cd ~/cs374`, then `python3 warmup_check.py` |
| B, Windows PowerShell | In PowerShell | `cd ~/cs374`, then `python warmup_check.py` |

VS Code's Run button runs the same command; either transcript is fine.

**You should see.**  Five `[OK]` lines and the banner `CS374 environment verified. OK`.

**If it goes wrong.**

- `can't open file ... No such file or directory` means you are running from a different directory than the one you saved into.  `ls` (or `dir`) shows which directory you are in.
- A `[FAIL]` on the Python version line means Step 1 needs another pass.
- A `SyntaxError` at `match x:` means the Python that actually ran is older than 3.10, whatever `python3 --version` said in a different window.
- Check marks printing as odd characters is a Windows console encoding problem.  Run with `PYTHONIOENCODING=utf-8`, or read the `OK` and `FAIL` words instead.

**Paste into your submission.**  The full transcript: the prompt (including the container prompt on Route A), `python3 --version`, and the script's output.

### Step 3: Choosing your editor

**Do this.**  State which editor or IDE you will use for the semester and confirm that you can:

- Open, edit, and save a Python file.
- Run a Python file from within the editor, or from its integrated terminal.
- Set a breakpoint and inspect a variable in the debugger.

VS Code with the Python extension is recommended.  On Route A, VS Code with the Dev Containers extension, opened inside the course container, satisfies all three.  Avoid an IDE that hides the command line entirely; you will need `python3`, `git`, and occasionally `pip` directly.

**Paste into your submission.**  The editor's name and one sentence per bullet saying how you confirmed it.

### Wrapping up Part 1

**Capture a transcript** (copy-paste or screenshot) of all three steps.  If any step fails, document the error text verbatim, your hypothesis about the cause, and what you tried to fix it.  A well-documented failure with a follow-up plan earns full credit for that step.

---

### Get Scheme for the Functional Programming Unit

Use [Try Scheme](https://try.scheme.org/) in a browser if you want to work without installing anything.  For a local interpreter, use MIT Scheme or Guile, the implementations used in the [Scheme assignment]({{ site.baseurl }}/Assignments/Scheme) and the course container:

- **Course container:** Scheme is already installed.  Run `guile` for a REPL, or `guile your_file.scm` to run a file.
- **macOS:** with [Homebrew](https://brew.sh/) installed, run `brew install mit-scheme` or `brew install guile`.  Guile is the safer choice on Apple Silicon, where MIT Scheme is not always available.
- **Windows:** in Ubuntu on WSL, run `sudo apt install mit-scheme`.  If you use Cygwin instead, install `guile` through its installer.
- **Linux (Ubuntu):** run `sudo apt install mit-scheme`.

The [Scheme Essentials tutorial]({{ site.baseurl }}/Tutorials/SchemeEssentials) walks through using the interpreter.

---

## Part 1.5: Getting Comfortable with the Shell and Git

> **In this part:** Stages 4 to 7 of the map.  You will move around a shell and search a file, connect to GitHub with an SSH key, clone or create a repository and push a commit to it, and make a reproducible Python environment with uv.

You will build one language across six assignments, each importing the previous stage's component unchanged, all from the terminal and all under version control.  This checkpoint confirms those underlying tools work before the pipeline depends on them.  The steps below are complete on their own; [Development Environment]({{ site.baseurl }}/Tutorials/DevEnvironment) and [Shell Skills]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) go deeper.  Capture each step's output.

> **Route A note.**  Do the git steps inside the course container, against the `cs374-work` repository you created in the [Development Environment tutorial]({{ site.baseurl }}/Tutorials/DevEnvironment).  Create the SSH key in Step 2 on your host, because that is where it belongs.  Run the `uv` step on your host on both routes; the container already pins the course packages.


### Step 1: Moving around and searching a file

**Do this.**  Create a course directory, enter it, and list it:

```bash
mkdir -p ~/cs374 && cd ~/cs374 && pwd && ls -la
```

The directory is empty; make a file to search:

```bash
printf 'let x = 1;\nlet y = x + 2;\nprint y;\n' > sample.txt
cat sample.txt
```

In PowerShell use `Set-Content sample.txt "let x = 1;"` and `Select-String`.

Now run one search with `grep -n` (or `rg`):

```bash
grep -n "let" sample.txt
```

**You should see** `pwd` ending in `cs374`, `cat` printing your lines, and `grep` printing both matches.  Paste every command and output.

### Step 2: Connecting to GitHub with an SSH key

GitHub no longer accepts account passwords over HTTPS, so settle SSH auth now rather than at your first `git push`.  A key is a private/public pair; use an existing one or create it.  Follow 2a-2d in order and choose at most one alternative below.

#### 2a. Check for a key you already have

```bash
ls -al ~/.ssh
```

Look for `id_ed25519`/`id_ed25519.pub`; if registered with GitHub, jump to 2d.

#### 2b. Create a key

Ed25519 is the current default; use `ssh-keygen -t rsa -b 4096` instead only on a system too old to support it.  Accept the default path, `~/.ssh/id_ed25519`.  A passphrase is optional and worth setting; if you set one, load the key into the agent so you do not retype it on every push:

```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

Accept the default path (`~/.ssh/id_ed25519`).  A passphrase is optional and worth setting; if you set one, load the key into the agent so you are not retyping it every push: `eval "$(ssh-agent -s)"`, then `ssh-add ~/.ssh/id_ed25519`.

#### 2c. Register the public key with GitHub

Print it with `cat ~/.ssh/id_ed25519.pub` and copy the entire line.  On GitHub open **Settings -> SSH and GPG keys -> New SSH key**, give it a title that names the machine, and paste.  Paste the `.pub` file and nothing else: the file without `.pub` is your private key, and it never leaves your machine, never goes into a repository, and never gets pasted into a web form.

#### 2d. Test it

```bash
ssh -T git@github.com
```

**You should see.**  The first connection asks you to confirm GitHub's host fingerprint, and answering `yes` is expected.  Success looks like `Hi YOURUSERNAME! You've successfully authenticated, but GitHub does not provide shell access.`  That is the success message, not an error: GitHub is telling you the key works and that SSH to GitHub is only ever used for git, never for a login shell.  Paste that output, and use the SSH remote form from here on.

```bash
git remote set-url origin git@github.com:YOURUSERNAME/REPO.git
```

> **Route A:** the key lives on your host; inside the container use the PAT in the [Development Environment tutorial]({{ site.baseurl }}/Tutorials/DevEnvironment), but still register the key here.

### Step 3: Cloning, committing, and pushing

Get a repository on your machine, commit a file to it, and push that commit back to GitHub.

Which command starts you off depends on where the repository already exists, and this is the distinction worth learning once rather than guessing at every semester: **clone** when the repository is already on GitHub, and `git init` only when it is not.

#### 3a. Get the repository onto your machine

If the repository exists on GitHub (Classroom or `cs374-work`), clone it; `origin` is set automatically.  Copy the address from **Code**, **SSH** tab:

```bash
cd ~/cs374
git clone git@github.com:YOURUSERNAME/REPO.git
cd REPO
git remote -v
```

`git clone` creates a new folder named after the repository, inside whatever directory you run it from, which is why you `cd` into it on the next line.  `git remote -v` should print your SSH URL twice, once for fetch and once for push; that is your evidence that the working copy is wired to GitHub.  A repository with no commits yet clones with a warning that it is empty, and that is fine, since the commit below fills it.  If you are starting from a folder on your machine instead, create the repository on GitHub first (**+ > New repository**, no README, so the histories do not conflict), then run `git init` locally and attach that remote.

```bash
git init
git remote add origin git@github.com:YOURUSERNAME/REPO.git
```

#### 3b. Commit and push

Git versions files, so put at least one file in the repository before committing:


```bash
printf '# CS374 scratch repository\n' > README.md
git add README.md
git commit -m "first commit"
git push -u origin main
```

**You should see.**  `git commit` prints a line beginning `[main` with your message, and `git push` ends with `main -> main` and does not prompt for a username or password.

**If it goes wrong.**

- `git commit` without `-m` drops you into an editor, and `:q!` leaves it if that editor turns out to be `vim`.
- `git push` complains if your default branch is not named `main`, which `git branch -M main` fixes.
- A `git clone` that asks for a password means you copied the HTTPS address rather than the SSH one, so `git remote set-url origin git@github.com:YOURUSERNAME/REPO.git` puts it right without re-cloning.

**Paste into your submission.**  The output of `git log --oneline`, run after the push.

### Other ways to do Steps 2 and 3

If you would rather use the GitHub CLI, VS Code, or GitHub Desktop, [Other Ways to Connect to GitHub]({{ site.baseurl }}/Tutorials/DevEnvironment#other-ways-to-connect-to-github) walks through each one.  Choose at most one, and verify with `ssh -T git@github.com` either way.

### Step 4: Making a reproducible Python environment with uv

**Do this.**  Install [uv](https://docs.astral.sh/uv/) with your system's row; confirm `uv --version`.

| System | Install uv | Then |
|---|---|---|
| **macOS, with Homebrew** | `brew install uv` | Nothing; Homebrew's directory is already on your `PATH` |
| **macOS, Linux, or WSL2 Ubuntu** | The standalone installer: the one-line `curl` command in the first block below the table | Open a new terminal, or run `source $HOME/.local/bin/env`, so that `~/.local/bin` is on your `PATH` |
| **Windows, PowerShell** | The standalone installer: the one-line `powershell` command in the second block below the table, or `winget install --id=astral-sh.uv -e` | Open a new PowerShell window |
| **Any system, through pipx** | `pipx install uv`.  pipx itself comes from `brew install pipx` on a Mac, `sudo apt install pipx` on Ubuntu or WSL2, or `python -m pip install --user pipx` on Windows, each followed by `pipx ensurepath` | Open a new terminal, so that pipx's `~/.local/bin` is on your `PATH` |
| **Any system, through pip** | `python3 -m pip install uv` (PowerShell: `python -m pip install uv`) | Nothing, though on Ubuntu this meets the `externally-managed-environment` refusal described below, so use the `curl` or pipx row there |

The two standalone installer lines do not fit the table:

```bash
# macOS, Linux, or WSL2 Ubuntu
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```powershell
# Windows, in PowerShell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Confirm the install with `uv --version`.

> **pip or uv?**  uv pins project dependencies in `pyproject.toml`; use it.

In `~/cs374`, create a project, environment and `pytest`:

```bash
cd ~/cs374
uv init
uv venv
uv run python --version
uv add pytest
```

`uv init` writes the `pyproject.toml`, which is what `uv add` records the dependency in; without it, `uv add` stops with a message about a missing project.

**You should see.**  `uv run python --version` prints a Python version, and `uv add pytest` prints `Installed` lines that include `pytest`.

**If it goes wrong.**  What is being checked here is that the tools are installed and on your PATH, so the output that fails this step is `uv: command not found`, not a complaint about a missing project.  `uv: command not found` right after the installer means the terminal predates it; open a new one, or run `source $HOME/.local/bin/env`.  On a Mac, if `brew install uv` says your macOS version is unsupported, run `brew update` and retry.  If you cannot install uv at all, fall back to `python3 -m venv .venv`, `source .venv/bin/activate`, and `python3 -m pip install pytest` (PowerShell: `python -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `python -m pip install pytest`), and note the fallback in your submission.

**Paste into your submission.**  The output of all four commands.

### Handy References for the Command Line

Use these as needed; none of them is required reading.

- [Shell Skills for Language Development]({{ site.baseurl }}/Tutorials/ShellForLanguageDev): terminal basics and the later harness/Makefile steps
- [tldr pages](https://tldr.sh/): example-first cheat sheets
- [explainshell](https://explainshell.com/): flag-by-flag annotation
- [ShellCheck](https://www.shellcheck.net/): shell linting
- [regex101](https://regex101.com/): regex tester

### Part 1.5 Checklist

- [ ] A shell transcript showing directory creation, navigation, and a `grep`/`rg` search
- [ ] The output of `ssh -T git@github.com`, showing your GitHub username
- [ ] A `git log --oneline` transcript showing at least one commit pushed to a remote over SSH
- [ ] A `uv` (or documented fallback) transcript creating an environment and adding `pytest`

---

## Part 2: Your Language Autobiography

> **In this part:** Stage 8.  About a page (400-600 words) answering four prompts; a baseline you revisit in the final report.

### Prompt 1: Your language history

List every language and formal notation you have used (count regex, SQL, spreadsheets, HTML, config languages and shell scripts), with one sentence each on what it was good at from a user's view.

*Example opening:* "Python (four years): excellent for data exploration because the REPL makes it easy to try ideas without a compile step..."

### Prompt 2: A moment the language fought you

Describe one specific moment when a language was harder to use than you expected, meaning something you wanted to express that the language made difficult, surprising, or impossible.  Please be concrete, and name the language, the construct you were trying to write, and what the language made you do instead.

*Aim for* at least one of these used precisely: syntax, semantics, type, scope, evaluation order, binding.

### Prompt 3: A moment of elegance

Describe one feature of any language (or of a language feature you read about) that felt elegant the first time you understood it.  "Elegant" can mean surprisingly concise, surprisingly general, or surprisingly consistent.

### Prompt 4: An open question

Pose one question about how programming languages work that you hope this course answers: something you do not already know and could not look up on Wikipedia.

*Good questions:* "Why does Python have both `is` and `==`?"  "How does a compiler know which variables a closure captures?"  "Can termination be guaranteed without running a recursion?"

---

## Troubleshooting

Work down this table before you post in the course channel.  The Stage column matches the map at the top of the page.  If none of it helps, post the exact command you ran and its full output.

| Stage | Symptom | Likely cause | Fix |
|---|---|---|---|
| 1 | `python3: command not found`, or `python` opens the Microsoft Store on Windows | Python is not installed, or the terminal predates the install | Install it as in *Installing Python and pip*, then open a new terminal.  On Windows, use `python` wherever this page says `python3`, and if the Store keeps opening, turn off the `python.exe` and `python3.exe` entries under **Manage app execution aliases** |
| 1 | `python3 --version` prints 3.9 or earlier | An older Python is first on your PATH | Install 3.11 or later as in *Installing Python and pip*, open a new terminal, and check `which python3` (PowerShell: `Get-Command python`) |
| 1 | `No module named pip` | Python was installed without its package installer | `python3 -m ensurepip --upgrade` on macOS and Windows; `sudo apt install python3-pip` on Ubuntu and WSL2 |
| 2 | The banner's check marks print as odd characters | A Windows console encoding | Run with `PYTHONIOENCODING=utf-8`, or read the `OK`/`FAIL` words instead |
| 5 | `git@github.com: Permission denied (publickey)` | The key is not loaded in the agent, or its public half was never added to GitHub | `ssh-add -l` lists loaded keys and `ssh-add ~/.ssh/id_ed25519` loads yours; confirm the contents of `id_ed25519.pub` appear under Settings -> SSH and GPG keys; then retest with `ssh -T git@github.com` |
| 6 | `git push` asks for a password, then rejects it | The remote is the HTTPS address rather than the SSH one | run `git remote set-url origin git@github.com:YOURUSERNAME/REPO.git`, confirm with `git remote -v`, then push again |
| 6 | `git commit` opened an editor and you cannot get out | You omitted `-m`, and the editor is `vim` | Press **Esc**, type `:q!`, press **Enter**, then rerun `git commit -m "first commit"` |
| 6 | `git push` says `src refspec main does not match any` | Your default branch has another name, or nothing is committed yet | `git branch -M main`, confirm `git log --oneline` shows a commit, then push again |
| 7 | PowerShell: `Activate.ps1 cannot be loaded because running scripts is disabled on this system` | The default execution policy blocks the activation script | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once, then rerun the activate script |
| 7 | `error: externally-managed-environment` from `pip install` | Ubuntu and Debian protect the system Python from pip, and you installed outside a virtual environment | Use `uv add`, which never touches the system Python; or `python3 -m venv ~/cs374/.venv` and `source ~/cs374/.venv/bin/activate` first |

If Docker will not start, see Step 10 of the [Development Environment tutorial]({{ site.baseurl }}/Tutorials/DevEnvironment); for shell help, [Shell Skills]({{ site.baseurl }}/Tutorials/ShellForLanguageDev).

---

## Self-Check Before You Submit

Hold the submission against the rubric's `proficient` column:

- [ ] One labeled file (PDF preferred); route stated.
- [ ] Part 0 judgments and translation; Part 1 transcript with `python3 --version` and the banner.
- [ ] Part 1.5: navigation/`grep`, `ssh -T`, pushed `git log --oneline`, uv output.
- [ ] Failures quoted with hypothesis and attempt; all four prompts; collaboration, AI-disclosure and hours questions answered.

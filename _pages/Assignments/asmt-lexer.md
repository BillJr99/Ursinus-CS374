---
layout: assignment
permalink: /Assignments/Lexer
title: "CS374: Principles of Programming Languages - The Lexer"

info:
  coursenum: CS374
  purpose: "To turn the class tokenizer into the first permanent component of your language pipeline: a reusable Lexer with a stable peek/advance/expect interface."
  tilt:
    task: "Choose a direction, specify an ordered token grammar, build a reusable Lexer component with peek/advance/expect behind it, then add positioned error reporting and a full test suite."
    criteria: "I assess your work on a correctly ordered token spec, an idempotent side-effect-free Lexer interface, and precise error reporting with a full test suite. The rubric applies the same way to whichever direction you choose, and it lives on this page."
  points: 75
  goals:
    - To specify a complete token grammar for the project language using ordered regular-expression rules
    - To harden the class tokenizer into a reusable Lexer component with peek, advance, and expect interface methods
    - To implement string literals with escape sequences and JSON-configurable token specifications
    - To report lexical errors with precise line and column positions and support both fail-fast and collect-all error modes
    - To deliver a fully tested component that other code can import unchanged
  rubric:
    - weight: 9
      description: "Part 0: Before You Start - Tokens and Scanning"
      preemerging: The line is not tokenized and no token-class patterns are written
      beginning: The line is tokenized but tokens carry no types, or the awkward cases are not addressed
      progressing: The line is hand-tokenized with types and values and three patterns are written, but no overlapping pair is identified, or the 12foo and == cases are answered without reasoning
      proficient: x = 12 + foo(3) is hand-tokenized with a type and value per token; 12foo and = = versus == are each answered with a defended position; three token-class patterns are written and one overlapping pair is identified with a statement of which rule wins and why order matters
    - weight: 25
      description: "Token Specification (Goal 1: specify a complete token grammar using ordered regular-expression rules)"
      preemerging: Fewer than half the token types in the specification table are defined, or the patterns are so incorrect that the lexer cannot tokenize even simple programs
      beginning: Most token types are defined but several patterns are wrong (e.g., keywords not prioritized over identifiers, or operators missing from the spec)
      progressing: All required token types are defined with correct patterns, but the specification has a minor ordering or coverage gap (e.g., multi-character operators not listed before their single-character ones)
      proficient: Every token type in the specification table is defined in the correct priority order (keywords before IDENT, multi-character operators before their single-character prefixes, whitespace and comments skipped), showing command of ordered regular-expression rules; the spec is externalized in a loadable JSON file (or, in the generator-toolchain direction, expressed as an ordered Flex/PLY rule specification); and the lexing theory questions are answered with mechanism-level reasoning about maximal munch, keyword handling, and the lexer/parser division of labor
    - weight: 33
      description: "Lexer Implementation (Goal 2: harden the tokenizer into a reusable Lexer component with peek, advance, and expect)"
      preemerging: The Lexer class does not exist or the peek/advance interface is fundamentally broken
      beginning: The Lexer class exists with peek and advance, but one or both are incorrect (e.g., peek consumes input, or advance skips tokens)
      progressing: peek and advance work correctly for most inputs, but edge cases fail (e.g., repeated peek calls return different tokens, or EOF is not handled gracefully)
      proficient: The Lexer class implements peek, advance, and expect correctly; peek is idempotent, both return an EOF token at end of input, and expect raises a located LexError on mismatch, showing that the component is ready to be imported unchanged by the parser; the lexer has no side effects at import time
    - weight: 24
      description: "Error Handling, Positions, and Test Suite (Goals 3-5: escape sequences, precise error positions, collect-all mode, and a fully tested deliverable)"
      preemerging: Lexical errors crash Python with an unhandled exception, positions are absent, and no test suite exists
      beginning: Errors are caught and reported, but positions are missing or incorrect, and the test suite covers only a handful of token types
      progressing: Errors include line and column and the test suite covers most token types, but error recovery (collect-all mode) is missing or incorrect, and escape sequences are not fully tested
      proficient: Every error includes line, column, and the offending text; collect-all mode gathers every error in a single pass without stopping; string-literal escape sequences are fully implemented; and the test suite covers all token types, all escape sequences, all maximal-munch cases, and at least five deliberate error programs with expected messages verified, showing a deliverable that the team project can import unchanged
    - weight: 4
      description: "Using the First Draft Feedback"
      preemerging: The final submission does not mention the draft feedback
      beginning: The feedback is named, but the final work does not show the changes it prompted
      progressing: The final work shows some of the feedback applied, with a note naming the changes
      proficient: The final submission names the draft feedback that changed the work and shows the change in the code or readme
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  first_draft:
    description: "A complete attempt at Parts 0 through 3, scored 1 to 3 in each category. I return written feedback; use it in the final."
    rubric:
      - description: "Part 0 answers"
        one: "The line is not tokenized and no token-class patterns are written."
        two: "The line is tokenized but the awkward cases are not answered, or fewer than three patterns are written."
        three: "The line is hand-tokenized with types and values, the 12foo and == cases are answered with a defended position, and three patterns with one overlapping pair are written."
      - description: "Token specification"
        one: "Fewer than half the token types are defined, or the patterns cannot tokenize simple programs."
        two: "Most token types are defined, but several patterns are wrong or the ordering is missing."
        three: "Every token type is defined in the correct priority order and externalized in a loadable JSON file or an ordered Flex or PLY specification."
      - description: "Lexer component"
        one: "The Lexer class does not exist, or peek and advance are broken."
        two: "peek and advance work for most inputs, but one is incorrect or EOF is not handled."
        three: "peek is idempotent, advance and expect work, and expect raises a located LexError on mismatch."
      - description: "Errors and tests"
        one: "Errors crash the program, positions are absent, and no test suite exists."
        two: "Errors are reported with positions, but collect-all mode or escape sequences are missing and the test suite is thin."
        three: "Every error has line, column and text, collect-all mode gathers every error, and the test suite covers the token types, escapes and deliberate error programs."
      - description: "Submitted on time"
        one: "Submitted two or more days late, or not at all."
        two: "Submitted up to one day late."
        three: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Tokens and Scanning Activity"
      rlink: "Activities/liascript-tokensscanning.md"
      liapage: true
    - rtitle: "Python for Language Work: generators and yield, behind the tokenize generator"
      rlink: "../Tutorials/PythonForLanguageWork#generators-and-yield"
    - rtitle: "regex101 (interactive regex tester; set the Flavor to Python, and switch to PCRE only to use its step-by-step debugger)"
      rlink: "https://regex101.com/"
    - rtitle: "pythex (tests patterns with Python's own re module, in your browser)"
      rlink: "https://pythex.org/"

tags:
  - lexer
  - languages
  - pipeline
---
You turn the class tokenizer into a **component**: a module that other code imports unchanged.  You leave with a `Lexer` class behind a three-method contract (`peek`, `advance`, and `expect`), a token specification you can swap out with a JSON file, and a test suite that proves both.

**Three hand-ins.** The first draft is a complete attempt at Parts 0 through 3, due on the draft date in the syllabus; it is scored 1 to 3 in each category and worth 15 points. The final code is 75 points and carries a row for using the draft feedback. The [written problems]({{ site.baseurl }}/Assignments/LexerProblems) are 25 points. The final code and the written problems are 100 in all.

- **Build:** Parts 1-3 step by step (hand-rolled direction), or the same component from a generator specification.
- **Hand in:** one ZIP with `lexer.py`, `token_spec.json`, `token_spec_alt.json`, `test_lexer.py`, `test_output.txt`, and `readme.md`.  See [Deliverables](#deliverables).
- **Run and test:** `python3 test_lexer.py`, from your project folder, after each test class.
- **Graded on:** the final code is 75 points (token specification, `Lexer` class, errors/positions/test suite, warm-up, and using the first-draft feedback). The first draft is 15 points and the [written problems]({{ site.baseurl }}/Assignments/LexerProblems) are 25. The final code and the written problems are 100 in all.

> **Time budget.** About 8 to 10 hours, plus 90 minutes for the [written problems]({{ site.baseurl }}/Assignments/LexerProblems): Set Up and Part 0 about 1, the token specification about 2, the Lexer component about 3 to 4, errors and the test suite about 2, and the readme about 0.5.

Build one direction; skip the other.

---

## Choose Your Direction

Two directions, one deliverable.

| Direction | What you build | What you need | Pick this if |
|-----------|----------------|---------------|--------------|
| [**Hand-rolled Python**]({{ site.baseurl }}/Assignments/LexerPython) (the core direction) | The `Lexer` yourself, in Python, on top of the `re` module, following Parts 1-3 | Python 3.10 or newer and the standard library | You want the component built directly on `re`, following Parts 1-3.  Most students take this direction. |
| [**Generator toolchain**]({{ site.baseurl }}/Assignments/LexerToolchain) (Flex or PLY) | The same component from a generator specification: a Flex `.l` file (for C) or a PLY `tokens`/`t_*` module (for Python), wrapped behind the same `peek`/`advance`/`expect` contract | Flex with a C compiler and `make`, or the PLY package for Python | You want hands-on time with the tools that produce the scanners inside major compilers, and you are comfortable mapping Parts 1-3 onto a generator yourself. |

The generator direction swaps the *vehicle* of Parts 1 and 2 for a generator specification; Part 3, the deliverables, and the rubric apply the same way (Parts 2 and 3 are written on the [hand-rolled Python page]({{ site.baseurl }}/Assignments/LexerPython)).  The generator pathway has its own page: [The Lexer, Generator Toolchain Direction]({{ site.baseurl }}/Assignments/LexerToolchain).

---

## Set Up

You need Python 3.10 or newer with only the standard library, your class tokenizer and its tested Regex patterns, and a terminal and an editor (see the [dev environment]({{ site.baseurl }}/Tutorials/DevEnvironment) and [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) pages if either is new to you).

Make one folder (`mkdir cs374-lexer`, then `cd cs374-lexer`), create the six deliverable files in it up front, and run every command from inside it (`python3 --version` should report 3.10 or newer).

| File | What it is |
|------|------------|
| `lexer.py` | the Lexer module |
| `token_spec.json`, `token_spec_alt.json` | the default and alternate-dialect specifications |
| `test_lexer.py` | the test suite; save what it prints as `test_output.txt` |
| `readme.md` | interface notes, your Python version, and the theory answers |
| `explore_lexer.py`, `scratch.py` (scratch) | tour script and probe playground; not submitted |

There is no starter kit: this assignment is built from the code you write, following the contracts in Parts 1-3.

See the course schedule for the assigned and due dates.

| Checkpoint | You should have |
|------------|----------------|
| On assignment | `Token` dataclass and the token specification working |
| Checkpoint 1 | Full `TOKEN_SPEC` passing all maximal-munch cases, and the core `Lexer` class with `peek`/`advance`/`expect` working |
| NFA lab due | String escapes and JSON configuration (both dialects) |
| Due date | Error modes with precise positions and the full test suite complete; readme written; ZIP assembled and submitted |

---

## Part 0: Before You Start (Tokens and Scanning)

Do this part on paper (about twenty minutes): hand-tokenize `x = 12 + foo(3)` with a type and value per token; predict `12foo` and `= =` versus `==`; write regexes for three token classes; name one overlapping pair and which rule wins.  Bring your `12foo` answer to class.

---

## Part 1: Token Specification

> **Why this matters.** This lexer gets *maximal munch* from rule order: the scanner takes the *first* rule that matches, so keywords go before identifiers and longer operators before their prefixes.

### The interface you build

`lexer.py` is yours to write.  These are its parts; each name is a contract, not a fill-in.

| Piece | Contract |
| --- | --- |
| `Token` | a dataclass with `type`, `value`, `line`, `col`; EOF has type `"EOF"`, value `""`, and the position just past the last character consumed. A fifth field for a decoded string value is added in Part 2. |
| `TOKEN_SPEC` | a list of `(token_name, regex_pattern)` pairs in raw strings, ordered by priority |
| `COMPILED_SPEC` | one compiled pattern per entry, in the same order |
| `LexError` | an exception; Part 3 adds `line`, `col`, and the offending text |
| `advance_position(text, line, col) -> (line, col)` | the position just past `text`, given it starts at `(line, col)` |
| `match_rule(spec, source, pos) -> (name, match) or None` | the first rule in `spec` that matches at `pos` |
| `tokenize(source, spec=COMPILED_SPEC) -> Iterator[Token]` | one token per lexeme, skipping WHITESPACE and COMMENT, then one EOF token |

Two rules hold across them:

- `.match(source, pos)`, never `.search`: a rule must begin exactly where the scanner stands.
- The line and column count *all* matched text, including skipped whitespace and comments.

[A Lexer's Tools]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#a-lexers-tools) covers `re.compile`, `.match(source, pos)`, generators, and dataclasses with the short tour script `explore_lexer.py`.

---

### Theory questions (in your readme)

Answer three written questions from the Tokens and Scanning session in `readme.md` under a `Lexing Theory` heading (no code; graded within Part 1's rubric row):

1.  **Maximal munch, precisely.**  Your spec tokenizes `<==` as `LE` then `EQ`.  State the two rules (longest match, then rule order) that force this outcome, and give one input where the two rules would *disagree* if you applied them in the other priority.
2.  **Why keywords aren't the lexer's problem twice.**  Explain the two mechanisms that keep `iffy` one `IDENT`: rule ordering with boundary-aware patterns, versus lexing as an identifier and then reclassifying against a keyword table.  Name one cost of each.
3.  **The division of labor.**  `let 42 = x;` lexes without a single error.  In one sentence per stage, state why the lexer *must* accept it and which later pipeline stage rejects it, and say what this tells you about what a token stream does and does not promise.

---

## First Draft

The first draft is a complete attempt at Parts 0 and 1 on this page and Parts 2 and 3 on the [hand-rolled Python page]({{ site.baseurl }}/Assignments/LexerPython): the hand-worked Part 0 answers, the token specification, the `Lexer` component, error modes, and the test suite. Submit the same files you will submit at the final, in their draft state.  Its rules and rubric are the first-draft rubric on this page, scored 1 to 3 in each category.  Name the feedback that changed your work in the final readme.

## Deliverables

Submit a ZIP with the files below.

| File or artifact | What it shows | Rubric row |
|------------------|---------------|------------|
| `lexer.py` | The Lexer module, importable with no side effects | Token Specification; Lexer Implementation |
| `token_spec.json` | The default token specification, in priority order | Token Specification |
| `token_spec_alt.json` | The alternate dialect specification (`//` comments, `:=` assignment) | Token Specification; Lexer Implementation |
| `test_lexer.py` | The test suite with documented test cases | Error Handling, Positions, and Test Suite |
| `test_output.txt` | The output of running `python test_lexer.py` (all tests passing) | Error Handling, Positions, and Test Suite |
| `readme.md` | Approximately one page documenting the Lexer interface for the parser author (future you), including the TOKEN_SPEC ordering rationale, the two error modes, and the theory answers | Token Specification; Lexer Implementation |
| Part 0 answers (in `readme.md` under a `Part 0` heading) | Your hand-tokenization, the `12foo` and `==` positions, and the three patterns with the overlapping pair | Part 0: Tokens and Scanning |

**Generator-toolchain direction:** the structure is identical with the vehicle swapped.  Submit the `.l` file (plus a `Makefile` that builds the scanner from scratch) or the PLY lexer module; the default and alternate-dialect rule specifications; the wrapper exposing `peek`/`advance`/`expect`; the same test suite and `test_output.txt`; and a readme that also records your toolchain versions and explains the keyword-table idiom.

---

## Reflection Prompts

- Which scanning rule (maximal munch or priority) caused you a real bug, and how did your tests catch it?
- Which direction did you choose, and what did that choice make easier or harder than you expected?  If you took the generator toolchain: what did Flex or PLY do for you that you would otherwise have written by hand, and what did it hide that you had to recover?
- What about your lexer would you change if your language used significant indentation like Python?
- The `expect` method was designed for the parser's benefit.  Explain why the parser needs `expect` rather than just calling `advance` and checking the type afterward.

---

## Restored code

Code examples cut from this page are restored on the [restored code practice deck](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-restored-code-practice.md).

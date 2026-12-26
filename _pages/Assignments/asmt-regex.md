---
layout: assignment
permalink: /Assignments/Regex
title: "CS374: Principles of Programming Languages - Regular Expressions"

info:
  coursenum: CS374
  purpose: "To build a working command of regular expressions, starting from Python's re library and the backtracking the engine does when a quantifier has a choice, and ending with a tested pattern library, a text transformer, and a realistic log parser."
  tilt:
    task: "Work through three parts: the re API and backtracking, a tested ten-pattern library built on the check() harness, and a text transformer and log parser."
    criteria: "I grade this on your Part 1 write-ups and on the correctness of your patterns, transformer, and log parser.  The rubric below spells out each row."
  points: 75
  goals:
    - To use Python's re API deliberately, knowing what search, match, findall, sub, and finditer each return, and to explain backtracking as a search over decision points
    - To write and test a library of regular expressions for real-world data patterns against positive and negative cases
    - To apply regular expressions to realistic log-parsing and data-extraction tasks
  rubric:
    - weight: 25
      description: "The re API and Backtracking (Goal 1)"
      preemerging: The cells were not run, or the written answers restate the documentation without evidence from output
      beginning: The cells were run but the findall shape experiment is unanswered, or the answers do not distinguish group(0) from group(1)
      progressing: The questions are answered from real output and the traces are correct, but the finditer rewrite does not report positions
      proficient: Every question is answered from output you produced, the findall shape rule is stated in one sentence you would trust on an exam, and the finditer rewrite prints full text, capture, and start position for each match
    - weight: 40
      description: "Pattern Library and the check() Harness (Goal 2)"
      preemerging: The harness does not run, or fewer than five patterns are provided
      beginning: The harness runs but several patterns fail on edge cases, such as missing anchors that allow partial matches, or character classes that are too broad or too narrow
      progressing: All ten patterns pass the provided positive and negative test cases, but two or more would fail on hidden inputs, for example by permitting leading zeros in an integer or by leaving a pattern unanchored that should be anchored
      proficient: All ten patterns pass all provided and hidden test cases; every pattern is a raw string; each is named, carries a one-sentence explanation of each non-trivial construct, and is tested with at least three positive and two negative cases through the check() harness
    - weight: 35
      description: "Text Transformer and Log Parser (Goals 2, 3)"
      preemerging: Neither the transformer nor the log parser is implemented, or both produce clearly wrong output
      beginning: One of the two is implemented but produces incorrect output on several provided inputs, for example a date conversion using the wrong group references, or a log parser that drops records
      progressing: Both are implemented and produce correct output on the provided inputs, but the log parser does not handle malformed lines, or the transformer fails on edge cases such as dates at the start or end of a string
      proficient: Both work correctly on all provided and hidden inputs; malformed log lines are detected and reported with their line number; the configuration lives in a JSON file; and the errors.txt output is generated correctly
  readings:
    - rtitle: "Regular Expressions Activity"
      rlink: "Activities/liascript-regex.md"
      liapage: true
    - rtitle: "Python re Documentation"
      rlink: "https://docs.python.org/3/library/re.html"
    - rtitle: "regex101 (interactive regex tester; set the Flavor to Python, and switch to PCRE only to use its step-by-step debugger)"
      rlink: "https://regex101.com/"
    - rtitle: "pythex (tests patterns with Python's own re module, in your browser)"
      rlink: "https://pythex.org/"

tags:
  - regex
  - languages

---

In this assignment you learn Python's regex library by running it, then build a tested pattern library, a text transformer, and a log parser.  Parts 1 and 2 build the `check()` harness and the library; Part 3 puts those patterns to work.

Work the parts in order: each part uses what the one before it built.  Every code block here runs as it stands.  Write every pattern as a raw string (`r"..."`).

> **Time budget.** About 5 to 6 hours, plus 90 minutes for the [written problems]({{ site.baseurl }}/Assignments/RegexProblems): Part 1 about 1.5, Part 2 about 2 to 2.5, Part 3 about 1.5, and the write-up about 0.5.

**Pair policy.**  Parts 1 and 2 may be done in pairs, with driver and navigator at one screen and a swap at the start of Part 2.  If you pair, you each submit the same files for those parts and name the other in your readme.  You may also work alone.  Part 3 is individual work.

---

## Getting Started

### Environment and Setup

This assignment uses Python's dictionaries, f-strings, and files as well as `re`.  [Python for Language Work]({{ site.baseurl }}/Tutorials/PythonForLanguageWork) covers them if you have not used them.

Before you start, you need:

- Python 3.10 or newer.  The `re` and `json` modules are part of the standard library, so there is nothing to install.
- A text editor and a terminal.  If the terminal is new to you, read the [dev environment page]({{ site.baseurl }}/Tutorials/DevEnvironment) and the [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) first.

Confirm your Python version from the terminal (`python3 --version`; any 3.10 or newer is fine; use `python` if `python3` is not found):

> **Do this.** Make a project folder, move into it, and create the six files below: `writeups.md` (Part 1 and the reflection), `patterns.py` (Part 2), `transformer.py` (Part 3), `log_parser.py` and `config.json` (Part 3), and `readme.md`.  Every command on this page runs from inside this folder.  `touch` works in the macOS and Linux shells and in Git Bash on Windows; you can also save each new empty file from your editor into `cs374-regex/`.
>
> ```bash
> mkdir cs374-regex
> cd cs374-regex
> touch writeups.md patterns.py transformer.py log_parser.py config.json readme.md
> ```

### Suggested Pacing

See the course schedule for the assigned and due dates.  Finish Parts 1 and 2 first; Part 3 builds on both.  A suggested sequence:

| Checkpoint | You should have |
|------------|----------------|
| On assignment | Part 1 complete: the five verbs and the backtracking traces written up |
| Checkpoint 1 | Part 2 complete: the `check()` harness and all ten patterns with test cases |
| Checkpoint 2 | Part 3 transformer producing the sample output |
| Due date | Part 3 log parser complete; deliverables assembled and submitted |

---

## Part 1: The `re` API, and Watching the Engine Backtrack

Python's `re` library adds engineering conveniences to the formal theory of regular expressions.  The first table lists the pattern syntax this assignment relies on, and the second lists the functions that do the work.

| Syntax | Meaning | Example |
|--------|---------|---------|
| `^` | Anchor: the start of the string (of each line with `re.MULTILINE`) | `^#` matches a `#` only in the first position |
| `$` | Anchor: the end of the string (of each line with `re.MULTILINE`) | `\d$` matches a digit only in the last position |
| `\d` | Character class: one digit, `0`-`9` | `\d\d` matches `42` |
| `\w` | Character class: one word character (letter, digit, or `_`) | `\w+` matches `count_2` |
| `\s` | Character class: one whitespace character (space, tab, newline) | `a\s+b` matches `a   b` |
| `\b` | Word boundary: a zero-width position between a `\w` and a non-`\w` character, matching no character itself | `\b\d{5}\b` matches `19426` but not inside `194260` |
| `(...)` | Capturing group: remembers the text it matched so you can read it back | `#(\d+)` captures `1042` from `#1042` |
| `(?P<name>...)` | Named group: a capturing group you read by name instead of by number | `(?P<year>\d{4})` |
| `r"..."` | Raw string (Python, not regex): keeps Python's own backslash handling out of your way, so `r"\d"` reaches the engine as `\d`.  Use raw strings always. | `r"\b\d{5}\b"` |

Seven functions carry almost all the work.  The first three differ only in *where* the pattern must match; the next two differ in *how many* matches you get back and in what form.  There is no `re.matchall`: if you want every match, use `findall` or `finditer`; if you want the whole string to match, use `fullmatch`.

| Function | Where it looks | Returns | Use it when |
|----------|----------------|---------|-------------|
| `re.search(p, s)` | Anywhere in `s` | The first match object, or `None` | You want to know whether, and where, a pattern first appears |
| `re.match(p, s)` | Only at the start of `s` | A match object, or `None` | The text must *begin* with the pattern (it may continue past it) |
| `re.fullmatch(p, s)` | All of `s`, start to end | A match object, or `None` | You are validating: the *whole* string must be in the language, which is the formal-theory question "is `s` in L?" |
| `re.findall(p, s)` | All non-overlapping matches | A list of strings or tuples (shape depends on groups; see Step 1.1) | You want the matched text and nothing else |
| `re.finditer(p, s)` | All non-overlapping matches | An iterator of match objects, each with positions | You need the positions as well as the text, as a lexer does |
| `re.sub(p, repl, s)` | All non-overlapping matches | A new string with each match replaced by `repl` (which may use `\1` or `\g<name>`) | You want to rewrite or redact text |
| `re.compile(p)` | (none yet) | A compiled pattern with the same methods: `pat.search(s)`, `pat.finditer(s)`, and so on | You reuse one pattern many times, or want to name it once at the top of a file |

Each function also takes `flags=`: this assignment uses `re.IGNORECASE` (either case) and `re.MULTILINE` (`^` and `$` match at every line break).

### Step 1.1: Two walkthroughs, and the `findall` shape experiment

Both scripts go in `cs374-regex`.  Run each one and read what it prints, then change something and run it again.  That loop (edit, run, read the output) is the whole method for this part.

> **Do this.**
> 1. Create `five_verbs.py` in `cs374-regex` and paste the code below into it.
> 2. Run `python3 five_verbs.py` from that folder.  If Python says `can't open file ... No such file or directory`, your terminal is not in `cs374-regex`; change into it (the shell primer shows `cd`) and run again.

```python
import re

text = "Order #1042 shipped 2026-09-18 to Collegeville, PA 19426; order #1043 pending."

# search: first match, or None
m = re.search(r"#(\d+)", text)
print("first order number:", m.group(1) if m else "none")

# findall: all matches of the capture group
print("all order numbers:", re.findall(r"#(\d+)", text))

# groups: pull apart a date
m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
if m:
    year, month, day = m.groups()
    print(f"shipped on day {day} of month {month}, {year}")

# sub: redact zip codes
print(re.sub(r"\b\d{5}\b", "[ZIP]", text))

# finditer: positions, the lexer's best friend
for m in re.finditer(r"order", text, flags=re.IGNORECASE):
    print(f"'order' at characters {m.start()}-{m.end()}")
```

> **You should see.** Six lines.  The fourth is the sentence with the zip code replaced, and the last two give character offsets.

```text
first order number: 1042
all order numbers: ['1042', '1043']
shipped on day 18 of month 09, 2026
Order #1042 shipped 2026-09-18 to Collegeville, PA [ZIP]; order #1043 pending.
'order' at characters 0-5
'order' at characters 58-63
```

> **Now try this.**
> 1. Replace `19426` in the text with `194260` and run the file again.  The `[ZIP]` disappears, because `\b\d{5}\b` no longer finds five digits with a boundary on both sides.
> 2. Put `19426` back and confirm the redaction returns.  That loop (edit, run, read the output) is the entire method for this assignment.

**Reading the code.**  Ways to read a match object `m` (every use above checks `m` first, since `re.search` returns `None` on no match):

| On a match object `m` | Gives you | In the walkthrough |
|-----------------------|-----------|--------------------|
| `m.group(0)` (or `m.group()`) | The whole matched text | `#1042` |
| `m.group(1)`, `m.group(2)`, ... | The text captured by the first, second, ... parenthesized group, counting open parentheses from the left | `1042` from `#(\d+)` |
| `m.groups()` | A tuple of every capture at once | `('2026', '09', '18')` from the date pattern |
| `m.group("name")`, `m.groupdict()` | A named group's text, or a dictionary of all of them (Steps 3.1 and 3.3) | `m.group("year")` |
| `m.start()`, `m.end()` | The index where the match begins, and the index just past where it ends | `0` and `5` for the first `Order` |
| `m.span()` | Both at once, as `(start, end)` | `(0, 5)` |

`re.findall` changes shape with your pattern, and this trips up everyone once.  The next step makes it trip you now.

| Groups in the pattern | `re.findall` returns | Example on the walkthrough text |
|-----------------------|----------------------|---------------------------------|
| None | A list of whole matches | `r"#\d+"` gives `['#1042', '#1043']` |
| Exactly one | A list of just that group's text | `r"#(\d+)"` gives `['1042', '1043']` |
| Two or more | A list of tuples, one tuple per match | `r"#(\d)(\d+)"` gives `[('1', '042'), ('1', '043')]` |

Two more details.  `\b` matches a position, not a character, so without it `\d{5}` matches the first five digits of a longer number.  And `finditer` yields match objects with positions, which is why a lexer is built on `finditer` rather than `findall`.

Four nearly identical patterns give four different shapes.  Predict first, then run.

> **Do this.**
> 1. Create `findall_shapes.py` in the same folder and paste the code below into it.
> 2. Before you run it, write down what you expect each of the four lines to print.
> 3. Run `python3 findall_shapes.py` and compare.
> 4. Complete the `TODO` at the bottom of the file and run it again.

```python
import re

text = "CS374 meets TR, MATH-111 meets MWF, CS173 meets TR"

experiments = [
    (r"[A-Z]+-?\d+",              "no groups"),
    (r"([A-Z]+)-?\d+",            "one group"),
    (r"([A-Z]+)-?(\d+)",          "two groups"),
    (r"(?:[A-Z]+)-?(\d+)",        "one capturing, one non-capturing"),
]

for pattern, label in experiments:
    print(f"  {label:34} findall -> {re.findall(pattern, text)}")

# TODO: rewrite the last experiment with finditer and print, for each match,
#       the full text (m.group(0)), the captured digits, and m.start().
```

> **You should see.** Before the `TODO`, four lines in four shapes: strings, strings, tuples, strings.  After it, three lines giving full text, digits, and start position: 0, 16, 36.

```text
  no groups                          findall -> ['CS374', 'MATH-111', 'CS173']
  one group                          findall -> ['CS', 'MATH', 'CS']
  two groups                         findall -> [('CS', '374'), ('MATH', '111'), ('CS', '173')]
  one capturing, one non-capturing   findall -> ['374', '111', '173']
```

### Step 1.2: What to write up

Answer these questions in `writeups.md`, using output you produced.  The Reflection Prompts go in the same file.

1.  Predict, before running, what the redaction line prints.  What does `\b` contribute, and what over-matches without it?
2.  Design a one-line experiment that distinguishes `re.match` from `re.search`.  Run it, and state the rule in one sentence.
3.  The date pattern accepts `2026-99-99`.  Is that a defect of regular expressions, of this pattern, or of asking syntax to do the job of semantics?  Where in a language pipeline would the 99th month be caught?
4.  State the `findall` shape rule in one sentence you would trust on an exam.
5.  `finditer` reports start and end offsets.  Write two sentences to your future self explaining why a lexer needs exactly this capability and not only `findall`.

Complete the `TODO` in `findall_shapes.py` and include the file.

### Step 1.3: Tracing the backtrack by hand, then narrating it in code

Matching is not a single left-to-right sweep.  Whenever the pattern offers a choice, the engine takes the greedy choice first and remembers the decision point; if the rest of the pattern later fails, it backtracks to the most recent decision and tries the next alternative.

**Worked example.**  Match `a*ab` against `"aaab"` with `re.fullmatch` ("any number of `a`s, then one more `a`, then a `b`").  The greedy `a*` first takes every `a` it can, which is one too many.

| Step | `a*` currently holds | Rest of pattern needs | Rest of input is | Outcome |
|------|----------------------|-----------------------|------------------|---------|
| 1 | `"aaa"` (greedy maximum) | `ab` | `"b"` | `a` vs `b` fails -> **backtrack** |
| 2 | `"aa"` (gave one back) | `ab` | `"ab"` | `ab` = `ab` -> **MATCH** |

Two attempts, one backtrack.  Now trace the same pattern against `"ab"` on paper before you run anything.

This script implements `a*ab` as an explicit search that narrates every decision.

> **Do this.**
> 1. Create `backtrack.py` in `cs374-regex` and paste the code below into it.
> 2. Run `python3 backtrack.py`.

```python
import re

def trace_a_star_ab(s):
    """Match a*ab against ALL of s, narrating each backtracking step."""
    max_a = 0
    while max_a < len(s) and s[max_a] == "a":
        max_a += 1                    # the longest run of a's available to a*
    for k in range(max_a, -1, -1):    # greedy: try the LONGEST take first
        rest = s[k:]
        print(f"  a* holds {'a'*k!r:8} rest of input = {rest!r:8}", end=" ")
        if rest == "ab":
            print("-> literal 'ab' fits: MATCH")
            return True
        print("-> literal 'ab' does not fit: backtrack (give back one 'a')")
    print("  no choices left: overall FAILURE")
    return False

for s in ["aaab", "ab", "b", "aaa"]:
    print(f"Pattern a*ab vs {s!r}:")
    mine = trace_a_star_ab(s)
    real = bool(re.fullmatch(r"a*ab", s))
    print(f"  re.fullmatch agrees: {real == mine} (engine says {'MATCH' if real else 'no match'})\n")
```

> **You should see.** Four blocks, one per input.  Each narrated line is one attempt, and every block ends with `re.fullmatch agrees: True`.

```text
Pattern a*ab vs 'aaab':
  a* holds 'aaa'    rest of input = 'b'      -> literal 'ab' does not fit: backtrack (give back one 'a')
  a* holds 'aa'     rest of input = 'ab'     -> literal 'ab' fits: MATCH
  re.fullmatch agrees: True (engine says MATCH)

Pattern a*ab vs 'ab':
  a* holds 'a'      rest of input = 'b'      -> literal 'ab' does not fit: backtrack (give back one 'a')
  a* holds ''       rest of input = 'ab'     -> literal 'ab' fits: MATCH
  re.fullmatch agrees: True (engine says MATCH)

Pattern a*ab vs 'b':
  a* holds ''       rest of input = 'b'      -> literal 'ab' does not fit: backtrack (give back one 'a')
  no choices left: overall FAILURE
  re.fullmatch agrees: True (engine says no match)

Pattern a*ab vs 'aaa':
  a* holds 'aaa'    rest of input = ''       -> literal 'ab' does not fit: backtrack (give back one 'a')
  a* holds 'aa'     rest of input = 'a'      -> literal 'ab' does not fit: backtrack (give back one 'a')
  a* holds 'a'      rest of input = 'aa'     -> literal 'ab' does not fit: backtrack (give back one 'a')
  a* holds ''       rest of input = 'aaa'    -> literal 'ab' does not fit: backtrack (give back one 'a')
  no choices left: overall FAILURE
  re.fullmatch agrees: True (engine says no match)
```

> **Checkpoint.** Compare the `'ab'` block with your paper trace.  If your trace had `a*` start with `''` instead of `'a'`, you traced a reluctant star, not a greedy one.

**Reading the code.**  `max_a` is the most `a*` could take; the descending loop tries the longest take first and gives characters back only when forced (a reluctant `a*?` would count upward from 0).

> **Watch out.** On pathological patterns such as `(a+)+` against input that almost matches, decision points explode and matching can take exponential time (catastrophic backtracking).  Knowing where decisions accumulate is how you avoid writing such patterns.

---

## Part 2: The Harness and the Pattern Library

A test harness runs your pattern against strings with known answers and reports every disagreement.  `check()` uses `fullmatch`: a pattern matching only the front of `42abc` is too permissive, and `fullmatch` exposes it without handwritten `^` and `$`.

### Step 2.1: One pattern through the harness

> **Do this.**
> 1. Paste the code below at the top of `patterns.py`.
> 2. Run `python3 patterns.py`.  You should see one `PASS` line; the numbers count the test cases you supplied.
> 3. Break the pattern on purpose: delete the `-?` from `COURSE_CODE` and run again.  Read what the harness says, then put the `-?` back.

```python
import re

def check(name: str, pattern: str, should_match: list, should_not_match: list):
    """Run pattern against positive and negative test cases. Report all failures."""
    compiled = re.compile(pattern)
    failures = []
    for s in should_match:
        if not compiled.fullmatch(s):
            failures.append(f"  SHOULD match but did NOT: {s!r}")
    for s in should_not_match:
        if compiled.fullmatch(s):
            failures.append(f"  Should NOT match but DID: {s!r}")
    if failures:
        print(f"FAIL {name}:")
        for f in failures: print(f)
    else:
        print(f"PASS {name} ({len(should_match)} positive, {len(should_not_match)} negative)")

# P1 COURSE_CODE: 2-4 capital letters, an optional hyphen, then exactly three digits.
# {2,4} bounds the letter run; -? makes the hyphen optional; \d{3} is exactly three digits.
COURSE_CODE = r"[A-Z]{2,4}-?\d{3}"
check("COURSE_CODE", COURSE_CODE,
      should_match=["CS374", "MATH-111", "BIO101"],
      should_not_match=["cs374", "CS37"])
```

> **You should see.** One `PASS` line with the case counts; with the `-?` removed, `FAIL` names the string that stopped matching.  That loop (edit, run, read the failure) is the workflow for this part and the ten patterns.

```text
PASS COURSE_CODE (3 positive, 2 negative)
```

### Step 2.2: The Ten Required Patterns

> **Do this.** For each of P1 through P10, add this block to `patterns.py` below the harness, in the shape of P1 in Step 2.1, and run `python3 patterns.py` after each one:
> 1. A comment with one sentence per non-trivial construct in the pattern (a lookahead, a bounded repeat, an alternation).  The rubric asks for this sentence.
> 2. The pattern itself, as a raw string, named exactly as shown in the list.
> 3. A `check()` call with at least three `should_match` and two `should_not_match` strings, starting from the lists below and adding your own.

**P1 `COURSE_CODE`:** Ursinus course codes: 2-4 capital letters, optional hyphen, exactly three digits.
- Match: `CS374`, `MATH111`, `BIO-101`, `ENGL-201`
- No match: `cs374`, `CS3741`, `CS-37`, `374`

**P2 `IDENTIFIER`:** A legal programming identifier: letter or underscore first, then letters, digits, underscores.  Must match the full string.
- Match: `foo`, `_bar`, `x1`, `my_var_2`
- No match: `1foo`, `-x`, `foo bar`, `"x"`

**P3 `DECIMAL`:** Optional sign, required integer part, optional fractional part.  No bare `.`, no trailing dot.
- Match: `3`, `-3`, `+3.14`, `0.5`, `-0.001`
- No match: `.5`, `3.`, `--3`, `3..14`, `abc`

**P4 `TIME_12H`:** 12-hour time: hour 1-12, optional two-digit minutes, required `AM`/`PM` after one space.
- Match: `8 AM`, `12:00 PM`, `1:30 AM`, `11:59 PM`
- No match: `13:00 AM`, `0:00 AM`, `8:5 PM`, `8AM`, `8:00`

**P5 `EMAIL`:** Practical email (not RFC-compliant): word characters or dots, `@`, domain with at least one dot.
- Match: `user@example.com`, `bill.j@ursinus.edu`, `x@y.z`
- No match: `@example.com`, `user@`, `user@com`, `user @example.com`

**P6 `US_PHONE`:** `(NXX) NXX-XXXX` with N a digit 2-9.
- Match: `(215) 555-1234`, `(800) 223-4567`
- No match: `215-555-1234`, `(015) 555-1234`, `(215)555-1234`

**P7 `ISO_DATE`:** `YYYY-MM-DD` with month 01-12 and day 01-31.  Do not validate days-per-month; a regex cannot do that.
- Match: `2026-09-18`, `2000-01-01`, `1999-12-31`
- No match: `26-09-18`, `2026-9-18`, `2026-13-01`, `2026-00-15`

**P8 `HEX_COLOR`:** `#` plus exactly 3 or 6 hex digits, either case.
- Match: `#fff`, `#FFF`, `#1a2b3c`, `#ABC`
- No match: `#gg1122`, `fff`, `#1234`, `#12345g`

**P9 `IPV4_ADDRESS`:** Four 1-3 digit groups separated by dots.  The 0-255 range check is encouraged but not required.
- Match: `192.168.1.1`, `10.0.0.0`, `255.255.255.255`, `0.0.0.0`
- No match: `192.168.1`, `192.168.1.1.1`, `abc.def.ghi.jkl`

**P10 `MARKDOWN_LINK`:** `[text](url)` with text free of `]` and url free of `)`.
- Match: `[Google](https://google.com)`, `[CS374](../index.html)`, `[x](y)`
- No match: `[Google]`, `(https://google.com)`, `Google(https://google.com)`

> **You should see.** After the tenth pattern: ten `PASS` lines, no `FAIL` lines.  The counts are yours; they differ from these once you add cases.

```text
PASS COURSE_CODE (4 positive, 4 negative)
PASS IDENTIFIER (4 positive, 4 negative)
PASS DECIMAL (5 positive, 5 negative)
PASS TIME_12H (4 positive, 5 negative)
PASS EMAIL (3 positive, 4 negative)
PASS US_PHONE (3 positive, 3 negative)
PASS ISO_DATE (3 positive, 4 negative)
PASS HEX_COLOR (4 positive, 4 negative)
PASS IPV4_ADDRESS (4 positive, 3 negative)
PASS MARKDOWN_LINK (3 positive, 3 negative)
```

> **If it fails.**
> - `Should NOT match but DID`: the pattern is too permissive; narrow the class, quantifier, or optional piece that let the string through.
> - `SHOULD match but did NOT`: escape the literal (`.`, `(`, `[`) or add the missing `?`.
> - `re.error` before any `PASS` or `FAIL` line: the message reports the unbalanced bracket's position.
> - Still stuck on *why*?  Paste the pattern and failing string into [pythex](https://pythex.org/) or [regex101](https://regex101.com/) (Flavor: Python).

> **Watch out.**
> - P6 lists only two positive cases.  The rubric requires at least three, so add your own to every pattern that falls short.
> - I run hidden test cases too, including leading zeros where the description forbids them.  Add the negative cases that would catch those before I do.
> - `check()` uses `fullmatch`, so a pattern passes with or without `^` and `$`.  Part 3 reuses P5 and P6 without anchors, so decide deliberately.

---

## Part 3: Regex-Based Text Transformer and Log Parser

### Step 3.1: Groups and Group References

A *capture group* `(...)` remembers its text, and a *group reference* such as `\1` puts it back.  Work through [Capture Groups and Group References]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#capture-groups-and-group-references) before Step 3.2; the [activity's Part III](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-regex.md#21) has more worked examples.

### Step 3.2: Text Transformer

In `transformer.py`, write a `transform(text: str) -> str` function that applies these three substitutions, in this order:

1.  Redact emails: replace every email address with `[EMAIL]` using `re.sub`.  Use P5 from Part 2 without anchoring, because the address sits inside a longer sentence.
2.  Normalize dates: convert `MM/DD/YYYY` dates to ISO `YYYY-MM-DD`, capturing month, day, and year as groups and reordering them with group references.
3.  Redact phone numbers: replace US phone numbers (P6 from Part 2) with `[PHONE]`.

> **Contract for the date step.** Work it on its own first, with the self-test below, before you wire it into `transform`.  `US_DATE` matches `MM/DD/YYYY` with a valid month and day, as three capture groups in month/day/year order with `\b` at both ends; `DATE_ISO` is the replacement string that reorders those groups into `YYYY-MM-DD`.  Step 3.1 shows every piece this needs (grouped alternations, numbering, `\b`, replacement strings).

Paste this self-test below the skeleton in `transformer.py`.  Every line prints `ok` once `US_DATE` and `DATE_ISO` are right.  The last three cases must come through *unchanged*.

```python
DATE_CASES = [
    ("09/01/2026 opened registration",       "2026-09-01 opened registration"),     # date at the start
    ("registration closed 12/15/2026",        "registration closed 2026-12-15"),     # date at the end
    ("from 01/05/2026 to 05/01/2026",         "from 2026-01-05 to 2026-05-01"),      # two dates in one line
    ("13/01/2026 is not a month",             "13/01/2026 is not a month"),          # month out of range
    ("9/1/2026 has single digits",            "9/1/2026 has single digits"),         # MM/DD/YYYY needs two digits
    ("ticket 109/01/20265 is not a date",     "ticket 109/01/20265 is not a date"),  # digits run past the edges
]

for given, expected in DATE_CASES:
    got = re.sub(US_DATE, DATE_ISO, given)
    print("ok      " if got == expected else "MISMATCH", repr(got))
```

> **Do this.**
> 1. Open `transformer.py` and paste the skeleton below.  The three-line input paragraph you must demonstrate on is already in `SAMPLE`.
> 2. Fill in the three patterns and the three `re.sub` calls at the `# TODO` markers, copying P5 and P6 from `patterns.py` and stripping any anchors, then run `python3 transformer.py`.

```python
import re

EMAIL = r"..."      # TODO: P5 from Part 2, without anchors
US_DATE = r"..."    # TODO: MM/DD/YYYY, with month, day, and year as three capture groups (see Step 3.1)
DATE_ISO = r"..."   # TODO: replacement string that reorders the groups into YYYY-MM-DD
US_PHONE = r"..."   # TODO: P6 from Part 2, without anchors

def transform(text: str) -> str:
    """Redact emails, normalize MM/DD/YYYY dates to ISO, then redact phone numbers."""
    # TODO: three re.sub calls, in the order listed above
    return text

SAMPLE = """Contact MONGAN, WILLIAM at jane.doe@example.com or call (610) 555-0192.
The registration deadline was 09/01/2026.
A second contact: support@ursinus.edu, deadline 12/15/2026."""

if __name__ == "__main__":
    print(transform(SAMPLE))
```

> **You should see.** These three lines.  Everything outside the redacted and converted pieces stays exactly as it was in `SAMPLE`.

```text
Contact MONGAN, WILLIAM at [EMAIL] or call [PHONE].
The registration deadline was 2026-09-01.
A second contact: [EMAIL], deadline 2026-12-15.
```

> **If it fails.**
> - Nothing is replaced: strip the `^` and `$` carried over from Part 2.
> - Wrong date order: the group references do not run month, day, year left to right.
> - `\x01` in the output: the replacement string is missing its `r` prefix.
> - Partial changes or `--` slots: wrap the alternation in parentheses so `|` does not split the whole pattern.
> - `re.error: invalid group reference`: the replacement names a group the pattern does not have (`(?:...)` does not count).
> - `13/01/2026` or `109/01/20265` gets rewritten: the month range or `\b` boundaries are missing (see the contract above).
> - Phone number survives: escape its parentheses so `(` matches a literal `(`.

### Step 3.3: Log Parser

In `log_parser.py`, write a `parse_log(log_path: str, config_path: str)` function for the provided server log, [server.log]({{ site.baseurl }}/files/starters/regex/server.log).  Each line looks like `2026-09-04 08:10:22 WARN disk usage 91% on /dev/sda1`.  The function must:

1.  Use one `re.finditer` pattern with named groups to extract `date`, `time`, `level`, and `message` from each log line.
2.  Report counts by level (how many INFO, WARN, and ERROR lines).  `DEBUG` lines are well-formed but are not counted.
3.  Report the earliest and latest timestamps, as strings in `YYYY-MM-DD HH:MM:SS` format.
4.  Extract every percentage value (`\d+%`) mentioned in WARN lines and report the maximum.
5.  Write every line whose level is `ERROR`, plus any malformed line that mentions `ERROR`, each prefixed with its original line number, to `errors.txt`.

The named-group pattern must match the line format `YYYY-MM-DD HH:MM:SS LEVEL message text here` exactly.  Store both the input log path and the output `errors.txt` path in a JSON configuration file rather than in the code.

> **Do this.** Paste the two-key object below into `config.json`, and save [server.log]({{ site.baseurl }}/files/starters/regex/server.log) in `cs374-regex/`.  Then paste the skeleton into `log_parser.py`, fill in the pattern and the `# TODO` markers, and run `python3 log_parser.py`.

```json
{
  "log_path": "server.log",
  "errors_path": "errors.txt"
}
```

```python
import json
import re

LINE = re.compile(r"...")   # TODO: named groups date, time, level, message

def parse_log(log_path: str, config_path: str) -> None:
    """Parse the log at log_path.  Read the errors.txt path from the JSON at config_path."""
    with open(config_path) as f:
        config = json.load(f)
    # TODO: read the log and collect counts, timestamps, and the max WARN percentage from the named groups
    # TODO: write every ERROR-level line, plus any malformed line mentioning ERROR, with its line number, to config["errors_path"]
    # TODO: print the five report lines shown below

if __name__ == "__main__":
    with open("config.json") as f:
        cfg = json.load(f)
    parse_log(cfg["log_path"], "config.json")
```

> **You should see.** Five report lines in this shape, and a new `errors.txt` in `cs374-regex/`.  With the provided log, treating `DEBUG` lines as well-formed but uncounted, and reporting (not dropping) malformed lines, prints exactly these values.  Open `errors.txt` and confirm each line begins with its line number from the original log.

```text
Counts: INFO=37, WARN=10, ERROR=4
Earliest: 2026-09-01 00:01:14
Latest:   2026-09-04 23:59:59
Max WARN percentage: 91%
ERROR lines written to errors.txt
```

> **If it fails.**
> - `FileNotFoundError: server.log`: the log is not in `cs374-regex/`, or you ran the command from a different folder.
> - Every count is zero: the pattern matches nothing.  If you anchored it with `^` and `$` and run `finditer` over the whole file, add the `re.MULTILINE` flag so the anchors match at each line, not only at the ends of the file.
> - `KeyError: 'date'`: a named group is misspelled, or the pattern uses a plain group `(...)` where a named group `(?P<date>...)` is required.

> **Watch out.** The rubric asks for more than the five items above: malformed lines must be reported with their line number, the configuration must live in `config.json`, and `errors.txt` must be generated by the program.  `enumerate(lines, start=1)` keeps a line number next to each line.

---

This assignment is 75 points and the [written problems]({{ site.baseurl }}/Assignments/RegexProblems) are 25 points: 100 in all. The problems are six paper questions, due with this assignment.

---

## Deliverables

Submit one repository or archive containing the following.

- `writeups.md`, carrying your answers to the "What to write up" prompts in Part 1.
- `patterns.py`, the `check()` harness and all ten patterns with their positive and negative cases.
- `transformer.py` and `log_parser.py`, with the JSON configuration file the log parser reads and the `errors.txt` it produces.
- `readme.md`, naming your partner if you paired on Parts 1 and 2, and listing anything you could not finish.

Every pattern is a raw string.  Every file runs as submitted; a file that raises on import earns the preemerging row for whatever it was meant to demonstrate.

---

## Self-Check Before You Submit

Work down this list with the files open, because each row is something I check first.

- Every code file runs from a clean shell without editing a path.
- Every pattern is a raw string, and each non-trivial construct carries a one-sentence explanation.
- Every pattern has at least three positive and two negative cases, and the negative cases genuinely fail.
- The log parser names the line number of every malformed line, and its configuration lives in JSON rather than in the code.

---

## Reflection Prompts

Answer these in `writeups.md`, in a paragraph each.

- Which of the five `re` verbs did you reach for most, and which one did you misuse at least once before the output corrected you?
- Name the moment in Part 1 where the engine did more work than you expected.  What property of the pattern caused it, and how would you recognize that property in a pattern someone else wrote?

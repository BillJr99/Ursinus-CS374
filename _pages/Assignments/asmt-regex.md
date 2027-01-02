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
    - weight: 22.5
      description: "The re API and Backtracking (Goal 1)"
      preemerging: The cells were not run, or the written answers restate the documentation without evidence from output
      beginning: The cells were run but the findall shape experiment is unanswered, or the answers do not distinguish group(0) from group(1)
      progressing: The questions are answered from real output and the traces are correct, but the finditer rewrite does not report positions
      proficient: Every question is answered from output you produced, the findall shape rule is stated in one sentence you would trust on an exam, and the finditer rewrite prints full text, capture, and start position for each match
    - weight: 36
      description: "Pattern Library and the check() Harness (Goal 2)"
      preemerging: The harness does not run, or fewer than five patterns are provided
      beginning: The harness runs but several patterns fail on edge cases, such as missing anchors that allow partial matches, or character classes that are too broad or too narrow
      progressing: All ten patterns pass the provided positive and negative test cases, but two or more would fail on hidden inputs, for example by permitting leading zeros in an integer or by leaving a pattern unanchored that should be anchored
      proficient: All ten patterns pass all provided and hidden test cases; every pattern is a raw string; each is named, carries a one-sentence explanation of each non-trivial construct, and is tested with at least three positive and two negative cases through the check() harness
    - weight: 31.5
      description: "Text Transformer and Log Parser (Goals 2, 3)"
      preemerging: Neither the transformer nor the log parser is implemented, or both produce clearly wrong output
      beginning: One of the two is implemented but produces incorrect output on several provided inputs, for example a date conversion using the wrong group references, or a log parser that drops records
      progressing: Both are implemented and produce correct output on the provided inputs, but the log parser does not handle malformed lines, or the transformer fails on edge cases such as dates at the start or end of a string
      proficient: Both work correctly on all provided and hidden inputs; malformed log lines are detected and reported with their line number; the configuration lives in a JSON file; and the errors.txt output is generated correctly
    - weight: 5
      description: "Using the First Draft Feedback"
      preemerging: The final submission does not mention the draft feedback
      beginning: The feedback is named, but the final work does not show the changes it prompted
      progressing: The final work shows some of the feedback applied, with a note naming the changes
      proficient: The final submission names the draft feedback that changed the work and shows the change in the code or writeup
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  first_draft:
    description: "A complete attempt at Parts 1 through 3, scored 1 to 3 in each category. I return written feedback; use it in the final."
    rubric:
      - description: "Part 1 write-ups"
        one: "The re verbs are not run, or the answers restate the documentation without output."
        two: "Some questions are answered from output, but the findall shape rule or the finditer rewrite is missing."
        three: "Every Part 1 question is answered from output you produced, with the findall shape rule and the finditer rewrite."
      - description: "Pattern library"
        one: "Fewer than five patterns, or the harness does not run."
        two: "The harness runs and most patterns pass the provided cases, but several would fail on hidden inputs."
        three: "All ten patterns pass the provided cases, are raw strings, and carry a one-sentence explanation and positive and negative tests."
      - description: "Transformer and log parser"
        one: "Neither is implemented, or both produce clearly wrong output."
        two: "One is implemented, or both run but produce incorrect output on several inputs."
        three: "Both run correctly on the provided inputs, with malformed log lines reported by line number."
      - description: "Questions for feedback"
        one: "No questions or notes."
        two: "A question or blocker is described, but not what you tried."
        three: "Specific questions about what is hard, with what you already tried."
      - description: "Submitted on time"
        one: "Submitted two or more days late, or not at all."
        two: "Submitted up to one day late."
        three: "Submitted on or before the due date and time."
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

**Three hand-ins.** The first draft is a complete attempt at Parts 1 through 3, due on the draft date in the syllabus; it is scored 1 to 3 in each category and worth 15 points. The final code is 75 points and carries a row for using the draft feedback. The [written problems]({{ site.baseurl }}/Assignments/RegexProblems) are 25 points. The final code and the written problems are 100 in all.

> **Time budget.** About 5 to 6 hours, plus 90 minutes for the written problems: Part 1 about 1.5, Part 2 about 2 to 2.5, Part 3 about 1.5, and the write-up about 0.5.

**Pair policy.**  Parts 1 and 2 may be done in pairs; each partner submits the same files and names the other in the readme.  Part 3 is individual.

---

## Getting Started

### Environment and Setup

This assignment uses dictionaries, f-strings, and files as well as `re`; [Python for Language Work]({{ site.baseurl }}/Tutorials/PythonForLanguageWork) covers them.  You need Python 3.10 or newer (standard library only), a terminal, and an editor.  If the terminal is new, read the [dev environment page]({{ site.baseurl }}/Tutorials/DevEnvironment) and the [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev).

Confirm your Python version from the terminal (`python3 --version`; any 3.10 or newer is fine; use `python` if `python3` is not found):

> **Do this.** Make a project folder, move into it, and create the six files below: `writeups.md` (Part 1 and the reflection), `patterns.py` (Part 2), `transformer.py` (Part 3), `log_parser.py` and `config.json` (Part 3), and `readme.md`.  Every command on this page runs from inside this folder.  `touch` works in the macOS and Linux shells and in Git Bash on Windows; you can also save each new empty file from your editor into `cs374-regex/`.
>
> ```bash
> mkdir cs374-regex
> cd cs374-regex
> touch writeups.md patterns.py transformer.py log_parser.py config.json readme.md
> ```

### Suggested Pacing

Finish Parts 1 and 2 first; Part 3 builds on both.  Suggested sequence:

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

Seven functions carry the work.  The first three differ only in *where* the pattern must match; the next two differ in *how many* matches you get back and in what form.  There is no `re.matchall`: if you want every match, use `findall` or `finditer`; if you want the whole string to match, use `fullmatch`.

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

Both scripts go in `cs374-regex`.  Run each, read the output, then change something and run again: edit, run, read is the whole method here.

> **Do this.** Create `five_verbs.py` in `cs374-regex`, paste the code below, and run `python3 five_verbs.py` from that folder.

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

> **Now try this.** Replace `19426` with `194260`: the `[ZIP]` disappears, because `\b\d{5}\b` needs boundaries on both sides.  Put it back and confirm.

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

1.  Predict the redaction line's output.  What does `\b` contribute, and what over-matches without it?
2.  Design a one-line experiment distinguishing `re.match` from `re.search`; run it and state the rule.
3.  The date pattern accepts `2026-99-99`.  Is that a defect of regex, of this pattern, or of syntax doing semantics?  Where would the 99th month be caught?
4.  State the `findall` shape rule in one sentence you would trust on an exam.
5.  In two sentences, explain why a lexer needs `finditer`'s offsets and not only `findall`.

Complete the `TODO` in `findall_shapes.py` and include the file.

### Step 1.3: Tracing the backtrack by hand, then narrating it in code

When a pattern offers a choice, the engine takes the greedy choice first and remembers the decision point; if the rest fails, it backtracks to the most recent decision and tries the next alternative.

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

> **Do this.** Paste the harness into `patterns.py` and run it: one `PASS` line.  Then break the pattern on purpose (delete `-?`) and read the failure.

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

> **Do this.** For each of P1 through P10, add a block to `patterns.py` in the shape of P1: a comment with one sentence per non-trivial construct, the raw-string pattern named as shown, and a `check()` call with at least three positive and two negative cases.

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
> - P6 lists only two positive cases; add your own wherever the count falls short.
> - Hidden tests include leading zeros where the description forbids them; add those negatives yourself.
> - `check()` uses `fullmatch`, so Part 3 reuses P5 and P6 without anchors; decide deliberately.

---

## Part 3: Regex-Based Text Transformer and Log Parser

### Step 3.1: Groups and Group References

A *capture group* `(...)` remembers its text, and a *group reference* such as `\1` puts it back.  Work through [Capture Groups and Group References]({{ site.baseurl }}/Tutorials/PythonForLanguageWork#capture-groups-and-group-references) before Step 3.2; the [activity's Part III](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-regex.md#21) has more worked examples.

### Step 3.2: Text Transformer

In `transformer.py`, write a `transform(text: str) -> str` function that applies these three substitutions, in this order:

1.  Redact emails with `re.sub`, using P5 unanchored (addresses sit inside a sentence).
2.  Convert `MM/DD/YYYY` dates to ISO `YYYY-MM-DD`, capturing month, day, and year and reordering them with group references.
3.  Redact US phone numbers (P6) as `[PHONE]`.

> **Contract for the date step.** `US_DATE` matches `MM/DD/YYYY` with a valid month and day, as three capture groups in month/day/year order with `\b` at both ends; `DATE_ISO` reorders them into `YYYY-MM-DD`.  Work it alone with the self-test before wiring it in.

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

> **Do this.** Paste the skeleton into `transformer.py`, fill the `# TODO` patterns and `re.sub` calls (copy P5 and P6 without anchors), and run it on `SAMPLE`.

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

In `log_parser.py`, write `parse_log(log_path: str, config_path: str)` for the provided [server.log]({{ site.baseurl }}/files/starters/regex/server.log).  Each line looks like `2026-09-04 08:10:22 WARN disk usage 91% on /dev/sda1`.  It must:

1.  Use one `re.finditer` pattern with named groups for `date`, `time`, `level`, and `message`.
2.  Count INFO, WARN, and ERROR lines; `DEBUG` is well-formed but uncounted.
3.  Report the earliest and latest timestamps as `YYYY-MM-DD HH:MM:SS`.
4.  Extract every `\d+%` value in WARN lines and report the maximum.
5.  Write every ERROR line, plus any malformed line mentioning ERROR, prefixed with its line number, to `errors.txt`.

The named-group pattern must match `YYYY-MM-DD HH:MM:SS LEVEL message text here` exactly.  Store the log path and the `errors.txt` path in the JSON configuration, not in the code.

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

The final code is 75 points, the [written problems]({{ site.baseurl }}/Assignments/RegexProblems) are 25 points, and the first draft is 15 points on its own. The problems are six paper questions, due with the final.

---

## First Draft

The first draft is a complete attempt at Parts 1 through 3: the `re` verbs and traces, the harness with all ten patterns and their cases, and both the transformer and the log parser. Submit the same files you will submit at the final, in their draft state.  Its rules and rubric are the first-draft rubric on this page, scored 1 to 3 in each category.  Name the feedback that changed your work in the final writeup.

## Deliverables

Submit one repository or archive at each hand-in.  The draft holds the same files as the final, in their draft state.

- `writeups.md`, with your answers to the Part 1 prompts.
- `patterns.py`, the harness and all ten patterns with their test cases.
- `transformer.py`, `log_parser.py`, the JSON configuration, and `errors.txt`.
- `readme.md`, naming your partner if you paired, and listing anything unfinished.

Every pattern is a raw string, and every file runs as submitted.

---

## Reflection Prompts

Answer these in `writeups.md`, in a paragraph each.

- Which of the five `re` verbs did you reach for most, and which one did you misuse at least once before the output corrected you?
- Name the moment in Part 1 where the engine did more work than you expected.  What property of the pattern caused it, and how would you recognize that property in a pattern someone else wrote?

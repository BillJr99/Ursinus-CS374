---
layout: assignment
permalink: /Projects/TeamLanguage
title: "CS374: Principles of Programming Languages - Final Project: A Language of Your Own"

info:
  coursenum: CS374
  purpose: "To design, build, document, and present a programming language of your own, starting from a small working language I give you, and to show that a language can grow one stage at a time."
  tilt:
    task: "In rotating-role team sprints, choose your language's direction, grow the starter language into your own, add a distinctive feature (going deeper via the Extensions Menu if you choose), and ship a REPL, file-runner, samples, tests, and SEMANTICS.md, then present the language at Demo Day."
    criteria: "I assess your work on the proposal, the first draft, language design and documentation, implementation correctness and integration, testing, reproducibility, and the Demo Day presentation.  You submit the proposal and the first draft; the rest is earned with the final submission, due on the last class day, and the presentation at Demo Day.  See the course schedule for the dates, and the rubric below for the full breakdown."
  points: 90
  goals:
    - To design a programming language with a niche, a documented grammar, and exhaustive semantics
    - To choose and commit to a direction (a general-purpose or domain language of the team's design, a music/live-coding language, or an extension of the provided Interpreter) and defend that choice against the design scorecard
    - To implement the language end to end by extending a provided lexer, parser, AST, and evaluator
    - To implement at least one distinctive feature requiring real design and implementation work
    - To deliver a tested, reproducible implementation with a REPL, file-runner, and sample program suite
    - To present the language at a public Demo Day with a candid account of its limitations
    - To work in sustained team sprints with rotating roles and structured peer review
  first_draft:
    description: "A short first draft, scored 1 to 3 in each category. Submit it by its due date and use the feedback in your final draft."
    rubric:
      - description: "Plan"
        one: "No plan yet."
        two: "A plan with gaps: the direction, the starter, or the first sprint is unclear."
        three: "A clear plan: the direction, the starter, the first sprint's tasks, and how the team will check the distinctive feature."
      - description: "Working start"
        one: "The repository does not run from a fresh clone."
        two: "The repository runs the starter, but the core of the team's language is not yet visible on a sample program."
        three: "A fresh clone runs the core of the language on one sample program."
      - description: "Questions for feedback"
        one: "No questions or notes."
        two: "A question or a blocker is described, but not what the team tried."
        three: "Specific questions about what is hard, with what the team already tried."
      - description: "Submitted on time"
        one: "Submitted two or more days late, or not at all."
        two: "Submitted up to one day late."
        three: "Submitted on or before the due date and time."
      - description: "Documentation"
        one: "No README or SEMANTICS.md, and no list of what is missing."
        two: "The README or SEMANTICS.md is started, but one is thin or the list of what is missing is absent."
        three: "The README and SEMANTICS.md are started, and a list of what is missing is included."
      - description: "Files and organization"
        one: "Files are missing or scattered, or build output, IDE files, or old copies are mixed in."
        two: "Most files are present and in order, with one missing item or a few stray items."
        three: "Every file the draft needs is present, in a clear folder layout, with nothing extraneous."
      - description: "Naming"
        one: "Names are default, vague, or misleading, or the names the assignment specifies are not used."
        two: "Some names are descriptive; several are vague or inconsistent."
        three: "The team uses the names the assignment specifies; every other name follows one reasonable convention, applied consistently."
  rubric:
    - weight: 26.5
      description: Proposal
      preemerging: The proposal is missing or gives neither a team roster nor a plan
      beginning: The proposal names the team and an idea, but leaves out the direction, the distinctive feature, or the team's plan for sharing and checking the work
      progressing: The proposal names the team, states the niche and direction, and gives a workable plan, but leaves a responsibility or a check for success unclear
      proficient: The proposal names all three teammates, explains the niche and why the chosen direction fits, and gives a realistic plan for building and testing one distinctive feature, including who will start each major task and how the team will tell whether the feature works
    - weight: 13.5
      description: Language Design and Documentation
      preemerging: The language has no documented grammar or semantics, or the design is the starter language unchanged
      beginning: A grammar exists but diverges from the implementation, and semantics documentation is generic or incomplete
      progressing: The grammar and SEMANTICS.md are complete and largely match the implementation, with a stated niche and scorecard, and minor gaps
      proficient: The niche, scorecard, EBNF grammar, node inventory, and exhaustive SEMANTICS.md are complete, current, and verified against the implementation, with a decision log recording contested choices and their rationales
    - weight: 13
      description: Implementation Correctness and Integration
      preemerging: The implementation fails to run the sample programs
      beginning: The implementation runs but fails on several sample or test programs due to one or more minor issues
      progressing: The implementation passes its test suite and sample programs, with a fragile area such as error recovery or a semantics corner that diverges from the documentation
      proficient: The pipeline passes a substantive test suite and all sample programs, the distinctive feature works end to end, error messages identify their stage and position, and behavior matches SEMANTICS.md throughout
    - weight: 13
      description: Evaluation and Testing
      preemerging: No systematic testing exists
      beginning: A minimal test suite exists without coverage of the distinctive feature or error cases
      progressing: The test suite covers the core language, the distinctive feature, and error cases, with results tracked across sprints
      proficient: The test suite covers the core language, the distinctive feature, error cases, and programs that check the implementation against SEMANTICS.md, results are tracked across sprints with the failing-test-as-specification discipline visible in the history, and at least three fixed bugs are documented with their regression tests
    - weight: 9.5
      description: Documentation and Reproducibility
      preemerging: The repository cannot be run by a stranger
      beginning: Setup works but documentation is thin or stale
      progressing: A stranger can run the REPL and samples from the readme, with minor gaps, and the ShipIt self-check was attempted with gaps remaining (e.g., a private repo, a missing license, or no portfolio link)
      proficient: A fresh clone runs the REPL, file-runner, and all samples in under three minutes following the readme, the language reference document teaches the language to a newcomer with examples, dependencies and versions are pinned, and setup was tested by the teammate who did not write it; and the repository passes the ShipIt self-check; public, with a license, a recruiter-legible readme (what, install, first program in thirty seconds) crediting each member's contribution, and either packaged for installation (pip, npm, or Docker) or linked with a project story from each member's portfolio or GitHub profile
    - weight: 9.5
      description: "Demo Day Presentation. If you present virtually, your overall project grade cannot exceed a B. If you do not present, it cannot exceed a C."
      preemerging: The presentation is missing or no demonstration occurs
      beginning: The presentation shows the happy path only, with uneven team participation
      progressing: The presentation includes a live demonstration and acknowledges limitations, with most teammates participating
      proficient: The presentation includes a live REPL demonstration, a sample program that shows off the niche, the distinctive feature explained by its non-author, a rehearsed disclosure of one known limitation, and every teammate presenting
    - weight: 10
      description: "Use of First-Draft Feedback"
      preemerging: "No sign that the first-draft feedback was read, and the revision does not mention it."
      beginning: "The feedback is mentioned, but the revision changes little."
      progressing: "The revision changes things in response to the feedback, and a short note says what changed and why."
      proficient: "The revision responds to the feedback throughout, and a short reflection says what changed, what did not, and why."
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "The Project Language Guide, including the Grammar v0 starter and the feature menu"
      rlink: "../Tutorials/ProjectLanguageGuide"
    - rtitle: "Music and Live-Coding Track Guide (for Direction B: deliverable equivalence table and the text-events-only route)"
      rlink: "../Tutorials/MusicLiveCodingPath"
    - rtitle: "Make-a-Lisp (mal): incremental scaffold with a built-in test harness (Direction A option)"
      rlink: "https://github.com/kanaka/mal"
    - rtitle: "A Syntax Highlighter for Your Language with tree-sitter (Extensions Menu)"
      rlink: "../Tutorials/SyntaxHighlighter"
    - rtitle: "ShipIt Guide: Repo Hygiene, README, Packaging, and Your Portfolio (required self-check before Demo Day)"
      rlink: "../Tutorials/ShipIt"
    - rtitle: "Demo Day Guide: External Guests"
      rlink: "../Tutorials/DemoDayGuide"

tags:
  - final-project
  - languages
  - team
  - dsl
  - music

---

# What Your Team Builds

Your team designs, builds, documents, and presents a programming language of your own: a niche, a grammar, documented semantics, and a working implementation.  Start from the [small working language]({{ site.baseurl }}/files/starters/teamlanguage/README.md) (lexer, parser, AST, evaluator) or another route below, and grow it into a language of your own.  Teams of three work in sprints with rotating roles and finish at a public Demo Day.

---

## Milestone Timeline

The final submission is worth **90 points**, earned at the proposal (28 points) and the Demo Day Presentations deliverable (62 points), which you submit on the last class day and present at Demo Day.  The first draft is a separate 21-point deliverable, scored 1 to 3 in each category.  Your peer review and release work goes in with the final submission.  The course schedule is the source of truth for every date below.

| Milestone (see the course schedule for dates) | What is due | Points |
|---|---|---|
| Project hand-out | Nothing is submitted. Form a team of three and discuss possible niches. | - |
| **Proposal** | **One plan per team: name your partners, describe what you will build, and say how you will divide and check the work. No prototype.** | **28** |
| **First Draft** | **A fresh clone of the team repository that runs the core of the language on one sample program, with the README and SEMANTICS.md started and a list of what is missing.** | **21** |
| **Demo Day Presentations: submitted on the last class day, then presented at Demo Day (final exam period)** | **The final submission, due on the last class day, including your peer review cards and triage and the ShipIt Release Checklist, and the presentation at Demo Day** | **62** |

Demo Day runs in the final exam period; the final submission is due earlier, on the last class day.  There is no written final exam, and no work is accepted after Demo Day.

---

## Required Scope

Your language must include all of the following:

- Variables with documented scoping.
- Arithmetic with full precedence and associativity.
- Booleans, comparisons, and short-circuit logic.
- Selection and iteration.
- Strings or another non-numeric type.
- At least one **distinctive feature** that requires substantial design and implementation work: functions with closures, a desugared construct, pattern slices, or a domain-specific statement that serves your niche.

It ships with a REPL, a file-runner, at least five samples (one showing the niche), a test suite, a language reference, and `SEMANTICS.md`.  Direction B teams satisfy this scope through the equivalences in Choose Your Direction below.

---

## How Your Team Works

Teams are three members each, formed from your standing POGIL groups.  Four roles rotate at every sprint boundary; the charter defines them.  If the team stalls, use the charter's late-work, silence, and tie lines, and talk to me early.

**Where you start.**  Most teams start from the [small working language]({{ site.baseurl }}/files/starters/teamlanguage/README.md); Direction C uses [the Interpreter]({{ site.baseurl }}/Projects/TeamLanguageDirectionC), and Direction A can use Make-a-Lisp.  Credit your starting code in the README.  I grade the language you build on top.

---

## Before You Start

For Sprint 1, you need:

- A starting codebase (small working language, Make-a-Lisp, or the Interpreter).
- Python 3.10 or newer; the small working language needs only the standard library.
- A shared git repository, private until release hardening and public by Demo Day.
- A working terminal; if the shell is new, read the [dev environment]({{ site.baseurl }}/Tutorials/DevEnvironment) and [shell primer]({{ site.baseurl }}/Tutorials/ShellForLanguageDev) first.
- The [Project Language Guide]({{ site.baseurl }}/Tutorials/ProjectLanguageGuide).

When you start building in Sprint 1, confirm your Python version if you are using the small working language:

```bash
python3 --version
```

```text
Python 3.11.2
```

Any version 3.10 or newer is fine.  If the command is not found, follow the dev environment page before continuing.

> **Time budget.**  About six weeks, 3 hours per person per week.  There are no in-class studios: book one team meeting early in the design phase, and budget about 4 hours in Sprint 3 for the ShipIt checks.

---

## Choose Your Direction

Every team declares one direction in its proposal.  Milestones, proposal, Demo Day, deliverables, and rubric are the same on all three.

| Direction | What you build | Pick this if |
|---|---|---|
| [**A: General-purpose or domain language**]({{ site.baseurl }}/Projects/TeamLanguageDirectionA) | A language with a niche of your choosing, the required scope end to end, and a distinctive feature that serves the niche | Your team has an idea for a problem a small language would make easier to state |
| [**B: Music / live-coding language**]({{ site.baseurl }}/Projects/TeamLanguageDirectionB) | A small live-coding language whose programs denote timed event structures over cycle time, in the tradition of the mini-notation you studied | Your team wants the capstone to make rhythm, or at least timed events; audio is never required |
| [**C: Extend the Interpreter**]({{ site.baseurl }}/Projects/TeamLanguageDirectionC) | A language your team develops by extending the provided small Scheme in Flex, Bison, and C | Your team wants to make the Interpreter its final project and extend its syntax and evaluator for a chosen niche |

The milestones, the proposal, Demo Day, the deliverables discipline, and the rubric are the same on all three directions.

---

## Extensions Menu

The distinctive feature is required.  The [Extensions Menu]({{ site.baseurl }}/Tutorials/LanguageExtensions) lists ways to go deeper: type inference, transpilation, a bytecode VM, pattern matching, garbage collection, concurrency, macros, FFI, libraries, scripting targets, editor support, continuations, a lambda-calculus core, logic programming, and an upstream contribution.

---

## Milestone 1: Project Hand-Out (the design phase opens)

The hand-out opens a design phase that runs outside class.  There is no class session for it; the work happens in a team meeting you schedule.  Leave with a team, a meeting, and a shortlist.

> **Do this.**
> 1. Form a team of three from your standing POGIL groups.
> 2. Put a team meeting on the calendar, early in the design phase.  Pick one external communication channel (Discord, text, or email) and use it from now on.
> 3. At the meeting, discuss who would use your language and what they would use it for. Read Choose Your Direction above and decide which direction best fits your idea.

> **Why this matters.**  Argue about the niche now, in person, while nothing is graded yet.

### The Niche and the Design Scorecard

Pick a *niche* (the users and programs your language serves: dice-game scripting, turtle-style drawing, survey logic, recipe scaling, music patterns, or grading rules) and let it drive every decision; it supplies your samples, your Demo Day story, and the tiebreaker for design arguments.  The **design scorecard** rates the language on four criteria; for each, write what you prioritize and what you give up:

- **Readability:** can a reader who did not write the code follow it quickly?
- **Writability:** can an author produce correct code quickly?
- **Reliability:** does the language stop wrong behavior without anyone noticing?
- **Implementation cost:** how much will it take to build?  Your scarcest resource.

Save the scorecard and the guide's Grammar v0 builder for Sprint 1.

---

## Milestone 2: The Proposal (28 points)

Submit one short plan per team in Canvas. **No prototype, code, repository, grammar, AST inventory, semantics document, or test results are needed.**

1. **Partners:** all three teammates.
2. **Idea:** the people or problem served; Direction A, B, or C and why it fits; one distinctive feature in plain language; your starter if known.
3. **Plan:** what you build first, who starts each major task, and how you will check the distinctive feature works.

Example: a recipe language plans a `scale` feature that doubles quantities without changing units; the proposal names who starts the parser, evaluator, and tests, and gives one example to run later (`2 cups` scaled by two is `4 cups`).

See [Demo Day and Final Submission](#milestone-5-demo-day-and-final-submission-62-points) for what you build and turn in after the proposal.

### Team Charter (hand in with the proposal)

One page. Fill in every blank; a reader must be able to say yes or no to each line.

Team members (typed names): ____________________

Roles, rotated each sprint so everyone holds each one: **Coordinator** (sprint plan and scope), **Builder** (implementation), **Evaluator** (tests and sample programs), **Scribe** (documentation and decision log).

| Line | Fill in |
|---|---|
| Two weekly slots | ____________________ (day and time, 30 minutes, outside class) |
| Reply time | within ______ hours on weekdays, ______ on weekends |
| Handing over work | ____________________ |
| Done means | ____________________ |
| If someone is late | they tell the team at least 24 hours before and name the new date |
| If someone goes silent | ____________________ (steps with days) |
| A tie is broken by | ____________________ |

Signed: ____________________  Date: ____________________

### The First Draft (21 points)

The first draft is due about two weeks before the final submission (see the schedule).  It is scored 1 to 3 in each category on the shared [first draft page]({{ site.baseurl }}/Assignments/Draft), not on polish.  Hand in the repository link; from a fresh clone it must run the core on one sample program, start the README and `SEMANTICS.md`, and list what is missing.  You get written feedback; the final report says in half a page what changed because of it.

---

## Milestone 3: Sprint 1: Get It Running and Grow the Core

Set up the repository and draft the design scorecard, EBNF grammar (mark changes from the starter), AST node inventory, and `SEMANTICS.md` (one section per rule with an example and its output).  Scope the distinctive feature's syntax, behavior, and affected stages.  For Direction B, draft the timed-event equations first.  Name the biggest risk and the smallest experiment that checks it.

### Build and Test the Core

> **Do this.**
> 1. Copy the starter into your repository and run its test before changing anything.  One layout that works is shown below.
> 2. Add the required scope one feature at a time, in build-plan order.  For each, write a failing test, then touch lexer, parser, AST, evaluator.
> 3. Keep the REPL and the file-runner working from the top of the repository, with the commands below.
> 4. Write the first failing test for the distinctive feature; it is your specification for the next sprint.
> 5. Re-read the charter as a team; file one revision if it no longer describes the team.

One repository layout that works:

```text
yourlang/
  README.md
  LICENSE
  SEMANTICS.md
  docs/reference.md      # the language reference
  src/                   # lexer, parser, ast, environment, evaluator
  repl.py                # REPL and file-runner
  samples/               # at least five programs with expected outputs
  tests/
  config/                # every configuration file, in JSON
```

Running your own pipeline from the top of the repository:

```bash
python3 repl.py                        # opens the REPL
python3 repl.py samples/hello.lang     # runs one program
python3 -m pytest tests/               # runs the test suite
```

> **You should see.** The REPL prompt and an echoed value; the file-runner's output; the test suite passing except the distinctive-feature test, failing on purpose.

> **If it fails.**
> - An import error after moving files usually means the starter's flat imports (`from lexer import ...`) no longer match the layout.  Fix the imports, or keep the starter's files together in one folder.
> - A program that lexes and parses but crashes in the evaluator is a stage-boundary bug.  Write it down; it is a bug story for Demo Day.

**Checklist (nothing is uploaded):**

- [ ] The pipeline running in your repository, with at least one feature added beyond the starter (Direction B: the front end parsing every specification example and printing ASTs with location-prefixed errors).
- [ ] The README line naming what you started from.
- [ ] A failing test for the distinctive feature, committed.
- [ ] The charter re-read, with a revision filed if it no longer describes the team.
- [ ] Roles rotated for Sprint 2, recorded in the decision log.

---

## Milestone 4: Release and Review

Sprints 2 and 3 happen outside class, in your team's own meetings.  Their work goes in with your final submission, due on the last class day: your peer review cards and their triage, and the ShipIt Release Checklist.

### Sprint 2: Peer Review

Sprint 2 implements the grammar differences and the distinctive feature's skeleton (Direction B: the evaluator emitting timed events, by structural recursion, one case per semantic equation, each commented with the equation it implements).  Trading a review with another team is required: it gives a stranger's view of your README and demo.

> **Do this.**
> 1. Implement every grammar difference you marked in grammar v0, and update `SEMANTICS.md` as you go so the documents stay current.
> 2. Build the distinctive feature's skeleton so the failing test from Sprint 1 either passes or fails for a more interesting reason.
> 3. Pair with another team, and trade repositories.  Show one known failure in your README, because a demo that hides its failures gets no useful cards.
> 4. Run the other team's language from its README, and leave one card with three fields.  **Strength:** one specific thing that works, precisely named.  **Question:** one real question it raised, ideally about a seam or a semantics decision.  **Risk:** the one thing most likely to fail on Demo Day, stated kindly and concretely.
> 5. Triage every card you received into one of three buckets: fix before Demo Day, disclose at Demo Day, or future work.  The Scribe records the triage in the decision log.
> 6. Rotate roles for Sprint 3.

> **Checkpoint.**  Your disclose bucket becomes, verbatim, the limitations section of your report and the candid minute of your presentation.

### Sprint 3: Release Hardening and the ShipIt Checklist

Sprint 3 completes the feature, hardens errors, and finishes the sample suite.  Release hardening starts right after you triage your peer review.  Budget about 4 hours for the ShipIt checks (cold clone-to-run, packaging, README); they are scored in the Documentation and Reproducibility dimension.

> **Do this.**
> 1. Finish the distinctive feature so it works end to end, and make every error message identify its stage and position.
> 2. Finish the sample suite: at least five programs, one that shows off the niche, each with its expected output.
> 3. Finish the test suite: the core language, the distinctive feature, error cases, and programs that check the implementation against `SEMANTICS.md`.  Direction B: every semantic equation has at least one test against a hand-computed event list, the algebraic law is verified on at least three instances, and stochastic constructs reproduce under a fixed seed.
> 4. Document at least three fixed bugs with their regression tests.
> 5. Run the [ShipIt self-check]({{ site.baseurl }}/Tutorials/ShipIt) as a team: the secrets audit, the public flip with a license, pinned dependencies, the recruiter-legible README, the packaging path verified cold by the teammate who did not build it, and each member's portfolio entry.
> 6. Teams present at Demo Day in order of team name.
> 7. Rehearse the 9-minute demo with a timer, and prepare a fallback (a recording or transcript of the REPL session).

> **Watch out.**  Flip the repository public only after the secrets audit.  Public means the full history is public.

**Deliverables checklist (part of the final submission, due on the last class day):**

- [ ] Grammar differences implemented and reflected in `SEMANTICS.md`.
- [ ] The distinctive feature's skeleton running end to end on at least one program (Direction B: the evaluator emitting a timed event list).
- [ ] A peer review traded with another team, with one known failure shown.
- [ ] A Strength, Question, and Risk card left for the other team.
- [ ] Every card you received triaged into fix, disclose, or future work, recorded in the decision log.
- [ ] Roles rotated for Sprint 3.
- [ ] The distinctive feature complete, with stage-and-position error messages throughout.
- [ ] At least five sample programs with expected outputs, one showing off the niche.
- [ ] The test suite covering the core language, the distinctive feature, error cases, and programs that check `SEMANTICS.md`, with results tracked across sprints.
- [ ] At least three fixed bugs documented with regression tests.
- [ ] The ShipIt self-check run: public repository, license, secrets audit, pinned dependencies, README, packaging verified cold, portfolio entries.
- [ ] Presentation order set by team name, and the demo rehearsed with a fallback ready.

---

## Milestone 5: Demo Day and Final Submission (62 points)

All teams present during the final exam period; the final submission is due before that, on the last class day.  No work is accepted after Demo Day.  Guests may attend; your grade never depends on who attends.  Prepare with the [Demo Day Guide]({{ site.baseurl }}/Tutorials/DemoDayGuide).

### The Presentation (9 minutes)

Each team has a hard cap of **9 minutes**, plus a 1-minute transition to the next team.  Within your 9 minutes:

1. **The pitch:** niche, scorecard, and one design decision defended (60 seconds each).
2. **The live demonstration:** the REPL, a niche sample, and the distinctive feature shown by the teammate who did not implement it.  Direction B closes with a live edit-and-rerun over the event output.
3. **The candid minute:** one known limitation and its triage rationale.
4. **The numbers:** the test table and one bug story with its regression test.

Every teammate speaks, and you answer audience questions live.

> **Do this.**
> 1. Assign each of the four segments to a speaker so that every teammate speaks, and make sure the distinctive feature's presenter is not its author.
> 2. Time a full run-through.  Cut material rather than rushing it.
> 3. Bring a machine with the demo rehearsed and the fallback ready.
> 4. Prepare to answer the audience's questions live at the end of your demo.

The rubric rewards a finished minimal language over an ambitious unfinished one.  The proficient feature list is the target, and extensions go beyond it.

### The Final Submission

Submit these four deliverables on the last class day, before you present:

1. **The repository:** the implementation, REPL and file-runner, test suite, sample programs with expected outputs, all configuration in JSON, located exception handling throughout, and a readme tested by the teammate who did not write it.  Ensure reproducibility by fixing random seeds where applicable and listing software version information.  The repository is public and recruiter-legible: run the [ShipIt self-check]({{ site.baseurl }}/Tutorials/ShipIt) before Demo Day; it is scored within the Documentation and Reproducibility dimension.  (Direction B: the timed-event test fixtures and, if you used bison, the automaton report ride along here.)
2. **The language reference** (approximately four pages): teach your language to a newcomer with examples for every construct, the full EBNF grammar with changes from the starter identified, the AST node inventory, the distinctive feature's guide, and a section per adopted extension.
3. **`SEMANTICS.md`,** final and verified against the implementation by your semantics programs. Direction B: include one denotational equation per construct, at least one algebraic law, and the embedded-versus-external design rationale with at least two alternatives you rejected.
4. **The report** (approximately four pages): the design story with the decision log's three most contested calls, the build experience (which features came easily, which did not, and why), the evaluation summary, limitations (your disclose bucket, verbatim), responses to the Strength, Question, and Risk cards from your peer review, what the team changed because of the first-draft feedback, and individual contribution statements covering the rotation.  (Direction B: include the performance postmortem, which is what performing revealed that the test suite could not, and, if you rendered audio, the translation-layer section.)

**Deliverables checklist:**

- [ ] The presentation delivered within 9 minutes, with every teammate speaking and the distinctive feature explained by its non-author.
- [ ] The public repository: implementation, REPL, file-runner, tests, samples with expected outputs, JSON configuration, located exception handling, pinned versions and fixed seeds, and a readme tested by the teammate who did not write it (Direction B: timed-event fixtures and any bison automaton report).
- [ ] The language reference (about four pages).
- [ ] `SEMANTICS.md`, final and verified by your semantics programs (Direction B: revised equations with a change log).
- [ ] The report (about four pages), including responses to your peer review cards and each member's contribution statement.
- [ ] Each member's answers to the Reflection Prompts, inside their contribution statement.
- [ ] Each member's drafted LinkedIn-style post from the ShipIt guide (submitting the draft is required; publishing it is optional).

---

## Reflection Prompts

Answer individually in your contribution statement:

- Which stage of the pipeline was easiest to extend, and what property made it easy?
- Which design decision would you reverse if you had one more sprint, and what would it cost now versus what it would have cost at the proposal?

---

## Companion Guides

- [Music and Live-Coding Path]({{ site.baseurl }}/Tutorials/MusicLiveCodingPath): Direction B.
- [ShipIt Checklist]({{ site.baseurl }}/Tutorials/ShipIt) and [Demo Day Guide]({{ site.baseurl }}/Tutorials/DemoDayGuide).
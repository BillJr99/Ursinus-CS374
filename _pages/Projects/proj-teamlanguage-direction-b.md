---
layout: assignment
permalink: /Projects/TeamLanguageDirectionB
title: "CS374: Principles of Programming Languages - Final Project Direction B: A Music / Live-Coding Language"

info:
  coursenum: CS374
  points: 100
  purpose: "To design a small live-coding language whose programs denote timed event structures over cycle time, and to carry it through the same milestones as every other direction."
  goals:
    - To design the music or live-coding niche and its timed-event feature
    - To map the required scope onto the classic language counterparts
    - To carry the project milestones, the proposal, the first draft, and Demo Day
  readings:
    - rtitle: "The Project Language Guide, including the Grammar v0 starter and the feature menu"
      rlink: "../Tutorials/ProjectLanguageGuide"
    - rtitle: "ShipIt Guide: Repo Hygiene, README, Packaging, and Your Portfolio"
      rlink: "../Tutorials/ShipIt"
    - rtitle: "Music and Live-Coding Track Guide: deliverable equivalence table and the text-events-only route"
      rlink: "../Tutorials/MusicLiveCodingPath"

tags:
  - final-project
  - languages
  - team
---

This page is **Direction B** of the [Team Language Project]({{ site.baseurl }}/Projects/TeamLanguage): a music or live-coding language. The milestone timeline, the required scope, how your team works, the proposal and its charter, the sprints, the rubric, Demo Day, and the extensions menu all live on the main page.

---

### Direction B: A Music / Live-Coding Language

Design a small live-coding language of your own: a language whose programs denote timed event structures over cycle time, in the tradition of the mini-notation you studied.  Past directions that have worked well include a drum-machine language of named, layered tracks with mutation operators; a melodic language with scales, degrees, and transposition as first-class constructs; a language of rhythmic transformations (rotate, invert, thin) applied to seed patterns; and a language for spatial or lighting cues synchronized to cycles, which shows that cycle semantics generalizes beyond audio.

Direction B maps onto the same milestones:

- **Proposal:** name the music or live-coding niche and describe the timed-event feature you plan to build. The formal equations, algebraic law, and design rationale belong to the build and final submission.
- **Sprint 1:** the lexical and syntactic front end, built either from the starter language or with flex/bison (the [mini-notation starter]({{ site.baseurl }}/files/examples/mininote/README.md) is a good seed).  If you use bison, keep the grammar conflict-free and include the `-v` automaton report in your repository.  The front end parses every specification example and prints ASTs with location-prefixed errors.
- **Sprint 2:** the evaluator, by structural recursion over the AST, one case per semantic equation, each case commented with the equation it implements, emitting a timed event list.
- **Sprint 3:** hardening, the specification-driven test suite, and performance rehearsal.  In the test suite, every semantic equation has at least one test against a hand-computed event list, the algebraic law is verified empirically on at least three instances, and stochastic constructs are reproducible under a fixed seed.
- **Demo Day:** your live demonstration closes with a short performance: live-editing and re-running a program while the class follows the event output as it changes.  **Emitting events as text is sufficient; audio hardware is never required.**  Ambitious teams may also render sound by translating event lists into Strudel or MIDI.  That translation layer (mapping your semantics onto someone else's) is itself worth a section of your report.

The required scope maps naturally.  Patterns and tracks are your non-numeric type, cycle arithmetic and transformation operators are your arithmetic and precedence story, conditional and repeated structures are your selection and iteration, and the cycle semantics itself is a distinctive feature by construction.  The Music and Live-Coding guide at [Tutorials/MusicLiveCodingPath]({{ site.baseurl }}/Tutorials/MusicLiveCodingPath) provides the full equivalence table mapping each deliverable to its classic counterpart, plus the text-events-only route through the whole track.

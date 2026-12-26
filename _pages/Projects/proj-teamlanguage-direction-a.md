---
layout: assignment
permalink: /Projects/TeamLanguageDirectionA
title: "CS374: Principles of Programming Languages - Final Project Direction A: A General-Purpose or Domain Language"

info:
  coursenum: CS374
  points: 100
  purpose: "To design a language with a niche of your choosing, grow the starter into the required scope end to end, and add a distinctive feature that serves the niche."
  goals:
    - To design the language and its niche, and defend the design against the scorecard
    - To grow the starter into the required scope, and add one distinctive feature
    - To carry the project milestones, the proposal, the first draft, and Demo Day
  readings:
    - rtitle: "The Project Language Guide, including the Grammar v0 starter and the feature menu"
      rlink: "../Tutorials/ProjectLanguageGuide"
    - rtitle: "ShipIt Guide: Repo Hygiene, README, Packaging, and Your Portfolio"
      rlink: "../Tutorials/ShipIt"
    - rtitle: "Make-a-Lisp (mal): incremental scaffold with a built-in test harness (optional)"
      rlink: "https://github.com/kanaka/mal"

tags:
  - final-project
  - languages
  - team
---

This page is **Direction A** of the [Team Language Project]({{ site.baseurl }}/Projects/TeamLanguage): a general-purpose or domain language of your design. It is the default framing. The milestone timeline, the required scope, how your team works, the proposal and its charter, the sprints, the rubric, Demo Day, and the extensions menu all live on the main page.

---

### Direction A: A General-Purpose or Domain Language of Your Design

This is the default framing above.  Design a language with a niche of your choosing (a recipe domain-specific language (DSL), a query language over in-memory lists, a turtle-graphics language, a logic language, a constraint language, or a compelling original idea), grow the starter into the required scope end to end, and add a distinctive feature that serves the niche.  Everything in the milestone sections below applies as written.

> **Code path.**  Scaffold option: Make-a-Lisp (mal).  If your team's niche is a Lisp-shaped or expression-oriented language, you may build on the [Make-a-Lisp (mal)](https://github.com/kanaka/mal) process as your scaffold instead of starting the front end from scratch.  mal is an eleven-step incremental path to a working Lisp.  What makes it useful here is its shared test harness (`runtest.py` against per-step `.mal` test files), which becomes a free, rigorous regression suite for your language as you build.  You still own the design.  You must give the language a niche of its own and a distinctive feature of your own (mal out of the box is a generic Lisp, which is not by itself a distinctive feature), document your semantics, and integrate your team's components.  mal's staged tests and reference structure can carry the routine reader/eval/print plumbing, so your sprint time goes to the parts that make your language *yours*.  If you adopt mal, cite it and list the steps you used in your final README.

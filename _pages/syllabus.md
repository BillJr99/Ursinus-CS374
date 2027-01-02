---
layout: syllabus
tags: [syllabus]
permalink: /
redirect_from:
  - /Tutorials/DeliverableCalendar
title: "CS374: Principles of Programming Languages"

info:
  course_number: CS374
  course_sections:
  - section: "A"
  course_title: "Principles of Programming Languages"
  credit_hours: "4 Semester Hours"
  # The one per-term value in this file.  Every relative rlink/dlink below is
  # resolved against it by code/course/syllabus2ical.py and ursinus_canvas.py,
  # so updating this line (and baseurl in _config.yml) re-points the whole schedule.
  course_homepage: "https://www.billmongan.com/Ursinus-CS374/"
  teamshelproom: "https://teams.microsoft.com/l/team/19%3AraoRrj75t_Hao34_QVtu1F2Cg6czbvuGhzWdQz7VbRc1%40thread.tacv2/conversations?groupId=6abc67f1-e0c8-4245-9795-e27108d7af8f&tenantId=921f1c03-8689-4e60-a722-f5ea581e00fe"
  class_notebook: https://ursinuscollege365-my.sharepoint.com/personal/wmongan_ursinus_edu/Documents/Class%20Notebooks/CS374%20Fall%202026
  ical: files/CS374.ics
  course_prerequisites: "CS174 with a grade of C- or higher."
  course_start_date: "2026/08/24"
  course_end_date: "2026/12/08"
  course_description: "Syntax, processors, representations and styles of programming languages.  Study and comparison of several modern programming languages.  Prerequisite: A grade of C- or higher in CS-174.  Offered in the fall of even years.  Three hours per week.  Four semester hours."
  questions: |
    This semester, we build toward a single shared accomplishment: by December, your team will have designed and implemented a programming language of your own. Along the way, we will collectively consider questions like:
    <ul>
    <li>What makes a programming language a language, and how do grammars give precise meaning to syntax?</li>
    <li>How does source text become running behavior, from characters to tokens to trees to values?</li>
    <li>Why do languages differ in their treatment of names, scope, types, and state, and what do those differences cost or buy us?</li>
    <li>What can the lambda calculus, a language with almost nothing in it, teach us about languages that have everything?</li>
    <li>How do the languages we use shape the programs we can imagine writing, and who gets included or excluded by those design choices?</li>
    </ul>
  welcome_message: "Welcome to CS374!"
  class_meets_days:
    isM: false
    isT: true
    isW: false
    isR: true
    isF: false
    isS: false
    isU: false
  class_meets_locations:
  - section:
    - day: "T"
      starttime: "10:00 AM"
      endtime: "11:15 AM"
      place: "Pfahler 012"
    - day: "R"
      starttime: "10:00 AM"
      endtime: "11:15 AM"
      place: "Pfahler 012"
  # No midterm/final in this course.  "TBD" dates are the sentinel that suppresses
  # rendering and .ics events for these blocks, so do not delete them.
  midtermexam:
    - mdate: "TBD"
      mstarttime: "N/A"
      mendtime: "N/A"
      mroom: "N/A"       
  finalexam:
    - fdate: "2026/12/14"
      fstarttime: "8:00 AM"
      fendtime: "11:00 AM"
      froom: "Pfahler 012"
  late_penalty_per_period: 10
  late_penalty_period: "day"
  deliverable_lock_days: 10
  banner: |
    <div style="width: 100%; display: table; border-collapse:separate; border-spacing:5px;">
    <div style="width: 100%; display: table-row;">
        <div style="display: table-cell; padding:5px; width:33%;">
            <a title="SBCL team, urxvt team, Public domain, via Wikimedia Commons" href="https://commons.wikimedia.org/wiki/File:SBCL_screenshot.png"><img width="100%" style="display:block;" alt="SBCL screenshot" src="https://commons.wikimedia.org/w/index.php?title=Special:Redirect/file/SBCL_screenshot.png"></a>
        </div>
        <div style="display: table-cell; padding:5px; width:33%;">
            <a title="Dcoetzee, CC0, via Wikimedia Commons" href="https://commons.wikimedia.org/wiki/File:Abstract_syntax_tree_for_Euclidean_algorithm.svg"><img width="100%" style="display:block;" alt="Abstract syntax tree for Euclidean algorithm" src="https://commons.wikimedia.org/w/index.php?title=Special:Redirect/file/Abstract_syntax_tree_for_Euclidean_algorithm.svg"></a>        
        </div>
        <div style="display: table-cell; padding:5px; width:33%;">
            <a title="DevinCook at English Wikipedia, Public domain, via Wikimedia Commons" href="https://commons.wikimedia.org/wiki/File:Parser_Flow%D5%B8.gif"><img width="50%" style="display:block;" alt="Parser Flow" src="https://commons.wikimedia.org/w/index.php?title=Special:Redirect/file/Parser_Flow%D5%B8.gif"></a>
        </div>
    </div>
    </div>
    
university:
  semester: "Fall"
  academicyear: "2026-27"
  fall:
  - kname: "Add Deadline"
    kdate: "2026/09/02"
    kdisplay: true
  - kname: "Mid Semester Grades Posted"
    kdate: "2026/10/09"
    kdisplay: false
  - kname: "Drop with a W Deadline"
    kdate: "2026/11/17"
    kdisplay: true
  - kname: "Reading Day"
    kdate: "2026/12/09"
    kdisplay: true
  - kname: "Finals Week Begins"
    kdate: "2026/12/10"
    kdisplay: false
  - kname: "Finals Week Ends"
    kdate: "2026/12/16"
    kdisplay: false
  spring: []
  fallholidays:
  - date: "2026/09/07"
  - date: "2026/10/12"
  - date: "2026/10/13"
  - date: "2026/11/25"
  - date: "2026/11/26"
  - date: "2026/11/27"
  springholidays: []

instructors:
- name: William Mongan
  title: Professor
  email: wmongan@ursinus.edu
  phone: "610-409-3268"
  office: "Pfahler Hall 101L"
  webpage_url: "http://www.billmongan.com"
  picture: https://www.billmongan.com/images/profile.png
  officehourssignup: "https://cal.com/billmongan/10min"
  officehours:
  - day: "T"
    starttime: "3:00 PM"
    endtime: "5:30 PM"
    location: "Pfahler Hall 101L"
  - day: "W"
    starttime: "3:00 PM"
    endtime: "5:30 PM"
    location: "Pfahler Hall 101L"
  - day: "R"
    starttime: "11:20 AM"
    endtime: "11:50 AM"
    location: "Pfahler Hall 101L"
  - day: "R"
    starttime: "3:00 PM"
    endtime: "3:30 PM"
    location: "Pfahler Hall 101L"
textbooks:
- title: "Foundations of Computing: An Accessible Introduction to Formal Languages"
  authors: "Chuck Allison"
  link: "https://www.amazon.com/dp/0578944170"
  isrequired: true
  freelyavailable: "https://leanpub.com/foundationsofcomputing"
- title: "Introduction to Compilers and Language Design"
  authors: "Douglas Thain"
  edition: "2nd Edition"
  link: https://www3.nd.edu/~dthain/compilerbook/
  isrequired: false
  freelyavailable: https://dthain.github.io/books/compiler/compilerbook.pdf
- title: "Programming Languages: Application and Interpretation"
  authors: "Shriram Krishnamurthi"
  link: "https://www.plai.org/"
  isrequired: false
  freelyavailable: "https://www.plai.org/"
- title: "Crafting Interpreters"
  authors: "Robert Nystrom"
  link: "https://craftinginterpreters.com/"
  isrequired: false
  freelyavailable: "https://craftinginterpreters.com/contents.html"
  
objectives:
- objective: "Describe and compare the design principles, paradigms, and tradeoffs of modern programming languages."
- objective: "Specify the syntax of a language formally using grammars and regular expressions, and reason about what those formalisms can and cannot express."
- objective: "Construct the front end and evaluator of a programming language, connecting formal specification to working implementation."
- objective: "Evaluate how language design choices affect correctness, expressiveness, accessibility, and the communities that use a language."

goals:
- goal: "Classify languages by paradigm and evaluate them against criteria including readability, writability, and reliability."
- goal: "Write BNF and EBNF grammars, construct derivations and parse trees, and resolve ambiguity using precedence and associativity."
- goal: "Construct regular expressions and finite automata, and explain their equivalence and their limits relative to context-free languages."
- goal: "Implement a scanner, a recursive descent parser producing an abstract syntax tree, and a tree-walking evaluator with environments, in Python."
- goal: "Write idiomatic functional programs in Scheme and Python, and evaluate lambda calculus expressions by hand using beta reduction and Church encodings."
- goal: "Design and implement an original programming language as a team, integrating course components through iterative sprints, peer review, and a public demonstration."

grade_breakdown:
- category: "Programming Assignments"
  weight: "30%"
- category: "Labs"
  weight: "25%"
- category: "Team Language Project"
  weight: "25%"
- category: "Class Activities and Participation"
  weight: "10%"
- category: "On-Time Submissions"
  weight: "10%"

letter_grades:
- letter: "A+"
  range: "96.9-100"
- letter: "A"
  range: "93-96.89"
- letter: "A-"
  range: "89.5-92.99"
- letter: "B+"
  range: "87-89.49"
- letter: "B"
  range: "83-86.99"
- letter: "B-"
  range: "79.5-82.99"
- letter: "C+"
  range: "77-79.49"
- letter: "C"
  range: "73-76.99"
- letter: "C-"
  range: "69.5-72.99"
- letter: "D+"
  range: "67-69.49"
- letter: "D"
  range: "63-66.99"
- letter: "D-"
  range: "59.5-62.99"
- letter: "F"
  range: "0-59.49"

schedule:
- week: "0"
  date: "0"
  title: "Welcome: Why Study Programming Languages?"
  link: "Activities/liascript-course-arc.md"
  liapage: true
  deliverables:
  - dtitle: "Participation: Warmup Assignment Handed Out"
    dlink: "Assignments/Warmup"
    points: "10"
  readings:
  - rtitle: "Thain, Chapter 1"
  - rtitle: "Allison, Ch. 1: Introduction, Formal Languages and Finite State Machines"
  - rtitle: "Course overview"
    rlink: "https://www.billmongan.com/Ursinus-CS374-Overview"
  - rtitle: "Working in the Terminal (LiaScript activity)"
    rlink: "https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-Exercises/main/Terminal/liascript-terminal.md"
- week: "0"
  date: "1"
  title: "Programming Paradigms, Evaluating Languages, and Introduction to Functional Programming"
  link: "Activities/liascript-languageevaluation.md"
  liapage: true
  deliverables:
  - dtitle: "Participation: Overview Assignment Handed Out"
    dlink: "Assignments/Overview"
    points: "100"
    rubricpath: "_pages/Assignments/asmt-overview.md"
  readings:
  - rtitle: "History of Programming Languages"
    rlink: "https://www.billmongan.com/Ursinus-CS374-History"
  - rtitle: "Tutorial: Compiling and Linking (From Source to Executable)"
    rlink: "Tutorials/CompilingAndLinking"
- week: "1"
  date: "0"
  title: "Functional Programming in Scheme, Part 2"
  link: "Activities/liascript-scheme.md"
  liapage: true
  deliverables:
  - dtitle: "Participation: Warmup Assignment Due"
    dlink: "Assignments/Warmup"
    points: "10"
  readings:
  - rtitle: "Try Scheme: a Scheme Interpreter in the Browser"
    rlink: "https://try.scheme.org/"
  - rtitle: "Tutorial: Scheme Essentials for the Programming Languages Course"
    rlink: "Tutorials/SchemeEssentials"
  - rtitle: "Dybvig, The Scheme Programming Language, Chapter 2: Getting Started"
    rlink: "https://www.scheme.com/tspl3/start.html"
  - rtitle: "Closures in Scheme (Andy Balaam)"
    rlink: "https://www.artificialworlds.net/presentations/scheme-03-closures/scheme-03-closures.html"
- week: "1"
  date: "1"
  title: "Functional Programming and Higher-Order Functions"
  link: "Activities/liascript-functional.md"
  liapage: true
  deliverables:
  - dtitle: "Participation: Overview Assignment Due"
    dlink: "Assignments/Overview"
    points: "100"
    rubricpath: "_pages/Assignments/asmt-overview.md"
  - dtitle: "Programming Assignment: Scheme 1: List Recursion Handed Out"
    dlink: "Assignments/Scheme"
    points: "45"
    rubricpath: "_pages/Assignments/asmt-scheme.md"
  readings:
  - rtitle: "Tutorial: Scheme Essentials for the Programming Languages Course"
    rlink: "Tutorials/SchemeEssentials"
  - rtitle: "The Declarative Paradigm in Prolog (SWISH exercise)"
    rlink: "https://swish.swi-prolog.org/"
  - rtitle: "The Power of Prolog (Markus Triska)"
    rlink: "https://www.metalevel.at/prolog"
  - rtitle: "Tutorial: Haskell Essentials"
    rlink: "Tutorials/HaskellEssentials"
  - rtitle: "Tutorial: Prolog and the Declarative Paradigm"
    rlink: "Tutorials/Prolog"
- week: "2"
  date: "0"
  title: "Scheme Workshop: List Recursion"
  link: "Activities/liascript-scheme.md"
  liapage: true
  readings:
  - rtitle: "Scheme Essentials"
    rlink: "Tutorials/SchemeEssentials"
- week: "2"
  date: "1"
  title: "Scheme Workshop: Higher-Order Functions and Evaluation"
  link: "Activities/liascript-functional.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Scheme 1: List Recursion Due"
    dlink: "Assignments/Scheme"
    points: "45"
    rubricpath: "_pages/Assignments/asmt-scheme.md"
  - dtitle: "Programming Assignment: Scheme 2: Functions as Values and an Evaluator Handed Out"
    dlink: "Assignments/SchemeEvaluator"
    points: "30"
    rubricpath: "_pages/Assignments/asmt-scheme-evaluator.md"
  readings:
  - rtitle: "Try Scheme"
    rlink: "https://try.scheme.org/"
- week: "3"
  date: "0"
  title: "Syntax and BNF/EBNF"
  link: "Activities/liascript-syntaxbnf.md"
  liapage: true
  readings:
  - rtitle: "Allison, Ch. 9 §9.3: The Chomsky Hierarchy"
  - rtitle: "Allison, Ch. 6 §6.1: Context-Free Grammars and Derivations"
  - rtitle: "The Chomsky hierarchy"
    rlink: "https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars.md"
- week: "3"
  date: "1"
  title: "Grammars, Derivations, Parse Trees, Ambiguity, and Precedence"
  link: "Activities/liascript-derivationsambiguity.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Scheme 2: Functions as Values and an Evaluator Due"
    dlink: "Assignments/SchemeEvaluator"
    points: "30"
    rubricpath: "_pages/Assignments/asmt-scheme-evaluator.md"
  - dtitle: "Programming Assignment: Scheme Problems Due"
    dlink: "Assignments/SchemeProblems"
    points: "25"
    rubricpath: "_pages/Assignments/problems-scheme.md"
  - dtitle: "Lab: BNF Workshop Handed Out"
    dlink: "Assignments/BNFWorkshop"
    points: "15"
    rubricpath: "_pages/Assignments/lab-bnfworkshop.md"
  readings:
  - rtitle: "Allison, Ch. 6 §6.2: Derivation Trees and Ambiguous Grammars"
  - rtitle: "Writing context-free grammars"
    rlink: "https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-grammars-day2.md"
- week: "4"
  date: "0"
  title: "Regular Expressions"
  link: "Activities/liascript-regex.md"
  liapage: true
  readings:
  - rtitle: "Allison, Ch. 3 §3.1-3.2: Regular Expressions and Their Equivalence to Finite Automata"
  - rtitle: "Allison, Ch. 4: The Pumping Lemma"
  - rtitle: "Tutorial: The Shell for Language Development: grep"
    rlink: "Tutorials/ShellForLanguageDev"
- week: "4"
  date: "1"
  title: "Finite Automata (Day 1 of 2): DFAs"
  link: "Activities/liascript-automata.md"
  liapage: true
  deliverables:
  - dtitle: "Lab: BNF Workshop Due"
    dlink: "Assignments/BNFWorkshop"
    points: "15"
    rubricpath: "_pages/Assignments/lab-bnfworkshop.md"
  - dtitle: "Lab: Grammar and Derivations Workshop Handed Out"
    dlink: "Assignments/GrammarWorkshop"
    points: "15"
    rubricpath: "_pages/Assignments/lab-grammarworkshop.md"
  readings:
  - rtitle: "Allison, Ch. 2 §2.1-2.2: Deterministic and Non-Deterministic Finite Automata"
  - rtitle: "Tutorial: Python for Language Work: dictionaries, sets, f-strings, and JSON"
    rlink: "Tutorials/PythonForLanguageWork"
  - rtitle: "Allison, Ch. 4 §4.2: Decision Algorithms (Is the Language Empty?)"
- week: "5"
  date: "0"
  title: "Finite Automata, Day 2: Nondeterminism and Equivalence"
  link: "Activities/liascript-automata-day2.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Regular Expressions Handed Out"
    dlink: "Assignments/Regex"
    points: "75"
    rubricpath: "_pages/Assignments/asmt-regex.md"
- week: "5"
  date: "1"
  title: "Tokens and Scanning: Building a Lexer"
  link: "Activities/liascript-tokensscanning.md"
  liapage: true
  deliverables:
  - dtitle: "Lab: Grammar and Derivations Workshop Due"
    dlink: "Assignments/GrammarWorkshop"
    points: "15"
    rubricpath: "_pages/Assignments/lab-grammarworkshop.md"
  - dtitle: "Lab: DFA Simulator Handed Out"
    dlink: "Assignments/Automata"
    points: "7"
    rubricpath: "_pages/Assignments/lab-automata.md"
  readings:
  - rtitle: "Allison, Ch. 2 §2.4: Machines with Output, Lexical Analysis"
  - rtitle: "Tutorial: Python for Language Work: generators and yield"
    rlink: "Tutorials/PythonForLanguageWork#generators-and-yield"
- week: "6"
  date: "0"
  title: "Abstract Syntax Trees, Day 1: The Tree Itself"
  link: "Activities/liascript-ast.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Regular Expressions Draft Due"
    dlink: "Assignments/Regex"
    points: "15"
    rubricpath: "_pages/Assignments/asmt-regex.md"
    rubricsection: first_draft
  readings:
  - rtitle: "Allison, Ch. 6 §6.2: Expression Trees, Operator Precedence, and Associativity"
- week: "6"
  date: "1"
  title: "Abstract Syntax Trees, Day 2: Building Trees in the Parser and unparse"
  link: "Activities/liascript-ast.md"
  liapage: true
- week: "7"
  date: "1"
  title: "Recursive Descent Parsing, Day 1: One Nonterminal, One Function"
  link: "Activities/liascript-recursivedescent.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Regular Expressions Due"
    dlink: "Assignments/Regex"
    points: "75"
    rubricpath: "_pages/Assignments/asmt-regex.md"
  - dtitle: "Programming Assignment: Regular Expressions Problems Due"
    dlink: "Assignments/RegexProblems"
    points: "25"
    rubricpath: "_pages/Assignments/problems-regex.md"
  - dtitle: "Lab: DFA Simulator Due"
    dlink: "Assignments/Automata"
    points: "7"
    rubricpath: "_pages/Assignments/lab-automata.md"
  - dtitle: "Lab: NFA Simulator and Thompson's Construction Handed Out"
    dlink: "Assignments/AutomataNFA"
    points: "8"
    rubricpath: "_pages/Assignments/lab-automata-nfa.md"
  - dtitle: "Programming Assignment: Build a Lexer Handed Out"
    dlink: "Assignments/Lexer"
    points: "75"
    rubricpath: "_pages/Assignments/asmt-lexer.md"
  - dtitle: "Participation: One-on-One Interview"
    dlink: "Assignments/Interview"
    points: 0
  readings:
  - rtitle: "Allison, Ch. 6 §6.1-6.2: Context-Free Grammars, Derivation Trees, and Expression Trees"
- week: "8"
  date: "0"
  title: "Recursive Descent Parsing, Day 2: Left Recursion and Lookahead"
  link: "Activities/liascript-recursivedescent.md"
  liapage: true
  readings:
  - rtitle: "Tutorial: Parser Combinators (Parsers as First-Class Values)"
    rlink: "Tutorials/ParserCombinators"
- week: "8"
  date: "1"
  title: "Parsing Expressions, Day 1: The Ladder, Descent-Ready"
  link: "Activities/liascript-parsingexpressions.md"
  liapage: true
  deliverables:
  - dtitle: "Lab: NFA Simulator and Thompson's Construction Due"
    dlink: "Assignments/AutomataNFA"
    points: "8"
    rubricpath: "_pages/Assignments/lab-automata-nfa.md"
  - dtitle: "Programming Assignment: Build a Lexer Draft Due"
    dlink: "Assignments/Lexer"
    points: "15"
    rubricpath: "_pages/Assignments/asmt-lexer.md"
    rubricsection: first_draft
  - dtitle: "Team Language Project Handed Out"
    dlink: "Projects/TeamLanguage"
    points: "90"
    rubricpath: "_pages/Projects/proj-teamlanguage.md"
  readings:
  - rtitle: "Tutorial: Python for Language Work: generators and yield"
    rlink: "Tutorials/PythonForLanguageWork#generators-and-yield"
  - rtitle: "Tutorial: PLY Lexer and Parser in Python"
    rlink: "Tutorials/PLYLexerAndParser"
  - rtitle: "Tutorial: The Project Language Guide"
    rlink: "Tutorials/ProjectLanguageGuide"
  - rtitle: "Tutorial: Shell Skills for Language Development"
    rlink: "Tutorials/ShellForLanguageDev"
  - rtitle: "Tutorial: Publishing Your Language (pip, npm, and Docker)"
    rlink: "Tutorials/PublishingYourLanguage"
- week: "9"
  date: "0"
  title: "Parsing Expressions, Day 2: Stress and Extend"
  link: "Activities/liascript-parsingexpressions.md"
  liapage: true
  readings:
  - rtitle: "Allison, Ch. 5: Pushdown Automata, Adding a Stack to Finite Automata"
  - rtitle: "Allison, Ch. 6 §6.3: Equivalence of PDAs and Context-Free Grammars"
- week: "9"
  date: "1"
  title: "Parsing, Part 2, Day 1: LR Tables"
  link: "Activities/liascript-parsing2.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Build a Lexer Due"
    dlink: "Assignments/Lexer"
    points: "75"
    rubricpath: "_pages/Assignments/asmt-lexer.md"
  - dtitle: "Programming Assignment: Build a Lexer Problems Due"
    dlink: "Assignments/LexerProblems"
    points: "25"
    rubricpath: "_pages/Assignments/problems-lexer.md"
  - dtitle: "Programming Assignment: Parser 1: An LR(1) Calculator in Python Handed Out"
    dlink: "Assignments/Parser"
    points: "38"
    rubricpath: "_pages/Assignments/asmt-parser.md"
  readings:
  - rtitle: "Tutorial: Building an LR Parser from the Grammar Up"
    rlink: "Tutorials/LRConstruction"
  - rtitle: "Tutorial: Flex and Bison from Zero to a Working Language"
    rlink: "Tutorials/FlexAndBison"
- week: "10"
  date: "0"
  title: "Parsing, Part 2, Day 2: Conflicts, Flex and Bison"
  link: "Activities/liascript-parsing2.md"
  liapage: true
  readings:
  - rtitle: "Tutorial: Flex and Bison from Zero to a Working Language"
    rlink: "Tutorials/FlexAndBison"
- week: "10"
  date: "1"
  title: "Calculator with Variables"
  link: "Activities/liascript-calculator-variables.md"
  liapage: true
  deliverables:
  - dtitle: "Team Language Project: Proposal and Team Charter Due"
    dlink: "Projects/TeamLanguage"
    points: "28"
    rubricpath: "_pages/Projects/proj-teamlanguage.md"
  - dtitle: "Team Language Project: First Draft Handed Out"
    dlink: "Projects/TeamLanguage"
    points: "15"
    rubricpath: "_pages/Projects/proj-teamlanguage.md"
    rubricsection: first_draft
  readings:
  - rtitle: "Tutorial: C for Flex and Bison: structs, pointers, strings, linked lists, and Make"
    rlink: "Tutorials/CForFlexAndBison"
  - rtitle: "Tutorial: Parser Combinators"
    rlink: "Tutorials/ParserCombinators"
- week: "11"
  date: "0"
  title: "Tree-Walking Interpretation with Control Flow"
  link: "Activities/liascript-interpretation.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Parser 1: An LR(1) Calculator in Python Due"
    dlink: "Assignments/Parser"
    points: "38"
    rubricpath: "_pages/Assignments/asmt-parser.md"
  - dtitle: "Programming Assignment: Parser 2: Flex, Bison, and Variables Handed Out"
    dlink: "Assignments/ParserFlexBison"
    points: "37"
    rubricpath: "_pages/Assignments/asmt-parser-flexbison.md"
  readings:
  - rtitle: "Allison, Ch. 6 §6.1-6.2: Context-Free Grammars, Derivation Trees, and Expression Trees"
  - rtitle: "PLY Lexer and Parser in Python (the generator-toolchain path through the Lexer and Parser assignments)"
    rlink: "Tutorials/PLYLexerAndParser"
  - rtitle: "Property-Based Testing with Hypothesis, covering the round-trip property over evaluation"
    rlink: "Tutorials/PropertyBasedTesting"
  - rtitle: "CI and TDD for Interpreters"
    rlink: "Tutorials/CITDDForInterpreters"
- week: "11"
  date: "1"
  title: "Binding and Scope"
  link: "Activities/liascript-bindingscope.md"
  liapage: true
  readings:
  - rtitle: "Krishnamurthi, PLAI (3rd ed.): the Stacker, the SMoL Tutor, and the chapters on functions, scope, and environments"
    rlink: "https://www.plai.org/"
- week: "12"
  date: "0"
  title: "Environments and Closures"
  link: "Activities/liascript-scope-chains.md"
  liapage: true
  deliverables:
  - dtitle: "Lab: Environments and Scope Handed Out"
    dlink: "Assignments/EnvironmentsLab"
    points: "15"
    rubricpath: "_pages/Assignments/lab-environments.md"
  readings:
  - rtitle: "Environments and Scope lab"
    rlink: "Assignments/EnvironmentsLab"
  - rtitle: "Tutorial: Garbage Collection (Implementing Memory Management)"
    rlink: "Tutorials/GarbageCollection"
- week: "12"
  date: "1"
  title: "Lambda Calculus I: Syntax and Beta Reduction"
  link: "Activities/liascript-lambdacalculus1.md"
  liapage: true
  deliverables:
  - dtitle: "Programming Assignment: Parser 2: Flex, Bison, and Variables Due"
    dlink: "Assignments/ParserFlexBison"
    points: "37"
    rubricpath: "_pages/Assignments/asmt-parser-flexbison.md"
  - dtitle: "Programming Assignment: Parser Problems Due"
    dlink: "Assignments/ParserProblems"
    points: "25"
    rubricpath: "_pages/Assignments/problems-parser.md"
  readings:
  - rtitle: "Lambda Calculus I: Practice and Going Further (after class)"
    rlink: "Activities/liascript-lambdacalculus1-practice.md"
    liapage: true
  - rtitle: "Allison, Ch. 8: Turing Machines and the Church-Turing Thesis"
  - rtitle: "Gabriel Lebec, Lambda Calculus: Fundamentals of Lambda Calculus and Functional Programming in JavaScript"
    rlink: "https://www.youtube.com/watch?v=3VQ382QG-y4"
  - rtitle: "Tutorial: Build a Lambda Calculus Reducer"
    rlink: "Tutorials/LambdaCalculusReducer"
- week: "13"
  date: "0"
  title: "Lambda Calculus II: Church Encodings and Combinators"
  link: "Activities/liascript-lambdacalculus2.md"
  liapage: true
  deliverables:
  - dtitle: "Lab: Environments and Scope Due"
    dlink: "Assignments/EnvironmentsLab"
    points: "15"
    rubricpath: "_pages/Assignments/lab-environments.md"
  - dtitle: "Lab: Lambda Calculus Handed Out"
    dlink: "Assignments/LambdaCalculusLab"
    points: "15"
    rubricpath: "_pages/Assignments/lab-lambdacalculus.md"
  - dtitle: "Team Language Project: First Draft Due"
    dlink: "Projects/TeamLanguage"
    points: "15"
    rubricpath: "_pages/Projects/proj-teamlanguage.md"
    rubricsection: first_draft
  readings:
  - rtitle: "Church Encodings"
  - rtitle: "Gabriel Lebec, A Flock of Functions, Part II"
    rlink: "https://www.youtube.com/watch?v=pAnLQ9jwN-E"
  - rtitle: "Tutorial: Build a Lambda Calculus Reducer"
    rlink: "Tutorials/LambdaCalculusReducer"
  - rtitle: "Tutorial: Flex and Bison from Zero to a Working Language"
    rlink: "Tutorials/FlexAndBison"
  - rtitle: "Lambda Calculus II, finished: exact derivations from Church numerals to factorial"
    rlink: "Activities/liascript-lambdacalculus2.md#finishing-the-lambda-calculus-from-numerals-to-factorial-exactly"
    liapage: true
- week: "14"
  date: "0"
  title: "From Calculator to Scheme, and the Mock Technical Interview"
  link: "Activities/liascript-calculator-to-scheme.md"
  liapage: true
  readings:
  - rtitle: "Demo Day Guide: The Mock Technical Interview (the last 25 minutes of this session)"
    rlink: "Tutorials/DemoDayGuide"
  - rtitle: "Tutorial: Build an Interpreter"
    rlink: "Tutorials/BuildAnInterpreter"
  - rtitle: "Tutorial: Build a Bytecode VM"
    rlink: "Tutorials/BytecodeVM"
  - rtitle: "Tutorial: Property-Based Testing with Hypothesis"
    rlink: "Tutorials/PropertyBasedTesting"
  - rtitle: "Tutorial: CI and TDD for Interpreters"
    rlink: "Tutorials/CITDDForInterpreters"
- week: "14"
  date: "1"
  title: "Type Systems"
  link: "Activities/liascript-types.md"
  liapage: true
  deliverables:
  - dtitle: "Lab: Lambda Calculus Due"
    dlink: "Assignments/LambdaCalculusLab"
    points: "15"
    rubricpath: "_pages/Assignments/lab-lambdacalculus.md"
  readings:
  - rtitle: "Tutorial: Typing Disciplines"
    rlink: "Tutorials/TypingDisciplines"
  - rtitle: "The same buggy snippet under mypy and TypeScript"
    rlink: "https://www.typescriptlang.org/play"
  - rtitle: "Tutorial: Type Inference (Implementing Hindley-Milner)"
    rlink: "Tutorials/TypeInference"
  - rtitle: "Tutorial: Advanced C++ for Language Implementers"
    rlink: "Tutorials/AdvancedCpp"
- week: "15"
  date: "0"
  title: "Memory Management: Ownership and Smart Pointers (Class Switch Day: follows a Thursday schedule)"
  link: "Activities/liascript-memory-ownership.md"
  liapage: true
  deliverables:
  - dtitle: "Team Language Project: Demo Day Presentations Due"
    dlink: "Projects/TeamLanguage"
    points: "62"
    rubricpath: "_pages/Projects/proj-teamlanguage.md"
---

This semester is a build.  By December, your team will have designed and implemented a programming language of your own, built in team sprints on what each assignment teaches.  The sections below explain how the pieces fit together, including how the course gives you choices, how to read an assignment, how to prepare for each class, and how I value and evaluate the day-to-day work of participating.  Please read them once now, and come back to the participation and preparation guides throughout the term.

## How This Course Works: Choice and Universal Design

I have built this course on the principle that there is more than one good path through it, and that you should have real say over yours.  The choices here are in the spirit of Universal Design for Learning, which asks for multiple ways to engage with the material and multiple ways to demonstrate what you have learned.  None of these paths is the "remedial" one.

- **A capstone you shape.**  The Team Language Project is yours to design.  A compelling original language is always welcome, and the final project's extension menu lets you go deep wherever your interest lies instead of following one fixed spec.
- **The Music and Live-Coding Directions.**  If you would rather build toward making music than a general-purpose language, the Team Language Project offers a music direction inside the same required deliverable.  The [Music and Live-Coding guide](Tutorials/MusicLiveCodingPath) maps the whole path, including a text-events-only route that never requires audio.  Choose direction by direction as each assignment arrives; teams commit to a project direction in the proposal.
- **Depth inside every assignment, and supplemental depth everywhere.**  Each programming assignment offers **directions** you choose inside it, such as a generator-toolchain lexer, so nothing on the schedule is optional, but every deliverable has room for your interests.  For the final project, your team may choose Direction C: Extend the Interpreter, using the small Scheme in Flex, Bison, and C.  The Team Language Project's [Extensions Menu](Tutorials/LanguageExtensions) carries the same idea into the capstone, with optional extensions in continuations, Church encodings, logic programming, and open-source contribution.  Beyond the assignments, the schedule carries supplemental activities and tutorials on parser combinators, garbage collection, bytecode VMs, and more, and you can browse them on the [Tutorials shelf](Tutorials/).  These are invitations rather than obligations.  Please tell me when one of them becomes the thing you want to go further with.

If a path you want is not on the menu, please propose it.  The choices are here so you can build the language, and the fluency, that you actually care about.

## How Assignments Are Structured: Purpose, Task, and Criteria

I write every assignment in this course to be transparent about three things, so you are never guessing about what I am asking or how I will judge it:

- **Purpose:** *why* the assignment exists and what capability it builds toward.  None of it is busywork.  Each piece is either a stage of a language or a skill that stage depends on, and each assignment stands on its own, with anything it needs given to you.
- **Task:** *what* you will actually do, broken into concrete steps.
- **Criteria:** *how* your work will be evaluated.  Every graded assignment carries a rubric with four levels (pre-emerging, beginning, progressing, proficient) so you can see exactly what proficient work looks like before you start, and can use the rubric to assess your own draft.

When you open an assignment, please read the Purpose first.  It tells you what the assignment is for, and that is the fastest way to make good decisions when the task gets ambiguous.  Every assignment also closes by asking you to reflect on what you did, what fought you, how long it took, and what grade you would give yourself against the criteria.  I count that reflection as part of the work.

A note on grade categories: the **Overview** (100 points) and **Warmup** (10 points) onboarding assignments are assessed within **Class Activities and Participation**; the four programming assignments (Functional Programming with Scheme, Regular Expressions, Lexer, and Parser) make up the **Programming Assignments** category.  The **Labs** category comprises six short labs (BNF Workshop, Grammar and Derivations Workshop, DFA Simulator, NFA Simulator and Thompson's Construction, Environments and Scope, and Lambda Calculus), each scoped to roughly two to three hours.  Labs may be completed **in pairs** (both partners submit, naming each other; both earn the same grade); the programming assignments remain individual work.  Every lab feeds the assignment it scaffolds rather than adding to your load.  The DFA Simulator and NFA Simulator labs, for example, fall mid-assignment and complete a piece of the Lexer in place.  The Grammar and Derivations Workshop stands apart from both patterns: it closes out the grammars and derivations unit while that material is fresh, and the grammar you write there is the one your parser implements later in the term.  **There is no midterm or written final exam**: Demo Day, held during the scheduled final exam period, is the course's terminal event, and no work is accepted after it.  Seven teams present for nine minutes each within that period, and external guests are welcome.

## Generative AI Policy

Generative AI tools are part of the professional landscape you are graduating into, and I treat them here the way I would treat any powerful tool.  They are welcome in some roles, corrosive in others, and never a substitute for your own understanding.

- **Permitted uses.**  You may use AI tools to explain concepts you are stuck on, to debug your own code, and to explore alternative approaches to a problem you have already engaged with.  Used this way, they are a tutor on call, and a good complement to the reading routine described below.
- **Required disclosure.**  Each assignment's reflection asks what AI tools you used and how.  Please answer it plainly every time.  "None" is always an acceptable answer, and I never penalize disclosure.
- **Primary authorship.**  You must be the primary author of the code and prose you submit, and you must be able to explain any line of your submission when I ask.  If a tool wrote something you cannot explain, it isn't ready to submit.  The gap will show the moment we discuss your work, because the reflection and the conversation are both part of the assessment.
- **Public work.**  Work that leaves the classroom carries an extra obligation.  For pull requests under the Team Language Project's Contribute Upstream extension, and for any other open-source contribution you make as part of this course, you must disclose AI-assisted contributions to maintainers according to that project's own policy, and you are accountable for their correctness.  Please do not spend an upstream maintainer's trust casually.

Every assignment here is aimed at the fluency you build rather than the artifact you hand in.  Use these tools in ways that leave you knowing more than you did before, and you will be on the right side of this policy.

## Preparing for Each Class

Our class meetings are hands-on POGIL sessions.  You work in your standing team through activities that build the concepts and the code, rather than sitting through lectures.  That means class works best when you arrive ready, and being ready is a routine you can run rather than a matter of luck.  The **[Preparing for Each Class](Participation/PreparingForClass)** guide lays out that routine: how to read a technical section in passes, how to work the **Part 0** section of whichever assignment is open before the session it prepares you for, and how to arrive with a question or a sticking point the session can resolve.  Bringing that prepared question is how I know the reading happened, and it is usually where the best discussion starts.

## Class Activities and Participation (10%)

This is a course you do rather than one you watch, and this component values the daily work of showing up prepared and contributing to the shared build.  I assess it against the rubric on the **[Preparing for Each Class](Participation/PreparingForClass)** guide, across four dimensions: **preparation** (you have done the reading and attempted the exercises), **contribution** (you engage in your POGIL team and in whole-class discussion), **collaboration** (you take your rotating team role seriously and help your teammates succeed), and **reflection** (your activity and assignment reflections show real engagement).

Participation takes more than one form here, and that is deliberate.  In the in-class activities your team rotates the POGIL roles (**Manager, Recorder, Presenter, and Reflector**) so that on different days you facilitate, capture the group's thinking, report out, or step back and synthesize.  In the project phase your team rotates a second set of roles: **Coordinator, Builder, Evaluator, and Scribe**.  Speaking up in whole-class discussion counts, and so does posting your team's answer to the class discussion board, asking a sharp question, or helping a teammate past a bug.  If the spoken room is hard for you, the written and role-based channels are real ways to earn this component.  Please talk with me early and we'll find the path that fits.

From time to time the class agenda sets aside time for **discussion of the preparation work**.  Most assignments and labs now open with a short **Part 0: Before You Start**, a graded page or two tied to that unit's reading: write a grammar rule, hand-tokenize a line, draw two parse trees, trace an environment.  You do it before the session it names, and we work through it together in class, which is why bringing the attempt matters more than bringing the right answer.  Those sections live inside the assignment they prepare you for, so there is nothing separate to track.

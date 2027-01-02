---
layout: assignment
permalink: /Assignments/LambdaCalculusLab
title: "CS374: Principles of Programming Languages - Lab: Lambda Calculus"

info:
  coursenum: CS374
  purpose: "The lambda calculus has no booleans and no numbers, only functions. In this lab you show, by hand, that functions alone can make a decision and can count. Every functional language we use this term is built on this idea."
  tilt:
    task: "Alone or with a partner, fill in the AND and OR tables, build XOR from its truth table, and answer six short questions about SUCC and ADD. Multiplication is an optional challenge."
    criteria: "I look for correct tables, an XOR that passes all four rows, answers that point to a line of the reductions, and a single, clearly named and organized file turned in on time. The rubric below lists every item."
  points: 15
  goals:
    - To show how Church booleans compute AND, OR and XOR by picking one of their two arguments
    - To follow reductions of SUCC and ADD on Church numerals and explain why they count correctly
  rubric:
    - weight: 11.5
      description: "Part 1: AND table (Goal 1)"
      preemerging: "The AND table is blank or has only the worked row."
      beginning: "Two or more rows give the wrong result, or rows give a result with no term after substitution."
      progressing: "All four rows are filled in, with one wrong entry, or the picked-argument column is missing on some rows."
      proficient: "All four rows show the term after substitution, name which argument the first boolean picks, and give the correct result."
    - weight: 11.5
      description: "Part 1: OR table (Goal 1)"
      preemerging: "The OR table is blank or has only the worked row."
      beginning: "Two or more rows give the wrong result, or rows give a result with no term after substitution."
      progressing: "All four rows are filled in, with one wrong entry, or the picked-argument column is missing on some rows."
      proficient: "All four rows show the term after substitution, name which argument the first boolean picks, and give the correct result."
    - weight: 11.5
      description: "Part 2: XOR formula (Goal 1)"
      preemerging: "No formula is written."
      beginning: "A formula is written, but it fails two or more rows of the truth table."
      progressing: "The formula fails one row, or it is correct but uses something other than p, q, NOT, TRUE and FALSE."
      proficient: "XOR = λp.λq. p ___ ___ is filled in with a formula that is correct on all four rows."
    - weight: 8
      description: "Part 2: XOR checked against the truth table (Goal 1)"
      preemerging: "No rows are checked."
      beginning: "One or two rows are checked."
      progressing: "All four rows are checked, but one check is wrong or skips the term after substitution."
      proficient: "All four rows show the term after substitution and the result, and each one is marked as matching the truth table."
    - weight: 10
      description: "Part 3: SUCC questions 1 and 2 (Goal 2)"
      preemerging: "Neither question is answered."
      beginning: "One question is answered, or the answers are guesses that do not refer to the walkthrough."
      progressing: "Both are answered, with one error, such as naming the wrong copy of f as the new one."
      proficient: "Question 1 names which f came from SUCC and which from ONE, and question 2 explains in words what n f x means and why SUCC needs it."
    - weight: 6
      description: "Part 3: SUCC ZERO worked out (Goal 2)"
      preemerging: "SUCC ZERO is not attempted."
      beginning: "An answer is given with no steps, or the steps stop before a numeral."
      progressing: "Each step is shown, with one substitution error, or the final numeral is not named."
      proficient: "SUCC ZERO is reduced one line at a time to λf.λx. f x, and the result is named as ONE."
    - weight: 9.5
      description: "Part 3: ADD questions 4 and 6 (Goal 2)"
      preemerging: "Neither question is answered."
      beginning: "One question is answered, or the answers do not refer to what the numerals do to f."
      progressing: "Both are answered, with one error or a missing reason."
      proficient: "Question 4 says what the outer ONE's x becomes at line 3 and why that adds the counts, and question 6 explains from the copies of f why ADD ONE TWO gives the same numeral."
    - weight: 6
      description: "Part 3: ADD TWO ONE worked out (Goal 2)"
      preemerging: "ADD TWO ONE is not attempted."
      beginning: "An answer is given with no steps, or the steps stop before a numeral."
      progressing: "Each step is shown, with one substitution error, or the count of f is not stated."
      proficient: "ADD TWO ONE is reduced one line at a time to λf.λx. f (f (f x)), and the answer says it has three copies of f."
    - weight: 6
      description: "Part 3: Answers point to the walkthrough"
      preemerging: "No answer names a line of a walkthrough."
      beginning: "One or two answers name a line."
      progressing: "Most answers name a line, but one names a line that does not show the claim."
      proficient: "Every answer in Part 3 names the walkthrough line that shows it."
    - weight: 3
      description: "Documented"
      preemerging: "No names appear on the submission."
      beginning: "Your name appears, but a partner is missing, or it is unclear who did the work."
      progressing: "Both names appear, but not at the top, or the reflection does not say what AI tools were used."
      proficient: "Your name, and your partner's if you worked as a pair, is on the first line, and the reflection says what AI tools you used and how (or that you used none)."
    - weight: 3
      description: "All required files included"
      preemerging: "Nothing is uploaded, or the upload is not the lab."
      beginning: "The file is uploaded, but whole parts (1, 2 or 3) are missing from it."
      progressing: "All three graded parts are there, but the reflection is missing."
      proficient: "One file holds Parts 1 through 3 and the reflection (Part 4 is optional)."
    - weight: 2
      description: "Nothing extraneous"
      preemerging: "The submission is a folder or zip of unrelated files."
      beginning: "Extra files are uploaded alongside the lab, such as drafts or screenshots of the slides."
      progressing: "Only the lab is uploaded, but it still contains leftover notes or crossed-out attempts that make it hard to tell which answer counts."
      proficient: "Only the lab file is uploaded, and each blank has one clear final answer."
    - weight: 3
      description: "Well organized"
      preemerging: "Answers are not tied to any part or question."
      beginning: "Answers are out of order, or several are hard to match to a question."
      progressing: "Answers follow the starter file, but one or two tables or questions are out of place or unlabeled."
      proficient: "The starter file's headings, tables and question numbers are kept, and every answer sits under its own question."
    - weight: 2
      description: "Properly named"
      preemerging: "The file name gives no clue what it holds, such as IMG_2041.jpg or Document1."
      beginning: "The file has a name of your own instead of the one this page gives."
      progressing: "The file almost matches the name this page gives, such as Reductions final.md."
      proficient: "The file uses the name this page gives: reductions.md, or reductions.pdf for a paper copy."
    - weight: 2
      description: "Reflection"
      preemerging: "No reflection."
      beginning: "The reflection is a single word or does not answer either question."
      progressing: "The reflection answers one of the two questions."
      proficient: "One or two sentences say which surprised you more and what AI tools you used and how."
    - weight: 5
      description: "Submitted on time"
      preemerging: "Not submitted before it closes, 10 days after the due date."
      beginning: "Submitted two or more days late, before it closes. The 10% per day late penalty also applies."
      progressing: "Submitted up to one day late. The 10% late penalty also applies."
      proficient: "Submitted on or before the due date and time."
  readings:
    - rtitle: "Lambda Calculus I Activity"
      rlink: "Activities/liascript-lambdacalculus1.md"
      liapage: true
    - rtitle: "Lambda Calculus II Activity"
      rlink: "Activities/liascript-lambdacalculus2.md"
      liapage: true

tags:
  - lambda-calculus
  - functional
  - theory
  - lab

---

## What to Do

This is paper work. Download [reductions.md]({{ site.baseurl }}/files/starters/lambda/reductions.md) and fill in its blanks, or copy the blanks onto paper and hand in a photo. You may work alone or with a partner. Plan on about two hours.

Each part below gives you one worked example. Copy its pattern for the rows you fill in.

### Part 1: AND and OR

1. Review [Church Booleans](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2.md#11) in the Lambda Calculus II activity. A Church boolean is a function that picks one of two arguments:

   ```text
   TRUE  = λa.λb. a      picks the first argument
   FALSE = λa.λb. b      picks the second argument
   ```

   A boolean does not store a decision. It *is* the decision. So `AND` and `OR` only have to hand a boolean the right two things to pick from:

   ```text
   AND = λp.λq. p q p
   OR  = λp.λq. p p q
   ```

2. Read `AND` like this. If `p` is true, the answer depends on `q`, so `p` picks `q`. If `p` is false, the answer is false, and `p` is itself false, so `p` picks `p`. Here is one row, worked:

   ```text
   AND TRUE FALSE  =  TRUE FALSE TRUE     substitute p = TRUE, q = FALSE
                   =  FALSE               TRUE picks its first argument
   ```

3. Fill in the AND and OR tables in `reductions.md`. Each row shows the term after substitution, which argument the first boolean picks, and the result.

### Part 2: XOR

XOR is true when exactly one of its inputs is true:

| p | q | XOR p q |
|---|---|---|
| TRUE | TRUE | FALSE |
| TRUE | FALSE | TRUE |
| FALSE | TRUE | TRUE |
| FALSE | FALSE | FALSE |

1. Read the table one value of `p` at a time. When `p` is `TRUE`, the answer is the opposite of `q`. When `p` is `FALSE`, the answer is `q`. So `p` picks between those two. You have one more tool for "the opposite":

   ```text
   NOT = λb. b FALSE TRUE
   ```

2. Fill in `XOR = λp.λq. p ___ ___` in `reductions.md`.
3. Check all four rows of the truth table with your formula, and write each check in the XOR table.

### Part 3: SUCC and ADD

1. Review [Church Numerals](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-lambdacalculus2.md#16) in the Lambda Calculus II activity. A Church numeral is a function that applies `f` that many times. The number *is* the repetition:

   ```text
   ZERO = λf.λx. x
   ONE  = λf.λx. f x
   TWO  = λf.λx. f (f x)
   ```

   To use a numeral, give it an `f` and a starting `x`. So `n f x` means "apply `f` to `x`, `n` times."

2. Read the SUCC walkthrough. SUCC adds one more `f`:

   ```text
   SUCC = λn.λf.λx. f (n f x)

   SUCC ONE
     =  λf.λx. f (ONE f x)          line 1: substitute ONE for n
     =  λf.λx. f ((λx. f x) x)      line 2: ONE takes f
     =  λf.λx. f (f x)              line 3: that function takes x
     =  TWO
   ```

3. Read the ADD walkthrough. ADD applies `f` `n` times, and then `m` more times on top of that. The activity calls this `PLUS`.

   ```text
   ADD = λm.λn.λf.λx. m f (n f x)

   ADD ONE ONE
     =  λf.λx. ONE f (ONE f x)      line 1: substitute both numerals
     =  λf.λx. ONE f (f x)          line 2: the inner ONE f x becomes f x
     =  λf.λx. (λx. f x) (f x)      line 3: the outer ONE takes f
     =  λf.λx. f (f x)              line 4: that function takes (f x) as its x
     =  TWO
   ```

4. Answer the six questions in `reductions.md`. In each answer, point to the line of the walkthrough that shows it.

### Part 4: Multiplication (Optional, No Points)

This part is not graded. Try it if you want to push further, and skip it if you are short on time.

Multiplying is repeated repeating. `m` times `n` means: do "apply `f`, `n` times," a total of `m` times. You already have both pieces. `n f` is a function that applies `f` a total of `n` times, and a numeral `m` repeats any function you give it `m` times. Fill in the steps in `reductions.md`, which build the formula from the inside out, and then check it on `MULT TWO TWO`.

## What to Turn In

Upload one file to Canvas:

- `reductions.md`, the starter file with every blank filled in, or `reductions.pdf`, a scan or photo of your paper copy saved as one PDF.
- Put your name on the first line, and your partner's name if you worked as a pair. Both partners submit the same file.
- Keep the starter file's headings, tables and question numbers, and leave one clear final answer in each blank.
- Upload only that one file: no drafts, extra screenshots or zip files.

Parts 1 through 3 and the reflection are graded. Part 4 earns no points whether or not you include it.

## How It Is Graded

The rubric at the bottom of this page is a checklist of everything I look for. It has one row for each table, formula and question in Parts 1 through 3, and one row each for turning the work in on time, putting your names and AI use on it, including everything, leaving out anything extra, keeping it organized, and naming the file correctly. Read the Proficient column before you submit: if your work matches every entry there, you have full credit.

## Self-Check

You can test your tables and your XOR in Python before you submit. Each Church boolean below is a Python function that picks one of two arguments, just like the lambda terms. Replace the `XOR` line with your own formula and run it. Every line should print `True`.

```python
TRUE  = lambda a: lambda b: a
FALSE = lambda a: lambda b: b
NOT   = lambda b: b(FALSE)(TRUE)
AND   = lambda p: lambda q: p(q)(p)
OR    = lambda p: lambda q: p(p)(q)
XOR   = lambda p: lambda q: p(FALSE)(FALSE)   # replace this with your formula

to_bool = lambda b: b(True)(False)

for p in (TRUE, FALSE):
    for q in (TRUE, FALSE):
        print(to_bool(p), to_bool(q),
              to_bool(AND(p)(q)) == (to_bool(p) and to_bool(q)),
              to_bool(OR(p)(q)) == (to_bool(p) or to_bool(q)),
              to_bool(XOR(p)(q)) == (to_bool(p) != to_bool(q)))
```

With the placeholder `XOR`, the last column prints `False` on two rows. When your formula is right, all three checks print `True` on every row.

Before you submit, check that:

- Every row of the AND and OR tables names which argument the first boolean picks.
- Your XOR passes all four rows of the truth table.
- Each answer in Part 3 names a line of the walkthrough.

## Reflection

In one or two sentences: which surprised you more, that a boolean can be a function or that a number can be? What AI tools, if any, did you use, and how?

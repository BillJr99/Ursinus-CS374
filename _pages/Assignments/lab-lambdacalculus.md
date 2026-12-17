---
layout: assignment
permalink: /Assignments/LambdaCalculusLab
title: "CS374: Principles of Programming Languages - Lab: Lambda Calculus"

info:
  coursenum: CS374
  purpose: "The lambda calculus has no booleans and no numbers, only functions. In this lab you show, by hand, that functions alone can make a decision and can count. That is the floor underneath every functional language we use this term."
  tilt:
    task: "Alone or with a partner, fill in the AND and OR tables, build XOR from its truth table, and answer six short questions about SUCC and ADD. Multiplication is an optional challenge."
    criteria: "I look for correct tables, an XOR that passes all four rows, and answers that point to a line of the reductions. The rubric below has the details."
  points: 15
  goals:
    - To show how Church booleans compute AND, OR and XOR by picking one of their two arguments
    - To follow reductions of SUCC and ADD on Church numerals and explain why they count correctly
  rubric:
    - weight: 30
      description: "AND and OR (Goal 1)"
      preemerging: "Neither table is filled in."
      beginning: "One table is filled in, or several rows give the wrong result or the wrong picked argument."
      progressing: "Both tables are filled in with at most one wrong row, or the picked-argument column is missing."
      proficient: "Every row of both tables shows the term after substitution, which argument the first boolean picks, and the correct result."
    - weight: 30
      description: "XOR (Goal 1)"
      preemerging: "No formula is written."
      beginning: "A formula is written, but it fails more than one row of the truth table."
      progressing: "The formula is correct, but not all four rows are checked, or one checked row is wrong."
      proficient: "The formula is correct, and all four rows are checked against the truth table."
    - weight: 40
      description: "SUCC and ADD (Goal 2)"
      preemerging: "The questions are not answered."
      beginning: "The questions are answered, but the answers do not refer to the reductions."
      progressing: "Most answers are correct and point to a line of the walkthrough, with at most one error."
      proficient: "Every answer is correct and points to a line of the walkthrough, and SUCC ZERO and ADD TWO ONE are worked out to their numerals."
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

1. Review [Church Booleans](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-lambdacalculus2.md#11) in the Lambda Calculus II activity. A Church boolean is a function that picks one of two arguments:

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

1. Review [Church Numerals](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-lambdacalculus2.md#18) in the Lambda Calculus II activity. A Church numeral is a function that applies `f` that many times. The number *is* the repetition:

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

Submit `reductions.md`, or a PDF of your paper copy, on Canvas. Put your name at the top, and your partner's name if you worked as a pair (both partners submit). Parts 1 through 3 are graded. Part 4 earns no points whether or not you include it.

## How It Is Graded

The rubric at the bottom of this page has one row for each graded part. Parts 1 and 2 are worth 30% each, and Part 3 is worth 40%.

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

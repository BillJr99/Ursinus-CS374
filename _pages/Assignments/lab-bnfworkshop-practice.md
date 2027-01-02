---
layout: textbook
permalink: /Assignments/BNFWorkshopPractice
title: "CS374: BNF Workshop Practice and Reference"
info:
  coursenum: CS374
  eyebrow: "Lab practice"
  numbering: false
  objectives:
    - "Read the full worked derivation behind Part 0 and the answer to Step 1.2"
    - "Work the four-step method for the special forms and the even-parity warm-up"
    - "Work the hints for the a^n b^n and a^n b^n c^n classifications"
    - "Check a Part 0 production for right-linear shape, with reference productions to fall back on"
tags:
  - grammars
  - syntax
  - theory
  - languages
  - lab
---

# BNF Workshop Practice and Reference

This is the practice companion to the [BNF Workshop lab]({{ site.baseurl }}/Assignments/BNFWorkshop). The lab page carries the tasks and the deliverables; this page carries the full explanations, the worked derivation, the answers, and the reference material. Read a section here when the lab tells you to, or when you are stuck on a reasoning.

---

## The Worked Derivation Behind Part 0

A leftmost derivation starts from the start symbol and, at each step, replaces the leftmost nonterminal using one production. Here is `(+ 1 (* 2 3))`, from the *Syntax and BNF/EBNF* activity, with the production cited at the right of each line:

```text
<expr>
=> <list>                                    [<expr> ::= <list>]
=> ( <exprs> )                               [<list> ::= "(" <exprs> ")"]
=> ( <expr> <exprs> )                        [<exprs> ::= <expr> <exprs>]
=> ( <atom> <exprs> )                        [<expr> ::= <atom>]
=> ( <symbol> <exprs> )                      [<atom> ::= <symbol>]
=> ( + <exprs> )                             [<symbol> => +]
=> ( + <expr> <exprs> )                      [<exprs> ::= <expr> <exprs>]
=> ( + <atom> <exprs> )                      [<expr> ::= <atom>]
=> ( + <number> <exprs> )                    [<atom> ::= <number>]
=> ( + 1 <exprs> )                           [<number> => 1]
=> ( + 1 <expr> <exprs> )                    [<exprs> ::= <expr> <exprs>]
=> ( + 1 <list> <exprs> )                    [<expr> ::= <list>]
=> ( + 1 ( <exprs> ) <exprs> )               [<list> ::= "(" <exprs> ")"]
=> ( + 1 ( <expr> <exprs> ) <exprs> )        [<exprs> ::= <expr> <exprs>]
=> ( + 1 ( <atom> <exprs> ) <exprs> )        [<expr> ::= <atom>]
=> ( + 1 ( <symbol> <exprs> ) <exprs> )      [<atom> ::= <symbol>]
=> ( + 1 ( * <exprs> ) <exprs> )             [<symbol> => *]
=> ( + 1 ( * <expr> <exprs> ) <exprs> )      [<exprs> ::= <expr> <exprs>]
=> ( + 1 ( * <atom> <exprs> ) <exprs> )      [<expr> ::= <atom>]
=> ( + 1 ( * <number> <exprs> ) <exprs> )    [<atom> ::= <number>]
=> ( + 1 ( * 2 <exprs> ) <exprs> )           [<number> => 2]
=> ( + 1 ( * 2 <expr> <exprs> ) <exprs> )    [<exprs> ::= <expr> <exprs>]
=> ( + 1 ( * 2 <atom> <exprs> ) <exprs> )    [<expr> ::= <atom>]
=> ( + 1 ( * 2 <number> <exprs> ) <exprs> )  [<atom> ::= <number>]
=> ( + 1 ( * 2 3 <exprs> ) <exprs> )         [<number> => 3]
=> ( + 1 ( * 2 3 ) <exprs> )                 [<exprs> ::= <empty>]
=> ( + 1 ( * 2 3 ) )                         [<exprs> ::= <empty>]
```

Two things in that derivation are worth a second look.

First, the lines that cheat. `[<symbol> => +]`, `[<number> => 1]`, `[<symbol> => *]`, `[<number> => 2]`, and `[<number> => 3]` are not productions of this grammar, because no production defines `<symbol>` or `<number>`. Five of the steps stand on a rule that does not exist, and writing that rule is your job in Part 0.

Second, the `<exprs>` that rides along at the right-hand end for most of the derivation. That is the outer list, still waiting for its closing parenthesis while the inner list is built. Nothing may touch it until everything to its left is finished, and it is not discharged until the last line. Hold on to that image: Part 2 asks what kind of memory a machine needs to keep an unbounded number of such obligations straight, and names it.

Notice also what never happens anywhere in the derivation: no step has to *decide* what binds to what. The parentheses already said it, and Step 1.4 comes back to why that matters.

---

## The Special Forms Method

Step 1.3 asks for `define`, `lambda`, and `if`. Use the same four steps for each form.

1. Write down the example.
2. Sort every piece of it into one of two bins. A piece is *fixed* if it is always exactly those characters. It *varies* if a different program could put something else there.
3. Turn each fixed piece into a terminal in quotes. Turn each varying piece into a nonterminal.
4. Count how many times each varying piece may appear: exactly one, zero or more (`{ }`), or optional (`[ ]`).

**Form 1: `define`.** The example is `(define square (lambda (n) (* n n)))`, and `(define x (+ 3 2))` from Example 1 is the same shape.

| Piece | Fixed or varies | How many |
|---|---|---|
| `(` and `)` | fixed | one each |
| the word `define` | fixed | exactly one |
| the name being defined (`square`, `x`) | varies, and it is always a name | exactly one |
| the value (`(lambda …)`, `(+ 3 2)`) | varies, and it can be any expression | exactly one |

Reading straight down the table gives the production: five symbols between the parentheses.

**Form 2: `lambda`.** The example is `(lambda (n) (* n n))`, and Example 2's `pow` is `(lambda (n k) …)`. This one has a wrinkle: the parameters live inside *their own* pair of parentheses, which are part of the syntax and not optional, and there may be one parameter, two, or none at all. So the parameter list is a fixed `(`, then zero or more names, then a fixed `)`. Use `{ }` for "zero or more."

**Form 3: `if`.** The example is `(if (= k 0) 1 (* n (pow n (- k 1))))`. Three expressions follow the keyword: the test, the value when the test is true, and the value when it is false. Scheme lets you leave off the last one, so exactly two are required and the third is optional. Use `[ ]` for the optional piece.

**Everything else: `<application>`.** An `<application>` is a function call: any parenthesized list whose first element is not a reserved word such as `define`, `lambda`, or `if`. Those three are handled by the special-form productions above, so `<application>` covers `(+ 1 2)`, `(sumlist (list 1 2 3))`, and every other call.

The procedure produces the production almost mechanically. It also has a cost: every form you add is another production, and the next form the language gains, such as `cond` or `let`, needs another one.

---

## The Answer to Step 1.2: Your Grammar Does Not Reject `(1 2 3)`

The lab asks whether your grammar rejects `(1 2 3)`. **The answer is no, and that is the point.** `(1 2 3)` is a perfectly well-formed `<list>`: an open parenthesis, three expressions, and a close parenthesis. No grammar of Scheme rejects it, and none should. Whether the first element happens to be a procedure is not a fact about the *shape* of the text; it is a fact about the value `1` has when the expression runs, and no set of productions can see that.

This is why the course builds a lexer, a parser, and an interpreter as three separate programs: each one decides a different class of question, and later in the course which of the three reported an error tells you what kind of mistake you made.

---

## The Four Levels of the Chomsky Hierarchy

The Chomsky hierarchy ranks languages by how much memory a machine needs to recognize them. Each level is the level below it plus one more kind of memory, so each level *contains* the ones beneath it. Four levels matter here:

- **Regular** languages need only **finite memory, and that memory is a finite number of states**. The recognizer is a finite automaton, and the only thing it knows at any moment is which of its states it is in. You fix how many states there are before you see the input, and the number never grows with it.
- **Context-free** languages need a **stack, in addition to** that finite state machine. The recognizer is a pushdown automaton, which is just a finite automaton that has been handed a stack; it still has states, and now it can also push a symbol and pop it later. That is what lets it match or nest symbols that must be unwound in reverse order, to a depth it does not know in advance. Because a pushdown automaton is free never to push anything at all, every finite automaton is a pushdown automaton ignoring its stack, and so **every regular language is also context-free**.
- **Context-sensitive** languages need more than a stack. The recognizer is a **linear bounded automaton**, a Turing machine whose tape is restricted to a region proportional to the length of the input, which is where the name comes from. The defining difference from a pushdown automaton is what it may reach: a stack shows you only its top and destroys whatever you pop, while a linear bounded automaton can read and rewrite any cell of its working region as often as it likes. That is what lets it compare counts in three separate places rather than two.
- Above those sit the **recursively enumerable** languages, which need a Turing machine with an **unbounded** tape. That is the machine a classical computer implements.

---

## The Even-Parity Warm-Up

The language is every string of `0`s and `1`s containing an even number of `1`s. `0`, `11`, `1001`, and the empty string all belong to it; `1`, `10`, and `111` do not. The route there is four questions.

**Question 1: reading left to right, what is the only thing you must remember?** Not the string, and not how many `1`s you have seen. Only whether the count of `1`s *so far* is even or odd, because that is the only fact that can still change the answer. Two possibilities, so one bit. That is what a finite number of states means, concretely: this recognizer needs exactly two, and it would still need exactly two if the input were a million characters long.

**Question 2: give each thing you must remember its own nonterminal.** Two possibilities, two nonterminals. Call them `<even>` and `<odd>`, and read each one as "the rest of a string that is legal from here, given the parity I have seen so far."

**Question 3: what does each character do to the thing you remember?** Reading a `0` changes nothing, so you stay where you are. Reading a `1` flips the parity, so you cross over. Each production therefore consumes exactly one terminal and then names the nonterminal for where you have landed:

```ebnf
<even> ::= "0" <even>    (* a zero does not change the parity *)
         | "1" <odd>     (* a one flips it *)
         | TODO          (* question 4 fills this in *)
<odd>  ::= "0" <odd>
         | "1" <even>
```

**Question 4: where are you allowed to stop?** Only where the string you have produced so far is already legal, which here is only the even state. So exactly one of these two nonterminals gets an `<empty>` alternative, and the other must not have one, or the grammar would generate strings it should reject. Fill in the `TODO` and say in one line what would go wrong if you gave `<odd>` an `<empty>` alternative too.

The start symbol is `<even>`, because before you have read anything you have seen zero `1`s, and zero is even.

**Why this settles the classification.** Look at the shape of every production you just wrote: a terminal, then at most one nonterminal, and that nonterminal is at the far right end. A grammar in which *every* production has that shape has a name.

> **Right-linear grammar.** A grammar is **right-linear** when every one of its productions has one of exactly three shapes, and no production has any other:
>
> | Shape | Example |
> |---|---|
> | one or more terminals, followed by a single nonterminal that is the **last symbol** on the right-hand side | `<even> ::= "0" <even>` |
> | terminals alone, with no nonterminal at all | `<odd> ::= "1"` |
> | `<empty>` | `<even> ::= <empty>` |
>
> The load-bearing rule is the *position*: at most one nonterminal per alternative, always at the far right end, with nothing after it. `<list> ::= "(" <exprs> ")"` is therefore not right-linear, because `<exprs>` has a `)` after it, and `<define> ::= "(" "define" <symbol> <expr> ")"` is not either, for the same reason and twice over.

A language is regular exactly when some right-linear grammar generates it. So you have not merely asserted that this language is regular; you have exhibited the grammar that proves it. That is the standard of argument the rest of Part 2 asks for. The mirror image works too: a **left-linear** grammar, with the single nonterminal always at the far *left* end instead, generates exactly the same class of languages. What you may not do is mix the two shapes inside one grammar, because a grammar that uses both can describe languages that are not regular at all.

---

## Hints for Languages 5 and 6

The lab's classification list ends with `a^n b^n` and `a^n b^n c^n`. Work these two hints, in this order.

> **A hint for language 5.** Ask what you must remember at the instant the first `b` arrives. You have to know how many `a`s came before it, and you do not find out how many that will be until they stop coming. Now ask whether a finite number of states can hold that. A machine with *k* states can tell at most *k* situations apart, so among the runs `a`, `aa`, `aaa`, and so on, two different lengths *i* and *j* must leave it in the same state. From that state it cannot tell the two apart for the rest of the string, so whatever it does with `a^i b^i` it must also do with `a^j b^i`, and it accepts a string with mismatched counts. Since *n* is unbounded, no fixed number of states is enough, however large you make it. Name the kind of memory that *can* hold an unbounded count and where in the machine that memory sits, and you have named the level.

> **A hint for language 6.** Now ask what changed. A stack hands you the count exactly once: you push while reading the `a`s, and matching the `b`s pops it back off. Work out what is left on the stack the moment the last `b` is matched, and whether the count is still anywhere the machine can reach when the `c`s start arriving. Whatever kind of memory survives a *second* comparison is the level this language needs. The four bullets in the hierarchy section name that level and the machine that provides it; your job is to say which structural property of the language forces the jump.

---

## Reference Productions and Character-Class Nonterminals

Two of the lab's languages are the productions you wrote in Part 0, so the classification goes badly if those productions are not in a shape you can argue about. What you want is a production that is right-linear, or that can be read as one: built from terminals, alternation (`|`), concatenation, and `{ }` repetition, with no nonterminal ever sitting anywhere except at the end of an alternative. What you do *not* want is a production that nests a nonterminal in the middle of a right-hand side, because that is the shape that needs a stack.

> **One kind of nonterminal costs you nothing, and Part 0 told you to write three of them.** `<digit>` names a set of ten terminals and nothing more. Substitute its definition back into `<number>` and it becomes a plain alternation of `"0"` through `"9"`. A rule like `<number> ::= <digit> <number>` expands into ten rules of the form `<number> ::= "0" <number>`. Every one of those is a terminal followed by a single nonterminal at the end.
>
> A nonterminal like this is a **character-class nonterminal**. It has two properties: every alternative is a single terminal, or another character-class nonterminal; and it never refers back to itself, directly or through another name. `<digit>` and `<initial>` qualify because each alternative is one terminal. `<subseq> ::= <initial> | <digit>` qualifies under the second half of that first property, because its alternatives are themselves character classes, so expanding twice leaves only terminals.
>
> A character-class nonterminal may sit anywhere in a right-hand side without costing you right-linearity, because expanding it removes it. When you make the argument, say that you are expanding these three, then point at the shape.
>
> This is not a loophole. It is the difference between a name for a set of characters and a name for a structure. `<expr>` inside `<list>` is a structure. It can contain another `<list>`, so no amount of substitution ever removes it. That is why `<list>` needs a stack.

If your Part 0 productions do not have that shape, or you are not sure, you may use these as your reference versions for Part 2. Say in one line that you did, and which of yours you replaced. This costs you nothing: Part 0 was graded on the work you did there, and this is only so that Part 2 has something clean to reason about.

```ebnf
<digit>   ::= "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
<number> ::= [ "-" ] <digit> { <digit> } [ "." <digit> { <digit> } ]
<initial> ::= "a" | "b" | (* ... the rest of the letters ... *)
            | "+" | "-" | "*" | "/" | "<" | ">" | "=" | "?" | "!"
<subseq>  ::= <initial> | <digit>
<symbol>  ::= <initial> { <subseq> }
```

Expanded, those are right-linear; `<list>` is not, because `<expr>` has a `)` after it and can produce another `<list>`.

---

## Self-Check Before You Submit

- [ ] Both partners are named at the top of `grammars.md` (or `grammars.pdf`), or the file says "worked alone".
- [ ] Part 0 defines both `<number>` and `<symbol>` down to terminals, and your `<symbol>` accepts `+`, `<=`, and `null?` while rejecting `2x`.
- [ ] In your final grammar, every nonterminal on a right-hand side has its own production, and repetition and optionality use `{ }` and `[ ]`, not words like "one or more".
- [ ] Each of the three special forms derives the example given beside it in the skeleton.
- [ ] The derivation of `(* (+ 2 3) 4)` cites a production on every line, and its last line is the original expression.
- [ ] Three accepted and two rejected strings are checked against the productions by hand, and each rejection names the production that blocks it.
- [ ] The even-parity grammar generates the empty string, `0`, `11`, and `1001`, and generates neither `1` nor `10`.
- [ ] You said in one line what would go wrong if `<odd>` also had an `<empty>` alternative.
- [ ] Every Part 2 reason names a structural property and the memory that supplies it, rather than restating the level name.
- [ ] Your answers for `a^n b^n` and `a^n b^n c^n` say what each recognizer must remember and where.
- [ ] The three closing sentences are present, and the Reflection Prompts are answered.

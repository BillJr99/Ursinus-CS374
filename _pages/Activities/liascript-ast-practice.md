<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast-practice.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Abstract Syntax Trees: Practice and Going Further

This deck goes with the in-class [Abstract Syntax Trees](https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374/gh-pages/_pages/Activities/liascript-ast.md) slides.  Work through it after class, at your own pace: the code-reading notes for each model, the homework exercises, the Allison readings, and the reflection and further reading.

### Reading the Code

- Each node type is a `@dataclass`, so `BinOp('+', l, r)` gives you `.op`, `.left`, and `.right` by name rather than by index.  That is the only difference from a tuple, and it is why `repr` on a dataclass reads like the tree it represents.
- `pretty` is the **tree walk**, and it has the shape every later pass will have: one `case` per node type, a recursive call per child, and a base case at the leaves.  A function of this shape, one that visits every node and does one thing per node type, is called a visitor.  Printing, evaluating, type checking, and compiling are all this function with the body changed.
- The indentation argument passes down through the recursion instead of living in a global.  That keeps the walk reentrant, and later it is what makes an evaluator's environment behave correctly under nesting.
- `pretty` never sees parentheses or grammar nonterminals.  The parser consumed them and left no node behind.  Their whole effect survives as the shape of the tree that `pretty` prints.

### Reading the Code

- Each `print` became a `return`.  `pretty` walks the tree for its side effect; `evaluate` walks it for a value, and the value of a parent is built from the values of its children.
- The `BinOp` arm cannot apply the operator until both recursive calls have returned numbers.  The work happens after the children, which is a post-order walk, while `pretty` prints the parent first, which is pre-order.  Same walk, different moment for the work.
- The last arm raises instead of printing `Unknown`.  During development that is the safer choice: a node type with no handler stops the program instead of vanishing from the result.

### Reading the Code

- `fold` returns a tree, not a number.  That single difference turns a read-only analysis into a transformation, and a transformation is what a compiler pass does for a living.
- The line `l, r = fold(l), fold(r)` comes before the constant test.  Folding the children first is what makes one bottom-up pass enough: by the time `fold` examines the parent, its children are already as folded as they will get.
- The division guard refuses to fold `1 / 0`.  An optimizer must never turn a program that would have raised at runtime into one that fails at compile time, or the reverse.  Every optimization obeys this rule: preserve observable behavior.
- `Var` falls to `case _:` and comes back unchanged.  Anything the optimizer does not understand, it must leave alone.

> **Watch out!**  It is tempting to add algebraic rules like `x * 0 -> 0` or `x + 0 -> x`.  Be careful: `x * 0` is only `0` if evaluating `x` has no side effects and cannot raise.  In a language where `x` might be a function call, that rewrite changes what the program does.  Real optimizers gate these rules behind an effects analysis, which is why the safe fold above only touches subtrees that are already literal numbers.

## Exercises (Homework)

### Exercise 1: Parser Upgrade

Convert your expression parser from tuples to the node classes, and extend it to cover your statement forms (`Assign`/`Let`, `Print`, `While`, `Block`, `If`).  Demonstrate `pretty` on a three-statement program.

### Exercise 2: Round-Trip

Write `unparse(node)`, which produces valid source text from an AST.  Verify that `parse(unparse(parse(s)))` yields an identical tree for five inputs.  This round-trip test will live in your project test suite forever.

### Exercise 3: Tree Statistics

Write `count_nodes` and `depth` as tree walks.  Report both for three programs: a simple expression, a while loop, and a recursive function.  Which feature drives depth highest?

### Exercise 4: Constant Folding

Extend the `fold` function from Model 4 to handle:
- Boolean constant folding: `true and false -> false`, `true or x -> true`
- Dead code elimination: `if true { body1 } else { body2 }` -> `body1`
Test on at least 5 cases, including one where folding is NOT safe (a function call with side effects).

### Exercise 5: Python's ast Module

Run `import ast; print(ast.dump(ast.parse("2 + 3 * 4")))` in Python.  Compare Python's AST structure to what you built.  What nodes does Python use?  How does it handle operator precedence?

---

## Practice: Allison Readings 6.1 and 6.2

A postorder traversal of an expression tree visits nodes in which order?

[( )] Root, then left subtree, then right subtree
[( )] Left subtree, then root, then right subtree
[(X)] Left subtree, then right subtree, then root
[( )] Right subtree, then left subtree, then root

The postfix expression `3 4 + 5 *` evaluates to:

[( )] 23
[(X)] 35
[( )] 17
[( )] 32

In an expression tree for `a + b * c`, the root node contains:

[( )] `a`
[( )] `*`
[(X)] `+`
[( )] `b`

1.  *Tree construction.*  Build `ExprNode` trees for: (a) `2 + 3 * 4`, (b) `(2 + 3) * 4`, (c) `a - b + c` (left-associative).  For each, print all three notations and the numeric value (using `a=2, b=3, c=4`).

2.  *Postfix evaluator.*  Implement `eval_postfix(tokens)` using a stack: push numbers, and on each operator pop two operands, apply the operation, and push the result.  Verify that it matches `eval_tree` for both trees in Model 6.

3.  *Parse prefix.*  Write `from_prefix(tokens: list[str]) -> ExprNode`, which rebuilds a tree from a prefix token list (recursively: if the next token is an operator, read two subtrees; otherwise it is a leaf).  Test it with the round-trip `from_prefix(to_prefix(tree).split()) == tree` for both trees in Model 6.

4.  *Depth and balance.*  Write `tree_depth(node)` and `count_leaves(node)`.  For a perfectly balanced binary tree of depth $d$, what is the relationship between `count_leaves` and $d$?  Verify with a tree of depth 3.

5.  *AST for your language.*  Using the `ExprNode` structure as a template, design node classes for all constructs in your team's language (not only arithmetic).  Draw the tree for a `while` loop with a compound body.  What fields does each node type need?

---

## Reflection Prompt

The AST is the third representation of the same program (characters -> tokens -> tree).  Each one is closer to meaning and farther from what the programmer typed.  What is gained and what is honestly lost at each translation?  The tree is now the interface between the front end (lexer, parser) and the back end (evaluator, optimizer, compiler): what does this separation buy you as a language implementer?

---

## Further Reading

- **"Crafting Interpreters"**, Robert Nystrom, "Representing Code": our exact path, visualized
- **Python `ast` module**, `ast.dump(ast.parse("2+3*4"))`: meet a production AST
- **Douglas Thain.  "Introduction to Compilers and Language Design"**, Chapter 5
- **"Engineering a Compiler"**, Cooper & Torczon, Chapter 5: AST construction in a real compiler
- [From AST to Code: Visitors and Transpilers](https://www.billmongan.com/Ursinus-CS374/Tutorials/ASTToCode): expression-oriented design (conditionals as values, `let`-expressions, sequencing, short-circuit evaluation), the visitor pattern, and transpiling your AST to Python, JavaScript, and Haskell with source maps.  Transpilation is one of the Team Language Project's extension directions.
- [Building a Bytecode VM for Mini](https://www.billmongan.com/Ursinus-CS374/Tutorials/BytecodeVM): compiling your AST to instructions and running them on a virtual machine.

---

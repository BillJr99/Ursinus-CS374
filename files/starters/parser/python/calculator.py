"""CS374 Parser assignment: an LR(1) calculator in Parts 1 and 3.

Work through this file in Part 1 order, running each check from the assignment
page after you finish a function.  Leave the Part 3 sections until you reach
Part 3.
"""

import sys

from lexer import tokenize


# Part 1 uses this arithmetic grammar. Production 0 is the augmented start.
PRODUCTIONS = [
    ("S'", ["E"]),               # 0
    ("E",  ["E", "+", "T"]),     # 1
    ("E",  ["E", "-", "T"]),     # 2
    ("E",  ["T"]),               # 3
    ("T",  ["T", "*", "F"]),     # 4
    ("T",  ["T", "/", "F"]),     # 5
    ("T",  ["F"]),               # 6
    ("F",  ["(", "E", ")"]),     # 7
    ("F",  ["num"]),             # 8
    # ("A", ["id", "=", "A"]),   # 9, Part 3 only
    # ("A", ["E"]),              # 10, Part 3 only
    # ("F", ["id"]),             # 11, Part 3 only
]

# NONTERMINALS drives closure prediction and table construction.
NONTERMINALS = {"S'", "E", "T", "F"}

# The order build_states tries symbols, so that everyone gets the same state numbers.
SYMBOLS = ["E", "T", "F", "num", "+", "-", "*", "/", "(", ")"]


class ParseError(Exception):
    """Raised when the table has no action for a token."""

    def __init__(self, found, col):
        super().__init__(f"ParseError at col {col}: unexpected {found}")
        self.found = found
        self.col = col


# --- Items, FIRST, closure, and goto ----------------------------------------


def show_item(item):
    """Render (1, 1, "+") as "[E -> E . + T, +]"."""
    raise NotImplementedError("show_item")


def first_sets():
    """Return a dict from each non-terminal to the set of terminals that can begin it."""
    raise NotImplementedError("first_sets")


def lookaheads(beta, a, first):
    """The terminals that can follow a non-terminal, when beta and then a come after it."""
    raise NotImplementedError("lookaheads")


def closure(items):
    """Return a frozenset of the items plus every item the closure rule adds."""
    raise NotImplementedError("closure")


def goto(state, symbol):
    """Advance the dot past symbol in every item that allows it, and close the result."""
    raise NotImplementedError("goto")


# --- States and tables ------------------------------------------------------


def build_states():
    """Return (states, transitions): every reachable state, and each edge (i, symbol) -> j."""
    raise NotImplementedError("build_states")


def build_tables(states, transitions):
    """Return (action, goto_table, conflicts), read straight off the states."""
    raise NotImplementedError("build_tables")


# --- The driver: it computes on each reduction ------------------------------

# VARIABLES = {}

def reduce_value(p, v):
    """Return the value of production p's left side, given the values v of its right side."""
    if p == 1:              # E -> E + T
        return v[0] + v[2]
    if p == 3:              # E -> T
        return v[0]
    if p == 8:              # F -> num
        return int(v[0])
    raise NotImplementedError(f"production {p}")


def run(tokens, action, goto_table):
    """Run the shift-reduce parse from the tables, and return the calculator's answer."""
    raise NotImplementedError("run")


def calculate(text):
    """Build the tables for the current grammar and run them on one line."""
    states, transitions = build_states()
    action, goto_table, conflicts = build_tables(states, transitions)
    return run(tokenize(text), action, goto_table)


if __name__ == "__main__":
    print(calculate(sys.argv[1]))

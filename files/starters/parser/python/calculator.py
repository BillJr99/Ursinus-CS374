"""CS374 Parser assignment: an LR(1) calculator in Parts 1 and 3.

lexer.py is complete. Work through the Part 1 TODOs and their checks on the
assignment page before changing the grammar and reductions for Part 3.
"""

import sys

from lexer import tokenize


# Part 1 uses this arithmetic grammar. Production 0 is the augmented start.
# TODO 3.1.1 (Part 3): Change production 0 to start from A, then append the
# three variable productions from Step 3.1. Leave production numbers 1-8 alone.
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
# TODO 3.1.2 (Part 3): Add the new non-terminal to NONTERMINALS and append
# the symbols from Step 3.1 to SYMBOLS without reordering the old ones.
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
    # TODO 1.2: Unpack the tuple and look up the production. Insert the dot
    # into a copy of its right side so displaying an item leaves the grammar alone.
    raise NotImplementedError("show_item")


def first_sets():
    """Return a dict from each non-terminal to the set of terminals that can begin it."""
    # TODO 1.3: Start with an empty set for each non-terminal. Sweep the
    # productions, adding starters from each right side until no set grows.
    raise NotImplementedError("first_sets")


def lookaheads(beta, a, first):
    """The terminals that can follow a non-terminal, when beta and then a come after it."""
    # TODO 1.4.1: Use the three FIRST(beta a) cases from Step 1.4. Check
    # whether beta is empty before inspecting its first symbol.
    raise NotImplementedError("lookaheads")


def closure(items):
    """Return a frozenset of the items plus every item the closure rule adds."""
    # TODO 1.4.2: Compute FIRST before the loop. For each item whose dot is
    # before a non-terminal, collect its new (production, dot, lookahead) items
    # separately. Stop when the set gains no items, and return a frozenset.
    raise NotImplementedError("closure")


def goto(state, symbol):
    """Advance the dot past symbol in every item that allows it, and close the result."""
    # TODO 1.5: Advance only items whose next symbol matches. Carry their
    # lookaheads unchanged, then close the set of moved items.
    raise NotImplementedError("goto")


# --- States and tables ------------------------------------------------------

def build_states():
    """Return (states, transitions): every reachable state, and each edge (i, symbol) -> j."""
    # TODO 1.6: Explore from the closed start item. Visit states in discovery
    # order and try SYMBOLS in order. Number each nonempty item set once, and
    # record every nonempty transition, even if its destination is already known.
    raise NotImplementedError("build_states")


def build_tables(states, transitions):
    """Return (action, goto_table, conflicts), read straight off the states."""
    # TODO 1.7: Put terminal shifts and completed-item actions in ACTION;
    # put non-terminal edges in GOTO. When actions disagree in a cell, record
    # the conflict and keep the first action. Repeated identical actions are fine.
    raise NotImplementedError("build_tables")


# --- The driver: it computes on each reduction ------------------------------

# TODO 3.1.3 (Part 3): Add the symbol table here so names persist across
# calls to calculate, then use it in the new reduce_value cases below.
# VARIABLES = {}

def reduce_value(p, v):
    """Return the value of production p's left side, given the values v of its right side."""
    if p == 1:              # E -> E + T
        return v[0] + v[2]
    if p == 3:              # E -> T
        return v[0]
    if p == 8:              # F -> num
        return int(v[0])
    # TODO 1.8.1: Add productions 2, 4, 5, 6, and 7. Use each right side
    # to identify the operands or the value to pass through.
    # TODO 3.1.4 (Part 3): Add productions 9, 10, and 11. Store and return
    # the assignment value, pass through E, and look up a name, respectively.
    # If lookup fails, raise NameError with the missing name as in Step 3.1.
    raise NotImplementedError(f"production {p}")


def run(tokens, action, goto_table):
    """Run the shift-reduce parse from the tables, and return the calculator's answer."""
    # TODO 1.8.2: Start with state stack [0], an empty value stack, and the
    # first token. Use ACTION to choose a shift, reduction, accept, or ParseError.
    # Shift consumes a token. Reduce keeps the right-side values in order and
    # uses GOTO from the state exposed by the pops, without consuming a token.
    raise NotImplementedError("run")


def calculate(text):
    """Build the tables for the current grammar and run them on one line."""
    states, transitions = build_states()
    action, goto_table, conflicts = build_tables(states, transitions)
    return run(tokenize(text), action, goto_table)


if __name__ == "__main__":
    print(calculate(sys.argv[1]))

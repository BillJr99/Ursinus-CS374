"""scope_lab.py: the starter for the CS374 lab Environments and Scope.

You build one data structure: `Environment`, the scope table that maps names to
what they mean in nested scopes.  It is the table an interpreter needs to run a
program whose blocks open and close their own scopes.

Everything is written except three method bodies, each marked `TODO`:

    Environment.define, Environment.lookup, Environment.assign

Run the provided tests from this folder after each method you finish:

    python3 test_scope_lab.py            # all six tests
    python3 test_scope_lab.py --trace    # the tests, then the Step 1.4 trace program

The tests are numbered in the order you write the methods, so they turn from
FAIL to ok one at a time.  You never edit the test file.
"""

# ===========================================================================
# Errors (written for you)
# ===========================================================================

class LangError(Exception):
    """Base class for every language-level error (same shape as Interpreter Step 5a)."""

    def __init__(self, message, line=0, col=0):
        self.message = message
        self.line = line      # the evaluator fills these in later
        self.col = col
        super().__init__(str(self))

    def __str__(self):
        return f"line {self.line}, col {self.col}: {self.message}"


class LangNameError(LangError):
    """Raised when a name has no binding anywhere in the chain."""


# ===========================================================================
# The scope table
# ===========================================================================

class Environment:
    """One scope: a table of bindings plus a link to the enclosing scope.

    A binding maps a name to a value, such as ``{"x": 2}``.  Each `Environment`
    holds only its own block's bindings; `_parent` is the enclosing scope, or
    `None` at the top level.  The class never looks at what it stores, so the
    same table serves values here and types in a later assignment.
    """

    def __init__(self, parent=None):
        self._bindings = {}     # name -> value, for THIS scope only
        self._parent = parent   # the enclosing Environment, or None at top level

    def define(self, name, value):
        """Create ``name`` in THIS scope, shadowing any outer binding of the same name."""
        # TODO
        raise NotImplementedError("define")

    def lookup(self, name):
        """Return the value of the nearest binding of ``name``.

        Walk outward through the parent chain.  Raise `LangNameError` naming the
        variable when no scope in the chain binds it.
        """
        # TODO
        raise NotImplementedError("lookup")

    def assign(self, name, value):
        """Update the nearest binding of ``name``; never create a binding.

        Raise `LangNameError` naming the variable when no scope binds it.
        """
        # TODO
        raise NotImplementedError("assign")

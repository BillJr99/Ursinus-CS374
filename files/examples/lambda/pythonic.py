# pythonic.py: practical lambdas, comprehensions and friends.  Run: python3 pythonic.py
from functools import reduce

nums  = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
words = ["pear", "fig", "banana", "kiwi", "apple", "plum"]

print("=== Lambdas are anonymous functions ===")
square = lambda x: x * x
add    = lambda a, b: a + b
print("square(7)    =", square(7))
print("add(2, 3)    =", add(2, 3))
print("(lambda x: x + 1)(41) =", (lambda x: x + 1)(41), " (call it on the spot)")
print("curried add  =", (lambda a: lambda b: a + b)(2)(3), " (the calculus way: one argument at a time)")

print()
print("=== List comprehensions ===")
print("squares          =", [n * n for n in nums])
print("evens            =", [n for n in nums if n % 2 == 0])
print("odd squares      =", [n * n for n in nums if n % 2 == 1])
print("lengths          =", [len(w) for w in words])
print("upper, long only =", [w.upper() for w in words if len(w) > 4])
print("pairs (nested)   =", [(a, b) for a in (1, 2, 3) for b in "ab"])
print("flatten          =", [x for row in [[1, 2], [3], [4, 5]] for x in row])
print("if/else in expr  =", ["even" if n % 2 == 0 else "odd" for n in nums[:4]])

print()
print("=== map, filter, reduce with lambdas ===")
print("map     =", list(map(lambda n: n * n, nums)))
print("filter  =", list(filter(lambda n: n % 2 == 0, nums)))
print("reduce sum     =", reduce(lambda acc, n: acc + n, nums))
print("reduce product =", reduce(lambda acc, n: acc * n, nums[:5]))
print("reduce max     =", reduce(lambda a, b: a if a > b else b, nums))
print("map two lists  =", list(map(lambda a, b: a + b, [1, 2, 3], [10, 20, 30])))
print("pipeline       =", reduce(lambda acc, n: acc + n,
                                  map(lambda n: n * n, filter(lambda n: n % 2 == 0, nums))))
print("same, as a generator expression =", sum(n * n for n in nums if n % 2 == 0))

print()
print("=== sorted, min, max with key=lambda ===")
print("by length         =", sorted(words, key=lambda w: len(w)))
print("by length, then a-z =", sorted(words, key=lambda w: (len(w), w)))
print("longest first     =", sorted(words, key=lambda w: -len(w)))
print("reverse=True      =", sorted(words, key=lambda w: w[-1], reverse=True), " (by last letter)")
people = [("Ada", 36), ("Grace", 45), ("Alan", 41)]
print("people by age     =", sorted(people, key=lambda p: p[1]))
print("youngest          =", min(people, key=lambda p: p[1]))
print("longest word      =", max(words, key=lambda w: len(w)))

print()
print("=== any, all ===")
print("any even?         =", any(n % 2 == 0 for n in nums))
print("all positive?     =", all(n > 0 for n in nums))
print("all even?         =", all(n % 2 == 0 for n in nums))
print("any word has 'z'? =", any("z" in w for w in words))
print("empty any / all   =", any([]), all([]), " (all of nothing is True)")

print()
print("=== Dict and set comprehensions ===")
print("word -> length    =", {w: len(w) for w in words})
print("n -> n squared    =", {n: n * n for n in range(1, 6)})
print("swap keys/values  =", {v: k for k, v in {"a": 1, "b": 2}.items()})
print("set of lengths    =", sorted({len(w) for w in words}))
print("first letters     =", sorted({w[0] for w in words}))
print("group by length   =", {k: [w for w in words if len(w) == k] for k in sorted({len(w) for w in words})})
print("dict from zip     =", dict(zip(["x", "y", "z"], [1, 2, 3])))
print("enumerate         =", [(i, w) for i, w in enumerate(words[:3])])

print()
print("=== Gotchas ===")
fs = [lambda: i for i in range(3)]
print("late binding      =", [f() for f in fs], " (every lambda sees the final i)")
fs = [lambda i=i: i for i in range(3)]
print("default arg fixes =", [f() for f in fs], " (bind i at definition time)")
make_adder = lambda n: lambda x: x + n
add5 = make_adder(5)
print("closure adder     =", add5(10), " (make_adder returns a function: a closure)")
print("dispatch table    =", {op: f(6, 3) for op, f in {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
                                                      "*": lambda a, b: a * b, "/": lambda a, b: a / b}.items()})

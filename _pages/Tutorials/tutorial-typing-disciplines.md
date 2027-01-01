---
layout: textbook
permalink: /Tutorials/TypingDisciplines
title: "CS374: Typing Disciplines: Strong vs. Weak, Static vs. Dynamic, and Gradual Typing"

info:
  coursenum: CS374
  eyebrow: "Tutorial"
  numbering: false
  objectives:
    - To distinguish the static/dynamic axis (when types are checked) from the strong/weak axis (how strictly types are enforced)
    - To place real languages in the strong/weak by static/dynamic quadrant with concrete examples
    - To explain gradual typing and why mypy and TypeScript are unsound by design
    - To connect these disciplines to your interpreter's dynamic typing and Hindley-Milner type checking

readings:
  - rtitle: "mypy Documentation"
    rlink: "https://mypy.readthedocs.io/"
  - rtitle: "TypeScript Playground (try the examples live)"
    rlink: "https://www.typescriptlang.org/play"
  - rtitle: "Siek and Taha, Gradual Typing for Functional Languages (the founding paper)"
    rlink: "https://scholar.google.com/scholar?q=Gradual+Typing+for+Functional+Languages+Siek+Taha"

tags:
  - types
  - static-typing
  - dynamic-typing
  - gradual-typing
  - languages
---

# Typing Disciplines: Strong vs. Weak, Static vs. Dynamic, and Gradual Typing

This is the core companion for the **Type Systems** unit.  It separates two axes people confuse (when types are checked, and how strictly), places real languages on them, then covers **gradual typing** (mypy, TypeScript).  It connects to both type stories in your pipeline: the interpreter's dynamic typing and the static Hindley-Milner direction.

---

## Section 1: Two independent axes

[Walk through this tutorial's code, step by step](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain&tour=walkthrough#cs374-tutorial-typing-disciplines-2) <!-- code-viz walkthrough link -->

People say "strongly typed" to mean many things.  Untangle it into two *independent* questions:

- **Static vs. dynamic: *when* are types checked?**
  - **Static:** before the program runs (C, Java, Haskell, Rust, TypeScript).
  - **Dynamic:** as the program runs, when an operation is attempted (Python, Ruby, JavaScript, your CS374 interpreter).
- **Strong vs. weak: *how strictly* are type rules enforced?**
  - **Strong:** refuse nonsensical operations rather than silently coercing (Python raises on `"a" + 1`).
  - **Weak:** silently coerce or reinterpret values (C casts a pointer to an int; JavaScript makes `"a" + 1` the string `"a1"`).

These axes are independent; a language picks a point on *each*.

---

## Section 2: The quadrant

|                | **Static** (checked before running) | **Dynamic** (checked while running) |
|----------------|--------------------------------------|--------------------------------------|
| **Strong** (little/no silent coercion) | Haskell, Rust, Java (mostly), OCaml | **Python**, Ruby, Scheme, **your CS374 interpreter** |
| **Weak** (silent coercion / bit reinterpretation) | C, C++ (implicit conversions, casts) | JavaScript, PHP, Perl |

Worked contrasts to try:

- `"a" + 1`
  - **Python** (strong/dynamic): `TypeError` at runtime.
  - **Haskell** (strong/static): compile error.
  - **JavaScript** (weak/dynamic): `"a1"`, silent coercion.
  - **C** (weak/static): `'a' + 1` is `98`, because a `char` is a small int.
- Your **CS374 interpreter** deliberately sits in the *strong/dynamic* box: `SEMANTICS.md` says adding a string to a number raises a `LangTypeError` at evaluation time.  Stating that precisely is part of the Team Language Project.

> **Common misconception:** "static" does not imply "strong", and "dynamic" does not imply "weak."  C is static but weak; Python is dynamic but strong.  Keep the axes separate.

---

## Section 3: Where your pipeline lives

You have built (or will build) *both* type stories:

- The **tree-walking interpreter** enforces types **dynamically and strongly**: `"a" + 1` reaches evaluation and raises a positioned `LangTypeError`, per `SEMANTICS.md`.
- **Hindley-Milner checking** moves the *same* language to **static**: it rejects `"a" + 1` before evaluation and requires `if`/`while` conditions to be `Bool`, so it is stricter in places.  Adding it moves your language one column left.

---

## Section 4: Gradual typing, mypy and TypeScript

What if you want *both*: dynamic flexibility while prototyping and static guarantees where they matter?  **Gradual typing** (Siek and Taha, 2006) annotates some parts statically and leaves others dynamic.  A sound system inserts runtime checks at the boundary; popular tools such as mypy and TypeScript skip them.

- **mypy** adds gradual static typing to Python.  Unannotated functions are the dynamic type `Any` and pass silently; annotated code is checked (`--strict` reports every unannotated function).
- **TypeScript** does the same for JavaScript.

Try the same buggy snippet under both (this is the in-class compare):

<!-- run: id=cs374-tutorial-typing-disciplines-1 viz=show -->
```python
# Python + mypy
from typing import Any

def add(x: int, y: int) -> int:
    return x + y

add("a", 3)          # mypy: error: Argument 1 to "add" has incompatible type "str"
untyped: Any = []    # 'Any' opts out
untyped.foo()        # mypy: no error - Any silences the check
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-typing-disciplines-1) <!-- code-viz link -->

The `Any` must be written out.  A bare `untyped = []` gets no free pass: mypy (default and `--strict` alike) cannot infer the element type of an empty list, so it reports `Need type annotation for "untyped"` and then `"list[Any]" has no attribute "foo"`.

<!-- run: id=cs374-tutorial-typing-disciplines-9 viz=show -->
```typescript
// TypeScript
function add(x: number, y: number): number { return x + y; }
add("a", 3);              // tsc: error, string not assignable to number
const x: any = [];        // 'any' opts out
x.foo();                  // tsc: no error - 'any' silences the check
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-typing-disciplines-9) <!-- code-viz link -->

**mypy and TypeScript are *unsound* by design.** `Any` (mypy) and `any` (TypeScript) turn checking off, so a checked program can still fail at runtime.  They trade the airtight guarantee of Haskell for adoptability.  Your Hindley-Milner checker has no `Any` escape hatch, so it is sound for the fragment it covers.

---

## Section 5: Discussion prompts (POGIL)

1.  Place Go, Elixir, and Rust in the quadrant.  Where is each, and what evidence (a one-line program) puts it there?
2.  TypeScript compiles to JavaScript and then *erases* all types: the runtime has no type information.  What class of bug can therefore still occur at runtime despite a clean `tsc`?  How does that relate to `Any`?
3.  Your interpreter is strong/dynamic.  Name one program that runs to completion under it but is *rejected* by HM type checking.  Why is the checker stricter, and is that a bug or a feature?
4.  Weakly-typed C lets you reinterpret an `int`'s bits as a `float`.  Name one situation where that is useful and one where it is a catastrophe.

---

## Section 6: Structural vs. Nominal Typing

> **Intuition:** nominal hiring checks your official job title; structural hiring checks your skills.  Nominal typing decides compatibility by name, structural typing by shape, and Python's duck typing simply tries the work at runtime.

The axes above concern *when* and *how strictly* types are checked.  A separate question is how the system decides one type is *compatible* with another: given two classes with the same methods and no shared parent, should a function accepting one accept the other?  Two philosophies answer this.

**Nominal typing**: compatibility is determined by *name* (and explicit declaration).

<!-- run: id=cs374-tutorial-typing-disciplines-10 viz=show -->
```java
// Java: nominal
interface Drawable { void draw(); }
class Circle implements Drawable { public void draw() { ... } }
class Square { public void draw() { ... } }  // does NOT implement Drawable
// Square cannot be used where Drawable is expected, even though it has draw()
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-typing-disciplines-10) <!-- code-viz link -->

**Structural typing**: compatibility is determined by *shape* (do you have the right methods/fields?).

<!-- run: id=cs374-tutorial-typing-disciplines-11 viz=show -->
```typescript
// TypeScript: structural
interface Drawable { draw(): void; }
class Circle { draw() { console.log("circle"); } }
class Square { draw() { console.log("square"); } }
// Both Circle and Square satisfy Drawable - no explicit declaration needed
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-typing-disciplines-11) <!-- code-viz link -->

**Python's duck typing** is informal structural typing: "if it walks like a duck and quacks like a duck, it's a duck."

```python
class Circle:
    def draw(self):
        print("Drawing circle")

class Square:
    def draw(self):
        print("Drawing square")

def render(shape):
    shape.draw()   # works for anything with a draw() method

render(Circle())   # works
render(Square())   # works
render(42)         # AttributeError at runtime - "int has no attribute 'draw'"
```

### Protocols: structural typing made explicit

Python 3.8 added `Protocol` (PEP 544) so structural compatibility can be checked *statically* by tools such as mypy, or tested with `isinstance` using `@runtime_checkable`.  The classes below share no base class; they satisfy the protocol purely by having the right methods.

<!-- run: id=cs374-tutorial-typing-disciplines-2 viz=env -->
```python
from typing import Protocol, runtime_checkable
import math

@runtime_checkable
class Drawable(Protocol):
    def draw(self) -> str: ...
    def area(self) -> float: ...

# Neither class inherits from Drawable or from any shared base class.
# They satisfy the protocol purely by having the right methods.

class Circle:
    def __init__(self, r: float) -> None:
        self.r = r

    def draw(self) -> str:
        return f"Circle(r={self.r})"

    def area(self) -> float:
        return math.pi * self.r ** 2

class Square:
    def __init__(self, s: float) -> None:
        self.s = s

    def draw(self) -> str:
        return f"Square(s={self.s})"

    def area(self) -> float:
        return self.s ** 2

class Triangle:
    def __init__(self, base: float, height: float) -> None:
        self.base = base
        self.height = height

    def draw(self) -> str:
        return f"Triangle(base={self.base}, height={self.height})"

    def area(self) -> float:
        return 0.5 * self.base * self.height

# A class that is missing one required method - does NOT satisfy Drawable
class NotDrawable:
    def draw(self) -> str:
        return "I exist"
    # No area() method

def render_all(shapes: list[Drawable]) -> None:
    for shape in shapes:
        print(f"  {shape.draw():<35}  area={shape.area():.4f}")

shapes: list[Drawable] = [Circle(3.0), Square(4.0), Triangle(5.0, 6.0)]

print("=== Structural typing via Protocol ===")
render_all(shapes)

print("\n=== isinstance checks against Protocol ===")
for obj in [Circle(1.0), Square(2.0), NotDrawable(), "a string", 42]:
    result = isinstance(obj, Drawable)
    print(f"  {type(obj).__name__:<15} is Drawable: {result}")

# Nominal equivalent would require:
#   class Circle(Drawable): ...
# Instead, Python checks structure at the isinstance call.
print("\n=== MRO: no Drawable in the chain ===")
print(f"Circle MRO: {[c.__name__ for c in Circle.__mro__]}")
print(f"Square MRO: {[c.__name__ for c in Square.__mro__]}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-typing-disciplines-2) <!-- code-viz link -->

> **Watch out!** Duck typing is a runtime check; a `Protocol` with `@runtime_checkable` allows `isinstance`, but its main purpose is letting *static* tools like mypy verify structure before you run.

Questions to consider:

1.  In nominal typing, what makes a class a subtype of an interface?  In structural typing?
2.  What does duck typing's runtime trade-off cost compared with compile-time structural checks?
3.  Go interfaces are structural: what advantage for library designers, and what risk?
4.  `Circle` and `Square` do not inherit `Drawable`, yet `isinstance(circle, Drawable)` is `True`.  Why?
5.  In Java you would write `class Circle implements Drawable`.  What does that declaration cost, and what does Python's approach cost in return?
6.  `NotDrawable` has `draw` but not `area`.  What does `isinstance` report, and what does that show about Protocol granularity?
7.  `...` and `pass` both stand for a body.  What is the difference, and when use each?

---

## Section 7: Type Erasure

> **Intuition:** Java generics arrived in Java 5; erasing the type parameters keeps old JVMs and non-generic libraries working.  The compiler checks the types, then throws them away to a single `List` class.  C++ takes the opposite approach (monomorphization), generating a specialized copy for each instantiation.

When generic types are compiled, the type parameter often disappears.  This is **type erasure**.

### Java: erasure at compile time

<!-- run: id=cs374-tutorial-typing-disciplines-12 viz=show -->
```java
// Source code - parameterized
List<String> names = new ArrayList<>();
names.add("Alice");
String s = names.get(0);   // compiler inserts cast

// After erasure - what the JVM actually runs
List names = new ArrayList();
names.add("Alice");
String s = (String) names.get(0);   // explicit cast inserted by compiler
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-typing-disciplines-12) <!-- code-viz link -->

At runtime, `List<String>` and `List<Integer>` are the **same** class.  You cannot write `names instanceof List<String>`.

### C++: monomorphization (no erasure)

<!-- run: id=cs374-tutorial-typing-disciplines-13 viz=show -->
```cpp
template<typename T>
T max_val(T a, T b) { return a > b ? a : b; }

// Compiler generates TWO separate functions:
int    max_val(int a,    int b);     // for int
double max_val(double a, double b);  // for double
```
[Explain this example](https://billjr99.github.io/Ursinus-CS374/viz/?mode=explain#cs374-tutorial-typing-disciplines-13) <!-- code-viz link -->

Nothing is erased here: the generic template itself does not appear in the compiled program, but each instantiation becomes a fully typed, specialized function that keeps its concrete types.

### Python: no runtime generics at all

<!-- run: id=cs374-tutorial-typing-disciplines-3 viz=env -->
```python
from typing import get_type_hints, List

def first(items: List[int]) -> int:
    return items[0]

# What survives to runtime?
print(get_type_hints(first))
# {'items': list[int], 'return': <class 'int'>}
# The annotation IS accessible via get_type_hints, but...

xs: List[int] = [1, 2, 3]
xs.append("oops")   # no runtime error - list doesn't check element types
print(xs)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-typing-disciplines-3) <!-- code-viz link -->

### C++ `std::function` as type erasure

`std::function<void(int)>` stores *any callable* with the right signature; the concrete type is erased and only the interface survives.  This is the **type erasure design pattern**.

Questions to consider:

1.  In Java, why can't you write `new T()` or `new T[10]` inside a generic method?
2.  C++ monomorphization makes 10 instantiations produce 10 copies.  What is the trade-off versus Java's erasure?
3.  Python's `list` forgets its annotation at runtime.  What practical problem does that cause if you rely on hints?
4.  The C++ `std::function` pattern costs heap allocation and an indirect call.  When is that cost worth paying?

### Try it: exercises

These exercises span this section and Section 6; run them in Python 3.10+.

**Exercise 1.**  In Python, write a function that deliberately breaks the type hint contract and confirm that Python does NOT raise a runtime error:

<!-- run: id=cs374-tutorial-typing-disciplines-4 viz=env -->
```python
def multiply(x: int, y: int) -> int:
    return x * y

# Call it with strings and observe
result = multiply("ha", 3)
print(result)
print(type(result))
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-typing-disciplines-4) <!-- code-viz link -->

**Exercise 2.**  Demonstrate Python's strong typing by showing three operations that *do* raise `TypeError`, and three that succeed after explicit conversion:

```python
# Three TypeError examples
# Three explicit conversion examples

```

**Exercise 3.**  Implement a `Sizeable` Protocol and two classes that satisfy it structurally (without inheriting from it).  Verify with `isinstance`:

```python
from typing import Protocol, runtime_checkable

# Your solution here

```

**Exercise 4.**  Use `get_type_hints` to inspect the annotations of a function with several parameters, then add a value of the wrong type to a typed list and confirm no runtime error:

<!-- run: id=cs374-tutorial-typing-disciplines-5 viz=env -->
```python
from typing import get_type_hints, List

def process(items: List[str], count: int) -> bool:
    return len(items) == count

print(get_type_hints(process))
items: List[str] = ["a", "b"]
items.append(99)   # wrong type - does Python complain?
print(items)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-typing-disciplines-5) <!-- code-viz link -->

**Exercise 5.**  Write a `TypedStack` class that enforces element type at runtime (unlike Python's built-in `list`).  Use `__init__(self, element_type)` and raise `TypeError` on a bad `push`:

```python
# Your solution here

```

---

## Section 8: Algebraic Data Types: Product and Sum Types

This section is background for the Team Language Project's **"Pattern Matching over Algebraic Data Types"** extension.

Many values come in distinct shapes: a payment is a card charge *or* a bank transfer *or* cash, never all three.  **Algebraic data types** encode that "one of these shapes" constraint in the type, so the checker can flag a forgotten case.

> **Watch out! Sum types encode exclusivity.** `Union[Circle, Rectangle, Triangle]` means *exactly one* at any moment, which is what makes exhaustive matching possible: handle all three and the checker can confirm completeness.  Rust (`enum`), Haskell and Kotlin (`sealed class`) enforce this at compile time; Python's `Union` relies on the programmer and a static checker.

ADTs come in two flavors:

- A **product type** requires *all* fields at once: `Circle(radius=5.0)` cannot be partial.
- A **sum type** (variant, union) holds *exactly one* alternative: `Shape` is a `Circle` **or** `Rectangle` **or** `Triangle`, never two.

Python's `dataclass` gives product types and `Union` gives sum types.

<!-- run: id=cs374-tutorial-typing-disciplines-6 viz=env -->
```python
from dataclasses import dataclass
from typing import Union
import math

# Product types: every field is required simultaneously
@dataclass
class Circle:
    radius: float

@dataclass
class Rectangle:
    width: float
    height: float

@dataclass
class Triangle:
    base: float
    height: float

# Sum type: a Shape is exactly ONE of the three alternatives
Shape = Union[Circle, Rectangle, Triangle]

def area(shape: Shape) -> float:
    """Pattern-match on the shape's runtime type."""
    if isinstance(shape, Circle):
        return math.pi * shape.radius ** 2
    elif isinstance(shape, Rectangle):
        return shape.width * shape.height
    elif isinstance(shape, Triangle):
        return 0.5 * shape.base * shape.height
    else:
        raise ValueError(f"Unknown shape type: {type(shape).__name__}")

def perimeter(shape: Shape) -> float:
    if isinstance(shape, Circle):
        return 2 * math.pi * shape.radius
    elif isinstance(shape, Rectangle):
        return 2 * (shape.width + shape.height)
    elif isinstance(shape, Triangle):
        # For a right triangle with given base and height
        hyp = math.sqrt(shape.base ** 2 + shape.height ** 2)
        return shape.base + shape.height + hyp
    else:
        raise ValueError(f"Unknown shape type: {type(shape).__name__}")

shapes: list[Shape] = [
    Circle(5.0),
    Rectangle(3.0, 4.0),
    Triangle(6.0, 8.0),
]

print(f"{'Shape':<25} {'Area':>10} {'Perimeter':>12}")
print("-" * 50)
for s in shapes:
    name = type(s).__name__
    print(f"{name:<25} {area(s):>10.4f} {perimeter(s):>12.4f}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-typing-disciplines-6) <!-- code-viz link -->

Questions to consider:

1.  Why is `Circle` a **product type**, and what constraint does that put on construction?
2.  Why is `Shape` a **sum type**?  How many variants can one `Shape` hold?
3.  Add a `Pentagon` variant but forget the `area()` branch: what does Python do, and how would a sealed sum type stop it at compile time?
4.  Should `area` keep its `else: raise ValueError`?  What does it say about the gap between Python's runtime and its annotations?
5.  Dataclasses generate `__eq__` and `__repr__`.  What other operations could a language derive from a product type?

---

## Section 9: Gradual Typing in Depth: Consistency and Blame

Section 4 introduced gradual typing as it appears in mypy and TypeScript.  This section goes one level deeper: the **consistency relation** that replaces type equality, and the **blame calculus** that assigns a runtime failure to the boundary that broke its promise.

### A mini type checker built on the consistency relation

Ordinary type equality is strict.  **Consistency** (written `~`) relaxes it with `Any`, which is compatible with everything; the catch is that this breaks transitivity, and that gap is where runtime failures live.

`Int ~ Int`, `Any ~ Int` and `Int ~ Any` hold; `Int ~ Str` is **false**: no runtime value is both an integer and a string.

Formally:

```
t ~ t             (reflexivity)
Any ~ t           (Any is consistent with everything)
t ~ Any           (symmetric)
```

This relation is **not transitive**: `Int ~ Any` and `Any ~ Str` are both true, but `Int ~ Str` is false.  That gap is precisely where runtime failures live, and where the blame calculus (below) must assign responsibility.

The code below implements a bi-directional type checker for a small expression language using `consistent` as its compatibility predicate.

<!-- run: id=cs374-tutorial-typing-disciplines-7 viz=env -->
```python
from dataclasses import dataclass
from typing import Any, Dict

# Types in our mini language
INT  = "Int"
BOOL = "Bool"
STR  = "Str"
DYN  = "Any"  # the gradual type -- compatible with everything

def consistent(t1, t2):
    """Two types are consistent if one is Any or they are equal."""
    return t1 == DYN or t2 == DYN or t1 == t2

# AST nodes
@dataclass
class Lit:    value: Any; ty: str
@dataclass
class Var:    name: str
@dataclass
class Add:    left: Any; right: Any
@dataclass
class Eq:     left: Any; right: Any
@dataclass
class If:     cond: Any; then_: Any; else_: Any
@dataclass
class Ann:    expr: Any; ty: str   # explicit annotation: (expr : ty)

Env = Dict[str, str]  # variable -> type

def infer(expr, env: Env) -> str:
    if isinstance(expr, Lit):
        return expr.ty
    if isinstance(expr, Var):
        return env.get(expr.name, DYN)   # unannotated vars have type Any
    if isinstance(expr, Ann):
        t = infer(expr.expr, env)
        if not consistent(t, expr.ty):
            raise TypeError(f"Annotation mismatch: got {t}, expected {expr.ty}")
        return expr.ty
    if isinstance(expr, Add):
        t1, t2 = infer(expr.left, env), infer(expr.right, env)
        if not consistent(t1, INT) or not consistent(t2, INT):
            raise TypeError(f"Add requires Int, got {t1} + {t2}")
        return INT
    if isinstance(expr, Eq):
        t1, t2 = infer(expr.left, env), infer(expr.right, env)
        if not consistent(t1, t2):
            raise TypeError(f"Eq: {t1} vs {t2}")
        return BOOL
    if isinstance(expr, If):
        tc = infer(expr.cond, env)
        if not consistent(tc, BOOL):
            raise TypeError(f"If cond must be Bool, got {tc}")
        t1 = infer(expr.then_, env)
        t2 = infer(expr.else_, env)
        if consistent(t1, t2): return t1 if t1 != DYN else t2
        raise TypeError(f"If branches: {t1} vs {t2}")
    raise ValueError(f"Unknown: {expr}")

env = {"x": INT, "name": STR}

# Well-typed programs
print(infer(Add(Var("x"), Lit(1, INT)), env))   # Int
print(infer(Eq(Var("x"), Lit(0, INT)), env))    # Bool

# Gradual: untyped var y has type Any -- consistent with everything
print(infer(Add(Var("y"), Lit(1, INT)), env))   # Int (Any + Int is OK)

# Explicit annotation accepted
print(infer(Ann(Var("x"), INT), env))           # Int

# Type error caught statically
try:
    print(infer(Add(Var("name"), Lit(1, INT)), env))
except TypeError as e:
    print(f"Type error: {e}")
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-typing-disciplines-7) <!-- code-viz link -->

> **Watch out!** Consistency is **not** subtyping: `Any` is consistent with `Int` but not a subtype of it.  Subtyping is containment; consistency is compatibility.

Questions to consider:

1.  What does `consistent(DYN, INT)` return, and why?
2.  `(Any + Int) -> Int` accepts adding an unannotated value and returns `Int`.  Is that **sound** if the `Any` value is a `Str` at runtime?
3.  Draw the consistency arrows among `INT`, `DYN` and `STR`.  Why does `DYN` being consistent with everything break transitivity?
4.  What does the checker guarantee when no `DYN` remains, and how do unannotated variables weaken it?

### The blame calculus: who gets the error?

When a gradually typed program fails at runtime, the system must say **which boundary** was violated.  The **blame calculus** (Wadler and Findler, 2009) labels each boundary so a failed runtime cast names the site that made the broken promise, not the function body that happened to discover it.

Typed and untyped code exchange values through a **cast** inserted at their boundary.  If the cast fails, blame goes to that boundary's label.  TypeScript and mypy **erase** types (Section 7), so they do not enforce blame at runtime; the calculus is a model for assigning responsibility.

<!-- run: id=cs374-tutorial-typing-disciplines-8 viz=env -->
```python
class Proxy:
    """A proxy wraps a dynamic value and tracks where it came from."""
    def __init__(self, value, expected_type, blame_label):
        self.value = value
        self.expected_type = expected_type
        self.blame_label = blame_label

    def force(self):
        """Check the type when the value is actually used."""
        type_map = {int: "Int", str: "Str", bool: "Bool"}
        actual = type_map.get(type(self.value), "Unknown")
        if actual != self.expected_type:
            raise RuntimeError(
                f"Blame: {self.blame_label} -- "
                f"expected {self.expected_type}, got {actual}"
            )
        return self.value

# Simulating: typed function f: Int -> Int called with dynamic argument
def f_typed(x_proxy):
    x = x_proxy.force()   # blame fires HERE if x is not Int
    return x + 1

# Good: calling f with an actual int wrapped as a proxy
good_arg = Proxy(42, "Int", "call-site:line-10")
print(f_typed(good_arg))  # 43

# Bad: calling f with a string (common when dynamic code calls typed code)
bad_arg = Proxy("hello", "Int", "call-site:line-15")
try:
    print(f_typed(bad_arg))
except RuntimeError as e:
    print(e)

# Demonstrate: blame label identifies the boundary, not the function body
def g_typed(x_proxy):
    # g does more work before using x
    intermediate = 100
    x = x_proxy.force()
    return x + intermediate

bad_for_g = Proxy(3.14, "Int", "untyped-module:line-42")
try:
    print(g_typed(bad_for_g))
except RuntimeError as e:
    print(e)
```
[Visualize this example](https://billjr99.github.io/Ursinus-CS374/viz/#cs374-tutorial-typing-disciplines-8) <!-- code-viz link -->

Questions to consider:

1.  Without blame tracking, `f_typed` calling `int(x)` would raise `ValueError` inside the function.  Why is the **call site** more useful than the body line?
2.  A TypeScript `(n: number) => number` called from JavaScript with a string: what happens, and does blame apply after erasure?
3.  Typed `f` called from untyped code: should blame go to caller or callee?  Use "blame the party that broke its promise."
4.  The `Proxy` tracks one `blame_label`.  How would you track a **chain** across several boundaries?

### Try it: exercises

**Exercise 1: Extend the mini checker with `Let`.**  Add `Let(name, ty, val, body)` to `infer`: infer `val`; check it against `ty` when `ty` is not `None`; bind `name` to `ty` (or `DYN`); infer `body`.  Write one passing and one failing case.

**Exercise 2: Non-transitivity and blame chains.**  Build a typed module A, an untyped B, a typed C, and a value flowing A -> B -> C.  Describe the check at each boundary and why non-transitivity lets B -> C fail after A -> B passed.

---

## Reference

- [mypy documentation](https://mypy.readthedocs.io/) and [TypeScript Playground](https://www.typescriptlang.org/play)
- Siek & Taha, "Gradual Typing for Functional Languages" (2006): the founding paper
- Wadler & Findler, "Well-Typed Programs Can't Be Blamed" (2009): the blame calculus behind Section 9
- Typed Racket: a production gradually-typed language that does insert runtime checks at boundaries, giving you actual blame semantics
- TypeScript's `unknown` vs `any`: a real-world version of Section 9's `DYN` type, with `unknown` requiring an explicit narrowing check before use
- Your own `SEMANTICS.md` (dynamic rules) and `TYPES.md` (static rules)

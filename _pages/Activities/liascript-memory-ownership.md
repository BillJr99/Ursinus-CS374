<!--
author:   William Mongan
language: en
narrator: US English Male

comment: Render with https://www.billmongan.com/LiaScript/?https://raw.githubusercontent.com/BillJr99/Ursinus-CS374-Fall2026/gh-pages/_pages/Activities/liascript-memory-ownership.md

import: https://raw.githubusercontent.com/liascript/CodeRunner/master/README.md

link:   https://cdn.jsdelivr.net/gh/BillJr99/Ursinus-Boilerplate-Assets@main/css/liascript-custom.css?v=2025-08-23-4
        https://fonts.googleapis.com/css2?family=Lexend+Deca&display=swap

-->

# Memory Management: Ownership in Rust and Smart Pointers in C++

Let's start with a three-line bug.  Take a reference to the first element of a vector, add one more element, then print the reference:

```cpp
int& first = v[0];
v.push_back(4);
std::cout << first;
```

If the vector's buffer is full, `push_back` moves the elements to a bigger buffer and frees the old one, so `first` now points into freed memory.  C++ compiles this without a warning.  Rust refuses to compile the same program, and its error message points at the line where the conflict starts.  Today we look at how each language decides when to free memory, and at which mistakes each one catches before the program runs.

## Learning Goals

By the end of this activity, you will be able to:

- Explain Rust's ownership rules (one owner, moves, and drop at the end of scope) and predict when a value is freed
- Read a borrow checker error, say which rule the program broke, and fix the program
- Choose among `Box`, `Rc`, `RefCell`, and `Weak` in Rust, and among `std::unique_ptr`, `std::shared_ptr`, and `std::weak_ptr` in C++
- Show with destructor output that a reference-counted cycle leaks, and break the cycle with a weak pointer
- Use AddressSanitizer to catch a use-after-free that the C++ compiler accepted
- Compare what Rust checks at compile time with what C++ leaves to run time or to convention, and connect both to garbage collection and reference counting

> **Before You Begin**
>
> This activity builds on the [Garbage Collection tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/GarbageCollection) (reference counting and mark-and-sweep) and on Part 2 of [Advanced C++](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/AdvancedCpp) (RAII and smart pointers).  You should be comfortable with:
>
> - The difference between the stack and the heap
> - What a pointer and a reference are in C or C++
> - Reference counting: an object is freed when its count drops to zero
>
> You do not need to know Rust.  Every Rust program here is short, and each one is explained line by line.

---

## Directions and Group Roles

Work in your POGIL team with your rotated roles (**Manager**, **Recorder**, **Presenter**, **Reflector**).  Before you read each output block, predict the output in writing: which lines print, and in what order.  The order of the "drop" and "destroy" lines is where most predictions go wrong, so compare yours carefully.  The Recorder posts your answers to the Class Activity Questions discussion board, and the Presenter reports out wherever your team disagreed.

Every program in this deck is in the course repository under [files/examples/memory/](https://github.com/BillJr99/Ursinus-CS374-Fall2026/tree/gh-pages/files/examples/memory).  Each output shown here is the real output of that file, built with `rustc 1.100.1 (20ddd0171 2026-11-25)` and `g++ (Debian 14.2.0-19) 14.2.0`.  Addresses and process ids change from run to run.  The outputs were made in the C locale; under a UTF-8 locale, `g++` prints curly quotes where they show straight ones.

---

## Key Concepts

| Term | Plain-English meaning | Where it shows up today |
|------|-----------------------|-------------------------|
| **Owner** | The one variable responsible for freeing a value | Rust: every value has exactly one |
| **Move** | Handing ownership to another variable; the old one can no longer be used | Rust `let b = a;`, C++ `std::move` |
| **Borrow** | A reference that uses a value without owning it | Rust `&T` (shared) and `&mut T` (exclusive) |
| **Lifetime** | The stretch of code during which a reference is valid | Rust `'a` annotations |
| **Drop / destructor** | The code that runs when a value is freed | Rust `Drop`, C++ `~T()` |
| **RAII** | Acquire a resource in a constructor and release it in the destructor | C++, and every Rust type |
| **Reference count** | How many owners share a value; freed at zero | Rust `Rc`, C++ `shared_ptr` |
| **Weak pointer** | A pointer that does not count as an owner | Rust `Weak`, C++ `weak_ptr` |
| **Use-after-free** | Reading memory after it was freed | Rejected by Rust; caught at run time in C++ by AddressSanitizer |

---

# Part I: Three Answers to "When Do We Free It?"

## 1.  Manual, Collected, or Owned

Every language that allocates on the heap has to decide who frees the memory, and when.  There are three main answers:

| Approach | Who frees memory | When the mistake shows up | Examples |
|----------|------------------|---------------------------|----------|
| **Manual** | The programmer calls `free` or `delete` | At run time, if at all (crash, corruption, or a silent leak) | C, older C++ |
| **Garbage collection** | The runtime, by tracing what is still reachable or by counting references | No use-after-free is possible; the cost is pauses and memory overhead | Python, Java, Scheme, JavaScript |
| **Ownership** | The compiler inserts the free at the end of the owner's scope | At compile time: the program does not build | Rust (and C++ smart pointers, by convention) |

The Garbage Collection tutorial built the second row: a reference-counting heap and a mark-and-sweep collector.  Today we work through the third row.  Rust enforces ownership in its type system.  Modern C++ offers the same tools as library types (`unique_ptr` and `shared_ptr`), but nothing stops you from using a raw pointer alongside them.

> **CTQ 1.1** Python uses reference counting plus a cycle detector.  From the tutorial, what kind of garbage does plain reference counting fail to free?  Keep your answer; Sections 6 and 11 come back to it.

---

# Part II: Rust

## 2.  Ownership and Moves

Rust has three rules:

1. Each value has exactly one owner.
2. When the owner goes out of scope, the value is dropped (freed).
3. Assigning a heap value, or passing it to a function, **moves** it: the new variable becomes the owner, and the old one can no longer be used.

`String` owns a heap buffer, so `let b = a;` moves it.  An `i32` lives entirely on the stack and is `Copy`, so assigning it copies the bits and both variables stay usable.

```rust
// ownership.rs: every value has exactly one owner, and assignment MOVES a heap value.
// Build and run: rustc ownership.rs && ./ownership

fn take(s: String) -> usize {
    // `s` owns the string now; it is freed when this function returns.
    s.len()
}

fn take_and_give_back(s: String) -> String {
    s // ownership moves back out to the caller
}

fn main() {
    let a = String::from("lambda");
    let b = a; // MOVE: `b` owns the heap buffer; `a` is no longer usable
    println!("b = {}", b);
    // println!("{}", a);  // error[E0382]: borrow of moved value: `a`

    let c = b.clone(); // CLONE: a second, independent heap buffer
    println!("b = {}, c = {}", b, c);

    let n = take(c); // `c` moves into `take`, which frees it
    println!("take(c) returned {}", n);

    let d = take_and_give_back(b); // `b` moves in, and back out as `d`
    println!("d = {}", d);

    let x = 5; // i32 is Copy: assignment copies the bits, nothing moves
    let y = x;
    println!("x = {}, y = {} (both still usable: i32 is Copy)", x, y);
}
```

Output:

```text
b = lambda
b = lambda, c = lambda
take(c) returned 6
d = lambda
x = 5, y = 5 (both still usable: i32 is Copy)
```

> **CTQ 2.1** Un-comment the line `println!("{}", a);`.  Which rule does it break?  Why would C++ accept the matching code with a `std::string` (copy) or with `std::move` (a moved-from string that is still usable but unspecified)?

> **CTQ 2.2** After `let n = take(c);`, who freed the string that `c` used to own, and on which line?

## 3.  Borrowing and the Borrow Checker

Moving a value into every function that only needs to read it would be tedious, so Rust lets you **borrow** it instead.  A borrow is a reference that does not own the value.  The borrow checker enforces one rule:

> At any moment, a value may have **either** any number of shared references (`&T`) **or** exactly one mutable reference (`&mut T`), but not both.

This is the bug from the top of the deck, written in Rust:

```rust
// borrow_error.rs: this program does NOT compile.  The borrow checker rejects it.
// Build: rustc borrow_error.rs   (expect error[E0502])

fn main() {
    let mut v = vec![1, 2, 3];
    let first = &v[0]; // shared borrow of v starts here
    v.push(4);         // mutable borrow of v while `first` is still alive
    println!("first = {}", first); // ...and the shared borrow is used here
}
```

`rustc borrow_error.rs` refuses to build it:

```text
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
 --> rust/borrow_error.rs:7:5
  |
6 |     let first = &v[0]; // shared borrow of v starts here
  |                  - immutable borrow occurs here
7 |     v.push(4);         // mutable borrow of v while `first` is still alive
  |     ^^^^^^^^^ mutable borrow occurs here
8 |     println!("first = {}", first); // ...and the shared borrow is used here
  |                            ----- immutable borrow later used here

error: aborting due to 1 previous error

For more information about this error, try `rustc --explain E0502`.
```

The error names all three lines: where the shared borrow starts (`&v[0]`), where the mutable borrow conflicts with it (`v.push(4)`, because `push` takes `&mut self`), and where the shared borrow is still in use (`first`).  The compiler cannot know whether `push` will reallocate, so it rejects every program in which it might.

There are two common fixes.  Either finish with the shared borrow before the mutable one starts, or copy the value out so that nothing borrows the vector:

```rust
// borrow_fixed.rs: two ways to satisfy the borrow checker.
// Build and run: rustc borrow_fixed.rs && ./borrow_fixed

fn total(v: &Vec<i32>) -> i32 {
    // shared borrow (&): read only, any number at once
    v.iter().sum()
}

fn append(v: &mut Vec<i32>, x: i32) {
    // mutable borrow (&mut): exactly one at a time, and no shared borrows alongside it
    v.push(x);
}

fn main() {
    let mut v = vec![1, 2, 3];

    // Fix 1: finish using the shared borrow before the mutable one starts.
    let first = &v[0];
    println!("first = {}", first); // last use of `first`: its borrow ends here
    v.push(4);

    // Fix 2: copy the value out, so nothing borrows v at all.
    let first_copy = v[0]; // i32 is Copy
    v.push(5);
    println!("first_copy = {}", first_copy);

    append(&mut v, 6);
    println!("v = {:?}, total = {}", v, total(&v));
}
```

```text
first = 1
first_copy = 1
v = [1, 2, 3, 4, 5, 6], total = 21
```

The first fix compiles because a borrow ends at its last use, not at the end of the block.

> **CTQ 3.1** In `borrow_fixed.rs`, move the line `println!("first = {}", first);` below `v.push(4);`.  Predict the error number before you compile it.

> **CTQ 3.2** `total` takes `&Vec<i32>` and `append` takes `&mut Vec<i32>`.  Why can `main` call `total(&v)` inside the same `println!` that also reads `v`, but could not call `append(&mut v, 7)` there?

## 4.  Lifetimes

A reference must never outlive the value it points to.  Most of the time, the compiler works this out without any help from you:

```rust
// lifetime_error.rs: this program does NOT compile.  A reference may not outlive its value.
// Build: rustc lifetime_error.rs   (expect error[E0597])

fn main() {
    let r;
    {
        let s = String::from("inner");
        r = &s; // r borrows s ...
    }           // ... but s is dropped here
    println!("r = {}", r); // so r would dangle
}
```

```text
error[E0597]: `s` does not live long enough
  --> rust/lifetime_error.rs:8:13
   |
 7 |         let s = String::from("inner");
   |             - binding `s` declared here
 8 |         r = &s; // r borrows s ...
   |             ^^ borrowed value does not live long enough
 9 |     }           // ... but s is dropped here
   |     - `s` dropped here while still borrowed
10 |     println!("r = {}", r); // so r would dangle
   |                        - borrow later used here

error: aborting due to 1 previous error

For more information about this error, try `rustc --explain E0597`.
```

When a function returns a reference, its signature has to say which input the result borrows from, and a **lifetime parameter** says it.  In `longest<'a>`, the result is valid only as long as both `x` and `y` are:

```rust
// lifetimes.rs: a lifetime parameter states how long a returned reference is valid.
// Build and run: rustc lifetimes.rs && ./lifetimes

// The result borrows from x or from y, so it may live only as long as BOTH do.
fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() >= y.len() { x } else { y }
}

fn main() {
    let a = String::from("ownership");
    let result;
    {
        let b = String::from("borrow");
        result = longest(&a, &b);
        println!("longest = {}", result); // fine: a and b are both alive
    }
    // println!("{}", result); // error[E0597]: `b` does not live long enough
    println!("a is still owned here: {}", a);
}
```

```text
longest = ownership
a is still owned here: ownership
```

> **CTQ 4.1** Lifetimes are part of the type, and the compiler erases them before the program runs.  Which phase of our interpreter pipeline (lexer, parser, checker, evaluator) does the borrow checker belong to?

## 5.  Box, Rc, and RefCell

Sometimes one owner is not enough.  Rust provides three library types for those cases:

- **`Box<T>`**: one owner, with the value on the heap.  A recursive type such as a linked list needs it, because otherwise its size would be infinite.
- **`Rc<T>`**: several owners that share one value.  `Rc::clone` copies the pointer and increments a **strong count**; the value is dropped when the count reaches zero.  This is the reference counting from the Garbage Collection tutorial, added only where you ask for it.
- **`RefCell<T>`**: lets you mutate a value through a shared reference.  It enforces the borrow rule from Section 3 **at run time**: a second, conflicting borrow fails while the program runs instead of when it compiles.

```rust
// box_rc_refcell.rs: Box (one owner, on the heap), Rc (shared owners, counted),
// RefCell (borrow rules checked at run time instead of compile time).
// Build and run: rustc box_rc_refcell.rs && ./box_rc_refcell

use std::cell::RefCell;
use std::rc::Rc;

// A recursive type needs Box: without it, List would have infinite size.
#[derive(Debug)]
enum List {
    Cons(i32, Box<List>),
    Nil,
}
use List::{Cons, Nil};

fn sum(l: &List) -> i32 {
    match l {
        Cons(x, rest) => x + sum(rest),
        Nil => 0,
    }
}

fn main() {
    // Box: a single owner of a heap value.
    let list = Cons(1, Box::new(Cons(2, Box::new(Cons(3, Box::new(Nil))))));
    println!("list = {:?}, sum = {}", list, sum(&list));

    // Rc: several owners; the value is freed when the strong count reaches 0.
    let shared = Rc::new(String::from("shared text"));
    println!("count after new        = {}", Rc::strong_count(&shared));
    let a = Rc::clone(&shared); // copies the pointer, increments the count
    println!("count after clone a    = {}", Rc::strong_count(&shared));
    {
        let b = Rc::clone(&shared);
        println!("count after clone b    = {} ({})", Rc::strong_count(&shared), b);
    } // b dropped here
    println!("count after b dropped  = {}", Rc::strong_count(&shared));
    drop(a);
    println!("count after drop(a)    = {}", Rc::strong_count(&shared));

    // Rc gives shared READ access.  To mutate shared data, put a RefCell inside.
    let counter = Rc::new(RefCell::new(0));
    let c2 = Rc::clone(&counter);
    *c2.borrow_mut() += 10;
    *counter.borrow_mut() += 1;
    println!("counter = {}", counter.borrow());

    // RefCell enforces "one writer or many readers" at RUN time.
    let reader = counter.borrow();
    match counter.try_borrow_mut() {
        Ok(_) => println!("got a mutable borrow"),
        Err(e) => println!("try_borrow_mut while a reader is alive: {}", e),
    }
    drop(reader);
    println!("after the reader is dropped: try_borrow_mut ok = {}", counter.try_borrow_mut().is_ok());
}
```

```text
list = Cons(1, Cons(2, Cons(3, Nil))), sum = 6
count after new        = 1
count after clone a    = 2
count after clone b    = 3 (shared text)
count after b dropped  = 2
count after drop(a)    = 1
counter = 11
try_borrow_mut while a reader is alive: RefCell already borrowed
after the reader is dropped: try_borrow_mut ok = true
```

> **CTQ 5.1** Follow the strong count line by line.  Which line frees the string `"shared text"`?

> **CTQ 5.2** `RefCell` moves a check from compile time to run time.  What do you give up, and what do you gain?  Name a data structure that needs it.

## 6.  Rc Cycles Leak, and Weak Breaks Them

Reference counting cannot free a cycle: if `a` owns `b` and `b` owns `a`, neither count ever reaches zero.  Rust's type system does not prevent this, so a cycle of `Rc` values leaks memory even in safe Rust.  The fix is to make one direction of the cycle a **`Weak`** pointer.  A `Weak` does not count as an owner, and `upgrade()` returns `None` once the value is gone.

```rust
// rc_cycle.rs: two Rc's that point at each other are never freed (a leak),
// and a Weak back pointer breaks the cycle.
// Build and run: rustc rc_cycle.rs && ./rc_cycle

use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Node {
    name: &'static str,
    next: RefCell<Option<Rc<Node>>>,   // strong: keeps the target alive
    back: RefCell<Option<Weak<Node>>>, // weak: does not keep the target alive
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("  drop {}", self.name);
    }
}

fn node(name: &'static str) -> Rc<Node> {
    Rc::new(Node { name, next: RefCell::new(None), back: RefCell::new(None) })
}

fn main() {
    println!("1. strong cycle: a -> b -> a");
    {
        let a = node("a");
        let b = node("b");
        *a.next.borrow_mut() = Some(Rc::clone(&b));
        *b.next.borrow_mut() = Some(Rc::clone(&a));
        println!("  strong counts: a = {}, b = {}", Rc::strong_count(&a), Rc::strong_count(&b));
        println!("  leaving the scope");
    }
    println!("  (no drop lines above: a and b leaked)");

    println!("2. a -> b strong, b -> a weak");
    {
        let a = node("a");
        let b = node("b");
        *a.next.borrow_mut() = Some(Rc::clone(&b));
        *b.back.borrow_mut() = Some(Rc::downgrade(&a));
        println!("  strong counts: a = {}, b = {}", Rc::strong_count(&a), Rc::strong_count(&b));
        println!("  weak count of a = {}", Rc::weak_count(&a));
        let parent = b.back.borrow().as_ref().unwrap().upgrade();
        println!("  b.back.upgrade() = {}", parent.map(|p| p.name).unwrap_or("gone"));
        println!("  leaving the scope");
    }
    println!("  (both dropped)");
}
```

```text
1. strong cycle: a -> b -> a
  strong counts: a = 2, b = 2
  leaving the scope
  (no drop lines above: a and b leaked)
2. a -> b strong, b -> a weak
  strong counts: a = 1, b = 2
  weak count of a = 1
  b.back.upgrade() = a
  leaving the scope
  drop a
  drop b
  (both dropped)
```

In the first scope, both strong counts are 2 (the local variable plus the other node).  At the end of the scope each count drops to 1, never to 0, so no `drop` line prints.  In the second scope, `b`'s back pointer is weak, so `a`'s strong count is 1.  When `a` goes out of scope it is dropped, which drops its `next` pointer to `b`, and then `b` is dropped too.

> **CTQ 6.1** Draw both scopes as boxes and arrows, with strong arrows solid and weak arrows dashed.  Label each box with its strong count just before the closing brace.

> **CTQ 6.2** A tree whose children point back to their parents has exactly this shape.  Which direction should be weak, and why?

## 7.  Drop Order

You can predict where Rust frees each value just by reading the code:

- Local variables are dropped at the end of their scope, in **reverse** order of declaration.
- The fields of a struct are dropped in the order they are **declared**.
- A value moved into a function is dropped when that function returns.
- `drop(x)` moves `x` into a function that does nothing, so `x` is dropped right there.

```rust
// drop_order.rs: when Rust frees things, deterministically and without a GC.
// Build and run: rustc drop_order.rs && ./drop_order

struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("drop {}", self.0);
    }
}

struct Pair {
    first: Noisy,
    second: Noisy,
}

fn consume(n: Noisy) {
    println!("consume got {}", n.0);
} // n is dropped at the end of the function that owns it

fn main() {
    let _x = Noisy("x");
    let _y = Noisy("y");
    let _p = Pair { first: Noisy("p.first"), second: Noisy("p.second") };
    let z = Noisy("z");
    consume(z); // ownership moves into consume, so z is dropped there, not at the end of main
    let early = Noisy("early");
    drop(early); // std::mem::drop: take ownership now, so it is dropped now
    println!("end of main");
} // locals dropped in REVERSE declaration order: _p (fields in declaration order), _y, _x
```

`rustc` also warns that the fields `first` and `second` are never read.  That is expected: they exist only so that you can watch them drop.

```text
consume got z
drop z
drop early
end of main
drop p.first
drop p.second
drop y
drop x
```

> **CTQ 7.1** Predict the output before you read it.  Then explain why `_x` is the last value dropped, even though it was the first value created.

---

# Part III: C++

## 8.  RAII: Destructors at Scope Exit

C++ ties cleanup to scope with RAII (Resource Acquisition Is Initialization): the constructor acquires the resource and the destructor releases it.  The compiler calls the destructor when the object goes out of scope, including when an exception is thrown through that scope.  Rust's `Drop` is the same idea.

```cpp
// raii.cpp: Resource Acquisition Is Initialization.  The constructor acquires,
// the destructor releases, and the compiler calls the destructor at scope exit,
// even when an exception leaves the scope.
// Build and run: g++ -std=c++20 -Wall raii.cpp -o raii && ./raii
#include <iostream>
#include <stdexcept>
#include <string>

class Resource {
    std::string name;
public:
    explicit Resource(std::string n) : name(std::move(n)) {
        std::cout << "  acquire " << name << "\n";
    }
    ~Resource() { std::cout << "  release " << name << "\n"; }
};

void may_throw(bool fail) {
    Resource r("in may_throw");
    if (fail) throw std::runtime_error("something went wrong");
    std::cout << "  may_throw finished normally\n";
}

int main() {
    std::cout << "1. normal scope exit\n";
    {
        Resource a("a");
        Resource b("b");
    } // released in reverse order: b, then a

    std::cout << "2. exception leaves the scope\n";
    try {
        may_throw(true);
    } catch (const std::exception& e) {
        std::cout << "  caught: " << e.what() << "\n";
    }
    return 0;
}
```

```text
1. normal scope exit
  acquire a
  acquire b
  release b
  release a
2. exception leaves the scope
  acquire in may_throw
  release in may_throw
  caught: something went wrong
```

> **CTQ 8.1** Which line of output shows that the destructor ran even though `may_throw` never reached its last line?

## 9.  `std::unique_ptr`: One Owner, Transferred with `std::move`

`std::unique_ptr<T>` is C++'s single-owner pointer, the counterpart of Rust's `Box<T>`.  It cannot be copied.  Ownership moves only when you say so with `std::move`, and the moved-from pointer becomes null.

```cpp
// unique_ptr.cpp: exactly one owner.  Ownership is transferred with std::move,
// and the object is deleted when its last (only) owner goes away.
// Build and run: g++ -std=c++20 -Wall unique_ptr.cpp -o unique_ptr && ./unique_ptr
#include <iostream>
#include <memory>
#include <string>

struct Widget {
    std::string name;
    explicit Widget(std::string n) : name(std::move(n)) { std::cout << "  construct " << name << "\n"; }
    ~Widget() { std::cout << "  destroy " << name << "\n"; }
};

// Taking a unique_ptr BY VALUE means: this function becomes the owner.
void sink(std::unique_ptr<Widget> w) {
    std::cout << "  sink owns " << w->name << "\n";
} // w is destroyed here

std::unique_ptr<Widget> factory() {
    return std::make_unique<Widget>("from factory"); // moved out to the caller
}

int main() {
    auto a = std::make_unique<Widget>("w1");
    // auto b = a;          // error: use of deleted function (copying is not allowed)
    auto b = std::move(a);  // transfer: b owns w1, a is now empty
    std::cout << "after move: a is " << (a ? "set" : "null")
              << ", b owns " << b->name << "\n";

    sink(std::move(b));     // ownership moves into sink, which destroys it
    std::cout << "after sink: b is " << (b ? "set" : "null") << "\n";

    auto c = factory();
    std::cout << "main owns " << c->name << "\n";
    std::cout << "end of main\n";
    return 0;
} // c destroyed here
```

```text
  construct w1
after move: a is null, b owns w1
  sink owns w1
  destroy w1
after sink: b is null
  construct from factory
main owns from factory
end of main
  destroy from factory
```

Copying a `unique_ptr` is a compile-time error:

```cpp
// unique_copy_error.cpp: this program does NOT compile.  A unique_ptr cannot be copied.
// Build: g++ -std=c++20 unique_copy_error.cpp   (expect "use of deleted function")
#include <memory>

int main() {
    auto a = std::make_unique<int>(42);
    auto b = a; // copy: two owners of one int, which unique_ptr forbids
    return *b;
}
```

```text
cpp/unique_copy_error.cpp: In function 'int main()':
cpp/unique_copy_error.cpp:7:14: error: use of deleted function 'std::unique_ptr<_Tp, _Dp>::unique_ptr(const std::unique_ptr<_Tp, _Dp>&) [with _Tp = int; _Dp = std::default_delete<int>]'
    7 |     auto b = a; // copy: two owners of one int, which unique_ptr forbids
      |              ^
In file included from /usr/include/c++/14/memory:78,
                 from cpp/unique_copy_error.cpp:3:
/usr/include/c++/14/bits/unique_ptr.h:517:7: note: declared here
  517 |       unique_ptr(const unique_ptr&) = delete;
      |       ^~~~~~~~~~
cpp/unique_copy_error.cpp:7:14: note: use '-fdiagnostics-all-candidates' to display considered candidates
    7 |     auto b = a; // copy: two owners of one int, which unique_ptr forbids
      |              ^
```

There is a difference from Rust, though.  After `auto b = std::move(a);`, C++ still lets you write `a->name`.  It compiles, and it dereferences a null pointer at run time.  Rust rejects any use of a moved-from variable at compile time.

> **CTQ 9.1** Why does `sink` take its parameter by value, `std::unique_ptr<Widget> w`, and not by reference?  What would change in the output if it took `const std::unique_ptr<Widget>&`?

## 10.  `std::shared_ptr`: Counting Owners

`std::shared_ptr<T>` is C++'s reference-counted pointer, the counterpart of Rust's `Rc<T>`.  `use_count()` reports how many `shared_ptr`s currently own the object.

```cpp
// shared_ptr.cpp: shared ownership with a reference count.  The object is
// deleted when use_count drops to zero.
// Build and run: g++ -std=c++20 -Wall shared_ptr.cpp -o shared_ptr && ./shared_ptr
#include <iostream>
#include <memory>
#include <string>

struct Doc {
    std::string title;
    explicit Doc(std::string t) : title(std::move(t)) { std::cout << "  construct " << title << "\n"; }
    ~Doc() { std::cout << "  destroy " << title << "\n"; }
};

void reader(std::shared_ptr<Doc> d) { // by value: one more owner while the call runs
    std::cout << "  inside reader: use_count = " << d.use_count() << "\n";
}

int main() {
    auto a = std::make_shared<Doc>("report");
    std::cout << "after make_shared: use_count = " << a.use_count() << "\n";
    {
        auto b = a; // copy: count goes up
        std::cout << "after copy b:      use_count = " << a.use_count() << "\n";
        reader(a);
        std::cout << "after reader:      use_count = " << a.use_count() << "\n";
    } // b destroyed: count goes down
    std::cout << "after b's scope:   use_count = " << a.use_count() << "\n";
    auto c = std::move(a); // move: ownership transfers, count unchanged
    std::cout << "after move to c:   use_count = " << c.use_count()
              << ", a is " << (a ? "set" : "null") << "\n";
    c.reset(); // last owner lets go: the Doc is destroyed now
    std::cout << "after c.reset():   c is " << (c ? "set" : "null") << "\n";
    return 0;
}
```

```text
  construct report
after make_shared: use_count = 1
after copy b:      use_count = 2
  inside reader: use_count = 3
after reader:      use_count = 2
after b's scope:   use_count = 1
after move to c:   use_count = 1, a is null
  destroy report
after c.reset():   c is null
```

Copying a `shared_ptr` (into `b`, or into `reader`'s parameter) increments the count.  Moving it into `c` transfers ownership and leaves the count unchanged.  The `Doc` is destroyed at `c.reset()`, when the count reaches zero.

> **CTQ 10.1** `shared_ptr` updates its count with atomic instructions so that it is safe to share across threads.  Rust has two types for this, `Rc` (not thread-safe) and `Arc` (atomic).  What does Rust gain by splitting them, and how does the compiler stop you from sending an `Rc` to another thread?

### When Not to Share

Reach for `std::unique_ptr` first.  Use `std::shared_ptr` only when two or more owners really have independent lifetimes, so that nobody can say in advance which one lets go last.  If one place owns the object and everyone else only looks at it, give the owner a `unique_ptr` and pass observers a plain reference.  Sharing costs an atomic count update on every copy, and it hides who decides when the object dies.  A `unique_ptr` can be moved into a `shared_ptr` later, at the point where a second owner appears.

```cpp
// when_not_shared.cpp: shared_ptr is for genuinely shared ownership.  If one
// place owns the object and everyone else only looks at it, use unique_ptr for
// the owner and a plain reference for the observers.
// Build and run: g++ -std=c++20 -Wall when_not_shared.cpp -o when_not_shared && ./when_not_shared
#include <iostream>
#include <memory>
#include <string>

struct Doc {
    std::string title;
    explicit Doc(std::string t) : title(std::move(t)) { std::cout << "  construct " << title << "\n"; }
    ~Doc() { std::cout << "  destroy " << title << "\n"; }
};

// Only reads the Doc, so a reference says so and takes no ownership.
void show(const Doc& d) { std::cout << "  show: " << d.title << "\n"; }

// Needlessly shared: each call adds an owner (an atomic count update) and
// hides who really decides when the Doc dies.
void show_shared(std::shared_ptr<Doc> d) {
    std::cout << "  show_shared: " << d->title << " (use_count = " << d.use_count() << ")\n";
}

int main() {
    auto owner = std::make_unique<Doc>("one owner");
    show(*owner);                       // no ownership change, no count
    std::shared_ptr<Doc> s = std::move(owner);   // promote only when a second owner is needed
    std::cout << "after promotion: owner is " << (owner ? "set" : "null")
              << ", use_count = " << s.use_count() << "\n";
    show_shared(s);                     // a second owner, just to read
    std::cout << "end of main\n";
    return 0;
} // s destroyed here, the last owner
```

```text
  construct one owner
  show: one owner
after promotion: owner is null, use_count = 1
  show_shared: one owner (use_count = 2)
end of main
  destroy one owner
```

> **CTQ 10.2** In `main`, which call to `show` or `show_shared` needed to own the `Doc`?  Which owner is the last one, and where does the `destroy` line come from?

## 11.  `std::weak_ptr`: Breaking a Cycle

A cycle of `shared_ptr`s leaks for the same reason as a cycle of `Rc`s.  The destructor output shows it: in the first scope, no `destroy` line appears.

```cpp
// weak_ptr_cycle.cpp: two shared_ptrs that point at each other are never
// destroyed (a leak).  Making the back pointer a weak_ptr breaks the cycle.
// Build and run: g++ -std=c++20 -Wall weak_ptr_cycle.cpp -o weak_ptr_cycle && ./weak_ptr_cycle
#include <iostream>
#include <memory>
#include <string>

struct Node {
    std::string name;
    std::shared_ptr<Node> next; // strong: keeps the target alive
    std::weak_ptr<Node> back;   // weak: observes without owning
    explicit Node(std::string n) : name(std::move(n)) {}
    ~Node() { std::cout << "  destroy " << name << "\n"; }
};

int main() {
    std::cout << "1. strong cycle: a -> b -> a\n";
    {
        auto a = std::make_shared<Node>("a");
        auto b = std::make_shared<Node>("b");
        a->next = b;
        b->next = a;
        std::cout << "  use_count: a = " << a.use_count() << ", b = " << b.use_count() << "\n";
        std::cout << "  leaving the scope\n";
    }
    std::cout << "  (no destroy lines above: a and b leaked)\n";

    std::cout << "2. a -> b strong, b -> a weak\n";
    {
        auto a = std::make_shared<Node>("a");
        auto b = std::make_shared<Node>("b");
        a->next = b;
        b->back = a;
        std::cout << "  use_count: a = " << a.use_count() << ", b = " << b.use_count() << "\n";
        if (auto parent = b->back.lock()) // lock(): a temporary shared_ptr, or empty if gone
            std::cout << "  b->back.lock() = " << parent->name << "\n";
        std::cout << "  leaving the scope\n";
    }
    std::cout << "  (both destroyed)\n";
    return 0;
}
```

```text
1. strong cycle: a -> b -> a
  use_count: a = 2, b = 2
  leaving the scope
  (no destroy lines above: a and b leaked)
2. a -> b strong, b -> a weak
  use_count: a = 1, b = 2
  b->back.lock() = a
  leaving the scope
  destroy a
  destroy b
  (both destroyed)
```

`weak_ptr::lock()` returns a temporary `shared_ptr` if the object still exists, or an empty one if it does not.  This is the same contract as Rust's `Weak::upgrade()`.

> **CTQ 11.1** Compare this output with Section 6, line by line.  Python's cycle detector would free the first pair.  Why can neither `shared_ptr` nor `Rc` do the same?

## 12.  `make_shared` Versus `new`

`std::shared_ptr<T>(new T)` makes two heap allocations: one for the `T`, and one for the **control block** that holds the counts.  `std::make_shared<T>` puts both in a single allocation.  To see it, this program counts the calls to the global `operator new`:

```cpp
// make_shared.cpp: std::make_shared allocates the object and its reference
// count block together, in ONE allocation; shared_ptr<T>(new T) needs TWO.
// We count calls to the global operator new to see it.
// Build and run: g++ -std=c++20 -Wall make_shared.cpp -o make_shared && ./make_shared
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <new>

static int allocations = 0;

void* operator new(std::size_t size) {
    ++allocations;
    if (void* p = std::malloc(size)) return p;
    throw std::bad_alloc();
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

struct Point { double x, y; };

int main() {
    allocations = 0;
    {
        std::shared_ptr<Point> p(new Point{1.0, 2.0});
        std::printf("shared_ptr<Point>(new Point): %d allocations\n", allocations);
    }
    allocations = 0;
    {
        auto p = std::make_shared<Point>(Point{1.0, 2.0});
        std::printf("make_shared<Point>(...):      %d allocation\n", allocations);
    }
    return 0;
}
```

```text
shared_ptr<Point>(new Point): 2 allocations
make_shared<Point>(...):      1 allocation
```

Fewer allocations make `make_shared` faster, and it also cannot leak if an exception is thrown between the `new` and the `shared_ptr` constructor.  The trade-off is that the object's memory stays allocated until the last `weak_ptr` is gone too, because the object and the counts share one block.

## 13.  Use-After-Free, Caught by AddressSanitizer

This is the bug from the top of the deck, in full, and it is the same program as `borrow_error.rs`.  `g++` builds it without an error, and the program then reads freed memory.  This is undefined behavior: it might print `1`, print garbage, or crash.  To find it, build with AddressSanitizer (`-fsanitize=address`), which records every allocation and free and checks every memory access at run time:

```cpp
// use_after_free.cpp: the SAME bug as rust/borrow_error.rs.  C++ compiles it
// without a word; AddressSanitizer catches it at run time.
// Build and run: g++ -std=c++20 -g -fsanitize=address use_after_free.cpp -o use_after_free && ./use_after_free
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v = {1, 2, 3};
    int& first = v[0]; // a reference into v's heap buffer
    v.push_back(4);    // the buffer is full, so push_back moves v to a new buffer and frees the old one
    std::cout << "first = " << first << "\n"; // reads freed memory: undefined behavior
    return 0;
}
```

The report (verbatim, except that the map of shadow memory printed after the `SUMMARY` line is cut):

```text
=================================================================
==192==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010 at pc 0x640c5bc61456 bp 0x7ffc55168420 sp 0x7ffc55168418
READ of size 4 at 0x502000000010 thread T0
    #0 0x640c5bc61455 in main cpp/use_after_free.cpp:11
    #1 0x7a0f7229dca7  (/lib/x86_64-linux-gnu/libc.so.6+0x29ca7) (BuildId: 93f70d1a8ae34f8e63c223f1500327fbd717f871)
    #2 0x7a0f7229dd64 in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x29d64) (BuildId: 93f70d1a8ae34f8e63c223f1500327fbd717f871)
    #3 0x640c5bc611d0 in _start (/work/build/use_after_free+0x21d0) (BuildId: e743ef61bea7a83f0d630004c5309274ad3b5bdd)

0x502000000010 is located 0 bytes inside of 12-byte region [0x502000000010,0x50200000001c)
freed by thread T0 here:
    #0 0x7a0f728e3678 in operator delete(void*, unsigned long) ../../../../src/libsanitizer/asan/asan_new_delete.cpp:164
    #1 0x640c5bc6391a in std::__new_allocator<int>::deallocate(int*, unsigned long) /usr/include/c++/14/bits/new_allocator.h:172
    #2 0x640c5bc62e70 in std::allocator<int>::deallocate(int*, unsigned long) /usr/include/c++/14/bits/allocator.h:208
    #3 0x640c5bc62e70 in std::allocator_traits<std::allocator<int> >::deallocate(std::allocator<int>&, int*, unsigned long) /usr/include/c++/14/bits/alloc_traits.h:550
    #4 0x640c5bc62e70 in std::vector<int, std::allocator<int> >::_M_realloc_append<int>(int&&)::_Guard::~_Guard() /usr/include/c++/14/bits/vector.tcc:616
    #5 0x640c5bc6321c in void std::vector<int, std::allocator<int> >::_M_realloc_append<int>(int&&) /usr/include/c++/14/bits/vector.tcc:688
    #6 0x640c5bc6252d in int& std::vector<int, std::allocator<int> >::emplace_back<int>(int&&) /usr/include/c++/14/bits/vector.tcc:123
    #7 0x640c5bc622df in std::vector<int, std::allocator<int> >::push_back(int&&) /usr/include/c++/14/bits/stl_vector.h:1301
    #8 0x640c5bc613ed in main cpp/use_after_free.cpp:10
    #9 0x7a0f7229dca7  (/lib/x86_64-linux-gnu/libc.so.6+0x29ca7) (BuildId: 93f70d1a8ae34f8e63c223f1500327fbd717f871)

previously allocated by thread T0 here:
    #0 0x7a0f728e2778 in operator new(unsigned long) ../../../../src/libsanitizer/asan/asan_new_delete.cpp:95
    #1 0x640c5bc6220f in std::__new_allocator<int>::allocate(unsigned long, void const*) /usr/include/c++/14/bits/new_allocator.h:151
    #2 0x640c5bc62024 in std::allocator<int>::allocate(unsigned long) /usr/include/c++/14/bits/allocator.h:196
    #3 0x640c5bc62024 in std::allocator_traits<std::allocator<int> >::allocate(std::allocator<int>&, unsigned long) /usr/include/c++/14/bits/alloc_traits.h:515
    #4 0x640c5bc62024 in std::_Vector_base<int, std::allocator<int> >::_M_allocate(unsigned long) /usr/include/c++/14/bits/stl_vector.h:380
    #5 0x640c5bc61a2a in void std::vector<int, std::allocator<int> >::_M_range_initialize<int const*>(int const*, int const*, std::forward_iterator_tag) /usr/include/c++/14/bits/stl_vector.h:1694
    #6 0x640c5bc6169e in std::vector<int, std::allocator<int> >::vector(std::initializer_list<int>, std::allocator<int> const&) /usr/include/c++/14/bits/stl_vector.h:682
    #7 0x640c5bc61369 in main cpp/use_after_free.cpp:8
    #8 0x7a0f7229dca7  (/lib/x86_64-linux-gnu/libc.so.6+0x29ca7) (BuildId: 93f70d1a8ae34f8e63c223f1500327fbd717f871)

SUMMARY: AddressSanitizer: heap-use-after-free cpp/use_after_free.cpp:11 in main
```

Read it from the top: the kind of error (`heap-use-after-free`), the read and the line that did it (`use_after_free.cpp:11`, the `cout`), the stack that freed the memory (inside `push_back`, called from line 10), and the stack that originally allocated it (the vector's constructor on line 8).  Rust reported the same three lines at compile time, with no sanitizer and no test run.

> **CTQ 13.1** AddressSanitizer found the bug because this run took the path that reallocates.  What if `v` had been created with spare capacity, for example after `v.reserve(10)`?  What does that tell you about testing as a way to find memory errors?

## 14.  The Same Bugs in Plain C

C is the manual row.  The dangling pointer: `realloc` may move the buffer and free the old one, and the saved pointer still points into freed memory:

```c
// dangling.c: realloc may move the buffer, which frees the old one, and the
// saved pointer still points into the freed memory.  Same bug as borrow_error.rs.
// Build and run: gcc -std=c11 -g -fsanitize=address c/dangling.c -o dangling && ./dangling

#include <stdio.h>
#include <stdlib.h>

int main() {
    int *v = malloc(3 * sizeof(int)); // the program, not the runtime, owns freeing
    if (v == NULL) return 1;
    v[0] = 1; v[1] = 2; v[2] = 3;
    int *saved = &v[0];               // a pointer into v's buffer
    int *grown = realloc(v, 4 * sizeof(int)); // may move the buffer and free the old one
    if (grown == NULL) { free(v); return 1; }
    v = grown;
    printf("v[0] = %d\n", v[0]);      // fine: v points at the new buffer
    printf("saved = %d\n", *saved);   // reads freed memory: undefined behavior
    free(v);
    return 0;
}
```

```text
==98==ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000010
READ of size 4 ... in main c/dangling.c:17
freed by thread T0 here:
    #0 ... in realloc
    #1 ... in main c/dangling.c:13
SUMMARY: AddressSanitizer: heap-use-after-free c/dangling.c:17 in main
```

And the leak: dropping the only pointer without freeing loses the buffer.  LeakSanitizer, part of AddressSanitizer, prints it at exit:

```c
// leak.c: the allocation is never freed.  Dropping the only pointer loses the buffer.
// Build and run: gcc -std=c11 -g -fsanitize=address c/leak.c -o leak && ./leak

#include <stdlib.h>

int main() {
    int *v = malloc(3 * sizeof(int)); // the manual row: nothing frees this
    if (v == NULL) return 1;
    v[0] = 1;
    v = NULL;                         // drop the only pointer, without freeing
    return 0;
}
```

```text
==105==ERROR: LeakSanitizer: detected memory leaks

Direct leak of 12 byte(s) in 1 object(s) allocated from:
    #1 ... in main c/leak.c:7
SUMMARY: AddressSanitizer: 12 byte(s) leaked in 1 allocation(s).
```

**By value and by reference.**  C passes every argument by value: `void f(int *p)` copies the pointer, and through that copy the callee can reach and free the caller's memory.  Python passes the reference by value: assignment copies the reference, never the object, and the interpreter owns freeing (the Garbage Collection tutorial).  Rust makes the choice explicit in the type: by value moves ownership (Section 2), by reference borrows (Section 3).

> **CTQ 14.1** In `dangling.c`, why would changing the last `printf` to read `v` instead of `saved` keep the program correct?

## 15.  Custom Deleters

A smart pointer runs cleanup code when the last owner lets go, and that code does not have to be `delete`.  A **custom deleter** can close a file, release a lock, or return a buffer to a pool.

```cpp
// custom_deleter.cpp: smart pointers can release resources other than memory.
// The deleter is the code that runs when the last owner goes away.
// Build and run: g++ -std=c++20 -Wall custom_deleter.cpp -o custom_deleter && ./custom_deleter
#include <cstdio>
#include <iostream>
#include <memory>

int main() {
    // 1. A C FILE* closed by fclose, through a lambda deleter that also reports.
    auto closer = [](std::FILE* f) {
        std::cout << "  deleter: fclose\n";
        std::fclose(f);
    };
    {
        std::unique_ptr<std::FILE, decltype(closer)> file(std::tmpfile(), closer);
        std::fputs("hello", file.get());
        std::cout << "  wrote to the file; leaving the scope\n";
    } // closer(file) runs here: no fclose to forget

    // 2. A shared_ptr's deleter runs once, when the LAST owner lets go.
    {
        std::shared_ptr<int> p(new int(7), [](int* q) {
            std::cout << "  deleter: delete int " << *q << "\n";
            delete q;
        });
        auto p2 = p;
        std::cout << "  two owners; resetting p\n";
        p.reset();
        std::cout << "  one owner left; leaving the scope\n";
    }
    std::cout << "end of main\n";
    return 0;
}
```

```text
  wrote to the file; leaving the scope
  deleter: fclose
  two owners; resetting p
  one owner left; leaving the scope
  deleter: delete int 7
end of main
```

Rust gets the same effect by implementing `Drop` for a wrapper type.  For example, Rust's `File` closes itself when it is dropped.

---

# Part IV: Side by Side

## 16.  What the Compiler Checks

| Concern | Rust | C++ |
|---------|------|-----|
| Who frees a value | The owner, at the end of its scope (checked by the compiler) | The destructor at the end of scope (RAII), or `delete` by hand |
| Using a value after it is moved | Compile-time error (E0382) | Compiles; a moved-from `unique_ptr` is null at run time |
| Reference outlives its value | Compile-time error (E0597) | Compiles; undefined behavior, caught at run time by ASan if that path runs |
| Mutating while a reference is alive | Compile-time error (E0502) | Compiles; undefined behavior if it reallocates (Section 13) |
| Single owner on the heap | `Box<T>` | `std::unique_ptr<T>` |
| Shared owners | `Rc<T>`, or `Arc<T>` across threads | `std::shared_ptr<T>` (always atomic) |
| Non-owning back pointer | `Weak<T>`, `upgrade()` | `std::weak_ptr<T>`, `lock()` |
| Mutation through a shared pointer | Only through interior mutability: `Cell`, `RefCell` (checked at run time), or `Mutex` | Always allowed |
| Reference cycles | Leak unless you use `Weak` | Leak unless you use `weak_ptr` |
| Escape hatch | `unsafe` blocks, marked in the source | Raw pointers, anywhere |

Both languages free memory at predictable points, with no garbage collector.  C++ provides the tools and trusts you to use them.  Rust makes the rules part of the type system, so a program that breaks them does not compile.  Neither one frees a reference cycle on its own, and a tracing garbage collector (mark-and-sweep, from the tutorial) can: it frees whatever is unreachable, cycles included.

> **CTQ 16.1** Your team's language has a heap.  Pick one row of the Part I table for it (manual, garbage collected, or owned) and defend the choice in three sentences.  What would your interpreter have to track for each option?

---

# Check Your Understanding

In Rust, `let b = a;` where `a` is a `String`.  Afterward:

[( )] `a` and `b` share one heap buffer, and the buffer is freed when both go out of scope
[(X)] `b` owns the buffer, and any later use of `a` is a compile-time error
[( )] `b` holds a deep copy, and both are usable
[( )] `a` becomes an empty string

---

Two `Rc` nodes point at each other, and both local variables go out of scope.  What happens?

[( )] Rust's garbage collector frees both nodes
[( )] The program does not compile
[(X)] Neither node is dropped, because each strong count stays at 1
[( )] The program panics at run time

---

The C++ program in Section 13 compiles without a warning.  How was its bug found?

[( )] The C++ compiler's borrow checker
[(X)] AddressSanitizer, which checks memory accesses while the program runs
[( )] A `std::bad_alloc` exception
[( )] `shared_ptr`'s reference count

---

## Practice

1.  Fix `dangling.c` so the second `printf` reads the new buffer's first element, two ways: read through `v` after the `realloc`, and replace `saved` with something a moving `realloc` cannot invalidate.  Build each fix with `-fsanitize=address`.
2.  In Rust, write `fn by_value(v: Vec<i32>) -> usize` and `fn by_reference(v: &Vec<i32>) -> i32`.  Predict which one lets `main` keep using the vector, then check with the compiler.

---

## Reflection Prompt

In your notebook: Rust rejects some programs that would have run correctly, because the borrow checker cannot prove they are safe.  Is that a fair price for removing use-after-free from safe code?  Answer for one specific kind of program you might write (a game, a web server, an interpreter, or a script), and say how your answer would change for the others.

---

## Building and Running These Examples

The folder [files/examples/memory/](https://github.com/BillJr99/Ursinus-CS374-Fall2026/tree/gh-pages/files/examples/memory) has every program from this deck and a script, `run.sh`, that builds each one and saves its output (or its expected compile error) in `out/`.  You need `rustc`, `gcc` and `g++`.  The `rust` Docker image has all three:

```bash
cd files/examples/memory
docker run --rm -v "$PWD":/work -w /work rust:1 bash run.sh
cat out/cpp-weak_ptr_cycle.txt
```

To build one program by hand:

```bash
rustc rust/rc_cycle.rs -o rc_cycle && ./rc_cycle
g++ -std=c++20 -g -fsanitize=address cpp/use_after_free.cpp -o uaf && ./uaf
```

---

## Further Reading

- *The Rust Programming Language*, [Chapter 4, Understanding Ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html), and [Chapter 15, Smart Pointers](https://doc.rust-lang.org/book/ch15-00-smart-pointers.html) (Box, Rc, RefCell, and reference cycles).
- The [Rust error index](https://doc.rust-lang.org/error_codes/error-index.html): the full explanations of E0382, E0502, and E0597.
- cppreference: [`std::unique_ptr`](https://en.cppreference.com/w/cpp/memory/unique_ptr), [`std::shared_ptr`](https://en.cppreference.com/w/cpp/memory/shared_ptr), [`std::weak_ptr`](https://en.cppreference.com/w/cpp/memory/weak_ptr), and [`std::make_shared`](https://en.cppreference.com/w/cpp/memory/shared_ptr/make_shared).
- [AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html), from the Clang documentation.
- In this course: the [Garbage Collection tutorial](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/GarbageCollection) (reference counting, mark-and-sweep, and copying collectors for your interpreter) and [Advanced C++](https://www.billmongan.com/Ursinus-CS374-Fall2026/Tutorials/AdvancedCpp) (move semantics and templates).

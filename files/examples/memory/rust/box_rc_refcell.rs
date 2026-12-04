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

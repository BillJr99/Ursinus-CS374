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

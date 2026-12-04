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

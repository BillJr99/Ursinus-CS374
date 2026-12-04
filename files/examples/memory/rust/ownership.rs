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

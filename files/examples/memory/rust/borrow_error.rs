// borrow_error.rs: this program does NOT compile.  The borrow checker rejects it.
// Build: rustc borrow_error.rs   (expect error[E0502])

fn main() {
    let mut v = vec![1, 2, 3];
    let first = &v[0]; // shared borrow of v starts here
    v.push(4);         // mutable borrow of v while `first` is still alive
    println!("first = {}", first); // ...and the shared borrow is used here
}

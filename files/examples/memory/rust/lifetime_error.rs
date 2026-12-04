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

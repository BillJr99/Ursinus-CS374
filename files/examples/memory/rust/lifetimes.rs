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

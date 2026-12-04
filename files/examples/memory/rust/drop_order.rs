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

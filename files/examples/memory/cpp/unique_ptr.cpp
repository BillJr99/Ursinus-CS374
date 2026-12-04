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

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

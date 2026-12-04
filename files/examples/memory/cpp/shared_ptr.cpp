// shared_ptr.cpp: shared ownership with a reference count.  The object is
// deleted when use_count drops to zero.
// Build and run: g++ -std=c++20 -Wall shared_ptr.cpp -o shared_ptr && ./shared_ptr
#include <iostream>
#include <memory>
#include <string>

struct Doc {
    std::string title;
    explicit Doc(std::string t) : title(std::move(t)) { std::cout << "  construct " << title << "\n"; }
    ~Doc() { std::cout << "  destroy " << title << "\n"; }
};

void reader(std::shared_ptr<Doc> d) { // by value: one more owner while the call runs
    std::cout << "  inside reader: use_count = " << d.use_count() << "\n";
}

int main() {
    auto a = std::make_shared<Doc>("report");
    std::cout << "after make_shared: use_count = " << a.use_count() << "\n";
    {
        auto b = a; // copy: count goes up
        std::cout << "after copy b:      use_count = " << a.use_count() << "\n";
        reader(a);
        std::cout << "after reader:      use_count = " << a.use_count() << "\n";
    } // b destroyed: count goes down
    std::cout << "after b's scope:   use_count = " << a.use_count() << "\n";
    auto c = std::move(a); // move: ownership transfers, count unchanged
    std::cout << "after move to c:   use_count = " << c.use_count()
              << ", a is " << (a ? "set" : "null") << "\n";
    c.reset(); // last owner lets go: the Doc is destroyed now
    std::cout << "after c.reset():   c is " << (c ? "set" : "null") << "\n";
    return 0;
}

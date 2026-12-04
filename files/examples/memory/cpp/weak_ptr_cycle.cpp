// weak_ptr_cycle.cpp: two shared_ptrs that point at each other are never
// destroyed (a leak).  Making the back pointer a weak_ptr breaks the cycle.
// Build and run: g++ -std=c++20 -Wall weak_ptr_cycle.cpp -o weak_ptr_cycle && ./weak_ptr_cycle
#include <iostream>
#include <memory>
#include <string>

struct Node {
    std::string name;
    std::shared_ptr<Node> next; // strong: keeps the target alive
    std::weak_ptr<Node> back;   // weak: observes without owning
    explicit Node(std::string n) : name(std::move(n)) {}
    ~Node() { std::cout << "  destroy " << name << "\n"; }
};

int main() {
    std::cout << "1. strong cycle: a -> b -> a\n";
    {
        auto a = std::make_shared<Node>("a");
        auto b = std::make_shared<Node>("b");
        a->next = b;
        b->next = a;
        std::cout << "  use_count: a = " << a.use_count() << ", b = " << b.use_count() << "\n";
        std::cout << "  leaving the scope\n";
    }
    std::cout << "  (no destroy lines above: a and b leaked)\n";

    std::cout << "2. a -> b strong, b -> a weak\n";
    {
        auto a = std::make_shared<Node>("a");
        auto b = std::make_shared<Node>("b");
        a->next = b;
        b->back = a;
        std::cout << "  use_count: a = " << a.use_count() << ", b = " << b.use_count() << "\n";
        if (auto parent = b->back.lock()) // lock(): a temporary shared_ptr, or empty if gone
            std::cout << "  b->back.lock() = " << parent->name << "\n";
        std::cout << "  leaving the scope\n";
    }
    std::cout << "  (both destroyed)\n";
    return 0;
}

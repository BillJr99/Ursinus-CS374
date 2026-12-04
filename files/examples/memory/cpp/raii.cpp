// raii.cpp: Resource Acquisition Is Initialization.  The constructor acquires,
// the destructor releases, and the compiler calls the destructor at scope exit,
// even when an exception leaves the scope.
// Build and run: g++ -std=c++20 -Wall raii.cpp -o raii && ./raii
#include <iostream>
#include <stdexcept>
#include <string>

class Resource {
    std::string name;
public:
    explicit Resource(std::string n) : name(std::move(n)) {
        std::cout << "  acquire " << name << "\n";
    }
    ~Resource() { std::cout << "  release " << name << "\n"; }
};

void may_throw(bool fail) {
    Resource r("in may_throw");
    if (fail) throw std::runtime_error("something went wrong");
    std::cout << "  may_throw finished normally\n";
}

int main() {
    std::cout << "1. normal scope exit\n";
    {
        Resource a("a");
        Resource b("b");
    } // released in reverse order: b, then a

    std::cout << "2. exception leaves the scope\n";
    try {
        may_throw(true);
    } catch (const std::exception& e) {
        std::cout << "  caught: " << e.what() << "\n";
    }
    return 0;
}

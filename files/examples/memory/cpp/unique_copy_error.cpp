// unique_copy_error.cpp: this program does NOT compile.  A unique_ptr cannot be copied.
// Build: g++ -std=c++20 unique_copy_error.cpp   (expect "use of deleted function")
#include <memory>

int main() {
    auto a = std::make_unique<int>(42);
    auto b = a; // copy: two owners of one int, which unique_ptr forbids
    return *b;
}

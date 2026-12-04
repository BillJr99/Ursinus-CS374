// use_after_free.cpp: the SAME bug as rust/borrow_error.rs.  C++ compiles it
// without a word; AddressSanitizer catches it at run time.
// Build and run: g++ -std=c++20 -g -fsanitize=address use_after_free.cpp -o use_after_free && ./use_after_free
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v = {1, 2, 3};
    int& first = v[0]; // a reference into v's heap buffer
    v.push_back(4);    // the buffer is full, so push_back moves v to a new buffer and frees the old one
    std::cout << "first = " << first << "\n"; // reads freed memory: undefined behavior
    return 0;
}

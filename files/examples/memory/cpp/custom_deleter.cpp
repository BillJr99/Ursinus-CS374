// custom_deleter.cpp: smart pointers can release resources other than memory.
// The deleter is the code that runs when the last owner goes away.
// Build and run: g++ -std=c++20 -Wall custom_deleter.cpp -o custom_deleter && ./custom_deleter
#include <cstdio>
#include <iostream>
#include <memory>

int main() {
    // 1. A C FILE* closed by fclose, through a lambda deleter that also reports.
    auto closer = [](std::FILE* f) {
        std::cout << "  deleter: fclose\n";
        std::fclose(f);
    };
    {
        std::unique_ptr<std::FILE, decltype(closer)> file(std::tmpfile(), closer);
        std::fputs("hello", file.get());
        std::cout << "  wrote to the file; leaving the scope\n";
    } // closer(file) runs here: no fclose to forget

    // 2. A shared_ptr's deleter runs once, when the LAST owner lets go.
    {
        std::shared_ptr<int> p(new int(7), [](int* q) {
            std::cout << "  deleter: delete int " << *q << "\n";
            delete q;
        });
        auto p2 = p;
        std::cout << "  two owners; resetting p\n";
        p.reset();
        std::cout << "  one owner left; leaving the scope\n";
    }
    std::cout << "end of main\n";
    return 0;
}

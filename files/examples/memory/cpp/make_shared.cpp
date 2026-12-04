// make_shared.cpp: std::make_shared allocates the object and its reference
// count block together, in ONE allocation; shared_ptr<T>(new T) needs TWO.
// We count calls to the global operator new to see it.
// Build and run: g++ -std=c++20 -Wall make_shared.cpp -o make_shared && ./make_shared
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <new>

static int allocations = 0;

void* operator new(std::size_t size) {
    ++allocations;
    if (void* p = std::malloc(size)) return p;
    throw std::bad_alloc();
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

struct Point { double x, y; };

int main() {
    allocations = 0;
    {
        std::shared_ptr<Point> p(new Point{1.0, 2.0});
        std::printf("shared_ptr<Point>(new Point): %d allocations\n", allocations);
    }
    allocations = 0;
    {
        auto p = std::make_shared<Point>(Point{1.0, 2.0});
        std::printf("make_shared<Point>(...):      %d allocation\n", allocations);
    }
    return 0;
}

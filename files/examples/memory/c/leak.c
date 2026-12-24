// leak.c: the allocation is never freed.  Dropping the only pointer loses the buffer.
// Build and run: gcc -std=c11 -g -fsanitize=address c/leak.c -o leak && ./leak

#include <stdlib.h>

int main() {
    int *v = malloc(3 * sizeof(int)); // the manual row: nothing frees this
    if (v == NULL) return 1;
    v[0] = 1;
    v = NULL;                         // drop the only pointer, without freeing
    return 0;
}

// dangling.c: realloc may move the buffer, which frees the old one, and the
// saved pointer still points into the freed memory.  Same bug as borrow_error.rs.
// Build and run: gcc -std=c11 -g -fsanitize=address c/dangling.c -o dangling && ./dangling

#include <stdio.h>
#include <stdlib.h>

int main() {
    int *v = malloc(3 * sizeof(int)); // the program, not the runtime, owns freeing
    if (v == NULL) return 1;
    v[0] = 1; v[1] = 2; v[2] = 3;
    int *saved = &v[0];               // a pointer into v's buffer
    int *grown = realloc(v, 4 * sizeof(int)); // may move the buffer and free the old one
    if (grown == NULL) { free(v); return 1; }
    v = grown;
    printf("v[0] = %d\n", v[0]);      // fine: v points at the new buffer
    printf("saved = %d\n", *saved);   // reads freed memory: undefined behavior
    free(v);
    return 0;
}

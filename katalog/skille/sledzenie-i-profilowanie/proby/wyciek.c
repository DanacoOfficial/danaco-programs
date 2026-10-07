#include <stdlib.h>
int main(void) {
    int *p = malloc(sizeof(int) * 10);
    p[0] = 42;
    return 0;
}

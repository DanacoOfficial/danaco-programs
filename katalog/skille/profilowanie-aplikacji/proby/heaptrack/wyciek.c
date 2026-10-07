#include <stdlib.h>
#include <string.h>
int main() {
    for (int i = 0; i < 1000; i++) {
        char *p = malloc(1024);
        memset(p, 0, 1024);
        if (i % 3 != 0) free(p); /* celowy czesciowy wyciek */
    }
    return 0;
}

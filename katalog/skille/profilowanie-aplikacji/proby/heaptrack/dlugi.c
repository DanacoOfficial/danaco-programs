#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main() {
    for (int i = 0; i < 20; i++) {
        char *p = malloc(1024*1024);
        memset(p, 1, 1024*1024);
        sleep(1);
        free(p);
    }
    return 0;
}

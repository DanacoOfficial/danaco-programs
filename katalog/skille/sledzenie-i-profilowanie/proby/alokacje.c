#include <stdlib.h>
#include <string.h>
int main(void) {
    char *buf = malloc(64);
    strcpy(buf, "test danaco");
    free(buf);
    return 0;
}

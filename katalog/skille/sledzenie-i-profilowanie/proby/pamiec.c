#include <stdlib.h>
int main(void) {
    char *bloki[50];
    for (int i = 0; i < 50; i++) bloki[i] = malloc(100000);
    for (int i = 0; i < 50; i++) free(bloki[i]);
    return 0;
}

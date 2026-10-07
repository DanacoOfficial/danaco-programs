#include <stdlib.h>
#include <stdio.h>
int main(void) {
    int *p = malloc(sizeof(int));
    *p = 42;
    free(p);
    printf("po zwolnieniu: %d\n", *p);
    return 0;
}

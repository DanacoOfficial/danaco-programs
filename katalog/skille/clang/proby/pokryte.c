#include <stdio.h>
int klasyfikuj(int x) {
    if (x < 0) return -1;
    if (x == 0) return 0;
    return 1;
}
int main(void) {
    printf("%d\n", klasyfikuj(5));
    printf("%d\n", klasyfikuj(0));
    return 0;
}

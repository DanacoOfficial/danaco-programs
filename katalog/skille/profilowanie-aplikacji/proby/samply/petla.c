#include <stdio.h>
int main() {
    volatile long s = 0;
    for (long i = 0; i < 200000000L; i++) s += i;
    printf("suma=%ld\n", s);
    return 0;
}

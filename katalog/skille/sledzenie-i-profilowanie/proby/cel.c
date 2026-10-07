#include <stdio.h>
int main(void) {
    long suma = 0;
    for (long i = 0; i < 200000000; i++) suma += i;
    printf("%ld\n", suma);
    return 0;
}

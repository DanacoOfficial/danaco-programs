#include <stdio.h>
void praca_a(void);
void praca_b(void);
int main() {
    for (int i = 0; i < 2000; i++) { praca_a(); praca_b(); }
    return 0;
}
void praca_a(void) {
    volatile long s = 0;
    for (long i = 0; i < 300000L; i++) s += i;
}
void praca_b(void) {
    volatile long s = 1;
    for (long i = 0; i < 900000L; i++) s *= 1;
}

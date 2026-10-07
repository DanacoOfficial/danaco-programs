#include <stdio.h>
#include <emscripten.h>

EMSCRIPTEN_KEEPALIVE
int czy_pierwsza(int n) {
    if (n < 2) return 0;
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) return 0;
    }
    return 1;
}

EMSCRIPTEN_KEEPALIVE
int fibonacci(int n) {
    int a = 0, b = 1;
    for (int i = 0; i < n; i++) {
        int t = a + b;
        a = b;
        b = t;
    }
    return a;
}

int main(int argc, char **argv) {
    printf("Liczby pierwsze do 30: ");
    for (int i = 2; i <= 30; i++) if (czy_pierwsza(i)) printf("%d ", i);
    printf("\n");
    printf("Fibonacci(15) = %d\n", fibonacci(15));
    return 0;
}

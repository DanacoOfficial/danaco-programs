#include <stdio.h>
int poziom(int n) {
    if (n == 0) {
        int *p = NULL;
        return *p;
    }
    return 1 + poziom(n - 1);
}
int main(void) {
    printf("start\n");
    return poziom(5);
}

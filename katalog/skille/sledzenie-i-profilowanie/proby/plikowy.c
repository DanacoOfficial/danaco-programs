#include <stdio.h>
int main(void) {
    FILE *f = fopen("test_strace.txt", "w");
    fprintf(f, "dane\n");
    fclose(f);
    return 0;
}

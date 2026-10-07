#include <unistd.h>
#include <stdio.h>
int main(void) {
    pid_t p = fork();
    if (p == 0) { printf("dziecko\n"); _exit(0); }
    printf("rodzic\n");
    return 0;
}

#include <stdio.h>
#include <string.h>
#include <unistd.h>
int main(void) {
    char buf[64];
    char input[512];
    ssize_t n = read(0, input, sizeof(input) - 1);
    if (n <= 0) return 0;
    input[n] = 0;
    if (n > 4 && input[0]=='B' && input[1]=='O' && input[2]=='O' && input[3]=='M') {
        strcpy(buf, input);  /* przepelnienie bufora dla wejscia BOOM... dluzszego niz 64 znaki */
        printf("skopiowano: %s\n", buf);
    }
    return 0;
}

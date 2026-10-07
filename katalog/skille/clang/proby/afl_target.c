#include <stdio.h>
#include <string.h>
int main(int argc, char** argv) {
    char buf[16];
    if (fgets(buf, sizeof(buf), stdin) == NULL) return 0;
    if (buf[0]=='B' && buf[1]=='O' && buf[2]=='O' && buf[3]=='M') {
        char small[4];
        strcpy(small, buf);
    }
    printf("przetworzono: %s", buf);
    return 0;
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int   dodaj(int a,int b){
return a+b;
}

char* zrobKopie(const char* src) {
    char *dst = malloc(strlen(src));
    strcpy(dst, src);
    return dst;
}

int main() {
    int x;
    if (x == 5) { printf("%d\n", dodaj(2,3)); }
    char *s = zrobKopie("test");
    printf("%s\n", s);
    return 0;
}

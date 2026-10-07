#include <pthread.h>
#include <stdio.h>
int licznik = 0;
void* praca(void* arg) {
    for (int i = 0; i < 100000; i++) licznik++;
    return NULL;
}
int main(void) {
    pthread_t t1, t2;
    pthread_create(&t1, NULL, praca, NULL);
    pthread_create(&t2, NULL, praca, NULL);
    pthread_join(t1, NULL);
    pthread_join(t2, NULL);
    printf("licznik: %d\n", licznik);
    return 0;
}

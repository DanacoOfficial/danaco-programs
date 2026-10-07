#include <pthread.h>
#include <unistd.h>
pthread_mutex_t a = PTHREAD_MUTEX_INITIALIZER, b = PTHREAD_MUTEX_INITIALIZER;
void *w1(void *x){ pthread_mutex_lock(&a); usleep(100000); pthread_mutex_lock(&b); return 0; }
void *w2(void *x){ pthread_mutex_lock(&b); usleep(100000); pthread_mutex_lock(&a); return 0; }
int main(){ pthread_t t1,t2; pthread_create(&t1,0,w1,0); pthread_create(&t2,0,w2,0); pthread_join(t1,0); return 0; }

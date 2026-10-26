/* skill: samply · danaco-id-0864 · program: samply · plik: assets/obciazenie.c */
/* Program próbny: dwie funkcje liczące po ok. 1 s; gcc -O1 -g -fno-inline. Z niego nagrano profil-probny.json.gz. */
#include <stdio.h>
static double a(long n){volatile double s=0;for(long i=0;i<n;i++)s+=i*0.5;return s;}
static double b(long n){volatile double s=1;for(long i=1;i<n;i++)s+=1.0/i;return s;}
int main(void){double s=0;for(int k=0;k<10;k++){s+=a(30000000);s+=b(30000000);}printf("%.0f\n",s);return 0;}
/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. */

/* Material testowy - mala biblioteka dzielona (.so), typowy przypadek z rejestru programu:
   "awaria w zamknietej bibliotece" / "co robi binarka bez zrodel". */

int mnoz_i_dodaj(int a, int b, int c) {
    return a * b + c;
}

int czy_pierwsza(int n) {
    if (n < 2) {
        return 0;
    }
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) {
            return 0;
        }
    }
    return 1;
}

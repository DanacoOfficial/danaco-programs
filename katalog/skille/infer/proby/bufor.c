int suma_tablicy(int rozmiar) {
    int tablica[10];
    int suma = 0;
    for (int i = 0; i <= rozmiar; i++) {
        suma += tablica[i];
    }
    return suma;
}
int main() {
    return suma_tablicy(10);
}

// skill: jdb
// danaco-id: danaco-id-0742
// program: jdb
// plik: assets/Licz.java

/** Suma liczb od 1 do n w pętli: pułapka w wierszu 9 pokazuje zmienne wynik, i oraz argument n. */
public class Licz {
    static int suma(int n) {
        int wynik = 0;
        for (int i = 1; i <= n; i++) {
            wynik += i;
        }
        return wynik;
    }

    public static void main(String[] a) {
        System.out.println("suma=" + suma(4));
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `jdb` · danaco-id-0742 · plik `assets/Licz.java`

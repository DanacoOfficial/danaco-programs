// skill: jdb
// danaco-id: danaco-id-0742
// program: jdb
// plik: assets/Dziel.java

/** Średnia pustej tablicy: dzielenie przez zero w metodzie srednia do przechwycenia poleceniem catch. */
public class Dziel {
    static int srednia(int[] t) {
        int s = 0;
        for (int x : t) {
            s += x;
        }
        return s / t.length;
    }

    public static void main(String[] a) {
        System.out.println(srednia(new int[] {}));
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `jdb` · danaco-id-0742 · plik `assets/Dziel.java`

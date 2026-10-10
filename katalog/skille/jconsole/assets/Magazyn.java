// skill: jconsole
// danaco-id: danaco-id-0741
// program: jconsole
// plik: assets/Magazyn.java
package pl.danaco;

import java.util.ArrayList;
import java.util.List;

/** Mała aplikacja do ćwiczeń diagnostycznych: praca, wyciek pamięci albo zakleszczenie wątków. */
public class Magazyn {
    record Zamowienie(long numer, String klient, byte[] dane) { }

    static final List<Zamowienie> ZAMOWIENIA = new ArrayList<>();
    static final Object KASA = new Object();
    static final Object RAMPA = new Object();
    static volatile long wynik;

    static long przelicz(long n) {
        long s = 0;
        for (long i = 0; i < n; i++) {
            s += (i * 31) ^ (s >>> 3);
        }
        return s;
    }

    static void praca() {
        while (true) {
            wynik += przelicz(2_000_000);
            byte[] bufor = new byte[4096];
            wynik += bufor.length;
            spij(5);
        }
    }

    static void wyciek() {
        long numer = 0;
        while (true) {
            synchronized (ZAMOWIENIA) {
                ZAMOWIENIA.add(new Zamowienie(numer, "klient-" + numer, new byte[64]));
            }
            numer++;
            if (numer % 100 == 0) {
                spij(10);
            }
        }
    }

    static void zablokuj(Object pierwszy, Object drugi) {
        synchronized (pierwszy) {
            spij(300);
            synchronized (drugi) {
                wynik++;
            }
        }
    }

    static void spij(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(e);
        }
    }

    static void uruchom(String nazwa, Runnable zadanie) {
        Thread t = new Thread(zadanie, nazwa);
        t.setDaemon(true);
        t.start();
    }

    public static void main(String[] args) throws InterruptedException {
        String tryb = args.length > 0 ? args[0] : "praca";
        long sekundy = args.length > 1 ? Long.parseLong(args[1]) : 120;
        switch (tryb) {
            case "praca" -> uruchom("pracownik-1", Magazyn::praca);
            case "wyciek" -> uruchom("przyjmowanie-zamowien", Magazyn::wyciek);
            case "zakleszczenie" -> {
                uruchom("kasjer", () -> zablokuj(KASA, RAMPA));
                uruchom("magazynier", () -> zablokuj(RAMPA, KASA));
            }
            default -> throw new IllegalArgumentException("nieznany tryb: " + tryb);
        }
        System.out.println("gotowe " + tryb + " " + ProcessHandle.current().pid());
        Thread.sleep(sekundy * 1000);
        System.exit(0);
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `jconsole` · danaco-id-0741 · plik `assets/Magazyn.java`

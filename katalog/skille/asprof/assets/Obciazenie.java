// skill: asprof · danaco-id-0630 · program: asprof · plik: assets/Obciazenie.java
// Program próbny: java -cp . Obciazenie cpu|alloc|lock SEKUNDY — obciąża CPU, alokuje albo rywalizuje o blokadę.
import java.util.ArrayList;
import java.util.List;

public class Obciazenie {
    static final Object BLOKADA = new Object();
    static long licznik;

    static long liczPierwsze(int n) {
        long s = 0;
        for (int i = 2; i < n; i++) {
            boolean p = true;
            for (int d = 2; (long) d * d <= i; d++) if (i % d == 0) { p = false; break; }
            if (p) s += i;
        }
        return s;
    }

    static void inkrementuj() {
        synchronized (BLOKADA) {
            for (int i = 0; i < 2000; i++) licznik++;
        }
    }

    public static void main(String[] a) throws Exception {
        String tryb = a.length > 0 ? a[0] : "cpu";
        long koniec = System.currentTimeMillis() + 1000L * (a.length > 1 ? Integer.parseInt(a[1]) : 15);
        if (tryb.equals("lock")) {
            Runnable r = () -> { while (System.currentTimeMillis() < koniec) inkrementuj(); };
            Thread[] w = { new Thread(r), new Thread(r), new Thread(r) };
            for (Thread t : w) t.start();
            for (Thread t : w) t.join();
            return;
        }
        List<byte[]> trzymaj = new ArrayList<>();
        while (System.currentTimeMillis() < koniec) {
            if (tryb.equals("alloc")) {
                trzymaj.add(new byte[64 * 1024]);
                if (trzymaj.size() > 200) trzymaj.clear();
            } else {
                liczPierwsze(200_000);
            }
        }
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

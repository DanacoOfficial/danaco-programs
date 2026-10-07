public class Zamek {
    static final Object BLOKADA = new Object();
    static long licznik = 0;
    static void inkrementuj() {
        synchronized (BLOKADA) {
            for (int i = 0; i < 200000; i++) licznik++;
        }
    }
    public static void main(String[] args) throws Exception {
        Runnable praca = () -> {
            long koniec = System.currentTimeMillis() + 8000;
            while (System.currentTimeMillis() < koniec) inkrementuj();
        };
        Thread t1 = new Thread(praca);
        Thread t2 = new Thread(praca);
        Thread t3 = new Thread(praca);
        t1.start(); t2.start(); t3.start();
        t1.join(); t2.join(); t3.join();
        System.out.println("licznik=" + licznik);
    }
}

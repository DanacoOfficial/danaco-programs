public class Wyscig2 {
    private int licznik = 0;
    public synchronized void resetuj() {
        licznik = 0;
    }
    public void inkrementuj() {
        licznik++;
    }
    public static void main(String[] args) throws InterruptedException {
        Wyscig2 w = new Wyscig2();
        Thread t1 = new Thread(() -> { for (int i=0;i<1000;i++) w.inkrementuj(); });
        t1.start();
        w.resetuj();
        t1.join();
    }
}

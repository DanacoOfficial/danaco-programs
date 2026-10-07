public class Zagniezdz {
    static long praca(int glebokosc, long acc) {
        if (glebokosc <= 0) {
            for (int i = 0; i < 50000; i++) acc += i;
            return acc;
        }
        return praca(glebokosc - 1, acc + 1);
    }
    public static void main(String[] args) throws Exception {
        long s = 0;
        long koniec = System.currentTimeMillis() + 12000;
        while (System.currentTimeMillis() < koniec) {
            s += praca(5, s);
        }
        System.out.println("suma=" + s);
    }
}

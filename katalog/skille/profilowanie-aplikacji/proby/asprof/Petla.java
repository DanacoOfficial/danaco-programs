public class Petla {
    public static void main(String[] args) throws Exception {
        long s = 0;
        long koniec = System.currentTimeMillis() + 15000;
        while (System.currentTimeMillis() < koniec) {
            for (int i = 0; i < 1000000; i++) s += i;
        }
        System.out.println("suma=" + s);
    }
}

import java.util.ArrayList;
public class Alokacje {
    static byte[] przydziel(int rozmiar) {
        return new byte[rozmiar];
    }
    public static void main(String[] args) throws Exception {
        ArrayList<byte[]> trzymaj = new ArrayList<>();
        long koniec = System.currentTimeMillis() + 8000;
        int i = 0;
        while (System.currentTimeMillis() < koniec) {
            byte[] b = przydziel(1024 + (i % 50));
            if (i % 10 == 0) trzymaj.add(b);
            i++;
        }
        System.out.println("iteracje=" + i + " trzymane=" + trzymaj.size());
    }
}

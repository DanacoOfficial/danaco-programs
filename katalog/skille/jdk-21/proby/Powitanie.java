public class Powitanie {
    public static String zbuduj(String imie) {
        return "Witaj, " + imie + "! Łączymy się z serwerem Danaco.";
    }
    public static void main(String[] args) {
        System.out.println(zbuduj("Nexus"));
    }
}

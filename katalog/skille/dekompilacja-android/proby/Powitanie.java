public class Powitanie {
    private String imie;

    public Powitanie(String imie) {
        this.imie = imie;
    }

    public String przywitaj() {
        if (imie == null || imie.isEmpty()) {
            return "Witaj, nieznajomy!";
        }
        return "Witaj, " + imie + "!";
    }

    public static void main(String[] args) {
        Powitanie p = new Powitanie(args.length > 0 ? args[0] : null);
        System.out.println(p.przywitaj());
    }
}

// skill: findsecbugs
// danaco-id: danaco-id-0060
// program: findsecbugs
// plik: assets/Faktury.java
import java.io.BufferedReader;
import java.io.FileReader;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.Random;

public class Faktury {
    private Connection c;
    private String ostatniaNazwa;

    public String nazwa(String id) throws Exception {
        Statement s = c.createStatement();
        ResultSet r = s.executeQuery("SELECT nazwa FROM faktury WHERE id = '" + id + "'");
        if (r.next()) {
            return r.getString(1);
        }
        return null;
    }

    public String pierwszyWiersz(String sciezka) throws Exception {
        BufferedReader br = new BufferedReader(new FileReader(sciezka));
        return br.readLine();
    }

    public int losujNumer() {
        return new Random().nextInt();
    }

    public boolean taSamaNazwa(String a, String b) {
        return a == b;
    }

    public String bezpiecznyWiersz(String sciezka) throws Exception {
        try (BufferedReader br = new BufferedReader(new FileReader(sciezka))) {
            return br.readLine();
        }
    }

    public static void main(String[] args) throws Exception {
        Faktury f = new Faktury();
        System.out.println(f.taSamaNazwa(args[0], args[1]));
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `findsecbugs` · danaco-id-0060 · plik `assets/Faktury.java`

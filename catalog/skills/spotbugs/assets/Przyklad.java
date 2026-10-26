// skill: spotbugs
// danaco-id: danaco-id-0886
// program: spotbugs
// plik: assets/Przyklad.java
import java.sql.*;

public class Przyklad {
    public static void main(String[] args) throws Exception {
        String dane = null;
        System.out.println(dane.length());
    }

    public void zapytanie(Connection conn, String userInput) throws SQLException {
        Statement stmt = conn.createStatement();
        stmt.executeQuery("SELECT * FROM users WHERE name = '" + userInput + "'");
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `spotbugs` · danaco-id-0886 · plik `assets/Przyklad.java`

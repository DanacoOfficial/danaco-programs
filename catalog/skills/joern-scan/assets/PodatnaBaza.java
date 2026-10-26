/* skill: joern-scan | danaco-id: danaco-id-0068 | program: joern-scan | plik: assets/PodatnaBaza.java */
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class PodatnaBaza {
    public ResultSet szukaj(Connection polaczenie, String nazwisko) throws SQLException {
        Statement instrukcja = polaczenie.createStatement();
        return instrukcja.executeQuery("SELECT * FROM klienci WHERE nazwisko = '" + nazwisko + "'");
    }
}

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. */
/* Skill `joern-scan` · danaco-id-0068 · plik `assets/PodatnaBaza.java` */

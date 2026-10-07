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

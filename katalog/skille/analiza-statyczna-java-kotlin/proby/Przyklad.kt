import java.sql.Connection

class Przyklad {
    fun zapytanie(conn: Connection, userInput: String) {
        val stmt = conn.createStatement()
        stmt.executeQuery("SELECT * FROM users WHERE name = " + userInput)
    }
}

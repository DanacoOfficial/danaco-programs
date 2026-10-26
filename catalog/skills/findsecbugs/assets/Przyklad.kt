// skill: findsecbugs
// danaco-id: danaco-id-0060
// program: findsecbugs
// plik: assets/Przyklad.kt
import java.sql.Connection

class Przyklad {
    fun zapytanie(conn: Connection, userInput: String) {
        val stmt = conn.createStatement()
        stmt.executeQuery("SELECT * FROM users WHERE name = " + userInput)
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `findsecbugs` · danaco-id-0060 · plik `assets/Przyklad.kt`

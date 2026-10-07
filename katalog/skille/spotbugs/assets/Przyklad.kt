// skill: spotbugs
// danaco-id: danaco-id-0886
// program: spotbugs
// plik: assets/Przyklad.kt
import java.sql.Connection

class Przyklad {
    fun zapytanie(conn: Connection, userInput: String) {
        val stmt = conn.createStatement()
        stmt.executeQuery("SELECT * FROM users WHERE name = " + userInput)
    }
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `spotbugs` · danaco-id-0886 · plik `assets/Przyklad.kt`

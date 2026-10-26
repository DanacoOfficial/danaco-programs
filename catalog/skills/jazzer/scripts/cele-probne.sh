#!/bin/sh
# skill: jazzer
# danaco-id: danaco-id-1028
# program: jazzer
# plik: scripts/cele-probne.sh
# Zakłada w KATALOG i kompiluje JDK 21 trzy cele fuzzingu Jazzera:
#   CelBoom      fuzzerTestOneInput(byte[]): wyjątek, gdy dane zaczynają się od „BOOM” (płytki błąd)
#   CelParser    fuzzerTestOneInput(FuzzedDataProvider): parser rekordu „KWOTA:<liczba>;” z błędem
#                dzielenia przez zero ukrytym za prefiksem i warunkiem na liczbie (głęboki błąd)
#   CelBezpieczny  cel bez błędów (sesja kończy się limitem czasu, kod 0)
# Zapisuje też korpus/ z dwoma ziarnami. Wypisuje ścieżkę klas do --cp.
# Użycie: cele-probne.sh KATALOG
set -eu
K="${1:?podaj katalog}"
JAR=/danaco-nexus/danaco-programs/code/jazzer/program/jazzer_standalone.jar
JAVAC=/danaco-nexus/danaco-programs/code/java/jdk-21/bin/javac
mkdir -p "$K/src" "$K/klasy" "$K/korpus"
cat > "$K/src/CelBoom.java" <<'JAVA'
public class CelBoom {
    public static void fuzzerTestOneInput(byte[] dane) {
        if (dane.length >= 4 && dane[0] == 'B' && dane[1] == 'O' && dane[2] == 'O' && dane[3] == 'M') {
            throw new IllegalStateException("sygnatura BOOM w danych wejściowych");
        }
    }
}
JAVA
cat > "$K/src/CelParser.java" <<'JAVA'
import com.code_intelligence.jazzer.api.FuzzedDataProvider;

public class CelParser {
    static int udzial(String rekord) {
        if (!rekord.startsWith("KWOTA:") || !rekord.endsWith(";")) {
            return -1;
        }
        int kwota = Integer.parseInt(rekord.substring(6, rekord.length() - 1));
        int dzielnik = kwota > 1000 ? kwota - 1234 : 1;
        return 100 / dzielnik;
    }

    public static void fuzzerTestOneInput(FuzzedDataProvider dane) {
        try {
            udzial(dane.consumeRemainingAsString());
        } catch (NumberFormatException e) {
            return;
        }
    }
}
JAVA
cat > "$K/src/CelBezpieczny.java" <<'JAVA'
public class CelBezpieczny {
    public static void fuzzerTestOneInput(byte[] dane) {
        int suma = 0;
        for (byte b : dane) {
            suma += b & 0xff;
        }
        if (suma < 0) {
            throw new IllegalStateException("niemożliwe");
        }
    }
}
JAVA
printf 'zwykle dane' > "$K/korpus/zwykle"
printf 'KWOTA:5;' > "$K/korpus/rekord"
"$JAVAC" -cp "$JAR" -d "$K/klasy" "$K/src/CelBoom.java" "$K/src/CelParser.java" "$K/src/CelBezpieczny.java"
echo "$(cd "$K" && pwd)/klasy:$JAR"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jazzer` · danaco-id-1028 · plik `scripts/cele-probne.sh`

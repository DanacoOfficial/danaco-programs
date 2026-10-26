#!/bin/sh
# skill: pitest
# danaco-id: danaco-id-1045
# program: pitest
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt Java do prób pitest: pakiet pl.przyklad z klasą Kwoty (brutto, rabat od 1000,
# czyDodatnia, netto) i testem JUnit 5 KwotyTest ze słabymi asercjami (bez wartości granicznych,
# bez testu netto). Kompiluje JDK 21 do klasy/ i zapisuje w KATALOG/cp.txt ścieżkę klas: klasy/
# oraz jary JUnit 5.11 z pamięci Maven serwera (/danaco-nexus/danaco-cache/packages/maven) — do PITEST_CP.
# Użycie: projekt-probny.sh KATALOG
set -eu
K="${1:?podaj katalog}"
M=/danaco-nexus/danaco-cache/packages/maven
JAVAC=/danaco-nexus/danaco-programs/code/java/jdk-21/bin/javac
mkdir -p "$K/src/main/java/pl/przyklad" "$K/src/test/java/pl/przyklad"
cat > "$K/src/main/java/pl/przyklad/Kwoty.java" <<'JAVA'
package pl.przyklad;

public class Kwoty {
    public long brutto(long netto, int stawka) {
        return netto + netto * stawka / 100;
    }

    public long rabat(long kwota) {
        if (kwota >= 1000) {
            return kwota - kwota / 10;
        }
        return kwota;
    }

    public boolean czyDodatnia(long n) {
        return n > 0;
    }

    public long netto(long brutto) {
        return brutto * 100 / 123;
    }
}
JAVA
cat > "$K/src/test/java/pl/przyklad/KwotyTest.java" <<'JAVA'
package pl.przyklad;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class KwotyTest {
    @Test
    void brutto() {
        assertEquals(123, new Kwoty().brutto(100, 23));
    }

    @Test
    void rabat() {
        assertEquals(1800, new Kwoty().rabat(2000));
    }

    @Test
    void czyDodatnia() {
        assertTrue(new Kwoty().czyDodatnia(5));
    }
}
JAVA
JARY=""
for j in org/junit/jupiter/junit-jupiter-api/5.11.0/junit-jupiter-api-5.11.0.jar \
         org/junit/jupiter/junit-jupiter-engine/5.11.0/junit-jupiter-engine-5.11.0.jar \
         org/junit/platform/junit-platform-commons/1.11.0/junit-platform-commons-1.11.0.jar \
         org/junit/platform/junit-platform-engine/1.11.0/junit-platform-engine-1.11.0.jar \
         org/junit/platform/junit-platform-launcher/1.11.0/junit-platform-launcher-1.11.0.jar \
         org/opentest4j/opentest4j/1.3.0/opentest4j-1.3.0.jar \
         org/apiguardian/apiguardian-api/1.1.2/apiguardian-api-1.1.2.jar; do
  JARY="$JARY:$M/$j"
done
cd "$K"
"$JAVAC" -d klasy -cp "${JARY#:}" src/main/java/pl/przyklad/Kwoty.java src/test/java/pl/przyklad/KwotyTest.java
echo "klasy$JARY" > cp.txt
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pitest` · danaco-id-1045 · plik `scripts/projekt-probny.sh`

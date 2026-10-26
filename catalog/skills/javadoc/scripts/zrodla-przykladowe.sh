#!/bin/sh
# skill: javadoc
# danaco-id: danaco-id-0738
# program: javadoc
# plik: scripts/zrodla-przykladowe.sh
# Tworzy w bieżącym katalogu src/pl/danaco/faktury z dwiema klasami: Faktura (komentarze z polskimi
# znakami, metoda netto() bez komentarza) i Stawka (komentarze kompletne).
set -eu
mkdir -p src/pl/danaco/faktury
cat > src/pl/danaco/faktury/Faktura.java <<'JAVA'
package pl.danaco.faktury;

/** Faktura VAT z kwotą netto w groszach. */
public class Faktura {
    private final long netto;

    /**
     * Tworzy fakturę.
     * @param netto kwota netto w groszach
     */
    public Faktura(long netto) { this.netto = netto; }

    /**
     * Liczy kwotę brutto dla stawki — zażółć gęślą jaźń.
     * @param stawka stawka VAT w procentach
     * @return kwota brutto w groszach
     */
    public long brutto(int stawka) { return netto + netto * stawka / 100; }

    public long netto() { return netto; }
}
JAVA
cat > src/pl/danaco/faktury/Stawka.java <<'JAVA'
package pl.danaco.faktury;

/** Stawki VAT. */
public enum Stawka {
    /** Stawka podstawowa 23 %. */
    PODSTAWOWA
}
JAVA
echo "utworzono src/pl/danaco/faktury"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `javadoc` · danaco-id-0738 · plik `scripts/zrodla-przykladowe.sh`

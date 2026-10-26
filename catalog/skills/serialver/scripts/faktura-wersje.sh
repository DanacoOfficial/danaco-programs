#!/bin/sh
# skill: serialver
# danaco-id: danaco-id-0879
# program: serialver
# plik: scripts/faktura-wersje.sh
# Kompiluje w bieżącym katalogu klasę pl.danaco.Faktura (Serializable) w wybranej wersji razem
# z programem Zapis (zapisz PLIK | czytaj PLIK) do katalogu klas podanego jako drugi argument.
# Wersje: v1 — dwa pola; v2 — dodatkowa metoda opis(); v2-uid — jak v2, z jawnym serialVersionUID
# przekazanym jako trzeci argument (wartość wyliczona przez serialver dla v1).
set -eu
wersja=$1
klasy=$2
uid=${3:-}
mkdir -p "zrodla-$wersja/pl/danaco"
pole=""
metoda=""
[ "$wersja" = v1 ] || metoda='    public String opis() { return numer + " " + kwotaGroszy; }'
[ -z "$uid" ] || pole="    private static final long serialVersionUID = $uid;"
cat > "zrodla-$wersja/pl/danaco/Faktura.java" <<JAVA
package pl.danaco;

public class Faktura implements java.io.Serializable {
$pole
    public String numer = "FV/1/2026";
    public long kwotaGroszy = 12300;
$metoda
}
JAVA
cat > "zrodla-$wersja/Zapis.java" <<'JAVA'
import java.io.*;

public class Zapis {
    public static void main(String[] a) throws Exception {
        if (a[0].equals("zapisz")) {
            try (var o = new ObjectOutputStream(new FileOutputStream(a[1]))) {
                o.writeObject(new pl.danaco.Faktura());
            }
            System.out.println("zapisano");
        } else {
            try (var i = new ObjectInputStream(new FileInputStream(a[1]))) {
                System.out.println("odczytano: " + ((pl.danaco.Faktura) i.readObject()).numer);
            }
        }
    }
}
JAVA
javac -d "$klasy" "zrodla-$wersja/pl/danaco/Faktura.java" "zrodla-$wersja/Zapis.java"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `serialver` · danaco-id-0879 · plik `scripts/faktura-wersje.sh`

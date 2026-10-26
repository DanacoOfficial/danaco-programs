#!/bin/sh
# skill: jar
# danaco-id: danaco-id-0734
# program: jar
# plik: scripts/zrodla-przykladowe.sh
# Źródła Javy w bieżącym katalogu: aplikacja czytająca zasób, dwa warianty klasy do JAR wielowydaniowego
# (oraz wariant z innym API), biblioteka i aplikacja ładująca ją przez Class-Path.
set -eu
mkdir -p src/pl/danaco mr/baza/pl/danaco mr/v21/pl/danaco mr/v21-zmiana/pl/danaco lib/pl/danaco/util app/pl/danaco
cat > src/pl/danaco/Main.java <<'JAVA'
package pl.danaco;
public class Main {
    public static void main(String[] a) throws Exception {
        var in = Main.class.getResourceAsStream("/komunikat.txt");
        System.out.println(in == null ? "brak zasobu" : new String(in.readAllBytes(), "UTF-8").trim());
    }
}
JAVA
for wariant in baza v21 v21-zmiana; do
    case "$wariant" in
        baza) opis="wariant bazowy (Java 11)"; dodatek="" ;;
        v21) opis="wariant dla Java 21"; dodatek="" ;;
        *) opis="wariant dla Java 21"; dodatek="public static void dodatkowa() {}" ;;
    esac
    cat > "mr/$wariant/pl/danaco/Wersja.java" <<JAVA
package pl.danaco;
public class Wersja {
    public static String opis() { return "$opis"; }
    $dodatek
    public static void main(String[] a) { System.out.println(opis()); }
}
JAVA
done
cat > lib/pl/danaco/util/Tekst.java <<'JAVA'
package pl.danaco.util;
public class Tekst { public static String duze(String s) { return s.toUpperCase(); } }
JAVA
cat > app/pl/danaco/App.java <<'JAVA'
package pl.danaco;
public class App { public static void main(String[] a) { System.out.println(pl.danaco.util.Tekst.duze("zależność z Class-Path")); } }
JAVA
echo "utworzono źródła: src, mr, lib, app"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jar` · danaco-id-0734 · plik `scripts/zrodla-przykladowe.sh`

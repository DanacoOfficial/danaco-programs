#!/bin/sh
# skill: jpackage
# danaco-id: danaco-id-0753
# program: jpackage
# plik: scripts/aplikacja-przykladowa.sh
# Tworzy w bieżącym katalogu wejscie/faktury.jar (klasa pl.danaco.Main wypisuje argumenty i stertę)
# oraz okrojony runtime rt z samym java.base (jlink), gotowe do jpackage --runtime-image rt.
set -eu
mkdir -p src/pl/danaco wejscie
cat > src/pl/danaco/Main.java <<'JAVA'
package pl.danaco;
public class Main {
    public static void main(String[] a) {
        System.out.println("faktury " + String.join(",", a) + ", sterta " + Runtime.getRuntime().maxMemory() / 1048576 + " MB");
    }
}
JAVA
javac -d klasy src/pl/danaco/Main.java
jar --create --file wejscie/faktury.jar -C klasy .
jlink --add-modules java.base --strip-debug --no-header-files --no-man-pages --output rt
echo "utworzono wejscie/faktury.jar i rt"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jpackage` · danaco-id-0753 · plik `scripts/aplikacja-przykladowa.sh`

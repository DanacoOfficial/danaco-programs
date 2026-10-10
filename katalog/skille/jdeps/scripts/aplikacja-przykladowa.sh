#!/bin/sh
# skill: jdeps
# danaco-id: danaco-id-0744
# program: jdeps
# plik: scripts/aplikacja-przykladowa.sh
# Buduje w bieżącym katalogu app.jar: pakiet pl.danaco.app (logowanie java.logging, odwołanie do
# wewnętrznego sun.misc.Unsafe) zależy od pl.danaco.dane (JDBC z java.sql).
set -eu
mkdir -p src/pl/danaco/app src/pl/danaco/dane
cat > src/pl/danaco/dane/Baza.java <<'JAVA'
package pl.danaco.dane;
import java.sql.DriverManager;
public class Baza {
    public static int sterowniki() { return java.util.Collections.list(DriverManager.getDrivers()).size(); }
}
JAVA
cat > src/pl/danaco/app/Main.java <<'JAVA'
package pl.danaco.app;
import java.util.logging.Logger;
import pl.danaco.dane.Baza;
public class Main {
    public static void main(String[] a) {
        Logger.getLogger("app").info("start, wewnętrzne API: " + sun.misc.Unsafe.class.getName());
        System.out.println("sterowniki JDBC: " + Baza.sterowniki());
    }
}
JAVA
javac -Xlint:-options -nowarn -d klasy src/pl/danaco/dane/Baza.java src/pl/danaco/app/Main.java 2>/dev/null
jar --create --file app.jar --main-class pl.danaco.app.Main -C klasy .
echo "utworzono app.jar"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jdeps` · danaco-id-0744 · plik `scripts/aplikacja-przykladowa.sh`

#!/bin/sh
# skill: jmod
# danaco-id: danaco-id-0752
# program: jmod
# plik: scripts/modul-raport.sh
# Zakłada w bieżącym katalogu moduł JPMS pl.danaco.raport (src/), kompiluje go do mod/
# i dokłada plik konfiguracji conf/raport.properties do spakowania przez jmod --config.
set -eu
mkdir -p src/pl/danaco/raport conf
echo 'module pl.danaco.raport { exports pl.danaco.raport; }' > src/module-info.java
cat > src/pl/danaco/raport/Main.java <<'JAVA'
package pl.danaco.raport;

public class Main {
    public static void main(String[] args) {
        System.out.println("raport OK");
    }
}
JAVA
javac -d mod src/module-info.java src/pl/danaco/raport/Main.java
echo 'stawka=0.23' > conf/raport.properties
echo "utworzono moduł w mod/ i conf/raport.properties"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jmod` · danaco-id-0752 · plik `scripts/modul-raport.sh`

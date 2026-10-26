#!/usr/bin/env bash
# skill: scip-java
# danaco-id: danaco-id-0872
# program: scip-java
# plik: scripts/projekt-java-probny.sh
#
# Tworzy w bieżącym katalogu mały projekt Javy z klasą pl.przyklad.Ceny (metody brutto i main).
# Tryb json (domyślny): src/Ceny.java i scip-java.json — indeks przez javac, bez Mavena i sieci.
# Tryb maven: pom.xml i src/main/java/... — indeks przez prawdziwą kompilację Maven.
# Użycie: projekt-java-probny.sh [json|maven]
set -euo pipefail

tryb="${1:-json}"
klasa='package pl.przyklad;

public class Ceny {
    public static double brutto(double netto) { return netto * 1.23; }
    public static void main(String[] a) { System.out.println(brutto(100)); }
}'
if [ "$tryb" = "maven" ]; then
  mkdir -p src/main/java/pl/przyklad
  printf '%s\n' "$klasa" > src/main/java/pl/przyklad/Ceny.java
  cat > pom.xml <<'POM'
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>pl.przyklad</groupId>
  <artifactId>sklep</artifactId>
  <version>1.0</version>
  <properties>
    <maven.compiler.release>21</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>
</project>
POM
else
  mkdir -p src
  printf '%s\n' "$klasa" > src/Ceny.java
  printf '{"kind":"maven","jvm":"21","dependencies":[]}\n' > scip-java.json
fi
echo "projekt próbny ($tryb): $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scip-java` · danaco-id-0872 · plik `scripts/projekt-java-probny.sh`

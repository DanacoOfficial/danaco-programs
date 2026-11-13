---
name: scip-java
description: "Buduje indeks SCIP projektów Java, Kotlin i Scala przez kompilację z wtyczką semanticdb: Maven, Gradle, sbt albo sam javac według pliku scip-java.json; definicje, odwołania, nadpisania metod i dokumentacja zapisane w index.scip do odczytu poleceniem scip albo przez Sourcegraph. Używaj zawsze, gdy pada „zbuduj indeks kodu Javy albo Kotlina”, „gdzie jest używana ta klasa w całym repozytorium”, „mapa odwołań projektu Maven lub Gradle przed refaktoryzacją”, także przy zasilaniu narzędzi analizy kodu. Nawigację na żywo daje jdtls, kompilację mvn i gradle, odczyt indeksu scip, szukanie tekstu rg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scip-java, JDK 21); projekty Maven i Gradle pobierają zależności i wtyczkę przez sieć do /danaco-nexus/danaco-cache/packages/maven; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0872
  program: scip-java
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.13.1"
---

# scip-java

Kompiluje projekt z wtyczką kompilatora semanticdb, która dla każdego pliku źródłowego zapisuje
wystąpienia symboli z typami (`target/META-INF/scip/…`), a na końcu scala je w `index.scip`.
Kod, który się nie kompiluje, nie trafi do indeksu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wydanie | scip-java 0.13.1; `--version` wypisuje `0.0.0-SNAPSHOT` (tak zbudowana binarka, nie usterka) |
| JDK | 21 (`/danaco-nexus/danaco-programs/code/java/jdk-21`) |
| narzędzia budowania | rozpoznaje `pom.xml`, `build.gradle(.kts)`, `build.sbt`, `scip-java.json`; wymusza `--build-tool` |
| repozytorium Maven | wspólne `/danaco-nexus/danaco-cache/packages/maven` (zapis dla konta `danaco-official`) |
| czas | `scip-java.json` około 3 s, mały projekt Maven około 14 s |

Kiedy co innego: nawigacja na żywo — `jdtls`; sama kompilacja i testy — `mvn`, `gradle`; odczyt
i zapytania do indeksu — `scip`; tekst — `rg`.

## Przepisy

Projekt próbny tworzy `scripts/projekt-java-probny.sh` (`json` albo `maven`).

### Indeks bez Mavena: scip-java.json i javac

```bash przepis
bash "$SKILL_DIR/scripts/projekt-java-probny.sh" json >/dev/null
scip-java index --output index.scip > log 2>&1
grep -c 'jdk-21/bin/javac' log
scip stats --from index.scip 2>/dev/null | grep '"documents"'
scip snapshot --from index.scip --to ../podglad --strict=false >/dev/null 2>&1
grep -m1 -o 'definition scip-java maven . . pl/przyklad/Ceny#brutto()\.' ../podglad/src/Ceny.java
# oczekiwane: 1
# oczekiwane: "documents": 1
# oczekiwane: definition scip-java maven . . pl/przyklad/Ceny#brutto().
```

`scip-java.json` (`kind`, `jvm`, `dependencies` jako współrzędne Maven) opisuje projekt bez
narzędzia budowania — scip-java woła wtedy `javac` sam. Dobre dla katalogów źródeł bez `pom.xml`
i do szybkiego indeksu części kodu.

### Projekt Maven

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-java-probny.sh" maven >/dev/null
scip-java index --output index.scip > log 2>&1
grep -m1 -o 'BUILD SUCCESS' log
scip stats --from index.scip 2>/dev/null | grep '"documents"'
# oczekiwane: BUILD SUCCESS
# oczekiwane: "documents": 1
```

Maven pobiera wtyczki i zależności do `/danaco-nexus/danaco-cache/packages/maven`. Dla izolacji wydania
klienta albo w piaskownicy Nexusa (repozytorium tylko do odczytu) ustaw własne repozytorium z
wspólnym jako ogonem tylko do odczytu:
`MAVEN_OPTS="-Dmaven.repo.local=$PWD/.m2repo -Dmaven.repo.local.tail=/danaco-nexus/danaco-cache/packages/maven"`.

### Pośrednie pliki semanticdb

```bash przepis
bash "$SKILL_DIR/scripts/projekt-java-probny.sh" json >/dev/null
scip-java index --output index.scip --no-cleanup >/dev/null 2>&1
find target -name '*.scip' | sort
scip-java --version
# oczekiwane: target/META-INF/scip/src/Ceny.java.scip
# oczekiwane: scip-java version 0.0.0-SNAPSHOT
```

`--no-cleanup` zostawia częściowe indeksy plików w `--targetroot` (domyślnie `target/`) — przydatne
przy diagnozie, którego pliku brakuje w indeksie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak indeksu, `BUILD FAILURE` | błąd kompilacji projektu | najpierw `mvn -q compile` / `gradle compileJava` i naprawa |
| `AccessDeniedException: …/danaco-cache/packages/maven` | repozytorium bez prawa zapisu (piaskownica, obce konto) | `MAVEN_OPTS` z własnym `maven.repo.local` |
| pierwsze uruchomienie długie albo pada bez sieci | pobieranie wtyczki semanticdb i zależności | uruchom raz z siecią; potem działa z pamięci |
| `--version` 0.0.0-SNAPSHOT | sposób zbudowania binarki | wersja wydania to 0.13.1 |
| wiele modułów Gradle, indeks niepełny | moduły bez kompilacji w zadaniu | `--build-tool gradle`, sprawdź `scip stats` |

## Pliki paczki

- `scripts/projekt-java-probny.sh` — uruchom w pustym katalogu, gdy potrzebujesz projektu Javy do
  prób: `json` (javac bez sieci) albo `maven` (pełna kompilacja Maven).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scip-java` · danaco-id-0872 · plik `SKILL.md`

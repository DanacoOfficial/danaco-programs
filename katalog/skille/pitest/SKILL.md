---
name: pitest
description: "Testy mutacyjne kodu Java i Kotlin na JVM (PIT 1.30.0 z wtyczką JUnit 5): mutuje bajtkod klas (granice warunków, negacje, arytmetyka, wartości zwracane), uruchamia testy JUnit i podaje wynik mutacyjny, pokrycie linii, siłę testów oraz listę mutantów SURVIVED i NO_COVERAGE z klasą, metodą i wierszem; raporty HTML, XML i CSV, progi --mutationThreshold, --coverageThreshold, --testStrengthThreshold jako kontrola w CI, grupy mutatorów DEFAULTS i STRONGER. Używaj zawsze, gdy pada: czy testy Java naprawdę łapią błędy, jakość testów projektu Spring lub Kotlin, raport mutacji JVM przed wydaniem, wysoki coverage a błędy przechodzą — także gdy użytkownik nie wymienia pitest ani PIT."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pitest; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1045
  program: pitest
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "1.30.0"
---

# pitest — testy mutacyjne Java i Kotlin

PIT zmienia skompilowane klasy (mutanty), uruchamia na każdej zmianie testy, które pokrywają dany
wiersz, i liczy, ile mutantów testy wykryły. Mutant SURVIVED to brakujący przypadek albo słaba
asercja; NO_COVERAGE to kod, którego żaden test nie wykonuje.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pitest` → nakładka: `java -cp kod/pitest/program/lib/*:$PITEST_CP …MutationCoverageReport` |
| wersja | PIT 1.30.0, pitest-junit5-plugin 1.2.3, JDK 21 (`JAVA_HOME` nakładki) |
| ścieżka klas | **zmienna `PITEST_CP`**: klasy projektu, klasy testów i jary JUnit 5 (dwukropkami) |
| JUnit 5 | brak w pitest — jary z pamięci Maven: `/danaco-nexus/danaco-cache/packages/maven/org/junit/…` (5.11.0, platform 1.11.0, opentest4j 1.3.0, apiguardian 1.1.2) |
| kody wyjścia | 0; 1 wynik poniżej progu (`RuntimeException: Mutation score of N is below threshold`) |
| czas | klasa z 16 mutantami ok. 4 s |

W projektach Maven i Gradle wygodniej wtyczka `pitest-maven` (`mvn test-compile org.pitest:pitest-maven:mutationCoverage`)
albo `gradle-pitest-plugin` z `pitest-junit5-plugin` — ścieżkę klas składają same.

## Opcje (z `pitest --help`)

| Opcja | Znaczenie |
|---|---|
| `--targetClasses WZORZEC` | klasy do mutowania — dokładna nazwa albo pakiet produkcyjny |
| `--targetTests WZORZEC` | testy do uruchamiania |
| `--sourceDirs KATALOGI` | źródła (do raportu HTML z kodem) |
| `--reportDir KATALOG` | raporty; `--timestampedReports=false` — bez podkatalogu z datą |
| `--outputFormats HTML,XML,CSV` | formaty raportu |
| `--threads N` | wątki (na wspólnym serwerze 2) |
| `--mutators DEFAULTS\|STRONGER\|lista` | zestaw mutatorów |
| `--mutationThreshold N`, `--coverageThreshold N`, `--testStrengthThreshold N` | progi — kontrola w CI |
| `--excludedClasses`, `--excludedMethods` | wyłączenia (np. kod generowany) |
| `--timeoutConst ms`, `--failWhenNoMutations` | limity i zachowanie przy braku mutantów |

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada klasę `pl.przyklad.Kwoty` z testem JUnit 5 ze słabymi
asercjami, kompiluje JDK 21 i zapisuje ścieżkę klas w `cp.txt`.

### Przebieg i wynik

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
PITEST_CP=$(cat cp.txt) nice -n 10 pitest --reportDir pit --sourceDirs src/main/java --targetClasses pl.przyklad.Kwoty --targetTests 'pl.przyklad.*Test' --outputFormats CSV,HTML --threads 2 --timestampedReports=false > wynik.txt 2>&1; echo "kod=$?"
grep -E 'Generated 16|Line Coverage|Test strength' wynik.txt
ls pit/index.html
# oczekiwane: kod=0
# oczekiwane: Generated 16 mutations Killed 9 (56%)
# oczekiwane: 5/7 (71%)
# oczekiwane: Mutations with no coverage 4. Test strength 75%
# oczekiwane: pit/index.html
```

Wynik mutacyjny (56%) karze też kod bez testów; siła testów (75%) liczy tylko mutanty w kodzie pokrytym —
podawaj obie liczby.

### Lista zadań z CSV

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
PITEST_CP=$(cat cp.txt) nice -n 10 pitest --reportDir pit --sourceDirs src/main/java --targetClasses pl.przyklad.Kwoty --targetTests 'pl.przyklad.*Test' --outputFormats CSV --threads 2 --timestampedReports=false > /dev/null 2>&1
grep -E 'SURVIVED|NO_COVERAGE' pit/mutations.csv | cut -d, -f3-6 | sed 's/org.pitest.mutationtest.engine.gregor.mutators.//' | sort -u
# oczekiwane: ConditionalsBoundaryMutator,rabat,9,SURVIVED
# oczekiwane: ConditionalsBoundaryMutator,czyDodatnia,16,SURVIVED
# oczekiwane: returns.BooleanTrueReturnValsMutator,czyDodatnia,16,SURVIVED
# oczekiwane: MathMutator,netto,20,NO_COVERAGE
```

Kolumny CSV: plik, klasa, mutator, metoda, wiersz, status, test zabijający. Każdy SURVIVED to test do
dopisania: brak kwoty 1000 na granicy rabatu, brak `czyDodatnia(0)` i przypadku `false`; `netto()`
nie ma żadnego testu.

### Kontrola w CI z progiem

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
PITEST_CP=$(cat cp.txt) nice -n 10 pitest --reportDir pit --sourceDirs src/main/java --targetClasses pl.przyklad.Kwoty --targetTests 'pl.przyklad.*Test' --outputFormats CSV --threads 2 --timestampedReports=false --mutationThreshold 80 > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'Mutation score of 56 is below threshold of 80' wynik.txt
# oczekiwane: kod=1
# oczekiwane: Mutation score of 56 is below threshold of 80
```

### Wzorzec klas, który mutuje testy

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
PITEST_CP=$(cat cp.txt) nice -n 10 pitest --reportDir pit --sourceDirs src/main/java --targetClasses 'pl.przyklad.Kwoty*' --targetTests 'pl.przyklad.*Test' --outputFormats CSV --threads 2 --timestampedReports=false > /dev/null 2>&1
cut -d, -f2 pit/mutations.csv | sort | uniq -c
# oczekiwane: 16 pl.przyklad.Kwoty
# oczekiwane: 3 pl.przyklad.KwotyTest
```

`Kwoty*` łapie też `KwotyTest` i PIT mutuje sam test, psując wynik. Podawaj dokładną nazwę klasy
albo pakiet produkcyjny oddzielony od testów.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `Coverage generation minion exited abnormally! (UNKNOWN_ERROR)` | niepełny `PITEST_CP` (brak jarów JUnit 5) | klasy, testy i wszystkie jary JUnit 5 (z opentest4j i apiguardian) w `PITEST_CP` |
| „No mutations found” i kod błędu | zły `--targetClasses` | sprawdź pakiet i nazwę; `--failWhenNoMutations=false` tylko świadomie |
| mutowane są klasy testowe | wzorzec z gwiazdką na nazwie klasy | dokładna nazwa albo pakiet produkcyjny |
| raport w podkatalogu z datą | domyślne `timestampedReports` | `--timestampedReports=false` |
| kod 0 przy słabych testach | brak progu | `--mutationThreshold`, `--testStrengthThreshold` |
| długi przebieg na dużym projekcie | testy uruchamiane na mutant | zawęż `--targetClasses` do modułu, `--threads 2`, wtyczka Maven z historią przyrostową |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy potrzebujesz wzoru ścieżki klas z JUnit 5 z pamięci Maven albo chcesz sprawdzić działanie PIT |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pitest` · danaco-id-1045 · plik `SKILL.md`

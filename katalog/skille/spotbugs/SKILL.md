---
name: spotbugs
description: "SpotBugs 4.10.4 analizuje skompilowany kod bajtowy Javy i Kotlina (pliki .class, katalogi klas, JAR): dereferencje null, niezamknięte zasoby, błędne porównania, zła obsługa wyjątków, problemy współbieżności; raporty tekstowe, XML, HTML i SARIF dla CI. Sięgaj po ten skill przy zleceniach: przejrzyj kod Javy lub Kotlina analizatorem, znajdź błędy w klasach albo JAR bez źródeł, dodaj SpotBugs do CI, odczytaj kody zgłoszeń, wyłącz fałszywe alarmy, popraw wynik dla Kotlina. Podatności OWASP w tym samym kodzie to findsecbugs, reguły stylu na źródłach to pmd lub detekt."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program spotbugs: LGPL-2.1"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0886
  program: spotbugs
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.10.4"
---

# spotbugs

Skill programu `spotbugs`: analiza statyczna skompilowanego kodu JVM. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/`, `assets/` i opisane w sekcji „Pliki paczki”.

## 1. Do czego służy `spotbugs`

`spotbugs` 4.10.4 czyta skompilowany kod bajtowy (pliki `.class`, katalogi z klasami, pliki JAR) i szuka w nim
wzorców błędów. Nie potrzebuje źródeł, dlatego działa także na bibliotekach dostarczonych bez kodu.

Co wykrywa `spotbugs`:

- dereferencje wartości, która może być `null`,
- niezamknięte zasoby: `Statement`, `ResultSet`, strumienie,
- błędne porównania, na przykład `String == String`,
- pola, które nigdy nie są przypisane albo nie są używane,
- złą obsługę wyjątków i zignorowane wartości zwracane,
- problemy współbieżności,
- wzorce wydajnościowe i podejrzane konstrukcje,
- brak `serialVersionUID`.

Czego `spotbugs` nie robi:

- nie analizuje źródeł: najpierw kompilacja,
- nie pilnuje stylu ani nazw (to zadanie `pmd`, `checkstyle`, `detekt`, `ktlint`),
- nie wykrywa `null` przepływającego między metodami w zbudowanym projekcie tak jak `infer`,
- podatności OWASP w tym samym kodzie wykrywa osobny program `findsecbugs`.

## 2. Kiedy użyć `spotbugs`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| błędy w skompilowanych klasach lub JAR bez źródeł | `spotbugs` |
| przegląd jakości kodu Javy lub Kotlina | `spotbugs`, razem z `pmd` |
| raport do CI w SARIF, XML lub HTML | `spotbugs` |
| podatności OWASP (SQL injection, ścieżki plików, kryptografia) | `findsecbugs` |
| reguły dobrych praktyk na źródłach, duplikaty kodu | `pmd` |
| styl i zapachy Kotlina | `detekt`, `ktlint` |
| formatowanie Javy | `checkstyle` |
| `null` i wycieki między metodami | `infer` |
| własne reguły bezpieczeństwa na źródle | `semgrep` |
| automatyczna naprawa części zgłoszeń | `openrewrite` |

Reguła: przegląd zaczynaj od `spotbugs`, potem `findsecbugs` na tych samych klasach, na końcu `pmd` na
źródłach. Żadne z trzech narzędzi samo nie łapie wszystkiego (porównanie: `references/porownanie-narzedzi-jvm.md`).

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `spotbugs` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/spotbugs` |
| wersja | 4.10.4 |
| dziedzina w rejestrze | kod |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `spotbugs -textui -version` |
| powiązane programy | `findsecbugs`, `pmd`, `detekt`, `mvn`, `gradle` |
| biblioteka Kotlina | `/danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib/kotlin-stdlib.jar` |

Gdzie działa:

- na `danaco-nexus` polecenie `spotbugs` uruchamiasz po nazwie w powłoce,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Wymaganie wstępne: zainstalowany JDK do kompilacji próbek (`javac`) i budowy projektu (`mvn`, `gradle`).

## 4. Składnia

```bash
spotbugs -textui [opcje] KATALOG_KLAS_LUB_JAR
```

Tryb `-textui` jest podstawowym trybem wywołania z wiersza poleceń. Wywołanie z rejestru:

```bash
spotbugs -textui -effort:max -low -html -output spotbugs.html target/classes
```

### Opcje, które zna ten skill

| Opcja | Znaczenie |
|---|---|
| `-textui` | tryb tekstowy, bez okna |
| `-version` | wypisuje wersję |
| `-effort:max` | najdokładniejsza analiza |
| `-high` | tylko zgłoszenia o wysokiej pewności |
| `-medium` | wartość domyślna |
| `-low` | wszystkie zgłoszenia, także drobne |
| `-quiet` | bez komunikatów postępu |
| `-exitcode` | kod wyjścia różny od 0 przy znalezieniu zgłoszeń |
| `-sarif=plik` | raport SARIF dla CI |
| `-html` | raport HTML |
| `-output plik` | plik wynikowy raportu |
| `-exclude plik.xml` | ukrywa zgłoszenia dopasowane przez filtr |
| `-include plik.xml` | pokazuje wyłącznie zgłoszenia dopasowane przez filtr |
| `-auxclasspath ścieżki` | zależności analizowanego kodu, których nie analizujesz |

Zbiory progów są zagnieżdżone: `-high` zawiera się w `-medium`, a `-medium` w `-low` (sprawdzone 28.09.2026).
Domyślny próg to `-medium`, więc `-low` pokazuje także drobne uwagi, na przykład brak `serialVersionUID`.

### Co analizować

- Katalog klas z budowy: `target/classes` (Maven), `build/classes/java/main` (Gradle).
- Plik JAR z klasami.
- Klasy po ręcznej kompilacji: `javac -d klasy Plik.java`, potem `spotbugs -textui klasy`.

Analizuj świeże klasy. Analiza starych `.class` daje wynik bez zgłoszeń, mimo że w źródle błąd jest.

## 5. Jak czytać zgłoszenie

Przykład wiersza:

```text
H S SQL: Faktury.nazwa(String) passes a nonconstant String to an execute ...  At Faktury.java:[line 9]
```

- Pierwsza litera to pewność: `H` wysoka, `M` średnia, `L` niska. Nie jest to waga biznesowa.
- Druga litera to kategoria: `B` błąd poprawności, `S` bezpieczeństwo, `X` zasoby i reguły
  eksperymentalne, `C` styl i podejrzane konstrukcje, `D` podejrzany kod, `P` wydajność, `M` wielowątkowość,
  `I` internacjonalizacja.
- Skrót typu (`SQL`, `ES`, `OBL` i inne) wskazuje wzorzec. Pełny opis: raport HTML
  (`spotbugs -textui -low -html -output raport.html klasy`).
- Na końcu: klasa, metoda i numer wiersza.

Słownik typów, składnia filtrów i adnotacji: `references/kody-zgloszen-i-filtry.md`.

## 6. Triage

Kolejność przeglądu zgłoszeń `spotbugs`:

1. Kategoria `S` oraz kategoria `B` z pewnością `H`.
2. Zasoby: `X`, typy `OBL`, `ODR`, `OS`.
3. Kategorie `C` i `D`: przeglądaj, ale nie egzekwuj w CI na początku wdrożenia.

Zasady:

- zacznij od progu `-high`, gdy zespół widzi `spotbugs` po raz pierwszy,
- przejdź na domyślny `-medium`, gdy zgłoszenia `-high` są zamknięte,
- `-low` stosuj w przeglądach jednorazowych, nie w bramce.

## 7. CI: kody wyjścia, SARIF, HTML

Wywołanie bez `-exitcode` kończy się kodem 0, mimo że zgłoszenia istnieją. To najczęstsza przyczyna
„zielonego” CI przy błędach.

```bash
spotbugs -textui -low -quiet klasy ; echo $?            # 0, mimo zgłoszeń
spotbugs -textui -low -quiet -exitcode klasy ; echo $?  # 1, bramka
spotbugs -textui -low -sarif=wynik.sarif klasy          # raport SARIF
spotbugs -textui -low -html -output raport.html klasy   # raport HTML
```

Zasady dla CI:

1. Bramka wymaga `-exitcode`.
2. Raport SARIF zapisuj jako artefakt budowy; tego formatu używa skanowanie kodu w GitHub.
3. Raport HTML służy do czytania opisów wzorców przez ludzi.
4. Próg w CI ustal świadomie (`-medium` albo `-high`), a nie `-low`.
5. Stary projekt: zapisz obecne zgłoszenia jako bazę i blokuj tylko nowe (rozdział 8).

## 8. Wyjątki i fałszywe alarmy

### Filtr XML

Plik filtra podajesz opcją `-exclude`:

```bash
spotbugs -textui -low -exclude wylaczenia.xml klasy
```

Plik wzorcowy: `assets/wylaczenia.xml` (wyłącza `SQL_NONCONSTANT_STRING_PASSED_TO_EXECUTE`). Zasady:

- zawężaj wyjątek do klasy lub pakietu,
- zapisz w komentarzu XML, dlaczego wyjątek jest uzasadniony,
- `-exclude` filtruje wynik, a nie analizę, więc czas analizy się nie skraca,
- `-include` działa odwrotnie: pokazuje tylko dopasowane zgłoszenia (stopniowe wdrażanie).

### Adnotacja w kodzie

`@SuppressFBWarnings(value = "...", justification = "...")` wyłącza zgłoszenie dla elementu. Zawsze podawaj
`justification`.

### Stary projekt z dużą liczbą zgłoszeń

1. Zapisz obecne zgłoszenia jako bazę (SARIF lub XML).
2. Blokuj tylko nowe zgłoszenia względem bazy.
3. Wtyczki Maven i Gradle mają `-baseline`; w wierszu poleceń porównuj listy typów i lokalizacji.

## 9. Projekty Maven i Gradle

1. Zbuduj projekt: `mvn -q compile` (Maven) albo budowa Gradle.
2. Analizuj katalog wynikowy: `target/classes` lub `build/classes/java/main`.
3. Podaj zależności przez `-auxclasspath`.

Bez `-auxclasspath` pojawia się komunikat „The following classes needed for analysis were missing”, a część
wzorców nie działa. Wiersze w raporcie z numerem wiersza źródła pojawiają się tylko wtedy, gdy klasy zawierają
informację debug.

## 10. Kotlin

- `spotbugs` działa na bajtkodzie Kotlina. `pmd` Kotlina nie analizuje.
- Nie analizuj jaru zbudowanego z `kotlinc -include-runtime`. Razem z kodem trafia cała biblioteka standardowa
  i wynik zawiera około 3900 zgłoszeń z wnętrza Kotlina (sprawdzone 28.09.2026).
- Kompiluj do katalogu i podaj bibliotekę standardową przez `-auxclasspath`.

```bash
kotlinc Przyklad.kt -d klasy-kt
spotbugs -textui -low -auxclasspath /danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib/kotlin-stdlib.jar klasy-kt
```

- Typy Kotlina chronią przed `null`, więc część wzorców `NP` nie wystąpi; typy platformowe z Javy mogą je
  powodować.
- Styl i zapachy Kotlina: `detekt`, `ktlint`.

## 11. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja programu

```bash przepis
spotbugs -textui -version
# oczekiwane: 4.10.4
```

### Przepis 2: analiza klasy z błędem null i SQL

```bash przepis
cp $SKILL_DIR/assets/Przyklad.java .
mkdir klasy
javac -d klasy Przyklad.java
spotbugs -textui -effort:max -low klasy
# oczekiwane: Null pointer dereference
```

Klasa `Przyklad` ma dereferencję `null` w `main` i zapytanie SQL sklejane z parametru.

### Przepis 3: analiza klasy z wieloma wadami

```bash przepis
cp $SKILL_DIR/assets/Faktury.java .
mkdir klasy
javac -d klasy Faktury.java
n=$(spotbugs -textui -effort:max -low klasy | grep -cE '^[HML] ')
echo zgloszen=$n
# oczekiwane: zgloszen=9
```

Klasa `Faktury` zawiera SQL sklejany z parametru, niezamknięte zasoby, `String ==`, `new Random().nextInt()` i
pole nigdy nieprzypisane. Pomiar z 02.10.2026: 9 zgłoszeń w 2,5 s.

### Przepis 4: kod wyjścia bez bramki i z bramką

```bash przepis
cp $SKILL_DIR/assets/Przyklad.java .
mkdir klasy
javac -d klasy Przyklad.java
spotbugs -textui -low -quiet klasy > /dev/null; echo bez-flagi=$?
spotbugs -textui -low -quiet -exitcode klasy > /dev/null; echo z-flaga=$?
# oczekiwane: bez-flagi=0
# oczekiwane: z-flaga=1
```

### Przepis 5: raport SARIF dla CI

```bash przepis
cp $SKILL_DIR/assets/Faktury.java .
mkdir klasy
javac -d klasy Faktury.java
spotbugs -textui -low -sarif=wynik.sarif klasy > /dev/null
test -s wynik.sarif && echo sarif-utworzony
# oczekiwane: sarif-utworzony
```

### Przepis 6: raport HTML

```bash przepis
cp $SKILL_DIR/assets/Faktury.java .
mkdir klasy
javac -d klasy Faktury.java
spotbugs -textui -effort:max -low -html -output spotbugs.html klasy
test -s spotbugs.html && echo html-utworzony
# oczekiwane: html-utworzony
```

### Przepis 7: filtr wyłączający zgłoszenie SQL

```bash przepis
cp $SKILL_DIR/assets/Przyklad.java $SKILL_DIR/assets/wylaczenia.xml .
mkdir klasy
javac -d klasy Przyklad.java
n=$(spotbugs -textui -low -exclude wylaczenia.xml klasy | grep -c 'SQL:' || true)
echo sql-zgloszen=$n
# oczekiwane: sql-zgloszen=0
```

### Przepis 8: Kotlin kompilowany do katalogu

```bash przepis
cp $SKILL_DIR/assets/Przyklad.kt .
kotlinc Przyklad.kt -d klasy-kt
spotbugs -textui -low -auxclasspath /danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib/kotlin-stdlib.jar klasy-kt
echo analiza-kotlin-zakonczona
# limit: 300
# oczekiwane: analiza-kotlin-zakonczona
```

### Przepis 9: projekt Maven

```bash przepis-bez-uruchomienia
# powód: wymaga projektu Maven z plikiem pom.xml i pobierania zależności
mvn -q compile
spotbugs -textui -effort:max -low -html -output spotbugs.html target/classes
```

## 12. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI zielone mimo zgłoszeń | kod wyjścia 0 bez flagi | `-exitcode` |
| `classes needed for analysis were missing` | brak zależności | `-auxclasspath` |
| tysiące zgłoszeń z `kotlin.*` | jar z `-include-runtime` | kompilacja do katalogu |
| brak zgłoszeń, a błąd jest | analizowano stare `.class` | przebuduj przed analizą |
| `-exclude` nie skraca czasu | filtr działa na wyniku | to zachowanie normalne |
| zbyt wiele drobnych zgłoszeń | próg `-low` | `-medium` albo `-high` |
| raport bez numerów wierszy | klasy bez informacji debug | kompilacja z informacją debug |
| zgłoszenie z nieznanym skrótem | wzorzec spoza słownika | raport HTML ma opis wzorca |
| wyjątek zbyt szeroki | filtr bez klasy lub pakietu | zawęź `Match` do klasy |

## 13. Weryfikacja wyniku

1. Polecenie kończy się bez błędu środowiska: `spotbugs -textui -version` wypisuje wersję.
2. Analizowane klasy są świeże: kompilacja przed analizą.
3. Liczba zgłoszeń ma sens względem rozmiaru kodu; tysiące zgłoszeń z `kotlin.*` oznaczają jar z
   biblioteką standardową.
4. W CI sprawdź kod wyjścia z `-exitcode` na klasie z błędem.
5. Raport SARIF jest niepusty: `test -s wynik.sarif`.
6. Zgłoszenia o pewności `H` w kategoriach `S` i `B` mają właściciela i termin naprawy.

## 14. Scenariusze zleceń

### Scenariusz A: przegląd jakości klas Javy

1. Skompiluj źródła do katalogu klas.
2. Uruchom `spotbugs -textui -effort:max -low klasy`.
3. Posortuj zgłoszenia według rozdziału 6.
4. Uruchom `findsecbugs` na tych samych klasach, a `pmd` na źródłach.
5. Zgłoś ustalenia z klasą, metodą i numerem wiersza.

### Scenariusz B: bramka SpotBugs w CI

1. Zbuduj projekt.
2. Uruchom `spotbugs -textui -medium -quiet -exitcode -sarif=wynik.sarif target/classes`.
3. Zapisz `wynik.sarif` jako artefakt.
4. Dla starego projektu ustaw bazę i blokuj tylko nowe zgłoszenia.

### Scenariusz C: fałszywy alarm

1. Ustal klasę i wzorzec zgłoszenia.
2. Napisz filtr XML zawężony do klasy (wzór: `assets/wylaczenia.xml`) albo `@SuppressFBWarnings` z `justification`.
3. Uruchom `spotbugs` z `-exclude` i sprawdź, że zgłoszenie zniknęło, a inne pozostały.
4. Zapisz w komentarzu, dlaczego wyjątek jest uzasadniony.

### Scenariusz D: kod Kotlina

1. Skompiluj do katalogu (`kotlinc ... -d klasy-kt`), nie do jaru z biblioteką.
2. Uruchom `spotbugs` z `-auxclasspath` wskazującym `kotlin-stdlib.jar`.
3. Styl sprawdź osobno programami `detekt` i `ktlint`.

### Scenariusz E: JAR bez źródeł

1. Uruchom `spotbugs -textui -low plik.jar`.
2. Dołącz `-auxclasspath` z zależnościami, jeśli raport zgłasza brakujące klasy.
3. Numery wierszy w raporcie pojawią się tylko wtedy, gdy JAR zawiera informację debug.

## 15. Lista kontrolna

Przed analizą:

- [ ] kod jest skompilowany świeżo,
- [ ] wskazano katalog klas albo JAR,
- [ ] zależności podano przez `-auxclasspath`,
- [ ] próg dobrano do celu (`-high`, `-medium`, `-low`),
- [ ] dla Kotlina nie użyto jaru z `-include-runtime`.

Po analizie:

- [ ] kod wyjścia zgodny z oczekiwaniem (z `-exitcode` w CI),
- [ ] zgłoszenia kategorii `S` i `B` o pewności `H` przejrzane,
- [ ] wyjątki zawężone i uzasadnione,
- [ ] raport zapisany (SARIF, XML lub HTML).

## 16. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| bajtkod | skompilowana postać kodu JVM, plik `.class` |
| pewność | `H`, `M`, `L`: pewność wykrycia wzorca |
| kategoria | grupa tematyczna zgłoszenia, jedna litera |
| triage | wstępny podział zgłoszeń według ważności |
| SARIF | format wymiany wyników analizy statycznej |
| filtr | plik `FindBugsFilter` z regułami dopasowania |
| baza zgłoszeń | zapisany stan zgłoszeń, od którego blokuje się tylko nowe |
| `-auxclasspath` | ścieżka zależności, których `spotbugs` nie analizuje |
| fałszywy alarm | zgłoszenie, które po przeglądzie okazało się błędne |

## 17. Łączenie z innymi programami

- `findsecbugs`: ta sama analiza z wtyczką bezpieczeństwa.
- `pmd`: reguły na źródłach, duplikaty (`pmd cpd`).
- `infer`: `null` i wycieki między metodami; JDK służy do kompilacji i `javap`.
- `kotlinc`, `detekt`, `ktlint`: Kotlin.
- `checkstyle`: konwencje formatowania Javy.
- `openrewrite`: automatyczna naprawa części zgłoszeń.
- `semgrep`: własne reguły bezpieczeństwa na źródle.
- `mvn`, `gradle`: budowa projektu przed analizą.

## 18. Licencja programu

- `spotbugs`: LGPL-2.1.
- Find Security Bugs (osobny program `findsecbugs`): LGPL-3.0.
- `pmd` (osobny program): BSD (styl BSD-4-Clause).

Licencje dotyczą programów, nie raportów z ich użycia.

## 19. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kody-zgloszen-i-filtry.md` | gdy trzeba odczytać wiersz zgłoszenia, wyłączyć fałszywy alarm filtrem albo zawęzić wynik |
| `references/porownanie-narzedzi-jvm.md` | gdy wybierasz narzędzie analizy JVM albo ustalasz, czy dany problem wykryje `spotbugs` |
| `assets/Faktury.java` | gdy potrzebujesz klasy z wieloma wadami do próby analizy (przepisy 3, 5 i 6) |
| `assets/Przyklad.java` | gdy potrzebujesz małej klasy z błędem `null` i SQL (przepisy 2, 4 i 7) |
| `assets/Przyklad.kt` | gdy potrzebujesz próbki Kotlina (przepis 8) |
| `assets/wylaczenia.xml` | gdy potrzebujesz wzorca filtra `-exclude` (przepis 7) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spotbugs` · danaco-id-0886 · plik `SKILL.md`

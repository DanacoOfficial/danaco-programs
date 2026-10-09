---
name: findsecbugs
description: "findsecbugs (Find Security Bugs 1.14.0 na SpotBugs) wykrywa podatności OWASP w skompilowanym kodzie bajtowym Javy i Kotlina: wstrzyknięcia SQL, LDAP i XPath, dostęp do plików ze ścieżki z parametru, słabą kryptografię, przewidywalny Random, XSS; zgłoszenia ogólne SpotBugs dodaje do tego samego raportu. Sięgaj po ten skill przy zleceniach: audyt bezpieczeństwa aplikacji Java, SQL injection w kodzie Java, sprawdź podatności w klasach lub JAR, odczytaj kody SEC, wyłącz fałszywe alarmy kryptografii testowej. Źródła bez kompilacji to semgrep z regułami Java, zwykłe błędy poprawności to spotbugs."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program findsecbugs: LGPL-3.0 (wtyczka Find Security Bugs); SpotBugs: LGPL-2.1"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0060
  program: findsecbugs
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.14.0"
---

# findsecbugs

Skill programu `findsecbugs`: audyt bezpieczeństwa skompilowanego kodu JVM. Ten plik jest rdzeniem i mapą
paczki; szczegóły tematyczne leżą w plikach `references/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `findsecbugs`

`findsecbugs` to SpotBugs z dołączoną wtyczką Find Security Bugs 1.14.0. Czyta skompilowany kod bajtowy
(pliki `.class`, katalogi klas, JAR) i szuka podatności z listy OWASP. Zgłoszenia ogólne SpotBugs
(zasoby, `null`, porównania) trafiają do tego samego raportu.

Co wykrywa `findsecbugs`:

- wstrzyknięcie SQL (`SECSQLIJDBC`), także LDAP i XPath,
- dostęp do plików ze ścieżki przekazanej w parametrze, path traversal (`SECPTI`),
- przewidywalny generator liczb losowych w kontekście bezpieczeństwa (`SECPR`),
- słabą kryptografię,
- XSS,
- zgłoszenia ogólne SpotBugs: niezamknięte zasoby, `String ==`, pola nigdy nieprzypisane.

Czego `findsecbugs` nie robi:

- nie analizuje źródeł bez kompilacji (do tego `semgrep` z regułami Java),
- nie wykonuje analizy przepływu danych na zbudowanej bazie jak `codeql`,
- nie wykrywa `null` przepływającego między metodami jak `infer`,
- nie ocenia stylu.

## 2. Kiedy użyć `findsecbugs`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| audyt bezpieczeństwa aplikacji Java lub Kotlin | `findsecbugs` |
| SQL injection w kodzie Java | `findsecbugs` |
| podatności w JAR bez źródeł | `findsecbugs` |
| źródła bez kompilacji | `semgrep` z regułami Java |
| zapytania przepływu danych na bazie kodu | `codeql` |
| zwykłe błędy poprawności bez wtyczki bezpieczeństwa | `spotbugs` |
| dobre praktyki i duplikaty na źródłach | `pmd` |
| `null` i wycieki między metodami | `infer` |

Reguła: przegląd bezpieczeństwa uruchamiaj na świeżo skompilowanych klasach. Gdy projekt nie daje się
skompilować, wybierz `semgrep` na źródłach.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `findsecbugs` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/findsecbugs` |
| wersja | 1.14.0 |
| dziedzina w rejestrze | bezpieczenstwo |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `findsecbugs -version` |
| powiązane programy | `spotbugs`, `codeql`, `semgrep` |
| biblioteka Kotlina | `/danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib/kotlin-stdlib.jar` |

Gdzie działa:

- na `danaco-nexus` polecenie `findsecbugs` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Wymaganie wstępne: JDK do kompilacji (`javac`) i budowy projektu (`mvn`, `gradle`).

## 4. Składnia

```bash
findsecbugs [opcje] KATALOG_KLAS_LUB_JAR
```

Nakładka `findsecbugs` sama dodaje tryb tekstowy. Dopisanie `-textui` kończy się błędem (stwierdzone 02.10.2026).
Wywołanie z rejestru zawiera `-textui` w opisie przykładu, ale w tej instalacji należy go pominąć:

```bash
findsecbugs -low -quiet klasy
```

### Opcje, które zna ten skill

| Opcja | Znaczenie |
|---|---|
| `-version` | wypisuje wersję |
| `-low` | wszystkie zgłoszenia, także o niskiej pewności |
| `-quiet` | bez komunikatów postępu |
| `-auxclasspath ścieżki` | zależności analizowanego kodu, których nie analizujesz |

Pozostałe opcje SpotBugs (`-high`, `-exitcode`, `-exclude`, `-include`, `-html`, `-sarif=`) opisuje
program `spotbugs`; w nakładce `findsecbugs` sprawdź je na próbce przed użyciem w CI.

### Co analizować

- Katalog klas z budowy: `target/classes` (Maven), `build/classes/java/main` (Gradle).
- Plik JAR z klasami.
- Klasy po ręcznej kompilacji: `javac -d klasy Plik.java`, potem `findsecbugs -low -quiet klasy`.

Analizuj świeże klasy. Analiza starych `.class` może pominąć błąd, który w źródle już istnieje.

## 5. Jak czytać zgłoszenie

Przykład wiersza zgłoszenia bezpieczeństwa:

```text
M S SECSQLIJDBC: Faktury.nazwa(String) ... At Faktury.java:[line 18]
```

- Pierwsza litera to pewność: `H` wysoka, `M` średnia, `L` niska.
- Druga litera to kategoria: `S` bezpieczeństwo, `B` błąd poprawności, `X` zasoby, `C` styl i podejrzane
  konstrukcje, `D` podejrzany kod, `P` wydajność, `M` wielowątkowość, `I` internacjonalizacja.
- Skrót typu: typy wtyczki bezpieczeństwa mają przedrostek `SEC` (`SECSQLIJDBC`, `SECPTI`, `SECPR`).
- Na końcu: klasa, metoda i numer wiersza.

Zgłoszenie o pewności `M` z kategorii `S` jest w praktyce poważne. Nie ignoruj go dlatego, że nie ma `H`.

Triage, filtry i wyjątki: `references/triage-i-wyjatki.md`.

## 6. Triage zgłoszeń bezpieczeństwa

Kolejność przeglądu:

1. Kategoria `S` z typami `SEC...`: najpierw pewność `H`, potem `M`, potem `L`.
2. Wstrzyknięcia SQL, LDAP i XPath.
3. Ścieżki plików z parametrów.
4. Kryptografia i losowość.
5. Zgłoszenia ogólne SpotBugs po zgłoszeniach bezpieczeństwa.

Dla każdej podatności ustal źródło danych, miejsce użycia i to, czy po drodze jest walidacja albo zapytanie
parametryzowane. Szczegóły i tabela napraw: `references/triage-i-wyjatki.md`.

## 7. Fałszywe alarmy

Najczęstsze źródło fałszywych alarmów to kryptografia testowa. Zasady:

- nie wyłączaj typu zgłoszenia w całym projekcie, zawęź wyjątek do klasy lub pakietu,
- oznaczaj wyjątki w pliku filtrów XML, nie w kodzie produkcyjnym,
- zapisz w komentarzu, dlaczego wyjątek jest uzasadniony,
- po dodaniu wyjątku uruchom analizę ponownie i sprawdź, że zniknęło tylko zamierzone zgłoszenie.

Składnia filtra jest taka jak w `spotbugs` (`FindBugsFilter` z elementami `Match`, `Bug`, `Class`,
`Package`). Przed użyciem filtra w bramce CI sprawdź go na próbce.

## 8. Projekty Maven i Gradle

1. Zbuduj projekt: `mvn -q compile` (Maven) albo budowa Gradle.
2. Analizuj katalog wynikowy.
3. Podaj zależności przez `-auxclasspath`.

Bez zależności pojawia się komunikat „classes needed for analysis were missing”, a część wzorców nie działa.
Uwaga z rejestru: analiza dotyczy skompilowanych klas lub JAR, więc najpierw zbuduj projekt.

## 9. Kotlin

- `findsecbugs` działa na bajtkodzie Kotlina.
- Nie analizuj jaru zbudowanego z `kotlinc -include-runtime`: wynik zawiera około 3900 zgłoszeń z wnętrza
  biblioteki standardowej (sprawdzone 28.09.2026).
- Kompiluj do katalogu i podaj bibliotekę standardową przez `-auxclasspath`.

```bash
kotlinc Przyklad.kt -d klasy-kt
findsecbugs -low -quiet -auxclasspath /danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib/kotlin-stdlib.jar klasy-kt
```

## 10. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: sprawdzenie, że program działa

```bash przepis
findsecbugs -version >/dev/null 2>&1 && echo dziala
# oczekiwane: dziala
```

### Przepis 2: kompilacja próbki

```bash przepis
cp $SKILL_DIR/assets/Przyklad.java .
mkdir klasy
javac -d klasy Przyklad.java
test -s klasy/Przyklad.class && echo klasy-gotowe
# oczekiwane: klasy-gotowe
```

### Przepis 3: wstrzyknięcie SQL w klasie Przyklad

```bash przepis
cp $SKILL_DIR/assets/Przyklad.java .
mkdir klasy
javac -d klasy Przyklad.java
findsecbugs -low -quiet klasy
# oczekiwane: SECSQLIJDBC
```

### Przepis 4: klasa z wieloma wadami, zgłoszenia ogólne i bezpieczeństwa

```bash przepis
cp $SKILL_DIR/assets/Faktury.java .
mkdir klasy
javac -d klasy Faktury.java
n=$(findsecbugs -low -quiet klasy | grep -cE '^[HML] ')
echo zgloszen=$n
# oczekiwane: zgloszen=12
```

Pomiar z 02.10.2026: 12 zgłoszeń w 1,4 s, z czego 9 ogólnych i 3 dotyczące bezpieczeństwa.

### Przepis 5: typy bezpieczeństwa w klasie Faktury

```bash przepis
cp $SKILL_DIR/assets/Faktury.java .
mkdir klasy
javac -d klasy Faktury.java
findsecbugs -low -quiet klasy > wynik.txt
for typ in SECSQLIJDBC SECPTI SECPR; do
  grep -q "$typ" wynik.txt && echo "znaleziono-$typ"
done
# oczekiwane: znaleziono-SECSQLIJDBC
# oczekiwane: znaleziono-SECPTI
# oczekiwane: znaleziono-SECPR
```

### Przepis 6: próg `-low` nie daje mniej zgłoszeń niż domyślny

```bash przepis
cp $SKILL_DIR/assets/Faktury.java .
mkdir klasy
javac -d klasy Faktury.java
domyslny=$(findsecbugs -quiet klasy | grep -cE '^[HML] ')
niski=$(findsecbugs -low -quiet klasy | grep -cE '^[HML] ')
test "$niski" -ge "$domyslny" && echo niski-nie-mniejszy
# oczekiwane: niski-nie-mniejszy
```

### Przepis 7: Kotlin kompilowany do katalogu

```bash przepis
cp $SKILL_DIR/assets/Przyklad.kt .
kotlinc Przyklad.kt -d klasy-kt
findsecbugs -low -quiet -auxclasspath /danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib/kotlin-stdlib.jar klasy-kt
echo analiza-kotlin-zakonczona
# limit: 300
# oczekiwane: analiza-kotlin-zakonczona
```

### Przepis 8: projekt Maven

```bash przepis-bez-uruchomienia
# powód: wymaga projektu Maven z plikiem pom.xml i pobierania zależności
mvn -q compile
findsecbugs -low -quiet target/classes
```

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `findsecbugs -textui` kończy się błędem | nakładka sama dodaje tryb tekstowy | `findsecbugs -low klasy` |
| brak zgłoszeń, a podatność jest | analizowano stare `.class` | przebuduj przed analizą |
| `classes needed for analysis were missing` | brak zależności | `-auxclasspath` |
| tysiące zgłoszeń z `kotlin.*` | jar z `-include-runtime` | kompilacja do katalogu |
| fałszywe alarmy przy kryptografii testowej | kod testowy z celowo słabym algorytmem | wyjątek w pliku filtrów zawężony do klasy |
| analiza źródeł bez kompilacji | `findsecbugs` czyta tylko bajtkod | `semgrep` z regułami Java |
| zgłoszenie `M S` pominięte | błędne założenie, że tylko `H` jest groźne | przejrzyj `M` i `L` kategorii `S` |
| zbyt długa lista | `-low` obejmuje wszystko | zacznij od `H` kategorii `S` |
| brak numerów wierszy | klasy bez informacji debug | kompilacja z informacją debug |

## 12. Weryfikacja wyniku

1. `findsecbugs -version` kończy się bez błędu.
2. Klasy są świeże: kompilacja tuż przed analizą.
3. W raporcie widać typy `SEC...` dla znanej wadliwej próbki (`assets/Faktury.java` daje `SECSQLIJDBC`,
   `SECPTI` i `SECPR`).
4. Liczba zgłoszeń ma sens względem kodu; tysiące zgłoszeń z `kotlin.*` to jar z biblioteką.
5. Każde zgłoszenie kategorii `S` ma decyzję: naprawa albo uzasadniony wyjątek.
6. Po naprawie powtórz analizę i sprawdź, że zgłoszenie zniknęło.

## 13. Scenariusze zleceń

### Scenariusz A: audyt bezpieczeństwa aplikacji Java

1. Zbuduj projekt (`mvn -q compile`).
2. Uruchom `findsecbugs -low -quiet target/classes` z zależnościami w `-auxclasspath`.
3. Przejrzyj zgłoszenia `SEC...` w kolejności z rozdziału 6.
4. Dla każdej podatności zapisz typ, klasę, metodę, wiersz, pewność i rekomendowaną naprawę.
5. Dodaj `spotbugs` dla zgłoszeń ogólnych, jeśli raport ma być pełny.

### Scenariusz B: SQL injection w kodzie

1. Skompiluj klasy.
2. Uruchom `findsecbugs -low -quiet klasy`.
3. Szukaj `SECSQLIJDBC`.
4. Naprawa: zapytanie parametryzowane (`PreparedStatement`) zamiast sklejania łańcucha.
5. Powtórz analizę.

### Scenariusz C: fałszywy alarm w kodzie testowym

1. Ustal klasę i typ zgłoszenia.
2. Napisz filtr XML zawężony do klasy testowej i opatrz komentarzem uzasadnienia.
3. Uruchom ponownie i sprawdź, że znikło tylko to zgłoszenie.

### Scenariusz D: kod Kotlina

1. Skompiluj do katalogu (`kotlinc ... -d klasy-kt`), nie do jaru z biblioteką.
2. Uruchom `findsecbugs` z `-auxclasspath` wskazującym `kotlin-stdlib.jar`.

### Scenariusz E: JAR bez źródeł

1. Uruchom `findsecbugs -low -quiet plik.jar`.
2. Dołącz zależności przez `-auxclasspath`, jeśli raport zgłasza brakujące klasy.

### Scenariusz F: projekt, którego nie da się skompilować

`findsecbugs` nie ma tu zastosowania. Użyj `semgrep` z regułami Java na źródłach.

## 14. Lista kontrolna

Przed analizą:

- [ ] kod jest skompilowany świeżo,
- [ ] wskazano katalog klas albo JAR,
- [ ] zależności podano przez `-auxclasspath`,
- [ ] pominięto `-textui`,
- [ ] dla Kotlina nie użyto jaru z `-include-runtime`.

Po analizie:

- [ ] zgłoszenia `SEC...` przejrzane w kolejności pewności,
- [ ] naprawy i wyjątki zapisane z uzasadnieniem,
- [ ] wyjątki zawężone do klasy lub pakietu,
- [ ] analiza powtórzona po naprawach.

## 15. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| OWASP | lista najczęstszych podatności aplikacji |
| SQL injection | wstrzyknięcie SQL przez sklejanie zapytania z danych wejściowych |
| path traversal | dostęp do pliku spoza dozwolonego katalogu przez ścieżkę z parametru |
| przewidywalny Random | `java.util.Random` użyty tam, gdzie liczba ma znaczenie bezpieczeństwa |
| `SEC...` | przedrostek typów zgłoszeń wtyczki bezpieczeństwa |
| pewność | `H`, `M`, `L`: pewność wykrycia wzorca |
| fałszywy alarm | zgłoszenie, które po przeglądzie okazało się błędne |
| filtr | plik `FindBugsFilter` z regułami dopasowania |

## 16. Łączenie z innymi programami

- `spotbugs`: ta sama analiza bez wtyczki bezpieczeństwa, opcje CI (`-exitcode`, `-sarif=`, `-html`).
- `semgrep`: reguły Java na źródłach bez kompilacji, własne reguły bezpieczeństwa.
- `codeql`: zapytania przepływu danych na zbudowanej bazie.
- `pmd`: reguły dobrych praktyk i duplikaty na źródłach.
- `infer`: `null` i wycieki między metodami.
- `mvn`, `gradle`: budowa projektu przed analizą.

## 17. Mapa: podatność, typ zgłoszenia, naprawa

| Podatność | Typ zgłoszenia | Zwykła naprawa |
|---|---|---|
| wstrzyknięcie SQL | `SECSQLIJDBC` | `PreparedStatement` z parametrami zamiast sklejania łańcucha |
| ścieżka pliku z parametru | `SECPTI` | normalizacja ścieżki i sprawdzenie, że mieści się w dozwolonym katalogu |
| przewidywalny generator liczb | `SECPR` | `java.security.SecureRandom`, gdy liczba ma znaczenie bezpieczeństwa |
| niezamknięty zasób | `ODR`, `OS`, `OBL` | `try-with-resources` |
| porównanie `String ==` | `ES` | `equals` |
| pole nigdy nieprzypisane | `UwF` | przypisanie albo usunięcie pola |

Tabela obejmuje typy potwierdzone na klasie `assets/Faktury.java`. Inne typy `SEC...` napotkasz w pracy z
własnym kodem; opis wzorca i sposób naprawy zawiera raport.

## 18. Pomiary czasu

Pomiar z 02.10.2026 na klasie `Faktury`:

| Wywołanie | Czas | Zgłoszenia |
|---|---|---|
| `spotbugs -textui -effort:max -low klasy` | 2,5 s | 9 |
| `findsecbugs -low -quiet klasy` | 1,4 s | 12 |
| `pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache` | 1,3 s | 6, kod wyjścia 4 |

Wnioski:

1. `findsecbugs` zgłasza więcej niż samo `spotbugs`, bo dodaje typy `SEC...`.
2. Czas analizy małych klas jest rzędu sekund; duże projekty skaluj do rozmiaru katalogu klas.
3. Wszystkie trzy narzędzia można uruchomić pod rząd w jednym przeglądzie.

## 19. Szablon wpisu raportu o podatności

Dla każdej podatności zapisz wpis w tej samej kolejności pól:

1. Typ zgłoszenia i pewność (na przykład `SECSQLIJDBC`, `M`).
2. Klasa, metoda i numer wiersza.
3. Źródło danych (parametr metody, plik, żądanie).
4. Miejsce użycia (zapytanie, ścieżka, generator).
5. Skutek: co może zrobić atakujący.
6. Naprawa: konkretna zmiana w kodzie.
7. Status: otwarte, naprawione albo wyjątek uzasadniony.
8. Sprawdzenie po naprawie: powtórna analiza bez tego zgłoszenia.

Zasady raportu:

- opisuj tylko to, co potwierdza raport i kod; domysłów nie wpisuj jako faktów,
- nie wklejaj do raportu sekretów znalezionych w kodzie, wskaż tylko ich lokalizację,
- jedno zgłoszenie to jeden wpis, nawet gdy kilka wpisów ma tę samą naprawę.

## 20. Przeglądy cykliczne

Gdy analiza ma wejść do stałego procesu:

1. Ustal katalog klas, który buduje CI, i uruchamiaj `findsecbugs` po każdej budowie.
2. Zapisz stan wyjściowy zgłoszeń jako bazę.
3. Na każdej zmianie raportuj tylko zgłoszenia nowe względem bazy.
4. Raz na jakiś czas porównaj pełny wynik z bazą, żeby wyjątki nie przesłoniły nowych problemów.
5. Wyjątki przeglądaj razem z właścicielem kodu; wyjątek bez uzasadnienia usuń.

## 20a. Decyzje przy niejednoznacznym zgłoszeniu

| Sytuacja | Decyzja |
|---|---|
| dane pochodzą z zaufanego źródła, ale zgłoszenie jest `M S` | sprawdź, czy źródło jest naprawdę zaufane; udokumentuj decyzję |
| dane są walidowane przed użyciem | potwierdź walidację w kodzie, dopiero potem uzasadnij wyjątek |
| zgłoszenie dotyczy klasy testowej | zawęź wyjątek do klasy testowej, nie wyłączaj typu w całym projekcie |
| zgłoszenie dotyczy biblioteki bez źródeł | zgłoś właścicielowi biblioteki albo ogranicz użycie |
| zgłoszenie powraca po naprawie | sprawdź, czy analizujesz świeże klasy |

Zasada: wątpliwość rozstrzyga człowiek z dostępem do kodu i kontekstu użycia, a decyzję zapisujesz w
raporcie razem z uzasadnieniem.

## 21. Licencja programu

- Find Security Bugs (wtyczka w `findsecbugs`): LGPL-3.0.
- SpotBugs (silnik): LGPL-2.1.

Licencje dotyczą programów, nie raportów z ich użycia.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/triage-i-wyjatki.md` | gdy trzeba ustalić kolejność przeglądu podatności, wyłączyć fałszywy alarm albo wdrożyć analizę w istniejącym projekcie |
| `references/porownanie-narzedzi-jvm.md` | gdy wybierasz narzędzie analizy JVM albo ustalasz, czy dany problem wykryje `findsecbugs` |
| `assets/Faktury.java` | gdy potrzebujesz klasy z wieloma wadami do próby analizy (przepisy 4 do 6) |
| `assets/Przyklad.java` | gdy potrzebujesz małej klasy z błędem `null` i SQL (przepisy 2 i 3) |
| `assets/Przyklad.kt` | gdy potrzebujesz próbki Kotlina (przepis 7) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `findsecbugs` · danaco-id-0060 · plik `SKILL.md`

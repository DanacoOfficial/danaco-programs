---
skill: findsecbugs
danaco-id: danaco-id-0060
program: findsecbugs
plik: references/porownanie-narzedzi-jvm.md
temat: "Które narzędzie widzi który problem: findsecbugs, spotbugs, pmd, infer, semgrep; pomiar na klasie Faktury"
---

# Porównanie narzędzi analizy kodu JVM

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz narzędzie do audytu bezpieczeństwa aplikacji Java, gdy `findsecbugs` niczego nie
zgłosiło, a podatność istnieje, oraz gdy trzeba ustalić, czy dany problem wykryje `findsecbugs`,
`spotbugs`, `pmd` czy `semgrep`.

## Co które narzędzie widzi

| Narzędzie | Wejście | Mocna strona | Słabsza |
|---|---|---|---|
| `findsecbugs` | skompilowane `.class` lub `.jar` | wstrzyknięcia SQL, LDAP i XPath, ścieżki plików, słaba kryptografia, przewidywalny `Random`, XSS | źródła bez kompilacji |
| `spotbugs` | to samo wejście, bez wtyczki bezpieczeństwa | niezamknięte zasoby, `==` na `String`, pola nigdy nieprzypisane, wyjątki | styl, nazwy |
| `pmd check` | źródła `.java`, bez kompilacji | dobre praktyki, projekt klasy, zasoby, `equals` | bajtkod i Kotlin |
| `semgrep` | źródła, własne reguły | reguły Javy na źródłach bez kompilacji | analiza bajtkodu |
| `codeql` | baza zbudowana z kodu | zapytania przepływu danych | wymaga budowy bazy |
| `infer` | zbudowany projekt | `null` i wycieki między metodami | |

Wersje sprawdzone 02.10.2026: `findsecbugs` 1.14.0, `spotbugs` 4.10.4, `pmd` 7.28.0. `findsecbugs` jest
SpotBugs z dołączoną wtyczką Find Security Bugs, więc raport zawiera także zgłoszenia ogólne `spotbugs`.

## Pomiar na klasie Faktury

Klasa `assets/Faktury.java` zawiera zapytanie SQL sklejane z parametru, ścieżkę pliku z parametru,
`Statement`, `ResultSet` i `BufferedReader` bez zamknięcia, `String == String`, `new Random().nextInt()` oraz
pole nigdy nieprzypisane.

| Wywołanie | Czas | Zgłoszenia |
|---|---|---|
| `spotbugs -textui -effort:max -low klasy` | 2,5 s | 9 |
| `findsecbugs -low -quiet klasy` | 1,4 s | 12 (9 oraz 3 dotyczące bezpieczeństwa) |
| `pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache` | 1,3 s | 6, kod wyjścia 4 |

## Który problem wykryje które narzędzie

| Problem | SpotBugs | findsecbugs | PMD |
|---|---|---|---|
| SQL sklejany z parametru | `H S SQL` | dodatkowo `M S SECSQLIJDBC` | nie |
| ścieżka pliku z parametru | nie | `M S SECPTI` | nie |
| `java.util.Random` | `H B DMI` (tworzony raz) | dodatkowo `M S SECPR` (przewidywalny) | nie |
| niezamknięte zasoby | `ODR`, `OS`, `OBL` | jak SpotBugs | `CloseResource` trzy razy |
| `String ==` | `H B ES` | jak SpotBugs | `UseEqualsToCompareStrings` |
| pole nigdy nieprzypisane | `UwF`, `NP` | jak SpotBugs | nie |
| brak pakietu | nie | nie | `NoPackage` |

Trzy zgłoszenia bezpieczeństwa, których nie ma w samym `spotbugs`: `SECSQLIJDBC` (SQL), `SECPTI` (ścieżka
pliku, path traversal), `SECPR` (przewidywalny generator liczb losowych).

Nie zgłosił nikt: `nazwa(id).length()` przy metodzie `nazwa()` zwracającej `null`. To zadanie dla `infer`
albo adnotacji `@Nullable`.

## Reguła doboru

1. Audyt bezpieczeństwa skompilowanej aplikacji Java: `findsecbugs`.
2. Zwykłe błędy poprawności w tym samym kodzie: `spotbugs` (zgłoszenia ogólne są też w raporcie `findsecbugs`).
3. Tylko źródła, bez kompilacji: `semgrep` z regułami Java albo `pmd`.
4. Analiza przepływu danych na zbudowanej bazie: `codeql`.
5. Własne reguły bezpieczeństwa: `semgrep`.

## Kotlin

- `findsecbugs` działa na bajtkodzie Kotlina, `pmd` Kotlina nie analizuje.
- Nie analizuj jaru zbudowanego z `kotlinc -include-runtime`: wynik zawiera około 3900 zgłoszeń z wnętrza
  biblioteki standardowej (sprawdzone 28.09.2026).
- Kompiluj do katalogu (`kotlinc Plik.kt -d klasy-kt`) i podaj bibliotekę standardową przez
  `-auxclasspath /danaco-nexus/danaco-programs/code/kotlin/program/kotlinc/lib/kotlin-stdlib.jar`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `findsecbugs` · danaco-id-0060 · plik `references/porownanie-narzedzi-jvm.md`

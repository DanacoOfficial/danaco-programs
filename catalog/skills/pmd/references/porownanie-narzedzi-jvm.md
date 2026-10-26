---
skill: pmd
danaco-id: danaco-id-0817
program: pmd
plik: references/porownanie-narzedzi-jvm.md
temat: "Które narzędzie widzi który problem: pmd, spotbugs, findsecbugs, checkstyle, detekt, openrewrite; pomiar na klasie Faktury"
---

# Porównanie narzędzi analizy kodu JVM

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz narzędzie do przeglądu jakości kodu Javy, gdy `pmd` niczego nie zgłosiło, a błąd
istnieje, oraz gdy trzeba ustalić, czy dany problem wykryje `pmd`, `spotbugs` czy `findsecbugs`.

## Co które narzędzie widzi

| Narzędzie | Wejście | Mocna strona | Słabsza |
|---|---|---|---|
| `pmd check` | źródła `.java`, bez kompilacji | dobre praktyki, projekt klasy, zasoby, `equals`; reguły Apex i podstawowe reguły Kotlina | bajtkod, przepływ między metodami |
| `pmd cpd` | źródła w wielu językach | skopiowany kod | |
| `spotbugs` | skompilowane `.class` lub `.jar` | przepływ w bajtkodzie: zasoby, `==` na `String`, pola nigdy nieprzypisane, wyjątki | styl, nazwy |
| `findsecbugs` | jak `spotbugs` z wtyczką bezpieczeństwa | wstrzyknięcia SQL, LDAP i XPath, ścieżki plików, słaba kryptografia | |
| `checkstyle` | źródła Javy | konwencje formatowania | |
| `detekt`, `ktlint` | źródła Kotlina | styl i zapachy Kotlina | |
| `openrewrite` | źródła | automatyczne poprawki | |
| `infer` | zbudowany projekt | `null` i wycieki między metodami | |

Wersje sprawdzone 02.10.2026: `pmd` 7.28.0, `spotbugs` 4.10.4, `findsecbugs` 1.14.0.

## Pomiar na klasie Faktury

Klasa `assets/Faktury.java` zawiera zapytanie SQL sklejane z parametru, `Statement`, `ResultSet` i
`BufferedReader` bez zamknięcia, `String == String`, `new Random().nextInt()` oraz pole nigdy nieprzypisane.

| Wywołanie | Czas | Zgłoszenia |
|---|---|---|
| `pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache` | 1,3 s | 7, kod wyjścia 4 (pomiar 10.10.2026) |
| `spotbugs -textui -effort:max -low klasy` | 2,5 s | 9 |
| `findsecbugs -low -quiet klasy` | 1,4 s | 12 |

## Który problem wykryje które narzędzie

| Problem | PMD | SpotBugs | findsecbugs |
|---|---|---|---|
| niezamknięte zasoby | `CloseResource` trzy razy | `ODR`, `OS`, `OBL` | jak SpotBugs |
| `String ==` | `UseEqualsToCompareStrings`, `CompareObjectsWithEquals` | `H B ES` | jak SpotBugs |
| brak pakietu | `NoPackage` | nie | nie |
| SQL sklejany z parametru | nie | `H S SQL` | dodatkowo `SECSQLIJDBC` |
| ścieżka pliku z parametru | nie | nie | `SECPTI` |
| `java.util.Random` | nie | `H B DMI` | dodatkowo `SECPR` |
| pole nigdy nieprzypisane | `UnusedPrivateField` (`ostatniaNazwa`) | `UwF`, `NP` | jak SpotBugs |

Nie zgłosił nikt: `nazwa(id).length()` przy metodzie `nazwa()` zwracającej `null`. To zadanie dla `infer`
albo adnotacji `@Nullable`.

## Reguła doboru

1. Przegląd jakości źródeł Javy, bez kompilacji: `pmd check`.
2. Skopiowany kod, także w wielu językach: `pmd cpd`.
3. Błędy w skompilowanym kodzie albo JAR bez źródeł: `spotbugs`.
4. Podatności OWASP: `findsecbugs`.
5. Styl Kotlina: `detekt`, `ktlint`. Formatowanie Javy: `checkstyle`.
6. Automatyczne poprawki: `openrewrite`.
7. Przegląd pełny: `spotbugs`, `findsecbugs` i `pmd` razem; żadne samo nie łapie wszystkiego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pmd` · danaco-id-0817 · plik `references/porownanie-narzedzi-jvm.md`

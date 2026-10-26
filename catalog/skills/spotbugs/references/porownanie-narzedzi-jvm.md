---
skill: spotbugs
danaco-id: danaco-id-0886
program: spotbugs
plik: references/porownanie-narzedzi-jvm.md
temat: "Które narzędzie widzi który problem: SpotBugs, findsecbugs, pmd, infer, detekt, checkstyle; pomiar na klasie Faktury"
---

# Porównanie narzędzi analizy kodu JVM

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz narzędzie do przeglądu kodu Javy albo Kotlina, gdy `spotbugs` niczego nie
zgłosiło, a błąd istnieje, oraz gdy trzeba ustalić, czy dany problem wykryje `spotbugs`, `findsecbugs`
czy `pmd`.

## Co które narzędzie widzi

| Narzędzie | Wejście | Mocna strona | Słabsza |
|---|---|---|---|
| `spotbugs` | skompilowane `.class` lub `.jar` | przepływ w bajtkodzie: niezamknięte zasoby, `==` na `String`, pola nigdy nieprzypisane, obsługa wyjątków | styl, nazwy |
| `findsecbugs` | jak `spotbugs` z wtyczką bezpieczeństwa | wstrzyknięcia SQL, LDAP i XPath, ścieżki plików, słaba kryptografia, przewidywalny `Random` | |
| `pmd check` | źródła `.java`, bez kompilacji | dobre praktyki, projekt klasy, zasoby, `equals` | bajtkod i Kotlin |
| `pmd cpd` | źródła | duplikaty | |
| `infer` | zbudowany projekt z przechwyconą budową | `null` i wycieki między metodami | |
| `detekt`, `ktlint` | źródła Kotlina | styl i zapachy Kotlina | |
| `checkstyle` | źródła Javy | konwencje formatowania | |

Wersje sprawdzone 02.10.2026: `spotbugs` 4.10.4, `findsecbugs` 1.14.0, `pmd` 7.28.0. Przegląd składa się
z trzech narzędzi razem; żadne samo nie łapie wszystkiego.

## Pomiar na klasie Faktury

Klasa `assets/Faktury.java` zawiera zapytanie SQL sklejane z parametru, `Statement`, `ResultSet` i
`BufferedReader` bez zamknięcia, `String == String`, `new Random().nextInt()` oraz pole `Connection`
nigdy nieprzypisane.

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

Nie zgłosił nikt: `nazwa(id).length()` przy metodzie `nazwa()` zwracającej `null`. To zadanie dla `infer`
albo adnotacji `@Nullable`.

## Reguła doboru

1. Szukasz błędów w skompilowanym kodzie (zasoby, `null`, porównania, współbieżność): `spotbugs`.
2. Szukasz podatności OWASP w tym samym kodzie: `findsecbugs`.
3. Masz tylko źródła albo chcesz reguł dobrych praktyk i wykrywania duplikatów: `pmd`.
4. Szukasz `null` i wycieków między metodami: `infer`.
5. Styl Kotlina: `detekt`, `ktlint`. Formatowanie Javy: `checkstyle`.
6. Własne reguły bezpieczeństwa na źródle: `semgrep`.
7. Automatyczna naprawa części zgłoszeń: `openrewrite` (reguły `staticanalysis`).

## Kotlin

- `spotbugs` i `findsecbugs` działają na bajtkodzie Kotlina, `pmd` nie analizuje Kotlina.
- Nie analizuj jaru zbudowanego z `kotlinc -include-runtime`: razem z kodem trafia cała biblioteka
  standardowa i wynik zawiera około 3900 zgłoszeń z wnętrza Kotlina (sprawdzone 28.09.2026).
- Kompiluj do katalogu: `kotlinc Plik.kt -d klasy`, a bibliotekę standardową podaj przez
  `-auxclasspath /danaco-nexus/danaco-programs/code/kotlin/program/kotlinc/lib/kotlin-stdlib.jar`.
- Kotlin ma `null-safety` w typach, więc część wzorców `NP` nie wystąpi. Typy platformowe z Javy mogą je
  jednak powodować.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spotbugs` · danaco-id-0886 · plik `references/porownanie-narzedzi-jvm.md`

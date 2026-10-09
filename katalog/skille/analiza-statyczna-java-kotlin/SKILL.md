---
name: analiza-statyczna-java-kotlin
description: "Analiza statyczna kodu JVM: SpotBugs 4.10 (wzorce błędów w bajtkodzie Javy i Kotlina — zasoby, porównania, null, wydajność), Find Security Bugs (SQL injection, ścieżki plików, przewidywalny Random) i PMD 7 (reguły na źródle Javy, CPD — duplikaty). Uczy czytania kodów zgłoszeń (priorytet, kategoria), triage, wyjątków, kodów wyjścia i SARIF do CI, pułapki Kotlina (-include-runtime). Sięgaj przy „przejrzyj kod Javy/Kotlina analizatorem”, „sprawdź bezpieczeństwo aplikacji Java”, „SpotBugs/PMD w CI”, „duplikaty kodu Java”."
---

# SpotBugs, Find Security Bugs, PMD — analiza kodu JVM

## 1. Co które narzędzie widzi

| Narzędzie | Wejście | Mocna strona | Słabsza |
|---|---|---|---|
| `spotbugs` | skompilowane `.class`/`.jar` | błędy w przepływie bajtkodu: niezamknięte zasoby, `==` na `String`, pola nigdy nieprzypisane, zła obsługa wyjątków | styl, nazwy |
| `findsecbugs` | jak SpotBugs + wtyczka bezpieczeństwa | SQL/LDAP/XPath injection, path traversal, słaba kryptografia, przewidywalny `Random` | — |
| `pmd check` | źródła `.java` (bez kompilacji) | dobre praktyki, projekt klasy, zasoby, `equals`; `pmd cpd` — duplikaty | nie widzi bajtkodu ani Kotlina |
| `infer` (skill) | budowa przechwycona | null i wycieki między metodami | |
| `detekt`/`ktlint` | źródła Kotlin | styl i zapachy Kotlina | |
| `checkstyle` | źródła Java | konwencje formatowania | |

Wersje (02.10.2026): `spotbugs 4.10.4`, `findsecbugs` (SpotBugs + FSB), `pmd 7`. Przegląd: SpotBugs
+ FindSecBugs + PMD razem; żadne samo nie łapie wszystkiego.

## 2. Przepis: jedna klasa, trzy narzędzia (sprawdzone 02.10.2026)

`Faktury.java`: zapytanie SQL sklejane z parametru, `Statement`/`ResultSet`/`BufferedReader` bez
zamknięcia, `String == String`, `new Random().nextInt()`, pole `Connection c` nigdy nieprzypisane.

```bash
javac -d klasy src/Faktury.java
spotbugs -textui -effort:max -low klasy                   # 2,5 s, 9 zgłoszeń
findsecbugs -low -quiet klasy                             # 1,4 s, 12 zgłoszeń (9 + 3 bezpieczeństwa)
pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache    # 1,3 s, 6 zgłoszeń, kod 4
```

| Problem | SpotBugs | FindSecBugs | PMD |
|---|---|---|---|
| SQL sklejany z parametru | `H S SQL` | + `M S SECSQLIJDBC` | — |
| ścieżka pliku z parametru | — | `M S SECPTI` | — |
| `java.util.Random` | `H B DMI` (tworzony raz) | `M S SECPR` (przewidywalny) | — |
| niezamknięte zasoby | `ODR`, `OS`, `OBL` | jak SpotBugs | `CloseResource` × 3 |
| `String ==` | `H B ES` | jak SpotBugs | `UseEqualsToCompareStrings` |
| pole nigdy nieprzypisane | `UwF`, `NP` | jak SpotBugs | — |
| brak pakietu | — | — | `NoPackage` |

Nie zgłosił nikt: `nazwa(id).length()` przy `nazwa()` zwracającym `null` — to zadanie dla `infer`
albo adnotacji `@Nullable`.

## 3. Jak czytać zgłoszenie SpotBugs

`H S SQL: Faktury.nazwa(String) passes a nonconstant String to an execute … At Faktury.java:[line 9]`

- pierwsza litera — **pewność** (`H` wysoka, `M` średnia, `L` niska), nie waga biznesowa;
- druga — **kategoria**: `B` błąd poprawności, `S` bezpieczeństwo, `X` zasoby/eksperymentalne,
  `C` styl/podejrzane, `D` „dodgy”, `P` wydajność, `M` wielowątkowość, `I` internacjonalizacja;
- skrót typu (`SQL`, `ES`, `OBL`…) — pełny opis: `spotbugs -textui -html=raport.html` albo dokumentacja
  wzorca. Słownik kodów i filtrów: `references/kody-kategorii-i-filtry-xml.md`.

Triage: najpierw `S` (bezpieczeństwo) i `B` z pewnością `H`; potem zasoby (`X`, `OBL`); `C`/`D`
przeglądaj, nie egzekwuj w CI na start. Próg: `-high` (tylko pewne), domyślnie `-medium`, `-low`
(wszystko) — `-high` ⊂ `-medium` ⊂ `-low` (sprawdzone 28.09.2026).

## 4. CI: kody wyjścia, SARIF, wyjątki

```bash
spotbugs -textui -low -quiet klasy ; echo $?            # 0 — mimo zgłoszeń!
spotbugs -textui -low -quiet -exitcode klasy ; echo $?  # 1 — bramka
spotbugs -textui -low -sarif=wynik.sarif klasy          # 9 wyników w SARIF (GitHub code scanning)
pmd check … ; echo $?                                    # 4 — naruszenia (0 brak, 1 błąd narzędzia)
```

Wyjątki:

- SpotBugs: plik filtra `-exclude wylaczenia.xml` z `<Match><Bug pattern="DMI_RANDOM_USED_ONLY_ONCE"/><Class name="~.*Test.*"/></Match>`
  — zawsze zawężony do klasy/pakietu, z komentarzem dlaczego; w kodzie `@SuppressFBWarnings(value=…, justification=…)`.
- PMD: `// NOPMD - powód` w linii albo własny zestaw reguł XML (kopia `quickstart.xml` bez reguł,
  których zespół nie stosuje).
- Stary projekt: zapisz obecne zgłoszenia jako bazę (SARIF/XML) i blokuj tylko nowe — SpotBugs ma
  `-baseline` w wtyczkach Maven/Gradle; w CLI porównuj listy typów i lokalizacji.

Projekty Maven/Gradle: analizuj wynik budowy (`target/classes`, `build/classes/java/main`) i podaj
zależności przez `-auxclasspath` — inaczej „The following classes needed for analysis were missing”
i część wzorców nie zadziała.

## 5. Kotlin

- SpotBugs/FindSecBugs działają na bajtkodzie Kotlina, PMD — nie (tylko Java).
- **Nie analizuj jara z `kotlinc -include-runtime`** — razem z kodem trafia cała biblioteka
  standardowa i wynik zalewa ok. 3900 zgłoszeń z wnętrza Kotlina (sprawdzone 28.09.2026). Kompiluj do
  katalogu (`kotlinc … -d klasy`) i podaj stdlib przez `-auxclasspath`
  (`/danaco-nexus/danaco-programs/kod/kotlin/program/kotlinc/lib/kotlin-stdlib.jar`).
- Kotlin ma null-safety w typach — część wzorców `NP` nie wystąpi; za to platform types z Javy
  tak. Styl i zapachy: `detekt`, `ktlint`.

## 6. PMD — duplikaty

```bash
pmd cpd --minimum-tokens 50 -d src --language java       # powielone fragmenty ≥ 50 tokenów
```

Próg: 50–100 tokenów dla przeglądu, w CI raczej 100 (mniej szumu). Dla wielu języków naraz —
`jscpd` (skill).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI zielone mimo zgłoszeń SpotBugs | kod wyjścia 0 bez flagi | `-exitcode` |
| `classes needed for analysis were missing` | brak zależności | `-auxclasspath` |
| tysiące zgłoszeń z `kotlin.*` | jar z `-include-runtime` | kompilacja do katalogu |
| `findsecbugs -textui` → błąd | nakładka sama dodaje tryb tekstowy | `findsecbugs -low klasy` |
| PMD kod 4 przy „czystym” kodzie | domyślny zestaw zawiera reguły stylu | własny zestaw reguł |
| analiza Javy bez zgłoszeń, a błąd jest | analizowano stare `.class` | przebuduj przed analizą |

## 8. Łączenie z innymi programami

- `infer` — null i wycieki międzyproceduralnie; `jdk-21` — kompilacja, `javap`.
- `kotlinc`, `detekt` — Kotlin; `jakosc-i-bezpieczenstwo-repozytorium` — checkstyle, ktlint.
- `automatyczna-refaktoryzacja-kodu` — OpenRewrite naprawia część zgłoszeń automatycznie
  (`staticanalysis.*`).
- `semgrep` — własne reguły bezpieczeństwa na źródle.

Licencje: SpotBugs — LGPL-2.1; Find Security Bugs — LGPL-3.0; PMD — BSD-4-Clause (styl BSD).

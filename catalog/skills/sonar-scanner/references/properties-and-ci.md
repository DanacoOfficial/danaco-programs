---
skill: sonar-scanner
danaco-id: danaco-id-0883
program: sonar-scanner
plik: references/properties-and-ci.md
temat: "SonarScanner: właściwości analizy, wykluczenia, pokrycie testami, kody wyjścia i użycie w CI"
---

# Właściwości SonarScannera i CI

## Kiedy czytać ten plik

Czytaj go, gdy dobierasz właściwości analizy, konfigurujesz wykluczenia i raporty pokrycia albo budujesz krok jakości w CI.

## Spis treści

1. Właściwości podstawowe
2. Wykluczenia i kodowanie
3. Pokrycie testami
4. Kontrola jakości i kody wyjścia
5. CI
6. Dobór narzędzia

## 1. Właściwości podstawowe

| Właściwość | Znaczenie |
|---|---|
| `sonar.host.url` | adres serwera SonarQube |
| `sonar.token` (zmienna `SONAR_TOKEN`) | token użytkownika; preferuj zmienną środowiskową |
| `sonar.projectKey` | unikalny klucz projektu na serwerze (wymagany) |
| `sonar.projectName`, `sonar.projectVersion` | nazwa i wersja wyświetlane w panelu |
| `sonar.sources` | katalogi źródeł oddzielone przecinkami (domyślnie `.`) |
| `sonar.tests` | katalogi testów |
| `sonar.scm.disabled=true` | wyłącza wykrywanie SCM (projekt bez `.git`) |
| `sonar.working.directory` | katalog roboczy skanu (domyślnie `.scannerwork`) |

Właściwości można podać w `sonar-project.properties` w katalogu projektu albo jako `-Dklucz=wartość`; wiersz poleceń ma pierwszeństwo.

## 2. Wykluczenia i kodowanie

`sonar.exclusions` (wzorce plików pomijanych w analizie, np. `**/node_modules/**,**/vendor/**,**/build/**`), `sonar.inclusions` (zawężenie do wzorców),
`sonar.test.exclusions`, `sonar.cpd.exclusions` (pomijanie przy wykrywaniu duplikatów). `sonar.sourceEncoding=UTF-8` ustaw jawnie dla polskich znaków.

## 3. Pokrycie testami

Skaner pokrycia nie mierzy — wskazujesz gotowy raport:

| Język | Właściwość |
|---|---|
| Python | `sonar.python.coverage.reportPaths=coverage.xml` |
| JavaScript i TypeScript | `sonar.javascript.lcov.reportPaths=coverage/lcov.info` |
| Java | `sonar.coverage.jacoco.xmlReportPaths=target/site/jacoco/jacoco.xml` |

Raport generuj przed skanem (`coverage xml`, `nyc`, JaCoCo). Wersja języka: `sonar.python.version=3.13`.

## 4. Kontrola jakości i kody wyjścia

- `sonar.qualitygate.wait=true` — skaner czeka na wynik; limit oczekiwania ustawia `sonar.qualitygate.timeout` (sekundy).
- Kody wyjścia: 0 — analiza i kontrola w porządku; 3 — kontrola niezaliczona (w dzienniku `ERROR QUALITY GATE STATUS: FAILED`); 1 — błąd skanera,
  serwera lub konfiguracji (`EXECUTION FAILURE`).
- Kontrola ocenia nowy kod względem historii SCM; pierwsza analiza przechodzi, a druga po dodaniu problemów w nowych commitach nie przechodzi
  (warunki: `new_violations`, `new_duplicated_lines_density`, `new_coverage`).

## 5. CI

Krok w potoku: pobranie pełnej historii repozytorium (bez płytkiego klonu, inaczej nowy kod nie jest rozpoznawany), wygenerowanie raportu pokrycia,
`SONAR_TOKEN` z sekretu CI, `sonar-scanner -Dsonar.qualitygate.wait=true`. Niezerowy kod wyjścia zatrzymuje potok. Katalog `.scannerwork` dodaj do
`.gitignore`. W projektach Maven użyj `mvn sonar:sonar`, w Gradle `gradle sonar`.

## 6. Dobór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| analiza projektu w SonarQube | `sonar-scanner` |
| tymczasowy serwer do próby | `sonarqube` |
| szybka kontrola bez serwera | `semgrep`, `ruff`, `eslint` |
| projekt Maven lub Gradle | wtyczki `sonar` tych narzędzi |
| bezpieczeństwo (SQL, polecenia, sekrety) | `semgrep`, `bandit`, `gitleaks` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sonar-scanner` · danaco-id-0883 · plik `references/properties-and-ci.md`

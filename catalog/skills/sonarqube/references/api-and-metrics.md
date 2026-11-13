---
skill: sonarqube
danaco-id: danaco-id-0884
program: sonarqube
plik: references/api-and-metrics.md
temat: "SonarQube: API REST, metryki, kontrole jakości, import pokrycia, konfiguracja instancji i granice edycji Community"
---

# API, metryki i konfiguracja SonarQube

## Kiedy czytać ten plik

Czytaj go, gdy odczytujesz wyniki analizy przez API, interpretujesz kontrolę jakości, importujesz pokrycie testami albo ustawiasz instancję na dłużej niż jedną analizę.

## Spis treści

1. Uwierzytelnianie
2. Najważniejsze punkty API
3. Metryki i klasyfikacja zgłoszeń
4. Kontrola jakości
5. Pokrycie testami
6. Konfiguracja instancji
7. Granice edycji Community

## 1. Uwierzytelnianie

- Świeża instancja przyjmuje login `admin` i hasło `admin` przez API (po zalogowaniu panel wymusza zmianę).
- Token użytkownika: `POST /api/user_tokens/generate` z `name=NAZWA`; odpowiedź zawiera pole `token`.
- Z tokenem używaj Basic z tokenem jako loginem i pustym hasłem (`-u "TOKEN:"` w curl). W skanerze token podawaj zmienną `SONAR_TOKEN`.
- Zmiana hasła: `POST /api/users/change_password` z polami `login`, `password`, `previousPassword`.

## 2. Najważniejsze punkty API

| Punkt | Zastosowanie |
|---|---|
| `GET /api/system/status` | stan instancji (`"status":"UP"` po starcie) |
| `GET /api/measures/component?component=KLUCZ&metricKeys=ncloc,bugs,vulnerabilities,code_smells` | metryki projektu |
| `GET /api/qualitygates/project_status?projectKey=KLUCZ` | status kontroli i warunki z wartościami |
| `GET /api/issues/search?componentKeys=KLUCZ&ps=100` | lista zgłoszeń z plikiem, wierszem i regułą; filtr `inNewCodePeriod=true` |
| `GET /api/hotspots/search?project=KLUCZ` | punkty wymagające przeglądu bezpieczeństwa |
| `GET /api/ce/activity?component=KLUCZ` | zadania przetwarzania raportu po stronie serwera |

W wersji 26.9 zgłoszenia mają pole `impacts[].softwareQuality` (`RELIABILITY`, `SECURITY`, `MAINTAINABILITY`) obok starego `type`.
Przetwarzanie raportu odbywa się asynchronicznie; `-Dsonar.qualitygate.wait=true` w skanerze czeka na jego koniec, więc metryki czytaj dopiero po analizie.

## 3. Metryki i klasyfikacja zgłoszeń

| Metryka | Znaczenie |
|---|---|
| `ncloc` | linie kodu bez komentarzy i pustych |
| `bugs` | błędy niezawodności (np. zduplikowana gałąź warunku, reguła S1862) |
| `vulnerabilities` | podatności, m.in. literał hasła na poziomie modułu (S2068) i `eval` |
| `code_smells` | problemy utrzymywalności (np. nieużywana zmienna, S1481) |
| `security_hotspots` | miejsca do przeglądu bezpieczeństwa |
| `coverage` | pokrycie z zaimportowanego raportu |
| `duplicated_lines_density` | procent zduplikowanych linii |
| `sqale_index` | dług techniczny w minutach |

## 4. Kontrola jakości

Domyślna kontrola „Sonar way” w tej wersji ocenia nowy kod: `new_violations`, `new_duplicated_lines_density`, `new_coverage`. Pierwsza analiza
projektu przechodzi, bo cały kod jest „stary”; nowy kod rozpoznaje się po historii SCM (git), dlatego analizuj repozytorium z commitami i bez
`sonar.scm.disabled`. Skaner z `qualitygate.wait=true` kończy się kodem 3, gdy kontrola jest niezaliczona, i kodem 0, gdy przeszła.
Własną kontrolę definiujesz w panelu lub przez `api/qualitygates/*`; warunki na pokrycie dodaj sam, jeśli projekt ma testy.

## 5. Pokrycie testami

SonarQube wyświetla pokrycie z raportów zewnętrznych, sam go nie liczy. Wskaż raport właściwością skanera: `sonar.python.coverage.reportPaths`
(`coverage.xml`), `sonar.javascript.lcov.reportPaths` (`lcov.info`), `sonar.coverage.jacoco.xmlReportPaths` (JaCoCo). Raport generują `coverage`,
`gcovr`, `cargo-llvm-cov` i podobne narzędzia.

## 6. Konfiguracja instancji

- Trwała instancja to zadanie właściciela serwera: PostgreSQL wskazują `sonar.jdbc.url`, `sonar.jdbc.username` i `sonar.jdbc.password` w pliku
  `KATALOG/sq/conf/sonar.properties` (kopia konfiguracji zakładana w instancji); z wbudowanej H2 nie ma migracji do innej bazy.
- Skrypt `sonarqube` przyjmuje tylko katalog i port; ścieżki danych, logów i plików tymczasowych, adres nasłuchu `127.0.0.1`, porty i wyłączoną
  telemetrię ustawia sam.
- Dziennik instancji: `KATALOG/logs` (`sonar.log`, `web.log`, `ce.log`, `es.log`); przy awarii startu czytaj ostatnie wiersze `sonar.log`.

## 7. Granice edycji Community

- Brak analizy przepływu danych (taint): wstrzyknięcia SQL i poleceń nie są zgłaszane. Literał hasła wykrywa reguła dopasowana do nazwy zmiennej —
  stała o nazwie `HASLO_BAZY` nie została zgłoszona.
- Brak analizy gałęzi i dekoracji pull requestów (są w edycjach płatnych); analizuje się jedną gałąź projektu.
- Dług techniczny i kontrole działają na jednej linii historii; do porównań między gałęziami użyj osobnych kluczy projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sonarqube` · danaco-id-0884 · plik `references/api-and-metrics.md`

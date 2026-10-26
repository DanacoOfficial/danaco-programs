---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/automation-framework.md
temat: "Plan Automation Framework: zadania, parametry, raporty HTML JSON SARIF, testy statystyk"
---

# Plan Automation Framework

Kiedy czytać ten plik: przy pisaniu lub zmianie planu YAML.

## Jak powstaje poprawny plan

Nie zgaduj nazw parametrów: `zap -cmd -port PORT -autogenmax $PWD/pelny.yaml` zapisuje szablon ze **wszystkimi**
zadaniami i parametrami zainstalowanej wersji wraz z opisami i wartościami domyślnymi. Skopiuj z niego potrzebne
zadania. Nieznany parametr kończy plan błędem (`failOnError: true`), więc literówka wychodzi od razu.

## Szkielet

```yaml
env:
  contexts:
    - name: cel
      urls: ["http://127.0.0.1:PORT/"]
      includePaths: []              # wyrażenia regularne; domyślnie wszystko pod urls
      excludePaths: [".*/wyloguj.*"]
  parameters: {failOnError: true, progressToStdout: false, maxDuration: 900}   # maxDuration planu w sekundach
jobs: [ ... ]
```

## Zadania i kolejność

| Zadanie | Po co | Uwagi |
|---|---|---|
| `requestor` | pojedyncze żądania (np. wejście na panel po logowaniu) | `responseStatusCode` sprawdza, czy uwierzytelnienie działa |
| `spider` | pająk klasyczny: szybki, czyta HTML | `maxDuration` (min), `maxDepth`, `parseRobotsTxt`, `logoutAvoidance`, `user` |
| `spiderAjax` | pająk w przeglądarce, klika i wykonuje JS | wymaga Firefoksa i sterownika; wolny; `runOnlyIfModern: true` uruchamia go tylko dla aplikacji JS |
| `openapi`, `graphql`, `soap`, `postman`, `import` | wprowadzenie adresów API | `references/api-openapi-graphql.md` |
| `passiveScan-wait` | czeka, aż skan pasywny przerobi kolejkę | zawsze przed raportem i po skanie aktywnym |
| `activeScan-policy`, `activeScan` | skan aktywny z polityką | `references/pasywny-czy-aktywny.md` |
| `alertFilter` | zmiana ryzyka albo wyciszenie znanego alertu | `references/alerty-i-falszywe-trafienia.md` |
| `replacer` | dokładanie nagłówków (token API) | `references/api-openapi-graphql.md` |
| `report` | zapis raportu w wybranym szablonie | jeden raport = jedno zadanie |
| `exitStatus` | kod wyjścia z poziomów ryzyka | `references/ci-i-progi.md` |

Kolejność: kontekst → import lub pająk → `passiveScan-wait` → aktywny → `passiveScan-wait` → raporty → `exitStatus`.
`exitStatus` zawsze ostatni, bo liczy alerty z poprzednich zadań.

## Raporty

| Szablon (`template`) | Rozszerzenie | Do czego |
|---|---|---|
| `traditional-json` | `.json` | czytanie maszynowe, `scripts/alerty.py`, porównanie skanów |
| `traditional-html` | `.html` | raport dla człowieka z opisami, rozwiązaniami i odnośnikami |
| `traditional-md` | `.md` | dołączanie do zgłoszenia |
| `sarif-json` | `.json` (inna `reportFile` niż JSON!) | wczytanie do GitHub Code Scanning i narzędzi przeglądu |
| `modern`, `risk-confidence-html`, `high-level-report` | `.html` | układy dla kierownictwa |

`reportDir` musi być bezwzględny. SARIF też kończy się na `.json`: raport SARIF z tą samą `reportFile` co
`traditional-json` **nadpisuje** go (zmierzone) i `scripts/alerty.py` widzi wtedy 0 alertów — nadaj SARIF własną nazwę (`zap-sarif`). W JSON czytaj `riskcode` (liczba), nie `riskdesc` (tłumaczony na język systemu).

## Testy w planie

Zadanie może mieć `tests`: statystyka (`automation.spider.urls.added >= 4`) albo alert (`type: alert`,
`scanRuleId`, `action: passIfPresent|passIfAbsent`, `onFail: error|warn|info`). Test `error` kończy plan kodem 1.
Użyj testu statystyki jako dowodu pokrycia: kontrola zielona, bo pająk niczego nie znalazł, to fałszywe bezpieczeństwo.

## Zmienne i sekrety

W planie `${NAZWA}` wstawia zmienną środowiska procesu (hasło użytkownika, token API) — wartości nie trafiają
do pliku planu ani do repozytorium. Zmienne własne planu w `env.vars`. Nie zapisuj sekretów w `zap.log` ani w raporcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/automation-framework.md`

# StrykerJS 10 (JavaScript/TypeScript) na Nexusie

Sprawdzone 01.10.2026: `stryker` 10.0.0 (`/danaco-nexus/danaco-programs/bin/stryker`), `@stryker-mutator/vitest-runner` 10.0.0.

## 1. Zgodność z vitest – NAJWAŻNIEJSZE

| Vitest widziany przez runner | Wynik |
|---|---|
| 4.1.10 (lokalnie w projekcie) | działa: `Ran 1.43 tests per mutant`, 79/82 zabitych |
| 5.0.0 lokalnie albo brak lokalnego (runner bierze własny 5.0.2) | **fałszywe 0 %**: `Ran 0.00 tests per mutant on average`, wszystkie mutanty „Survived”, `Final mutation score 0.00 under breaking threshold` |

Runner najpierw szuka `vitest` w projekcie (`process.cwd()`), potem używa własnego (5.0.2). Dlatego:
- **`scripts/mutacje-js.sh`** – kopiuje projekt do `$TMPDIR`, instaluje zależności + `vitest@4.1.10`,
  `@vitest/coverage-v8@4.1.10`, `@stryker-mutator/core@10.0.0`, `@stryker-mutator/vitest-runner@10.0.0`
  (npm, ok. 6 s z pamięci), uruchamia i oddaje raporty – projekt klienta pozostaje nietknięty;
- nakładka `stryker` od 01.10.2026 wypisuje ostrzeżenie, gdy config używa vitest, a w projekcie
  nie ma vitest 4.x;
- pnpm (ścisłe `node_modules`) nie działa ze Strykerem lokalnie: `Cannot find TestRunner plugin
  "vitest". In fact, no TestRunner plugins were loaded` – instaluj przez npm (płaskie `node_modules`)
  albo dodaj `"plugins": ["@stryker-mutator/vitest-runner"]` i hoisting.
- Wskaźnik ostrzegawczy w każdym raporcie: **0 zabitych przy > 0 przetrwałych = konfiguracja, nie testy**
  (`mutacje-js.sh` wypisuje wtedy UWAGĘ).

## 2. Konfiguracja (`stryker.config.json`)

```json
{
  "testRunner": "vitest",
  "mutate": ["src/**/*.{ts,js,tsx,jsx}", "!src/**/*.{test,spec}.*", "!src/**/*.d.ts"],
  "coverageAnalysis": "perTest",
  "reporters": ["clear-text", "html", "json"],
  "htmlReporter": { "fileName": "wyniki/mutacje.html" },
  "jsonReporter": { "fileName": "wyniki/mutacje.json" },
  "thresholds": { "high": 90, "low": 75, "break": 70 },
  "concurrency": 4,
  "timeoutMS": 10000,
  "incremental": true,
  "incrementalFile": "wyniki/stryker-incremental.json"
}
```
- `mutate` – tylko kod produkcyjny; bez wykluczenia testów Stryker mutuje testy.
- `coverageAnalysis: perTest` (domyślne dla vitest) – dla każdego mutanta tylko testy, które go
  pokrywają: 1,43 testu na mutanta zamiast 20. `off` – wolniej, tylko do diagnozy.
- `thresholds.break` – kod wyjścia 1 poniżej progu (bramka CI).
- `concurrency` – liczba procesów; na Nexusie 2–4.
- `incremental` – ponowne uruchomienie testuje tylko mutanty w zmienionym kodzie/testach.
- Runner `jest`: `@stryker-mutator/jest-runner`, `"testRunner": "jest"`; projekt bez wsparcia:
  `"testRunner": "command", "commandRunner": { "command": "npm test" }` (wolne – zawsze cały zestaw).

## 3. Tryby pracy

| Cel | Jak |
|---|---|
| Pierwszy pomiar modułu | `mutacje-js.sh KATALOG --mutate 'src/modul/**/*.ts;!src/**/*.test.ts'` |
| PR / zmienione pliki | `mutacje-js.sh KATALOG --tylko-zmienione origin/main` (sprawdzone: 7 wskazań w nowej linii) |
| Jedna funkcja | `--mutate 'src/faktura.ts:10-20'` (zakres linii) |
| Bramka CI | `--prog 80`; kod 1 poniżej |
| Raport dla człowieka | `wyniki/mutacje.html` (kod z zaznaczonymi mutantami, filtr po statusie) |

## 4. Wyłączanie punktowe

```ts
// Stryker disable next-line EqualityOperator: równoważny – opis dlaczego
if (lista.length === 0) return [];
// Stryker disable all
… kod diagnostyczny …
// Stryker restore all
```
Globalnie: `"ignoreStatic": true` (pomija mutanty w inicjalizatorach statycznych – kosztowne),
`"mutator": { "excludedMutations": ["StringLiteral"] }` (np. dla kodu z dużą liczbą komunikatów i18n).

## 5. Czas

Moduł 50 linii, 82 mutanty, 20 testów: 3–5 s (4 procesy). Koszt rośnie ~ liczba_mutantów ×
czas_testów_pokrywających. Projekt 10 000 linii: dziesiątki minut – używaj `incremental` i trybu PR,
pełny przebieg nocą; na Nexusie `nice` i `concurrency` ≤ 4.

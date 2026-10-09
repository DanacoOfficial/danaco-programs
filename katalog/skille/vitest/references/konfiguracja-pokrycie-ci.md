# Konfiguracja, pokrycie, raporty, CI

Sprawdzone 01.10.2026 (vitest 5.0.0, `@vitest/coverage-v8` 5.0.0, pnpm 12.4.2).

## 1. Globalny czy lokalny vitest

| Sytuacja | Uruchamiaj | Dlaczego |
|---|---|---|
| Szybka próba, testy bez wtyczek, config jako zwykły obiekt | `vitest run` (globalny 5.0.0) | działa bez `npm install`; `import … from 'vitest'` w testach rozwiązuje się |
| `vitest.config.ts` z `import { defineConfig } from 'vitest/config'` | lokalny | globalny: `ERR_MODULE_NOT_FOUND` |
| Pokrycie, `happy-dom`/`jsdom`, `@testing-library/*`, `fast-check` | lokalny (`pnpm exec vitest`) | globalny szuka wtyczek obok siebie: `Cannot find package '@vitest/coverage-v8' imported from /danaco-nexus/danaco-programs/kod/node/lib/node_modules/vitest/…` |
| Projekt klienta ma `vitest` w `package.json` | lokalny | wersja projektu wygrywa |

`scripts/przygotuj-projekt.sh KATALOG [--dom]` instaluje lokalnie `vitest@5.0.0` +
`@vitest/coverage-v8@5.0.0` (+ `happy-dom`, `@testing-library/dom`, `@testing-library/user-event`)
– 0,3–0,6 s z magazynu pnpm. Wersja `@vitest/coverage-v8` musi być **identyczna** z `vitest`.

## 2. Config wzorcowy (z komentarzem)

```ts
import { defineConfig } from 'vitest/config';
export default defineConfig({
  test: {
    include: ['src/**/*.test.{ts,js,tsx,jsx}'],
    environment: 'node',              // DOM tylko tam, gdzie trzeba: // @vitest-environment happy-dom
    restoreMocks: true, unstubGlobals: true, unstubEnvs: true,
    testTimeout: 5_000,               // test jednostkowy > 5 s to zwykle test integracyjny albo zakleszczenie
    coverage: {
      provider: 'v8',
      include: ['src/**/*.{ts,js,tsx,jsx}'],   // bez include niepokryte pliki nie wchodzą do raportu
      exclude: ['**/*.test.*', '**/*.bench.*', '**/*.d.ts', 'src/**/index.{ts,js}'],
      reporter: ['text-summary', 'json-summary', 'html'],
      reportsDirectory: 'wyniki/pokrycie',
      thresholds: { lines: 80, branches: 75, functions: 80, statements: 80 },
    },
  },
});
```
Projekty (np. osobno node i DOM, osobno pakiety monorepo): `test.projects: [{ test: { name: 'node',
include: ['src/**/*.test.ts'] } }, { test: { name: 'dom', environment: 'happy-dom', include: ['src/**/*.dom.test.ts'] } }]`,
wybór: `--project=dom`.

## 3. Pokrycie – jak czytać i jak ustawiać progi

- **Gałęzie > linie.** Przykład 01: linie 100 %, gałęzie 82,6 % – nieprzetestowane były: ujemna cena,
  rabat poza zakresem, termin w niedzielę, błąd HTTP z NBP. Raport `--coverage.reporter=text` podaje
  numery linii (`Uncovered Line #s: 12,19,36,49`) – to lista zadań na testy brzegowe.
- **Próg jako bramka:** `thresholds` niespełniony → kod wyjścia ≠ 0 i komunikat
  `ERROR: Coverage for branches (82.6%) does not meet global threshold (95%)`.
- **Wykluczenia:** benchmarki/configi w pokryciu zaniżają wynik (raz: 62,5 % zamiast 100 %).
- **Progi realistycznie:** nowy kod 80–90 % linii / 75–85 % gałęzi; stary kod – próg = obecny wynik
  (`thresholds.autoUpdate: true` podnosi go automatycznie, nigdy nie obniża). 100 % to nie cel –
  pokrycie mówi, co wykonano, nie co sprawdzono. Czy asercje łapią błędy – mierzy Stryker
  (skill `testy-mutacyjne-i-pokrycie`).
- `v8` (domyślny, szybki, natywny) vs `istanbul` (instrumentacja, wolniejszy; tylko gdy v8 daje
  dziwne wyniki dla kodu transpilowanego).

## 4. Raporty i CI

```bash
vitest run --reporter=default --reporter=junit --outputFile.junit=wyniki/junit.xml
vitest run --reporter=json --outputFile.json=wyniki/vitest.json      # numTotalTests, numFailedTests, testResults[]
vitest run --reporter=github-actions                                  # adnotacje w PR
CI=true vitest run                                                    # brak nowych migawek = błąd
vitest run --shard=1/2 && vitest run --shard=2/2                      # podział na maszyny (sprawdzone: 2 pliki → 1+1)
vitest run --changed origin/main                                      # tylko testy dotknięte zmianą
vitest related src/faktura.ts                                         # testy importujące plik (hak pre-commit)
vitest list                                                           # nazwy testów bez uruchamiania
```
Na Nexusie `scripts/bramka-vitest.sh KATALOG` robi to wszystko i zwraca 0/1/2/3.

## 5. Zasoby współdzielonego serwera

Domyślnie vitest uruchamia tyle wątków, ile rdzeni (32). Na Nexusie: `--maxWorkers=4` dla dużych
zestawów; `pool: 'forks'` (domyślne) izoluje lepiej niż `threads` (natywne moduły, `process.chdir`).
`--isolate=false` przyspiesza zestaw 2–3×, ale tylko gdy testy nie zmieniają stanu globalnego.

## 6. Hak pre-commit i kolejność bramek

`lefthook`: `vitest related {staged_files} --run --passWithNoTests` (sekundy, nie minuty). Pełny
`vitest run --coverage` w CI. Kolejność: `eslint` → `tsc --noEmit` → `vitest` → build → `playwright`.
`vitest --typecheck` sprawdza typy tylko w plikach `*.test-d.ts`/testach typów – nie zastępuje `tsc`.

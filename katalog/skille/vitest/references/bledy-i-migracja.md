# Typowe błędy (objaw → przyczyna → naprawa) i migracja z Jest

Komunikaty sprawdzone 01.10.2026 na vitest 5.0.0.

## 1. Tabela błędów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Proces nie kończy się, agent wisi | `vitest` bez podkomendy = tryb obserwacji | zawsze `vitest run` |
| `ReferenceError: document is not defined` | środowisko `node` | `// @vitest-environment happy-dom` w pliku lub `environment` w configu + lokalny `happy-dom` |
| `ReferenceError: it is not defined` (`describe`, `expect`) | testy z Jest bez importów | `import { … } from 'vitest'` albo `--globals` / `test.globals: true` |
| `Cannot find package '@vitest/coverage-v8' imported from /danaco-nexus/danaco-programs/kod/node/lib/node_modules/vitest/…` | globalny vitest szuka wtyczki obok siebie | lokalny `vitest` tej samej wersji, `pnpm exec vitest` |
| `MISSING DEPENDENCY … @vitest/coverage-v8` | brak pakietu pokrycia | `pnpm add -D @vitest/coverage-v8@<wersja vitest>` |
| `ERR_MODULE_NOT_FOUND` przy `vitest/config` | config importuje pakiet, którego projekt nie ma | lokalny vitest albo `export default { test: {…} }` bez `defineConfig` |
| `Error: Test timed out in 5000ms` | zapomniany `await`, sztuczny czas bez przesuwania, prawdziwa sieć | §3 w `atrapy-czas-asynchronicznosc.md`; atrapa sieci |
| Atrapa nie działa, wywołuje się prawdziwy moduł | ścieżka w `vi.mock` inna niż w imporcie (alias, rozszerzenie) | ta sama ścieżka co w kodzie; dla aliasów – alias |
| `Cannot access 'x' before initialization` w `vi.mock` | fabryka używa zmiennej z pliku (hoisting) | `vi.hoisted` |
| Test przechodzi sam, pada w zestawie | stan przecieka (atrapy, globalne, moduł z singletonem) | `restoreMocks/unstubGlobals` w configu, `vi.resetModules()`, wykrycie: `--sequence.shuffle --sequence.seed=N` |
| `Snapshot … mismatched` w CI, lokalnie zielono | nowa migawka niezapisana w repo (w CI `CI=true` nie zapisuje) | zatwierdź `__snapshots__/`; `-u` tylko po przeglądzie diffu |
| `TypeError: bench is not a function` | vitest 5: `bench` nie jest eksportem | `test('…', async ({ bench }) => …)` w pliku `*.bench.ts` |
| `Cannot use the bench test-context fixture within a regular test run` | benchmark w zwykłym pliku testu | przenieś do `*.bench.ts`, uruchamiaj `vitest bench --run` |
| Pokrycie nagle spada | do pokrycia weszły testy/benchmarki/configi albo nowe pliki bez testów | `coverage.include/exclude` |
| `Failed to parse source for import analysis … invalid JS syntax` | JSX w pliku `.js` albo błąd składni | rozszerzenie `.jsx/.tsx` albo napraw składnię |
| Wyniki różne co uruchomienie | `Math.random`, `Date.now`, kolejność `Promise.all`, strefa czasowa | `vi.useFakeTimers({ now })`, ziarno losowości wstrzykiwane, `TZ=UTC` w skrypcie testów |

## 2. Migracja z Jest (mechaniczna)

| Jest | Vitest |
|---|---|
| `jest.fn()`, `jest.spyOn`, `jest.mock` | `vi.fn()`, `vi.spyOn`, `vi.mock` |
| `jest.useFakeTimers()`, `jest.advanceTimersByTime` | `vi.useFakeTimers()`, `vi.advanceTimersByTime(Async)` |
| `jest.requireActual('m')` | `await vi.importActual('m')` (asynchroniczne!) |
| globalne `describe/it/expect` | `test.globals: true` albo importy |
| `testEnvironment: 'jsdom'` | `environment: 'jsdom'` lub `'happy-dom'` |
| `moduleNameMapper` | `resolve.alias` w configu Vite |
| `setupFilesAfterEach` | `setupFiles` |
| `jest --coverage` | `vitest run --coverage` (+ pakiet `@vitest/coverage-v8`) |
| `__mocks__` obok modułu | działa tak samo dla `vi.mock('m')` bez fabryki |

Kolejność: przenieś config, uruchom z `globals: true`, napraw atrapy (`importActual` jest async),
potem stopniowo dodaj importy i usuń `globals`. Skill `jest` – gdy projekt zostaje przy Jest.

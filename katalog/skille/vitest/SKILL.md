---
name: vitest
description: "Pakiet kompetencji: testy jednostkowe i komponentów JavaScript/TypeScript w Vitest 5 na serwerze Danaco Nexus. Uczy projektować testy reguł biznesowych (kwoty, VAT, terminy), używać atrap na granicach systemu (vi.fn, vi.mock + vi.hoisted, stubGlobal, sztuczny czas), testować komponenty DOM z Testing Library i happy-dom, wykrywać błędy testami własności (fast-check), mierzyć pokrycie gałęzi z progiem jako bramką CI, pisać benchmarki vitest 5 i migrować z Jest. Zawiera skrypt przygotowania projektu (lokalny vitest + coverage-v8 tej samej wersji) i bramkę z kodami wyjścia. Użyj po każdej zmianie logiki JS/TS, przy dopisywaniu testów, przed commitem/PR, przy błędach „document is not defined”, „Cannot find package '@vitest/coverage-v8'”, „bench is not a function” albo gdy testy wiszą lub są niestabilne. Testy w przeglądarce E2E – skill playwright."
---

# Vitest – testy jednostkowe i komponentów JS/TS

Vitest to framework testów na silniku Vite: rozumie ESM, TypeScript, JSX i aliasy bez konfiguracji
transpilacji, API zgodne z Jest (`describe/it/expect`, `vi.*` zamiast `jest.*`). Na Nexusie:
**vitest 5.0.0** (Node 26.8.2), polecenie `vitest`.

## 1. Kiedy i po co

| Zadanie | Narzędzie |
|---|---|
| Reguły biznesowe, obliczenia, walidacje, parsowanie, formatowanie | **vitest** |
| Komponent (React/Vue/vanilla) – zachowanie widoczne dla użytkownika, bez układu CSS | **vitest** + happy-dom + Testing Library |
| Błędy brzegowe niedostępne z przykładów (zaokrąglenia, Unicode, kolejność) | **vitest** + `fast-check` |
| Mikrowydajność funkcji (która implementacja szybsza) | `vitest bench` |
| Przepływ w prawdziwej przeglądarce, układ, wiele silników | `playwright` |
| Kontrakt API HTTP | `hurl` |
| Czy testy w ogóle łapią błędy | `testy-mutacyjne-i-pokrycie` (Stryker) |
| Projekt zostaje przy Jest | `jest` |
| Typy TypeScript całego projektu | `tsc --noEmit` (vitest tego nie robi) |

## 2. Model mentalny specjalisty

1. **Test = wykonywalne wymaganie.** Nazwa testu to zdanie z wymagania („termin w sobotę przesuwa się na
   poniedziałek”); raport porażek ma się czytać jak lista złamanych reguł.
2. **Najwięcej wartości w regułach i granicach.** 0, 1, maksimum, pusta lista, ujemne, błąd zależności.
   Raport pokrycia GAŁĘZI wskazuje brakujące granice (przykład 01: linie 100 %, gałęzie 82,6 % = 4 reguły bez testu).
3. **Atrapy tylko na granicach** (sieć, dysk, zegar, losowość, SDK). Zależność wstrzyknięta parametrem
   jest lepsza niż `vi.mock`. Dziesięć atrap i jedna asercja = test okablowania, nie zachowania.
4. **Determinizm albo nic.** Ustalony czas (`vi.useFakeTimers({ now })`), ziarno losowości, `TZ`, brak
   prawdziwej sieci. Test niestabilny jest gorszy niż brak testu – uczy ignorować czerwień.
5. **Pokrycie mówi, co wykonano, nie co sprawdzono.** Test bez asercji daje 100 % pokrycia. Zęby testów
   sprawdzasz celową usterką (ręcznie albo Strykerem).
6. **Szybkość jest funkcją.** Test jednostkowy: milisekundy; cały zestaw modułu: < 1 s. Wolny test to
   zwykle ukryta sieć, dysk albo prawdziwy timer.

## 3. Środowisko Nexusa (sprawdzone 01.10.2026)

- Globalny `vitest` (5.0.0) działa bez instalacji w projekcie dla testów bez wtyczek; config wtedy jako
  zwykły obiekt (`export default { test: {…} }`), bo `import 'vitest/config'` daje `ERR_MODULE_NOT_FOUND`.
- **Pokrycie, DOM, Testing Library, fast-check, `defineConfig` → lokalny vitest tej samej wersji**:
  `scripts/przygotuj-projekt.sh KATALOG [--dom]` (pnpm, 0,3–0,6 s z magazynu), uruchamianie
  `pnpm exec vitest run`. Globalny vitest NIE widzi wtyczek projektu (`Cannot find package
  '@vitest/coverage-v8' imported from /danaco-nexus/danaco-programs/kod/node/lib/node_modules/vitest/…`).
- Zawsze `vitest run` – sam `vitest` to tryb obserwacji, który nie kończy się nigdy.
- Współdzielony serwer (32 rdzenie, 8 agentów): `--maxWorkers=4` przy dużych zestawach, `nice`.
- `fast-check` 4.10.2 jest też globalnie (`/danaco-nexus/danaco-programs/kod/node/lib/node_modules/fast-check`).

## 4. Przepisy

### A. Testy dla nowego lub zmienionego modułu
1. `scripts/przygotuj-projekt.sh KATALOG` (jeśli projekt nie ma vitest) – config z `restoreMocks`,
   `unstubGlobals`, pokryciem v8 z `include/exclude` i progami 80/75/80/80.
2. Wypisz reguły modułu (z kodu, dokumentacji, zgłoszenia) i dla każdej: przypadek typowy + granice +
   błąd. Wartości oczekiwane policz ręcznie, nie tym samym kodem.
3. Pisz `it.each` dla tej samej reguły na wielu danych, asercje precyzyjne (`toEqual` na całym wyniku,
   `toThrow(new RangeError('…'))`).
4. Zależności zewnętrzne: wstrzyknięcie parametrem → `vi.fn()`; jeśli się nie da – `vi.mock` z `vi.hoisted`
   (`references/atrapy-czas-asynchronicznosc.md`).
5. `scripts/bramka-vitest.sh KATALOG` → przeczytaj pokrycie gałęzi; `vitest run --coverage
   --coverage.reporter=text` podaje numery niepokrytych linii – dopisz testy brzegowe (przykład 01).
6. Sprawdź zęby: zepsuj jedną regułę w kodzie (odwróć warunek, usuń walidację) – co najmniej jeden test
   musi się zaczerwienić. Systematycznie: Stryker (`testy-mutacyjne-i-pokrycie`).
7. `vitest run --sequence.shuffle --sequence.seed=7` – testy nie zależą od kolejności.

### B. Komponent lub kod z DOM
`przygotuj-projekt.sh KATALOG --dom`; w pliku testu `// @vitest-environment happy-dom`; szukaj po roli i
etykiecie (`getByRole`, `getByLabelText`), działaj przez `user-event`; przy debounce/timerach
`userEvent.setup({ advanceTimers: vi.advanceTimersByTime })` + `vi.advanceTimersByTimeAsync(ms)`;
sieć przez `vi.stubGlobal('fetch', vi.fn())`. Wzorzec z testem wyścigu odpowiedzi: `examples/02-komponent-dom`.
Układ, przewijanie, CSS – nie tutaj, tylko `playwright`.

### C. Obliczenia pieniężne, parsowanie, normalizacja – test własności
Dla funkcji z regułą „zawsze” (suma rat = kwota, `parsuj(formatuj(x)) = x`, idempotencja) dodaj
`fc.assert(fc.property(...), { numRuns: 2000 })`. Przy porażce fast-check podaje zmniejszony
kontrprzykład i `seed`. Wzorzec: `examples/03-wlasciwosci-fast-check` (kontrprzykład 0,01 zł / 2 raty).

### D. Bramka CI i hak pre-commit
`scripts/bramka-vitest.sh KATALOG [--bez-pokrycia] [args]` – kody: 0 zielono, 1 testy nieudane,
2 próg pokrycia niespełniony, 3 brak testów / błąd uruchomienia (np. błąd składni pliku testu).
W CI: `CI=true` (brak migawki = błąd), raport JUnit/JSON jako artefakt, `--shard=i/n`.
Hak: `vitest related {staged_files} --run --passWithNoTests` (`references/konfiguracja-pokrycie-ci.md`).

### E. Test wisi, pada losowo albo „nie widzi” atrapy
Tabela objaw → przyczyna → naprawa: `references/bledy-i-migracja.md` §1 (tryb watch, brak `await`,
sztuczny czas bez przesuwania, ścieżka `vi.mock` ≠ import, przeciekające atrapy, migawki w CI).

### F. Migracja z Jest
`references/bledy-i-migracja.md` §2: `globals: true` na start, `jest.*` → `vi.*`,
`requireActual` → `await vi.importActual`, `moduleNameMapper` → `resolve.alias`.

### G. Wydajność funkcji
Plik `*.bench.ts`, `test('…', async ({ bench }) => …)` + `bench.compare` + `toBeFasterThan` –
API vitest 5 (stare `import { bench } from 'vitest'` → `TypeError: bench is not a function`).
`vitest bench --run`. Przykład i liczby: `references/projektowanie-testow.md` §7.

## 5. Kryteria jakości efektu

- Każda reguła biznesowa modułu ma test typowy + granice + błąd; nazwy testów = wymagania.
- Pokrycie gałęzi ≥ 75–85 % dla nowego kodu (linie ≥ 80–90 %), a niepokryte gałęzie są świadomą decyzją.
- Celowa usterka wykryta (opisana w raporcie), wynik `--sequence.shuffle` zielony.
- 0 prawdziwych żądań sieciowych, 0 prawdziwych timerów/snu, 0 zależności od bieżącej daty.
- Zestaw modułu < 1 s (przykłady: 20 testów w 114 ms, komponent DOM w 395 ms).
- Migawki małe i przejrzane; brak `it.only`, `it.skip` bez komentarza z powodem.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] `vitest run` (nie watch); wynik bramki wklejony z tego przebiegu (testy, pokrycie, czas).
- [ ] Wtyczki (coverage, DOM) z lokalnym vitest tej samej wersji – `pnpm exec vitest`.
- [ ] Niepokryte gałęzie przejrzane: dopisane testy albo uzasadnienie.
- [ ] Celowa usterka → czerwony test (co zepsuto, który test złapał).
- [ ] `--sequence.shuffle` zielone; `restoreMocks/unstubGlobals` w configu.
- [ ] Nowe/zmienione migawki przejrzane w diffie; `-u` tylko świadomie.
- [ ] Pliki prób (`node_modules`, `wyniki/`) usunięte przez `rm -r`.

## 7. Łańcuchy z innymi programami katalogu

- **Bramka web:** `eslint` → `tsc --noEmit` → **vitest** (+ pokrycie) → build `vite` → `playwright` →
  `lhci`/`pa11y` → `regresja-wizualna`.
- **Jakość testów:** **vitest** → `testy-mutacyjne-i-pokrycie` (Stryker z `testRunner: vitest`) –
  wynik mutacyjny pokazuje asercje, których brakuje mimo 100 % pokrycia.
- **Haki:** `lefthook` / `pre-commit` z `vitest related`.
- **Dane testowe:** `faker` (realistyczne dane PL), `fast-check` (losowe z regułami).
- **Raporty:** JSON + `jq`, JUnit do CI, HTML pokrycia (`wyniki/pokrycie/index.html`).
- **Wydajność szerzej:** `vitest bench` (funkcja) → `profilery-wydajnosci` (profil CPU) → `k6` (usługa).

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Wybór atrapy, `vi.mock`/`vi.hoisted`, sztuczny czas, asercje async, higiena atrap | `references/atrapy-czas-asynchronicznosc.md` |
| Globalny vs lokalny vitest, config, pokrycie i progi, raporty, CI, shard, hak | `references/konfiguracja-pokrycie-ci.md` |
| Komunikat błędu, test wisi/losowo pada, migracja z Jest | `references/bledy-i-migracja.md` |
| Co testować, budowa testu, fast-check, migawki, DOM, zapachy, benchmark | `references/projektowanie-testow.md` |
| Przygotowanie projektu | `scripts/przygotuj-projekt.sh KATALOG [--dom] [--bez-szablonu]` |
| Bramka z werdyktem | `scripts/bramka-vitest.sh KATALOG [--bez-pokrycia] [args vitest run]` |
| Moduł TS: reguły, granice, luka w pokryciu gałęzi, próg | `examples/01-modul-faktur/` |
| Komponent DOM: debounce, fetch, wyścig odpowiedzi | `examples/02-komponent-dom/` |
| Test własności znajdujący błąd groszowy | `examples/03-wlasciwosci-fast-check/` |

Szybkie polecenia: `vitest run`, `vitest run -t "wzorzec"`, `vitest run plik.test.ts`, `vitest list`,
`vitest related src/x.ts`, `vitest run --coverage`, `vitest run -u` (aktualizacja migawek),
`vitest run --reporter=junit --outputFile.junit=wyniki/junit.xml`, `vitest bench --run`.

Licencja: MIT (vitest, @vitest/coverage-v8, Testing Library, happy-dom, fast-check).

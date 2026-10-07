---
name: eslint
description: "Pakiet kompetencji: lintowanie JavaScript/TypeScript w ESLint 10 (konfiguracja płaska eslint.config.mjs) na serwerze Danaco Nexus – jako bramka jakości obok tsc i prettier. Uczy zbudować konfigurację JS/TS/React (files, globals, ignores), włączyć reguły świadome typów typescript-eslint (no-floating-promises, no-misused-promises, no-unsafe-*), które łapią błędy niewidoczne dla tsc, dodać zasady hooków i dostępność JSX (jsx-a11y), wdrożyć ESLint w starym kodzie bez blokowania pracy (tłumienia masowe --suppress-all z zapadką), bezpiecznie używać --fix, diagnozować konfigurację (--print-config, pliki ignorowane, błędy parsowania configu, ERESOLVE wtyczek) i raportować wynik w CI. Zawiera skrypt przygotowania projektu z wykrywaniem TS/React i bramkę z podsumowaniem per reguła. Użyj przy każdej zmianie w projekcie JS/TS, przed commitem/PR, przy wdrażaniu lintera w projekcie klienta, przy komunikatach „File ignored because no matching configuration”, „couldn't find an eslint.config”, „ERR_MODULE_NOT_FOUND”, „ERESOLVE”. Typy – tsc; formatowanie – prettier; bezpieczeństwo głębiej – semgrep."
---

# ESLint – bramka jakości JS/TS

ESLint analizuje kod statycznie i zgłasza błędy logiczne (nieużyte i niezdefiniowane zmienne, `==`,
obietnice bez `await`, hooki w warunkach), niebezpieczne wzorce (`eval`) i naruszenia konwencji;
część poprawia sam (`--fix`). Na Nexusie: globalny `eslint` 10.10.0; w projektach zawsze lokalny
(`npx eslint`) z wtyczkami projektu.

## 1. Kiedy i po co

| Zadanie | Narzędzie |
|---|---|
| Błędy logiczne, asynchroniczność, konwencje JS/TS | **eslint** |
| Błędy typów | `tsc --noEmit` (ESLint ich nie zastępuje; reguły z typami to uzupełnienie) |
| Formatowanie | `prettier` (bez reguł stylistycznych w ESLint) |
| Hooki React, dostępność w JSX | **eslint** + `react-hooks`, `jsx-a11y` |
| Dostępność wyrenderowanej strony | `pa11y` |
| Podatności z przepływem danych, reguły bezpieczeństwa wielojęzyczne | `semgrep` |
| Martwe eksporty/zależności, granice modułów, duplikaty | `knip`, `depcruise`, `jscpd` |
| Bardzo szybki filtr w edytorze/haku | `oxlint`, `biome` |
| CSS | `stylelint` |

## 2. Model mentalny specjalisty

1. **Linter łapie klasę błędów, nie styl.** Najcenniejsze reguły: `no-undef`, `no-unused-vars`,
   `eqeqeq`, a w TS – reguły obietnic z typami. Styl zostaw prettierowi.
2. **Trzy bramki się uzupełniają:** `tsc` (typy) – ESLint bez typów (wzorce) – ESLint z typami
   (asynchroniczność i `any`). W przykładzie 01: `tsc` 1, ESLint 4, ESLint z typami 11 problemów.
3. **Konfiguracja to kod.** Co nie pasuje do `files`, nie jest lintowane – zero problemów może
   znaczyć „nic nie sprawdzono”. Weryfikuj `--print-config` i liczbę lintowanych plików.
4. **Nowy kod czysty, stary dług maleje.** W istniejącym projekcie: tłumienia masowe z zapadką,
   nie obniżanie reguł ani `eslint-disable` hurtem.
5. **`--fix` to zmiana kodu.** Osobny commit, przejrzany `git diff`; poprawki „suggestion” tylko świadomie.
6. **Każde `eslint-disable` z uzasadnieniem i nazwą reguły**; zbędne dyrektywy = błąd
   (`reportUnusedDisableDirectives: "error"`).

## 3. Środowisko Nexusa (sprawdzone 02.10.2026)

- Globalny `eslint` 10.10.0 (bez wtyczek); w projektach `scripts/przygotuj-eslint.sh` instaluje
  lokalnie `eslint@10.10.0`, `@eslint/js@^10` (własna numeracja 10.0.x), `globals`, dla TS
  `typescript-eslint` 8.71 + `typescript`, dla React `react-hooks` 7.1 + `jsx-a11y` 6.10 (z
  `--legacy-peer-deps`: peer ESLint ≤ 9, działa pod 10). Instalacja z pamięci npm: 1,4 s.
- Czasy: mały projekt 0,3–0,6 s bez typów, 0,76 s z typami; `oxlint`/`biome` 0,04–0,05 s.
- Wbudowane formatery: `stylish`, `json`, `json-with-metadata`, `html`; `compact`/`checkstyle` wymagają
  pakietów `eslint-formatter-*`. W automatyzacji – `-f json`.
- Kody wyjścia: 0 czysto, 1 problemy (lub ostrzeżenia ponad `--max-warnings`), 2 błąd konfiguracji/
  uruchomienia (także niewyczyszczone tłumienia).

## 4. Przepisy

### A. ESLint w projekcie (nowym albo bez configu)
1. `scripts/przygotuj-eslint.sh KATALOG [--typy]` – wykrywa JS/TS/React, instaluje, zapisuje
   `eslint.config.mjs` (ignores, `files` dla JSX, `globals`, reguły bazowe, zbędne dyrektywy jako błąd).
2. `npx eslint --print-config <reprezentatywny plik>` – czy reguły i parser są takie, jak trzeba.
3. `scripts/bramka-eslint.sh KATALOG` – podsumowanie per reguła i plik, ile naprawialnych.
4. `--fix` (osobny commit, `git diff`), resztę naprawiaj ręcznie od reguł logicznych i bezpieczeństwa.
5. TS: obok `tsc --noEmit`; projekty z logiką asynchroniczną – `--typy` (przykład 01).

### B. Wdrożenie w starym kodzie bez blokowania zespołu
Config z `files` per typ modułów → `--fix` reguł naprawialnych → `npx eslint . --suppress-all` →
bramka w CI → przy każdej naprawie `--prune-suppressions` w tym samym commicie. Wzorzec z liczbami:
`examples/02-wdrozenie-w-starym-kodzie` (12 → zapadka → `no-var` usunięte `--fix`em).

### C. React
`przygotuj-eslint.sh` wykrywa `.jsx/.tsx` → hooki + jsx-a11y; dołóż `eslint-plugin-react` dla `jsx-key`.
Wzorzec: `examples/03-react-hooki-dostepnosc` (6 problemów → 0).

### D. Bramka w CI / hak
`scripts/bramka-eslint.sh KATALOG --max-warnings 0` (cache, JSON, kody 0/1/2); hak:
`eslint --cache --max-warnings 0 {staged_files}`; kolejność bramki web: **eslint** → `tsc` →
`prettier --check` → `stylelint` → `vitest` → build → `playwright`.

### E. Diagnoza „nie działa / nic nie znalazł”
| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ESLint couldn't find an eslint.config.* file` (kod 2) | brak configu / stary `.eslintrc` | `przygotuj-eslint.sh` albo migracja do płaskiego configu |
| kod 0 bez problemów na `.jsx`/`.vue` | pliki poza `files` | obiekt z `files: ["**/*.{js,jsx}"]`; sprawdź `eslint plik.jsx` → „File ignored…” |
| `Parsing error: 'import' and 'export' may appear only with 'sourceType: module'` w `eslint.config.mjs` | blok `commonjs` bez `files` | ogranicz `files` do kodu CommonJS |
| `ERR_MODULE_NOT_FOUND` | wtyczka niezainstalowana lokalnie / osierocony config w podkatalogu | `npm ls <pakiet>`, usuń stary config |
| `ERESOLVE … peer eslint@"…^9"` | wtyczka nie deklaruje ESLint 10 | `--legacy-peer-deps` i test działania |
| `ETARGET @eslint/js@10.10.0` | inna numeracja pakietu | `@eslint/js@^10` |
| kod 2 „suppressions left that do not occur anymore” | naprawiono dług | `--prune-suppressions` |
| reguła „nie działa” | późniejszy obiekt nadpisuje, `files` nie pasuje, `/* eslint-disable */` w pliku | `--print-config plik` |

## 5. Kryteria jakości efektu

- Config obejmuje wszystkie typy plików projektu (sprawdzone `--print-config` / brak „File ignored”).
- Reguły logiczne jako `error`; TS z `tsc` obok; projekty asynchroniczne – reguły z typami.
- Bramka: kod 0, `--max-warnings 0` dla nowego kodu, zbędne dyrektywy jako błąd.
- `--fix` w osobnym commicie; każde `eslint-disable` z regułą i uzasadnieniem.
- Stary dług: tłumienia w repo, liczby malejące; plan dla reguł bezpieczeństwa.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] Lokalny eslint i wtyczki w `devDependencies`; `eslint.config.mjs` w repo.
- [ ] Wynik bramki wklejony (błędy/ostrzeżenia per reguła, kod wyjścia) z bieżącego przebiegu.
- [ ] Liczba lintowanych plików zgodna z oczekiwaną (nic nie „wypadło” przez `files`/`ignores`).
- [ ] `tsc --noEmit` czysty (TS); `prettier --check` czysty.
- [ ] `git diff` po `--fix` przejrzany; brak gołych `eslint-disable`.
- [ ] Pliki prób (`node_modules`, `wyniki/`) usunięte (`rm -r`).

## 7. Łańcuchy z innymi programami katalogu

- **Bramka web:** **eslint** → `tsc` → `prettier` → `stylelint` → `vitest` → build `vite` → `playwright` →
  `lhci`/`pa11y` → `regresja-wizualna`.
- **Głębiej w kodzie:** `semgrep` (taint, reguły bezpieczeństwa), `knip` (martwy kod), `depcruise`
  (architektura), `jscpd` (duplikaty), `ast-grep` (masowe refaktoryzacje wzorców).
- **Haki:** `lefthook`, `pre-commit`; **szybki tryb:** `oxlint`, `biome`.
- **Testy jakości testów:** `testy-mutacyjne-i-pokrycie` – reguły lintera nie zastąpią asercji.

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Opcje CLI, konfiguracja płaska, 12 sprawdzonych przepisów (`--fix`, `--fix-dry-run`, `--max-warnings`, JSON, stdin, ignores, disable, TS, `--print-config`, formatery), wydajność i błędy | `references/opcje-i-przepisy.md` |
| Szablon configu, pułapki `files`/`commonjs`, reguły z typami, React/a11y, tłumienia masowe, cache/współbieżność, monorepo, oxlint/biome | `references/konfiguracja-typy-wdrozenie.md` |
| Reguły wbudowane wg kategorii, wtyczki, wspólna konfiguracja, debugowanie „reguła się nie stosuje” | `references/reguly-i-wtyczki.md` |
| Przygotowanie projektu (wykrywa TS/React) | `scripts/przygotuj-eslint.sh KATALOG [--typy] [--bez-instalacji]` |
| Bramka z podsumowaniem | `scripts/bramka-eslint.sh KATALOG [--max-warnings N] [--napraw] [--wyniki W] [args eslint]` |
| TS: tsc vs ESLint vs ESLint z typami (1 / 4 / 11) i poprawki | `examples/01-typescript-z-typami/` |
| Stary kod: tłumienia, zapadka, `--fix` | `examples/02-wdrozenie-w-starym-kodzie/` |
| React: hooki i dostępność, pułapki `files` i `ERESOLVE` | `examples/03-react-hooki-dostepnosc/` |

Licencje: ESLint, typescript-eslint, wtyczki React/jsx-a11y – MIT (sprawdzaj licencję każdej
dodatkowej wtyczki: `npm view <pakiet> license`).

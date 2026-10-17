---
name: jest
description: "Testy jednostkowe i integracyjne JavaScript i TypeScript w Node (Jest 30.5): asercje expect, testy parametryzowane test.each, atrapy funkcji, modułów i fetch, sztuczne zegary i daty, testy asynchroniczne, migawki z kontrolą w trybie --ci, pokrycie kodu z progami jako kontrola, moduły ES przez --experimental-vm-modules, wynik JSON dla CI. Używaj zawsze, gdy pada: napisz testy do tej funkcji, uruchom testy projektu z Jest, pokrycie testami JS, zaktualizuj migawki, test zawodzi tylko w CI, zamockuj fetch albo bazę — także gdy użytkownik nie wymienia Jest, a projekt ma go w package.json. Nowe projekty Vite i ESM obsłuży vitest, przeglądarkę playwright."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie jest; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1029
  program: jest
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "30.5.2"
---

# jest — testy JavaScript i TypeScript

Jest to kompletny framework testów: wyszukuje pliki `*.test.js`, `*.spec.js` i `__tests__/`,
uruchamia je równolegle w procesach Node, ma asercje, atrapy, migawki i pokrycie bez dodatkowych
pakietów. Test ma zawieść z czytelnym komunikatem dokładnie wtedy, gdy zachowanie się zepsuło —
nie przy refaktoryzacji, nie co miesiąc (daty), nie przy zmianie kolejności.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jest` → `kod/node/lib/node_modules/jest/bin/jest.js` (globalnie, Node 26) |
| wersja | 30.5.2 |
| zależności projektu | `ts-jest`, `jest-environment-jsdom`, `@testing-library/*` instaluj w projekcie (`pnpm add -D`) — globalny Jest ich użyje |
| pamięć transformacji | katalog tymczasowy systemu (`jest --clearCache`) |
| kody wyjścia | 0 sukces; 1 nieudane testy, nieudane migawki w `--ci` albo niespełnione progi pokrycia |

## Opcje (z `jest --help`)

| Wywołanie | Znaczenie |
|---|---|
| `jest [ŚCIEŻKA]` | testy (wszystkie albo pasujące do wzorca ścieżki) |
| `jest -t 'nazwa'` | testy o pasującej nazwie |
| `jest --coverage` | pokrycie: tabela, `coverage/lcov-report/index.html`, `coverage/lcov.info` |
| `jest --ci` | tryb CI: nowe migawki nie są zapisywane — brakująca migawka to błąd |
| `jest -u` | aktualizacja migawek (po przejrzeniu różnic) |
| `jest --runInBand`, `--maxWorkers=4` | jeden proces / limit procesów (na wspólnym serwerze 2–4) |
| `jest --listTests` | lista plików bez uruchamiania |
| `jest --json --outputFile=PLIK` | wynik maszynowy |
| `jest --bail`, `--detectOpenHandles`, `--testTimeout=ms`, `--randomize` | diagnoza |
| `jest --onlyChanged`, `--changedSince=main` | tylko testy dotknięte zmianą |

Konfiguracja: `"jest": { … }` w `package.json` albo `jest.config.js`/`.cjs`/`.mjs`.

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada projekt CommonJS: `suma.js` (brutto, kurs EUR przez
wstrzykiwany fetch, przypomnienie przez setTimeout, rabat), testy z `test.each`, atrapą fetch
i sztucznymi zegarami, test migawki oraz próg pokrycia gałęzi 90%.

### Migawki: tryb CI nie zapisuje nowych

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
jest --ci --maxWorkers=2 > ci.txt 2>&1 || echo "ci=$?"
jest --maxWorkers=2 > zwykle.txt 2>&1; echo "zwykle=$?"; grep Snapshots: zwykle.txt
jest --ci --maxWorkers=2 > ci2.txt 2>&1; echo "ci2=$?"
# oczekiwane: ci=1
# oczekiwane: zwykle=0
# oczekiwane: Snapshots:   1 written, 1 total
# oczekiwane: ci2=0
```

Migawki tworzysz lokalnie, przeglądasz plik `__snapshots__/*.snap` w diffie i commitujesz; CI tylko porównuje.

### Atrapy, zegary i test.each

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
jest --maxWorkers=2 suma.test.js > wynik.txt 2>&1; echo "kod=$?"
grep -E 'Tests:' wynik.txt
jest --maxWorkers=2 -t 'brutto' 2>&1 | grep Tests:
# oczekiwane: kod=0
# oczekiwane: Tests:       7 passed, 7 total
# oczekiwane: Tests:       4 skipped, 4 passed, 8 total
```

Atrapa `jest.fn().mockResolvedValue(…)` zastępuje sieć, `jest.useFakeTimers()` i
`advanceTimersByTime` sprawdzają dobę w milisekundach.

### Próg pokrycia jako kontrola

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
jest --ci -u --coverage --maxWorkers=2 > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'suma.js|does not meet' wynik.txt
# oczekiwane: kod=1
# oczekiwane: suma.js  |   91.66 |    66.66 |     100 |     100 | 6-17
# oczekiwane: Coverage for branches (66.66%) does not meet "global" threshold (90%)
```

Wszystkie testy przechodzą, a kod 1 wynika z progu — gałąź `rabat` od 1000 zł nie ma testu.
Progi ustawiaj realistycznie (obecny poziom minus 2 punkty) i podnoś stopniowo.

### Wynik JSON dla CI

```bash przepis
sh "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
jest -u --maxWorkers=2 --json --outputFile=wynik.json > /dev/null 2>&1
python3 -c "import json; d=json.load(open('wynik.json')); print(d['numPassedTests'], d['numFailedTests'], d['success'])"
jest --listTests | wc -l
# oczekiwane: 8 0 True
# oczekiwane: 2
```

Raport JUnit: reporter `jest-junit` w projekcie (`--reporters=default --reporters=jest-junit`).

### Moduły ES

```bash przepis
mkdir -p esm && cd esm
printf '{"type":"module","jest":{"testEnvironment":"node","transform":{}}}' > package.json
printf 'export const vat = (n) => Math.round(n * 1.23 * 100) / 100;\n' > vat.js
printf "import { vat } from './vat.js';\ntest('vat', () => { expect(vat(100)).toBe(123); });\n" > vat.test.js
jest > bez.txt 2>&1 || echo "bez-flagi=$?"
NODE_OPTIONS=--experimental-vm-modules jest > z.txt 2>&1; echo "z-flaga=$?"; grep Tests: z.txt
# oczekiwane: bez-flagi=1
# oczekiwane: z-flaga=0
# oczekiwane: Tests:       1 passed, 1 total
```

Projekt w pełni ESM lepiej przenieść na `vitest` (to samo API, natywne ESM i TypeScript).

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `1 snapshot failed` tylko w CI | `--ci` nie zapisuje nowych migawek | utwórz lokalnie i commituj |
| kod 1 mimo „all passed” | niespełniony próg pokrycia | dopisz testy albo świadomie zmień próg |
| 0 testów, `Cannot use import statement` | moduły ES bez trybu VM | `NODE_OPTIONS=--experimental-vm-modules` |
| `Configure a transform … CommonJS` | TypeScript bez transformacji | ts-jest albo Babel (`references/techniki-zaawansowane.md`) |
| `jest-environment-jsdom cannot be found` | jsdom nie jest w zestawie od Jest 28 | `pnpm add -D jest-environment-jsdom` |
| „did not exit one second after the test run” | otwarty serwer, połączenie, timer | `afterAll` z zamknięciem, `--detectOpenHandles` |
| test z datą pada co miesiąc | prawdziwy czas | `useFakeTimers` i `setSystemTime` |
| różne wyniki lokalnie i w CI | `TZ`, `LANG`, kolejność | `TZ=Europe/Warsaw`, `--randomize` do wykrycia |
| Jest obejmuje obce pliki | brak `package.json` w katalogu | uruchamiaj w katalogu projektu |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy potrzebujesz wzoru testów (test.each, atrapa fetch, zegary, migawka, próg pokrycia) albo chcesz sprawdzić działanie Jest |
| [references/techniki-zaawansowane.md](references/techniki-zaawansowane.md) | gdy mockujesz moduły, testujesz daty, TypeScript, serwer HTTP, bazę, DOM, niestabilne testy albo przeglądasz zestaw klienta |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jest` · danaco-id-1029 · plik `SKILL.md`

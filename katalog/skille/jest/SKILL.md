---
name: jest
description: "Jest 30.5 na serwerze Danaco — testy jednostkowe i integracyjne JavaScript/TypeScript w Node: asercje expect, testy parametryzowane (test.each), mocki funkcji, modułów i czasu, testy asynchroniczne, migawki (snapshot) z kontrolą w trybie --ci, pokrycie kodu z progami, moduły ES (NODE_OPTIONS=--experimental-vm-modules), TypeScript przez Babel lub ts-jest, wynik JSON/JUnit do CI. Użyj, gdy pada „napisz testy do tej funkcji”, „uruchom testy projektu”, „pokrycie testami”, „zaktualizuj migawki”, „test zawodzi tylko w CI”, „mock fetch/bazy”, „testy w Jest”. Nowy projekt na Vite/ESM — vitest (zgodne API, szybszy); testy w przeglądarce — playwright; Python — pytest; testy mutacyjne — stryker."
license: "Jest — MIT; użycie komercyjne bez ograniczeń."
---

# Jest — testy jednostkowe JavaScript i TypeScript

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Jest (Meta, obecnie OpenJS) to kompletny framework testów dla JavaScriptu: wyszukiwanie plików testów,
asercje (`expect`), mocki, migawki, pokrycie kodu i równoległe uruchamianie — bez dodatkowych pakietów.
Na serwerze: **Jest 30.5.0** zainstalowany globalnie w Node 26.

Zmierzone (01.10.2026): projekt z jednym plikiem testów (6 testów: dodawanie, `test.each` × 3, wyjątek,
migawka) z `--coverage` — **0,23 s** czasu Jesta, 0,49 s łącznie ze startem Node; pokrycie 100%.

Kiedy sięgać:
- projekt już używa Jesta (najczęstsze w starszych projektach React, Node/Express, NestJS, React Native);
- testy logiki biznesowej (wyliczenia, walidacje, formatowanie) w Node;
- testy z mockami zależności (baza, HTTP, czas, system plików);
- migawki dla struktur danych i wyrenderowanych komponentów.

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| Nowy projekt Vite / ESM / TypeScript | `vitest` (skill `vitest`) | to samo API, natywne ESM i TS, szybszy |
| Testy w prawdziwej przeglądarce, E2E | `playwright` (skill `playwright`) | jsdom to nie przeglądarka |
| Testy API przez HTTP z zewnątrz | `hurl`, `newman` | deklaratywne pliki |
| Python | `pytest` | — |
| Sprawdzenie jakości testów | `stryker` (skill `testy-mutacyjne-i-wlasciwosciowe`) | testy mutacyjne |
| Wydajność | `autocannon`, `k6` | obciążenie, nie poprawność |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/jest` → `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/jest/bin/jest.js` |
| Node | `/danaco-nexus/danaco-programs/kod/node/bin/node` (v26) |
| Babel w instalacji Jesta | `…/jest/node_modules/@babel/*` — tylko składnia i transformacje wewnętrzne, **bez** `preset-typescript` |
| `preset-typescript` (pożyczany) | `/danaco-nexus/danaco-programs/kod/node/lib/node_modules/jscodeshift/node_modules/@babel/preset-typescript` |

Projektowe zależności testów (`ts-jest`, `jest-environment-jsdom`, `@testing-library/*`) instaluj w
projekcie przez `pnpm add -D` (wspólny magazyn pnpm) — globalny Jest ich użyje, jeśli są w
`node_modules` projektu.

## 3. Pliki tymczasowe i cache

- Jest trzyma pamięć podręczną transformacji w katalogu tymczasowym systemu (`/tmp/jest_*`) — czyści ją
  `jest --clearCache`; nic nie trafia do `~`.
- Raporty pokrycia (`coverage/`), migawki (`__snapshots__/`), wyniki JSON — w katalogu projektu.
- Dodaj do `.gitignore`: `coverage/`. Migawki (`__snapshots__/`) **commituj** — to część testów.

## 4. Polecenia i opcje

| Wywołanie | Znaczenie |
|---|---|
| `jest` | wszystkie testy (`*.test.js`, `*.spec.js`, `__tests__/`) |
| `jest src/faktury` | testy w ścieżce (wzorzec) |
| `jest -t 'brutto'` | testy o pasującej nazwie |
| `jest --coverage` | pokrycie (tabela + `coverage/lcov-report/index.html`) |
| `jest --ci` | tryb CI: **nowe migawki nie są zapisywane** — brakująca migawka = błąd |
| `jest -u` | aktualizacja migawek (po przejrzeniu różnic!) |
| `jest --runInBand` / `--maxWorkers=4` | jeden proces / limit procesów |
| `jest --listTests` | lista plików bez uruchamiania |
| `jest --json --outputFile=wynik.json` | wynik maszynowy |
| `jest --bail` | przerwij po pierwszym nieudanym pliku |
| `jest --detectOpenHandles` | wskaż niezamknięte uchwyty (serwery, timery) blokujące zakończenie |
| `jest --clearCache` | wyczyść pamięć transformacji |

Konfiguracja: `"jest": { … }` w `package.json` albo `jest.config.js`/`.cjs`/`.mjs` (`--config`).
Pomoc `jest --help` jest po polsku.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Pierwsze testy w projekcie

```js
// suma.js
function brutto(netto, vat = 0.23) {
  if (netto < 0) throw new Error('ujemna kwota');
  return Math.round(netto * (1 + vat) * 100) / 100;
}
module.exports = { brutto };
```

```js
// suma.test.js
const { brutto } = require('./suma');
describe('brutto', () => {
  test.each([[100, 123], [10.5, 12.92], [0, 0]])('brutto(%p) = %p', (n, b) => {
    expect(brutto(n)).toBe(b);
  });
  test('odrzuca ujemne', () => { expect(() => brutto(-1)).toThrow('ujemna'); });
});
```

`jest` → `Tests: 4 passed`. Zasady: jeden `describe` na jednostkę, nazwy testów jako zdania opisujące
zachowanie, przypadki brzegowe (zero, ujemne, puste, zaokrąglenia groszy) w `test.each`. Kwoty
w złotych licz w groszach (liczby całkowite) albo zaokrąglaj jak w przykładzie — `0.1 + 0.2 !== 0.3`.

### Przepis 2. Migawki i tryb CI

```js
test('struktura faktury', () => {
  expect({ netto: 100, brutto: brutto(100) }).toMatchSnapshot();
});
```

Sprawdzone: pierwsze uruchomienie `jest --ci` → **kod 1** („1 snapshot failed … re-run jest with -u”),
bo w trybie CI nowe migawki nie są zapisywane; zwykłe `jest` zapisuje `__snapshots__/suma.test.js.snap`
(kod 0); kolejne `jest --ci` → kod 0. Praktyka: migawki tworzysz lokalnie, przeglądasz plik `.snap`
w diffie i commitujesz; CI tylko porównuje. `jest -u` aktualizuje wszystkie zmienione migawki —
używaj po świadomej zmianie i zawsze z przeglądem diffu. Dla małych obiektów lepsze są migawki
w kodzie: `toMatchInlineSnapshot()` (Jest wpisuje wartość do pliku testu).

### Przepis 3. Mocki: funkcje, moduły, zależności zewnętrzne

```js
test('kurs z atrapy fetch', async () => {
  const atrapa = jest.fn().mockResolvedValue({ json: async () => ({ rates: [{ mid: 4.27 }] }) });
  await expect(kursEUR(atrapa)).resolves.toBe(4.27);
  expect(atrapa).toHaveBeenCalledWith(expect.stringContaining('api.nbp.pl'));
});
```

Sprawdzone (kod 0). Wstrzykiwanie zależności (funkcja `pobierz` jako parametr z domyślnym `fetch`) jest
najprostsze i nie wymaga magii. Gdy kod importuje moduł na sztywno:

```js
jest.mock('./baza');                       // cały moduł zastąpiony automatycznymi atrapami
const baza = require('./baza');
baza.znajdzKlienta.mockResolvedValue({ id: 1, nazwa: 'Danaco' });
jest.spyOn(console, 'error').mockImplementation(() => {});   // wycisz i sprawdzaj wywołania
```

`jest.mock` jest „podnoszone” na początek pliku — zmienne używane w fabryce (`jest.mock('x', () => …)`)
muszą mieć nazwy zaczynające się od `mock`. Po teście: `jest.restoreAllMocks()` (w `afterEach`) albo
`"restoreMocks": true` w konfiguracji.

### Przepis 4. Czas i zegary (setTimeout, daty)

```js
test('przypomnienie po dobie', () => {
  jest.useFakeTimers(); const cb = jest.fn();
  przypomnienie(cb);                                  // setTimeout(…, 24 h)
  expect(cb).not.toHaveBeenCalled();
  jest.advanceTimersByTime(24 * 3600 * 1000);
  expect(cb).toHaveBeenCalledWith('termin');
  jest.useRealTimers();
});
```

Sprawdzone: test doby trwa milisekundy. Daty: `jest.setSystemTime(new Date('2026-10-01T08:00:00Z'))`
po `useFakeTimers()` — testy terminów płatności, świąt, stref czasowych bez zależności od dnia
uruchomienia. Strefa: uruchamiaj z `TZ=Europe/Warsaw jest` (zmiana czasu letniego!).

### Przepis 5. Pokrycie kodu z progami

```json
{ "jest": { "testEnvironment": "node",
            "coverageThreshold": { "global": { "branches": 90, "lines": 90 } } } }
```

Sprawdzone: przy pokryciu gałęzi 20% `jest --coverage` wypisuje `Jest: Coverage for branches (20%) does
not meet "global" threshold (90%)` i kończy się **kodem 1**, mimo że wszystkie testy przeszły — tak
bramka jakości zatrzymuje scalenie. Tabela pokazuje niepokryte wiersze (`Uncovered Line #s`); raport
HTML: `coverage/lcov-report/index.html`, plik dla narzędzi: `coverage/lcov.info` (np. `diff-cover`).
Progi ustawiaj realistycznie (np. obecny poziom − 2 pp.) i podnoś stopniowo.

### Przepis 6. Moduły ES

Sprawdzone: projekt z `"type": "module"` i `import` w testach — samo `jest` znajduje 0 testów (błąd
składni), a `NODE_OPTIONS=--experimental-vm-modules jest` → `Tests: 1 passed` (z ostrzeżeniem
`ExperimentalWarning: VM Modules`). Mockowanie modułów ES wymaga `jest.unstable_mockModule` i
dynamicznego `await import()` po nim. Jeśli projekt jest w pełni ESM — rozważ `vitest`.

### Przepis 7. TypeScript

Najtrwalsze: w projekcie `pnpm add -D ts-jest @types/jest typescript` i `"preset": "ts-jest"` w
konfiguracji (sprawdza też typy) albo `@babel/preset-typescript` (tylko usuwa typy, szybciej).
Bez instalacji (sprawdzone) — presety pożyczone z globalnej instalacji `jscodeshift`:

```js
// babel.config.cjs
const P = '/danaco-nexus/danaco-programs/kod/node/lib/node_modules/jscodeshift/node_modules/@babel';
module.exports = { presets: [`${P}/preset-typescript`], plugins: [`${P}/plugin-transform-modules-commonjs`] };
```

Wynik: `vat.test.ts` → `Tests: 1 passed`. Bez transformacji Jest kończy się komunikatem `Configure a
transform (e.g. babel-jest) that compiles this file to CommonJS`. Rozwiązanie z pożyczonymi presetami
jest kruche (zależy od cudzej instalacji) — do jednorazowych prób; w repozytorium klienta zależności
w `devDependencies`.

### Przepis 8. Wynik dla CI i raportów

```bash
jest --ci --coverage --json --outputFile=wynik-testow.json
python3 -c "import json;d=json.load(open('wynik-testow.json'));print(d['numPassedTests'], d['numFailedTests'], d['success'])"   # 3 0 True
```

Format JUnit XML (dla systemów CI): `jest-junit` jako reporter w projekcie (`--reporters=default
--reporters=jest-junit`). Kod wyjścia: 0 sukces, 1 nieudane testy, nieudane migawki w `--ci` albo
niespełnione progi pokrycia.

### Przepis 9. Test integracyjny serwera HTTP (bez zewnętrznych pakietów)

```js
const { utworz } = require('./serwer');               // zwraca http.Server (bez listen)
let srv, adres;
beforeAll(done => { srv = utworz().listen(0, '127.0.0.1', () => {
  adres = `http://127.0.0.1:${srv.address().port}`; done(); }); });   // port 0 = wolny losowy
afterAll(done => srv.close(done));
test('GET /zdrowie', async () => {
  const r = await fetch(`${adres}/zdrowie`);
  expect(r.status).toBe(200);
  await expect(r.json()).resolves.toEqual({ ok: true, sciezka: '/zdrowie' });
});
```

Sprawdzone: `Tests: 1 passed`. Bez `afterAll(… close …)` test przechodzi, ale `jest --detectOpenHandles`
pokazuje `1 open handle … TCPSERVERWRAP` — Jest czeka albo kończy z ostrzeżeniem „did not exit one second
after”. Zasada: każdy zasób otwarty w `beforeAll` zamykasz w `afterAll` (serwery, połączenia z bazą,
timery). Port `0` unika kolizji, gdy testy biegną równolegle. Aplikacje Express/Fastify: eksportuj
`app` bez `listen` (Fastify ma `app.inject()` bez sieci).

### Przepis 10. Testy z bazą danych

- SQLite: baza w pamięci (`new Database(':memory:')` w better-sqlite3 lub `node:sqlite` w Node 26) —
  świeża na każdy test (`beforeEach`), migracje uruchamiane w setupie.
- PostgreSQL: osobny klaster testowy w katalogu projektu (skill `postgresql`: `initdb` + `pg_ctl` na
  wolnym porcie) albo schemat na test i `ROLLBACK` po teście; nigdy baza produkcyjna klienta.
- Testy z bazą uruchamiaj `--runInBand`, jeśli współdzielą jedną bazę — równoległe procesy zakłócają się.

### Przepis 11. Komponenty i DOM (jsdom)

Sprawdzone: `"testEnvironment": "jsdom"` bez pakietu → `Test environment jest-environment-jsdom cannot be
found … As of Jest 28 "jest-environment-jsdom" is no longer shipped by default`. W projekcie:
`pnpm add -D jest-environment-jsdom @testing-library/dom @testing-library/jest-dom` (+ `@testing-library/react`
dla Reacta). Środowisko można ustawić per plik komentarzem `/** @jest-environment jsdom */` na górze —
reszta testów zostaje w szybszym `node`. jsdom nie renderuje CSS ani układu — wygląd i interakcje
sprawdzaj w Playwright.

### Przepis 12. Niestabilne i wolne testy — diagnoza

```bash
jest -t 'nazwa testu' --runInBand          # jeden test, jeden proces — łatwiejsze śledzenie
jest --detectOpenHandles                   # co blokuje zakończenie (przepis 9)
jest --testTimeout=20000                   # dłuższy limit dla wolnych testów integracyjnych (domyślnie 5 s)
jest --randomize --seed=1234               # losowa kolejność — wykrywa zależności między testami
node --inspect-brk $(command -v jest) --runInBand -t 'nazwa'   # debugger (Chrome DevTools)
```

Typowe przyczyny niestabilności: wspólny stan między testami (moduł z globalną zmienną, ta sama baza),
prawdziwy czas i daty (przepis 4), sieć (zawsze mock albo lokalny serwer), kolejność wyników z bazy
bez `ORDER BY`, strefa czasowa i lokalizacja (`TZ`, `LANG` w CI). `test.only` i `test.skip` pomagają
w diagnozie, ale nie mogą trafić do repozytorium (regułę daje `eslint-plugin-jest`: `no-focused-tests`).

### Przepis 13. Organizacja i dobre praktyki (wiedza dziedzinowa)

- Wzorzec **Przygotuj – Wykonaj – Sprawdź** (Arrange–Act–Assert) w każdym teście; jedna przyczyna
  niepowodzenia na test.
- Testuj zachowanie przez publiczne API modułu, nie szczegóły implementacji — refaktoryzacja nie
  powinna psuć testów.
- Dane testowe czytelne i minimalne (fabryki: `zrobKlienta({ nip: … })`), bez losowości bez ziarna.
- Piramida: dużo szybkich testów jednostkowych, mniej integracyjnych, nieliczne E2E (Playwright).
- Pokrycie to miara pomocnicza: 100% wierszy nie znaczy, że przypadki brzegowe są sprawdzone —
  jakość testów weryfikują testy mutacyjne (Stryker).
- Nazwy plików obok kodu (`faktura.js` + `faktura.test.js`) albo `__tests__/` — konsekwentnie w projekcie.
- Komunikaty asercji czytelne dla człowieka: `expect(wynik).toEqual(oczekiwany)` daje diff obiektów;
  unikaj `expect(a === b).toBe(true)` (komunikat „expected true, received false” nic nie mówi).

### Przepis 14. Tabela przypadków i testy własnościowe

Tabela w szablonie (czytelna przy wielu kolumnach):

```js
test.each`
  netto  | stawka  | oczekiwane
  ${100} | ${0.23} | ${123}
  ${100} | ${0.08} | ${108}
  ${100} | ${0}    | ${100}
`('netto $netto przy VAT $stawka = $oczekiwane', ({ netto, stawka, oczekiwane }) => {
  expect(Math.round(netto * (1 + stawka) * 100) / 100).toBe(oczekiwane);
});
```

Testy własnościowe (fast-check — sprawdza regułę na setkach losowych danych i podaje najmniejszy
kontrprzykład):

```js
const fc = require('/danaco-nexus/danaco-programs/kod/node/lib/node_modules/fast-check/lib/cjs/fast-check.js');
test('brutto nie mniejsze niż netto', () => {
  fc.assert(fc.property(fc.integer({ min: 0, max: 10000000 }), grosze => brutto(grosze / 100) >= grosze / 100));
});
```

Sprawdzone: 4 testy (własność + 3 wiersze tabeli) przechodzą. Pułapka: `require('…/fast-check')` (bez
ścieżki do `lib/cjs`) kończy się `Must use import to load ES Module` — globalny fast-check jest ESM;
w projekcie `pnpm add -D fast-check` i zwykły `require('fast-check')` rozwiązuje to samo. Własności
dobrze sprawdzają reguły typu „zaokrąglenie nie zmienia kwoty o więcej niż grosz”, „sortowanie jest
stabilne”, „zapis i odczyt dają to samo” (serializacja), „rabat nigdy nie daje ceny ujemnej”.

### Przepis 15. Przegląd istniejącego zestawu testów u klienta

```bash
jest --listTests | wc -l                         # ile plików testów
jest --ci --coverage --json --outputFile=w.json  # stan wyjściowy: ile przechodzi, pokrycie
grep -rn "test.only\|describe.only\|test.skip\|xit(" --include=*.test.* src | head   # zapomniane only/skip
jest --randomize --seed=$RANDOM                  # czy testy są niezależne od kolejności
```

Raport z przeglądu: liczba testów i czas, odsetek przechodzących, pokrycie (wiersze/gałęzie), lista
pominiętych testów, testy niestabilne (różne wyniki przy losowej kolejności), brakujące testy dla
krytycznych modułów (płatności, uprawnienia, obliczenia podatków). To lepszy punkt startu rozmowy
z klientem niż samo „pokrycie 63%”.

## 6. Integracja z innymi programami serwera

- `vitest` — następca dla projektów Vite/ESM (to samo API `describe/test/expect/vi`).
- `playwright` — E2E i testy komponentów w przeglądarce; `pa11y`, `axe` — dostępność.
- `stryker` (skill `testy-mutacyjne-i-wlasciwosciowe`) — testy mutacyjne na bazie testów Jesta.
- `diff-cover` — pokrycie tylko zmienionych wierszy (`coverage/lcov.info` + git diff).
- `eslint` (z `eslint-plugin-jest`) — reguły dla testów; `bramka` — automatyczne bramki jakości.
- `postgresql`, `sqlite3` — bazy testowe; `hurl` — testy HTTP spoza procesu.

## 7. Wydajność

- Jest uruchamia pliki testów w osobnych procesach roboczych (domyślnie liczba rdzeni − 1) — na
  współdzielonym serwerze ustaw `--maxWorkers=4` albo `50%`.
- Start każdego procesu i transformacje to koszt stały — dużo małych plików testów jest wolniejszych
  niż kilka większych; pamięć podręczna transformacji przyspiesza kolejne uruchomienia.
- `--onlyChanged` / `--changedSince=main` — tylko testy dotknięte zmianą (wymaga git).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `1 snapshot failed` tylko w CI | `--ci` nie zapisuje nowych migawek | utwórz migawki lokalnie i commituj (przepis 2) |
| Kod 1 mimo „Tests: all passed” | niespełniony próg pokrycia | przepis 5 — dopisz testy albo popraw próg świadomie |
| `Cannot use import statement outside a module` / 0 testów | moduły ES bez trybu VM | `NODE_OPTIONS=--experimental-vm-modules` (przepis 6) |
| `Configure a transform … compiles this file to CommonJS` | TypeScript bez transformacji | ts-jest lub Babel (przepis 7) |
| `jest-environment-jsdom cannot be found` | jsdom nie jest w Jest od wersji 28 | `pnpm add -D jest-environment-jsdom` (przepis 11) |
| „Jest did not exit one second after the test run” | otwarty serwer/połączenie/timer | `afterAll` + `--detectOpenHandles` (przepis 9) |
| `The module factory of jest.mock() is not allowed to reference any out-of-scope variables` | zmienna w fabryce bez prefiksu `mock` | nazwij `mockX` albo użyj `jest.requireActual` |
| Test zależny od daty pada co miesiąc | prawdziwy czas | `useFakeTimers` + `setSystemTime` (przepis 4) |
| Wyniki różne lokalnie i w CI | `TZ`, `LANG`, kolejność | jawne `TZ=Europe/Warsaw`, sortowanie, `--randomize` do wykrycia |
| `Must use import to load ES Module` przy pakiecie z node_modules | pakiet wydany jako ESM | ścieżka do wersji `cjs`, `transformIgnorePatterns` albo tryb ESM (przepis 6) |
| `Exceeded timeout of 5000 ms` | wolny test integracyjny albo brak `await` | `await`/`return` w teście, `--testTimeout` |

## 9. Checklista

- [ ] Testy obok kodu, nazwy opisujące zachowanie, przypadki brzegowe w `test.each`.
- [ ] Zależności zewnętrzne (sieć, czas, baza) pod kontrolą: atrapy albo lokalne zasoby testowe.
- [ ] Migawki przejrzane i zacommitowane; CI uruchamia `jest --ci --coverage`.
- [ ] Progi pokrycia ustawione realistycznie; raport `lcov` dla narzędzi.
- [ ] Zasoby zamykane w `afterAll`; brak ostrzeżeń o otwartych uchwytach.
- [ ] Brak `test.only`/`test.skip` w repozytorium.
- [ ] Dane testowe zmyślone (bez danych osobowych klientów), niezależne od strefy czasowej i daty uruchomienia.

## 10. Ścieżka nauki

Zasada: test ma zawieść z czytelnym komunikatem dokładnie wtedy, gdy zachowanie się zepsuło —
nie przy refaktoryzacji, nie co miesiąc (daty), nie przy zmianie kolejności.

1. Przepis 1 (testy i `test.each`) → przepis 5 (pokrycie) → przepis 15 (przegląd cudzych testów).
2. Przepisy 3–4 (mocki, czas) — testy bez zależności zewnętrznych.
3. Przepisy 2 i 8 (migawki, CI) — praca zespołowa.
4. Przepisy 6–7, 9–12 — ESM, TypeScript, integracja, diagnoza niestabilności.

## 11. Licencja

Jest — MIT. Testy i dane testowe są częścią kodu projektu — nie umieszczaj w nich prawdziwych danych
osobowych klientów (RODO); używaj danych zmyślonych (`faker`, skill `faker`).

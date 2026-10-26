---
skill: jest
danaco-id: danaco-id-1029
program: jest
plik: references/techniki-zaawansowane.md
temat: "Mockowanie modułów, daty, TypeScript, serwer HTTP i baza w testach, jsdom, testy własnościowe, diagnoza niestabilności, przegląd cudzych testów"
---

# Jest — techniki zaawansowane

Kiedy czytać ten plik: gdy kod testowany importuje zależności na sztywno (potrzebny `jest.mock`),
testy zależą od daty lub strefy czasowej, projekt jest w TypeScripcie albo testuje komponenty DOM,
trzeba przetestować serwer HTTP lub kod z bazą danych, testy są niestabilne albo wolne, albo
przeglądasz zestaw testów klienta.

## 1. Mockowanie modułów

```js
jest.mock('./baza');                        // cały moduł zastąpiony automatycznymi atrapami
const baza = require('./baza');
baza.znajdzKlienta.mockResolvedValue({ id: 1, nazwa: 'Danaco' });
jest.spyOn(console, 'error').mockImplementation(() => {});
```

- `jest.mock` jest podnoszone na początek pliku — zmienne używane w fabryce `jest.mock('x', () => …)`
  muszą mieć nazwy zaczynające się od `mock`, inaczej błąd „module factory … out-of-scope variables”.
- Po teście `jest.restoreAllMocks()` w `afterEach` albo `"restoreMocks": true` w konfiguracji.
- Najprościej: wstrzykiwanie zależności (funkcja `pobierz` jako parametr z domyślnym `fetch`) — bez magii.
- Moduły ES: `jest.unstable_mockModule('./x.js', () => …)` i dopiero potem `await import('./x.js')`.

## 2. Daty i strefa czasowa

`jest.useFakeTimers()` i `jest.setSystemTime(new Date('2026-10-01T08:00:00Z'))` — testy terminów
płatności, świąt, stref bez zależności od dnia uruchomienia. Uruchamiaj z `TZ=Europe/Warsaw`
(zmiana czasu letniego). Po teście `jest.useRealTimers()`.

## 3. TypeScript

W projekcie: `pnpm add -D ts-jest @types/jest typescript` i `"preset": "ts-jest"` (sprawdza też typy)
albo `@babel/preset-typescript` (tylko usuwa typy, szybciej). Bez transformacji Jest kończy się
komunikatem „Configure a transform (e.g. babel-jest) that compiles this file to CommonJS”.
Na jednorazowe próby można pożyczyć presety z instalacji jscodeshift na serwerze:

```js
// babel.config.cjs
const P = '/danaco-nexus/danaco-programs/code/node/lib/node_modules/jscodeshift/node_modules/@babel';
module.exports = { presets: [`${P}/preset-typescript`], plugins: [`${P}/plugin-transform-modules-commonjs`] };
```

To rozwiązanie zależy od cudzej instalacji — w repozytorium klienta zależności w `devDependencies`.

## 4. Serwer HTTP w teście

```js
const { utworz } = require('./serwer');                 // zwraca http.Server bez listen
let srv, adres;
beforeAll(done => { srv = utworz().listen(0, '127.0.0.1', () => {
  adres = `http://127.0.0.1:${srv.address().port}`; done(); }); });   // port 0 = wolny
afterAll(done => srv.close(done));
```

Bez `afterAll(… close …)` Jest ostrzega „did not exit one second after the test run”, a
`--detectOpenHandles` pokazuje `TCPSERVERWRAP`. Każdy zasób z `beforeAll` zamykaj w `afterAll`.
Express/Fastify: eksportuj `app` bez `listen` (Fastify ma `app.inject()` bez sieci).

## 5. Baza danych

- SQLite w pamięci (`new Database(':memory:')`, `node:sqlite`) — świeża baza na test, migracje w setupie.
- PostgreSQL: osobny klaster testowy w katalogu projektu (`initdb` + `pg_ctl` na wolnym porcie) albo
  schemat na test i `ROLLBACK`; nigdy baza produkcyjna.
- Wspólna baza → `--runInBand`, inaczej równoległe procesy się zakłócają.

## 6. Komponenty i DOM

`"testEnvironment": "jsdom"` wymaga pakietu `jest-environment-jsdom` w projekcie (od Jest 28 nie ma go
w zestawie): `pnpm add -D jest-environment-jsdom @testing-library/dom @testing-library/jest-dom`.
Środowisko per plik: komentarz `/** @jest-environment jsdom */` na górze. jsdom nie renderuje CSS ani
układu — wygląd sprawdzaj w Playwright.

## 7. Testy własnościowe

```js
const fc = require('fast-check');        // w projekcie: pnpm add -D fast-check
test('brutto nie mniejsze niż netto', () => {
  fc.assert(fc.property(fc.integer({ min: 0, max: 10000000 }), g => brutto(g / 100) >= g / 100));
});
```

fast-check sprawdza regułę na setkach losowych danych i podaje najmniejszy kontrprzykład. Dobre reguły:
zaokrąglenie nie zmienia kwoty o więcej niż grosz, zapis i odczyt dają to samo, rabat nie daje ceny ujemnej.

## 8. Niestabilne i wolne testy

```bash
jest -t 'nazwa testu' --runInBand          # jeden test, jeden proces
jest --detectOpenHandles                   # co blokuje zakończenie
jest --testTimeout=20000                   # limit dla wolnych testów (domyślnie 5 s)
jest --randomize --seed=1234               # losowa kolejność wykrywa zależności między testami
node --inspect-brk "$(command -v jest)" --runInBand -t 'nazwa'   # debugger
```

Przyczyny: wspólny stan między testami, prawdziwy czas, sieć, wyniki z bazy bez `ORDER BY`, `TZ`
i `LANG` w CI. `test.only`/`test.skip` nie mogą trafić do repozytorium (`eslint-plugin-jest`).

## 9. Przegląd zestawu testów klienta

```bash
jest --listTests | wc -l
jest --ci --coverage --json --outputFile=w.json
grep -rn "test.only\|describe.only\|test.skip\|xit(" --include=*.test.* src | head
jest --randomize --seed="$RANDOM"
```

Raport: liczba testów i czas, odsetek przechodzących, pokrycie wierszy i gałęzi, pominięte testy,
testy niestabilne, brakujące testy krytycznych modułów (płatności, uprawnienia, podatki). Jakość
asercji zweryfikują testy mutacyjne (`stryker`).

## 10. Dobre praktyki

- Przygotuj – Wykonaj – Sprawdź w każdym teście; jedna przyczyna porażki na test.
- Testuj zachowanie przez publiczne API modułu, nie szczegóły implementacji.
- Dane testowe minimalne i zmyślone (bez danych osobowych klientów), bez losowości bez ziarna.
- Kwoty licz w groszach albo zaokrąglaj jawnie — `0.1 + 0.2 !== 0.3`.
- `expect(wynik).toEqual(oczekiwany)` daje czytelny diff; `expect(a === b).toBe(true)` — nie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jest` · danaco-id-1029 · plik `references/techniki-zaawansowane.md`

# Projektowanie testów jednostkowych – rzemiosło

## 1. Co testować

1. **Reguły biznesowe i obliczenia** (kwoty, VAT, terminy, uprawnienia, walidacje) – najwyższy zwrot.
2. **Granice i błędy**: 0, 1, wartość maksymalna, pusta lista, ujemne, `null`, niepoprawny format,
   błąd zależności (HTTP 404/500, brak pliku). Raport pokrycia gałęzi wskazuje, których brakuje.
3. **Kontrakt publiczny modułu**, nie funkcje prywatne. Jeśli prywatna funkcja „wymaga” testu –
   zwykle powinna być osobnym modułem.
4. **Regresje**: każdy naprawiony błąd = test, który bez poprawki jest czerwony.

Nie testuj: frameworka (że React renderuje), getterów bez logiki, stałych, implementacji
(„wywołano funkcję pomocniczą X”) – chyba że wywołanie jest efektem (wysłano e-mail, zapisano plik).

## 2. Budowa testu

- **Przygotuj – wykonaj – sprawdź** (AAA), jedna czynność na test; kilka asercji o tym samym
  zachowaniu jest w porządku.
- **Nazwa = wymaganie**: „termin w sobotę przesuwa się na poniedziałek”, nie „test terminPlatnosci 2”.
  Raport nieudanych testów ma się czytać jak lista złamanych wymagań.
- **Dane jawne w teście**: `new Date('2026-10-03T12:00:00Z')` zamiast „dzisiaj + 7”. Liczby oczekiwane
  wpisane ręcznie (policzone niezależnie), nie wyliczone tym samym kodem co produkcja.
- **Tabele** (`it.each`) dla tej samej reguły na wielu danych – przykład 01: `grosze(1.005) = 1.01`,
  `grosze(2.675) = 2.68`, `grosze(-1.005) = -1.01`.
- **Asercje precyzyjne**: `toEqual({ netto: 59.97, vat: 13.79, brutto: 73.76 })` zamiast
  `toBeTruthy()`; `toThrow(new RangeError('…'))` zamiast samego `toThrow()`.
- **Liczby zmiennoprzecinkowe**: kwoty w groszach (liczby całkowite) albo jawne zaokrąglanie;
  `toBeCloseTo(x, 2)` tylko gdy błąd zaokrąglenia jest akceptowalny z definicji (np. statystyka).

## 3. Testy własności (fast-check)

Zamiast przykładów – reguła, która ma zachodzić dla KAŻDEGO wejścia; biblioteka losuje setki wejść
i zmniejsza (shrink) kontrprzykład do najprostszego.
```js
import fc from 'fast-check';
fc.assert(fc.property(
  fc.integer({ min: 1, max: 10_000_000 }).map((g) => g / 100),   // kwota 0,01–100 000,00 zł
  fc.integer({ min: 1, max: 48 }),                                // liczba rat
  (k, n) => sumaWGroszach(rozloz(k, n)) === Math.round(k * 100)), { numRuns: 2000 });
```
Przykład 03: naiwny podział rat złamany już w 1. próbie, kontrprzykład po zmniejszeniu: **0,01 zł na
2 raty** (2 × 0,01 = 0,02 ≠ 0,01). Typowe własności: odwracalność (`parsuj(formatuj(x)) == x`),
niezmienniki (suma, długość, posortowanie), idempotencja (`norm(norm(x)) == norm(x)`), porównanie
z prostą implementacją wzorcową, „nie rzuca wyjątku dla żadnego wejścia”. Przy porażce fast-check
podaje `seed` – wpisz go do `{ seed }`, żeby odtworzyć. Globalnie: `fast-check` 4.10.2 w
`/danaco-nexus/danaco-programs/kod/node/lib/node_modules`, w projekcie `pnpm add -D fast-check`.

## 4. Migawki – z dyscypliną

Dobre do: dużych struktur, które są wynikiem (wygenerowany JSON, AST, komunikaty błędów),
`toMatchInlineSnapshot` dla małych. Złe do: całego HTML komponentu (zmienia się przy każdej klasie –
ludzie odruchowo robią `-u`). Migawka jest kodem: przeglądaj ją w diffie, trzymaj małą.

## 5. Testy komponentów (DOM)

Testing Library: szukaj jak użytkownik (`getByRole`, `getByLabelText`), działaj jak użytkownik
(`user-event`, nie `element.click()` ani ręczne `dispatchEvent`), sprawdzaj to, co widać
(`role=status`, tekst), a nie stan wewnętrzny komponentu. `happy-dom` jest szybszy, `jsdom`
pełniejszy (np. `getComputedStyle`, nawigacja); rzeczy zależne od układu (wymiary, przewijanie,
widoczność CSS) – tylko w prawdziwej przeglądarce (`playwright` albo vitest browser mode).

## 6. Zapachy testów

| Zapach | Co z tym zrobić |
|---|---|
| Test powtarza logikę produkcyjną, żeby policzyć oczekiwaną wartość | wpisz wartość policzoną ręcznie |
| 10 atrap, 1 asercja | testujesz okablowanie – przetestuj niżej (funkcje czyste) albo wyżej (integracja) |
| `if`/pętle w teście | rozbij na `it.each` |
| Test „nic nie sprawdza” (brak `expect`, `expect(true)`) | `expect.assertions(n)`; Stryker wykaże to jako przeżyte mutanty |
| Wspólny obiekt modyfikowany przez testy | fabryka danych w każdym teście |
| `sleep`/prawdziwe timery | sztuczny czas |
| Test trwa > 100 ms | sieć/dysk/timery – atrapa albo przenieś do testów integracyjnych |

## 7. Wydajność – benchmark jako test (vitest 5)

```ts
// *.bench.ts
test('formatter współdzielony jest szybszy', async ({ bench }) => {
  const f = new Intl.NumberFormat('pl-PL', { style: 'currency', currency: 'PLN' });
  const w = await bench.compare(
    bench('wspoldzielony', () => { f.format(123.45); }),
    bench('nowy', () => { new Intl.NumberFormat('pl-PL', { style: 'currency', currency: 'PLN' }).format(123.45); }));
  expect(w.get('wspoldzielony')).toBeFasterThan(w.get('nowy'));
});
```
`vitest bench --run --reporter=verbose` (3,7 s): współdzielony 2 910 382 op/s, nowy 78 856 op/s – 37× (sprawdzone 01.10.2026).
Benchmark mierzy funkcję w izolacji; wydajność usługi pod obciążeniem – `k6`, profil CPU –
`profilery-wydajnosci`.

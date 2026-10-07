# Atrapy, sztuczny czas, kod asynchroniczny

Sprawdzone 01.10.2026 (vitest 5.0.0, Node 26.8.2): wszystkie fragmenty uruchomione w kopii
roboczej `examples/01-modul-faktur` i `examples/02-komponent-dom`.

## 1. Którą atrapę wybrać

| Potrzeba | Narzędzie | Przykład |
|---|---|---|
| Zależność wstrzykiwana parametrem | zwykła funkcja albo `vi.fn()` | `przeliczNaPLN(100, 'EUR', pobierz)` – najczystsze, bez magii |
| Sprawdzić, czy i jak wywołano | `vi.fn()` + `toHaveBeenCalledWith/Once/Times` | `expect(pobierz).toHaveBeenCalledWith(url)` |
| Podmienić jedną funkcję eksportu | `vi.spyOn(modul, 'nazwa').mockReturnValue(…)` | `vi.spyOn(repo, 'teraz')` (działa na ESM w vitest 5) |
| Podmienić cały moduł (fs, klient HTTP, SDK) | `vi.mock('modul', () => ({ … }))` | `vi.mock('node:fs/promises', …)` |
| Zmienna używana w fabryce `vi.mock` | `vi.hoisted(() => ({ … }))` | patrz §2 |
| Globalne `fetch`, `localStorage`, `matchMedia` | `vi.stubGlobal('fetch', vi.fn())` | przykład 02 |
| Zmienne środowiska | `vi.stubEnv('KLUCZ', 'wartość')` | przywracane przy `unstubEnvs: true` |
| Czas, `setTimeout`, `Date` | `vi.useFakeTimers({ now })` | §3 |

**Zasada:** atrapuj granice systemu (sieć, system plików, zegar, losowość, zewnętrzne SDK), a nie
własne funkcje czyste. Test, w którym atrapą jest wszystko poza testowaną linijką, sprawdza
implementację, nie zachowanie – i pęka przy każdej refaktoryzacji. Gdy kod trudno przetestować bez
`vi.mock`, często lepiej wstrzyknąć zależność parametrem (jak `pobierz = fetch`).

## 2. `vi.mock` – wynoszenie na górę pliku

```ts
import { it, expect, vi } from 'vitest';
const { readFileMock } = vi.hoisted(() => ({ readFileMock: vi.fn() }));
vi.mock('node:fs/promises', () => ({ readFile: readFileMock }));
import { wczytajKlienta } from './repo';     // import po vi.mock – i tak dostanie atrapę

it('wczytuje i przycina nazwę', async () => {
  readFileMock.mockResolvedValue('{"nazwa":"  ACME sp. z o.o. "}');
  await expect(wczytajKlienta(7)).resolves.toEqual({ nazwa: 'ACME sp. z o.o.' });
  expect(readFileMock).toHaveBeenCalledWith('/dane/klienci/7.json', 'utf8');
});
```
`vi.mock` jest przenoszone przed wszystkie importy, więc fabryka nie widzi zwykłych zmiennych
z pliku (`ReferenceError: Cannot access '…' before initialization`) – stąd `vi.hoisted`.
Częściowa atrapa: `vi.mock('./modul', async (orig) => ({ ...(await orig()), jednaFunkcja: vi.fn() }))`.

## 3. Sztuczny czas

```ts
afterEach(() => { vi.useRealTimers(); });
it('dzień po terminie = przeterminowana', () => {
  vi.useFakeTimers({ now: new Date('2026-10-22T08:00:00Z') });   // ustala też Date.now()
  expect(przeterminowana('2026-10-21')).toBe(true);
});
it('debounce', async () => {
  vi.useFakeTimers();
  wpisz('kubek');
  expect(fetch).not.toHaveBeenCalled();
  await vi.advanceTimersByTimeAsync(300);                  // wersja Async opróżnia też obietnice
  expect(fetch).toHaveBeenCalledOnce();
});
```
- `advanceTimersByTime` (synchr.) vs `advanceTimersByTimeAsync` – gdy w callbacku timera jest
  `await`, używaj wersji Async, inaczej asercja wykona się przed rozwiązaniem obietnicy.
- `vi.runAllTimers()` przy `setInterval` – nieskończona pętla; używaj `advanceTimersByTime(n)`.
- **Zakleszczenie (sprawdzone):** `vi.useFakeTimers(); await new Promise(r => setTimeout(r, 1000))` –
  nikt nie przesuwa zegara, test kończy się `Error: Test timed out in 1500ms`.
- `@testing-library/user-event` ze sztucznym czasem: `userEvent.setup({ advanceTimers: vi.advanceTimersByTime })`,
  inaczej `user.type` czeka na prawdziwe opóźnienia między klawiszami i wisi.

## 4. Asercje asynchroniczne

```ts
await expect(przeliczNaPLN(100, 'EUR', pobierz)).resolves.toBe(425.37);
await expect(przeliczNaPLN(1, 'XYZ', blad404)).rejects.toThrow('NBP: HTTP 404 dla XYZ');
expect(() => wartoscPozycji(zla)).toThrow(new RangeError('Ilość musi być dodatnia: X'));
```
Brak `await` przed `expect(...).resolves/rejects` = test zawsze zielony (asercja kończy się po teście;
vitest 5 ostrzega, ale nie zawsze przerywa). `expect.assertions(n)` wymusza, że w teście wykonano n
asercji – przydatne przy callbackach. Wyścigi odpowiedzi (stara odpowiedź nadpisuje nową) testuj
obietnicą zwalnianą ręcznie – wzorzec w `examples/02-komponent-dom` (test „wyścig”).

## 5. Higiena atrap

W configu: `restoreMocks: true, unstubGlobals: true, unstubEnvs: true` (szablon
`scripts/przygotuj-projekt.sh`). Bez tego atrapa z jednego testu przecieka do następnego i wynik
zależy od kolejności – wykryjesz to `vitest run --sequence.shuffle --sequence.seed=7`.
`mockClear` czyści historię wywołań, `mockReset` także implementację, `mockRestore` przywraca
oryginał (dla `spyOn`).

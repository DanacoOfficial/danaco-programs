# testy-mutacyjne-i-wlasciwosciowe — katalog generatorów fast-check i operatorów mutacji

## Katalog generatorów fast-check (do budowy własnych właściwości)

| Generator | Produkuje |
|---|---|
| `fc.integer()` / `fc.integer({min, max})` | liczby całkowite, opcjonalnie w zakresie |
| `fc.float()` / `fc.double()` | liczby zmiennoprzecinkowe |
| `fc.string()` | dowolne stringi (w tym znaki specjalne, Unicode) |
| `fc.string({minLength, maxLength})` | stringi o kontrolowanej długości |
| `fc.boolean()` | `true`/`false` |
| `fc.array(fc.integer())` | tablica losowej długości elementów danego typu |
| `fc.record({pole: fc.string()})` | obiekt o zadanym kształcie z losowymi wartościami pól |
| `fc.oneof(fc.integer(), fc.string())` | losowy wybór jednego z kilku generatorów |
| `fc.constantFrom('a', 'b', 'c')` | losowy wybór z listy stałych wartości |
| `fc.date()` | losowe daty (w tym wartości brzegowe jak Unix epoch) |
| `fc.emailAddress()`, `fc.webUrl()`, `fc.ipV4()` | generatory domenowe do typowych formatów danych |

## Typowe właściwości warte sprawdzenia (wzorce niezależne od konkretnej domeny)

- **Przemienność**: `f(a, b) === f(b, a)` (przepis 4.1 głównego pliku).
- **Łączność**: `f(f(a, b), c) === f(a, f(b, c))`.
- **Idempotentność**: `f(f(x)) === f(x)` (np. normalizacja tekstu zastosowana dwukrotnie nie zmienia
  wyniku drugi raz).
- **Odwracalność (round-trip)**: `deserializuj(serializuj(x)) === x` — klasyczna, bardzo wartościowa
  właściwość dla funkcji kodujących/dekodujących (JSON, Base64, własny format binarny).
- **Niezmienniki (invariants)**: właściwość PRAWDZIWA niezależnie od operacji, np. „posortowana
  tablica ma tę samą długość co oryginalna” dla dowolnej funkcji sortującej.
- **Zgodność z implementacją referencyjną**: `nowaSzybszaWersja(x) === starWolnaWersjaSprawdzona(x)`
  dla dowolnego `x` — przydatne przy optymalizacji wydajności bez zmiany zachowania.

## Konfiguracja liczby przypadków i ziarna losowości (powtarzalność)

```javascript
fc.assert(fc.property(fc.integer(), fc.integer(), (a, b) => dodaj(a, b) === dodaj(b, a)),
  { numRuns: 1000, seed: 42 });
```
`numRuns` (domyślnie 100, widoczne w przepisie 4.1 głównego pliku) kontroluje liczbę losowych
przypadków — więcej = większa szansa znalezienia rzadkiego błędu, kosztem czasu. `seed` ustawia
ziarno generatora losowego — **kluczowe dla powtarzalności w CI**: bez stałego ziarna każde
uruchomienie testuje INNE losowe przypadki, co oznacza, że test może przejść dziś i zawieść jutro na
tym samym kodzie (flaky test) — dla stabilnych testów w pipeline CI zawsze ustawiaj jawny `seed`.

## Katalog operatorów mutacji (wspólna terminologia obu narzędzi mutacyjnych)

| Kategoria mutacji | Przykład (przed → po) |
|---|---|
| Operator arytmetyczny | `a + b` → `a - b` |
| Operator relacyjny | `a > b` → `a >= b`, `a > b` → `a < b` |
| Operator logiczny | `a && b` → `a \|\| b` |
| Literał logiczny | `x > 0` → `true` / `false` (niezależnie od `x`) |
| Negacja warunku | `if (x)` → `if (!x)` |
| Usunięcie ciała bloku | `{ zrobCos(); }` → `{}` (potwierdzone w przepisie 4.5 głównego pliku — `EmptyBlock`/podobne) |
| Zmiana stałej | `limit = 10` → `limit = 11` / `limit = 0` |
| Usunięcie wywołania metody | `obj.metoda()` → (brak wywołania) |

Zarówno `cargo-mutants`, jak i `stryker` implementują ten sam ogólny zestaw kategorii (dostosowany
do składni odpowiedniego języka) — znajomość tej wspólnej terminologii ułatwia czytanie raportów
obu narzędzi bez uczenia się dwóch osobnych słowników.

## Ograniczanie zakresu mutacji do konkretnego pliku/funkcji

```bash
cargo mutants -f src/logika_biznesowa.rs --no-times -o wyniki
```
```json
// stryker.config.json
{"mutate": ["src/logika_biznesowa.js", "!src/logika_biznesowa.test.js"]}
```
Przy pierwszym kontakcie z testami mutacyjnymi na DUŻYM, nieznanym projekcie klienta, zawsze zacznij
od ZAWĘŻONEGO zakresu (jeden plik/moduł uznany za najbardziej krytyczny) zamiast uruchamiać pełny
przebieg na całym projekcie — pozwala oszacować czas i sens kontynuowania, zanim zainwestuje się
znacznie dłuższy czas pełnego przebiegu (patrz ostrzeżenie o koszcie w SKILL.md sekcja 5).

## Interpretacja pełnego raportu stryker — pozostałe kategorie wyniku

Obok "Survived" (przeżyła, zauważone w przepisie 4.5 głównego pliku) i "Killed" (wykryta, przepis
4.4 dla Rust), stryker rozróżnia dodatkowo:
- **Timeout** — mutacja spowodowała nieskończoną pętlę/znaczące spowolnienie, test przerwano z
  przekroczeniem czasu (traktowane jako "złapane" — spowolnienie też jest wykrywalnym efektem błędu).
- **NoCoverage** — linia z mutacją NIE jest w ogóle wykonywana przez żaden test (gorsze niż
  "Survived" — oznacza brakujące pokrycie podstawowe, nie tylko słaby test).
- **CompileError** — mutacja spowodowała kod nieprawidłowy składniowo (pomijana z wyniku — nie
  liczy się jako sensowna mutacja do testowania).

Rozróżnienie "Survived" od "NoCoverage" jest ważne przy priorytetyzacji naprawy: `NoCoverage` wymaga
NAPISANIA nowego testu od zera (nic obecnie nie sprawdza tej linii), `Survived` wymaga WZMOCNIENIA
istniejącego testu (test już dotyka tej linii, tylko za słabo weryfikuje efekt).

## Dlaczego `cargo mutants` testuje najpierw "Unmutated baseline"

Krok `ok Unmutated baseline` (widoczny w przepisie 4.4 głównego pliku) uruchamia testy na
ORYGINALNYM, niezmutowanym kodzie PRZED jakąkolwiek mutacją — jeśli ten krok się nie powiedzie
(testy nie przechodzą nawet bez mutacji), całe dalsze mutation testing jest bezsensowne i
`cargo-mutants` przerywa działanie z jasnym komunikatem, zamiast generować mylące wyniki dla
kodu, który i tak nie przechodzi testów w stanie wyjściowym. Zawsze sprawdzaj ten krok jako
pierwszy przy diagnozowaniu nieoczekiwanego wyniku (np. same "survived" mogą oznaczać zepsuty,
niedziałający zestaw testów, nie tylko słabą jego jakość).

## Łączenie fast-check z runnerem testów (nie tylko samodzielny skrypt)

Przepis 4.1 głównego pliku uruchamia `fast-check` jako samodzielny skrypt Node dla prostoty
demonstracji — w praktycznym projekcie `fast-check` integruje się z dowolnym runnerem testów (Vitest,
Jest) jako zwykły test:

```javascript
import { describe, it } from 'vitest';
import fc from 'fast-check';
import { dodaj } from '../src/kalkulator.js';

describe('wlasciwosci kalkulatora', () => {
  it('dodawanie jest przemienne', () => {
    fc.assert(fc.property(fc.integer(), fc.integer(), (a, b) => dodaj(a, b) === dodaj(b, a)));
  });
});
```
W realnym projekcie z prawidłowo skonfigurowanym `package.json`/`node_modules`, import `from
'fast-check'` (bez pełnej ścieżki) działa normalnie — pełna ścieżka bezpośrednia do pliku w
`/danaco-nexus/danaco-programs/kod/node/lib/node_modules/` (przepis 4.1 głównego pliku) była konieczna wyłącznie
dlatego, że projekt testowy w tej sesji nie miał własnego, lokalnego `node_modules` z zainstalowanym
`fast-check` — w projekcie klienta z właściwym `package.json`/instalacją zależności, zwykły import
bez pełnej ścieżki jest właściwym, przenośnym sposobem.

## Kiedy testy właściwościowe NIE są dobrym wyborem

Nie każda funkcja nadaje się do testowania właściwościowego — brak jasnej, prostej do wyrażenia
WŁAŚCIWOŚCI matematycznej/logicznej (jak przemienność, odwracalność) często oznacza, że zwykłe testy
przykładowe są właściwszym, prostszym narzędziem. Typowe przypadki, gdzie `fast-check` się nie
sprawdza dobrze: funkcje z efektami ubocznymi trudnymi do zamodelowania jako właściwość (np. wysyłka
e-maila), logika UI zależna od układu wizualnego, kod z zewnętrznymi zależnościami sieciowymi bez
mocków. Testy właściwościowe najlepiej sprawdzają się w kodzie CZYSTYM (funkcje bez efektów
ubocznych, deterministyczne dla danego wejścia) — logika biznesowa, parsery, algorytmy, struktury
danych, konwersje formatów.

## Koszt czasowy testów mutacyjnych — jak oszacować przed pełnym przebiegiem

```bash
cargo mutants --list | wc -l    # liczba mutacji BEZ ich uruchamiania
```
Przed pełnym `cargo mutants`/`stryker run` na nieznanym, większym projekcie klienta, `--list` (Rust)
albo suchy przebieg z ograniczonym zakresem plików (JS/TS) daje szacunek LICZBY mutacji do
przetestowania — pomnożone przez czas pojedynczego uruchomienia całego zestawu testów, daje grubą
ocenę całkowitego czasu PRZED zaangażowaniem się w pełny, potencjalnie wielogodzinny przebieg na
współdzielonym serwerze. Dla dużej liczby mutacji rozważ próbkowanie (losowy podzbiór mutacji) albo
ograniczenie do najbardziej krytycznego modułu zamiast całego projektu na raz.

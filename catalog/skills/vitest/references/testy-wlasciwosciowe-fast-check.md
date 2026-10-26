---
skill: vitest
danaco-id: danaco-id-1059
program: vitest
plik: references/testy-wlasciwosciowe-fast-check.md
temat: "Testy właściwościowe fast-check w Vitest: wzorce właściwości, generatory, generator przy progu, shrinking i ziarno"
---

# Testy właściwościowe z fast-check w Vitest

Kiedy czytać ten plik: gdy testy przykładowe nie wystarczają (parsery, konwersje, reguły progowe) i chcesz sprawdzić regułę na setkach losowych wejść z najmniejszym kontrprzykładem. Biblioteka `fast-check` 4.10.2 jest w globalnych `node_modules` serwera (`/danaco-nexus/danaco-programs/code/node/lib/node_modules`); w projekcie klienta zainstaluj ją lokalnie (`npm i -D fast-check`).

## Od jakiej właściwości zacząć

| Wzorzec | Postać | Przykład |
|---|---|---|
| round-trip | `parsuj(formatuj(x)) == x` | kwoty, daty, JSON, CSV, kodowanie |
| niezmiennik | wynik zawsze spełnia warunek | `0 ≤ rabat ≤ 7% kwoty`, posortowana lista ma tę samą długość |
| monotoniczność (metamorficzna) | zmiana wejścia daje przewidywalną zmianę wyniku | większy koszyk, nie mniejsza kwota do zapłaty |
| wyrocznia | porównanie z prostą, wolną, pewną implementacją | nowa funkcja podatku wobec tabeli referencyjnej |
| idempotentność | `f(f(x)) == f(x)` | normalizacja NIP, przycinanie spacji |
| przemienność, łączność | `f(a, b) == f(b, a)` | dodawanie, scalanie |
| „nie wybucha" | dowolne wejście, brak wyjątku innego niż oczekiwany | parser danych od klienta |

Właściwość wyprowadzaj z wymagań, nie z kodu: test, który odtwarza implementację, nic nie sprawdza.
Testy właściwościowe nie służą do kodu z trudnymi do opisania efektami ubocznymi (wysyłka e-maila),
logiki zależnej od układu wizualnego ani kodu z zewnętrznymi zależnościami sieciowymi bez atrap; najlepiej
działają na kodzie czystym: logika biznesowa, parsery, algorytmy, konwersje formatów.

## Generatory

| Generator | Produkuje |
|---|---|
| `fc.integer({min, max})`, `fc.nat(max)` | liczby całkowite |
| `fc.float()`, `fc.double()` | liczby zmiennoprzecinkowe |
| `fc.string({minLength, maxLength})` | napisy (także znaki specjalne i Unicode) |
| `fc.boolean()`, `fc.date()` | wartości logiczne, daty z wartościami brzegowymi |
| `fc.array(gen)`, `fc.record({pole: gen})` | tablice i obiekty o zadanym kształcie |
| `fc.oneof(a, b)`, `fc.constantFrom('a', 'b')` | wybór generatora lub stałej |
| `fc.emailAddress()`, `fc.webUrl()`, `fc.ipV4()` | typowe formaty danych |

## Przepis: właściwości w Vitest i błąd przy progu

```bash przepis
bash "$SKILL_DIR/scripts/wlasciwosci-probne.sh" > /dev/null
nice -n 10 vitest run 2>&1 | grep -E 'Tests|Test Files'
# oczekiwane: Tests  2 passed (2)
# limit: 120
```

Skrypt zakłada `rabat.js` (próg 1000 zł: `k >= 100000` groszy daje 5%) i dwa testy: właściwość „rabat mieści się
w granicach" oraz właściwość monotoniczności z wąskim generatorem przy progu, która musi znaleźć błąd.

Reguła „kwota po rabacie nie maleje, gdy koszyk rośnie" jest naruszona na progu: koszyk 995,23 zł
kosztuje 995,23 zł, a koszyk 1000,00 zł — 950,00 zł. Kontrprzykład z `seed: 7` to `[99523, 477]`
(komunikat: `Property failed after 29 tests`). Szeroki generator (`fc.nat(1e7)` i `fc.nat(1e4)`)
tego okna zwykle nie trafia i test przechodzi. Losowanie z szerokiego zakresu prawie nigdy nie trafia
w wąskie okno przy progu, więc generator skupiaj wokół stałych z kodu (progi, limity, granice typów) albo
łącz: `fc.oneof(fc.integer({min: 90000, max: 110000}), fc.nat(1e10))`.

## Shrinking i powtarzalność

- Shrinking daje kontrprzykład lokalnie minimalny, nie zawsze najmniejszy (część mniejszych wartości,
  np. wielokrotności 100, przechodzi). Przy nieczytelnym kontrprzykładzie zawęź generator.
- Komunikat błędu zawiera `{ seed, path }`; przekazane do `fc.assert(…, { seed, path })` odtwarzają
  dokładnie ten przypadek.
- `numRuns` (domyślnie 100) zwiększa szansę na rzadki błąd kosztem czasu. W CI zawsze ustaw jawny
  `seed`, inaczej test może przejść dziś i zawieść jutro na tym samym kodzie.
- Znaleziony kontrprzykład zapisz jako zwykły test przykładowy (regresja) albo w opcji `examples: [[-1]]`.
- Sto przypadków trwa milisekundy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vitest` · danaco-id-1059 · plik `references/testy-wlasciwosciowe-fast-check.md`

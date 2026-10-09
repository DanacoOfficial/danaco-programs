---
name: testy-mutacyjne-i-wlasciwosciowe
description: "Ocena i wzmacnianie testów ponad pokrycie linii: testy mutacyjne (cargo-mutants 27.1 dla Rust, StrykerJS 10 z vitest dla JS/TS) i testy właściwościowe (fast-check w JS/TS, Hypothesis 6.168 w Pythonie). Uczy czytać przeżyłe mutanty i dopisywać brakujące asercje, odróżniać mutanty równoważne, ustawiać progi i bramki CI (kody wyjścia), dobierać właściwości (round-trip, niezmiennik, monotoniczność, wyrocznia) i generatory skupione na granicach, korzystać ze shrinkingu i ziarna. Sięgaj, gdy pada: czy testy coś sprawdzają, mutation score, testy mutacyjne, przeżyłe mutanty, property-based testing, testy właściwościowe, fast-check, Hypothesis, stryker, cargo mutants, pokrycie 100% a błędy."
license: "cargo-mutants — MIT/Apache-2.0; StrykerJS — Apache-2.0; fast-check — MIT; Hypothesis — MPL-2.0."
---

# Testy mutacyjne i właściwościowe — czy testy naprawdę łapią błędy

## 1. Do czego służy i kiedy sięgać

Pokrycie linii mówi, **co się wykonało**, a nie **co zostało sprawdzone**. Dwie techniki zamykają
tę lukę z dwóch stron:

- **Testy mutacyjne** psują kod w drobny, systematyczny sposób (`>=` → `<`, `+=` → `-=`, ciało
  funkcji → stała) i uruchamiają testy. Mutant **zabity** = testy wykryły zmianę; **przeżył** =
  istnieje błąd, którego testy nie zauważą. Wynik: lista konkretnych miejsc z brakującą asercją.
- **Testy właściwościowe** zamiast kilku przykładów opisują **regułę** prawdziwą dla wszystkich
  danych i sprawdzają ją na setkach losowych wejść; po porażce zmniejszają (shrinking)
  kontrprzykład do prostej postaci.

| Sytuacja | Technika |
|---|---|
| „pokrycie 95%, a błędy i tak przechodzą na produkcję” | mutacyjne — pokażą, gdzie testy nic nie sprawdzają |
| przegląd testów klienta / ocena PR z testami | mutacyjne na zmienionych plikach (`--in-diff`, `--incremental`) |
| parser, serializacja, formatowanie kwot/dat, konwersje | właściwościowe (round-trip) |
| reguły biznesowe z progami (rabaty, podatki, limity) | właściwościowe z generatorem skupionym przy progu + przykłady graniczne |
| logika z wieloma kombinacjami wejść | właściwościowe |
| kod bez testów, pokrycie < 60% | najpierw zwykłe testy i pokrycie (`narzedzia`, `pokrycie-testami-c-cpp`) — mutacje jeszcze nic nie dodadzą |
| UI, integracje sieciowe, kod niedeterministyczny | ani jedno, ani drugie bez wcześniejszej izolacji (mocki, stały czas) |

## 2. Na serwerze (sprawdzone 01.10.2026)

| Narzędzie | Wywołanie | Uwagi |
|---|---|---|
| cargo-mutants 27.1.0 | `cargo mutants …` | **`cargo-mutants --version` daje `unexpected argument '--version'`, `Usage: cargo <COMMAND>`** — to wtyczka cargo; nakładka ustawia `CARGO_HOME` konta, gdy wspólny jest tylko do odczytu |
| StrykerJS 10.0.0 | `stryker run` | runner `@stryker-mutator/vitest-runner` i `vitest` 5.0 są w globalnym `node_modules` i projekt bez własnych zależności ich nie potrzebuje (sprawdzone: przebieg bez `node_modules` w projekcie) |
| fast-check | `import fc from 'fast-check'` | biblioteka, nie polecenie; `npx vitest run` rozwiązuje import z instalacji globalnej (sprawdzone) |
| Hypothesis 6.168.3 | `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python -m pytest` | pytest 9.1.1, pytest-xdist; baza kontrprzykładów w `HYPOTHESIS_STORAGE_DIRECTORY` (`/danaco-nexus/danaco-cache/konta/<konto>/xdg/hypothesis`), nie w katalogu projektu |
| `/usr/bin/hypothesis` | — | to tylko CLI ghostwritera/codemodów (wymaga `black`), **nie** uruchamia testów |

Testy mutacyjne są ciężkie (cały zestaw testów × liczba mutantów): zawsze `nice -n 19`,
`timeout`, `-j 4` / `concurrency: 4` (serwer współdzielony, 32 rdzenie).

## 3. Co odróżnia dobre testy od testów fasadowych

1. **Asercja na dokładnej wartości**, nie na kierunku: `assert_eq!(rabat(200_000), 10_000)` zabija
   mutant `/` → `*`; `assert!(rabat(200_000) > 0)` go przepuszcza (sprawdzone, §5.1).
2. **Każda gałąź i każdy parametr ma przypadek, który zmienia wynik** — parametr `staly: bool`
   nieużyty w żadnym teście = 2 przeżyłe mutanty.
3. **Granice**: wartość na progu i tuż obok (`100_000` i `99_999`). Uwaga: cargo-mutants zamienia
   `>=` tylko na `<`, nie na `>` — granicy za Ciebie nie wymusi; Stryker generuje też `>`.
4. **Wynik mutacyjny jest wskaźnikiem, nie celem**: 100% na trywialnym kodzie nic nie znaczy;
   przeżyły mutant w obliczaniu kwoty ma większą wagę niż dziesięć w komunikatach logów.
5. **Właściwość opisuje regułę z wymagań** (np. „więcej towaru nigdy nie kosztuje mniej”), a nie
   odtwarza implementację w teście.

Progi orientacyjne (do uzgodnienia z zespołem): logika biznesowa i finansowa ≥ 80–90% wyniku
mutacyjnego; kod pomocniczy ≥ 60%; poniżej 50% — testy praktycznie nie chronią przed regresją.

## 4. Proces pracy

1. Upewnij się, że testy przechodzą na niezmienionym kodzie (cargo-mutants sam robi „Unmutated
   baseline”; przy porażce bazowej nic nie testuje).
2. Oszacuj koszt: `cargo mutants --list | wc -l` × czas `cargo test`; w JS liczba mutantów jest
   w pierwszych liniach logu. Duży projekt → ogranicz do zmienionych plików (`--in-diff`,
   `-f`, `mutate` w konfiguracji).
3. Uruchom, przeczytaj **każdy** przeżyły mutant (plik:linia, zamiana) i zdecyduj:
   - brakuje asercji → dopisz test, który by go zabił (najczęstsze);
   - mutant **równoważny** (zmiana nie zmienia zachowania) → wyklucz z uzasadnieniem (§5.4);
   - kod martwy lub zbędny → usuń kod, nie dopisuj testu.
4. Dla funkcji z regułą ogólną dopisz właściwość (§6), uruchom ponownie.
5. Ustaw bramkę: próg `break` (Stryker) / kod wyjścia 2 (cargo-mutants) w CI, tryb przyrostowy
   dla PR.

## 5. Przepisy: testy mutacyjne (sprawdzone 01.10.2026)

### 5.1 cargo-mutants — słaby test, odczyt przeżyłych, naprawa

Funkcja `rabat(kwota_gr: u64, staly: bool) -> u64`: 5% od 100 000 gr, stały klient +2 pp.
Testy: `assert!(rabat(200_000, false) > 0)` i `assert_eq!(rabat(1_000, false), 0)`.

```bash
cargo mutants --list                      # 11 mutantów: rabat→0/1, >=→<, +=→-=/*=, /→%/*, *→+//
nice -n 19 cargo mutants --no-times -j 4 -o wyniki
# MISSED src/lib.rs:5:21: replace += with -= in rabat
# MISSED src/lib.rs:5:21: replace += with *= in rabat
# MISSED src/lib.rs:6:21: replace / with * in rabat
# 11 mutants tested: 3 missed, 8 caught          (1,1 s)
```

Diagnoza z listy: linia 5 (`staly`) nie ma żadnego testu z `true`; mutant `/ → *` przeżył, bo
asercja `> 0` nie sprawdza wartości. Po dopisaniu trzech testów z dokładnymi wartościami
(`rabat(200_000,false)==10_000`, próg `100_000→5_000` i `99_999→0`, `rabat(1_000,true)==20`):
`11 mutants tested: 11 caught`. Z samym testem `> 0` (bez pozostałych): `6 missed, 5 caught`.

Wyniki w `wyniki/mutants.out/`: `missed.txt`, `caught.txt`, `timeout.txt`, `unviable.txt`
(mutant się nie kompiluje — to nie jest problem testów), `outcomes.json`, `diff/` (łatki),
`log/` (wyjście testów dla każdego mutanta).

**Kody wyjścia** (sprawdzone): 0 — wszystko zabite; **2 — są przeżyłe mutanty**. Dokumentacja
podaje też 3 (przekroczenia czasu) i 4 (testy nie przechodzą bez mutacji). W CI wystarczy
sprawdzić kod różny od 0.

### 5.2 cargo-mutants — tylko zmiany i konfiguracja

```bash
git diff main > zmiana.diff
cargo mutants --in-diff zmiana.diff -j 4     # sprawdzone: 7 z 11 mutantów (tylko zmienione funkcje)
cargo mutants -f src/rabaty.rs               # jeden plik
cargo mutants --check                        # tylko kompilacja mutantów, bez testów (szybki przegląd)
cargo mutants --shard 1/4                    # podział na 4 maszyny/zadania CI
```

Stałe wykluczenia w `.cargo/mutants.toml`, np. `exclude_re = ["replace .* -> String with \"\""]`
(sprawdzone: wpis `exclude_re` zmniejszył `--list` z 11 do 10). Wykluczaj z uzasadnieniem
w komentarzu — każde wykluczenie to miejsce, którego nikt nie pilnuje.

### 5.3 Stryker + vitest — projekt, progi, raport

```bash
cd projekt                       # package.json: "scripts": {"test": "vitest run"}
cat > stryker.config.json <<'EOF'
{"testRunner":"vitest","reporters":["clear-text","json","html"],"concurrency":4,
 "thresholds":{"high":90,"low":70,"break":60},"mutate":["src/**/*.js"],"tempDirName":".stryker-tmp"}
EOF
nice -n 19 timeout 600 stryker run
```

Ten sam `rabat` w JS + `formatujZl(gr)` → `"1 234,56 zł"`, testy: `rabat(200000) > 0` i
`formatujZl(123456)` „zawiera 'zł'”:

```
All files |  26.09 |   27.27 | killed 6 | survived 16 | no cov 1
ERROR Final mutation score 26.09 under breaking threshold 60, setting exit code to 1
```

Przeżyły m.in. zmiany wyrażenia regularnego separatora tysięcy, `' '` → `""` i `padStart(2,'0')`
→ `padStart(2,"")` — test „zawiera zł” nie sprawdza formatu. Po zamianie na dokładne asercje
(`'1 234,56 zł'`, `'0,05 zł'`, `'1 234 567,89 zł'`, `'1 000,00 zł'`, progi rabatu, zaokrąglenie
`rabat(100050)=5002`): **96,67%**, 1 przeżyły (§5.4), czas 2–3 s.

Kategorie wyniku: *Killed*, *Survived*, *NoCoverage* (żaden test nie wykonuje tej linii — dopisz
test, zanim zaczniesz analizować mutację), *Timeout* (mutant zapętlił kod — liczy się jako
wykryty), *CompileError/RuntimeError* (mutant niepoprawny — pomijany). Raport HTML
`reports/mutation/mutation.html` pokazuje kod z zaznaczonymi mutantami — dobry do przekazania
zespołowi; `mutation.json` — do automatycznej analizy (`jq`).

**Bramka**: `thresholds.break` ustawia kod wyjścia 1 (sprawdzone: przy `break: 99` i wyniku 96,67
→ kod 1; przy `break: 60` → 0). `high`/`low` zmieniają tylko kolor w raporcie.

### 5.4 Mutant równoważny — rozpoznanie i wyłączenie

Ostatni przeżyły: `s.replace(/ zł$/, '')` → `s.replace(/ zł/, '')`. Napis „ zł” występuje tylko
na końcu, więc obie wersje zachowują się identycznie — żaden test go nie zabije. Wyłączenie
w kodzie z uzasadnieniem:

```js
// Stryker disable next-line Regex: kotwica $ równoważna – " zł" występuje tylko na końcu
const m = s.replace(/ zł$/, '').replace(/ /g, '').split(',');
```

Wynik po wyłączeniu: 100% (29 zabitych). Test na równoważność: czy umiesz wskazać **wejście**,
dla którego oryginał i mutant dają inny wynik? Jeśli tak — to brakujący test, nie mutant
równoważny. Typowe równoważne: kotwice w wyrażeniach przy jednoznacznym wejściu, `<` ↔ `<=`
przy porównaniu, które nigdy nie zachodzi na równości, zmiany w komunikatach logów
(te raczej wyklucz globalnie: `"ignoreStatic": true`, `mutator.excludedMutations`).

### 5.5 Stryker przyrostowo (PR, CI)

```bash
stryker run --incremental      # zapis reports/stryker-incremental.json; kolejne przebiegi testują tylko zmiany
```

Sprawdzone: plik przyrostowy powstał, powtórny przebieg bez zmian w kodzie 2,5 s. Plik
`stryker-incremental.json` trzymaj w repozytorium lub pamięci podręcznej CI.

## 6. Przepisy: testy właściwościowe

### 6.1 Rodzaje właściwości — od czego zacząć

| Wzorzec | Postać | Przykład |
|---|---|---|
| round-trip | `parsuj(formatuj(x)) == x` | kwoty, daty, JSON, CSV, kodowanie |
| niezmiennik | wynik zawsze spełnia warunek | `0 ≤ rabat ≤ 7% kwoty`, posortowana lista ma tę samą długość |
| monotoniczność / metamorficzna | zmiana wejścia → przewidywalna zmiana wyniku | większy koszyk → nie mniejsza kwota do zapłaty |
| wyrocznia | porównanie z prostą, wolną, pewną implementacją | nowa funkcja podatku vs tabela referencyjna |
| idempotentność | `f(f(x)) == f(x)` | normalizacja NIP, przycinanie spacji |
| „nie wybucha” | dowolne wejście → brak wyjątku innego niż oczekiwany | parser danych od klienta |

### 6.2 fast-check w vitest — właściwości przechodzą

```js
import fc from 'fast-check';
test('rabat 0..7%', () => fc.assert(fc.property(fc.nat(1e10), fc.boolean(),
  (k, s) => { const r = rabat(k, s); return r >= 0 && r <= k * 0.07; })));
test('round-trip nieujemne', () => fc.assert(fc.property(fc.integer({ min: 0, max: 1e12 }),
  gr => parsujZl(formatujZl(gr)) === gr)));
```

Pliki testów w `test/*.test.js`, uruchomienie `npx vitest run` (sprawdzone: 5 testów, 152 ms).

### 6.3 Właściwość znajduje błąd biznesowy — ale tylko z dobrym generatorem

Reguła z wymagań: „kwota do zapłaty po rabacie nie maleje, gdy koszyk rośnie”.

```js
const doZaplaty = k => k - rabat(k, false);
// generator szeroki: fc.nat(1e7) i dodatek fc.nat(1e4) → PRZESZŁO 100 przypadków (błąd przeoczony)
fc.assert(fc.property(fc.integer({ min: 90000, max: 110000 }), fc.nat(10000),
  (k, d) => doZaplaty(k + d) >= doZaplaty(k)), { seed: 7 });
// Property failed after 29 tests — Counterexample: [99523,477] — Shrunk 5 time(s)
```

Kontrprzykład: koszyk 995,23 zł kosztuje 995,23 zł, a koszyk 1000,00 zł — 950,00 zł. Klient
płaci mniej, kupując więcej — błąd reguły progowej, którego żaden test przykładowy nie pokazał.
**Wniosek**: losowanie z szerokiego zakresu prawie nigdy nie trafi w wąskie okno przy progu.
Generator skupiaj wokół stałych z kodu (progi, limity, granice typów) albo łącz:
`fc.oneof(fc.integer({min:90000,max:110000}), fc.nat(1e10))`.

### 6.4 Shrinking i powtarzalność

```js
fc.assert(fc.property(fc.integer({ min: -1e9, max: 1e9 }), gr => parsujZl(formatujZl(gr)) === gr), { seed: 7 });
// Property failed after 5 tests — Counterexample: [-117187501] — Shrunk 26 time(s)
fc.assert(fc.property(fc.integer({ min: -1000, max: -1 }), …), { seed: 7 });
// Counterexample: [-1] — Shrunk 1 time(s)
```

Shrinking daje wynik **lokalnie** minimalny, nie zawsze najmniejszy (część mniejszych wartości,
np. wielokrotności 100, przechodzi). Gdy kontrprzykład jest nieczytelny — zawęź generator.
Komunikat zawiera `{ seed, path }`; dodanie ich do `fc.assert(…, { seed, path })` odtwarza
dokładnie ten przypadek. Znaleziony kontrprzykład zapisz jako zwykły test przykładowy
(regresja), a w opcjach właściwości jako `examples: [[-1]]`.

### 6.5 Hypothesis (Python, pytest)

```python
from hypothesis import given, example, settings, strategies as st

@given(st.integers(min_value=-10**12, max_value=10**12))
@example(0)
def test_round_trip(gr):
    assert parsuj(formatuj(gr)) == gr

@settings(max_examples=2000)
@given(st.lists(st.floats(min_value=0, max_value=1e6), min_size=1))
def test_srednia_miedzy_min_a_max(k):
    assert min(k) <= sum(k) / len(k) <= max(k)
```

```bash
P=/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python
nice $P -m pytest -q -p no:cacheprovider test_kwoty.py --hypothesis-show-statistics
```

Sprawdzone: formatter z `divmod(gr, 100)` → `Failing test case: gr=-1`, `parsuj('-1,99 zł') = -199`
(dla ujemnych `divmod(-1, 100) == (-1, 99)`). Druga właściwość przy 2000 przykładach:
`k=[699050.670068213, 699050.670068213, 699050.670068213]` → średnia `699050.6700682131 > max` —
błąd zaokrąglenia zmiennoprzecinkowego. Wniosek: kwoty licz w groszach (int) albo `Decimal`;
w asercjach na floatach używaj tolerancji (`math.isclose`). Przy domyślnych 100 przykładach
ten błąd nie wyszedł — liczba przykładów ma znaczenie dla rzadkich zdarzeń.

Hypothesis zapamiętuje kontrprzykład w bazie (§2) i przy następnym uruchomieniu sprawdza go
najpierw. W CI ustaw `derandomize=True` w profilu `settings.register_profile("ci", …)` albo
`--hypothesis-seed=N`, żeby wynik nie zależał od losu.

## 7. Wydajność i koszt

| Pomiar (01.10.2026) | Czas |
|---|---|
| cargo-mutants, 11 mutantów, mały crate, `-j 4` | 1,1 s |
| Stryker + vitest, 30 mutantów, `concurrency 4` | 2–3 s |
| fast-check, 100 przypadków | milisekundy |
| Hypothesis, 2 właściwości × 100–2000 przykładów | 0,1–0,7 s |

Koszt mutacji ≈ liczba mutantów × czas testów, które obejmują dany mutant (Stryker uruchamia
tylko testy pokrywające linię: „Ran 0.96 tests per mutant on average”). Dla projektu z testami
trwającymi minutę i 2000 mutantów — godziny: ogranicz zakres, użyj `--in-diff`/`--incremental`,
podziel `--shard`. Testy wolne przez I/O (baza, sieć) najpierw odizoluj.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cargo-mutants --version` → `Usage: cargo <COMMAND>` | wtyczka wołana bezpośrednio | `cargo mutants --version` |
| cargo-mutants: `FAILED Unmutated baseline` | testy nie przechodzą bez mutacji | napraw testy, potem mutacje |
| dużo `unviable` | mutant nie kompiluje się | normalne w Rust, ignoruj |
| Stryker testuje inne wersje bibliotek niż projekt | projekt ma własne `node_modules`, a runner pochodzi z instalacji globalnej | w projekcie z zależnościami zainstaluj `@stryker-mutator/core` i runner lokalnie (`npm i -D`) |
| Stryker: wynik ok, ale kod wyjścia 1 | wynik poniżej `thresholds.break` | podnieś wynik albo świadomie obniż próg |
| wiele *NoCoverage* | brak testów dla pliku | dopisz testy przed analizą mutantów |
| *Timeout* przy mutantach pętli | mutant robi pętlę nieskończoną | normalne; liczone jako wykryte |
| właściwość zawsze przechodzi, a błąd jest | generator nie trafia w okno błędu | generator skupiony przy progach (§6.3) |
| kontrprzykład ogromny, nieczytelny | shrinking zatrzymany lokalnie | zawęź zakres generatora (§6.4) |
| Hypothesis przechodzi raz, raz nie | losowość, rzadki przypadek | więcej `max_examples`, zapis kontrprzykładu jako `@example` |
| `/usr/bin/hypothesis` nie działa | to ghostwriter, wymaga `black` | testy przez `python -m pytest` |
| test właściwości to kopia implementacji | właściwość odtwarza kod | wyprowadzaj właściwość z wymagań (§6.1) |

## 9. Weryfikacja przed oddaniem

- [ ] Każdy przeżyły mutant w kodzie biznesowym: dopisany test **albo** uzasadnione wykluczenie.
- [ ] Wynik mutacyjny i liczba przeżyłych podane per plik (raport HTML/JSON dołączony).
- [ ] Bramka CI: kod wyjścia cargo-mutants ≠ 0 lub `thresholds.break` w Strykerze.
- [ ] Właściwości mają generatory obejmujące granice z kodu; kontrprzykłady zapisane jako testy regresji.
- [ ] Ziarno/derandomizacja w CI; czas przebiegu zmieszczony w budżecie.
- [ ] Pliki tymczasowe (`.stryker-tmp`, `mutants.out`, `reports/`) poza repozytorium (`.gitignore`).

## 10. Łączenie z innymi programami

- `narzedzia` (pytest, coverage) i `pokrycie-testami-c-cpp` — najpierw pokrycie, potem mutacje.
- `gotestsum` — Go nie ma tu narzędzia mutacyjnego; dla Go stosuj właściwości (`testing/quick`) i pokrycie.
- `testy-fuzzingowe` — fuzzing to właściwość „nie wybucha” w skali milionów wejść; zaczynaj od
  właściwości, fuzzer dołóż dla parserów danych z zewnątrz.
- `jq` — analiza `mutation.json` / `outcomes.json` (np. lista przeżyłych per plik).
- `hyperfine` — pomiar czasu zestawu testów przed planowaniem przebiegu mutacyjnego.

Katalog generatorów, operatorów mutacji i opcji: `references/generatory-i-operatory-mutacji.md`.

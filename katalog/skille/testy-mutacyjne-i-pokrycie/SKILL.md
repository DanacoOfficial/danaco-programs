---
name: testy-mutacyjne-i-pokrycie
description: "Pakiet kompetencji: mierzenie, czy testy NAPRAWDĘ łapią błędy – testy mutacyjne StrykerJS (JS/TS z vitest), mutmut (Python), go-mutesting (Go), infection (PHP), pitest (Java), cargo-mutants (Rust) oraz pokrycie gałęzi (vitest/coverage.py/kcov dla skryptów powłoki). Uczy czytać przetrwałe mutanty jako brakujące wymagania i pisać testy, które je zabijają, rozpoznawać mutanty równoważne (sygnał zbędnego kodu), ustawiać progi i tryb PR (tylko zmienione pliki), raportować wynik z kierunkiem skali. Zawiera skrypty: mutacje JS w izolowanej kopii (obejście fałszywego 0 % Strykera z vitest 5), mutacje Pythona z diffami, scalone pokrycie skryptu bash z listą niepokrytych linii. Użyj przed oddaniem projektu klientowi, przy ocenie jakości cudzych testów, gdy pokrycie jest wysokie, a błędy przechodzą, przy ustalaniu bramki jakości testów w CI. Nie mylić z fuzzingiem (testy-fuzzingowe zmienia dane, nie kod)."
---

# Testy mutacyjne i pokrycie – czy testy łapią błędy

Narzędzie mutacyjne wprowadza do kodu drobne błędy (mutanty: `<` → `<=`, `*` → `/`, usunięcie
instrukcji, pusty komunikat) i uruchamia testy na każdym. Mutant **zabity** = test się zaczerwienił;
**przetrwały** = testy przechodzą mimo błędu – czyli w zestawie brakuje asercji. Pokrycie mówi, co
testy *wykonały*; wynik mutacyjny – co *sprawdziły*.

## 1. Kiedy i po co

| Sytuacja | Co uruchomić |
|---|---|
| Ocena jakości testów modułu przed oddaniem klientowi | mutacje na modułach z regułami biznesowymi (§4A–C) |
| „Mamy 95 % pokrycia, a błędy przechodzą” | mutacje – pokażą asercje, których brakuje |
| Bramka PR: nowe testy faktycznie testują nowy kod | tryb „tylko zmienione” (Stryker, infection `--git-diff-lines`, cargo-mutants `--in-diff`) |
| Szybki przegląd, czego testy w ogóle nie dotykają | pokrycie gałęzi (sekundy) – przed mutacjami |
| Skrypty powłoki, CLI z trybami | `kcov` (`scripts/pokrycie-bash.sh`) |
| Program padający na dziwnych danych | `testy-fuzzingowe`, nie mutacje |
| Projekt bez testów | najpierw testy (`vitest`, pytest), mutacje nic nie dadzą |

| Język | Mutacje | Pokrycie |
|---|---|---|
| JS/TS | `stryker` 10.0.0 (runner vitest) – `scripts/mutacje-js.sh` | `vitest --coverage` (skill `vitest`) |
| Python | `mutmut` 3.8.0 – `scripts/mutacje-py.sh` | `pytest --cov --cov-branch` |
| Go | `go-mutesting` | `go test -coverprofile` |
| PHP | `infection` 0.35.5 | PCOV/phpunit |
| Java/Kotlin | `pitest` 1.30.0 | JaCoCo |
| Rust | `cargo mutants` 27.1.0 | `cargo llvm-cov` |
| bash, binarki z `-g` | – | `kcov` 43 |

## 2. Model mentalny specjalisty

1. **Przetrwały mutant = brakujące wymaganie.** `rabatProc > 100` → `>= 100` przeżył? Brakuje testu
   „rabat 100 % jest dozwolony”. Test piszesz dla reguły, nie dla mutanta.
2. **Pokrycie to warunek konieczny, nie wystarczający.** Przykłady pakietu: 100 % gałęzi → 96 %
   mutacji (3 granice bez testu); 86 % gałęzi → 70 % mutacji (połowa formatowania bez asercji).
3. **Dwie liczby, kierunek skali.** Wynik całkowity (kara za brak pokrycia) i wynik na kodzie
   pokrytym (jakość asercji). go-mutesting liczy odwrotnie (niżej = lepiej).
4. **Mutant równoważny to informacja o kodzie.** Nie da się go zabić, bo zmiana nie zmienia
   zachowania – zwykle warunek jest zbędny; uprość kod, nie dopisuj sztucznego testu.
5. **Koszt ∝ mutanty × czas testów.** Mutuj reguły biznesowe, nie kod klejący; tryb PR codziennie,
   pełny przebieg rzadziej. Szybkie testy jednostkowe są warunkiem sensownych mutacji.
6. **Fałszywy wynik jest gorszy niż brak wyniku.** 0 zabitych przy wielu przetrwałych = zła
   konfiguracja (runner nie uruchamia testów), nie złe testy.

## 3. Środowisko Nexusa (sprawdzone 01.10.2026)

- **StrykerJS + vitest 5 = fałszywe 0 %** (`Ran 0.00 tests per mutant`, wszystkie Survived). Runner
  `@stryker-mutator/vitest-runner` 10.0.0 działa z vitest **4.1.10**. `scripts/mutacje-js.sh` robi
  kopię projektu w `$TMPDIR`, instaluje tam vitest 4.1.10 + Stryker (npm, ok. 6 s) i oddaje raporty –
  projekt klienta nietknięty. Nakładka `stryker` od 01.10.2026 ostrzega przy vitest ≠ 4.x.
  Stryker z pnpm: `Cannot find TestRunner plugin "vitest"` – instaluj npm-em.
- `mutmut` 3.8.0 w środowisku `python-jakosc` (z pytest 9.1.1, pytest-cov, hypothesis); bez sekcji
  `[tool.mutmut]` nawet `mutmut --version` kończy się tracebackiem `Could not figure out where the code to mutate is`.
- `infection` potrzebuje `phpunit.xml` i `infection.json5` (inaczej błąd albo interaktywny kreator → `Aborted.`).
- `pitest` bez JUnit – `junit-platform-console-standalone` z Maven Central w `PITEST_CP`.
- `kcov` 43: scalony raport dolicza pliki raportów – czytaj wpis swojego pliku (skrypt robi to sam).
- Współdzielony serwer: `concurrency`/`-j` ≤ 4, `nice`; moduły z przykładów to 2–6 s, projekt
  10 tys. linii to dziesiątki minut – wtedy `nice -n 19 ionice -c3 timeout …` i tryb przyrostowy.

## 4. Przepisy

### A. JS/TS – ocena testów modułu (Stryker)
1. Najpierw pokrycie gałęzi (`skill vitest`, `bramka-vitest.sh`) – dopisz testy dla `Uncovered Line #s`.
2. `scripts/mutacje-js.sh KATALOG [--mutate 'src/modul/**/*.ts;!src/**/*.test.ts'] [--prog 80]`.
3. Jeśli `zabite=0` – STOP, to konfiguracja (vitest 5, brak testów w `include`, pnpm).
4. Przetrwałe/NoCoverage czytaj z tabeli `references/analiza-mutantow.md` §2: granica → test wartości
   granicznej; warunek → test obu stron; arytmetyka/format → asercja dokładnej wartości; literał → treść komunikatu.
5. Dopisz testy reguł, uruchom ponownie, aż wynik ≥ próg; pozostałe przetrwałe sklasyfikuj
   (równoważny / świadomie pominięty) z uzasadnieniem.
6. Wzorzec: `examples/01-stryker-faktura` (79,27 % → 96,34 % → 100 %).

### B. Python (mutmut)
1. `pytest --cov=src/pakiet --cov-branch --cov-report=term-missing` – luki pokrycia.
2. `scripts/mutacje-py.sh KATALOG [--szablon src/pakiet/] [--prog 80]` – wynik + diff każdego przetrwałego.
3. Jak w A.4–5; równoważne → uprość kod albo `# pragma: no mutate` z komentarzem.
4. Wzorzec: `examples/02-mutmut-nip` (70 % → 98 % → refaktor → 100 %).

### C. Go / PHP / Java / Rust
Polecenia, pułapki i odczyt wyników: `references/inne-jezyki-i-pokrycie.md`; gotowe projekty
z tą samą luką w 4 językach: `examples/04-go-php-java-rust`. Zawsze: infection z `--with-uncovered`,
pitest z dokładnym `--targetClasses`, go-mutesting z przeliczeniem `1 − score`.

### D. Skrypt powłoki / CLI z trybami (kcov)
`scripts/pokrycie-bash.sh ./skrypt.sh -- tryb1 args -- tryb2 args -- zly-tryb` → pokrycie scalone
z listą niepokrytych linii, kod 1 poniżej `PROG` (domyślnie 80). Niepokryta linia osiągalna tylko
z wnętrza funkcji = martwy kod albo brakujący parametr. Wzorzec: `examples/03-kcov-skrypt`.

### E. Bramka CI i tryb PR
- JS: `mutacje-js.sh KATALOG --tylko-zmienione origin/main --prog 80` (mutuje pliki zmienione w PR).
- PHP: `infection --git-diff-lines --git-diff-base=origin/main --min-covered-msi=85`.
- Rust: `cargo mutants --in-diff zmiany.diff`. Java: `--mutationThreshold 80`.
- Python: mutmut ma `use_git_change_detection` w configu; inaczej pełny przebieg (szybki na modułach).
Progi: `references/analiza-mutantow.md` §5 (finanse 85–90 %, domena 70–80 %, UI nie mutować).

### F. Raport dla klienta / przełożonego
Na moduł: pokrycie gałęzi, wynik mutacyjny (całość i pokryte), liczba przetrwałych, lista
przetrwałych w regułach biznesowych z proponowanym testem, mutanty równoważne z uzasadnieniem,
narzędzie i wersja, czas. Nigdy sama liczba bez kierunku skali.

## 5. Kryteria jakości efektu

- Wynik mutacyjny modułów z regułami biznesowymi ≥ próg uzgodniony (domyślnie 80 %, finanse 90 %).
- Każdy pozostały przetrwały mutant sklasyfikowany: równoważny (uzasadnienie) / świadomie pominięty.
- Nowe testy sprawdzają reguły (nazwy = wymagania), nie konkretne mutanty; mają sens bez narzędzia.
- Brak fałszywych wyników: liczba zabitych > 0, testy pokrywające na mutanta > 0 (Stryker).
- Raport z dwiema liczbami i kierunkiem skali; artefakty HTML/JSON zachowane.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] Zestaw testów zielony przed mutacjami (inaczej narzędzia przerywają albo kłamią).
- [ ] Pokrycie gałęzi sprawdzone i luki opisane.
- [ ] Mutacje uruchomione na TYM serwerze, wynik wklejony z bieżącego przebiegu (narzędzie, wersja, czas).
- [ ] JS: vitest 4.1.10 w przebiegu Strykera (skrypt), `zabite > 0`.
- [ ] infection z `--with-uncovered`; pitest bez mutowania klas testowych; go-mutesting przeliczony.
- [ ] Przetrwałe w regułach biznesowych mają test albo uzasadnienie.
- [ ] Katalogi robocze (`mutants/`, `.stryker-tmp`, `mutants.out/`, `pit-report/`, kopie w `$TMPDIR`) usunięte przez `rm -r`.

## 7. Łańcuchy z innymi programami katalogu

- **vitest** (testy + pokrycie) → **Stryker** (ten pakiet) → poprawione testy → bramka CI.
- **pytest/hypothesis** (`python-jakosc`) → **mutmut** → testy własności zabijające grupy mutantów.
- **testy-mutacyjne-i-wlasciwosciowe** – sąsiedni skill (testy własności w wielu językach).
- **testy-fuzzingowe** – po mutacjach: czy program przeżyje dane, których nikt nie przewidział.
- **pokrycie-testami-c-cpp** – pokrycie C/C++ (gcov/llvm-cov); **cargo-narzedzia-jakosci** – Rust.
- **bats** + **kcov** – testy skryptów powłoki i ich pokrycie.
- Haki i CI: `lefthook`/`pre-commit` (tryb PR), `gh` (komentarz z wynikiem do PR).

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Jak czytać statusy, przetrwałe mutanty → testy, równoważne, priorytety, progi | `references/analiza-mutantow.md` |
| StrykerJS: zgodność z vitest, config, tryby, wyłączenia, czas | `references/stryker-js.md` |
| mutmut: konfiguracja, polecenia, pragma, pokrycie Pythona, hypothesis | `references/mutmut-python.md` |
| Go, PHP, Java, Rust, kcov – polecenia i pułapki | `references/inne-jezyki-i-pokrycie.md` |
| Mutacje JS/TS (izolowana kopia, raport, próg, tryb PR) | `scripts/mutacje-js.sh KATALOG [--mutate 'w1;w2'] [--prog 70] [--watki 4] [--tylko-zmienione REF]` |
| Mutacje Pythona z diffami | `scripts/mutacje-py.sh KATALOG [--prog 80] [--diffy 15] [--szablon src/pakiet/]` |
| Pokrycie skryptu z wielu wywołań | `scripts/pokrycie-bash.sh ./skrypt.sh -- args1 -- args2` (`PROG=80`, `WYNIK=wyniki/kcov`) |
| Wzorzec JS: 100 % pokrycia, a mutanty żyją | `examples/01-stryker-faktura/` |
| Wzorzec Python: słabe asercje, mutant równoważny, refaktor | `examples/02-mutmut-nip/` |
| Wzorzec bash: scalone przebiegi, martwa gałąź | `examples/03-kcov-skrypt/` |
| Ta sama luka w Go/PHP/Java/Rust | `examples/04-go-php-java-rust/` |

Licencje: StrykerJS Apache 2.0, mutmut BSD-3, go-mutesting MIT, infection BSD-3, pitest Apache 2.0
(płatne „Arcmutate” niepotrzebne), cargo-mutants MIT, kcov GPL-2.0 (narzędzie zewnętrzne – nie
narzuca licencji projektowi).

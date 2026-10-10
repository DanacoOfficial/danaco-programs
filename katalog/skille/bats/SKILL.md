---
name: bats
description: "Testuje skrypty Bash i nakładki poleceń (bats-core 1.13.0, Bash Automated Testing System): pliki .bats z blokami @test, polecenie run z $status, $output, $lines i osobnym $stderr, oczekiwany kod wyjścia (run -N), setup i teardown na test, plik i zestaw, katalog tymczasowy każdego testu, zaślepki poleceń przez PATH, filtry nazw, tagów i porażek, równoległość -j, wynik TAP, TAP13, JUnit. Używaj zawsze, gdy trzeba sprawdzić automatycznie skrypt wdrożeniowy, porządkowy albo nakładkę z /danaco-nexus/danaco-programs/bin, kody wyjścia i komunikaty błędów, regresję po zmianie skryptu powłoki — także gdy użytkownik nie wymienia bats."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie bats; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1005
  program: bats
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "1.13.0"
---

# bats — testy skryptów Bash

bats uruchamia pliki `.bats`: zwykłe skrypty Bash z blokami `@test "opis" { … }`. Każdy test działa
w osobnym podprocesie i przechodzi, gdy wszystkie jego polecenia kończą się kodem 0. `run` uruchamia
sprawdzany program i zapamiętuje kod i wyjście, więc da się testować także programy, które mają
kończyć się błędem. shellcheck znajduje klasę błędu bez uruchamiania, bats potwierdza zachowanie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `bats` → `kod/narzedzia/node-jakosc/node_modules/.bin/bats` (pakiet npm `bats` = bats-core) |
| wersja | 1.13.0 |
| biblioteki | `bats-support`, `bats-assert`, `bats-file` **nie są zainstalowane** — własne asercje w pliku `.bash` (wzór w `scripts/projekt-probny.sh`) albo biblioteki w repozytorium projektu |
| równoległość | `-j N` używa GNU parallel (`/danaco-nexus/danaco-programs/bin/parallel`) |
| pliki tymczasowe | `$TMPDIR/bats-run-XXXXXX`, usuwany po przebiegu |
| kody wyjścia | 0 wszystkie zaliczone (pominięte `skip` nie psują), 1 co najmniej jeden nieudany |

## Składnia pliku `.bats`

```bash
#!/usr/bin/env bats
bats_require_minimum_version 1.5.0          # wymagane dla run -N i --separate-stderr
setup_file() { export PATH="$BATS_TEST_DIRNAME/../bin:$PATH"; }   # raz na plik
setup()      { load pomocnicze; }                                   # przed każdym testem (pomocnicze.bash)

# bats test_tags=stawki
@test "stawka 8%" {
  run brutto.sh 10000 8
  [ "$status" -eq 0 ]
  [ "$output" = "10800" ]
}
```

| Element | Znaczenie |
|---|---|
| `run -3 polecenie` / `run ! polecenie` | oczekiwany kod 3 / dowolny kod różny od 0 |
| `run --separate-stderr` | `$stderr` osobno od `$output` |
| `${lines[@]}` | wyjście w wierszach |
| `skip "powód"` | pominięcie (`# skip powód` w wyniku) |
| `load plik` | wczytuje `plik.bash` z katalogu testu (bez rozszerzenia) |
| `$BATS_TEST_DIRNAME` | katalog pliku testu — buduj od niego ścieżki |
| `$BATS_TEST_TMPDIR`, `$BATS_FILE_TMPDIR` | katalogi tymczasowe testu i pliku — nigdy stałe ścieżki w `/tmp` |
| `echo "# …" >&3` | komunikat widoczny w raporcie |

## Opcje (z `bats --help`)

| Opcja | Znaczenie |
|---|---|
| `bats PLIK` / `bats KATALOG` | plik albo wszystkie `*.bats`; `-r` także podkatalogi |
| `-f, --filter REGEX`, `--negative-filter REGEX` | testy o pasującej / niepasującej nazwie |
| `--filter-tags LISTA` | tagi (`A,B` = oba; `!C` = bez C) |
| `--filter-status failed` | tylko testy nieudane w poprzednim przebiegu (wymaga katalogu `test/.bats/run-logs/`) |
| `-F, --formatter` | `pretty`, `tap`, `tap13`, `junit` |
| `--report-formatter junit -o KATALOG` | dodatkowy raport `report.xml` obok zwykłego wyniku |
| `-c, --count` | liczba testów bez uruchamiania |
| `-j, --jobs N` | równolegle; `--no-parallelize-within-files` |
| `--print-output-on-failure`, `-x, --trace`, `-T, --timing`, `--abort` | diagnoza (`references/techniki-zaawansowane.md`) |

## Przepisy

`scripts/projekt-probny.sh KATALOG` zakłada skrypt `bin/brutto.sh` (kwota brutto w groszach) z celowym
błędem zer wiodących, skrypt `bin/kurs.sh` (kurs z API NBP przez curl) i testy w `test/`.

### Uruchomienie zestawu

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
bats test/ > wynik.txt || echo "kod=$?"
cat wynik.txt
# oczekiwane: 1..7
# oczekiwane: ok 3 brak argumentu daje kod 2 i komunikat na stderr
# oczekiwane: not ok 5 zero wiodace: 010 groszy to 12 brutto
# oczekiwane: # oczekiwano: 12
# oczekiwane: ok 6 pominiety # skip czeka na stawkę 5%
# oczekiwane: kod=1
```

Własna asercja `oczekuj_rownosci` z `test/pomocnicze.bash` wypisuje wartość oczekiwaną i otrzymaną —
czytelniej niż samo `[ … ]`.

### Test łapie błąd zer wiodących i poprawka

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
./bin/brutto.sh 010
sed -i 's/echo \$(( netto + netto \* stawka \/ 100 ))/echo $(( 10#$netto + 10#$netto * 10#$stawka \/ 100 ))/' bin/brutto.sh
bats test/brutto.bats > wynik.txt; echo "kod=$?"
grep -c '^ok' wynik.txt
# oczekiwane: 9
# oczekiwane: kod=0
# oczekiwane: 6
```

Bash czyta `010` jako liczbę ósemkową (8 → 9 brutto). `10#` wymusza podstawę 10. Kwoty z CSV, NIP-y
i kody pocztowe z zerami wiodącymi to realne dane — każdy taki przypadek trzymaj jako test regresji.

### Wybór testów

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
bats -c test/
bats --filter-tags stawki test/
bats -f '23%' test/
# oczekiwane: 7
# oczekiwane: ok 1 stawka 8%
# oczekiwane: ok 1 23% od 10000 groszy
```

### Ponowne uruchomienie tylko nieudanych

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
mkdir -p test/.bats/run-logs
bats test/ > /dev/null || true
bats --filter-status failed test/ > wynik.txt || echo "kod=$?"
head -2 wynik.txt
# oczekiwane: 1..1
# oczekiwane: not ok 1 zero wiodace: 010 groszy to 12 brutto
# oczekiwane: kod=1
```

Katalog `test/.bats/` dodaj do `.gitignore`.

### Zaślepka polecenia zewnętrznego

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
bats test/kurs.bats
# oczekiwane: ok 1 kurs EUR z zaslepionego API
```

`test/kurs.bats` podstawia w `PATH` testu własny `curl` z odpowiedzią API i dziennikiem wywołań —
test działa bez sieci i sprawdza, o jaki adres pytał skrypt.

### Raporty JUnit i TAP13 dla CI

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
bats -F junit test/ > junit.xml || true
grep -o 'tests="6" failures="1" errors="0" skipped="1"' junit.xml
mkdir -p raport && bats --report-formatter junit -o raport test/ > /dev/null || true
ls raport
bats -F tap13 -f stawka test/
# oczekiwane: tests="6" failures="1" errors="0" skipped="1"
# oczekiwane: report.xml
# oczekiwane: TAP version 13
```

### Testy równoległe

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
bats -j 4 test/ > wynik.txt || true
grep -c '^ok' wynik.txt
# oczekiwane: 6
```

Testy równoległe muszą być niezależne: każdy we własnym `$BATS_TEST_TMPDIR`, bez wspólnych plików i portów.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| test przechodzi mimo złego wyniku | sam `run` nie zawodzi | zawsze sprawdzaj `$status` i `$output` |
| `run cmd \| grep …` zawsze zawodzi | potok dostaje wyjście `run` | `run bash -c '…'` albo `bats_pipe` |
| `$output` zawiera komunikaty błędów | stdout i stderr razem | `run --separate-stderr` z `bats_require_minimum_version 1.5.0` |
| `echo` w teście niewidoczne | wyjście testu jest przechwytywane | `echo "# …" >&3` |
| `Error: --filter-status needs '…/.bats/run-logs/'` | brak katalogu dzienników | `mkdir -p test/.bats/run-logs` |
| brak `assert_output` | biblioteki bats-assert nie ma na serwerze | własne funkcje w `*.bash` |
| testy psują się przy `-j` | wspólny stan | `$BATS_TEST_TMPDIR`, brak wspólnych zasobów |
| testy wołają sieć | brak zaślepek | zaślepka przez `PATH` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy zaczynasz testy dla nowego skryptu (wzór testów, asercji i zaślepki) albo chcesz sprawdzić działanie programu |
| [references/techniki-zaawansowane.md](references/techniki-zaawansowane.md) | gdy potrzebujesz potoków w `run`, `setup_suite`, testów nakładek serwera, diagnozy przebiegu albo listy trudnych danych testowych |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bats` · danaco-id-1005 · plik `SKILL.md`

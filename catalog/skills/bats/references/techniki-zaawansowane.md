---
skill: bats
danaco-id: danaco-id-1005
program: bats
plik: references/techniki-zaawansowane.md
temat: "Potoki w run, setup_suite, zaślepki poleceń, testy nakładek serwera, diagnoza przebiegu, trudne dane"
---

# bats — techniki zaawansowane

Kiedy czytać ten plik: gdy test z potokiem zawsze zawodzi, gdy potrzebujesz przygotowania wspólnego
dla całego zestawu (usługa testowa, dane), gdy zaślepiasz sieć lub inne polecenia, testujesz nakładki
z `/danaco-nexus/danaco-programs/bin`, diagnozujesz przebieg (`--abort`, `--no-tempdir-cleanup`,
`--gather-test-outputs-in`) albo dobierasz przypadki brzegowe do skryptów (zera wiodące, spacje).

## 1. Potoki w `run`

```bash
@test "pułapka: potok za run" {
  run echo "koszyk" | grep -q "nie-ma-tego"     # grep czyta wyjście run (puste), kod = kod grep
}
@test "potok w bash -c" {
  run bash -c 'echo koszyk | grep -c kosz'
  [ "$output" = "1" ]
}
@test "bats_pipe" {
  run bats_pipe echo koszyk \| grep -c kosz      # wbudowany pomocnik; znak potoku poprzedzony \
  [ "$output" = "1" ]
}
```

`run` przechwytuje wyjście polecenia, więc potok za nim nie dostaje danych. Potok sprawdzaj przez
`bash -c '…'` albo `bats_pipe`.

## 2. Przygotowanie wspólne dla zestawu

```bash
# test/setup_suite.bash (w katalogu podanym bats)
setup_suite()    { export WSPOLNE_DANE="$BATS_SUITE_TMPDIR/dane.txt"; echo "przygotowane" > "$WSPOLNE_DANE"; }
teardown_suite() { :; }
```

`setup_suite` wykonuje się raz przed wszystkimi plikami (uruchomienie usługi testowej na 127.0.0.1,
przygotowanie bazy), `teardown_suite` — na końcu, także po porażkach. `setup_file`/`teardown_file`
działają raz na plik, `setup`/`teardown` — na test.

## 3. Zaślepki poleceń

Zaślepka to plik wykonywalny o nazwie zastępowanego polecenia w katalogu `$BATS_TEST_TMPDIR`,
dopisanym na początek `PATH` w `setup`. Zastępuje prawdziwe polecenie tylko w tym teście, a dziennik
wywołań (`echo "$*" >> …/curl.log`) pozwala sprawdzić argumenty. Wzór: `test/kurs.bats` zakładany
przez `scripts/projekt-probny.sh`. Tak zaślepiaj sieć (`curl`), usługi (`systemctl`, `ssh`) i
polecenia niszczące — test nie może zależeć od sieci ani zmieniać systemu.

## 4. Testy nakładek serwera

```bash
setup_file() { export PATH="/danaco-nexus/danaco-programs/bin:$PATH"; }
@test "python-narzedzia uruchamia własne środowisko" {
  run python-narzedzia -c 'import sys; print(sys.prefix)'
  [ "$status" -eq 0 ]
  [ "$output" = "/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia" ]
}
```

Szybka kontrola po zmianach w `bin/`: czy nakładka wskazuje właściwe środowisko (typowy błąd to
dowiązanie zamiast `exec`, które uruchamia interpreter bez pakietów) i czy `--help` kończy się kodem 0.

## 5. Diagnoza przebiegu

| Opcja | Co daje |
|---|---|
| `--print-output-on-failure` | `# Last output:` z `$output` przy porażce |
| `-x, --trace` | śledzenie poleceń testu jak `set -x` |
| `-T, --timing` | czas każdego testu |
| `--abort` | przerwanie po pierwszej porażce (długie zestawy, zepsute środowisko) |
| `--no-tempdir-cleanup` | zostawia `$TMPDIR/bats-run-XXXXXX` (plik `*.src` = to, co bats faktycznie wykonał); usuń go po diagnozie |
| `--gather-test-outputs-in KATALOG` | wyjście każdego testu do pliku `N-nazwa.log`; katalog musi być pusty |
| `echo "# …" >&3` | komunikat widoczny w raporcie (zwykłe `echo` jest przechwytywane) |

## 6. Trudne dane, które warto mieć w testach

- **Zera wiodące** — `$(( 010 ))` to 8 (liczba ósemkowa), a `08` przerywa skrypt błędem „wartość za
  duża na podstawę”. Poprawka: `$(( 10#$zmienna ))`. Dotyczy kwot z CSV, NIP-ów, kodów pocztowych,
  numerów dokumentów. Przepis „Test łapie błąd zer wiodących” w `SKILL.md` pokazuje cały cykl.
- **Spacje w nazwach plików** — `for f in $@` dzieli „Faktura 01.pdf” na dwa argumenty; poprawnie
  `for f in "$@"`. shellcheck wskazuje tę klasę błędu bez uruchamiania (SC2068), bats potwierdza
  zachowanie na realnych danych.
- **Puste argumenty, polskie znaki, brak pliku** — z `set -euo pipefail` sprawdzaj kod wyjścia
  i komunikat na stderr (`run --separate-stderr`).

## 7. Współpraca z innymi programami

- `shellcheck` — analiza statyczna skryptów i plików `.bats` (rozumie ich składnię); `shfmt` — styl.
- `lefthook`, `pre-commit` — `bats test/` w haku `pre-push`, `shellcheck` w `pre-commit`.
- `parallel` — wymagany przez `-j`.
- Gdy logika wyrośnie z Bash, przenieś testy do języka programu (`pytest`, `gotestsum`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bats` · danaco-id-1005 · plik `references/techniki-zaawansowane.md`

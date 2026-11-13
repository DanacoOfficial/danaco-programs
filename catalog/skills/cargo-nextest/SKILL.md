---
name: cargo-nextest
description: "Uruchamia testy Rusta równolegle, każdy test w osobnym procesie (cargo-nextest 0.9.146): czytelny raport PASS/FAIL z czasem, podsumowanie, wyrażenia filtrujące -E (test(), package(), kind()), testy pomijane #[ignore], ponawianie testów niestabilnych, profile w .config/nextest.toml z raportem JUnit dla CI, podział zestawu na części (--partition), lista testów bez uruchamiania. Używaj zawsze, gdy trzeba uruchomić testy projektu Rust w kontroli lub CI, wyizolować testy z panikami albo stanem globalnym, wykryć testy niestabilne, podzielić testy między maszyny, dostać raport JUnit z cargo — także gdy użytkownik mówi tylko „uruchom testy Rusta”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie cargo nextest (wtyczka cargo); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1009
  program: cargo-nextest
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.9.146"
---

# cargo-nextest — równoległy runner testów Rusta

`cargo nextest run` buduje testy jak `cargo test`, ale każdy test uruchamia w osobnym procesie,
równolegle. Panika albo stan globalny jednego testu nie psuje innych, raport pokazuje każdy test
z czasem, a porażka ma wypisane własne stdout i stderr. Testów dokumentacji (doctestów) nie
uruchamia — te zostają przy `cargo test --doc`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo nextest …` (wtyczka cargo); `bin/cargo-nextest` → `kod/narzedzia/cargo-nextest/cargo-nextest` (binarka) |
| wersja | 0.9.146 (`cargo nextest --version`); samodzielnie: `cargo-nextest nextest --version` |
| toolchain | Rust stable z `kod/rust`; `CARGO_HOME` na koncie (`/danaco-nexus/danaco-cache/accounts/<konto>/cargo`) |
| kody wyjścia | 0 wszystkie zaliczone, 100 nieudany test, 101 błąd budowy |
| wyniki | `target/nextest/<profil>/` (np. `junit.xml`) |

## Polecenia i opcje (z `cargo nextest run --help`)

| Polecenie / opcja | Znaczenie |
|---|---|
| `cargo nextest run [FILTR]` | buduje i uruchamia testy; filtr = fragment nazwy |
| `cargo nextest list` | lista testów bez uruchamiania |
| `-E 'WYRAŻENIE'` | filtr: `test(brutto)`, `package(lib1)`, `kind(lib)`, `test(/^tests::/)`, łączone `and`, `or`, `not` |
| `-j N` (`--test-threads`), `--build-jobs N` | wątki testów / równoległość budowy (na wspólnym serwerze 2–4) |
| `--no-fail-fast` | uruchom wszystko mimo porażek (domyślnie przerywa po pierwszej) |
| `--retries N` | ponów nieudany test N razy — wynik FLAKY wskazuje test niestabilny |
| `--run-ignored only\|all` | testy `#[ignore]` |
| `--profile NAZWA` | profil z `.config/nextest.toml` (JUnit, retries, fail-fast, limity czasu) |
| `--partition count:K/N`, `hash:K/N` | część K z N — podział między maszyny CI |
| `--no-capture` | wyjście testów na żywo (wymusza jeden wątek) |
| `--status-level`, `--final-status-level` | które statusy wypisywać |
| `-p PAKIET`, `--workspace` | zakres w workspace |

Profil CI z raportem JUnit (plik `.config/nextest.toml` w katalogu projektu):

```toml
[profile.ci]
fail-fast = false
retries = 1

[profile.ci.junit]
path = "junit.xml"
```

## Przepisy

`scripts/crate-probny.sh KATALOG` zakłada crate `lib1` bez zależności zewnętrznych: 3 testy (jeden
celowo nieudany), test `#[ignore]` i przykład w dokumentacji.

### Uruchomienie i raport porażki

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/crate-probny.sh" c > /dev/null && cd c
nice -n 10 cargo nextest run --build-jobs 2 -j 2 --no-fail-fast > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'PASS|FAIL|Summary|left:' wynik.txt | sort -u
# oczekiwane: PASS
# oczekiwane: lib1 tests::brutto_23
# oczekiwane: FAIL
# oczekiwane: left: 4
# oczekiwane: 3 tests run: 2 passed, 1 failed, 1 skipped
# oczekiwane: kod=100
```

„1 skipped” to test `#[ignore]`. Kod 100 oznacza nieudany test (101 — błąd kompilacji).

### Lista i wyrażenia filtrujące

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/crate-probny.sh" c > /dev/null && cd c
nice -n 10 cargo nextest list --build-jobs 2 2> /dev/null
cargo nextest run --build-jobs 2 -j 2 -E 'test(brutto)' 2>&1 | grep Summary
cargo nextest run --build-jobs 2 -j 2 -E 'not test(celowo)' 2>&1 | grep Summary
cargo nextest run --build-jobs 2 -j 2 --run-ignored only 2>&1 | grep Summary
# oczekiwane: lib1 tests::celowo_zly
# oczekiwane: 1 test run: 1 passed, 3 skipped
# oczekiwane: 2 tests run: 2 passed, 2 skipped
# oczekiwane: 1 test run: 1 passed, 3 skipped
```

### Profil CI: ponawianie i JUnit

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/crate-probny.sh" c > /dev/null && cd c
mkdir -p .config && printf '[profile.ci]\nfail-fast = false\nretries = 1\n\n[profile.ci.junit]\npath = "junit.xml"\n' > .config/nextest.toml
nice -n 10 cargo nextest run --build-jobs 2 -j 2 --profile ci > wynik.txt 2>&1 || echo "kod=$?"
grep -c 'TRY 2 FAIL' wynik.txt
grep -o 'tests="3" skipped="0" failures="1"' target/nextest/ci/junit.xml | head -1
# oczekiwane: kod=100
# oczekiwane: tests="3" skipped="0" failures="1"
```

Test, który przy ponowieniu przechodzi, jest oznaczany jako FLAKY — sygnał niestabilności do naprawy,
nie do ukrycia większą liczbą powtórzeń.

### Podział zestawu na części

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/crate-probny.sh" c > /dev/null && cd c
nice -n 10 cargo nextest run --build-jobs 2 -j 2 --partition count:1/2 2>&1 | grep Summary
cargo nextest run --build-jobs 2 -j 2 --partition count:2/2 2>&1 | grep Summary || true
# oczekiwane: 2 tests run: 2 passed, 2 skipped
# oczekiwane: 1 test run: 0 passed, 1 failed, 3 skipped
```

Każda maszyna CI uruchamia swoją część (`count:K/N`); razem pokrywają cały zestaw.

### Doctesty osobno

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/crate-probny.sh" c > /dev/null && cd c
nice -n 10 cargo test -j 2 --doc > doc.txt 2>&1; echo "kod=$?"
grep -E 'test result' doc.txt
# oczekiwane: kod=0
# oczekiwane: test result: ok. 1 passed
```

`cargo nextest run` nie widzi przykładów z `///` — w CI zawsze dodaj `cargo test --doc`.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| przykłady z dokumentacji nie są testowane | nextest pomija doctesty | `cargo test --doc` obok |
| brak `junit.xml` | JUnit tylko w profilu | `[profile.<nazwa>.junit]` i `--profile <nazwa>` |
| przebieg kończy się po pierwszej porażce | domyślny fail-fast | `--no-fail-fast` albo `fail-fast = false` w profilu |
| `libtest JSON output is an experimental feature` | `--message-format libtest-json` wymaga zmiennej | `NEXTEST_EXPERIMENTAL_LIBTEST_JSON=1` albo raport JUnit |
| `Permission denied` przy pobieraniu crate'a | `CARGO_HOME` wskazuje katalog programów | `CARGO_HOME=/danaco-nexus/danaco-cache/accounts/$USER/cargo` |
| obciążenie wspólnego serwera | domyślnie wszystkie rdzenie | `--build-jobs 2 -j 2` |
| `-j` nie ogranicza kompilacji | w nextest `-j` to wątki testów, nie budowy | budowę ogranicza `--build-jobs` |
| test zależny od kolejności przechodzi w `cargo test`, a nie tu | każdy test w osobnym procesie | usuń zależność od wspólnego stanu |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/crate-probny.sh](scripts/crate-probny.sh) | gdy chcesz sprawdzić działanie nextest, filtrów i profilu CI na małym crate bez zależności |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-nextest` · danaco-id-1009 · plik `SKILL.md`

---
name: cargo-fuzz
description: "Fuzzuje kod Rust przez libFuzzer z sanitizerem adresów (cargo-fuzz 0.13.2, na stabilnym rustc dzięki nakładce z RUSTC_BOOTSTRAP=1): zakłada cele w katalogu fuzz/, uruchamia je z limitem czasu albo liczby przebiegów, zapisuje dane powodujące awarię (crash-…), minimalizuje je (tmin), pokazuje jako wartość Rust (fmt) i porządkuje korpus (cmin). Używaj zawsze, gdy trzeba sprawdzić, czy parser, dekoder, deserializacja albo inna funkcja przyjmująca bajty lub tekst z zewnątrz wytrzyma dowolne dane, znaleźć panikę na złośliwym wejściu albo dopisać test regresyjny po awarii, także gdy użytkownik mówi tylko „sprawdź odporność parsera w Ruście”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (cargo fuzz albo cargo-fuzz); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1006
  program: cargo-fuzz
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.13.2"
---

# cargo-fuzz

Fuzzer podaje celowi miliony wejść, prowadzony pokryciem kodu i porównaniami ze stałymi (sam
„odgadnie” nagłówek `DNC1`). Zgłasza panikę, przepełnienie, wyjście poza tablicę i błędy pamięci w
`unsafe`. Nie sprawdza poprawności wyniku — chyba że cel ma asercje własności.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo fuzz …` (nakładka `/danaco-nexus/danaco-programs/bin/cargo-fuzz`) |
| wersja | cargo-fuzz 0.13.2, rustc stable 1.98.1; nakładka ustawia `RUSTC_BOOTSTRAP=1`, więc `+nightly` nie jest potrzebne |
| zależności | `libfuzzer-sys` pobiera się do `$CARGO_HOME` konta (pierwszy raz z sieci) |
| koszt | budowa celu ok. 15–25 s, `fuzz/target` ok. 135 MB na mały crate |
| kody | `cargo fuzz run` 0 bez awarii, 1 po awarii (libFuzzer kończy się statusem 77) |

Serwer jest współdzielony: `nice -n 10`, `CARGO_BUILD_JOBS=4`, zawsze limit `-max_total_time` albo
`-runs`. Opcja `-j N` przy `run` to liczba **równoległych fuzzerów**, nie wątków kompilacji —
cztery fuzzery zapiszą cztery osobne pliki crash.

## Polecenia

| Polecenie | Znaczenie |
|---|---|
| `cargo fuzz init` | katalog `fuzz/` z `Cargo.toml` i celem `fuzz_target_1` |
| `cargo fuzz add NAZWA`, `cargo fuzz list` | kolejny cel, lista celów |
| `cargo fuzz run CEL -- -max_total_time=60` | fuzzing przez 60 s; argumenty libFuzzera po `--` |
| `cargo fuzz run CEL PLIK` | odtworzenie jednego wejścia (np. crash) |
| `cargo fuzz tmin CEL PLIK` | minimalizacja wejścia powodującego awarię |
| `cargo fuzz fmt CEL PLIK` | wejście jako wartość `Debug` (do testu regresyjnego) |
| `cargo fuzz cmin CEL` | odchudzenie korpusu `fuzz/corpus/CEL` |
| `cargo fuzz coverage CEL` | pokrycie kodu przez korpus (profil do `llvm-cov`) |

Przydatne argumenty libFuzzera: `-max_total_time=S`, `-runs=N`, `-max_len=B`, `-dict=plik`,
`-timeout=S` (zawieszenie jednego wejścia).

## Przepisy

`scripts/zaloz-cel.sh` zakłada crate `ramka` z parserem ramki `DNC1` + długość + dane i cel
fuzzingu. Domyślna wersja ma błąd: brak kontroli długości (`&b[5..5 + n]`).

### Awaria znaleziona w kilka sekund

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-cel.sh" ramka > /dev/null && cd ramka
kod=0
CARGO_BUILD_JOBS=4 nice -n 10 cargo fuzz run fuzz_target_1 -- -max_total_time=60 > fuzz.log 2>&1 || kod=$?
grep -oE 'panicked at .*lib.rs:[0-9]+|Test unit written to [^ ]*/crash-|exit status: 77' fuzz.log | sed 's|/.*/src/|src/|; s|written to .*/crash-|written to …/crash-|'
echo "kod=$kod"
# oczekiwane: src/lib.rs:7
# oczekiwane: Test unit written to …/crash-
# oczekiwane: exit status: 77
# oczekiwane: kod=1
# limit: 600
```

### Odczyt, minimalizacja i odtworzenie awarii

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-cel.sh" ramka > /dev/null && cd ramka
CARGO_BUILD_JOBS=4 nice -n 10 cargo fuzz run fuzz_target_1 -- -max_total_time=60 > /dev/null 2>&1 || true
crash=$(ls fuzz/artifacts/fuzz_target_1/crash-* | head -1)
nice -n 10 cargo fuzz tmin fuzz_target_1 "$crash" -- -runs=2000 > tmin.log 2>&1 || true
grep -o 'failed to minimize beyond .* (5 bytes)\|CRASH_MIN: minimized' tmin.log | head -1 | sed 's|beyond .*crash-[0-9a-f]*|beyond crash|'
cargo fuzz fmt fuzz_target_1 "$crash" 2>&1 | tail -1
kod=0; cargo fuzz run fuzz_target_1 "$crash" > /dev/null 2>&1 || kod=$?; echo "odtworzenie: kod=$kod"
# oczekiwane: [68, 78, 67, 49
# oczekiwane: odtworzenie: kod=1
# limit: 600
```

`cargo fuzz fmt` pisze na standardowe wyjście błędów. `[68, 78, 67, 49, …]` to `DNC1` i bajt długości większy niż reszta danych. Te bajty przenieś do
zwykłego testu jednostkowego, zanim naprawisz kod:
`#[test] fn za_dluga_dlugosc() { assert_eq!(ramka::parsuj(b"DNC1\xff"), None); }`.

### Po poprawce: limit przebiegów bez awarii

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-cel.sh" ramka --naprawiony > /dev/null && cd ramka
CARGO_BUILD_JOBS=4 nice -n 10 cargo fuzz run fuzz_target_1 -- -runs=200000 > fuzz.log 2>&1
grep -oE '^Done 200000 runs' fuzz.log; ls fuzz/corpus/fuzz_target_1 | wc -l | sed 's/^/korpus: /'
# oczekiwane: Done 200000 runs
# oczekiwane: korpus:
# limit: 600
```

Brak awarii w krótkim przebiegu nie dowodzi poprawności: w raporcie podaj liczbę przebiegów, czas,
pokrycie (`cov:`) i rozmiar korpusu.

### Lista celów i nowy cel

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-cel.sh" ramka > /dev/null && cd ramka
cargo fuzz add dekoder > /dev/null
cargo fuzz list
# oczekiwane: dekoder
# oczekiwane: fuzz_target_1
```

## Dobry cel fuzzingu

- Cel nie panikuje sam na poprawnie odrzuconym wejściu: `let _ = …`, nie `.unwrap()`.
- Dodaj asercje własności (parsuj → serializuj → parsuj daje to samo) — wtedy fuzzer szuka też
  błędów logiki.
- Korpus startowy z kilku poprawnych plików w `fuzz/corpus/CEL/` przyspiesza dojście w głąb.
- Sumy kontrolne i kompresja blokują fuzzer — w celu licz je sam albo wyłącz pod `cfg(fuzzing)`.
- `-max_len` ustaw na realny rozmiar formatu.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `the option Z is only accepted on the nightly compiler` | binarka spoza nakładki | wywołuj `cargo fuzz` z `/danaco-nexus/danaco-programs/bin` w `PATH` |
| fuzzing nie kończy się | brak limitu | `-- -max_total_time=S` albo `-- -runs=N` i `timeout` |
| kilka plików crash naraz | `-j N` uruchomił N fuzzerów | `-j 1` (domyślnie) przy przeglądzie |
| cel „znajduje” własny `unwrap` | cel panikuje na odrzuceniu | obsłuż `Err`/`None` w celu |
| dysk zapełnia się | `fuzz/target` setki MB | próby w `$TMPDIR`, `--target-dir` wspólny |
| awarii nie widać w `cargo test` | test regresyjny nie powstał | przenieś bajty z `cargo fuzz fmt` do testu |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/zaloz-cel.sh](scripts/zaloz-cel.sh) | gdy chcesz sprawdzić środowisko fuzzingu albo pokazać pełny cykl awaria → minimalizacja → test na gotowym przykładzie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-fuzz` · danaco-id-1006 · plik `SKILL.md`

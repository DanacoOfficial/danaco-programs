---
name: cargo-flamegraph
description: "cargo flamegraph 0.6.14 buduje program Rust przez cargo (domyślnie profil release) i nagrywa jego profil CPU przez perf, zapisując interaktywny wykres płomieniowy SVG; obsługuje --bin, --example, --test, --bench, --unit-test, cechy, argumenty programu po --, wykres odwrócony, flame chart i foldowane stosy. Na tym serwerze nagrywa tylko konto `danaco-official` z --root (perf_event_paranoid=4). Używaj, gdy pada „wolny program Rust”, „gdzie Rust spędza czas”, „flame graph dla crate”, „profil benchmarku cargo”. Program spoza cargo to flamegraph, bez roota valgrind callgrind, Firefox Profiler samply."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0654
  program: cargo-flamegraph
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.6.14"
---

# cargo-flamegraph

Podkomenda `cargo flamegraph` z pakietu flamegraph-rs: buduje wskazany cel cargo, uruchamia go pod
`perf record` i rysuje SVG (biblioteka inferno). Opcje wykresu są te same co w samodzielnym
`flamegraph`; dochodzi wybór celu cargo i profilu budowania.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo flamegraph` albo `cargo-flamegraph flamegraph` → nakładka (ustawia `RUSTUP_HOME`, `CARGO_HOME` konta) |
| wersja | `cargo-flamegraph flamegraph --version` → `flamegraph-flamegraph 0.6.14`; cargo 1.98.1 |
| jądro | `perf_event_paranoid=4` — bez `--root`: `Failure to open any events for recording` |
| konto `danaco-official` | `cargo flamegraph --root …` — cargo buduje jako bieżące konto, tylko `perf` idzie przez `sudo`; SVG i `perf.data` należą do konta |

Kiedy co innego: program spoza cargo albo w innym języku — `flamegraph`; profil bez roota —
`valgrind --tool=callgrind` na `target/release/<program>`; profil w Firefox Profiler — `samply`;
mikrobenchmarki — `cargo bench` z criterion i porównanie `benchstat`/`hyperfine`.

## Zasady pracy

1. Profiluj profil release z symbolami: w `Cargo.toml` dodaj `[profile.release]` z `debug = true`
   (albo `CARGO_PROFILE_RELEASE_DEBUG=true`), inaczej ramki będą nieczytelne. `--dev` profiluje
   kod bez optymalizacji — wtedy gorące miejsca są inne niż w produkcji.
2. Na koncie `danaco-official` używaj `--root`, a nie `sudo cargo flamegraph`: `sudo` czyści `PATH`
   (`cargo: command not found`) i zostawia `target/` należące do roota.
3. Domyślny tryb DWARF daje duże `perf.data` (program 2 s — 22 MB); usuń go po pracy albo
   ogranicz częstotliwość `-F 199`.
4. Argumenty programu podawaj po `--`: `cargo flamegraph --root --bin serwer -- --port 8080`.
5. `-r/--release` nic nie zmienia (zgodność z `cargo run --release`) — release jest domyślny.
6. Wykres testów (`--test`, `--unit-test`) obejmuje cały harness testowy; zawęź filtrem testu po `--`.

## Przepisy

### Wersja i opcje celu

```bash przepis
cargo-flamegraph flamegraph --version
cargo flamegraph --help | grep -E -o -- '--(bin|example|unit-test|root)\b' | sort -u
# oczekiwane: flamegraph-flamegraph 0.6.14
# oczekiwane: --root
# oczekiwane: --unit-test
```

### Przygotowanie projektu z symbolami w release

```bash przepis
# limit: 300
cargo new --quiet obc && cd obc
cp "$SKILL_DIR/assets/main.rs" src/main.rs
printf '\n[profile.release]\ndebug = true\n' >> Cargo.toml
cargo build --release --quiet -j 4
readelf -S target/release/obc | grep -o '.debug_info' | head -1
./target/release/obc
# oczekiwane: .debug_info
# oczekiwane: 999999950000184
```

Sekcja `.debug_info` w binarce release oznacza, że wykres pokaże nazwy funkcji i wiersze.

### Diagnoza blokady nagrywania bez `--root`

```bash przepis
# limit: 300
cargo new --quiet obc && cd obc
cp "$SKILL_DIR/assets/main.rs" src/main.rs
cargo flamegraph -o x.svg > log.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'Failure to open any events for recording' log.txt
ls target/release/obc
# oczekiwane: kod=1
# oczekiwane: Failure to open any events for recording
# oczekiwane: target/release/obc
```

Budowa się udaje — blokada dotyczy tylko nagrywania (`perf_event_paranoid=4`).

### Wykres jako konto `danaco-official`

```bash przepis-bez-uruchomienia
# powód: --root woła perf przez sudo; sprawdzone ręcznie 10.10.2026 — 359 próbek, ramki suma_polowek 42% i szereg_harmoniczny 58%
cargo new --quiet obc && cd obc
cp "$SKILL_DIR/assets/main.rs" src/main.rs
printf '\n[profile.release]\ndebug = true\n' >> Cargo.toml
cargo flamegraph --root -o profil.svg --title "obc release"
grep -o '<title>s[^<]*</title>' profil.svg
```

### Foldowane stosy z benchmarku

```bash przepis-bez-uruchomienia
# powód: wymaga --root (perf przez sudo)
cargo flamegraph --root --bench przetwarzanie --post-process 'tee stosy.txt' -o bench.svg -- --bench
```

`--post-process` dostaje foldowane stosy (`ramka;ramka liczba`) na standardowe wejście — `tee`
zapisuje je do analizy tekstowej bez przeglądarki.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failure to open any events for recording` | `perf_event_paranoid=4` | `--root` (konto `danaco-official`) albo `valgrind --tool=callgrind` |
| `sudo: cargo: command not found` | `sudo cargo flamegraph` | `cargo flamegraph --root` |
| `target/` należy do roota | wcześniejsze `sudo cargo …` | `sudo chown -R "$USER": target` |
| ramki z adresami, brak nazw | release bez `debug = true` | `[profile.release] debug = true` |
| pętla zniknęła z profilu | optymalizator usunął kod bez efektu | `std::hint::black_box` w kodzie próbnym |
| `perf.data` ma dziesiątki MB | tryb DWARF | `-F 199`, usuwanie po pracy |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/main.rs` | gdy potrzebujesz programu Rust z dwiema gorącymi funkcjami do sprawdzenia profilowania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-flamegraph` · danaco-id-0654 · plik `SKILL.md`

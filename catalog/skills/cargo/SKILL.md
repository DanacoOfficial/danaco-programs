---
name: cargo
description: "Buduje, testuje i uruchamia projekty Rust oraz zarządza zależnościami i workspace'ami (cargo 1.98.1, toolchain stable). Używaj zawsze, gdy zadanie dotyczy projektu z Cargo.toml: nowy projekt, cargo build, check, run, test, bench, doc, dodanie lub usunięcie zależności z crates.io, workspace z kilkoma crate'ami, profil release, błąd Permission denied w rejestrze cargo, rosnący katalog target/ — także gdy użytkownik mówi tylko „zbuduj to w Ruście” albo „testy nie przechodzą”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka /danaco-nexus/danaco-programs/bin/cargo); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0649
  program: cargo
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.98.1"
---

# cargo — projekty Rust: budowa, testy, zależności

cargo 1.98.1 z toolchainu `stable-x86_64-unknown-linux-gnu` (rustup, `RUSTUP_HOME=/danaco-nexus/danaco-programs/code/rust/rustup`, tylko do odczytu). Nakładka `bin/cargo` ustawia `CARGO_HOME` konta, więc indeks crates.io, pobrane crate'y i programy z `cargo install` lądują w `/danaco-nexus/danaco-cache/accounts/<konto>/cargo`, a nie w katalogu programów.

## Kiedy cargo, a kiedy inny program

| Zadanie | Program |
|---|---|
| projekt z `Cargo.toml`: build, test, run, zależności | **cargo** |
| jeden plik `.rs` bez projektu, `--emit asm`, `--explain` | `rustc` |
| lint całego crate | `cargo clippy` (paczka `cargo-clippy`) |
| formatowanie crate | `cargo fmt` (paczka `cargo-fmt`) |
| binarka dla starego glibc / Windows MSVC | `cargo zigbuild` / `cargo xwin` |
| pakiet `.deb`, instalatory | `cargo deb` / `cargo packager` |
| nieużywane zależności | `cargo machete` |
| testy dotknięte zmianą w repozytorium | `danaco-quality-check` (woła `cargo nextest`/`cargo test` sama) |

## Środowisko na serwerze

- `CARGO_HOME=/danaco-nexus/danaco-cache/accounts/$USER/cargo` — ustawia go środowisko kont i nakładka; jeśli komunikat mówi o `…/kod/rust/cargo/registry … Permission denied`, wywołanie ominęło nakładkę: ustaw zmienną ręcznie albo wczytaj `. /etc/profile.d/51-danaco-cache.sh`.
- Sieć do crates.io działa; pierwszy build na koncie pobiera indeks i crate'y. Crate'y raz pobrane działają z `--offline`.
- Cele zainstalowane: `x86_64-unknown-linux-gnu` i `x86_64-pc-windows-msvc` (`rustup target list --installed`). Inne cele (`musl`, `aarch64`, `wasm32`) kończą się `can't find crate for 'std'`; nowy cel instaluje administrator.
- `target/` rośnie do setek MB na projekt — próby rób w `$TMPDIR`, nie w `~` (katalog domowy jest zamknięty do zapisu). Wspólny katalog wyników dla wielu projektów: `CARGO_TARGET_DIR=/danaco-nexus/danaco-cache/accounts/$USER/cargo-target`.
- Serwer jest współdzielony: zawsze `-j 2`…`-j 8`; domyślnie cargo bierze wszystkie rdzenie.
- `cargo clean` i `rm -r target` przenoszą dane do kosza (nakładka `rm`), więc miejsce zwalnia się dopiero po opróżnieniu kosza.

## Najważniejsze polecenia

| Polecenie | Uwagi |
|---|---|
| `cargo new --vcs none -q NAZWA` / `--lib` | bez `--vcs none` zakłada repozytorium git; edycja domyślna 2024 |
| `cargo check -j 2` | sama analiza bez generowania kodu — najszybsza pętla poprawek |
| `cargo build -j 2 [--release]` | wynik w `target/debug` lub `target/release` |
| `cargo run -q -j 2 [-p PAKIET] [-- ARGUMENTY]` | argumenty programu po `--` |
| `cargo test -q -j 2 [FILTR] [-- --nocapture]` | kod **101** przy nieudanym teście; `-- --test-threads=1` dla testów ze wspólnym stanem |
| `cargo add NAZWA[@WERSJA] [--features …] [--dev] [--path DIR]` | `--offline`, gdy crate jest już w pamięci konta |
| `cargo tree [-p PAKIET] [-i CRATE] [-d]` | skąd przychodzi zależność, duplikaty wersji |
| `cargo metadata --format-version 1 --no-deps` | JSON z pakietami workspace — do skryptów |
| `cargo doc --no-deps` | HTML w `target/doc` (bez `--open` — brak przeglądarki) |
| `cargo --list` | wtyczki: `clippy`, `fmt`, `deb`, `packager`, `zigbuild`, `xwin`, `machete`, `modules`, `expand`, `flamegraph`, `nextest`, `audit`, `deny`, `llvm-cov`… |

## Przepisy

### 1. Nowy projekt, budowa i uruchomienie

```bash przepis
cargo new --vcs none -q witaj && cd witaj
cargo build -q -j 2 && cargo run -q -j 2
grep '^edition' Cargo.toml
# oczekiwane: Hello, world!
# oczekiwane: edition = "2024"
```

### 2. Testy: przechodzące i nieudane (kod 101)

Kod 101 oznacza nieudany test albo błąd kompilacji testów — czytaj `panicked at plik:wiersz` i wartości `left`/`right`, nie sam kod wyjścia.

```bash przepis
cargo new --vcs none -q --lib liczby && cd liczby
cp "$SKILL_DIR/assets/liczby-lib.rs" src/lib.rs
cargo test -q -j 2 2>&1 | grep 'test result' | head -1
sed -i 's/Some(2.0)); }/Some(2.5)); }/' src/lib.rs
cargo test -q -j 2 >/dev/null 2>&1 || echo "kod $?"
# oczekiwane: test result: ok. 2 passed
# oczekiwane: kod 101
```

### 3. Workspace: biblioteka i aplikacja z zależnością ścieżkową

Zależność `--path` nie wymaga sieci ani pamięci crate'ów — tak dzielisz kod między crate'y jednego repozytorium.

```bash przepis
cargo new --vcs none -q --lib liczby
printf 'pub fn suma(v: &[i64]) -> i64 { v.iter().sum() }\n' > liczby/src/lib.rs
cargo new --vcs none -q app
printf '[workspace]\nmembers = ["liczby", "app"]\nresolver = "3"\n' > Cargo.toml
(cd app && cargo add -q --path ../liczby)
printf 'fn main() { println!("suma = {}", liczby::suma(&[1, 2, 3])); }\n' > app/src/main.rs
cargo run -q -j 2 -p app
cargo tree -p app | tail -1
# oczekiwane: suma = 6
# oczekiwane: └── liczby v0.1.0
```

### 4. Ostrzeżenia kompilatora z podpowiedzią poprawki

```bash przepis
cargo new --vcs none -q ostrz && cd ostrz
printf 'fn main() {\n    let niewykorzystana = 5;\n    println!("ok");\n}\n' > src/main.rs
cargo check -j 2 2>&1 | grep -E 'warning: unused variable|help: if this is intentional'
# oczekiwane: warning: unused variable: `niewykorzystana`
```

### 5. Build release i rozmiar binarki

```bash przepis
cargo new --vcs none -q rel && cd rel
cargo build -q -j 2 && cargo build -q --release -j 2
test "$(stat -c %s target/release/rel)" -lt "$(stat -c %s target/debug/rel)" && echo "release mniejszy"
# oczekiwane: release mniejszy
```

Do wdrożeń zawsze `--release`; profil debug służy testom i debugerom (`rust-gdb`, `rust-lldb`). Symbole w release: `[profile.release] debug = true` albo `CARGO_PROFILE_RELEASE_DEBUG=true` — potrzebne profilerom.

## Zależności z crates.io

```bash
cargo add serde --features derive        # pobiera indeks i crate do CARGO_HOME konta
cargo build --offline                    # dowód, że projekt buduje się bez sieci
cargo update -p serde                    # nowsza zgodna wersja w Cargo.lock
```

`Cargo.lock` trzymaj w repozytorium (także bibliotek — audyt `cargo audit`/`cargo deny` czyta lockfile). Po ręcznej zmianie `Cargo.toml` bez budowania odśwież lockfile: `cargo generate-lockfile`.

## Pliki paczki

- `assets/liczby-lib.rs` — biblioteka z dwoma testami do przepisu 2; skopiuj ją, gdy chcesz pokazać raport nieudanego testu bez pisania kodu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `failed to open …/kod/rust/cargo/registry/… Permission denied (os error 13)` | `CARGO_HOME` wskazuje katalog programów | `CARGO_HOME=/danaco-nexus/danaco-cache/accounts/$USER/cargo` |
| `can't find crate for 'std'` przy `--target` | brak rust-std celu | cel spoza dwóch zainstalowanych — administrator; stary glibc: `cargo zigbuild` |
| `cargo test` kod 101 | nieudany test lub błąd kompilacji testów | czytaj `panicked at` i `left`/`right` |
| serwer zwalnia przy buildzie | domyślnie wszystkie rdzenie | `-j 2`…`-j 8` |
| `cargo new` tworzy `.git` w repozytorium | domyślne `--vcs git` | `--vcs none` |
| `cargo doc --open` nic nie robi | brak przeglądarki na serwerze | otwórz `target/doc/<crate>/index.html` lokalnie |
| dysk się zapełnia | `target/` setki MB, `rm` do kosza | `CARGO_TARGET_DIR` wspólny, próby w `$TMPDIR` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo` · danaco-id-0649 · plik `SKILL.md`

---
name: cargo-clippy
description: "Lintuje cały crate albo workspace Rust setkami reguł Clippy 0.1.98 (cargo clippy): błędy logiki, nieidiomatyczny i wolny kod, kontrola w CI z -D warnings, automatyczne poprawki --fix, opis lintu --explain, grupy pedantic i nursery, konfiguracja clippy.toml i [lints] w Cargo.toml. Używaj zawsze przed commitem i w CI projektu Rust oraz gdy pada „sprawdź kod Rusta”, „clippy zgłasza ostrzeżenia”, „popraw automatycznie sugestie”, „co znaczy lint len_zero”. Pojedynczy plik bez Cargo.toml lintuje clippy-driver."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo clippy (nakładka bin/cargo-clippy); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0651
  program: cargo-clippy
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.1.98"
---

# cargo-clippy — lint projektów Rust

Clippy 0.1.98 z toolchainu 1.98.1. Wołaj jako `cargo clippy` — tak dziedziczy profil, cechy i cele projektu. Clippy kompiluje crate (jak `cargo check`), więc błędy kompilacji też zatrzymują lint.

## Kiedy clippy, a kiedy inny program

| Zadanie | Program |
|---|---|
| lint projektu lub workspace'u | **cargo clippy** |
| lint jednego pliku bez `Cargo.toml` | `clippy-driver` |
| formatowanie | `cargo fmt` |
| podatności i polityka zależności | `cargo audit`, `cargo deny` |
| nieużywane zależności | `cargo machete` |

## Zasady

- **Opcje lintów idą po `--`.** `cargo clippy --all-targets -- -D warnings`: przed `--` opcje cargo (`--all-targets`, `-p`, `--fix`), po `--` poziomy lintów (`-D`, `-W`, `-A`). Pomylenie stron kończy się błędem nieznanej opcji.
- `-D warnings` zamienia ostrzeżenia w błędy — wtedy kod **101**; bez niego ostrzeżenia dają kod 0.
- `--fix` stosuje tylko poprawki „machine-applicable” (np. `len_zero` → `is_empty()`); inne (np. `ptr_arg`: `&Vec<T>` → `&[T]`) zostają do ręcznej poprawki. Poza repozytorium git wymaga `--allow-no-vcs`, przy niezatwierdzonych zmianach `--allow-dirty`. Zawsze przejrzyj diff.
- `--all-targets` obejmuje testy, przykłady i benchmarki — bez niego lint pomija kod testów.
- Lint `clippy::eq_op` (np. `x == x`) jest domyślnie błędem — crate się nie zbuduje pod clippy.
- Grupy dodatkowe: `-W clippy::pedantic` (surowsze, sporo fałszywych alarmów), `clippy::nursery` (niestabilne). Włączaj je świadomie, nie hurtem w CI.
- Trwałe ustawienia w `Cargo.toml` (cargo 1.74+): `[lints.clippy] len_zero = "deny"`; progi lintów (np. `too-many-arguments-threshold`) w `clippy.toml`.

## Przepisy

### 1. Ostrzeżenia, kontrola -D warnings i kod 101

```bash przepis
cargo new --vcs none -q --lib lib1 && cd lib1
printf 'pub fn pusty(v: &Vec<i32>) -> bool {\n    if v.len() == 0 { return true; }\n    false\n}\n' > src/lib.rs
cargo clippy -q -j 2 2>&1 | grep -E '^warning: (length comparison|writing `&Vec`)'
cargo clippy -q -j 2 -- -D warnings >/dev/null 2>&1 || echo "kod $?"
# oczekiwane: warning: length comparison to zero
# oczekiwane: kod 101
```

### 2. Automatyczna poprawka i opis lintu

```bash przepis
cargo new --vcs none -q --lib lib2 && cd lib2
printf 'pub fn pusty(v: &[i32]) -> bool {\n    v.len() == 0\n}\n' > src/lib.rs
cargo clippy -q -j 2 --fix --allow-no-vcs 2>/dev/null
cat src/lib.rs
cargo clippy --explain len_zero | head -2
# oczekiwane: v.is_empty()
# oczekiwane: Checks for getting the length of something via `.len()`
```

### 3. Poziomy lintów w Cargo.toml zamiast flag

```bash przepis
cargo new --vcs none -q --lib lib3 && cd lib3
printf 'pub fn pusty(v: &[i32]) -> bool {\n    v.len() == 0\n}\n' > src/lib.rs
printf '\n[lints.clippy]\nlen_zero = "deny"\n' >> Cargo.toml
cargo clippy -q -j 2 > lint.txt 2>&1 || echo "kod $?"
grep -m1 '^error: length comparison to zero' lint.txt
# oczekiwane: kod 101
# oczekiwane: error: length comparison to zero
```

## Kontrola przed commitem

```bash
cargo fmt --all --check && cargo clippy --all-targets -j 4 -- -D warnings && cargo test -q -j 4
```

`danaco-quality-check` nie uruchamia clippy — dodaj go do haka `lefthook` i do CI.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--fix` odmawia: `no VCS found for this package` | katalog bez gita | `--allow-no-vcs` (albo `--allow-dirty` w repozytorium) |
| po `--fix` zostały ostrzeżenia | poprawka nie jest automatyczna | popraw według `help:` |
| ostrzeżenia w testach nie wychodzą | brak `--all-targets` | dodaj `--all-targets` |
| `error: equal expressions as operands to ==` blokuje build | lint domyślnie `deny` | popraw kod |
| zmiana ustawień nie działa | wynik z pamięci podręcznej | zmień plik albo `cargo clean -p NAZWA` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-clippy` · danaco-id-0651 · plik `SKILL.md`

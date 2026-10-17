---
name: cargo-fmt
description: "Formatuje wszystkie pliki crate'a albo całego workspace'u Rust przez rustfmt (cargo fmt, rustfmt 1.9.0) i sprawdza format w CI bez zmiany plików (--check, kod 1 przy różnicach). Używaj zawsze przed commitem i w kontroli CI projektu Rust, gdy pada „sformatuj projekt”, „cargo fmt nie przechodzi”, „sprawdź formatowanie w workspace”, „sformatuj tylko jeden pakiet” — także gdy formatowanie obejmuje kilka crate'ów naraz. Pojedynczy plik albo fragment ze stdin formatuje rustfmt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo fmt albo cargo-fmt (nakładka bin/cargo-fmt); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0655
  program: cargo-fmt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.9.0"
---

# cargo-fmt — formatowanie crate'a i workspace'u

`cargo fmt` (binarka `cargo-fmt` z toolchainu 1.98.1) zbiera wszystkie cele crate'a (bin, lib, testy, przykłady) i przekazuje je rustfmt z edycją z `Cargo.toml`. Wołaj zawsze jako `cargo fmt` — tak dostaje kontekst cargo.

## Kiedy cargo fmt, a kiedy inny program

| Zadanie | Program |
|---|---|
| cały projekt lub workspace | **cargo fmt** |
| jeden plik, kod ze stdin, plik bez projektu | `rustfmt` |
| `Cargo.toml` i inne TOML | `taplo fmt` |
| idiomy i błędy logiki | `cargo clippy` |

## Zakres formatowania — gdzie stoisz, to formatujesz

| Miejsce wywołania | Zakres |
|---|---|
| katalog crate'a | ten crate |
| korzeń workspace'u wirtualnego (`[workspace]` bez `[package]`) | wszystkie członki |
| katalog członka workspace'u | tylko ten członek, chyba że `--all` |
| dowolne miejsce + `-p NAZWA` | wskazany pakiet |

Dlatego w CI wołaj `cargo fmt --all --check` — wynik nie zależy od katalogu.

## Opcje

| Opcja | Działanie |
|---|---|
| `--check` | nie zapisuje; diff na stdout, kod 1 przy różnicach |
| `--all` | wszystkie pakiety workspace'u |
| `-p, --package NAZWA` | wybrany pakiet |
| `--message-format short` | z `--check`: same ścieżki niesformatowanych plików |
| `--manifest-path ŚCIEŻKA` | projekt w innym katalogu |
| `-- OPCJE_RUSTFMT` | przekazanie opcji rustfmt (bez `--edition` — cargo podaje ją sam, powtórzenie daje błąd `Option edition given more than once`) |

## Przepisy

### 1. Kontrola i formatowanie crate'a

```bash przepis
cargo new --vcs none -q proj && cd proj
printf 'fn main(){println!("{}",1+1);}\n' > src/main.rs
cargo fmt --check >/dev/null || echo "kod $?"
cargo fmt && cargo fmt --check && echo czysto
# oczekiwane: kod 1
# oczekiwane: czysto
```

### 2. Workspace: zakres zależy od katalogu

```bash przepis
cargo new --vcs none -q --lib a && cargo new --vcs none -q --lib b
printf '[workspace]\nmembers = ["a", "b"]\nresolver = "3"\n' > Cargo.toml
printf 'pub fn f()->u8{1}\n' > a/src/lib.rs
printf 'pub fn g()->u8{2}\n' > b/src/lib.rs
(cd b && cargo fmt) && cargo fmt --all --check --message-format short || true
cargo fmt --all && cargo fmt --all --check && echo "workspace czysty"
# oczekiwane: a/src/lib.rs
# oczekiwane: workspace czysty
```

### 3. Jeden pakiet przez -p

```bash przepis
cargo new --vcs none -q --lib a && cargo new --vcs none -q --lib b
printf '[workspace]\nmembers = ["a", "b"]\nresolver = "3"\n' > Cargo.toml
printf 'pub fn f()->u8{1}\n' > a/src/lib.rs
printf 'pub fn g()->u8{2}\n' > b/src/lib.rs
cargo fmt -p a && cargo fmt -p a --check && echo "a czysty"
cargo fmt -p b --check >/dev/null || echo "b nadal do formatowania"
# oczekiwane: a czysty
# oczekiwane: b nadal do formatowania
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI zgłasza pliki, które lokalnie przeszły | `cargo fmt --check` w katalogu członka | `cargo fmt --all --check` |
| `Option 'edition' given more than once` | `--edition` po `--` | usuń; edycja pochodzi z `Cargo.toml` |
| opcja z `rustfmt.toml` ignorowana z ostrzeżeniem | opcja niestabilna, brak nightly | pomiń ją |
| `cargo fmt` zmienił pliki w przeglądzie | brak `--check` | w przeglądzie i CI tylko `--check` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-fmt` · danaco-id-0655 · plik `SKILL.md`

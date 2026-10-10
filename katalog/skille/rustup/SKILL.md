---
name: rustup
description: "Pokazuje stan łańcucha narzędzi Rust na serwerze (rustup 1.29.1): aktywny toolchain stable 1.98.1, zainstalowane cele i komponenty, ścieżkę każdego narzędzia (rustup which), uruchomienie polecenia w toolchainie (rustup run) i lokalną dokumentację std oraz książek Rusta offline (rustup doc --path). Używaj, gdy pada „jaka wersja Rusta”, „czy jest cel musl/aarch64/wasm”, „gdzie jest cargo”, „dokumentacja std offline”, albo gdy trzeba sprawdzić, czemu --target nie działa. Instalacja celów, komponentów i toolchainów z kont jest niemożliwa (RUSTUP_HOME tylko do odczytu) — to zadanie administratora."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (bin/rustup); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0863
  program: rustup
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.29.1"
---

# rustup — podgląd łańcucha narzędzi Rust

rustup 1.29.1 zarządza toolchainem w `RUSTUP_HOME=/danaco-nexus/danaco-programs/kod/rust/rustup` (`root:root`, tylko do odczytu dla kont). Na serwerze służy do **odczytu** stanu: polecenia zmieniające instalację kończą się błędem zapisu.

## Stan na 10.10.2026

| Element | Wartość |
|---|---|
| toolchain | `stable-x86_64-unknown-linux-gnu` (jedyny, domyślny), rustc 1.98.1 |
| cele | `x86_64-unknown-linux-gnu`, `x86_64-pc-windows-msvc` |
| komponenty | `cargo`, `clippy`, `rust-analyzer`, `rust-docs`, `rust-src`, `rust-std` (dwa cele), `rustc`, `rustfmt` |
| brak | nightly (więc `miri`, `-Z`, `cargo udeps`), cele musl, aarch64, wasm32, Windows GNU |

## Kiedy rustup, a kiedy inny program

| Zadanie | Program |
|---|---|
| wersja i cele toolchainu, ścieżki narzędzi | **rustup** |
| sama wersja kompilatora | `rustc --version` |
| binarka dla starego glibc bez nowego celu | `cargo zigbuild` |
| `.exe` dla Windows | `cargo xwin` (cel MSVC jest) |
| statyczny C/musl | `zig cc -target x86_64-linux-musl` |

## Polecenia

| Polecenie | Działanie |
|---|---|
| `rustup show`, `rustup show active-toolchain` | toolchain, cele, katalog |
| `rustup target list --installed` | zainstalowane cele |
| `rustup component list --installed` | komponenty |
| `rustup which NARZĘDZIE` | pełna ścieżka binarki w toolchainie |
| `rustup run stable POLECENIE` | uruchomienie w toolchainie |
| `rustup doc --path`, `rustup doc --std --path` | ścieżki HTML dokumentacji offline (bez `--path` próbuje otworzyć przeglądarkę) |
| `rustup target add`, `component add`, `toolchain install`, `update` | **nie działają z kont** — zgłoś potrzebę administratorowi |

## Przepisy

### 1. Toolchain i cele

```bash przepis
# opcja-spoza-pomocy: --installed — rustup target list --help
rustup show active-toolchain
rustup target list --installed
# oczekiwane: stable-x86_64-unknown-linux-gnu
# oczekiwane: x86_64-pc-windows-msvc
```

### 2. Gdzie leżą narzędzia i dokumentacja offline

```bash przepis
rustup which cargo
test -f "$(rustup doc --std --path)" && echo "dokumentacja std jest"
# oczekiwane: toolchains/stable-x86_64-unknown-linux-gnu/bin/cargo
# oczekiwane: dokumentacja std jest
```

### 3. Komponenty i uruchomienie w toolchainie

```bash przepis
# opcja-spoza-pomocy: --installed — rustup component list --help
rustup component list --installed | grep -E '^(clippy|rust-src)'
rustup run stable rustc --version
# oczekiwane: rust-src
# oczekiwane: rustc 1.98.1
```

## Brakujący cel — jak to wygląda

```bash
rustup target add aarch64-unknown-linux-gnu
# error: component download failed for rust-std-aarch64-unknown-linux-gnu: error opening file for download …
```

Komunikat mówi o pobieraniu, ale przyczyną jest brak zapisu w `RUSTUP_HOME`. Nie twórz prywatnej kopii toolchaina w katalogu konta — przekaż właścicielowi nazwę celu i uzasadnienie; do tego czasu użyj `cargo zigbuild` albo `zig cc`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `component download failed … error opening file for download` | `RUSTUP_HOME` tylko do odczytu | administrator; obejście: zigbuild |
| `rustup doc` nic nie otwiera | brak przeglądarki | `rustup doc --path` |
| `toolchain 'nightly' is not installed` | tylko stable | funkcje stabilne albo zgłoszenie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rustup` · danaco-id-0863 · plik `SKILL.md`

---
name: cargo-zigbuild
description: "Buduje projekty Rust z zig 0.16 jako linkerem (cargo-zigbuild 0.23.4, cargo zigbuild), przede wszystkim binarki Linux zgodne ze starszym glibc przez cel z sufiksem wersji (x86_64-unknown-linux-gnu.2.17 dla CentOS 7, .2.28 dla RHEL 8 / Debian 10). Używaj, gdy program Rust ma działać na starym serwerze klienta, gdy u odbiorcy pojawia się „GLIBC_2.34 not found”, przy „zbuduj binarkę zgodną ze starym Linuksem”, przed pakowaniem .deb dla starszych dystrybucji. Windows MSVC buduje cargo-xwin; cele musl, aarch64 i macOS nie mają na serwerze rust-std."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo zigbuild (nakładka bin/cargo-zigbuild, zig z katalogu programów); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0660
  program: cargo-zigbuild
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.23.4"
---

# cargo-zigbuild — binarki Rust dla starszego glibc

cargo-zigbuild 0.23.4 podmienia linker na `zig cc`, który linkuje z nagłówkami i symbolami wybranej wersji glibc. Wersję glibc podajesz w nazwie celu: `x86_64-unknown-linux-gnu.2.17`. Bez sufiksu wynik linkuje do glibc serwera (2.34+) i nic nie zyskujesz.

## Dlaczego stary glibc ma znaczenie

Program zbudowany zwykłym poleceniem na tym serwerze odwołuje się do najnowszych wersji symboli biblioteki C, jakie są tu dostępne. Na starszym systemie klienta takie symbole nie istnieją, więc program nie wystartuje i zgłosi brak wersji glibc. Zig zawiera opisy symboli wielu historycznych wersji biblioteki i pozwala zlinkować program tak, jakby budowano go na starym systemie. Wynik działa zarówno na starych, jak i na nowych dystrybucjach — dlatego dla programów rozdawanych klientom wybieraj możliwie najstarszą wersję, którą trzeba obsłużyć.

## Co jest możliwe na serwerze

| Cel | Stan |
|---|---|
| `x86_64-unknown-linux-gnu.<wersja>` | działa (np. `.2.17` → najwyższy wymagany symbol `GLIBC_2.16`) |
| `x86_64-pc-windows-msvc` | użyj `cargo xwin` |
| musl, aarch64, macOS, Windows GNU | brak `rust-std` celu: `error[E0463]: can't find crate for std`; cel dodaje administrator |

Wybór wersji: najstarszy system, który odbiorca ma wspierać — 2.17 (RHEL/CentOS 7), 2.28 (RHEL 8, Debian 10), 2.31 (Ubuntu 20.04).

## Zasady

- `cargo zigbuild --version` nie istnieje (`unexpected argument`); wersję widać w `cargo zigbuild --help` pod nazwą pakietu albo w rejestrze.
- Ostrzeżenie `linker stderr: ignoring deprecated linker optimization setting '1'` pochodzi z zig i jest nieszkodliwe.
- Crate'y linkujące biblioteki systemowe (`openssl-sys`, `libpq`) potrzebują tych bibliotek w wersji dla celu — wybieraj funkcje czysto rustowe (`rustls` zamiast OpenSSL) albo buduj w kontenerze starej dystrybucji.
- Zawsze weryfikuj wynik: `objdump -T binarka | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1`.

## Przepisy

### 1. Binarka dla CentOS 7 kontra zwykły build

```bash przepis
cargo new --vcs none -q stary && cd stary
cargo zigbuild -q --release --target x86_64-unknown-linux-gnu.2.17 2>/dev/null
objdump -T target/x86_64-unknown-linux-gnu/release/stary | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1
cargo build -q --release
objdump -T target/release/stary | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1
# oczekiwane: GLIBC_2.16
# oczekiwane: GLIBC_2.34
```

### 2. Program działa po zbudowaniu dla starszego glibc

```bash przepis
cargo new --vcs none -q stary && cd stary
cargo zigbuild -q --release --target x86_64-unknown-linux-gnu.2.28 2>/dev/null
./target/x86_64-unknown-linux-gnu/release/stary
file target/x86_64-unknown-linux-gnu/release/stary | grep -o 'ELF 64-bit LSB pie executable, x86-64'
# oczekiwane: Hello, world!
# oczekiwane: ELF 64-bit LSB pie executable, x86-64
```

### 3. Cel bez rust-std — rozpoznanie

```bash przepis
cargo new --vcs none -q stary && cd stary
cargo zigbuild -q --target x86_64-unknown-linux-musl > log.txt 2>&1 || echo "kod $?"
grep -m1 -o "can't find crate for \`std\`" log.txt
# oczekiwane: kod 101
# oczekiwane: can't find crate for `std`
```

## Łączenie z pakowaniem

```bash
cargo zigbuild --release --target x86_64-unknown-linux-gnu.2.17
cargo deb --no-build --target x86_64-unknown-linux-gnu    # pakiet z binarką zgodną z RHEL 7
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| u klienta `GLIBC_2.34 not found` | zwykły `cargo build` | `cargo zigbuild --target x86_64-unknown-linux-gnu.2.17` |
| brak zysku zgodności | cel bez sufiksu wersji | dopisz `.2.17`/`.2.28` |
| `can't find crate for std` | cel bez rust-std | tylko warianty x86_64 Linux GNU |
| błąd linkowania OpenSSL | biblioteka C dla celu | `rustls` albo kontener |
| `cargo zigbuild --version` → błąd | brak flagi | `cargo zigbuild --help` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-zigbuild` · danaco-id-0660 · plik `SKILL.md`

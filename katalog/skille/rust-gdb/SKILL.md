---
name: rust-gdb
description: "Debuguje programy Rust w GDB 17.1 z pretty-printerami Rusta (Vec, String, Option, HashMap czytelne w print): pułapki na wierszach i na panice, ślad stosu, zmienne lokalne, zrzuty core, tryb wsadowy -batch dla agenta. Używaj, gdy program Rust się wysypuje, panikuje albo daje zły wynik i trzeba zobaczyć stan zmiennych, ślad stosu w miejscu paniki albo przeanalizować zrzut core — także przy „debuguj program Rust”, „gdzie panikuje”, „co jest w tym wektorze”. Alternatywa z formaterami LLDB: rust-lldb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pośrednik rustup w bin/rust-gdb, GDB systemowy 17.1); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0858
  program: rust-gdb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "GDB 17.1, toolchain 1.98.1"
---

# rust-gdb — GDB z typami Rusta

`rust-gdb` to skrypt toolchainu 1.98.1, który uruchamia systemowy GDB 17.1 z pretty-printerami z `lib/rustlib/etc`. Wszystkie polecenia GDB działają bez zmian; różnica to czytelny wydruk typów biblioteki standardowej.

## Kiedy rust-gdb, a kiedy inny program

| Zadanie | Program |
|---|---|
| stan zmiennych, ślad stosu, panika programu Rust | **rust-gdb** |
| to samo w LLDB | `rust-lldb` |
| nagranie wykonania i cofanie się w czasie | `rr` |
| wycieki i błędy pamięci | `valgrind` |
| program C/C++ | `gdb` |

## Zasady na tym serwerze

- **Zawsze tryb wsadowy:** `rust-gdb -q -batch -ex '…' -ex run … ./program`. Bez `-batch` GDB czeka na polecenia z terminala i blokuje agenta.
- **Symbole:** buduj w profilu debug (`cargo build`, `rustc -g`); w release dodaj `[profile.release] debug = true`. Bez symboli `print` nie znajdzie zmiennych.
- **Bez dołączania do obcych procesów:** `ptrace_scope=1` blokuje `-p PID` dla procesu, który nie jest potomkiem debugera — uruchamiaj program pod rust-gdb.
- **Zrzuty core** są przechwytywane przez apport (`core_pattern`), a `ulimit -c` wynosi 0 — własny zrzut zrób poleceniem `generate-core-file` w GDB albo `gcore`.
- **Panika:** pułapka `break __rustc::rust_begin_unwind` zatrzymuje każdą panikę (indeks poza zakresem, `unwrap` na `None`, `panic!`) przed odwinięciem stosu; `bt` pokazuje ramkę z Twoim kodem. Nazwy `rust_panic` i `rust_begin_unwind` bez przestrzeni `__rustc::` w tej wersji nie istnieją.
- Pozycja w kodzie: `break plik.rs:WIERSZ`; wiersz z makrem (`vec!`) może zatrzymać się w kodzie biblioteki — stawiaj pułapkę na następnej instrukcji.

## Przepisy

Plik `assets/stan.rs` tworzy `Vec`, `String`, `Option` i `HashMap`; `assets/panika.rs` panikuje przy indeksie poza zakresem.

### 1. Podgląd zmiennych w pułapce

```bash przepis
cp "$SKILL_DIR/assets/stan.rs" .
rustc --edition 2024 -g stan.rs -o stan
rust-gdb -q -batch -ex 'break stan.rs:12' -ex run -ex 'print v' -ex 'print imie' -ex 'print opcja' -ex 'print m' ./stan 2>&1 | grep '^\$'
# oczekiwane: $1 = Vec(size=3) = {1, 2, 3}
# oczekiwane: $2 = "Ala"
# oczekiwane: $3 = core::option::Option<u32>::Some(7)
# oczekiwane: $4 = HashMap(size=1) = {["klucz"] = 42}
```

### 2. Miejsce paniki w kodzie użytkownika

```bash przepis
cp "$SKILL_DIR/assets/panika.rs" .
rustc --edition 2024 -g panika.rs -o panika
rust-gdb -q -batch -ex 'break __rustc::rust_begin_unwind' -ex run -ex bt ./panika > bt.txt 2>&1
grep -o 'in panika::pobierz (.*) at panika.rs:[0-9]*' bt.txt
# oczekiwane: in panika::pobierz
```

### 3. Zrzut pamięci i analiza post mortem

```bash przepis
cp "$SKILL_DIR/assets/stan.rs" .
rustc --edition 2024 -g stan.rs -o stan
rust-gdb -q -batch -ex 'break stan.rs:12' -ex run -ex 'generate-core-file stan.core' ./stan > /dev/null 2>&1
rust-gdb -q -batch -ex 'frame function stan::main' -ex 'print imie' ./stan stan.core 2>&1 | grep '^\$'
# oczekiwane: $1 = "Ala"
```

## Przydatne polecenia GDB

| Polecenie | Działanie |
|---|---|
| `bt`, `bt full` | ślad stosu, z lokalnymi zmiennymi |
| `frame N`, `frame function NAZWA` | wybór ramki |
| `info locals`, `info args` | zmienne ramki |
| `print wyrażenie`, `print *wskaźnik`, `print v.len` | wartości |
| `next`, `step`, `finish`, `continue` | krokowanie |
| `watch zmienna` | zatrzymanie przy zmianie wartości |
| `catch syscall write` | zatrzymanie na wywołaniu systemowym |

## Pliki paczki

- `assets/stan.rs` — program z typowymi typami std do przepisów 1 i 3; użyj go, by sprawdzić, czy pretty-printery działają.
- `assets/panika.rs` — program panikujący w funkcji `pobierz` do przepisu 2.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sesja wisi | brak `-batch` | `-q -batch -ex …` |
| `No symbol "v" in current context` | brak `-g` albo ramka biblioteki | build debug, `frame function main` |
| `Function "rust_panic" not defined` | inna nazwa symbolu w 1.98 | `break __rustc::rust_begin_unwind` |
| `ptrace: Operation not permitted` | `ptrace_scope=1` | uruchom program pod debugerem |
| brak pliku core po awarii | apport i `ulimit -c 0` | `generate-core-file` w GDB |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rust-gdb` · danaco-id-0858 · plik `SKILL.md`

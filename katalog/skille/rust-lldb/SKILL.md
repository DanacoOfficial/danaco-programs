---
name: rust-lldb
description: "Debuguje programy Rust w LLDB 21.1.8 z formaterami typów Rusta (Vec, String, Option, HashMap czytelne w frame variable i p): pułapki na wierszach i na panice, ślad stosu, zapis i analiza zrzutu core, tryb wsadowy -b -o dla agenta. Używaj, gdy program Rust panikuje albo liczy źle i trzeba zobaczyć zmienne, gdy wolisz LLDB od GDB, gdy instrukcje lub skrypty są pod LLDB, albo przy „debuguj Rust w lldb”, „zrzut core programu Rust”. Odpowiednik w GDB: rust-gdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pośrednik rustup w bin/rust-lldb, LLDB 21.1.8 z katalogu programów); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0859
  program: rust-lldb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "LLDB 21.1.8, toolchain 1.98.1"
---

# rust-lldb — LLDB z formaterami Rusta

`rust-lldb` (skrypt toolchainu 1.98.1) uruchamia LLDB 21.1.8 i importuje `lib/rustlib/etc/lldb_lookup.py` — formatery typów std. Pierwsze wiersze wyjścia to zawsze echo `command script import …` i `target create` — to normalne.

## Kiedy rust-lldb, a kiedy inny program

| Zadanie | Program |
|---|---|
| zmienne i ślad stosu programu Rust w LLDB | **rust-lldb** |
| to samo w GDB, skrypty GDB | `rust-gdb` |
| cofanie się w czasie wykonania | `rr` |
| program C/C++ | `lldb` |

## Zasady na tym serwerze

- **Wsadowo:** `rust-lldb -b -o 'polecenie' -o run -o '…' ./program`. Bez `-b` sesja czeka na wejście.
- Symbole: build debug albo `debug = true` w profilu release.
- `ptrace_scope=1` blokuje `process attach -p` do obcych procesów — uruchamiaj program pod debugerem.
- **Panika:** `breakpoint set -r rust_begin_unwind` (wyrażenie regularne) łapie każdą panikę; dokładna nazwa `__rustc::rust_begin_unwind` przez `-n` w LLDB nie trafia. W `bt` szukaj pierwszej ramki z Twoim crate'em.
- `expression` rozumie składnię C, nie Rusta — `expression v.len()` daje błąd. Wartości oglądaj przez `frame variable` i `p ZMIENNA`, elementy przez `frame variable v[1]`.
- Zrzut: `process save-core --style full PLIK` w trakcie sesji; analiza `rust-lldb -b -c PLIK ./program -o 'frame variable …'`. Systemowe zrzuty po awarii przechwytuje apport (`ulimit -c` = 0).

## Przepisy

Pliki `assets/stan.rs` (typy std) i `assets/panika.rs` (indeks poza zakresem w funkcji `pobierz`).

### 1. Zmienne w pułapce

```bash przepis
cp "$SKILL_DIR/assets/stan.rs" .
rustc --edition 2024 -g stan.rs -o stan
rust-lldb -b -o 'breakpoint set -f stan.rs -l 12' -o run -o 'frame variable imie opcja' -o 'p v' ./stan > out.txt 2>&1
grep -E '^\((alloc|core)' out.txt
# oczekiwane: (alloc::string::String) imie = "Ala"
# oczekiwane: (core::option::Option<u32>) opcja = Some(7)
# oczekiwane: (alloc::vec::Vec<int, alloc::alloc::Global>) size=3
```

### 2. Ramka, w której wystąpiła panika

```bash przepis
cp "$SKILL_DIR/assets/panika.rs" .
rustc --edition 2024 -g panika.rs -o panika
rust-lldb -b -o 'breakpoint set -r rust_begin_unwind' -o run -o bt ./panika > bt.txt 2>&1
grep -o 'panika::pobierz(v=size=2, i=5) at panika.rs:4' bt.txt
# oczekiwane: panika::pobierz(v=size=2, i=5) at panika.rs:4
```

### 3. Zapis i odczyt zrzutu core

```bash przepis
cp "$SKILL_DIR/assets/stan.rs" .
rustc --edition 2024 -g stan.rs -o stan
rust-lldb -b -o 'breakpoint set -f stan.rs -l 12' -o run -o 'process save-core --style full stan.core' ./stan > /dev/null 2>&1
rust-lldb -b -c stan.core -o 'frame variable imie' ./stan > core.txt 2>&1
grep '^(alloc::string::String) imie' core.txt
# oczekiwane: imie = "Ala"
```

## Jak czytać wynik

Wyjście trybu wsadowego zaczyna się od echa każdego polecenia poprzedzonego `(lldb)`, potem idzie odpowiedź. Wiersze zaczynające się od nawiasu z pełną nazwą typu (np. `(alloc::string::String)`) to właściwe wartości zmiennych — w skryptach filtruj właśnie je. Gdy program skończy się przed pułapką, zobaczysz `Process … exited with status`, a kolejne polecenia zgłoszą brak procesu: sprawdź wtedy numer wiersza pułapki i to, czy binarka ma symbole. Zapisuj wyjście do pliku i dopiero potem przeszukuj, zamiast przepuszczać je potokiem przez `grep -m1`, który zamyka potok i przerywa debuger sygnałem.

## Przydatne polecenia LLDB

| Polecenie | Działanie |
|---|---|
| `breakpoint set -f PLIK -l N`, `-n FUNKCJA`, `-r WZORZEC` | pułapki |
| `bt`, `frame select N`, `up`, `down` | stos |
| `frame variable [nazwy]`, `p ZMIENNA` | wartości z formaterami |
| `thread step-over`, `thread step-in`, `finish`, `continue` | krokowanie |
| `watchpoint set variable ZMIENNA` | zatrzymanie przy zmianie |

## Pliki paczki

- `assets/stan.rs` — program z `Vec`, `String`, `Option`, `HashMap`; sprawdź na nim formatery (przepisy 1 i 3).
- `assets/panika.rs` — panika w funkcji `pobierz`; wzór łapania paniki (przepis 2).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sesja czeka na wejście | brak `-b` | `-b -o … -o run` |
| pułapka na `vec!` zatrzymuje się w std | wiersz makra | pułapka na następnym wierszu |
| `called object type … is not a function` | `expression` parsuje C | `frame variable`, `p` |
| pułapka `-n __rustc::rust_begin_unwind` nie zatrzymuje | nazwa symbolu w LLDB | `-r rust_begin_unwind` |
| `process attach` odmowa | `ptrace_scope=1` | uruchom pod debugerem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rust-lldb` · danaco-id-0859 · plik `SKILL.md`

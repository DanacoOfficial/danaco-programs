---
name: rustc
description: "Kompiluje pojedyncze pliki i crate'y Rusta bez cargo (rustc 1.98.1, LLVM 22): edycje 2015–2024, optymalizacja, symbole debugowania, --emit asm, llvm-ir, mir i obj, testy jednego pliku (--test), wyjaśnienia kodów błędów (--explain), wydruk celów i konfiguracji (--print). Używaj zawsze, gdy trzeba skompilować jeden plik .rs, zobaczyć asembler albo LLVM IR funkcji, zrozumieć błąd E0xxx, sprawdzić, jakie cele są zainstalowane, albo gdy pada „skompiluj ten plik Rusta”, „co znaczy błąd E0382”, „pokaż asembler”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pośrednik rustup w bin/rustc); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0860
  program: rustc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.98.1"
---

# rustc — kompilator Rusta dla pojedynczych plików

rustc 1.98.1 (LLVM 22.1.8) z toolchainu `stable-x86_64-unknown-linux-gnu`; sysroot `/danaco-nexus/danaco-programs/kod/rust/rustup/toolchains/stable-x86_64-unknown-linux-gnu`. W projektach z `Cargo.toml` rustc woła cargo — wprost używaj go do jednego pliku, eksperymentu z kodem maszynowym albo diagnozy błędu.

## Kiedy rustc, a kiedy inny program

| Zadanie | Program |
|---|---|
| projekt z zależnościami, testami, profilami | `cargo` |
| jeden plik bez zależności, próba składni, asembler | **rustc** |
| lint jednego pliku | `clippy-driver` (argumenty jak rustc) |
| formatowanie | `rustfmt` |
| binarka dla starego glibc lub `.exe` | `cargo zigbuild`, `cargo xwin` (rustc sam nie ma linkera MSVC) |

## Zasady, które oszczędzają czas

- **Edycja domyślna to 2015.** Bez `--edition 2024` nowoczesny kod (`async fn`, `let … else`) daje mylące błędy składni. cargo zakłada 2024 w nowych projektach — rustc nie.
- `-O` (= `-C opt-level=2`) do pomiarów i asemblera; `-g` do debugera (`rust-gdb`, `rust-lldb`). Bez `-g` debuger nie pokaże zmiennych.
- Zależności z crates.io nie zadziałają — rustc nie ma menedżera pakietów. Gotową bibliotekę `.rlib` dołączysz przez `--extern nazwa=plik.rlib -L katalog`.
- Cele: `rustc --print target-list` zna 330 celów, ale biblioteka `std` jest tylko dla `x86_64-unknown-linux-gnu` i `x86_64-pc-windows-msvc`. Inny cel kończy się `error[E0463]: can't find crate for std`; MSVC kompiluje się do `--emit obj`, ale linkowanie wymaga `link.exe` (brak) — pełne `.exe` daje `cargo xwin`.
- Pliki wynikowe lądują w bieżącym katalogu (nazwa z pliku źródłowego) — podawaj `-o` i pracuj w `$TMPDIR`.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `--edition 2015\|2018\|2021\|2024` | edycja języka |
| `-O`, `-C opt-level=0..3\|s\|z`, `-g`, `-o PLIK` | optymalizacja, symbole, wynik |
| `--crate-type bin\|lib\|rlib\|cdylib\|staticlib` | rodzaj wyniku |
| `--emit asm\|llvm-ir\|mir\|obj\|metadata\|link` | co zapisać; `-C llvm-args=-x86-asm-syntax=intel` — składnia Intela |
| `--test` | binarka uruchamiająca testy `#[test]` z pliku |
| `--explain E0382` | opis błędu z przykładem złego i dobrego kodu |
| `--print sysroot\|cfg\|target-list\|crate-name` | informacje o kompilatorze |
| `--target TRÓJKA` | cel (zob. wyżej, które działają) |
| `-W`/`-A`/`-D LINT` | poziom ostrzeżeń, np. `-D warnings` |

## Przepisy

### 1. Edycja: ten sam plik w 2015 i 2024

```bash przepis
printf 'async fn f() -> u8 { 1 }\nfn main() { let _ = f(); println!("ok"); }\n' > edycja.rs
rustc edycja.rs 2>&1 | grep -m1 'error\[E0670\]' || true
rustc --edition 2024 edycja.rs -o edycja && ./edycja
# oczekiwane: async fn` is not permitted in Rust 2015
# oczekiwane: ok
```

### 2. Asembler jednej funkcji (składnia Intela)

`#[unsafe(no_mangle)]` zachowuje czytelną nazwę symbolu; bez niego funkcja biblioteki może w ogóle nie trafić do pliku `.s` (rustc generuje ją dopiero w crate, który jej używa).

```bash przepis
printf '#[unsafe(no_mangle)]\npub fn dodaj(a: u64, b: u64) -> u64 { a + b }\n' > f.rs
rustc --edition 2024 --crate-type lib -C opt-level=3 --emit asm -C llvm-args=-x86-asm-syntax=intel -o f.s f.rs
grep -A3 '^dodaj:' f.s
# oczekiwane: lea	rax, [rdi + rsi]
```

### 3. Testy w jednym pliku i wyjaśnienie błędu

```bash przepis
printf '#[test]\nfn suma() { assert_eq!(2 + 2, 4); }\n' > t.rs
rustc --edition 2024 --test t.rs -o t && ./t | grep 'test result'
rustc --explain E0382 | head -1
# oczekiwane: test result: ok. 1 passed
# oczekiwane: A variable was used after its contents have been moved elsewhere.
```

### 4. Jakie cele naprawdę działają

```bash przepis
printf 'fn main() {}\n' > m.rs
rustc --edition 2024 --target aarch64-unknown-linux-gnu m.rs 2>&1 | grep -m1 E0463 || true
rustc --edition 2024 --target x86_64-pc-windows-msvc --emit obj -o m.obj m.rs && file m.obj
# oczekiwane: can't find crate for `std`
# oczekiwane: x86-64 COFF object file
```

### 5. LLVM IR do porównania optymalizacji

```bash
rustc --edition 2024 --crate-type lib -O --emit llvm-ir -o f.ll f.rs && grep '^define' f.ll
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error[E0670]: async fn is not permitted in Rust 2015` | domyślna edycja 2015 | `--edition 2024` |
| pusty plik `.s` dla biblioteki | funkcja nie została wygenerowana w tym crate | `#[unsafe(no_mangle)]`, `--crate-type cdylib` albo użycie funkcji w `main` |
| `linker link.exe not found` | cel MSVC bez linkera Microsoftu | `cargo xwin build` |
| `can't find crate for std` przy `--target` | brak rust-std celu | tylko dwa cele zainstalowane; cel dodaje administrator |
| `error[E0463]: can't find crate for serde` | rustc nie pobiera zależności | projekt cargo |
| debuger nie widzi zmiennych | brak `-g` | `rustc -g` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rustc` · danaco-id-0860 · plik `SKILL.md`

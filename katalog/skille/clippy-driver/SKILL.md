---
name: clippy-driver
description: "Lintuje pojedynczy plik .rs regułami Clippy 0.1.98 bez Cargo.toml — przyjmuje te same argumenty co rustc (edycja, typ crate'a, --emit, -D/-W/-A). Używaj, gdy trzeba sprawdzić jeden plik Rusta, skrypt albo fragment kodu poza projektem cargo, gdy system budowy nie jest cargo (make, Bazel, własny skrypt), albo gdy pada „przepuść ten plik przez clippy”. W projektach z Cargo.toml używaj cargo clippy (paczka cargo-clippy)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pośrednik rustup w bin/clippy-driver); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0669
  program: clippy-driver
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.1.98"
---

# clippy-driver — Clippy dla pojedynczego pliku

`clippy-driver` to rustc z wpiętymi lintami Clippy. `cargo clippy` woła go pod spodem dla każdego crate'a; wprost uruchamiasz go tylko dla plików bez projektu. `clippy-driver --rustc --version` pokazuje wbudowany kompilator (rustc 1.98.1).

## Kiedy clippy-driver, a kiedy inny program

| Zadanie | Program |
|---|---|
| projekt z `Cargo.toml` | `cargo clippy` |
| jeden plik, skrypt, przykład z dokumentacji | **clippy-driver** |
| inny system budowy wołający rustc | **clippy-driver** w miejsce `rustc` |
| sama kompilacja | `rustc` |

## Zasady

- Podawaj `--edition 2024` — domyślna jest 2015, jak w rustc.
- Do samego lintu używaj `--emit=metadata -o PLIK.rmeta`: bez tego clippy-driver buduje pełną binarkę i zostawia ją w bieżącym katalogu (nazwa z pliku źródłowego).
- Kod wyjścia: 0 przy samych ostrzeżeniach, 1 przy błędzie (lint `deny` albo `-D`). Lint `clippy::eq_op` jest domyślnie błędem.
- Poziomy jak w rustc: `-D warnings`, `-W clippy::pedantic`, `-A clippy::nazwa`, `-D clippy::len_zero`.
- Zależności z crates.io nie są dostępne — plik używający zewnętrznych crate'ów sprawdzaj w projekcie przez `cargo clippy`.

## Przepisy

### 1. Ostrzeżenie Clippy w pliku bez projektu

```bash przepis
# opcja-spoza-pomocy: --edition — rustc --help (clippy-driver przyjmuje argumenty rustc)
# opcja-spoza-pomocy: --emit — rustc --help
# opcja-spoza-pomocy: --crate-type — rustc --help
printf 'fn main() {\n    let v: Vec<u8> = Vec::new();\n    if v.len() == 0 { println!("pusty"); }\n}\n' > dwa.rs
clippy-driver --edition 2024 --emit=metadata -o dwa.rmeta dwa.rs 2>&1 | grep '^warning: length'
ls dwa*
# oczekiwane: warning: length comparison to zero
# oczekiwane: dwa.rmeta
```

### 2. Kontrola: ostrzeżenie jako błąd

```bash przepis
# opcja-spoza-pomocy: --edition — rustc --help (clippy-driver przyjmuje argumenty rustc)
# opcja-spoza-pomocy: --emit — rustc --help
# opcja-spoza-pomocy: --crate-type — rustc --help
printf 'fn main() {\n    let v: Vec<u8> = Vec::new();\n    if v.len() == 0 { println!("pusty"); }\n}\n' > dwa.rs
clippy-driver --edition 2024 --emit=metadata -o dwa.rmeta -D warnings dwa.rs >/dev/null 2>&1 || echo "kod $?"
# oczekiwane: kod 1
```

### 3. Lint domyślnie blokujący i grupa pedantic

```bash przepis
# opcja-spoza-pomocy: --edition — rustc --help (clippy-driver przyjmuje argumenty rustc)
# opcja-spoza-pomocy: --emit — rustc --help
# opcja-spoza-pomocy: --crate-type — rustc --help
printf 'fn main() { let x = 5; if x == x { println!("tak"); } }\n' > jeden.rs
clippy-driver --edition 2024 --emit=metadata -o jeden.rmeta jeden.rs > l1.txt 2>&1 || true
grep -m1 '^error' l1.txt
printf 'pub fn f(x: u64) -> u32 { x as u32 }\n' > p.rs
clippy-driver --edition 2024 --crate-type lib --emit=metadata -o p.rmeta -W clippy::pedantic p.rs > l2.txt 2>&1
grep -m1 'casting' l2.txt
# oczekiwane: error: equal expressions as operands to `==`
# oczekiwane: casting `u64` to `u32` may truncate the value
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w katalogu pojawia się binarka | brak `--emit=metadata -o` | dodaj obie opcje |
| błędy składni nowoczesnego kodu | edycja 2015 | `--edition 2024` |
| `can't find crate for …` | zależność zewnętrzna | projekt cargo i `cargo clippy` |
| `clippy-driver` w projekcie daje inne wyniki niż CI | brak cech i celów z cargo | w projekcie tylko `cargo clippy` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clippy-driver` · danaco-id-0669 · plik `SKILL.md`

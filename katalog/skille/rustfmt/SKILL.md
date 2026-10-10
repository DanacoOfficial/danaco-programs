---
name: rustfmt
description: "Formatuje pliki Rusta według oficjalnego stylu i rustfmt.toml (rustfmt 1.9.0): wskazane pliki razem z modułami, które deklarują, kod ze standardowego wejścia (--emit stdout), tryb kontroli --check z kodem 1 przy różnicach, podgląd obowiązującej konfiguracji. Używaj, gdy trzeba sformatować pojedynczy plik .rs albo fragment kodu Rusta, sprawdzić format pliku bez zapisu, ustawić max_width w rustfmt.toml albo zrozumieć, czemu opcja konfiguracji jest ignorowana. Cały projekt cargo formatuje cargo fmt (paczka cargo-fmt)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pośrednik rustup w bin/rustfmt); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0862
  program: rustfmt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.9.0"
---

# rustfmt — formatowanie plików Rusta

rustfmt 1.9.0-stable z toolchainu 1.98.1. Formatuje pliki w miejscu albo wypisuje wynik; w projekcie cargo używaj `cargo fmt`, które przekazuje rustfmt wszystkie pliki crate'a i edycję z `Cargo.toml`.

## Kiedy rustfmt, a kiedy inny program

| Zadanie | Program |
|---|---|
| cały crate lub workspace | `cargo fmt` (paczka `cargo-fmt`) |
| jeden plik, fragment ze stdin, plik spoza projektu | **rustfmt** |
| pliki `Cargo.toml` i inne TOML | `taplo fmt` |
| styl i idiomy (nie układ tekstu) | `cargo clippy` |

## Zasady

- **Bez `--check` plik jest nadpisywany w miejscu.** W przeglądzie i CI zawsze `--check` (kod 1 przy różnicach, diff na stdout).
- **Edycja domyślna 2015.** Kod z `async`, `let … else` itp. bez `--edition 2024` kończy się błędem parsowania (`async blocks are only allowed in Rust 2018 or later`). Edycję możesz też wpisać do `rustfmt.toml` (`edition = "2024"`).
- rustfmt formatuje także pliki modułów zadeklarowanych w podanym pliku (`mod m;` → `m.rs`) — zmiana obejmuje więcej plików niż jeden.
- `rustfmt.toml` (albo `.rustfmt.toml`) szukany jest od katalogu pliku w górę. Opcje niestabilne (`imports_granularity`, `group_imports`, `wrap_comments`) na kanale stable są pomijane z ostrzeżeniem `unstable features are only available in nightly channel` — kod wyjścia się nie zmienia.
- `--print-config current PLIK` pokazuje konfigurację, która naprawdę obowiązuje dla pliku.

## Przepisy

### 1. Kontrola bez zapisu i formatowanie modułów

```bash przepis
printf 'fn dodaj(a:i32,b:i32)->i32{a+b}\nmod m;\nfn main(){println!("{}",dodaj(1,m::x()));}\n' > z.rs
printf 'pub fn x( )->i32{1}\n' > m.rs
rustfmt --edition 2024 --check z.rs >/dev/null || echo "kod $?"
rustfmt --edition 2024 z.rs && rustfmt --edition 2024 --check z.rs && echo czysto
cat m.rs
# oczekiwane: kod 1
# oczekiwane: czysto
# oczekiwane: pub fn x() -> i32 {
```

### 2. Fragment ze standardowego wejścia

```bash przepis
echo 'fn f(x:u8)->u8{x+1}' | rustfmt --edition 2024 --emit stdout
# oczekiwane: fn f(x: u8) -> u8 {
```

### 3. Konfiguracja projektu i opcja niestabilna

```bash przepis
printf 'max_width = 60\nedition = "2024"\nimports_granularity = "Crate"\n' > rustfmt.toml
printf 'fn main() {}\n' > a.rs
rustfmt --print-config current a.rs 2>/dev/null | grep -E '^(max_width|edition) '
rustfmt --check a.rs 2>&1 | grep -m1 'unstable features'
# oczekiwane: max_width = 60
# oczekiwane: edition = "2024"
# oczekiwane: unstable features are only available in nightly channel
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `expected identifier, found …`, `only allowed in Rust 2018 or later` | edycja 2015 | `--edition 2024` lub `edition` w `rustfmt.toml` |
| zmieniły się pliki, których nie podano | formatowanie modułów `mod x;` | to zamierzone; sprawdź `git diff --stat` |
| opcja z `rustfmt.toml` nie działa | opcja niestabilna | pomiń albo uzgodnij styl bez niej (brak nightly) |
| CI przepuszcza nieformatowany kod | brak `--check` | `rustfmt --check` / `cargo fmt --check` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rustfmt` · danaco-id-0862 · plik `SKILL.md`

---
name: cargo-machete
description: "Wykrywa nieużywane zależności w Cargo.toml przez szybkie przeszukanie źródeł bez kompilacji (cargo-machete 0.9.2, cargo machete): kod 1 przy znalezisku, --fix usuwa wpisy, --with-metadata dokładniej rozpoznaje nazwy, wyjątki w [package.metadata.cargo-machete]. Używaj przy porządkach w zależnościach projektu Rust, przed wydaniem, w kontroli CI, przy „usuń nieużywane crate'y”, „czemu build ciągnie tyle zależności”, „odchudź Cargo.toml”. Podatności, zakazane crate'y i duplikaty wersji sprawdzają cargo deny i cargo audit; martwy kod w Go — deadcode."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo machete (nakładka bin/cargo-machete); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0656
  program: cargo-machete
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.9.2"
---

# cargo-machete — nieużywane zależności Rust

cargo-machete 0.9.2 szuka w plikach `.rs` nazw zależności z `Cargo.toml` (tekstowo, jak `rg`), więc działa w ułamku sekundy i bez kompilacji — ale może się mylić. Przeszukuje wszystkie crate'y pod bieżącym katalogiem.

## Kiedy cargo machete, a kiedy inny program

| Pytanie | Program |
|---|---|
| które zależności z `Cargo.toml` nie są używane | **cargo machete** |
| zakazane crate'y, duplikaty wersji, źródła | `cargo deny` |
| znane podatności w `Cargo.lock` | `cargo audit` |
| kto ciągnie daną zależność | `cargo tree -i NAZWA` |
| martwy kod (funkcje) w Rust | ostrzeżenia `dead_code` z `cargo check`/`cargo clippy` |

## Kod wyjścia i opcje

| Element | Znaczenie |
|---|---|
| kod 0 | brak nieużywanych zależności |
| kod 1 | **znaleziono** nieużywane zależności (wynik, nie awaria) |
| `--fix` | usuwa znalezione wpisy z `Cargo.toml` bez pytania |
| `--with-metadata` | czyta `cargo metadata`, rozpoznaje zmienione nazwy pakietów (`package = …`); może zmienić `Cargo.lock` |
| `--skip-target-dir` | pomija katalogi `target/` |
| `[package.metadata.cargo-machete] ignored = ["nazwa"]` | trwały wyjątek dla fałszywego alarmu |

## Fałszywe alarmy

machete nie widzi użycia, gdy crate jest potrzebny tylko przez makro innego crate'a, tylko w `build.rs`, tylko jako cecha (`features`) dla innej zależności albo gdy nazwa w kodzie różni się od nazwy pakietu. Takie przypadki wpisz do `ignored` z komentarzem, a po każdym `--fix` zbuduj i przetestuj projekt.

## Przepisy

### 1. Wykrycie nieużywanej zależności (kod 1)

```bash przepis
cargo new --vcs none -q --lib pomoc && cargo new --vcs none -q app && cd app
cargo add -q --path ../pomoc
cargo machete > wynik.txt 2>&1 || echo "kod $?"
grep -A1 'app -- ./Cargo.toml' wynik.txt
# oczekiwane: kod 1
# oczekiwane: pomoc
```

### 2. Automatyczne usunięcie i kontrola budowy

```bash przepis
cargo new --vcs none -q --lib pomoc && cargo new --vcs none -q app && cd app
cargo add -q --path ../pomoc
cargo machete --fix >/dev/null 2>&1 || true
grep -c pomoc Cargo.toml || true
cargo build -q -j 2 && echo "buduje się"
# oczekiwane: 0
# oczekiwane: buduje się
```

### 3. Wyjątek dla fałszywego alarmu

```bash przepis
cargo new --vcs none -q --lib pomoc && cargo new --vcs none -q app && cd app
cargo add -q --path ../pomoc
printf '\n[package.metadata.cargo-machete]\nignored = ["pomoc"]\n' >> Cargo.toml
cargo machete 2>&1 | grep "didn't find any unused"
# oczekiwane: didn't find any unused dependencies
```

## Kontrola w CI

```bash
cargo machete && cargo deny check
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt CI „pada” na machete | kod 1 = znalezisko | popraw `Cargo.toml` albo dodaj `ignored` |
| po `--fix` błąd kompilacji | fałszywy alarm (makro, `build.rs`, cecha) | przywróć wpis i dodaj do `ignored` |
| machete przeszukuje `target/` i inne projekty | działa rekurencyjnie od bieżącego katalogu | uruchamiaj w korzeniu projektu, `--skip-target-dir` |
| zgłasza crate używany pod inną nazwą | dopasowanie tekstowe | `--with-metadata` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-machete` · danaco-id-0656 · plik `SKILL.md`

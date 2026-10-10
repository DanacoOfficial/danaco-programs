---
name: cargo-expand
description: "Pokazuje kod Rusta po rozwinięciu makr (cargo-expand 1.0.126, cargo expand): derive (Debug, Clone, Serialize), macro_rules!, makra proceduralne i atrybutowe — dla całego crate'a, jednego modułu albo elementu, z formatowaniem rustfmt. Używaj, gdy trzeba zobaczyć, co naprawdę generuje #[derive] albo makro, zrozumieć błąd kompilacji wskazujący wnętrze makra, sprawdzić kod z #[cfg(test)] albo cech (features), a także gdy wymaga go flutter_rust_bridge_codegen. Zwykła kompilacja i testy to cargo build i cargo test; podgląd typów w edytorze daje rust-analyzer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie jako cargo expand (nakładka bin/cargo-expand, działa na toolchainie stable); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0653
  program: cargo-expand
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.0.126"
---

# cargo-expand — kod po rozwinięciu makr

cargo-expand 1.0.126 kompiluje crate z opcją rozwijania makr i wypisuje wynik sformatowany przez rustfmt. Działa na toolchainie stable serwera (nakładka ustawia `RUSTUP_HOME`); nie trzeba nightly.

## Kiedy cargo expand, a kiedy inny program

| Zadanie | Program |
|---|---|
| co generuje `#[derive]`, `macro_rules!`, makro proceduralne | **cargo expand** |
| błąd „in this macro invocation” | **cargo expand** na module z błędem |
| typy i podpowiedzi bez rozwijania | `rust-analyzer` |
| kompilacja i testy | `cargo build`, `cargo test` |
| most Flutter–Rust | `flutter_rust_bridge_codegen` (używa cargo expand pod spodem) |

## Zawężanie wyniku

Pełne rozwinięcie crate'a bywa bardzo długie (prelude, każdy derive). Zawężaj:

| Wywołanie | Zakres |
|---|---|
| `cargo expand --lib` / `--bin NAZWA` | jeden cel |
| `cargo expand --lib modul::podmodul` | moduł |
| `cargo expand --lib nazwa_funkcji` | jeden element (ścieżka jako argument pozycyjny — opcji `--item` nie ma) |
| `cargo expand --lib --tests` | z kodem `#[cfg(test)]` |
| `cargo expand -F cecha` / `--all-features` | z cechami |
| `--ugly` | bez rustfmt (gdy rustfmt nie radzi sobie z wynikiem) |
| `--theme none` / `--color never` | czysty tekst bez kolorów |

Rozwinięcie wymaga, żeby crate się kompilował poza makrem — błędy w innym miejscu zatrzymują wynik.

## Przepisy

Plik `assets/faktura-lib.rs` zawiera strukturę z `#[derive(Debug, Clone, PartialEq)]`, makro `macro_rules!` i test.

### 1. Co generuje derive

```bash przepis
cargo new --vcs none -q --lib ex && cd ex
cp "$SKILL_DIR/assets/faktura-lib.rs" src/lib.rs
cargo expand --lib --color never 2>/dev/null > rozwiniete.rs
grep -E 'impl ::core::(fmt::Debug|clone::Clone) for Faktura' rozwiniete.rs
# oczekiwane: impl ::core::fmt::Debug for Faktura
# oczekiwane: impl ::core::clone::Clone for Faktura
```

### 2. Jeden element: rozwinięte macro_rules!

```bash przepis
cargo new --vcs none -q --lib ex && cd ex
cp "$SKILL_DIR/assets/faktura-lib.rs" src/lib.rs
cargo expand --lib --color never podwojona_kwota 2>/dev/null
# oczekiwane: 21 * 2
```

### 3. Kod testów widoczny tylko z --tests

```bash przepis
cargo new --vcs none -q --lib ex && cd ex
cp "$SKILL_DIR/assets/faktura-lib.rs" src/lib.rs
cargo expand --lib --color never 2>/dev/null | grep -c 'fn porownanie' || true
cargo expand --lib --tests --color never 2>/dev/null | grep -c 'fn porownanie'
# oczekiwane: 0
# oczekiwane: 1
```

## Pliki paczki

- `assets/faktura-lib.rs` — biblioteka z derive, `macro_rules!` i testem; użyj jej, by szybko zobaczyć różnice między zakresami rozwijania.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unexpected argument '--item'` | brak takiej opcji | ścieżka elementu jako argument pozycyjny |
| wynik zawiera kody kolorów | potok do pliku z `--color auto` | `--color never` |
| brak rozwinięcia, tylko błąd kompilacji | błąd poza makrem | najpierw `cargo check` |
| kod z `#[cfg(test)]` nie pojawia się | domyślnie bez testów | `--tests` |
| `Permission denied` w rejestrze cargo | `CARGO_HOME` programów | `CARGO_HOME=/danaco-nexus/danaco-cache/konta/$USER/cargo` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-expand` · danaco-id-0653 · plik `SKILL.md`

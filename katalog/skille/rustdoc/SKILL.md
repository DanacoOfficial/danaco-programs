---
name: rustdoc
description: "Generuje dokumentację HTML z komentarzy /// i //! oraz uruchamia przykłady z dokumentacji jako testy (rustdoc 1.98.1). Używaj, gdy trzeba zbudować dokumentację pojedynczego pliku lub crate'a bez cargo, sprawdzić, czy przykłady w komentarzach się kompilują i przechodzą, dołączyć elementy prywatne do dokumentacji wewnętrznej albo zdiagnozować błąd E0463 w doctestach — także przy „wygeneruj dokumentację API Rusta” i „doctesty nie przechodzą”. W projekcie cargo to samo robią cargo doc i cargo test --doc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (pośrednik rustup w bin/rustdoc); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0861
  program: rustdoc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.98.1"
---

# rustdoc — dokumentacja i doctesty Rusta

rustdoc 1.98.1 z toolchainu stable. Czyta komentarze `///` (element) i `//!` (moduł, crate), tworzy statyczny HTML i potrafi skompilować oraz uruchomić bloki kodu z dokumentacji jako testy. W projektach cargo nie wołaj go wprost: `cargo doc --no-deps` i `cargo test --doc` same podają nazwę crate'a, edycję i zależności.

## Kiedy rustdoc, a kiedy inny program

| Zadanie | Program |
|---|---|
| dokumentacja projektu cargo | `cargo doc --no-deps` |
| doctesty projektu cargo | `cargo test --doc` |
| dokumentacja lub doctesty jednego pliku bez cargo | **rustdoc** |
| dokumentacja std offline | `rustup doc --path` |

## Zasady

- Podawaj `--edition 2024` (domyślna 2015) i `--crate-name` — bez nazwy crate'a przykłady odwołujące się do `nazwa::funkcja` się nie skompilują.
- **Doctest widzi crate jako zewnętrzną bibliotekę.** `rustdoc --test plik.rs` sam go nie kompiluje: najpierw `rustc --crate-type lib` (powstaje `libnazwa.rlib`), potem `rustdoc --test -L .` — inaczej `error[E0463]: can't find crate for nazwa`.
- Elementy prywatne są pomijane; do dokumentacji wewnętrznej dodaj `--document-private-items`.
- `--show-coverage` i wszystkie opcje `-Z` wymagają kompilatora nightly — na serwerze jest tylko stable (`the option Z is only accepted on the nightly compiler`).
- Wynik HTML trafia do `-o KATALOG` (domyślnie `./doc`); podglądu w przeglądarce na serwerze nie ma — sprawdzaj pliki albo pobierz katalog.

## Przepisy

Plik `assets/faktury.rs` to mała biblioteka z komentarzem crate'a, funkcją publiczną z przykładem i funkcją prywatną.

### 1. Dokumentacja HTML pliku

```bash przepis
cp "$SKILL_DIR/assets/faktury.rs" .
rustdoc --edition 2024 --crate-name faktury -o dok faktury.rs
ls dok/faktury/
# oczekiwane: fn.brutto.html
```

### 2. Doctesty: najpierw biblioteka, potem test

```bash przepis
cp "$SKILL_DIR/assets/faktury.rs" .
rustdoc --edition 2024 --crate-name faktury --test faktury.rs >/dev/null 2>&1 || echo "bez rlib: błąd"
rustc --edition 2024 --crate-type lib -A dead_code faktury.rs
rustdoc --edition 2024 --crate-name faktury --test -L . faktury.rs | grep 'test result'
# oczekiwane: bez rlib: błąd
# oczekiwane: test result: ok. 1 passed
```

### 3. Dokumentacja wewnętrzna z elementami prywatnymi

```bash przepis
cp "$SKILL_DIR/assets/faktury.rs" .
rustdoc --edition 2024 --crate-name faktury -o pub faktury.rs
rustdoc --edition 2024 --crate-name faktury --document-private-items -o wew faktury.rs
ls pub/faktury | grep -c prywatna || true
ls wew/faktury | grep prywatna
# oczekiwane: fn.prywatna.html
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error[E0463]: can't find crate for faktury` w `--test` | brak skompilowanej biblioteki | `rustc --crate-type lib` + `rustdoc --test -L .` albo `cargo test --doc` |
| przykład z `async` lub `let … else` nie kompiluje się | edycja 2015 | `--edition 2024` przy generowaniu i przy `--test` |
| brak funkcji w dokumentacji | element niepubliczny | `--document-private-items` |
| `option Z is only accepted on the nightly compiler` | opcja niestabilna | brak nightly na serwerze — pomiń |

## Pliki paczki

- `assets/faktury.rs` — biblioteka z przykładem w komentarzu `///`; kopiuj ją do przepisów i do szybkiej próby, czy doctesty działają.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rustdoc` · danaco-id-0861 · plik `SKILL.md`

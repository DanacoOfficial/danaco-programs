---
skill: flutter-rust-bridge-codegen
danaco-id: danaco-id-0941
program: flutter_rust_bridge_codegen
plik: references/diagnoza.md
temat: "Komunikaty generatora, kolejność diagnozy i praca w CI"
---
# Diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `generate` zgłasza błąd, kończy się kodem 0 bez efektu albo wynik różni się
między maszynami.

## Kolejność sprawdzania

1. `flutter_rust_bridge_codegen --version` i `grep flutter_rust_bridge Cargo.toml` — ta sama wersja (`=2.13.0`).
2. `grep -n 'mod ' src/lib.rs` — jest `mod frb_generated;` i moduł z funkcjami (`pub mod api;`).
3. `--rust-input` wskazuje ten moduł (`crate::api`), nie `crate::lib`.
4. `--dart-output` leży w pakiecie z `pubspec.yaml`.
5. `scripts/sprawdz-most.sh KATALOG` — czy każda funkcja `pub fn` jest w `frb_generated.rs`.
6. `generate -v` (opcja globalna `--verbose`) pokazuje komunikaty debug.

## Komunikaty

| Komunikat | Znaczenie |
|---|---|
| `Has .fvmrc but no fvm binary` | informacja; fvm niepotrzebny |
| `Auto upgrade Dart dependency` / `Fail to auto_upgrade` | próba `flutter pub add` nieudana; dopisz zależności ręcznie |
| `flutter_rust_bridge not found in Cargo.toml dependencies` | brak zależności w crate; `cargo add flutter_rust_bridge@=2.13.0` |
| `enable_lifetime: true may need to be set` | typ z czasem życia; ustaw w konfiguracji `enable_lifetime: true` |
| `MissingDep: Please add freezed` | dodaj freezed do pakietu Dart |
| `Fail to detect dart package` | brak `pubspec.yaml` nad katalogiem wyjścia |
| `Permission denied` w katalogu cargo | wywołanie z pominięciem nakładki; `CARGO_HOME` konta |

## CI

Generuj w CI i sprawdź dryf: `flutter_rust_bridge_codegen generate && git diff --exit-code`. Zapisz wersje
generatora, Fluttera i `flutter_rust_bridge` w jednym miejscu, bo wygenerowany kod zależy od wszystkich trzech.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter-rust-bridge-codegen` · danaco-id-0941 · plik `references/diagnoza.md`

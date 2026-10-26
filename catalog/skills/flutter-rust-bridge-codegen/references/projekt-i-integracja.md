---
skill: flutter-rust-bridge-codegen
danaco-id: danaco-id-0941
program: flutter_rust_bridge_codegen
plik: references/projekt-i-integracja.md
temat: "Polecenia create i integrate, plik flutter_rust_bridge.yaml, struktura projektu i budowa biblioteki"
---
# Projekt i integracja

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zakładasz nowy projekt Flutter z Rustem, dodajesz Rust do istniejącej
aplikacji albo konfigurujesz `generate` plikiem.

## Nowy projekt

```bash
flutter_rust_bridge_codegen create aplikacja --template app
```

Szablony: `app` (aplikacja) i `plugin` (wtyczka). Wynik (15 s): projekt Flutter z katalogiem `rust/`
(crate z `src/api/simple.rs` i funkcją `greet`), `rust_builder/` z cargokit do budowy bibliotek dla
platform, `lib/src/rust/` z kodem Dart, `flutter_rust_bridge.yaml` z konfiguracją:

```yaml
rust_input: crate::api
rust_root: rust/
dart_output: lib/src/rust
```

Po zmianie funkcji w `rust/src/api/` uruchom w katalogu projektu samo `flutter_rust_bridge_codegen generate`
(12 s); polecenie czyta ten plik. Opcja `--watch` generuje ponownie po zapisie pliku.

## Istniejąca aplikacja

`flutter_rust_bridge_codegen integrate` dodaje do bieżącego projektu Flutter katalog `rust/`,
`rust_builder/` i konfigurację. Uruchamiaj w czystym stanie repozytorium, żeby zmiany można było przejrzeć.

## Pola konfiguracji

| Pole | Znaczenie |
|---|---|
| `rust_input` | moduły z funkcjami mostu (`crate::api`, wiele po przecinku) |
| `rust_root` | katalog crate |
| `dart_output` | katalog kodu Dart (musi leżeć w pakiecie z `pubspec.yaml`) |
| `rust_output` | plik `frb_generated.rs` (domyślnie w `src/`) |
| `c_output` | nagłówek C dla iOS |
| `dart_entrypoint_class_name` | klasa startowa, domyślnie `RustLib` |

Pełna lista opcji: `flutter_rust_bridge_codegen generate --help`.

## Budowa biblioteki

```bash
cd rust
cargo build --release -j 2
```

Na serwerze powstaje `target/release/lib<nazwa>.so` (21 s po pobraniu crate'ów). Biblioteki dla Androida i iOS
buduje cargokit z poziomu `flutter build`, co wymaga celów `aarch64-linux-android` itd. Na tym serwerze zainstalowane są
tylko `x86_64-unknown-linux-gnu` i `x86_64-pc-windows-msvc`, więc pełna budowa mobilna odbywa się poza serwerem.

## Podział odpowiedzialności

Logikę biznesową pisz w Rust, a w Darcie zostaw warstwę prezentacji. Dzięki temu rdzeń możesz testować
bez emulatora, a granica między językami pozostaje wąska i czytelna: kilka funkcji z prostymi typami
zamiast wielu drobnych wywołań.

## Test logiki Rust

Funkcje z `api` testuj zwykłym `cargo test` w crate, bez Fluttera. Most sprawdzaj
`scripts/sprawdz-most.sh`, a wywołanie z Darta — testem integracyjnym w aplikacji na urządzeniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter-rust-bridge-codegen` · danaco-id-0941 · plik `references/projekt-i-integracja.md`

---
name: flutter-rust-bridge-codegen
description: "flutter_rust_bridge_codegen 2.13.0 generuje wiązania Dart i Rust dla aplikacji Flutter z rdzeniem w Rust: generate tworzy kod mostu z funkcji pub fn, create zakłada projekt Flutter z Rustem, integrate dodaje Rust do istniejącej aplikacji. Używaj zawsze, gdy funkcje Rust mają być wywoływane z Darta, gdy trzeba wydajny rdzeń w aplikacji mobilnej, gdy most jest pusty albo generate zgłasza MissingDep, freezed lub błąd auto_upgrade. Sam kod Rust bez Fluttera buduje cargo, a aplikację Flutter flutter."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0941
  program: flutter_rust_bridge_codegen
  dziedzina: mobilne
  plik: SKILL.md
  wersja-programu: "2.13.0"
---

# flutter-rust-bridge-codegen

`flutter_rust_bridge_codegen` czyta funkcje `pub fn` z modułu Rust i generuje kod mostu po obu stronach:
`frb_generated.rs` w crate oraz klasy Dart z wywołaniami. Dzięki temu aplikacja Flutter woła Rust jak
zwykłą funkcję Darta, bez ręcznego FFI. Poniżej decyzje, które trzeba podjąć przed pierwszym
`generate`, i objawy typowych błędów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `flutter_rust_bridge_codegen` → `/danaco-nexus/danaco-programs/bin/flutter_rust_bridge_codegen`, wersja 2.13.0 |
| podpolecenia | `generate`, `create`, `integrate`, `build-web` |
| `cargo-expand` | `/danaco-nexus/danaco-programs/bin/cargo-expand` jest na serwerze, `generate` nie próbuje go instalować |
| pamięci | `CARGO_HOME` i pamięć pub w pamięci konta; pierwsze `create` i `cargo build` pobierają zależności (sieć) |
| czas | `generate` 4 s (mały crate), `create` 15 s, `cargo build --release` 21 s po pobraniu crate'ów |
| `build-web` | działa (próba 2026-10-12: projekt z `create`, 11 s po pobraniu crate'ów, `web/pkg` z plikiem `.wasm`); wymaga toolchainu nightly z `rust-src` i celem wasm32 (zainstalowany we wspólnym rustup) oraz `wasm-pack` (przy pierwszym uruchomieniu instaluje się do `cargo/bin` konta); uruchamiaj w pakiecie z `pubspec.yaml` i zależnością `flutter_rust_bridge` (projekt z `create`), w samym szkielecie z `nowy-most.sh` kończy się błędem o brakującym pakiecie |
| komunikat `Has .fvmrc but no fvm binary` | informacyjny, fvm nie jest potrzebny |
| komunikat `Fail to auto_upgrade` | informacyjny: `flutter pub add` nie ma zapisu we wspólnej instalacji, dodaj zależności ręcznie |

## Układ projektu i wymagane zależności

1. Crate Rust: `Cargo.toml` z `flutter_rust_bridge = "=2.13.0"` (ta sama wersja co generator) i
   `crate-type = ["cdylib", "staticlib", "rlib"]`.
2. `src/lib.rs`: `mod frb_generated;` oraz `pub mod api;` — funkcje mostu muszą leżeć w osobnym
   module, nie w `lib.rs`.
3. Pakiet Dart nad katalogiem `--dart-output` (z `pubspec.yaml`).
4. Dla enumów z danymi i struktur niemutowalnych: `freezed_annotation` i `freezed` w Darcie.

Skrypt `scripts/nowy-most.sh` buduje taki szkielet w jednym wywołaniu; `scripts/sprawdz-most.sh` wykrywa
most pusty (kod 0, ale bez funkcji) przez porównanie `pub fn` z wygenerowanym kodem.

## Przepisy

### Wersja i podpolecenia

```bash przepis
flutter_rust_bridge_codegen --version
flutter_rust_bridge_codegen --help | grep -oE '^  (generate|create|integrate|build-web)' | tr -d ' ' | tr '\n' ' '
# oczekiwane: flutter_rust_bridge_codegen 2.13.0
# oczekiwane: generate create integrate build-web
```

### Most dla małego crate, od zera

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/nowy-most.sh" most > nowy.txt 2>&1
grep -c 'pub fn' most/src/api.rs
bash "$SKILL_DIR/scripts/sprawdz-most.sh" most
# oczekiwane: 2
# oczekiwane: most: 2 z 2 funkcji jest w moście
```

### Pusty most przy kodzie 0 (funkcje w lib.rs)

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/nowy-most.sh" most > nowy.txt 2>&1
printf 'mod frb_generated;\npub fn osierocona(a: i32) -> i32 { a }\n' > most/src/lib.rs
flutter_rust_bridge_codegen generate --rust-input crate::lib --rust-root most \
  --dart-output most/dart/lib/src/rust --no-build-runner --no-dart-format > pusty.txt 2>&1 && echo "kod=0"
grep -c 'osierocona' most/src/frb_generated.rs || true
# oczekiwane: kod=0
# oczekiwane: 0
```

### Nowy projekt Flutter z Rustem

```bash przepis
# limit: 600
flutter_rust_bridge_codegen create aplikacja --template app > create.txt 2>&1
cat aplikacja/flutter_rust_bridge.yaml
ls aplikacja/rust/src/api
# oczekiwane: rust_input: crate::api
# oczekiwane: dart_output: lib/src/rust
# oczekiwane: simple.rs
```

### Budowa biblioteki dla Fluttera

```bash przepis
# limit: 900
bash "$SKILL_DIR/scripts/nowy-most.sh" most > nowy.txt 2>&1
(cd most && nice -n 10 timeout 600 cargo build --release -j 2 2>&1 | grep -o 'Finished `release` profile')
ls most/target/release/libmost.so
# oczekiwane: Finished `release` profile
# oczekiwane: libmost.so
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `generate` kończy kodem 0, most pusty | funkcje w `lib.rs` albo zły `--rust-input` | moduł `api` i `--rust-input crate::api`; `scripts/sprawdz-most.sh` |
| `MissingDep: Please add freezed` | enum z danymi lub struktura wymaga freezed | `freezed_annotation` w dependencies, `freezed` w dev_dependencies pakietu Dart |
| `Fail to detect dart package` | brak `pubspec.yaml` nad `--dart-output` | pakiet Dart z `pubspec.yaml` |
| `Fail to auto_upgrade, but continue` | wspólna instalacja Fluttera bez zapisu | dopisz `flutter_rust_bridge` do Dart i Rust ręcznie |
| duplikat `[dependencies]` w `Cargo.toml` | ręczne dopisanie do pliku z pustą sekcją | `cargo add flutter_rust_bridge@=2.13.0` |
| błędy kompilacji `frb_generated.rs` | wersja biblioteki różna od generatora | `=2.13.0` w Cargo.toml |
| `build-web`: `Could not find package flutter_rust_bridge` albo `Fail to detect dart package` | szkielet `nowy-most.sh` nie jest pakietem Fluttera z zależnością | uruchom w projekcie z `create` albo podaj `--dart-root` pakietu po `flutter pub add flutter_rust_bridge` |
| generowane pliki w repozytorium się zmieniają | brak przypiętej wersji generatora | zapisz wersję i generuj w CI (`git diff --exit-code`) |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/typy-i-adnotacje.md` | mapowanie typów Rust → Dart, `sync`, `opaque`, `init`, strumienie, błędy |
| `references/projekt-i-integracja.md` | `create`, `integrate`, plik `flutter_rust_bridge.yaml`, struktura, budowa biblioteki |
| `references/diagnoza.md` | komunikaty generatora, kolejność sprawdzania, praca w CI |
| `scripts/nowy-most.sh` | szkielet crate i pakietu Dart z jedną komendą i pierwszym `generate` |
| `scripts/sprawdz-most.sh` | kontrola, czy każda funkcja z `api` trafiła do mostu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter-rust-bridge-codegen` · danaco-id-0941 · plik `SKILL.md`

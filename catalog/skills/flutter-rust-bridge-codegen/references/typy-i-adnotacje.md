---
skill: flutter-rust-bridge-codegen
danaco-id: danaco-id-0941
program: flutter_rust_bridge_codegen
plik: references/typy-i-adnotacje.md
temat: "Mapowanie typów Rust na Dart, adnotacje sync, opaque, init, strumienie i obsługa błędów"
---
# Typy i adnotacje

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy projektujesz interfejs Rust dla Fluttera: struktury, enumy, wyniki z błędami,
strumienie zdarzeń i obiekty, które zostają po stronie Rust.

## Co dzieje się z funkcją `pub fn`

Funkcja w module wskazanym przez `--rust-input` dostaje odpowiednik w Darcie. Domyślnie jest
asynchroniczna (`Future<T>`), a Rust wykonuje ją na puli wątków, więc nie blokuje interfejsu. Sprawdzone na
próbie z 10.10.2026:

| Rust | Dart (wygenerowane) |
|---|---|
| `pub fn suma_faktur(lista: Vec<Faktura>) -> Result<i64, String>` | `Future<PlatformInt64> sumaFaktur({required List<Faktura> lista})`; `Err` zgłaszany jako wyjątek |
| `#[frb(sync)] pub fn dodaj(a: i32, b: i32) -> i32` | wywołanie synchroniczne `int dodaj(...)` |
| `pub fn odliczaj(do_zera: u32, ujscie: StreamSink<u32>)` | `Stream<int> odliczaj({required int doZera})` |
| `#[frb(opaque)] pub struct Licznik` | klasa `Licznik` bez dostępu do pól; stan zostaje w Rust |
| `pub struct Faktura { numer: String, kwota_gr: i64, uwagi: Option<String> }` | klasa Dart z polami; `Option<String>` to `String?` |
| `pub enum Status { Nowa, Oplacona { dnia: String } }` | zapieczętowana klasa (wymaga `freezed`) |

## Adnotacje

- `#[flutter_rust_bridge::frb(sync)]` — wywołanie bez `await`; używaj tylko dla szybkich funkcji (mikrosekundy), bo blokują wątek interfejsu.
- `#[flutter_rust_bridge::frb(init)]` na funkcji `init_app` — kod startowy, np. `flutter_rust_bridge::setup_default_user_utils()`.
- `#[flutter_rust_bridge::frb(opaque)]` — typ nie jest kopiowany do Darta; metody wołane przez uchwyt.
- `StreamSink<T>` jako ostatni parametr — strumień zdarzeń od Rust do Darta (import `crate::frb_generated::StreamSink`).
- `Result<T, E>` — `Err(E)` staje się wyjątkiem w Darcie; dla `E = String` komunikat jest tekstem wyjątku.

## Typy liczbowe

`i32`, `u32` i mniejsze to `int`. `i64` i `u64` to `PlatformInt64` (na platformach natywnych `int`, w przeglądarce
`BigInt`). Wartości pieniężne trzymaj w groszach jako `i64`, nie jako `f64`.

## Zależności po stronie Dart

Enumy z danymi i niemutowalne struktury generują kod `freezed`: dodaj do `pubspec.yaml`
`freezed_annotation` (dependencies) i `freezed` oraz `build_runner` (dev_dependencies), a po generowaniu
uruchom `dart run build_runner build`. Przy braku zależności generator kończy się komunikatem
`MissingDep: Please add freezed`.

## Granice

Nie przekazuj przez most dużych tablic w pętli. Jedno wywołanie z `Vec<u8>` jest szybsze niż tysiąc
wywołań z pojedynczymi bajtami. Dla ciężkich obliczeń zostaw domyślną asynchroniczność.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter-rust-bridge-codegen` · danaco-id-0941 · plik `references/typy-i-adnotacje.md`

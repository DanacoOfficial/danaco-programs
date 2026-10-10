---
name: dx
description: "Dioxus CLI 0.7 (dx) buduje, formatuje, sprawdza i pakuje aplikacje Rust z interfejsem zapisanym w makrze rsx! — na tym serwerze wariant desktop (WebView, WebKitGTK), bo rustup nie ma celów wasm32 i Android. Tłumaczy też gotowy HTML na RSX (dx translate). Używaj zawsze, gdy pada „aplikacja desktopowa w Rust z interfejsem w Ruście”, „Dioxus”, „rsx”, „dx build”, „dx new nie działa: not a terminal”, „zamień ten HTML na komponent Dioxus”. Interfejs w HTML/JS z backendem Rust to tauri, w Go wails, w C# avalonia-nowy; sam kod Rust bez interfejsu to cargo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (okno tylko pod xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0697
  program: dx
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.7.10"
---

# dx

Dioxus to framework interfejsu w Ruście: komponenty to funkcje zwracające `Element`, widok
opisuje makro `rsx!`, stan trzymają sygnały (`use_signal`). `dx` zakłada projekt, buduje go,
formatuje RSX i pakuje aplikację. Ten plik mówi, co z tego działa na serwerze bez terminala.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dx` → nakładka ustawia `RUSTUP_HOME` i zapisywalny `CARGO_HOME` konta |
| wersja | dioxus 0.7.10 |
| cele | tylko `--platform desktop` (Linux, WebKitGTK); w rustup są `x86_64-unknown-linux-gnu` i `x86_64-pc-windows-msvc`, brak `wasm32` i Androida |
| koszt budowy | pierwsza budowa szablonu: 93 s na 4 zadaniach, `target/` 3,1 GB; kolejne przyrostowo |
| terminal | `dx new` i `dx init` kończą się „not a terminal” także z `-y` — projekt zakładaj z `assets/` |

Kiedy co innego: interfejs w HTML/JS i backend Rust — `tauri`; Go z HTML — `wails`; C# i XAML —
`avalonia-nowy`; biblioteka albo narzędzie wiersza poleceń w Rust — `cargo`.

## Przepisy

### Projekt bez kreatora i kontrola RSX

```bash przepis
mkdir -p src && cp "$SKILL_DIR/assets/Cargo.toml" . && cp "$SKILL_DIR/assets/main.rs" src/
dx check 2>&1 | grep -o 'No issues found'
dx fmt --check && echo "format: zgodny"
# oczekiwane: No issues found
# oczekiwane: format: zgodny
```

`dx check` sprawdza składnię `rsx!` w kilka sekund bez kompilacji — rób to po każdej zmianie
widoku. `assets/Cargo.toml` włącza cechę `desktop`; bez niej `dioxus::launch` nie ma platformy.

### Formatowanie RSX

```bash przepis
mkdir -p src && cp "$SKILL_DIR/assets/Cargo.toml" .
cat > src/main.rs <<'EOF'
use dioxus::prelude::*;
fn main() { dioxus::launch(app); }
#[component]
fn app() -> Element { rsx! { div { h1 { "Raport" } p { "Pozycji: 3" } } } }
EOF
dx fmt --check > f.log 2>&1 || grep -o '1 files needed formatting' f.log
dx fmt && grep -c '^ *h1 { "Raport" }$' src/main.rs
# oczekiwane: 1 files needed formatting
# oczekiwane: 1
```

`dx fmt` formatuje tylko wnętrze `rsx!`; resztę pliku formatuje `cargo fmt`. W CI używaj
`dx fmt --check` (kod różny od 0 przy zmianach).

### HTML na RSX

```bash przepis
echo '<div class="karta"><h1>Faktura</h1><p>Kwota: 100 zł</p><button>Zapisz</button></div>' > k.html
dx translate --file k.html
# oczekiwane: div { class: "karta",
# oczekiwane: p { "Kwota: 100 zł" }
```

Przenoszenie makiety HTML do komponentu: `-o plik.rs` zapisuje wynik, `--component` opakowuje go
w funkcję komponentu. Zdarzenia (`onclick`) i stan dopisz ręcznie.

### Wersja

```bash przepis
dx --version
# oczekiwane: dioxus 0.7.10
```

### Budowa i uruchomienie aplikacji desktopowej

```bash przepis-bez-uruchomienia
# powód: pierwsza budowa kompiluje 656 crate'ów (93 s, 3,1 GB w target/) — za ciężka do każdego testu paczki
mkdir -p src && cp "$SKILL_DIR/assets/Cargo.toml" . && cp "$SKILL_DIR/assets/main.rs" src/
CARGO_BUILD_JOBS=4 nice -n 10 dx build --platform desktop
timeout 10 xvfb-run -a target/dx/licznik/debug/linux/app/licznik || echo "okno=$?"
# oczekiwane: Client build completed successfully
# oczekiwane: okno=124
```

Sprawdzone 10.10.2026: budowa zakończona, okno żyło do `timeout` (kod 124). Wydanie:
`dx build --platform desktop --release`; pakiety systemowe: `dx bundle --platform desktop
--package-types deb` (inne: `appimage`, `rpm`). Po pracy usuń `target/` (`rm -r target`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `IO error: not a terminal` przy `dx new` | kreator wymaga TTY także z `-y` | `assets/Cargo.toml` i `assets/main.rs` |
| `--platform web` lub `android` kończy się błędem | brak celów w rustup | tylko desktop; web — inny serwer albo `tauri` z frontendem WWW |
| aplikacja kończy się od razu | brak ekranu | `xvfb-run -a` z `timeout` |
| `libEGL warning: DRI3 error` pod Xvfb | brak GPU | nieszkodliwe |
| dysk zapełniony | `target/` ma gigabajty | buduj w `$TMPDIR`, usuwaj `target/` |
| budowa zajmuje wszystkie rdzenie | domyślnie tyle zadań, ile wątków | `CARGO_BUILD_JOBS=4`, `nice -n 10` |
| `dx serve` wisi | tryb deweloperski z przeładowaniem czeka na zmiany | na serwerze `dx build` albo `dx run` pod `xvfb-run` |

## Pliki paczki

- `assets/Cargo.toml` — manifest aplikacji desktopowej Dioxus 0.7; kopiuj przy każdym nowym projekcie.
- `assets/main.rs` — komponent z sygnałem i obsługą kliknięcia; punkt startu i dane do przepisów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dx` · danaco-id-0697 · plik `SKILL.md`

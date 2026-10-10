---
name: aplikacje-desktop-wails-dioxus-avalonia
description: "Trzy frameworki aplikacji desktopowych: Wails 2.16 (Go + HTML/JS, WebKitGTK — na serwerze -tags webkit2_41), Dioxus 0.7 / dx (Rust + rsx!, desktop/web/mobile; dx new wymaga terminala — projekt ręcznie) i Avalonia (.NET + XAML, szablony avalonia.app/mvvm/xplat). Uczy wyboru frameworka, budowy i uruchomienia pod Xvfb na serwerze, kosztów (czas, rozmiar) i typowych awarii. Sięgaj przy „aplikacja desktopowa w Go/Rust/C#”, „Wails czy Tauri czy Avalonia”, „wails build nie znajduje webkit2gtk-4.0”, „dx new nie działa”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# Wails, Dioxus, Avalonia — aplikacje desktopowe

## 1. Wybór frameworka

| Kryterium | Wails | Dioxus | Avalonia | Dla porównania |
|---|---|---|---|---|
| Język logiki | Go | Rust | C# / F# | Tauri: Rust; Electron: JS |
| Interfejs | HTML/CSS/JS (dowolny framework frontowy) | `rsx!` (komponenty Rust), WebView | XAML, własny renderer (Skia) | |
| Renderowanie na Linuksie | WebKitGTK systemu | WebKitGTK systemu (desktop) | własne — identyczne na wszystkich systemach | Electron: własny Chromium |
| Platformy | Windows, macOS, Linux | desktop, web (WASM), mobile | Windows, macOS, Linux, Android, iOS, przeglądarka | |
| Binarka „hello” (sprawdzone) | 8,8 MB | ~kilkadziesiąt MB debug | DLL + runtime .NET | Electron > 100 MB |
| Kiedy | zespół zna Go i frontend WWW | aplikacja Rust na kilka platform z jednego kodu | aplikacja biznesowa .NET z bogatym UI, pewny wygląd | |

Zasada: wybierz język, który zespół klienta utrzyma. Wygląd identyczny wszędzie → Avalonia
(własny renderer) albo Electron; mały rozmiar → Wails/Tauri.

Wersje (02.10.2026): `wails v2.16.0`, `dx` (dioxus) 0.7.10, `avalonia-nowy` (szablony Avalonia dla
`dotnet new`). Go, Rust, .NET, Node i WebKitGTK 4.1 są na serwerze. Pamięci pakietów Go i Cargo
są wspólne i zapisywalne dla grupy `programy-zapis` — prywatne `GOMODCACHE`/`CARGO_HOME` nie są
potrzebne (stara teza skilla nieaktualna od 01.10.2026). W sesji bez zmiennych:
`. /etc/profile.d/51-danaco-cache.sh`.

## 2. Wails (sprawdzone 02.10.2026)

```bash
wails init -n apka -d apka -t vanilla -ci                   # bez pytań; szablony: vanilla, react, vue, svelte…
cd apka
nice -n 19 timeout 600 wails build -tags webkit2_41         # 9,8 s; build/bin/apka 8,8 MB
timeout 8 xvfb-run -a ./build/bin/apka                      # okno działa (kod 124 od timeout)
```

- **`-tags webkit2_41` obowiązkowo na tym serwerze:** bez niego „Package webkit2gtk-4.0 was not
  found” — system ma tylko `webkit2gtk-4.1` (`pkg-config --list-all | grep webkit`).
- `wails doctor` sprawdza zależności (Go, npm, GTK, WebKit).
- Logika w Go, metody wystawiane do JS przez powiązania (bindings) generowane przy `wails build`/
  `wails dev`; walidację danych z frontu rób w Go — front to niezaufany kod.
- Dystrybucja Linux: binarka wymaga `libwebkit2gtk-4.1` u odbiorcy; Windows: WebView2.

## 3. Dioxus

### 3.1 Projekt bez kreatora

`dx new` wymaga terminala — także z `-y` kończy się „IO error: not a terminal”; przez `script -qec`
kreator i tak pyta o platformę (sprawdzone 02.10.2026). Projekt zakładaj ręcznie:

```toml
# Cargo.toml
[package]
name = "aplikacja_dioxus"
version = "0.1.0"
edition = "2021"
[dependencies]
dioxus = { version = "0.7", features = ["desktop"] }
```

```rust
// src/main.rs
use dioxus::prelude::*;
fn main() { dioxus::launch(app); }
#[component]
fn app() -> Element {
    let mut n = use_signal(|| 0);
    rsx! { button { onclick: move |_| n += 1, "Kliknięcia: {n}" } }
}
```

### 3.2 Budowa i uruchomienie

```bash
dx check                                               # szybka kontrola składni rsx (sekundy)
nice -n 19 ionice -c3 timeout 900 dx build --platform desktop   # pierwsza budowa 49 s, target/ 3,1 GB
timeout 10 xvfb-run -a target/dx/aplikacja_dioxus/debug/linux/app/aplikacja_dioxus   # działa (124)
```

Ostrzeżenia `libEGL warning: DRI3 error` pod Xvfb są nieszkodliwe (brak GPU). `target/` zajmuje
gigabajty — buduj w `$TMPDIR` lub sprzątaj. Wynik do dystrybucji: `dx bundle --platform desktop`
(pakiety systemowe), zgodność glibc jak w skillu `appimage-budowanie`.

## 4. Avalonia

```bash
avalonia-nowy                                  # szablony: avalonia.app, avalonia.mvvm, avalonia.xplat…
avalonia-nowy avalonia.mvvm -n AvApka -o av    # 1,3 s, z przywróceniem pakietów
cd av && dotnet build -v q                     # 2,7 s (pakiety w pamięci NuGet), bin/Debug/net*/AvApka.dll
timeout 10 xvfb-run -a dotnet bin/Debug/net*/AvApka.dll     # działa (124)
```

- `avalonia.mvvm` — wzorzec MVVM (CommunityToolkit.Mvvm): logika w ViewModelach, testowalna bez UI.
- `avalonia.xplat` — wspólny projekt + osobne projekty Desktop/Browser/Android/iOS; buduj tylko
  `*.Desktop.csproj`, gdy klient chce na razie desktop (szczegóły: `references/xplat-i-wzorzec-wspoldzielonych-cache.md`).
- Publikacja: `dotnet publish -c Release -r linux-x64 --self-contained -p:PublishSingleFile=true`
  (skill `dotnet-sdk`); testy UI bez ekranu — pakiet `Avalonia.Headless` (do dodania w projekcie).

## 5. Sprawdzanie aplikacji desktopowej na serwerze

1. Budowa bez ostrzeżeń kompilatora (`go vet`, `cargo clippy`, `dotnet build -warnaserror`).
2. Testy logiki bez UI (Go: `go test`, Rust: `cargo test`, .NET: xUnit na ViewModelach).
3. Uruchomienie pod `xvfb-run -a` z `timeout` — kod 124 (żyje) zamiast natychmiastowego błędu.
4. Zrzut okna, gdy wygląd ma znaczenie: `xvfb-run -a -s "-screen 0 1280x800x24"` + `import -window root`
   (ImageMagick) albo narzędzia z frameworka.
5. Docelowy system: zależności (`ldd`, WebKitGTK, runtime .NET) i glibc.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Package webkit2gtk-4.0 was not found` | serwer ma WebKitGTK 4.1 | `wails build -tags webkit2_41` |
| `dx new` → `IO error: not a terminal` | kreator wymaga TTY | projekt ręcznie (sekcja 3.1) |
| `permission denied` w `/danaco-nexus/danaco-cache/go-mod` lub `…/rust/cargo` | konto spoza grupy `programy-zapis` | `id`; awaryjnie prywatny `GOMODCACHE`/`CARGO_HOME` |
| aplikacja kończy się od razu bez okna | brak ekranu | `xvfb-run -a` |
| `libEGL warning: DRI3 error` | Xvfb bez GPU | ignoruj |
| dysk zapełniony po budowie Dioxus | `target/` ~3 GB | `$TMPDIR`, `rm -r target` po pracy |

## 7. Łączenie z innymi programami

- `tauri`, `electron`, `narzedzia-go-dodatkowe` (Fyne) — inne frameworki desktop.
- `dotnet`, `dotnet-sdk` — .NET, publikacja, debugowanie.
- `rust`, `go` — języki logiki.
- `appimage-budowanie`, `cargo-pakowanie` — dystrybucja na Linuksa.
- `playwright` — testy frontu Wails w przeglądarce (ten sam HTML/JS).

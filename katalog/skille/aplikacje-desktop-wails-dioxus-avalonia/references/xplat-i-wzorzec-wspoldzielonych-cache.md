# Avalonia xplat (wieloprojektowe) i wzorzec współdzielonych cache pakietów

Uzupełnienie do `aplikacje-desktop-wails-dioxus-avalonia/SKILL.md`.

## Trzeci szablon Avalonia: `avalonia.xplat` — pełna struktura wieloprojektowa

```
$ avalonia-nowy avalonia.xplat -n AplikacjaXplat -o avalonia-xplat
Pomyślnie utworzono szablon "Avalonia Cross Platform Application".
$ find avalonia-xplat -maxdepth 2 -name "*.csproj"
avalonia-xplat/AplikacjaXplat/AplikacjaXplat.csproj
avalonia-xplat/AplikacjaXplat.Desktop/AplikacjaXplat.Desktop.csproj
avalonia-xplat/AplikacjaXplat.Android/AplikacjaXplat.Android.csproj
avalonia-xplat/AplikacjaXplat.iOS/AplikacjaXplat.iOS.csproj
avalonia-xplat/AplikacjaXplat.Browser/AplikacjaXplat.Browser.csproj
```
**Wynik potwierdzony testem:** w przeciwieństwie do `avalonia.app`/`avalonia.mvvm` (SKILL.md,
przepisy 9-10 — **jeden** projekt), `avalonia.xplat` generuje **pięć** osobnych plików `.csproj`:
jeden współdzielony projekt z logiką/UI (`AplikacjaXplat`) i cztery „platform heads" (Desktop,
Android, iOS, Browser) — każdy odpowiedzialny wyłącznie za uruchomienie tej samej, wspólnej
aplikacji na danej platformie. Budowa **tylko** `AplikacjaXplat.Desktop.csproj` (przez `dotnet
build AplikacjaXplat.Desktop/AplikacjaXplat.Desktop.csproj`) daje plik wykonywalny bez potrzeby
Android SDK/Xcode dla pozostałych platform — przydatne, gdy klient chce **na razie** tylko wersję
desktopową, ale zostawia furtkę na pozostałe platformy bez przepisywania kodu współdzielonego.

## Współdzielone pamięci pakietów (stan 02.10.2026)

Do 30.09.2026 wspólne `CARGO_HOME` i `GOMODCACHE` były tylko do odczytu i trzeba było ustawiać
prywatne katalogi. Od 01.10.2026 `/danaco-nexus/danaco-programs/kod/rust/cargo` i `/danaco-nexus/danaco-cache/go-mod` są
zapisywalne dla grupy `programy-zapis` (konta `admin`, `agent`, `danaco-nexus`). Sprawdzone
02.10.2026: `wails build` i `dx build --platform desktop` pobierają zależności bez nadpisywania
zmiennych. Prywatny `CARGO_HOME`/`GOMODCACHE` ustawiaj tylko na koncie spoza tej grupy (objaw:
`permission denied` w tych katalogach). npm i NuGet działały bez zmian także wcześniej.

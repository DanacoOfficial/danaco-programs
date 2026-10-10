---
name: avalonia-nowy
description: "Zakłada projekty Avalonia UI 12 na .NET 10 z szablonów zapisanych na serwerze (avalonia.app, avalonia.mvvm z CommunityToolkit.Mvvm, avalonia.xplat dla desktopu, przeglądarki i urządzeń mobilnych) — aplikacje desktopowe w C# z XAML i własnym rendererem Skia, identyczne na Linuksie, Windows i macOS. Paczka prowadzi też budowę, uruchomienie pod Xvfb i publikację jednego pliku .exe albo linuksowego. Używaj zawsze, gdy pada „aplikacja desktopowa w C#”, „okno .NET na Linuksa i Windows”, „Avalonia”, „MVVM w XAML”, „exe z C# bez instalatora .NET”. Konsola, ASP.NET i biblioteki to dotnet, aplikacja mobilna MAUI to dotnet-maui, Go to wails, Rust to tauri lub dx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (okno tylko pod xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0633
  program: avalonia-nowy
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "12.1.3"
---

# avalonia-nowy

`avalonia-nowy` to nakładka na `dotnet new`: przy pierwszym użyciu na koncie instaluje szablony
z pliku `Avalonia.Templates.12.1.3.nupkg` leżącego na serwerze, a potem przekazuje argumenty do
`dotnet new`. Bez argumentów wypisuje dostępne szablony. Budowę, uruchomienie i publikację robi
już `dotnet` — ten plik prowadzi przez całą drogę.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `avalonia-nowy` → `dotnet new` z szablonami w `DOTNET_CLI_HOME` konta |
| szablony | Avalonia.Templates 12.1.3 (dostępne 12.1.4 — komunikat o aktualizacji pomijaj) |
| SDK | .NET 10.0.401 (`dotnet`), cel `net10.0` (szablon zna też `net8.0`, `net9.0`) |
| pakiety NuGet | `NUGET_PACKAGES` konta; pierwszy projekt pobiera pakiety z nuget.org |
| czasy | szablon z restore 4 s; `dotnet build` 13 s; publikacja jednego pliku 5 s |
| ekran | brak — okno uruchamiaj `xvfb-run -a` z `timeout` |

| Szablon | Co powstaje | Kiedy |
|---|---|---|
| `avalonia.app` | jeden projekt, okno z code-behind | proste narzędzie, jedno okno |
| `avalonia.mvvm` | projekt z `ViewModels/`, `Views/`, `Models/`, `ViewLocator`, CommunityToolkit.Mvvm | domyślny wybór — logika testowalna bez UI |
| `avalonia.xplat` | wspólny projekt + `.Desktop`, `.Browser`, `.Android`, `.iOS` | gdy przeglądarka albo telefon są w planie |

Kiedy co innego: konsola, ASP.NET Core, biblioteka — `dotnet new`; aplikacja mobilna MAUI —
`dotnet-maui`; interfejs w HTML z Go — `wails`, z Rust — `tauri`; interfejs w Ruście — `dx`.

## Przepisy

### Szablony

```bash przepis
avalonia-nowy > lista.txt 2>&1
grep -o -E 'avalonia\.(app|mvvm|xplat)' lista.txt | sort -u
# oczekiwane: avalonia.app
# oczekiwane: avalonia.mvvm
# oczekiwane: avalonia.xplat
```

### Projekt MVVM: budowa i okno

```bash przepis
# limit: 300
avalonia-nowy avalonia.mvvm -n Apka -o apka > /dev/null 2>&1 && cd apka
ls ViewModels Views | grep -E 'MainViewModel.cs|MainWindow.axaml$'
dotnet build -v q -m:4 > b.log 2>&1 && test -f bin/Debug/net10.0/Apka.dll && echo zbudowano
timeout 12 xvfb-run -a dotnet bin/Debug/net10.0/Apka.dll > /dev/null 2>&1 || echo "okno=$?"
# oczekiwane: MainViewModel.cs
# oczekiwane: zbudowano
# oczekiwane: okno=124
```

Zawsze podawaj `-n Nazwa -o katalog` — bez `-o` szablon wysypie pliki do bieżącego katalogu.
Kod 124 to `timeout` zabijający działające okno. Właściwości widoku modelu pisz jako
`[ObservableProperty] public partial string Pole { get; set; }`, polecenia jako metody
z `[RelayCommand]` — generator CommunityToolkit.Mvvm dopisze resztę.

### Powiązania sprawdzane przy kompilacji

```bash przepis
# limit: 300
avalonia-nowy avalonia.mvvm -n Apka -o apka > /dev/null 2>&1 && cd apka
sed -i 's/{Binding Greeting}/{Binding Powitanie}/' Views/MainWindow.axaml
DOTNET_CLI_UI_LANGUAGE=en dotnet build -v q -m:4 > b.log 2>&1 || grep -o -m1 'AVLN2000: Unable to resolve property' b.log
# oczekiwane: AVLN2000: Unable to resolve property
```

Szablon ustawia `x:DataType` w widokach, więc literówka w `{Binding …}` zatrzymuje budowę,
zamiast cicho dać pusty element w działającej aplikacji. Nie usuwaj `x:DataType`, żeby „przeszło”.

### Jeden plik .exe dla Windows

```bash przepis
# limit: 600
avalonia-nowy avalonia.mvvm -n Apka -o apka > /dev/null 2>&1 && cd apka
dotnet publish -c Release -r win-x64 --self-contained -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:DebugType=none -m:4 -o wyd -v q > p.log 2>&1
file wyd/Apka.exe | grep -o 'PE32+ executable'
# oczekiwane: PE32+ executable
```

Plik ma około 100 MB (środowisko .NET, Skia, HarfBuzz w środku) i nie wymaga instalacji .NET.
Bez `IncludeNativeLibrariesForSelfExtract` obok `.exe` zostają `libSkiaSharp.dll`
i `libHarfBuzzSharp.dll`, które trzeba dostarczyć razem z nim. Pliki `.pdb` bibliotek natywnych
lądują w katalogu wydania mimo `DebugType=none` — nie wysyłaj ich klientowi.

### Projekt xplat: budowa samego desktopu

```bash przepis
# limit: 300
avalonia-nowy avalonia.xplat -n Xp -o xp > /dev/null 2>&1 && cd xp
find . -name '*.csproj' | sort
dotnet build Xp.Desktop/Xp.Desktop.csproj -v q -m:4 > b.log 2>&1 && echo "desktop zbudowany"
# oczekiwane: ./Xp.Desktop/Xp.Desktop.csproj
# oczekiwane: ./Xp.Browser/Xp.Browser.csproj
# oczekiwane: desktop zbudowany
```

Kod i widoki leżą we wspólnym projekcie `Xp`; projekty platform tylko go uruchamiają. Buduj
wskazany `.csproj` — `dotnet build` całego katalogu sięgnie po obciążenia Android, iOS i WASM,
których serwer nie ma.

## Wydanie dla Linuksa

```bash
dotnet publish -c Release -r linux-x64 --self-contained -p:PublishSingleFile=true -p:DebugType=none -o wyd-linux
```

Sprawdzone 10.10.2026: z `IncludeNativeLibrariesForSelfExtract=true` plik rozpakowuje biblioteki
do `$HOME/.net` i na koncie z zamkniętym `~` kończy się „Failed to determine location for
extracting embedded files”. Na Linuksie publikuj bez tej opcji (plik + `libSkiaSharp.so`
+ `libHarfBuzzSharp.so` obok) albo ustaw u odbiorcy `DOTNET_BUNDLE_EXTRACT_BASE_DIR`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pliki projektu w bieżącym katalogu | brak `-o` | `-n Nazwa -o katalog` |
| `AVLN2000: Unable to resolve property` | powiązanie z nieistniejącą właściwością przy `x:DataType` | popraw nazwę w XAML albo dodaj właściwość w widoku modelu |
| `kod zakończenia 127` przy `avalonia.xplat --no-restore` | szablon xplat nie zna tej opcji | bez `--no-restore` |
| aplikacja kończy się od razu | brak ekranu | `xvfb-run -a` z `timeout` |
| `Failed to determine location for extracting embedded files` | samorozpakowanie do niezapisywalnego `~` | publikacja bez `IncludeNativeLibrariesForSelfExtract` albo `DOTNET_BUNDLE_EXTRACT_BASE_DIR` |
| komunikaty `dotnet` po polsku psują `grep` | język interfejsu serwera | `DOTNET_CLI_UI_LANGUAGE=en` |
| komunikat o Avalonia.Templates 12.1.4 | nowsza wersja w sieci | ignoruj; szablony instaluje nakładka z pliku lokalnego |

Testy logiki bez okna: xUnit na widokach modelu; testy interfejsu — pakiet `Avalonia.Headless`
dodany do projektu testów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `avalonia-nowy` · danaco-id-0633 · plik `SKILL.md`

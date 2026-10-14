---
name: maszyna-windows
description: "Windows 11 strefy środowisk Danaco (QEMU/KVM, jednorazowa sesja z czystego wzorca w ok. 20 s, dwie maszyny, kolejka z priorytetami) do budowy i testów aplikacji na prawdziwym Windows: .NET SDK 8 i 10 (konsola, WPF, WinForms, WinUI 3, MAUI-Windows), Flutter, Tauri 2, Electron, C i C++ (MSVC), Rust, Go, instalatory MSI, NSIS i MSIX. Konto z pełnymi uprawnieniami administratora, PowerShell przez ssh, przesyłanie projektu i pobieranie wyników, pulpit, zrzuty ekranu, mysz i klawiatura. Użyj zawsze, gdy program trzeba zbudować, uruchomić albo przeklikać na Windows: zbuduj na Windows, przetestuj instalator, zrzut okna aplikacji, błąd 0xC0000135, także gdy wine wystarcza tylko do prostych konsolowych .exe."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1038
  program: maszyna-windows
  dziedzina: testy
  plik: SKILL.md
  przepisy: bez-uruchomienia
  strefa: "windows"
  system: "Windows 11"
  opis_maszyny: "Windows 11 z uprawnieniami administratora do budowy i testów aplikacji .NET (WPF, WinUI, MAUI), Flutter-Windows, Tauri, Electron, C/C++ (MSVC), Rust i Go oraz instalatorów MSI, NSIS i MSIX: PowerShell, pulpit, zrzuty ekranu, mysz i klawiatura."
  nakladka: "maszyna-windows"
---

# maszyna-windows: Windows 11 strefy środowisk

Windows działa w strefie środowisk `windows` usługi `danaco-srodowiska`. Strefa ma jeden obraz wzorcowy (tylko do odczytu, 32,2 GB) i dwa gniazda: dwie maszyny, każda na własnej cienkiej warstwie różnicowej qcow2. Po `stop` warstwa znika, więc następna sesja dostaje czysty system. Dlatego wszystko, czego nie pobierzesz przed końcem sesji, przepada, a wynik budowy zawsze pobierasz jawnym `pobierz`.

Skill ogólny wszystkich maszyn (kolejka, role, zasady): `maszyny-wirtualne`. Wykaz programów we wzorcu i braków: narzędzie MCP `maszyna` ze strefą `windows`.

## Zasady, które zmieniają sposób pracy

- Kolejka: gdy oba gniazda pracują, `start` czeka. Kolejność: produkcja Nexusa, `admin`, `agent`, danaco-server, przedsionek. `agent`, danaco-server i przedsionek zajmują najwyżej jedno gniazdo, więc właściciel zawsze ma drugie.
- Limity sesji (bezczynność / długość): Nexus 15 min / 2 h, admin 30 min / 4 h, agent 20 min / 2 h, danaco-server i przedsionek 15 min / 1 h. Strażnik kończy sesję sam, bez ostrzeżenia, więc zaplanuj pobranie wyników z zapasem.
- Zasoby: maszyna widzi 32 vCPU i do 32 GB RAM. Przy ciszy na serwerze bierze pełną moc (pomiar 28,9 rdzenia), przy obciążeniu produkcji oddaje procesor (pomiar 0,3 rdzenia), a balon virtio oddaje pamięć hostowi powyżej 60% zajętości. Czasów budowy nie porównuj między sesjami.
- Program z `/danaco-nexus/danaco-programs` przerabiasz wyłącznie w maszynie: `maszyna-windows przeslij-program kod/<program>` kopiuje go do `C:\praca\programy\<nazwa>` (bez plików z danymi logowania i bez dowiązań). Katalog programów zostaje tylko do odczytu.
- Nie stawiaj własnej maszyny Windows obok strefy (`docker run dockurr/windows`, QEMU, obrazy `.qcow2` i `.vhdx`): kontrola `danaco-srodowiska-kontrola` zgłasza to alarmem. Do tego służy `maszyna-windows`.
- Wzorzec jest wersją próbną systemu ważną 90 dni od instalacji (ok. 30.12.2026). Po tej dacie wzorzec trzeba zbudować od nowa według `/danaco-nexus/danaco-programs/kod/maszyna-windows/README-budowa.md`; zgłoś to właścicielowi.
- Nexus używa tej samej strefy narzędziem `srodowisko` (model w piaskownicy nie ma Dockera ani KVM): `start`, `przeslij`, `przeslij_program`, `polecenie` (PowerShell, `pulpit: true` dla okna), `ekran`, `sterowanie` (akcje `klik`, `ruch`, `pisz`, `wklej`, `klawisz`), `pobierz` (do `wyniki-windows/` projektu), `koniec`.

## Wybór narzędzia

| Zadanie | Narzędzie |
|---|---|
| Budowa i test aplikacji .NET, Flutter, Tauri, Electron, C++, Rust, Go na Windows | `maszyna-windows` |
| Szybka próba prostego programu konsolowego `.exe` | `wine` (skill `windows-krzyzowo-z-linuksa`) |
| Kompilacja Go albo Rusta dla Windows bez maszyny | `GOOS=windows go build`, `cargo build --target x86_64-pc-windows-gnu`, `cargo-xwin` |
| Testy stron w przeglądarkach | `playwright` |
| Usługa działająca na stałe | żadne z tych: sesje są jednorazowe |

## Polecenia

`maszyna-windows <op>` to skrót `danaco-srodowisko windows <op>`.

| Polecenie | Działanie |
|---|---|
| `start [--czekaj S]` | sesja z czystego wzorca (ok. 20 s); czeka w kolejce |
| `stop` | koniec sesji: maszyna i wszystkie jej dane znikają |
| `stan` | strefa, sesja, kolejka, wzorzec, wolne miejsce |
| `przeslij <katalog> [--zastap]` | katalog (bez dowiązań) do `C:\praca`; `--zastap` = kopia lustrzana |
| `przeslij-program <kod/program albo polecenie>` | program serwera do `C:\praca\programy\<nazwa>` |
| `ssh '<PowerShell>' [--czas S] [--pulpit]` | polecenie w `C:\praca`, wyjście na żywo, kod wyjścia programu; `--pulpit` = okno w sesji pulpitu |
| `pobierz <ścieżka>... --do <katalog>` | wyniki z `C:\praca` (gwiazdka w nazwie dozwolona) |
| `ekran plik.png` | zrzut ekranu 1280×800 |
| `vnc move X Y click 1 type tekst paste 'tekst' key enter pause 1` | mysz i klawiatura; `paste` wkleja przez schowek (polskie znaki, `@`) |

Administrator dodatkowo: `danaco-srodowisko windows migawka lista` (kopie wzorca), `wzorzec-aktualizuj` → zmiany → `wzorzec-zatwierdz` albo `wzorzec-odrzuc` (przy pustej strefie, przed zatwierdzeniem powstaje migawka), `sumy-wzorca` (skróty SHA-256 plików wzorca), `stop --wymus --gniazdo N` (koniec cudzej sesji).

Kod wyjścia `ssh` to kod polecenia w Windows (124 = przekroczony `--czas`, do 7200 s). Ścieżki pobierania są względne wobec `C:\praca`; `..`, ścieżki bezwzględne i dowiązania są odrzucane.

## Co jest we wzorcu (03.10.2026)

| Narzędzie | Wersja i uwagi |
|---|---|
| .NET SDK | 8.0.425 i 10.0.401; obciążenie `maui-windows` |
| Node.js | 24 LTS (npm) |
| Python | 3.13 (`C:\Program Files\Python313`) |
| Rust | stable, host `x86_64-pc-windows-gnu` (MinGW) plus target `x86_64-pc-windows-msvc` |
| Go | 1.27.1 (`C:\tools\go`) |
| Flutter | stable 3.47 (`C:\tools\flutter`), pulpit Windows włączony |
| Visual Studio Build Tools 2022 17.14 | MSVC v143 (`cl`, `link`, `msbuild`), Windows 11 SDK 10.0.26100.0 (`signtool`, `makeappx`) |
| Tauri CLI | 2.12.1 (`cargo tauri`) |
| git, WiX 5.0.2, NSIS, WebView2 Runtime | `wix`, `makensis` |
| 7-Zip 26.04, PowerShell 7.6.7 (dodane 14.10.2026) | `7z` (w PATH), `pwsh`; `ssh` nadal startuje Windows PowerShell 5.1 |
| moduły PowerShell (dodane 14.10.2026) | NuGet, PowerShellGet 2.2.5, PSResourceGet 1.2.0, Pester 6.2.0, PSScriptAnalyzer 1.25.0 (AllUsers) |
| sieć (sprawdzone 14.10.2026) | DNS 172.30.0.1, HTTPS 200 do `too.danaco-group.pl`, npm, crates.io, PyPI, NuGet, Maven Central; `curl.exe` systemowy |

Brakuje certyfikatu podpisu kodu (osobny zakup), więc `signtool sign` i podpis MSIX nie dadzą podpisanego pliku. Konto `danaco` należy do `BUILTIN\Administrators`, UAC jest wyłączony (`EnableLUA=0`), `LocalAccountTokenFilterPolicy=1`: polecenia z `ssh` mają pełny token (instalacja programów, zapis w `C:\Windows`, usługi, rejestr HKLM). Uprawnienia nie sięgają serwera, a wszystko znika po `stop`.

## Przepływ pracy

1. `maszyna-windows stan`, potem `start` (z `--czekaj 3600`, gdy strefa jest zajęta).
2. `przeslij ./projekt`. Dowiązania są odrzucane, więc usuń je z katalogu albo zastąp kopiami.
3. Buduj i testuj przez `ssh '...'`. Sprawdzaj kod wyjścia każdego kroku, nie tylko ostatniego.
4. `pobierz` wyniki (pliki wykonywalne, instalatory, logi testów, zrzuty) przed `stop`.
5. `stop` zawsze na końcu: inni czekają w kolejce.

## Przepisy

Wszystkie poniższe wymagają uruchomienia maszyny Windows, a test paczki nie uruchamia maszyn. Pełne scenariusze są sprawdzone w sesjach 03.10.2026, a różnice opisują pliki w `references/`.

### Przepis 1. .NET: budowa, test, publikacja

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Windows (start zajmuje gniazdo strefy; test paczki nie uruchamia maszyn)
maszyna-windows start
maszyna-windows przeslij ./aplikacja
maszyna-windows ssh 'dotnet test -c Release --logger trx --results-directory TestResults; dotnet publish -c Release -r win-x64 -o publish'
maszyna-windows pobierz publish TestResults --do ./wyniki-windows
maszyna-windows stop
```

Konsola .NET 10 (`dotnet run`) trwa ok. 7 s w czystej sesji z odtworzeniem pakietów. MAUI i WinUI: `references/dotnet-i-maui.md`.

### Przepis 2. Program z oknem i test interfejsu

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Windows i pulpitu (zrzuty ekranu, mysz)
maszyna-windows ssh 'dotnet build -c Release -o out'
maszyna-windows ssh --pulpit '& .\out\Okno.exe'
sleep 5; maszyna-windows ekran przed.png
maszyna-windows vnc move 640 359 click 1 pause 1
maszyna-windows ekran po.png
```

Procesy z samego `ssh` działają w sesji 0, bez pulpitu: okno widać tylko przy `--pulpit` (zadanie harmonogramu w sesji konsoli), a wyjście trafia do `C:\praca\.srodowisko\okno-*.log`. `Get-Process` z `ssh` pokazuje `MainWindowHandle 0` także dla widocznego okna, więc wierz zrzutowi. Współrzędne klików bierz ze zrzutu. Szczegóły: `references/pulpit-i-sterowanie.md`.

### Przepis 3. MSVC, Flutter-Windows i Tauri

```bash przepis-bez-uruchomienia
# powód: wymaga sesji maszyny Windows z Visual Studio Build Tools (nie istnieją poza wzorcem)
maszyna-windows ssh '$vs = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -products * -latest -property installationPath; cmd /c "`"$vs\Common7\Tools\VsDevCmd.bat`" -arch=x64 -no_logo && cl /nologo hello.c && signtool /?"'
maszyna-windows ssh 'flutter build windows --release'
maszyna-windows ssh 'cargo tauri build --target x86_64-pc-windows-msvc'
maszyna-windows pobierz build/windows/x64/runner/Release --do ./wyniki-windows
```

`cl`, `link`, `signtool` i `makeappx` działają tylko w środowisku `VsDevCmd.bat -arch=x64`, w jednym `cmd /c "… && …"`. `cargo`, `flutter build windows` i Tauri znajdują MSVC same. Rust buduje domyślnie zestawem GNU, więc dla MSVC podaj `--target x86_64-pc-windows-msvc`. Szczegóły: `references/msvc-flutter-tauri.md`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak Twojej sesji w strefie windows` | nie było `start` albo sesja wygasła | `maszyna-windows start` (czysty system, pliki przepadły) |
| `strefa windows jest zajęta` | obie maszyny pracują | `start --czekaj 3600` albo później |
| `niedozwolona ścieżka wyników` | `..`, `C:\…`, `\\…` w `pobierz` | ścieżki względne wobec `C:\praca` |
| kod 124 | przekroczony `--czas` | dłuższy limit, do 7200 s |
| `'cl' is not recognized`, brak `signtool` | polecenie poza środowiskiem MSVC | `VsDevCmd.bat -arch=x64` (przepis 3) |
| `link.exe not found` w Ruście | target GNU zamiast MSVC | `--target x86_64-pc-windows-msvc` |
| kod -1073741515 (0xC0000135) | brak bibliotek VC++ na czystym Windows | `/MT` albo biblioteki obok programu; inne kody w `references/diagnoza.md` |
| wzorzec nie działa po 30.12.2026 | wygasła wersja próbna systemu | odbudowa wzorca (README-budowa), zgłoszenie właścicielowi |

## Pliki paczki

- `references/dotnet-i-maui.md`: testy i publikacja .NET, WPF i WinForms, MAUI-Windows (WinUI 3) z jego pułapkami; czytaj, gdy budujesz aplikację .NET.
- `references/msvc-flutter-tauri.md`: środowisko MSVC, C i C++, Flutter, Tauri, Electron, moduły natywne Node, Rust MSVC kontra GNU; czytaj przy budowie natywnej.
- `references/instalatory.md`: MSI (WiX 5), NSIS, MSIX, kody `msiexec`, cicha instalacja i odinstalowanie; czytaj, gdy sprawdzasz albo budujesz instalator.
- `references/pulpit-i-sterowanie.md`: okno na pulpicie, zrzuty, `vnc`, wklejanie polskich znaków, kodowanie wyjścia i BOM; czytaj przy teście interfejsu.
- `references/diagnoza.md`: kody błędów systemu, dziennik zdarzeń, skan Defendera, SmartScreen; czytaj, gdy program pada na Windows.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-windows` · danaco-id-1038 · plik `SKILL.md`

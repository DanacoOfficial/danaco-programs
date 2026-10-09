---
name: maszyna-windows
description: "Windows 11 strefy środowisk Danaco (dockurr/windows, QEMU/KVM; vCPU = wszystkie wątki serwera z niską wagą, pamięć do 32 GB z balonem) do budowy i testów aplikacji: każda sesja startuje z czystego obrazu wzorcowego w ok. 20 s i po końcu znika cała; dwie maszyny na jednym wzorcu, kolejka z priorytetami (produkcja Nexusa > admin > agent > danaco-server > przedsionek). Program z /danaco-nexus/danaco-programs do przeróbki: przeslij-program (przeróbki programów tylko w maszynie). W Windows: .NET SDK 8 i 10 (konsola, WPF, WinForms, WinUI 3, MAUI-Windows), Node LTS, Python 3.13, Rust (GNU i target MSVC), Go, Flutter stable, git, WiX 5, NSIS, Visual Studio Build Tools 2022 (MSVC, Windows 11 SDK: signtool, makeappx) i Tauri CLI 2; konto danaco ma pełne uprawnienia administratora (UAC wyłączony). Przesłanie projektu do C:\\praca, PowerShell z kodem wyjścia, pobranie wyników (exe, msi, msix, logi testów), program z oknem na pulpicie, zrzuty ekranu, mysz i klawiatura. Użyj, gdy program trzeba zbudować albo sprawdzić na prawdziwym Windows: „zbuduj na Windows”, „przetestuj instalator”, „zrzut ekranu aplikacji na Windows”. Konta serwera: polecenie maszyna-windows / danaco-srodowisko windows; Nexus: narzędzie srodowisko. Nie stawiaj własnych maszyn Windows obok strefy."
strefa: windows
system: "Windows 11"
opis_maszyny: "Windows 11 z uprawnieniami administratora do budowy i testów aplikacji .NET (WPF, WinUI, MAUI), Flutter-Windows, Tauri, Electron, C/C++ (MSVC), Rust i Go oraz instalatorów MSI/NSIS/MSIX: PowerShell, pulpit, zrzuty ekranu, mysz i klawiatura."
nakladka: maszyna-windows
license: "Windows 11 Enterprise Evaluation – licencja ewaluacyjna Microsoftu (90 dni, tylko testy i ocena); dockurr/windows – MIT; vncdotool – MIT; QEMU – GPL v2; WiX 5 – MS-RL; NSIS – zlib; .NET SDK – MIT; Visual Studio Build Tools 2022 – licencja Visual Studio (sekcja 7); Windows SDK – licencja Windows SDK."
---

# maszyna-windows – Windows 11 strefy środowisk

## 1. Zasada: jeden wzorzec, dwie maszyny, sesje jednorazowe, kolejka z priorytetami

Windows działa w **strefie środowisk `windows`** usługi `danaco-srodowiska`. Strefa ma jeden **obraz
wzorcowy** (tylko do odczytu, 32,2 GB) i dwa **gniazda** — dwie maszyny, każda na własnej, cienkiej
warstwie różnicowej qcow2 nad tym samym wzorcem. Po `stop` warstwa i katalog wymiany gniazda są usuwane
— następna sesja dostaje czysty system. Czego nie pobierzesz przed końcem sesji, przepada.

- Gdy oba gniazda pracują, `start` czeka w kolejce. Kolejność: produkcja Nexusa > `admin` > `agent` >
  danaco-server > przedsionek Nexusa; `agent`, danaco-server i przedsionek zajmują najwyżej jedno gniazdo
  naraz, więc produkcja i właściciel zawsze mają drugie.
- Limity sesji wg roli (bezczynność / długość): Nexus 15 min / 2 h, admin 30 min / 4 h, agent 20 min / 2 h,
  danaco-server i przedsionek 15 min / 1 h. Strażnik usługi kończy sesję sam.
- Zasoby (zasada „priorytety, nie sztywny podział”): maszyna widzi 32 vCPU i do 32 GB RAM. Przy ciszy na
  serwerze bierze pełną moc (pomiar: 28,9 rdzenia); przy obciążeniu produkcji oddaje procesor (pomiar:
  0,3 rdzenia), a balon virtio oddaje pamięć hostowi, gdy zajętość pamięci serwera przekracza 60%.
- **Przeróbki programów z `/danaco-nexus/danaco-programs` wyłącznie w maszynie:** `maszyna-windows przeslij-program
  kod/<program>` kopiuje program do `C:\praca\programy\<nazwa>` (bez plików z danymi logowania i bez
  dowiązań); katalog programów zostaje tylko do odczytu.
- **Nie stawiaj** drugiej maszyny Windows ani emulatora obok strefy (własny `docker run dockurr/windows`,
  QEMU, obrazy `.qcow2`/`.vhdx`): kontrola `danaco-srodowiska-kontrola` zgłasza to alarmem.
- Nexus używa tej samej strefy narzędziem `srodowisko` (model w piaskownicy nie ma Dockera ani KVM).

| Zadanie | Narzędzie |
|---|---|
| Budowa i test aplikacji .NET / Flutter / Tauri / Electron / C++ / Rust / Go na Windows | **maszyna-windows** |
| Szybka próba programu konsolowego `.exe` | `wine` (skill `windows-krzyzowo-z-linuksa`) |
| Kompilacja Go/Rust dla Windows bez maszyny | `GOOS=windows go build`, `cargo build --target x86_64-pc-windows-gnu`, `cargo-xwin` |
| Testy stron w przeglądarkach | `playwright` |
| Usługa działająca na stałe | nie – sesje są jednorazowe, licencja ewaluacyjna |

## 2. Polecenia (konta admin i agent)

`maszyna-windows <op>` to skrót `danaco-srodowisko windows <op>`.

| Polecenie | Działanie |
|---|---|
| `maszyna-windows start [--czekaj S]` | sesja z czystego wzorca (ok. 20 s); czeka w kolejce |
| `maszyna-windows stop` | koniec sesji: maszyna i wszystkie jej dane znikają |
| `maszyna-windows stan` | strefa, sesja, kolejka, wzorzec, wolne miejsce |
| `maszyna-windows przeslij <katalog> [--zastap]` | katalog (bez dowiązań) do `C:\praca`; `--zastap` = kopia lustrzana |
| `maszyna-windows przeslij-program <kod/program albo polecenie>` | program z `/danaco-nexus/danaco-programs` do `C:\praca\programy\<nazwa>` (tam go przerabiasz) |
| `maszyna-windows ssh '<PowerShell>' [--czas S] [--pulpit]` | polecenie w `C:\praca`, wyjście na żywo, kod wyjścia programu; `--pulpit` = program z oknem w sesji pulpitu |
| `maszyna-windows pobierz <ścieżka>... --do <katalog>` | wyniki z `C:\praca` (gwiazdka w nazwie dozwolona) |
| `maszyna-windows ekran plik.png` | zrzut ekranu 1280×800 |
| `maszyna-windows vnc move X Y click 1 type tekst paste 'tekst' key enter pause 1` | mysz i klawiatura; `paste` wkleja przez schowek (polskie znaki, `@`) |
| `danaco-srodowisko windows migawka lista` | kopie wzorca (punkty powrotu) |
| `danaco-srodowisko windows wzorzec-aktualizuj` → zmiany → `wzorzec-zatwierdz` / `wzorzec-odrzuc` | świadoma zmiana wzorca (tylko admin, przy pustej strefie; przed zatwierdzeniem powstaje migawka) |
| `danaco-srodowisko windows sumy-wzorca` | skróty SHA-256 plików wzorca (kontrola czystości; admin) |
| `danaco-srodowisko windows stop --wymus --gniazdo N` | admin: koniec cudzej sesji w gnieździe N |

Kod wyjścia `ssh` to kod polecenia w Windows (124 = przekroczony czas). Ścieżki pobierania są względne
wobec `C:\praca`; `..`, ścieżki bezwzględne i dowiązania są odrzucane.

Nexus: narzędzie `srodowisko` ze `strefa: windows` — `start`, `przeslij`, `przeslij_program`,
`polecenie` (PowerShell, `pulpit: true` dla okna), `ekran`, `sterowanie` (akcje `klik`, `ruch`, `pisz`,
`wklej`, `klawisz`), `pobierz` (do `wyniki-windows/` projektu), `koniec`. Zasady wspólne wszystkich
maszyn: skill `maszyny-wirtualne`; programy we wzorcu i limity: wykaz maszyny (`maszyna`, strefa
`windows`).

## 3. Co jest w Windows (wzorzec z 03.10.2026)

Pełny, aktualny wykaz z wersjami i brakami: wykaz maszyny (`maszyna` ze strefą `windows`; źródło
`/danaco-nexus/danaco-services/vm-broker/WZORZEC-NARZEDZIA.md`). Najważniejsze:

| Narzędzie | Wersja / uwagi |
|---|---|
| .NET SDK | 8.0.425 i 10.0.401; obciążenie `maui-windows` |
| Node.js | 24 LTS (npm) |
| Python | 3.13 (`C:\Program Files\Python313`) |
| Rust | stable, host `x86_64-pc-windows-gnu` (MinGW) + target `x86_64-pc-windows-msvc` (`--target`) |
| Go | 1.27.1 (`C:\tools\go`) |
| Flutter | stable 3.47 (`C:\tools\flutter`), `--enable-windows-desktop` |
| Visual Studio Build Tools 2022 17.14 | MSVC v143 (`cl`, `link`, `msbuild`), Windows 11 SDK 10.0.26100.0 (`signtool`, `makeappx`) |
| Tauri CLI | 2.12.1 (`cargo tauri`) |
| git, WiX 5.0.2 (`wix`), NSIS (`makensis`), WebView2 Runtime | WiX 5 celowo: v6+ ma opłatę OSMF |

`cl`, `signtool` i `makeappx` nie są w PATH sesji SSH — środowisko MSVC daje `VsDevCmd.bat` (przepis 7);
`cargo`, `flutter build windows` i Tauri znajdują MSVC same (`vswhere`). Brak: certyfikatu podpisu kodu
(osobny zakup) i licencji Windows do wydań dla klientów (maszyna to Enterprise Evaluation).

**Uprawnienia administratora.** Konto `danaco` należy do `BUILTIN\Administrators`, UAC wyłączony
(`EnableLUA=0`), `LocalAccountTokenFilterPolicy=1` — polecenia z `ssh` mają pełny token (High Mandatory
Level): instalacja programów, zapis w `C:\Windows`, usługi, rejestr HKLM. Wszystko znika po `stop`;
uprawnienia nie sięgają serwera. Procedura odtworzenia wzorca:
`/danaco-nexus/danaco-programs/kod/maszyna-windows/README-budowa.md`.

## 4. Przepisy

### Przepis 1. .NET: budowa, test, publikacja

```bash
maszyna-windows start
maszyna-windows przeslij ./aplikacja
maszyna-windows ssh 'dotnet test -c Release --logger trx --results-directory TestResults; dotnet publish -c Release -r win-x64 -o publish'
maszyna-windows pobierz publish TestResults --do ./wyniki-windows
maszyna-windows stop
```

Konsola .NET 10: `dotnet run` ok. 7 s w czystej sesji (z odtworzeniem pakietów).

MAUI-Windows (WinUI 3): szablon `dotnet new maui` celuje też w Android/iOS — zostaw w `<TargetFrameworks>`
tylko `net10.0-windows10.0.19041.0`, buduj `dotnet build -f net10.0-windows10.0.19041.0
-p:WindowsPackageType=None` (ok. 35 s z odtworzeniem) i uruchamiaj `bin\…\win-x64\<App>.exe`.
Sam `dotnet publish -o` bez pakietu MSIX dał wyjątek `0xC000027B` w `Microsoft.UI.Xaml.dll` (brak
`resources.pri`) — do wydania pakuj MSIX albo kopiuj cały katalog wyjścia budowy.

### Przepis 2. Program z oknem i test interfejsu

```bash
maszyna-windows ssh 'dotnet build -c Release -o out'
maszyna-windows ssh --pulpit '& .\out\Okno.exe'        # wraca od razu; wyjście w C:\praca\.srodowisko\okno-*.log
sleep 5; maszyna-windows ekran przed.png               # obejrzyj, współrzędne bierz ze zrzutu
maszyna-windows vnc move 640 359 click 1 pause 1
maszyna-windows ekran po.png
```

Procesy z `ssh` działają w sesji 0 (bez pulpitu) — okno widać tylko przy `--pulpit` (zadanie
harmonogramu w sesji konsoli). `Get-Process` z SSH pokazuje `MainWindowHandle 0` także dla widocznego
okna — wierz zrzutowi ekranu.

### Przepis 3. Brakujące biblioteki – kod 0xC0000135

`kod: -1073741515` = `0xC0000135` (STATUS_DLL_NOT_FOUND): program zbudowany z `/MD` bez bibliotek VC++
na czystym Windows. Rozwiązanie: `/MT` albo biblioteki obok programu. Inne kody: `0xC000007B`
(mieszanie 32/64 bit), `0xC0000005` (naruszenie dostępu; dziennik Application, Id 1000).

### Przepis 4. Instalator MSI / NSIS / MSIX

```bash
maszyna-windows ssh 'wix build Produkt.wxs -o produkt.msi; $p = Start-Process msiexec -ArgumentList "/i produkt.msi /qn /l*v instalacja.log" -Wait -PassThru; "kod: $($p.ExitCode)"'
maszyna-windows pobierz produkt.msi instalacja.log --do ./wyniki-windows
```

Kody `msiexec`: 0 sukces, 1603 błąd (szukaj `Return value 3` w dzienniku), 1618 trwa inna instalacja,
3010 wymagany restart. NSIS: `makensis skrypt.nsi`, cicha instalacja `/S`. MSIX: `makeappx pack /d
pakiet /p aplikacja.msix` w środowisku `VsDevCmd.bat` (przepis 7); podpis `signtool sign` wymaga
certyfikatu (osobny zakup).

### Przepis 5. Polskie znaki i BOM

Usługa ustawia `[Console]::OutputEncoding` na UTF-8. `Out-File -Encoding utf8` w PowerShell 5.1 dodaje
BOM — pisz `[IO.File]::WriteAllText(ścieżka, tekst)`. Do pól tekstowych w oknach używaj `paste`, nie
`type` (vncdo gubi znaki spoza ASCII i `@`).

### Przepis 6. Defender

`& "C:\Program Files\Windows Defender\MpCmdRun.exe" -Scan -ScanType 3 -File <plik> -DisableRemediation`
— „found no threats” nie chroni przed SmartScreen (reputacja i podpis cyfrowy, nie skan).

### Przepis 7. MSVC, Flutter-Windows i Tauri

```bash
maszyna-windows ssh '$vs = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -products * -latest -property installationPath; cmd /c "`"$vs\Common7\Tools\VsDevCmd.bat`" -arch=x64 -no_logo && cl /nologo hello.c && signtool /?"'
maszyna-windows ssh 'flutter build windows --release'                     # MSVC znajduje sam
maszyna-windows ssh 'cargo tauri build --target x86_64-pc-windows-msvc'   # Tauri: target MSVC + WebView2
maszyna-windows pobierz build/windows/x64/runner/Release --do ./wyniki-windows
```

Sprawdzone w sesji 03.10.2026: `cl /nologo hello.c`, `signtool /?`, `makeappx /?`, `cargo tauri --version`
(2.12.1), `flutter doctor` (`[√] Visual Studio - develop Windows apps`); pełne `flutter build windows`
i `cargo tauri build` to polecenia wzorcowe — przy pierwszym użyciu sprawdź kod wyjścia i dziennik.
`cl`, `link`, `signtool`, `makeappx` działają tylko w środowisku `VsDevCmd.bat -arch=x64` (jeden
`cmd /c "… && …"`). Rust domyślnie buduje zestawem GNU — dla MSVC podaj `--target x86_64-pc-windows-msvc`.
Moduły natywne Node (`node-gyp`) i C++ — także w środowisku `VsDevCmd.bat`.

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak Twojej sesji w strefie windows` | nie było `start` albo sesja wygasła | `maszyna-windows start` (od nowa: czysty system) |
| `strefa windows jest zajęta` | sesję ma inne zadanie | `start --czekaj 3600` albo później |
| `niedozwolona ścieżka wyników` | `..`, `C:\…`, `\\…` | ścieżki względne wobec `C:\praca` |
| kod 124 | przekroczony `--czas` | dłuższy limit (do 7200 s) |
| `'cl' is not recognized` / brak `signtool` | polecenie poza środowiskiem MSVC | `VsDevCmd.bat -arch=x64` (przepis 7) |
| `linker link.exe not found` w Rust | target GNU vs MSVC | `--target x86_64-pc-windows-msvc` |
| Ewaluacja wygasła | 90 dni od instalacji wzorca (ok. 30.12.2026) | nowa instalacja wzorca (README-budowa) albo licencja |

## 6. Checklista

- [ ] `stan`: strefa wolna albo świadomie czekasz w kolejce.
- [ ] Projekt przez `przeslij`, wyniki przez `pobierz` — przed `stop`.
- [ ] Kod wyjścia każdego kroku sprawdzony; logi testów pobrane.
- [ ] Na końcu `stop` (inni czekają w kolejce).

## 7. Licencja

Windows 11 Enterprise Evaluation – 90 dni, wyłącznie testy i ocena; wydania dla klientów wymagają
licencji Windows dla maszyn budujących i certyfikatu podpisu kodu (decyzja właściciela). Visual Studio
Build Tools 2022 (instalacja: decyzja właściciela z 03.10.2026) – licencja Visual Studio: do budowy
oprogramowania komercyjnego potrzebna ważna licencja Visual Studio (Community tylko w małej firmie albo
OSS/nauka; inaczej subskrypcja Professional/Enterprise na użytkownika, także dla zautomatyzowanej budowy).
Windows SDK – licencja Windows SDK. dockurr/windows – MIT; vncdotool – MIT; QEMU – GPL v2; WiX 5 – MS-RL;
NSIS – zlib; .NET – MIT; Flutter – BSD-3; Tauri CLI – MIT/Apache-2.0; Go – BSD-3.

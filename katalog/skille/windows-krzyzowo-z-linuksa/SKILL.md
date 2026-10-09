---
name: windows-krzyzowo-z-linuksa
description: "Paczka czterech narzędzi do budowania i pakowania oprogramowania Windows na Linuksie — x86_64-w64-mingw32-gcc (kompilator krzyżowy C/C++ do PE/EXE/DLL), wine (uruchamia i testuje wynikowe programy Windows bez maszyny wirtualnej), makensis (instalator .exe ze skryptu NSIS) i wixl (instalator .msi z pliku WiX, msitools). Sięgaj po ten skill przy \"skompiluj to na Windows z Linuksa\", \"zbuduj instalator .exe/.msi dla klienta\", \"sprawdź, czy ten .exe w ogóle się uruchamia\" — kompletny łańcuch: źródło C/C++ → binarka Windows → przetestowana pod Wine → zapakowana w instalator."
---

# mingw-w64, wine, makensis, wixl — tworzenie oprogramowania Windows na Linuksie

## 1. Do czego służą i kiedy sięgać

Cztery narzędzia tworzące razem pełny **łańcuch budowy oprogramowania dla Windows bez posiadania
maszyny z Windows**: kompilacja krzyżowa → test uruchomieniowy → pakowanie w instalator (w dwóch
konkurencyjnych formatach, NSIS i MSI):

- **x86_64-w64-mingw32-gcc** — kompilator GCC skonfigurowany do generowania natywnych plików PE
  (`.exe`, `.dll`) dla Windows 64-bit, uruchamiany na Linuksie. To **nie** jest emulacja — wynikowy
  plik jest prawdziwą, natywną binarką Windows, identyczną w działaniu do skompilowanej przez
  Visual Studio (poza drobnymi różnicami ABI w rzadkich przypadkach C++ z wyjątkami między różnymi
  kompilatorami).
- **wine** — warstwa zgodności Windows na Linuksie: uruchamia skompilowane `.exe` **bezpośrednio**,
  bez wirtualizacji całego systemu operacyjnego — najszybszy sposób sprawdzenia na tym serwerze,
  czy zbudowany program w ogóle działa, zanim trafi do rąk klienta z prawdziwym Windows.
- **makensis** — kompilator skryptów NSIS (Nullsoft Scriptable Install System) do klasycznego
  instalatora `.exe` z kreatorem (strony, licencja, wybór katalogu, skróty) — format używany m.in.
  przez Danaco do dystrybucji własnych narzędzi klienckich.
- **wixl** (część `msitools`) — budowniczy plików `.msi` z deklaratywnego opisu WiX (XML) — format
  preferowany w środowiskach korporacyjnych/Active Directory (instalacja cicha przez `msiexec`,
  wdrażanie przez GPO), alternatywa dla NSIS gdy klient wymaga konkretnie MSI.

**Mocne strony całego łańcucha:**
- Zero potrzeby maszyny wirtualnej Windows czy licencji Windows do budowy i wstępnego testu —
  cały cykl mieści się w piaskownicy Linux tego serwera.
- `wine` pozwala **natychmiast** zweryfikować, że binarka faktycznie się uruchamia i drukuje
  oczekiwane wyjście, zanim poświęci się czas na pakowanie w instalator.
- Oba formaty instalatora (NSIS przez `makensis`, MSI przez `wixl`) pokrywają praktycznie wszystkie
  wymagania dystrybucji oprogramowania Windows spotykane u klientów Danaco.

**Kiedy NIE używać i czym zastąpić:**
- Aplikacje .NET/C# → `dotnet publish -r win-x64` (własny cross-compiling .NET, nie mingw) — mingw
  jest do C/C++, nie do CLR.
- Aplikacje Rust na Windows MSVC (nie mingw ABI) → `cargo-xwin` (skill
  `cargo-kompilacja-krzyzowa`) — mingw-w64 daje ABI GNU, część bibliotek zamkniętych (sterowniki,
  niektóre SDK) wymaga wprost ABI MSVC, do tego służy `cargo-xwin`.
- Testowanie **interaktywnego** GUI Windows z pełną wiernością wizualną → prawdziwa maszyna
  wirtualna Windows (poza zakresem tego serwera) — `wine` jest świetne do weryfikacji, że program
  się uruchamia i działa logicznie, ale nie gwarantuje identycznego wyglądu z natywnym Windows.
- Aplikacje Tauri/Electron na Windows → `tauri build --target x86_64-pc-windows-msvc` / budowa
  natywna Electron ma własne, wbudowane wsparcie cross-compilation, zwykle prostsze niż ręczne
  mingw dla tych frameworków.
- Instalator z podpisem cyfrowym Authenticode → poza zakresem tych narzędzi (wymaga certyfikatu
  code-signing i `osslsigncode`/prawdziwego Windows SDK) — `makensis`/`wixl` budują niepodpisany
  instalator, podpisywanie to osobny krok poza tym serwerem.

## 2. Uruchamianie na serwerze Nexusa

```
$ x86_64-w64-mingw32-gcc --version | head -1
x86_64-w64-mingw32-gcc (GCC) 13-win32
$ wine --version
wine-11.0 (WineHQ wine-stable 11.0.0.0~resolute-1)
$ makensis -VERSION
v3.10
$ wixl --version
0.106
```

Wszystkie cztery to pakiety systemowe (`/usr/bin/...`), poza `/danaco-nexus/danaco-programs` — migracja układu
katalogów ich nie dotyczy. Praca **wymaga obsługi ekranu dla `wine`** (nawet dla programu
konsolowego wine potrafi próbować zainicjować podsystemy graficzne) — zawsze uruchamiaj przez
`xvfb-run -a wine ...`, zgodnie z ogólną zasadą serwera dla programów z oknem. `mingw`, `makensis` i
`wixl` są w pełni bezokienne.

**Ważne dla `wine`: ustaw `WINEPREFIX` na katalog w obrębie zadania**, nie polegaj na domyślnym
`~/.wine` — pierwsze uruchomienie tworzy nowy prefiks (kilka-kilkanaście sekund), a różne,
niepowiązane zadania na tym samym koncie usługowym nie powinny dzielić jednego prefiksu Wine
(ryzyko konfliktu rejestru/zainstalowanych „programów” między zadaniami). Do programów czysto
konsolowych, bez potrzeby żadnych bibliotek Windows poza podstawowym `msvcrt`, `WINEDEBUG=-all`
znacząco skraca log (domyślnie Wine jest **bardzo** rozwlekłe w stderr).

## 3. Przegląd opcji istotnych w praktyce

### x86_64-w64-mingw32-gcc

| Opcja | Znaczenie |
|---|---|
| (domyślnie) | linkowanie dynamiczne względem `msvcrt`/`kernel32` (zawsze dynamiczne — to biblioteki systemowe Windows, nigdy nie są linkowane statycznie) |
| `-static` | statyczne linkowanie **własnych zależności GCC** (`libgcc`, `libstdc++`, `winpthreads`) — istotne dla C++ z wyjątkami/wątkami, żeby nie wymagać dodatkowych DLL-i obok `.exe`; dla trywialnego programu w C bez tych zależności może nie zmienić rozmiaru pliku wynikowego (potwierdzone testem, patrz przepis 2) |
| `-mwindows` | buduje aplikację GUI (bez okna konsoli) zamiast domyślnej aplikacji konsolowej |
| `-shared -o nazwa.dll` | buduje bibliotekę DLL zamiast `.exe` |
| `-municode` | używa `wmain`/szerokich znaków (UTF-16) jako punktu wejścia — ważne przy obsłudze ścieżek/argumentów z polskimi znakami na Windows |
| `x86_64-w64-mingw32-windres` | (osobne narzędzie z tego samego pakietu) kompiluje zasoby `.rc` (ikony, wersje, manifesty) do `.o` dołączanego do linkowania |

### wine

| Element | Znaczenie |
|---|---|
| `WINEPREFIX=ścieżka` | izolowane „środowisko Windows” (rejestr, C:\, zainstalowane komponenty) — jeden na projekt/zadanie |
| `WINEDEBUG=-all` | wycisza kanały debugowania (domyślnie bardzo rozwlekłe) |
| `WINEARCH=win64`/`win32` | architektura nowego prefiksu (domyślnie 64-bit na tym systemie) |
| `wine cmd /c polecenie` | uruchomienie polecenia powłoki Windows (`cmd.exe`) wewnątrz prefiksu — przydatne do skryptów `.bat` |
| `winecfg` | (GUI) konfiguracja prefiksu — przez `xvfb-run`, rzadko potrzebne dla prostych testów konsolowych |
| kod wyjścia procesu | **przezroczyście propagowany** z programu Windows do powłoki Linux (potwierdzone testem) — `wine program.exe; echo $?` daje realny kod wyjścia programu, przydatne do automatycznych bramek testowych |

### makensis

| Element (składnia .nsi) | Znaczenie |
|---|---|
| `OutFile "nazwa.exe"` | nazwa wynikowego instalatora |
| `InstallDir "$PROGRAMFILES\Nazwa"` | domyślny katalog docelowy |
| `Section "Nazwa" ... SectionEnd` | blok instalacyjny — pliki, wpisy rejestru, skróty |
| `Section "Uninstall" ... SectionEnd` | **wymagane**, jeśli którykolwiek `Section` instalacyjny wywołuje `WriteUninstaller` — patrz pułapka w przepisie 3 |
| `SetOutPath "$INSTDIR"` | katalog docelowy dla kolejnych `File` |
| `File "sciezka\plik"` | dołącza plik do instalatora i kopiuje go przy instalacji |
| `WriteUninstaller "$INSTDIR\uninstall.exe"` | generuje deinstalator jako osobny plik `.exe` |
| `makensis -V4 skrypt.nsi` | poziom gadatliwości logu (0=cichy, 4=pełny) |
| `/etc/nsisconf.nsh` | globalna konfiguracja NSIS na tym systemie (wczytywana automatycznie przed skryptem) |

### wixl

| Element (składnia .wxs) | Znaczenie |
|---|---|
| `<Product Id="*" ...>` | `Id="*"` generuje losowy GUID produktu przy każdej budowie — dla **aktualizacji** istniejącej instalacji (nie świeżej instalacji) potrzebny stały `UpgradeCode` (jest, ale osobno od `Product Id`) |
| `<Package InstallerVersion="200" Compressed="yes"/>` | metadane pakietu MSI |
| `<Directory>`/`<Component>`/`<File>` | drzewo katalogów docelowych i przypisanych do nich plików — każdy `Component` potrzebuje unikalnego `Guid` |
| `<Feature>`/`<ComponentRef>` | które komponenty wchodzą w skład której „funkcji” instalatora (widoczne w niestandardowej instalacji z wyborem składników) |
| `<Shortcut Advertise="yes">` | skrót w Menu Start powiązany z plikiem — `Advertise="yes"` to wzorzec zalecany przez Windows Installer (samonaprawa skrótu) |
| `wixl -v plik.wxs -o wynik.msi` | `-v` = szczegółowy log budowy |
| `msiinfo suminfo plik.msi` | (osobne narzędzie z `msitools`) odczyt podsumowania metadanych gotowego MSI — do weryfikacji wyniku |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `windows-krzyzowo-z-linuksa/proby/`.

### Przepis 1 — kompilacja krzyżowa prostego programu C

```
cat > hello.c <<'EOF'
#include <stdio.h>
int main(){ printf("Hello Windows z Linuksa\n"); return 0; }
EOF
x86_64-w64-mingw32-gcc -O2 -o hello.exe hello.c
file hello.exe
```
**Wynik potwierdzony testem:** `hello.exe: PE32+ executable for MS Windows 5.02 (console), x86-64,
18 sections` — prawdziwa, natywna binarka Windows 64-bit, zbudowana w ułamku sekundy.

### Przepis 2 — wariant statyczny (i realna różnica, jakiej oczekiwać)

```
x86_64-w64-mingw32-gcc -O2 -static -o hello_static.exe hello.c
ls -la hello.exe hello_static.exe
```
**Wynik potwierdzony testem:** oba pliki **identycznego rozmiaru** (125 034 B) — dla tak trywialnego
programu (sam `printf`, bez C++/wątków) `-static` nie zmienia nic, bo jedyne biblioteki, z jakimi
program się łączy (`kernel32`, `msvcrt`), to zawsze-dynamiczne biblioteki systemowe Windows, których
nie da się (i nie trzeba) statycznie zaszywać. **Praktyczny wniosek:** `-static` ma realne znaczenie
dopiero dla programów C++ używających wyjątków/RTTI (`libstdc++`) albo wielowątkowych
(`winpthreads`) — tam różnica bywa megabajtowa, bo eliminuje zależność od dodatkowych DLL-i, które
trzeba by inaczej dołączyć obok `.exe` (`libgcc_s_seh-1.dll`, `libstdc++-6.dll`).

### Przepis 3 — uruchomienie zbudowanego programu pod Wine

```
export WINEPREFIX="$PWD/wineprefix"
export WINEDEBUG=-all
xvfb-run -a wine hello.exe
```
**Wynik potwierdzony testem:** `Hello Windows z Linuksa` na stdout — pełny, poprawny przebieg:
utworzenie nowego prefiksu (`wine: created the configuration directory ...`), uruchomienie binarki,
prawidłowe wyjście. To najszybszy sposób weryfikacji „czy w ogóle działa” przed przejściem do
pakowania w instalator.

### Przepis 4 — propagacja kodu wyjścia z Wine

```
xvfb-run -a wine hello.exe; echo "kod wyjscia: $?"
```
**Wynik potwierdzony testem:** `kod wyjscia: 0` — Wine przezroczyście przekazuje kod wyjścia
programu Windows do powłoki Linux, co pozwala budować automatyczne testy (`wine test.exe && echo
OK || echo FAIL`) bez ręcznego sprawdzania logów.

### Przepis 5 — instalator NSIS: typowy błąd i poprawka (WriteUninstaller bez sekcji Uninstall)

```
cat > zle.nsi <<'EOF'
OutFile "zle.exe"
InstallDir "$PROGRAMFILES\DanacoTest"
Section
  SetOutPath "$INSTDIR"
  File "hello.exe"
  WriteUninstaller "$INSTDIR\uninstall.exe"
SectionEnd
EOF
makensis zle.nsi
```
**Wynik potwierdzony testem:** `Error: no Uninstall section specified, but WriteUninstaller used 1
time(s)` — `makensis` **odmawia zbudowania** instalatora, jeśli skrypt wywołuje
`WriteUninstaller`, ale nie definiuje odpowiadającej sekcji `Section "Uninstall"`. To bardzo częsty
błąd przy pierwszym kontakcie ze składnią NSIS.

### Przepis 6 — instalator NSIS: poprawna wersja z sekcją Uninstall

```
cat > instalator.nsi <<'EOF'
OutFile "instalator.exe"
InstallDir "$PROGRAMFILES\DanacoTest"
Section "Glowna"
  SetOutPath "$INSTDIR"
  File "hello.exe"
  WriteUninstaller "$INSTDIR\uninstall.exe"
SectionEnd
Section "Uninstall"
  Delete "$INSTDIR\hello.exe"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
EOF
makensis instalator.nsi
file instalator.exe
```
**Wynik potwierdzony testem:** budowa zakończona sukcesem (`Output: "instalator.exe"`, rozmiar
całkowity 160 185 B przy kompresji zlib), `file` potwierdza `PE32 executable ... Nullsoft Installer
self-extracting archive`. Sekcja deinstalacji **usuwa dokładnie to, co instalacyjna wgrała** —
dobra praktyka: trzymaj listę plików w jednym miejscu (zmienna/include), żeby `Section` i `Section
"Uninstall"` nie rozjechały się przy rozbudowie instalatora.

### Przepis 7 — instalator MSI: minimalny przykład

```
cat > produkt.wxs <<'EOF'
<?xml version="1.0"?>
<Wix xmlns="http://schemas.microsoft.com/wix/2006/wi">
  <Product Id="*" Name="DanacoTest" Language="1033" Version="1.0.0.0"
           Manufacturer="Danaco" UpgradeCode="12345678-1234-1234-1234-123456789012">
    <Package InstallerVersion="200" Compressed="yes"/>
    <Media Id="1" Cabinet="produkt.cab" EmbedCab="yes"/>
    <Directory Id="TARGETDIR" Name="SourceDir">
      <Directory Id="ProgramFilesFolder">
        <Directory Id="INSTALLDIR" Name="DanacoTest">
          <Component Id="MainExecutable" Guid="87654321-4321-4321-4321-210987654321">
            <File Id="HelloExe" Source="hello.exe" KeyPath="yes"/>
          </Component>
        </Directory>
      </Directory>
    </Directory>
    <Feature Id="MainFeature" Title="Main" Level="1">
      <ComponentRef Id="MainExecutable"/>
    </Feature>
  </Product>
</Wix>
EOF
wixl -v produkt.wxs -o produkt.msi
msiinfo suminfo produkt.msi
```
**Wynik potwierdzony testem:** budowa bez błędów (`Loading produkt.wxs... Building produkt.msi...
Writing produkt.msi...`), `msiinfo suminfo` potwierdza poprawne metadane (`Subject: DanacoTest`,
`Name of Creating Application: msitools 0.106`, `Template: Intel;1033`).

### Przepis 8 — instalator MSI ze skrótem w Menu Start

```
cat > produkt2.wxs <<'EOF'
<?xml version="1.0"?>
<Wix xmlns="http://schemas.microsoft.com/wix/2006/wi">
  <Product Id="*" Name="DanacoTest2" Language="1033" Version="1.0.0.0"
           Manufacturer="Danaco" UpgradeCode="22345678-1234-1234-1234-123456789099">
    <Package InstallerVersion="200" Compressed="yes"/>
    <Media Id="1" Cabinet="produkt2.cab" EmbedCab="yes"/>
    <Directory Id="TARGETDIR" Name="SourceDir">
      <Directory Id="ProgramFilesFolder">
        <Directory Id="INSTALLDIR" Name="DanacoTest2">
          <Component Id="MainExecutable" Guid="98765432-4321-4321-4321-210987654322">
            <File Id="HelloExe" Source="hello.exe" KeyPath="yes">
              <Shortcut Id="StartMenuShortcut" Directory="ProgramMenuFolder"
                        Name="Danaco Test" WorkingDirectory="INSTALLDIR" Advertise="yes"/>
            </File>
          </Component>
        </Directory>
      </Directory>
      <Directory Id="ProgramMenuFolder"/>
    </Directory>
    <Feature Id="MainFeature" Title="Main" Level="1">
      <ComponentRef Id="MainExecutable"/>
    </Feature>
  </Product>
</Wix>
EOF
wixl produkt2.wxs -o produkt2.msi
file produkt2.msi
```
**Wynik potwierdzony testem:** budowa bez błędów, plik MSI poprawny (`Composite Document File V2...
MSI Installer`). Element `<Shortcut>` zagnieżdżony wewnątrz `<File>` z `Advertise="yes"` to
zalecany przez dokumentację WiX wzorzec „samonaprawiającego się” skrótu — Windows Installer sam
dba o jego spójność przy naprawie/aktualizacji instalacji.

### Przepis 9 — zasoby Windows: informacje o wersji pliku (windres) wkompilowane w .exe

```
cat > wersja.rc <<'EOF'
1 VERSIONINFO
FILEVERSION 1,0,0,0
PRODUCTVERSION 1,0,0,0
BEGIN
    BLOCK "StringFileInfo"
    BEGIN
        BLOCK "040904b0"
        BEGIN
            VALUE "CompanyName", "Danaco"
            VALUE "FileDescription", "Test aplikacji"
            VALUE "FileVersion", "1.0.0.0"
            VALUE "ProductName", "DanacoTest"
            VALUE "ProductVersion", "1.0.0.0"
        END
    END
    BLOCK "VarFileInfo"
    BEGIN
        VALUE "Translation", 0x409, 1200
    END
END
EOF
x86_64-w64-mingw32-windres wersja.rc -O coff -o wersja.o
x86_64-w64-mingw32-gcc -O2 -o hello_wersja.exe hello.c wersja.o
file hello_wersja.exe
```
**Wynik potwierdzony testem:** kompilacja zasobu i linkowanie bez błędu, `file` potwierdza
poprawny plik PE32+. Na prawdziwym Windows Właściwości pliku → zakładka Szczegóły pokaże
`CompanyName`/`FileDescription`/`FileVersion` wpisane w `.rc` — standardowy sposób nadania
programowi Windows tożsamości widocznej dla użytkownika końcowego (nazwa producenta, wersja) bez
potrzeby żadnego dodatkowego narzędzia poza `windres` z tego samego pakietu mingw-w64.

### Przepis 10 — aplikacja GUI bez okna konsoli (`-mwindows`)

```
x86_64-w64-mingw32-gcc -O2 -mwindows -o hello_gui.exe hello.c
file hello_gui.exe
```
**Wynik potwierdzony testem:** `hello_gui.exe: PE32+ executable for MS Windows 5.02 (**GUI**),
x86-64` — podtyp pliku zmienił się z `(console)` (domyślny, przepis 1) na `(GUI)`; Windows nie
otworzy dla takiego programu czarnego okna konsoli przy starcie. Ten sam kod źródłowy (`hello.c`
z `printf`) skompilowany z `-mwindows` nadal **technicznie** działa, ale jego wyjście `stdout`
nie ma dokąd trafić bez konsoli — flaga ma sens dla programów z prawdziwym interfejsem graficznym
(Win32 API, GTK, Qt), nie dla programów tekstowych.

### Przepis 11 — biblioteka współdzielona Windows (.dll)

```
cat > biblioteka.c <<'EOF'
__declspec(dllexport) int dodaj(int a, int b) { return a + b; }
EOF
x86_64-w64-mingw32-gcc -O2 -shared -o biblioteka.dll biblioteka.c
file biblioteka.dll
```
**Wynik potwierdzony testem:** `biblioteka.dll: PE32+ executable for MS Windows 5.02 (**DLL**),
x86-64` — poprawna biblioteka dynamiczna Windows. `__declspec(dllexport)` przed funkcją jest
**konieczne**, żeby symbol `dodaj` był widoczny z zewnątrz DLL-a (eksportowany do tablicy eksportu
PE) — bez tego atrybutu funkcja skompiluje się, ale żaden program ładujący DLL przez
`LoadLibrary`/`GetProcAddress` jej nie znajdzie.

### Przepis 12 — wine: uruchomienie powłoki Windows (cmd.exe)

```
export WINEPREFIX="$PWD/wineprefix"
export WINEDEBUG=-all
xvfb-run -a wine cmd /c echo test-wine-cmd
```
**Wynik potwierdzony testem:** `test-wine-cmd` na wyjściu — potwierdza, że pod tym samym prefiksem
Wine działa też natywna powłoka Windows (`cmd.exe`), nie tylko pojedyncze binarki `.exe` — przydatne
do testowania skryptów `.bat` dołączanych do instalatorów albo do uruchomienia poleceń
administracyjnych Windows (`reg`, `sc`, `wmic` — w granicach tego, co Wine faktycznie implementuje)
bez opuszczania Linuksa.

### Przepis 13 — weryfikacja zawartości MSI bez instalowania (msiextract)

```
mkdir -p wypakowany
(cd wypakowany && msiextract ../produkt.msi)
find wypakowany -type f
```
**Wynik potwierdzony testem:** `wypakowany/Program Files/DanacoTest/hello.exe` — `msiextract`
(z tego samego pakietu `msitools` co `wixl`) rozpakowuje zawartość pliku `.msi` z powrotem do
zwykłych plików, odtwarzając strukturę katalogów docelowych (`Program Files/...`) zdefiniowaną w
`.wxs` — najszybszy sposób potwierdzenia „czy instalator faktycznie zawiera właściwe pliki”, bez
uruchamiania samej instalacji (ani pod Wine, ani tym bardziej na prawdziwym Windows).

## 4a. Zależności DLL i niezawodne uruchamianie Wine (sprawdzone 02.10.2026)

**Problem nr 1 u klienta: brakujące DLL.** Program C++ (`std::string`, `std::cout`) zbudowany
domyślnie importuje biblioteki mingw, których Windows nie ma:
```bash
x86_64-w64-mingw32-g++ -O2 a.cpp -o dyn.exe
x86_64-w64-mingw32-objdump -p dyn.exe | grep 'DLL Name'
#   KERNEL32.dll  msvcrt.dll  libgcc_s_seh-1.dll  libstdc++-6.dll
x86_64-w64-mingw32-g++ -O2 -static a.cpp -o stat.exe
x86_64-w64-mingw32-objdump -p stat.exe | grep 'DLL Name'
#   KERNEL32.dll  msvcrt.dll
```
Rozmiary: `dyn.exe` 129 KB, `stat.exe` 2,36 MB. Pod Wine: `stat.exe` → `Faktura OK`, kod 0;
`dyn.exe` → **brak jakiegokolwiek komunikatu, kod 53**. Przyczynę pokazuje dopiero
`WINEDEBUG=err+module wine dyn.exe`: `Library libgcc_s_seh-1.dll (which is needed by …dyn.exe) not
found`, to samo dla `libstdc++-6.dll`. Decyzja: dla programu przekazywanego klientowi `-static`
(albo `-static-libgcc -static-libstdc++`) i kontrola listy `DLL Name` — dozwolone tylko biblioteki
systemowe Windows (`KERNEL32`, `USER32`, `msvcrt`/`ucrtbase`, `WS2_32`…). Biblioteki dołączane
osobno (np. własne `.dll`) wymieniaj jawnie w instalatorze (przepisy NSIS/MSI).

**Problem nr 2: pierwsze uruchomienie Wine zawiesza się.** Nowy `WINEPREFIX` bez ekranu: `wine
program.exe` wisiał > 12 minut — `wineboot --init` utknął w `rundll32 setupapi,InstallHinfSection`
(instalacja Mono/Gecko czeka na okno dialogowe). Naprawa sprawdzona:
```bash
export WINEPREFIX="$TMPDIR/wineprefix" WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
timeout 300 wine stat.exe      # pierwsze uruchomienie (budowa prefiksu): 44 s
timeout 120 wine stat.exe      # kolejne: 12–13 s (start wineservera przy obciążonym serwerze)
wineserver -k                  # zawsze na końcu — inaczej procesy Wine zostają w tle
```
`WINEDLLOVERRIDES="mscoree,mshtml="` wyłącza Mono (.NET) i Gecko (HTML) — do programów
konsolowych C/C++ niepotrzebne. Zawieszone procesy z poprzednich prób: `ps -u "$(id -un)" -o
pid,args | grep -i wine`, potem `wineserver -k` z tym samym `WINEPREFIX`. `wineserver` jest w `PATH`
(`/danaco-nexus/danaco-programs/bin/wineserver`).

**Lista kontrolna programu dla Windows:** `objdump -p … | grep 'DLL Name'` tylko systemowe → test
pod Wine z kodem wyjścia i `WINEDEBUG=err+module` → zasoby wersji (`windres`, przepis 9) → podpis
Authenticode (`osslsigncode`, skill `pakowanie-wydan`) → instalator (NSIS/MSI) z testem
instalacji i deinstalacji pod Wine. Ostateczny test na prawdziwym Windows — Wine bywa bardziej
pobłażliwy.

## 5. Jakość, wydajność, limity, typowe błędy

- **`WriteUninstaller` bez `Section "Uninstall"` to najczęstszy pierwszy błąd NSIS** (przepis 5) —
  `makensis` odmawia budowy z jasnym komunikatem, łatwym do automatycznego rozpoznania w skrypcie
  agenta (`grep "no Uninstall section"`).
- **`-static` w mingw nie gwarantuje mniejszej liczby zależności dla każdego programu** (przepis 2)
  — sprawdzaj realny efekt przez `file`/rozmiar, nie zakładaj automatycznie, że flaga coś zmieniła
  dla danego konkretnego programu.
- **`<Product Id="*">` w WiX losuje GUID przy każdej budowie** — dobre do pierwszej dystrybucji, ale
  dla instalatorów, które mają wspierać **aktualizację** poprzedniej wersji (Windows Installer
  rozpoznaje po `UpgradeCode`, nie po `Product Id`), potrzebna dodatkowo sekcja `<Upgrade>` z
  regułami wersji — bez niej MSI zainstaluje się **obok** starej wersji zamiast ją zastąpić.
- **Wine wymaga ekranu nawet dla programów konsolowych** — pomijanie `xvfb-run -a` czasem działa
  dla najprostszych przypadków, ale bezpieczniej zawsze go używać, zgodnie z ogólną zasadą serwera
  dla programów z jakąkolwiek warstwą graficzną (Wine inicjalizuje część podsystemów Win32 zawsze,
  niezależnie od tego, czy konkretny program rysuje okno).
- **Pierwsze uruchomienie Wine z nowym `WINEPREFIX` tworzy strukturę katalogów** (widoczne w logu
  „created the configuration directory”) — to jednorazowy koszt kilku sekund, kolejne uruchomienia
  z tym samym prefiksem są szybsze.
- **Wydajność:** kompilacja mingw trywialnego programu — ułamki sekundy; `makensis`/`wixl` na
  małych projektach — poniżej sekundy; `wine` — narzut startowy silnika zgodności (typowo
  pojedyncze sekundy dla prostego programu konsolowego, więcej przy pierwszym starcie nowego
  prefiksu).
- **Brak w tym łańcuchu podpisu cyfrowego (Authenticode)** — instalatory i binarki z tego łańcucha
  są **niepodpisane**; Windows/SmartScreen może ostrzegać użytkownika końcowego przy pierwszym
  uruchomieniu pobranego pliku — do dystrybucji publicznej rozważ osobny proces podpisywania poza
  tym serwerem.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Pełny łańcuch od źródła do instalatora**: `x86_64-w64-mingw32-gcc` (kompilacja) →
  `xvfb-run -a wine` (test, że działa) → `makensis`/`wixl` (pakowanie) → `xvfb-run -a wine
  msiexec /i produkt.msi /quiet` (test **samej instalacji** pod Wine, o ile potrzebny — działa dla
  prostych MSI, nie gwarantowane dla wszystkich funkcji Windows Installer).
- **Zasoby i ikony**: `x86_64-w64-mingw32-windres zasoby.rc -O coff -o zasoby.o` (kompilacja
  pliku `.rc` z ikoną/informacją o wersji) → dołącz `zasoby.o` do linkowania — plik `.exe` z
  poprawną ikoną i metadanymi widocznymi we Właściwościach pliku na Windows.
- **Rust na Windows GNU ABI** (alternatywa dla `cargo-xwin`, gdy wystarcza ABI mingw zamiast MSVC):
  `rustup target add x86_64-pc-windows-gnu && cargo build --target x86_64-pc-windows-gnu` — Cargo
  automatycznie użyje zainstalowanego na serwerze `x86_64-w64-mingw32-gcc` jako linkera.
- **Weryfikacja wyniku bez GUI:**
  - `file plik.exe`/`file plik.msi` — potwierdzenie poprawnego formatu i architektury.
  - `xvfb-run -a wine plik.exe; echo $?` — bramka „czy w ogóle się uruchamia i kończy poprawnie”.
  - `msiinfo suminfo plik.msi` — metadane MSI (nazwa, producent, wersja) bez otwierania na
    prawdziwym Windows.
  - `msiextract plik.msi` (osobne narzędzie z `msitools`) — rozpakowanie zawartości MSI z powrotem
    do plików, do potwierdzenia, że wszystkie oczekiwane pliki faktycznie trafiły do pakietu.
  - `unzip -l` / `7z l` na `.exe` NSIS **nie zadziała** (to nie archiwum ZIP) — do inspekcji
    zawartości instalatora NSIS bez uruchamiania go potrzebne dedykowane narzędzie (`7z` **czasem**
    potrafi zajrzeć do wnętrza SFX NSIS, ale nie jest to gwarantowane dla każdej wersji).

## 6.1 Budowa projektów CMake pod Windows przez mingw (plik toolchain)

Dla projektów większych niż pojedynczy plik `.c`, zamiast wywoływać `x86_64-w64-mingw32-gcc`
ręcznie, przygotuj plik toolchain CMake i przekaż go przy konfiguracji:

```
cat > toolchain-mingw64.cmake <<'EOF'
set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR x86_64)
set(CMAKE_C_COMPILER x86_64-w64-mingw32-gcc)
set(CMAKE_CXX_COMPILER x86_64-w64-mingw32-g++)
set(CMAKE_RC_COMPILER x86_64-w64-mingw32-windres)
set(CMAKE_FIND_ROOT_PATH /danaco-nexus/danaco-programs/kod/mingw-w64/program/usr/x86_64-w64-mingw32)
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
EOF
cmake -B build-win -DCMAKE_TOOLCHAIN_FILE=toolchain-mingw64.cmake ..
cmake --build build-win
```

Wzorzec `CMAKE_FIND_ROOT_PATH_MODE_*` (PROGRAM=NEVER, reszta=ONLY) to standardowa konfiguracja
cross-compilingu w CMake: narzędzia pomocnicze (generatory kodu uruchamiane **podczas** budowy)
szuka się w systemie hosta (Linux), a biblioteki/nagłówki wyłącznie w drzewie docelowym
(Windows/mingw) — pomieszanie tych dwóch przestrzeni to częste źródło błędów „znaleziono
niewłaściwą architekturę biblioteki” przy pierwszych próbach cross-compilingu z CMake.

## 7. Licencja

`mingw-w64` (nagłówki i biblioteki runtime): licencja zezwalająca (zbiór licencji MIT/BSD-podobnych
i domeny publicznej, część komponentów pod LGPL, w praktyce bez ograniczeń dla dystrybucji
skompilowanych programów — sam **wynikowy** `.exe` nie dziedziczy LGPL biblioteki runtime, chyba że
program faktycznie linkuje LGPL-owe fragmenty statycznie w sposób wymagający ujawnienia kodu, co
dla typowego linkowania dynamicznego z `msvcrt` nie ma zastosowania). `wine`: **LGPL v2.1+**. NSIS
(`makensis`): **zlib/libpng license** — bardzo liberalna, użycie komercyjne bez ograniczeń.
`msitools`/`wixl`: **LGPL v2.1+**.

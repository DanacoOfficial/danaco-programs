---
name: makensis
description: "Kompiluje skrypt NSIS 3.10 (.nsi) do instalatora Windows .exe na Linuksie: strony Modern UI po polsku, pliki, skróty, wpis w Dodaj/Usuń programy, deinstalator, cicha instalacja /S, wersja przekazywana przez -D, łatki binarne GenPat. Używaj zawsze, gdy pada „zrób setup.exe”, „instalator dla Windows”, „instalator NSIS”, „dodaj deinstalator”, „makensis zgłasza błąd”, oraz przed oddaniem programu dla Windows zbudowanego mingw. Instalator MSI buduje wixl, test instalacji wine, podpis osslsigncode."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0780
  program: makensis
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.10"
---

# makensis

Kompilator NSIS (Nullsoft Scriptable Install System): z pliku `.nsi` i plików programu buduje jeden
samorozpakowujący się instalator `.exe` z kreatorem i deinstalatorem. Działa na Linuksie bez Windows;
działanie instalatora sprawdzasz pod `wine`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `makensis` → nakładka → `kod/nsis/program/usr/bin/makensis` (pakiet Ubuntu `nsis` 3.10-2) |
| wersja | `makensis -VERSION` → `v3.10-2` |
| `NSISDIR` | ustawia nakładka (`kod/nsis/program/usr/share/nsis`): `MUI2.nsh`, `nsDialogs`, języki z `Polish.nlf` |
| aliasy | `GenPat`, `genpat` — łatki binarne VPatch (`GenPat stary nowy łatka.pat`) |
| czas | mały instalator 0,4 s; instalacja pod Wine w nowym prefiksie ok. 90 s |

Kiedy co innego: instalator MSI (wdrożenie GPO, `msiexec /qn`) — `wixl`; uruchomienie i test
instalatora — `wine`; podpis Authenticode gotowego `.exe` — `osslsigncode`; kompilacja programu —
`x86_64-w64-mingw32-gcc`; paczka dla Linuksa — `nfpm`.

## Zasady pracy

1. Uruchamiaj `makensis` w katalogu skryptu: `File` i `OutFile` są względne wobec katalogu `.nsi`.
2. Zaczynaj skrypt od `Unicode true` — bez tego polskie znaki w tekstach i ścieżkach psują się.
3. Każde `WriteUninstaller` wymaga `Section "Uninstall"`, inaczej kompilacja kończy się kodem 1.
4. Wersję i ścieżki z systemu budowy podawaj przez `-DNAZWA=wartość` przed nazwą skryptu, a w skrypcie
   zabezpiecz wartość domyślną `!ifndef`. Opcje działają w kolejności: `-X…` przed skryptem zostaje
   nadpisane przez polecenia ze skryptu.
5. Instalator jest 32-bitowy: bez `SetRegView 64` zapisy do `HKLM\Software` trafiają do
   `HKLM\Software\Wow6432Node`, a `$PROGRAMFILES` to `Program Files (x86)` (użyj `$PROGRAMFILES64`).
6. Nie nadpisuj `NSISDIR` — zniknie Modern UI i języki.
7. Sprawdź instalację i deinstalację pod `wine` w czystym prefiksie przed oddaniem klientowi.

## Przepisy

### Instalator wzorcowy z Modern UI po polsku

```bash przepis
makensis -VERSION; echo
printf '#include <stdio.h>\nint main(void){puts("Faktury 1.0");return 0;}\n' > f.c
x86_64-w64-mingw32-gcc -O2 -o faktury.exe f.c
cp "$SKILL_DIR/assets/setup.nsi" .
makensis -V2 -DWERSJA=1.2.0 setup.nsi
file faktury-1.2.0-setup.exe
# oczekiwane: v3.10
# oczekiwane: Nullsoft Installer self-extracting archive
```

`-V0`…`-V4` ustala ilość komunikatów (2 — tylko ostrzeżenia i błędy). Bez `-DWERSJA` skrypt
wzorcowy zbuduje `faktury-0.0.0-setup.exe`.

### Brak sekcji deinstalacji

```bash przepis
printf 'OutFile "zle.exe"\nSection\n  SetOutPath "$INSTDIR"\n  WriteUninstaller "$INSTDIR\\uninstall.exe"\nSectionEnd\n' > zle.nsi
makensis -V1 zle.nsi || echo "kod=$?"
# oczekiwane: no Uninstall section specified, but WriteUninstaller used 1 time(s)
# oczekiwane: kod=1
```

Kod wyjścia 1 przy każdym błędzie kompilacji — wystarcza jako kontrola w CI.

### Wartości z wiersza poleceń i warunki

```bash przepis
cat > w.nsi <<'NSI'
Unicode true
!ifndef KANAL
  !define KANAL "stabilny"
!endif
!echo "kanał: ${KANAL}"
OutFile "w-${KANAL}.exe"
Section
SectionEnd
NSI
makensis -V4 -DKANAL=testowy w.nsi | grep -o 'kanał: testowy'
ls w-testowy.exe
# oczekiwane: kanał: testowy
# oczekiwane: w-testowy.exe
```

`!echo`, `!ifdef`, `!if` i `!include` działają w czasie kompilacji, nie na komputerze klienta; wynik
`!echo` widać dopiero przy `-V4`.

### Cicha instalacja i deinstalacja pod Wine

```bash przepis
# limit: 600
printf '#include <stdio.h>\nint main(void){puts("Faktury 1.0");return 0;}\n' > f.c
x86_64-w64-mingw32-gcc -O2 -o faktury.exe f.c
cp "$SKILL_DIR/assets/setup.nsi" . && makensis -V1 -DWERSJA=1.2.0 setup.nsi
export WINEPREFIX="$PWD/prefiks" WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
trap 'wineserver -k 2> /dev/null || true' EXIT
timeout 400 env -u DISPLAY wine faktury-1.2.0-setup.exe /S > instalacja.log 2>&1
ls "$WINEPREFIX/drive_c/Program Files/Faktury"
env -u DISPLAY wine reg query 'HKLM\Software\Wow6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Faktury' /v DisplayVersion 2> /dev/null | tr -d '\r' | grep -o '1.2.0'
timeout 120 env -u DISPLAY wine 'C:\Program Files\Faktury\uninstall.exe' /S
wineserver -w
test -d "$WINEPREFIX/drive_c/Program Files/Faktury" || echo odinstalowano
# oczekiwane: uninstall.exe
# oczekiwane: 1.2.0
# oczekiwane: odinstalowano
```

`/S` — tryb cichy, `/D=C:\Ścieżka` — katalog docelowy (ostatni argument, bez cudzysłowów).
Deinstalator NSIS kopiuje się do katalogu tymczasowego i kończy asynchronicznie, dlatego wynik
sprawdzaj po `wineserver -w`.

### Łatka binarna GenPat

```bash przepis
printf 'wersja 1\n' > stary.bin
printf 'wersja 2 z poprawką\n' > nowy.bin
GenPat stary.bin nowy.bin lata.pat > /dev/null
test -s lata.pat && echo lata-gotowa
# oczekiwane: lata-gotowa
```

Łatkę stosuje w instalatorze wtyczka VPatch (`vpatch::vpatchfile`); przydaje się do aktualizacji
dużych plików bez przesyłania całości.

## Najważniejsze polecenia skryptu

| Polecenie | Znaczenie |
|---|---|
| `Name`, `OutFile`, `InstallDir` | nazwa w kreatorze, plik wynikowy, domyślny katalog |
| `RequestExecutionLevel admin\|user` | czy instalator prosi o uprawnienia administratora |
| `Section "Nazwa"` … `SectionEnd` | blok instalacji; `Section "Uninstall"` — deinstalacja |
| `SetOutPath`, `File /r katalog\*` | katalog docelowy i dołączane pliki (rekurencyjnie z `/r`) |
| `CreateShortcut "$SMPROGRAMS\Faktury.lnk" "$INSTDIR\faktury.exe"` | skrót w menu Start |
| `WriteRegStr`, `DeleteRegKey` | wpisy rejestru, w tym `…\Uninstall\<nazwa>` dla „Dodaj/Usuń programy” |
| `SetRegView 64` | zapis do 64-bitowego widoku rejestru |
| `!insertmacro MUI_PAGE_*`, `MUI_LANGUAGE "Polish"` | strony kreatora Modern UI i język |
| `SetCompressor /SOLID lzma` | mniejszy instalator kosztem czasu kompilacji |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no Uninstall section specified` | `WriteUninstaller` bez sekcji | `Section "Uninstall"` |
| `File: "x" -> no files found` | ścieżka względna wobec innego katalogu | uruchom w katalogu `.nsi` albo ścieżka bezwzględna |
| krzaki zamiast polskich liter | brak `Unicode true` | dodaj w pierwszym wierszu |
| wpis rejestru „nie istnieje” | 32-bitowy widok `Wow6432Node` | `SetRegView 64` albo szukaj w `Wow6432Node` |
| `-X'OutFile …'` nie działa | skrypt nadpisuje wcześniejsze polecenie | podaj `-D` i użyj definicji w skrypcie |
| SmartScreen ostrzega klienta | brak podpisu | `osslsigncode sign` na gotowym `.exe` |
| deinstalator „nic nie usunął” | działa asynchronicznie | sprawdzaj po `wineserver -w` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/setup.nsi` | gdy potrzebujesz gotowego skryptu: Modern UI po polsku, wersja z `-DWERSJA`, wpis w Dodaj/Usuń programy, deinstalator |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `makensis` · danaco-id-0780 · plik `SKILL.md`

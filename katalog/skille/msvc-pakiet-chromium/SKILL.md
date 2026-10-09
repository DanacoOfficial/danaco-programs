---
name: msvc-pakiet-chromium
description: "MSVC 14.51 (Visual Studio 2026) i Windows SDK 10.0.28000 z Debugging Tools, pobrane od Microsoftu do /danaco-nexus/danaco-programs/kod/msvc: (1) polecenie msvc-pakiet-chromium składa z nich pakiet narzędzi Windows dla budowy Chromium (lub forka) z Linuksa w układzie depot_tools (hook win_toolchain, chromium.env); (2) te same pliki pozwalają budować z Linuksa natywne programy Windows (.exe, .dll) kompilatorem clang-cl + lld-link z prawdziwymi nagłówkami i bibliotekami MSVC/SDK – skill daje generator nakładki VFS bez rozróżniania wielkości liter (references/nakladka_vfs.py) i plik narzędzi CMake (references/windows-msvc.cmake), sprawdzone z windows.h, zasobami wersji i uruchomieniem w wine. Użyj, gdy: budowa Chromium na Windows, hook win_toolchain nie ma pakietu, nowa wersja Chromium wymaga innego SDK, program C/C++ dla Windows z ABI MSVC (zgodny z bibliotekami .lib z Visual Studio). Rust dla Windows – cargo-xwin; C bez MSVC – mingw (skill windows-krzyzowo-z-linuksa) albo zig; uruchomienie i testy – maszyna-windows, wine."
license: "Microsoft Visual C++ Build Tools i Windows SDK – licencje Microsoftu zaakceptowane przy pobraniu (użycie do budowy własnego oprogramowania dozwolone; redystrybucja plików SDK/MSVC poza bibliotekami uruchomieniowymi z listy redist – zabroniona); clang-cl, lld-link, llvm-rc – Apache 2.0 z wyjątkiem LLVM; skrypty references – do swobodnego użycia."
---

# msvc-pakiet-chromium – MSVC i Windows SDK z Linuksa: pakiet dla Chromium i programy Windows

## 1. Do czego służy i kiedy nie

Na serwerze leżą prawdziwe pliki Microsoftu: kompilator MSVC 14.51 (nagłówki STL, biblioteki CRT, ATL,
DIA SDK) i Windows SDK 10.0.28000.2270 (nagłówki i biblioteki Win32/UCRT, Debugging Tools). Służą do
dwóch rzeczy:

1. **Chromium dla Windows z Linuksa** – Chromium buduje się `clang-cl`, ale nagłówki i biblioteki
   bierze z MSVC/SDK. Hook `win_toolchain` (`gclient runhooks`) pobiera je jako pakiet `<hash>.zip` z
   adresu w `DEPOT_TOOLS_WIN_TOOLCHAIN_BASE_URL`. Polecenie `msvc-pakiet-chromium` składa taki pakiet
   lokalnie z plików na serwerze.
2. **Dowolny program C/C++ dla Windows z ABI MSVC** – `clang-cl` + `lld-link` z nagłówkami i
   bibliotekami MSVC/SDK dają `.exe`/`.dll` zgodne z Visual Studio (łączenie z bibliotekami `.lib`
   dostawców, COM, ATL, WinRT). Przepisy 1–5 – sprawdzone 01.10.2026.

| Zadanie | Narzędzie |
|---|---|
| Chromium / fork Chromium dla Windows | **msvc-pakiet-chromium** + depot_tools z drzewa Chromium |
| C/C++ dla Windows z ABI MSVC, biblioteki `.lib` od dostawców | **clang-cl + MSVC/SDK** (przepisy 1–5) |
| C/C++ dla Windows bez wymogu MSVC (prosty program, Qt z mingw) | `x86_64-w64-mingw32-gcc` (skill `windows-krzyzowo-z-linuksa`), `zig cc` |
| Rust dla Windows | `cargo-xwin` (własne pobieranie CRT/SDK) |
| Uruchomienie i testy programu Windows | `wine` (szybka próba), skill `maszyna-windows` (prawdziwy Windows) |
| Instalator MSI/EXE | `wixl`/NSIS (skill `windows-krzyzowo-z-linuksa`) |

Kiedy **nie** używać: gdy program nie potrzebuje ABI MSVC (mingw jest prostszy), gdy trzeba MSBuild i
plików `.vcxproj` z IDE (to wymaga Windows – `maszyna-windows`), do podpisywania kodu certyfikatem
(osobny proces właściciela).

## 2. Co jest na serwerze

| Element | Ścieżka / wartość |
|---|---|
| Polecenie pakietu | `/danaco-nexus/danaco-programs/bin/msvc-pakiet-chromium` → `kod/msvc/msvc-pakiet-chromium` (skrypt bash) |
| Wersje | `/danaco-nexus/danaco-programs/kod/msvc/WERSJA`: `MSVC 14.51.36231 (Visual Studio 2026 18.10), Windows SDK 10.0.28000.2270` |
| MSVC, ATL, DIA SDK, CRT (2,7 GB) | `/danaco-nexus/danaco-programs/kod/msvc/rozpakowane/vs18` → `VC/Tools/MSVC/14.51.36231/{include,lib/{x64,x86,arm64,arm64ec,onecore}}` (dalej `$M`) |
| Windows SDK (1,9 GB) | `…/rozpakowane/sdk-10.0.28000.2270/Program Files/Windows Kits/10` → `Include/10.0.28000.0/{ucrt,um,shared,winrt}`, `Lib/10.0.28000.0/{ucrt,um}/x64` (dalej `$S`, `$SV`) |
| Pakiet dla Chromium | `/danaco-nexus/danaco-programs/kod/msvc/pakiet-chromium/8c7fa958ee.zip` (1,35 GB) |
| Zmienne gclient/gn | `…/pakiet-chromium/chromium.env` – `DEPOT_TOOLS_WIN_TOOLCHAIN_BASE_URL`, `GYP_MSVS_HASH_<hash>`; wczytuj `.`, nie wypisuj |
| Skrypt składający | `/danaco-nexus/danaco-programs/kod/msvc/zbuduj-pakiet-chromium.py` (reguły jak `package_from_installed.py` z depot_tools) |
| Pobieranie pakietów VS | `/danaco-nexus/danaco-programs/kod/msvc/msvc-wine` (`vsdownload.py --only-unpack`) |
| Opis | `/danaco-nexus/danaco-programs/kod/msvc/README.md` |
| Kompilator i linker | `clang-cl`, `lld-link`, `llvm-rc`, `llvm-mt`, `llvm-lib`, `llvm-readobj` (`/danaco-nexus/danaco-programs/bin`, LLVM 21.1.8) |
| Skrypty skilla | `references/nakladka_vfs.py` (nakładka VFS), `references/windows-msvc.cmake` (plik narzędzi CMake) |
| Pomocnicze | `msiextract` (rozpakowanie ISO/MSI SDK), `wine` (próbne uruchomienie), `ninja`, `cmake` |

Zmienne w poleceniach poniżej:

```bash
M=/danaco-nexus/danaco-programs/kod/msvc/rozpakowane/vs18/VC/Tools/MSVC/14.51.36231
S="/danaco-nexus/danaco-programs/kod/msvc/rozpakowane/sdk-10.0.28000.2270/Program Files/Windows Kits/10"   # spacja – zawsze w cudzysłowie
SV=10.0.28000.0
```

## 3. Polecenie msvc-pakiet-chromium

```
msvc-pakiet-chromium --depot-tools <chromium/src/third_party/depot_tools> [--noarm] [--vs-version …]
```

Nakładka dopisuje `--vs`, `--sdk`, `--sdk-version 10.0.28000.0` i `--out …/pakiet-chromium`
(`zbuduj-pakiet-chromium.py --help`: `--vs VS --sdk SDK --sdk-version SDK_VERSION [--vs-version
VS_VERSION] --depot-tools DEPOT_TOOLS --out OUT [--noarm]`). Wynik: nowy `<hash>.zip` i `chromium.env`.
Katalog pakietu należy do konta admin – nowy pakiet składa to konto. `--noarm` pomija biblioteki ARM64
(mniejszy pakiet, gdy budujesz tylko x64). `depot_tools` nie jest zainstalowany globalnie – pochodzi z
drzewa Chromium (`gclient`, `gn`, `autoninja` w PATH dopiero po dodaniu tego katalogu).

## 4. Przepisy (sprawdzone na serwerze 01.10.2026)

### Przepis 1. Program konsolowy C++ (STL, UCRT) – najprostsza droga

```cpp
// witaj.cpp
#include <cstdio>
#include <string>
#include <vector>
#include <numeric>
int main() {
    std::vector<int> v{1, 2, 3, 4};
    std::string s = "Suma: " + std::to_string(std::accumulate(v.begin(), v.end(), 0));
    std::printf("%s\n", s.c_str());
}
```

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/msvc-pakiet-chromium/references/nakladka_vfs.py vfs.yaml   # raz na projekt
clang-cl --target=x86_64-pc-windows-msvc /nologo /O2 /EHsc /MT -vfsoverlay vfs.yaml \
  -imsvc "$M/include" -imsvc "$S/Include/$SV/ucrt" -imsvc "$S/Include/$SV/um" -imsvc "$S/Include/$SV/shared" \
  witaj.cpp /Fewitaj.exe -fuse-ld=lld \
  /link /vfsoverlay:vfs.yaml /LIBPATH:"$M/lib/x64" /LIBPATH:"$S/Lib/$SV/ucrt/x64" /LIBPATH:"$S/Lib/$SV/um/x64"
file witaj.exe          # PE32+ executable for MS Windows 6.00 (console), x86-64
wine witaj.exe          # Suma: 10
```

Kompilacja i łączenie: 0,3 s, plik 120 kB. `/MT` – CRT wbudowany statycznie, program nie potrzebuje
`vcruntime140.dll`. `/MD` – plik 35 kB, ale importuje `MSVCP140.dll`, `VCRUNTIME140.dll` i
`api-ms-win-crt-*.dll` (sprawdzone `llvm-readobj --coff-imports`) – na komputerze docelowym musi być
Visual C++ Redistributable (instalator `vs18/VC/Redist/MSVC/14.51.36231/vc_redist.x64.exe`) albo
biblioteki z `…/Redist/MSVC/14.51.36231/x64/Microsoft.VC145.CRT/` (`msvcp140.dll`, `vcruntime140.dll`,
`vcruntime140_1.dll`) położone obok programu – te pliki wolno redystrybuować.

### Przepis 2. Dlaczego nakładka VFS – wielkość liter w nazwach plików

Bez nakładki ten sam program **nie łączy się**: `lld-link: error: could not open 'kernel32.lib': No such
file or directory` – w SDK plik nazywa się `kernel32.Lib`, `User32.Lib`, `Uuid.Lib`. Nagłówki mają ten sam
problem: `#include <windows.h>` → `fatal error: 'windows.h' file not found` (plik to `Windows.h`), a
w głębi `winver.h` dołącza `SpecStrings.h`, podczas gdy plik ma inną pisownię. Na Windows system plików
nie rozróżnia wielkości liter, na Linuksie – tak.

Rozwiązania (sprawdzone):

| Sposób | Wynik |
|---|---|
| Dowiązania z małymi literami do bibliotek | wystarcza dla programów bez `windows.h` (480 dowiązań w `um`) |
| Farma dowiązań z małymi literami do nagłówków | **nie wystarcza** – nagłówki dołączają się mieszaną pisownią (`SpecStrings.h`); 18 s budowy |
| **Nakładka VFS** `case-sensitive: false` (`nakladka_vfs.py`) | działa dla nagłówków i bibliotek; plik 835 kB, generowanie 0,03 s |

`nakladka_vfs.py` zapisuje YAML/JSON z wpisem dla każdego pliku w katalogach MSVC i SDK (x64). Opcje
przekazania: kompilator `-vfsoverlay vfs.yaml` (w trybie clang-cl **nie** `-ivfsoverlay` – to zostaje
zignorowane z ostrzeżeniem `unknown argument`, ani `/vfsoverlay` – błąd `no such file or directory`),
linker `/link /vfsoverlay:vfs.yaml`. Chromium rozwiązuje to inaczej – systemem plików ciopfs (sekcja 5).

### Przepis 3. Program okienkowy Win32 z windows.h, Unicode i polskimi znakami

```cpp
// okno.cpp
#include <windows.h>
#include <shellapi.h>
int WINAPI wWinMain(HINSTANCE, HINSTANCE, PWSTR, int) {
    wchar_t sciezka[MAX_PATH];
    GetModuleFileNameW(nullptr, sciezka, MAX_PATH);
    OutputDebugStringW(sciezka);
    return MessageBoxW(nullptr, L"Zażółć gęślą jaźń", L"Danaco", MB_OK) == 0;
}
```

```bash
clang-cl --target=x86_64-pc-windows-msvc /nologo /O2 /EHsc /MT /utf-8 /DUNICODE /D_UNICODE -vfsoverlay vfs.yaml \
  -imsvc "$M/include" -imsvc "$S/Include/$SV/ucrt" -imsvc "$S/Include/$SV/um" -imsvc "$S/Include/$SV/shared" \
  okno.cpp /Feokno.exe -fuse-ld=lld \
  /link /vfsoverlay:vfs.yaml /SUBSYSTEM:WINDOWS /LIBPATH:"$M/lib/x64" /LIBPATH:"$S/Lib/$SV/ucrt/x64" \
  /LIBPATH:"$S/Lib/$SV/um/x64" user32.lib shell32.lib
file okno.exe                                    # PE32+ executable for MS Windows 6.00 (GUI), x86-64
llvm-readobj --coff-imports okno.exe | grep Name  # KERNEL32.dll, USER32.dll
```

`/utf-8` – źródło w UTF-8 (polskie litery w `L"…"` poprawne), `/SUBSYSTEM:WINDOWS` + `wWinMain` –
program bez okna konsoli. Okna nie sprawdzisz na serwerze bez ekranu; zrzut: `xvfb-run -a wine okno.exe`
albo test na `maszyna-windows`.

### Przepis 4. Zasób wersji (Właściwości → Szczegóły w Eksploratorze)

```rc
// wersja.rc (bez #include – stałe liczbowe, więc nie potrzeba winver.h)
1 VERSIONINFO
FILEVERSION 1,2,0,0
PRODUCTVERSION 1,2,0,0
BEGIN
  BLOCK "StringFileInfo"
  BEGIN
    BLOCK "041504B0"
    BEGIN
      VALUE "CompanyName", "Danaco\0"
      VALUE "FileDescription", "Przykładowy program\0"
      VALUE "FileVersion", "1.2.0.0\0"
      VALUE "ProductName", "Witaj\0"
    END
  END
  BLOCK "VarFileInfo"
  BEGIN
    VALUE "Translation", 0x0415, 1200
  END
END
```

```bash
llvm-rc -C 65001 /nologo /FO wersja.res wersja.rc          # 504 B
clang-cl … witaj.cpp wersja.res /Fewitaj2.exe …             # .res dołączany jak plik obiektowy
strings -el witaj2.exe | grep -E 'Danaco|1.2.0.0'           # zasób jest w pliku; wine witaj2.exe → Suma: 10
```

`llvm-rc` nie przyjmuje `-vfsoverlay` (`Exactly one input file should be provided.`), więc `#include
<winver.h>` w `.rc` zawiedzie przez wielkość liter – używaj liczb (`0x0415` = polski, `1200` = UTF-16)
albo własnego nagłówka ze stałymi. `-C 65001` – plik `.rc` w UTF-8. Ikona: `1 ICON "app.ico"` (próba:
`magick -size 64x64 xc:#2a6 -define icon:auto-resize=64,32,16 app.ico` → `ikona.res` 22,5 kB, dołączony
tak samo).

### Przepis 5. Projekt CMake + Ninja (plik narzędzi)

```bash
cp /danaco-nexus/danaco-programs/katalog/skille/msvc-pakiet-chromium/references/windows-msvc.cmake .
python3 /danaco-nexus/danaco-programs/katalog/skille/msvc-pakiet-chromium/references/nakladka_vfs.py vfs.yaml   # obok pliku .cmake
cmake -G Ninja -S src -B build -DCMAKE_TOOLCHAIN_FILE=$PWD/windows-msvc.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build                    # [3/4] Linking CXX shared library biblioteka.dll  [4/4] Linking CXX executable w.exe
wine build/w.exe                       # Suma: 10
```

Plik narzędzi ustawia `CMAKE_SYSTEM_NAME Windows`, kompilatory `clang-cl`, linker `lld-link`, `llvm-rc`,
`llvm-mt`, flagi `--target=x86_64-pc-windows-msvc -vfsoverlay … -imsvc …` i ścieżki bibliotek z
`/vfsoverlay:`. Próba: konfiguracja 0,5 s, budowa programu i DLL (z biblioteką importu `.lib`) w 0,8 s.
`vfs.yaml` musi leżeć obok pliku `.cmake` (szuka go `${CMAKE_CURRENT_LIST_DIR}`). Dla 32-bit: zmień
`--target=i686-pc-windows-msvc` i katalogi `lib/x86`, `Lib/…/x86` (i wygeneruj nakładkę z tymi katalogami).

### Przepis 6. Biblioteka DLL z eksportami, biblioteka importu i symbole PDB

```cpp
// liczby.h
#pragma once
#ifdef LICZBY_EXPORTS
#define LICZBY_API __declspec(dllexport)
#else
#define LICZBY_API __declspec(dllimport)
#endif
extern "C" LICZBY_API double brutto(double netto, double stawka);
// liczby.cpp:  #define LICZBY_EXPORTS / #include "liczby.h" / definicja brutto()
// uzyj.cpp:    #include <objbase.h>, #include "liczby.h"; CoCreateGuid(&g); printf("%.2f", brutto(100, 0.23));
```

```bash
CF=(--target=x86_64-pc-windows-msvc /nologo /O2 /EHsc /MT /Zi -vfsoverlay vfs.yaml -imsvc "$M/include"
    -imsvc "$S/Include/$SV/ucrt" -imsvc "$S/Include/$SV/um" -imsvc "$S/Include/$SV/shared")
LF=(/vfsoverlay:vfs.yaml /DEBUG /OPT:REF /OPT:ICF /LIBPATH:"$M/lib/x64" /LIBPATH:"$S/Lib/$SV/ucrt/x64" /LIBPATH:"$S/Lib/$SV/um/x64")
clang-cl "${CF[@]}" /LD liczby.cpp /Feliczby.dll -fuse-ld=lld /link "${LF[@]}"     # liczby.dll + liczby.lib + liczby.pdb
clang-cl "${CF[@]}" uzyj.cpp liczby.lib ole32.lib /Feuzyj.exe -fuse-ld=lld /link "${LF[@]}"
llvm-readobj --coff-exports liczby.dll | grep Name     # Name: brutto
wine uzyj.exe                                          # brutto(100) = 123.00 …
```

Wyniki: `/LD` daje DLL, bibliotekę importu `liczby.lib` (1,3 kB) i `liczby.pdb`. `/DEBUG` bez
`/OPT:REF /OPT:ICF` zostawia nieużywany kod – DLL 564 kB; z nimi **112 kB**. PDB (ok. 6 MB) trzymaj
do analizy zrzutów awarii (`llvm-pdbutil dump -summary`, WinDbg z Debugging Tools z SDK na Windows),
nie dołączaj do instalatora. `extern "C"` – nazwa eksportu bez dekoracji C++ (łatwe ładowanie z C#,
Pythona `ctypes`, Delphi). Biblioteki systemowe (`ole32.lib`, `user32.lib`…) podawaj małymi literami –
nakładka VFS znajdzie `Ole32.Lib`.

### Przepis 7. Budowa Chromium na Windows z Linuksa – WZORZEC (nie wykonany w całości)

```bash
# w katalogu nad src/: .gclient z target_os = ["linux", "win"]
gclient sync
. /danaco-nexus/danaco-programs/kod/msvc/pakiet-chromium/chromium.env && gclient runhooks
gn gen out/win-x64 --args='target_os="win" target_cpu="x64" is_debug=false is_official_build=false symbol_level=0'
autoninja -C out/win-x64 chrome mini_installer
```

Hook `win_toolchain` rozpakowuje pakiet na system plików **ciopfs** (bez rozróżniania wielkości liter;
to odpowiednik nakładki VFS z przepisu 2); AppArmor pozwala montować ciopfs tylko w
`/danaco/**/win_toolchain/vs_files/`, więc drzewo Chromium musi leżeć pod `/danaco` (katalog projektu).
Rozmiar i czas (według dokumentacji Chromium, nie mierzone tutaj): checkout ok. 100 GB z historią,
pełna budowa wiele godzin na 32 rdzeniach – **zgłoś właścicielowi przed rozpoczęciem** (limit pobrań
> 10 GB wymaga zatwierdzenia). Szybsza wersja do prób: `symbol_level=0`, `blink_symbol_level=0`,
`enable_nacl=false`, budowa tylko celu `chrome`.

Nowa wersja Chromium z innym `SDK_VERSION` w `build/vs_toolchain.py`: pobierz ISO tego Windows SDK z
learn.microsoft.com (do zatwierdzenia, ok. 1–2 GB), rozpakuj `msiextract` obok obecnego do
`rozpakowane/sdk-<wersja>`, popraw `--sdk`/`--sdk-version` w nakładce i uruchom `msvc-pakiet-chromium
--depot-tools …`; w `chromium.env` zmieni się nazwa zmiennej `GYP_MSVS_HASH_<hash>`.

## 5. Integracja z innymi programami serwera

- `wine` – szybka próba programów konsolowych (przepisy 1, 4, 6); okna: `xvfb-run -a wine program.exe`.
- `maszyna-windows` – test na prawdziwym Windows (instalacja, okna, sterowniki, Defender/SmartScreen).
- `windows-krzyzowo-z-linuksa` – mingw, `wixl` (MSI), `makensis` (NSIS) – instalator dla programu z tego skilla.
- `cargo-xwin` – Rust z ABI MSVC (ma własne pliki CRT/SDK); łączenie Rusta z DLL z przepisu 6 przez `liczby.lib`.
- `msiextract` – rozpakowanie nowych wersji Windows SDK z ISO/MSI.
- `cmake`, `ninja` – budowa projektów (przepis 5); `llvm-readobj`, `llvm-pdbutil`, `llvm-objdump` – analiza PE/PDB.
- `chrome-for-testing` – gotowe binarki Chrome do testów, gdy nie trzeba budować własnego Chromium.

## 6. Wydajność

- Mały program: kompilacja + łączenie ok. 0,3 s; CMake konfiguracja 0,5 s, budowa 0,8 s.
- Nakładka VFS: generowanie 0,03 s, 835 kB – twórz raz na projekt (albo przy zmianie wersji SDK).
- Duże projekty: `ninja` używa wszystkich rdzeni – na wspólnym serwerze `cmake --build build -j 8`.
- Chromium: wiele godzin i ok. 100 GB – tylko po uzgodnieniu z właścicielem (przepis 7).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `lld-link: error: could not open 'kernel32.lib'` | w SDK `kernel32.Lib` (wielkość liter) | `/link /vfsoverlay:vfs.yaml` (przepis 2) |
| `fatal error: 'windows.h' file not found` / `'SpecStrings.h' file not found` | nagłówki SDK z mieszaną pisownią | `-vfsoverlay vfs.yaml` w kompilatorze |
| `unknown argument: '-ivfsoverlay'` (ostrzeżenie) i dalej brak nagłówków | w trybie clang-cl opcja nazywa się inaczej | `-vfsoverlay` (z jednym myślnikiem, bez `/`) |
| `no such file or directory: '/vfsoverlay'` | ukośnikowa wersja nie istnieje dla kompilatora | `-vfsoverlay` w kompilatorze, `/vfsoverlay:` tylko po `/link` |
| `llvm-rc`: `Exactly one input file should be provided.` | `llvm-rc` nie zna `-vfsoverlay` | `.rc` bez `#include <winver.h>` – stałe liczbowe (przepis 4) |
| Program nie startuje: brak `VCRUNTIME140.dll` | budowa z `/MD` | `/MT` albo dołącz biblioteki z `Microsoft.VC145.CRT` |
| Okno konsoli przy programie okienkowym | brak `/SUBSYSTEM:WINDOWS` | dodaj po `/link`, użyj `WinMain`/`wWinMain` |
| Krzaki zamiast polskich liter | źródło UTF-8 kompilowane jako ANSI | `/utf-8`, łańcuchy `L"…"` i funkcje `…W` |
| DLL kilkaset kB przy kilku funkcjach | `/DEBUG` wyłącza usuwanie nieużywanego kodu | `/OPT:REF /OPT:ICF` |
| `gclient runhooks`: brak pakietu win_toolchain | brak `chromium.env` w środowisku | `. …/pakiet-chromium/chromium.env && gclient runhooks` |
| Błąd montowania ciopfs | drzewo Chromium poza `/danaco` | checkout w katalogu projektu pod `/danaco` |
| `SDK_VERSION` w Chromium inny niż 10.0.28000.0 | nowa wersja Chromium | nowy SDK + nowy pakiet (przepis 7) |

## 8. Checklista

- [ ] `vfs.yaml` wygenerowany (`nakladka_vfs.py`) i podany kompilatorowi (`-vfsoverlay`) i linkerowi (`/vfsoverlay:`).
- [ ] `--target=x86_64-pc-windows-msvc`, `/utf-8`, wybór CRT (`/MT` – samodzielny plik; `/MD` – z redistem).
- [ ] Program sprawdzony: `file` (PE32+), `llvm-readobj --coff-imports` (zależności DLL), `wine` dla konsolowych.
- [ ] Zasób wersji i ikona dla programów oddawanych klientom; PDB zachowane osobno.
- [ ] Test na `maszyna-windows` przed wydaniem; instalator (`wixl`/NSIS) w osobnym kroku.
- [ ] Nic nie zapisujesz w `/danaco-nexus/danaco-programs/kod/msvc` (poza nowym pakietem Chromium przez konto admin).

## 9. Ścieżka nauki

1. Przepisy 1–2 – program konsolowy i zrozumienie problemu wielkości liter.
2. Przepisy 3–4 – Win32, Unicode, zasoby.
3. Przepisy 5–6 – CMake, DLL, PDB – struktura prawdziwego projektu.
4. Przepis 7 i sekcja 3 – Chromium i pakiet win_toolchain (po opanowaniu powyższych).

Zasada: każdy błąd „file not found” przy budowie dla Windows na Linuksie najpierw sprawdź pod kątem
wielkości liter – to przyczyna w zdecydowanej większości przypadków.

## 10. Licencja

Pliki MSVC i Windows SDK pobrano od Microsoftu z akceptacją licencji (Visual Studio Build Tools, Windows
SDK). Wolno ich używać do budowy własnego oprogramowania; **nie wolno** udostępniać samych plików MSVC/SDK
innym (np. w obrazie Dockera czy repozytorium). Redystrybuować wolno biblioteki uruchomieniowe z listy
redist (`VC/Redist/MSVC/…`, `vc_redist.x64.exe`). Program zbudowany z ich użyciem należy do autora. Pakiet
`<hash>.zip` dla Chromium – tylko do użytku wewnętrznego na tym serwerze. clang-cl/lld-link/llvm-rc –
Apache 2.0 z wyjątkiem LLVM; Chromium – licencja BSD i licencje komponentów (`about:credits`).

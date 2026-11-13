---
name: msvc-pakiet-chromium
description: "MSVC 14.51 (Visual Studio 2026) i Windows SDK 10.0.28000 na Linuksie: polecenie msvc-pakiet-chromium składa z nich pakiet win_toolchain do budowy Chromium lub forka dla Windows (depot_tools, chromium.env), a te same pliki z clang-cl i lld-link budują natywne programy i DLL Windows z ABI MSVC (STL, Win32, zasoby wersji, CMake). Używaj zawsze, gdy pada „zbuduj Chromium na Windows”, „hook win_toolchain nie ma pakietu”, „nowy SDK w Chromium”, „program Windows zgodny z Visual Studio”, „biblioteka .lib od dostawcy”, „windows.h not found”, „could not open kernel32.lib”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0789
  program: msvc-pakiet-chromium
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "MSVC 14.51.36231, SDK 10.0.28000.2270"
---

# msvc-pakiet-chromium

Na serwerze leżą pliki Microsoftu: MSVC 14.51.36231 (nagłówki STL, CRT, ATL, DIA SDK) i Windows SDK
10.0.28000.2270 (Win32, UCRT, Debugging Tools). Polecenie `msvc-pakiet-chromium` składa z nich pakiet
dla Chromium; te same pliki z `clang-cl` i `lld-link` dają programy Windows zgodne z Visual Studio.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `msvc-pakiet-chromium` → `kod/msvc/msvc-pakiet-chromium` → `zbuduj-pakiet-chromium.py` (dopisuje `--vs`, `--sdk`, `--sdk-version 10.0.28000.0`, `--out`) |
| wersje | `/danaco-nexus/danaco-programs/code/msvc/WERSJA` |
| MSVC | `kod/msvc/rozpakowane/vs18/VC/Tools/MSVC/14.51.36231` (`include`, `lib/{x64,x86,arm64}`) |
| Windows SDK | `kod/msvc/rozpakowane/sdk-10.0.28000.2270/Program Files/Windows Kits/10` (spacja w ścieżce) |
| pakiet Chromium | `kod/msvc/pakiet-chromium/8c7fa958ee.zip` i `chromium.env` (wczytuj `.`, nie wypisuj) |
| kompilator i linker | `clang-cl`, `lld-link`, `llvm-rc`, `llvm-mt`, `llvm-readobj` z LLVM w `bin/` |

Kiedy co innego: program Windows bez wymogu ABI MSVC — `x86_64-w64-mingw32-gcc` albo `zig cc`;
Rust dla Windows — `cargo-xwin`; uruchomienie i test — `wine`, wierny test — `danaco-vm
windows`; instalator — `makensis`, `wixl`; MSBuild i projekty `.vcxproj` — tylko na Windows.

## Zasady pracy

1. Pliki SDK mają mieszaną wielkość liter (`kernel32.Lib`, `Windows.h`, `SpecStrings.h`), a nagłówki
   dołączają się wzajemnie inną pisownią. Kompilatorowi podaj nakładkę VFS bez rozróżniania wielkości
   liter `-vfsoverlay vfs.yaml`, linkerowi `/link /vfsoverlay:vfs.yaml`. Generuje ją
   `scripts/nakladka-vfs.py` (0,03 s, ok. 900 kB) — raz na projekt.
2. Do pojedynczych plików używaj `scripts/clang-cl-msvc.sh`: dodaje cel `x86_64-pc-windows-msvc`,
   nagłówki, biblioteki i nakładkę (w `$VFS_MSVC` albo `$TMPDIR`); podajesz tylko własne pliki i opcje.
3. Wybierz CRT świadomie: `/MT` — samodzielny plik (120 kB); `/MD` — mniejszy, ale importuje
   `MSVCP140.dll`, `VCRUNTIME140.dll`, `api-ms-win-crt-*` i wymaga Visual C++ Redistributable
   (`vs18/VC/Redist/MSVC/14.51.36231/vc_redist.x64.exe`) albo bibliotek z
   `Redist/…/x64/Microsoft.VC145.CRT` obok programu.
4. Źródła z polskimi znakami kompiluj z `/utf-8`, łańcuchy `L"…"` i funkcje `…W`.
5. Nic nie zapisuj w `/danaco-nexus/danaco-programs/code/msvc`; nowy pakiet Chromium składa konto `danaco-official`.
6. Budowa Chromium to ok. 100 GB i wiele godzin — uzgodnij ją z właścicielem (`references/chromium.md`).

## Przepisy

### Program i pliki na serwerze

```bash przepis
msvc-pakiet-chromium --help | grep -o -- '--depot-tools DEPOT_TOOLS'
cat /danaco-nexus/danaco-programs/code/msvc/WERSJA
test -s /danaco-nexus/danaco-programs/code/msvc/pakiet-chromium/chromium.env && echo pakiet-gotowy
# oczekiwane: --depot-tools DEPOT_TOOLS
# oczekiwane: MSVC 14.51.36231
# oczekiwane: pakiet-gotowy
```

### Program konsolowy C++ uruchomiony pod Wine

```bash przepis
# limit: 300
printf '#include <cstdio>\n#include <string>\n#include <vector>\n#include <numeric>\nint main() {\n  std::vector<int> v{1, 2, 3, 4};\n  std::string s = "Suma: " + std::to_string(std::accumulate(v.begin(), v.end(), 0));\n  std::printf("%%s\\n", s.c_str());\n}\n' > witaj.cpp
export VFS_MSVC="$PWD/vfs.yaml"
bash "$SKILL_DIR/scripts/clang-cl-msvc.sh" /O2 /EHsc /MT witaj.cpp /Fewitaj.exe
file witaj.exe
trap 'timeout 60 wineserver -w 2> /dev/null || true' EXIT
WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml=" timeout 200 env -u DISPLAY wine witaj.exe > wynik.txt 2>&1
tr -d '\r' < wynik.txt
# oczekiwane: PE32+ executable for MS Windows 6.00 (console), x86-64
# oczekiwane: Suma: 10
```

### Program okienkowy Win32 i zależności DLL

```bash przepis
cat > okno.cpp <<'CPP'
#include <windows.h>
int WINAPI wWinMain(HINSTANCE, HINSTANCE, PWSTR, int) {
  return MessageBoxW(nullptr, L"Zażółć gęślą jaźń", L"Danaco", MB_OK) == 0;
}
CPP
export VFS_MSVC="$PWD/vfs.yaml"
bash "$SKILL_DIR/scripts/clang-cl-msvc.sh" /O2 /MT /utf-8 /DUNICODE okno.cpp /Feokno.exe /link /SUBSYSTEM:WINDOWS user32.lib
file okno.exe
llvm-readobj --coff-imports okno.exe | grep 'Name:'
# oczekiwane: (GUI), x86-64
# oczekiwane: Name: USER32.dll
```

`/SUBSYSTEM:WINDOWS` z `wWinMain` — bez okna konsoli. Biblioteki systemowe podawaj małymi literami;
nakładka znajdzie `User32.Lib`. Okna nie zobaczysz bez ekranu: `xvfb-run -a wine okno.exe` albo
maszyna Windows.

### Zasób wersji

```bash przepis
printf 'int main() { return 0; }\n' > p.cpp
printf '1 VERSIONINFO\nFILEVERSION 1,2,0,0\nBEGIN\n BLOCK "StringFileInfo"\n BEGIN\n  BLOCK "041504B0"\n  BEGIN\n   VALUE "CompanyName", "Danaco\\0"\n   VALUE "FileVersion", "1.2.0.0\\0"\n  END\n END\n BLOCK "VarFileInfo"\n BEGIN\n  VALUE "Translation", 0x0415, 1200\n END\nEND\n' > wersja.rc
llvm-rc -C 65001 /nologo /FO wersja.res wersja.rc
export VFS_MSVC="$PWD/vfs.yaml"
bash "$SKILL_DIR/scripts/clang-cl-msvc.sh" /O2 /MT p.cpp wersja.res /Fep.exe
strings -el p.exe | grep -E 'Danaco|1.2.0.0'
# oczekiwane: Danaco
# oczekiwane: 1.2.0.0
```

`llvm-rc` nie zna `-vfsoverlay`, więc `#include <winver.h>` w `.rc` zawiedzie przez wielkość liter —
używaj liczb (`0x0415` polski, `1200` UTF-16). `-C 65001` — plik `.rc` w UTF-8. Ikona: `1 ICON "app.ico"`.

### Projekt CMake z biblioteką DLL

```bash przepis
mkdir src
printf 'extern "C" __declspec(dllexport) double brutto(double n, double s) { return n * (1 + s); }\n' > src/liczby.cpp
printf 'int main() { return 0; }\n' > src/w.cpp
printf 'cmake_minimum_required(VERSION 3.20)\nproject(proba CXX)\nadd_library(liczby SHARED liczby.cpp)\nadd_executable(w w.cpp)\n' > src/CMakeLists.txt
cp "$SKILL_DIR/assets/windows-msvc.cmake" .
python3 "$SKILL_DIR/scripts/nakladka-vfs.py" vfs.yaml
cmake -G Ninja -S src -B build -DCMAKE_TOOLCHAIN_FILE="$PWD/windows-msvc.cmake" -DCMAKE_BUILD_TYPE=Release > /dev/null
cmake --build build -j 4 > /dev/null
ls build/liczby.dll build/liczby.lib build/w.exe
llvm-readobj --coff-exports build/liczby.dll | grep 'Name:'
# oczekiwane: build/liczby.lib
# oczekiwane: Name: brutto
```

`vfs.yaml` musi leżeć obok pliku `.cmake` (szuka go `${CMAKE_CURRENT_LIST_DIR}`). `extern "C"` daje
nazwę eksportu bez dekoracji C++ (ładowanie z C#, Pythona `ctypes`). Z `/DEBUG` dodaj
`/OPT:REF /OPT:ICF`, inaczej DLL puchnie kilkukrotnie; PDB trzymaj osobno do analizy awarii.

### Pakiet dla Chromium

```bash przepis-bez-uruchomienia
# powód: wymaga drzewa Chromium z depot_tools i konta `danaco-official`; zapisuje 1,35 GB w kod/msvc/pakiet-chromium
msvc-pakiet-chromium --depot-tools chromium/src/third_party/depot_tools --noarm
. /danaco-nexus/danaco-programs/code/msvc/pakiet-chromium/chromium.env && gclient runhooks
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `lld-link: error: could not open 'kernel32.lib'` | w SDK plik `kernel32.Lib` | `/link /vfsoverlay:vfs.yaml` |
| `'windows.h' file not found`, `'SpecStrings.h' file not found` | mieszana pisownia nagłówków | `-vfsoverlay vfs.yaml` |
| ostrzeżenie `unknown argument: '-ivfsoverlay'` | w trybie clang-cl opcja ma inną nazwę | `-vfsoverlay` |
| `no such file or directory: '/vfsoverlay'` | wersja z ukośnikiem działa tylko po `/link` | `-vfsoverlay` w kompilatorze |
| `llvm-rc`: `Exactly one input file should be provided.` | `llvm-rc` nie zna `-vfsoverlay` | `.rc` bez `#include`, stałe liczbowe |
| program nie startuje, brak `VCRUNTIME140.dll` | budowa z `/MD` | `/MT` albo biblioteki redist obok programu |
| krzaki zamiast polskich liter | źródło UTF-8 jako ANSI | `/utf-8`, `L"…"`, funkcje `…W` |
| `gclient runhooks`: brak pakietu win_toolchain | brak zmiennych `chromium.env` | `. …/chromium.env && gclient runhooks` |
| błąd montowania ciopfs | drzewo Chromium poza `/danaco-nexus` | checkout w katalogu projektu pod `/danaco-nexus` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/clang-cl-msvc.sh` | gdy budujesz pojedyncze pliki C/C++ dla Windows z ABI MSVC — podajesz tylko własne opcje |
| `scripts/nakladka-vfs.py` | gdy potrzebujesz nakładki VFS dla własnego systemu budowy albo innej architektury (`--arch x86\|arm64`) |
| `assets/windows-msvc.cmake` | gdy projekt buduje się CMake — plik narzędzi clang-cl, lld-link, MSVC i SDK |
| `references/chromium.md` | gdy budujesz Chromium dla Windows albo potrzebujesz nowego pakietu po zmianie wersji SDK |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `msvc-pakiet-chromium` · danaco-id-0789 · plik `SKILL.md`

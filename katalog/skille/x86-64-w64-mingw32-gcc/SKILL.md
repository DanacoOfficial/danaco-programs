---
name: x86-64-w64-mingw32-gcc
description: "Kompiluje krzyżowo programy C i C++ do natywnych plików Windows 64-bit (MinGW-w64, GCC 13 win32) na Linuksie: .exe konsolowe i okienkowe (-mwindows), biblioteki .dll z eksportami, zasoby wersji i ikony (windres), statyczne linkowanie bibliotek GCC, plik toolchain CMake; razem z zestawem binutils (objdump, strip, windres) i wariantem 32-bit i686. Używaj zawsze, gdy pada „skompiluj na Windows z Linuksa”, „zrób exe”, „DLL dla Windows”, „brakuje libstdc++-6.dll”, „program nie startuje u klienta na Windows”, także przed budową instalatora NSIS albo MSI."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0918
  program: x86_64-w64-mingw32-gcc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "13-win32"
---

# x86_64-w64-mingw32-gcc

GCC skonfigurowane do wytwarzania plików PE dla Windows x86-64. Wynik to prawdziwa binarka Windows
(nie emulacja), łączona dynamicznie z bibliotekami systemowymi (`KERNEL32.dll`, `msvcrt.dll`).
Na serwerze sprawdzisz ją pod `wine`, a zapakujesz `makensis` (instalator .exe) albo `wixl` (.msi).

## 1. Kiedy mingw-w64, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| program albo DLL w C/C++ dla Windows z Linuksa | `x86_64-w64-mingw32-gcc`, `x86_64-w64-mingw32-g++` |
| jedno narzędzie dla wielu celów (Windows, musl, aarch64) | `zig cc` |
| Rust dla Windows (ABI MSVC / GNU) | `cargo-xwin` / `cargo-zigbuild` |
| aplikacja .NET | `dotnet publish -r win-x64` |
| uruchomienie i test wyniku | `wine` |
| instalator | `makensis` (NSIS), `wixl` (MSI); podpis — `osslsigncode` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/x86_64-w64-mingw32-gcc` → `x86_64-w64-mingw32-gcc-win32` |
| wersja | `x86_64-w64-mingw32-gcc-win32 (GCC) 13-win32` (model wątków win32) |
| drzewo | `/danaco-nexus/danaco-programs/kod/mingw-w64/program/usr`, biblioteki Windows w `…/usr/x86_64-w64-mingw32` |
| aliasy | `x86_64-w64-mingw32-g++`, `-objdump`, `-windres`, `-strip`, `-nm`, `-ld`, `-ar` i in.; wariant 32-bit `i686-w64-mingw32-*` |

## 3. Zasady pracy

1. C++ kompiluj `x86_64-w64-mingw32-g++` — `gcc` nie dołącza `libstdc++`.
2. Program dla klienta linkuj `-static` (albo `-static-libgcc -static-libstdc++`): bez tego `.exe`
   z C++ wymaga `libgcc_s_seh-1.dll` i `libstdc++-6.dll`, których Windows nie ma. Sprawdzaj listę
   `x86_64-w64-mingw32-objdump -p plik.exe | grep 'DLL Name'` — dozwolone tylko biblioteki systemowe.
3. Brak DLL pod Wine kończy się **bez komunikatu kodem 53**; przyczynę pokazuje
   `WINEDEBUG=err+module wine plik.exe`.
4. Aplikacja okienkowa: `-mwindows` (bez okna konsoli); biblioteka: `-shared -o x.dll` i
   `__declspec(dllexport)` przy eksportowanych funkcjach.
5. Wersja i producent widoczne we Właściwościach pliku: zasób `VERSIONINFO` kompilowany
   `x86_64-w64-mingw32-windres plik.rc -O coff -o plik.o` i dołączany do linkowania.
6. Polskie znaki w argumentach i ścieżkach: punkt wejścia `wmain` z `-municode`.
7. Projekty CMake: plik toolchain z `references/cmake-i-zaleznosci.md`.

Dlaczego tak pilnować bibliotek: na serwerze wszystko „działa”, bo Wine i drzewo MinGW zawierają
każdą potrzebną bibliotekę. Użytkownik końcowy ma jednak czysty Windows, na którym brakujący plik
DLL kończy się komunikatem o błędzie systemu albo cichym zamknięciem programu. Statyczne łączenie
bibliotek GCC zwiększa plik, ale usuwa całą klasę zgłoszeń od klientów.

## 4. Przepisy

### Przepis 1: program konsolowy C

```bash przepis
printf '#include <stdio.h>\nint main(void) { printf("Faktura OK\\n"); return 3; }\n' > a.c
x86_64-w64-mingw32-gcc -O2 -o a.exe a.c
file a.exe
# oczekiwane: PE32+ executable for MS Windows 5.02 (console), x86-64
```

### Przepis 2: C++ — zależności DLL przy linkowaniu dynamicznym i statycznym

```bash przepis
printf '#include <iostream>\n#include <string>\nint main() { std::string s = "Faktura OK"; std::cout << s << std::endl; }\n' > b.cpp
x86_64-w64-mingw32-g++ -O2 -o dyn.exe b.cpp
x86_64-w64-mingw32-g++ -O2 -static -o stat.exe b.cpp
x86_64-w64-mingw32-objdump -p dyn.exe | grep -o 'lib[a-z_+-]*-[0-9]*\.dll'
x86_64-w64-mingw32-objdump -p stat.exe | grep -c 'DLL Name'
# oczekiwane: libgcc_s_seh-1.dll
# oczekiwane: libstdc++-6.dll
# oczekiwane: 2
```

`dyn.exe` ma ok. 128 KB, `stat.exe` ok. 2,4 MB, ale działa na każdym Windows bez dodatkowych plików.

### Przepis 3: DLL z eksportem i aplikacja okienkowa

```bash przepis
printf '__declspec(dllexport) int dodaj(int a, int b) { return a + b; }\n' > bib.c
x86_64-w64-mingw32-gcc -O2 -shared -o bib.dll bib.c
x86_64-w64-mingw32-objdump -p bib.dll | grep -o 'dodaj'
printf 'int main(void) { return 0; }\n' > g.c
x86_64-w64-mingw32-gcc -O2 -mwindows -o g.exe g.c && file g.exe | grep -o '(GUI)'
# oczekiwane: dodaj
# oczekiwane: (GUI)
```

### Przepis 4: zasób wersji wkompilowany w .exe

```bash przepis
cp "$SKILL_DIR/assets/wersja.rc" .
printf 'int main(void) { return 0; }\n' > p.c
x86_64-w64-mingw32-windres wersja.rc -O coff -o wersja.o
x86_64-w64-mingw32-gcc -O2 -o p.exe p.c wersja.o
x86_64-w64-mingw32-strings -e l p.exe | grep -E '^(Danaco|1\.2\.0\.0)$'
# oczekiwane: Danaco
# oczekiwane: 1.2.0.0
```

### Przepis 5: test wyniku pod Wine z kodem wyjścia

```bash przepis
# limit: 300
trap 'timeout 60 wineserver -w 2> /dev/null || true' EXIT
printf '#include <stdio.h>\nint main(void) { printf("Faktura OK\\n"); return 3; }\n' > a.c
x86_64-w64-mingw32-gcc -O2 -o a.exe a.c
WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml=" env -u DISPLAY wine a.exe > wynik.txt 2>&1 || echo "kod=$?"
cat wynik.txt
# oczekiwane: kod=3
# oczekiwane: Faktura OK
```

Wine przekazuje kod wyjścia programu, więc test nadaje się do kontroli. Pierwsze uruchomienie w sesji
trwa ok. 35 s (start `wineserver`), kolejne ułamek sekundy.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| u klienta „brak libstdc++-6.dll” albo pod Wine kod 53 bez komunikatu | linkowanie dynamiczne bibliotek GCC | `-static`, kontrola `objdump -p … \| grep 'DLL Name'` |
| `undefined reference to std::…` | C++ kompilowane `gcc` | `x86_64-w64-mingw32-g++` |
| funkcji nie widać z `GetProcAddress` | brak `__declspec(dllexport)` | dodaj atrybut albo plik `.def` |
| czarne okno konsoli przy programie okienkowym | brak `-mwindows` | `-mwindows` |
| zniekształcone polskie znaki w argumentach | punkt wejścia `main` (ANSI) | `wmain` i `-municode` |
| CMake znajduje biblioteki Linuksa | brak pliku toolchain | `references/cmake-i-zaleznosci.md` |
| SmartScreen ostrzega przed plikiem | brak podpisu Authenticode | `osslsigncode sign` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/wersja.rc` | wzór zasobu `VERSIONINFO` (producent, opis, wersja, język polski) — przepis 4 |
| `references/cmake-i-zaleznosci.md` | plik toolchain CMake, Rust z celem GNU, ikony, wariant 32-bit, lista kontrolna programu dla Windows |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `x86-64-w64-mingw32-gcc` · danaco-id-0918 · plik `SKILL.md`

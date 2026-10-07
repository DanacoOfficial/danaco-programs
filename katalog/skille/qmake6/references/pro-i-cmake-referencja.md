# Referencja zmiennych .pro, CMake+Qt6 i dodatkowe przepisy

Uzupełnienie SKILL.md — pełniejsza tabela zmiennych plików `.pro`, dwa dodatkowe przetestowane
przepisy (biblioteka statyczna, przekierowanie katalogu wyjściowego) i uwagi o typowych problemach
CMake+Qt6.

## Dodatkowy przepis 13 — biblioteka statyczna (`TEMPLATE = lib`, `CONFIG += staticlib`)

```
cat > matematyka.h << 'EOF'
#pragma once
int dodaj(int a, int b);
EOF
cat > matematyka.cpp << 'EOF'
#include "matematyka.h"
int dodaj(int a, int b) { return a + b; }
EOF
cat > matematyka.pro << 'EOF'
TEMPLATE = lib
CONFIG += staticlib c++17
QT -= gui
HEADERS += matematyka.h
SOURCES += matematyka.cpp
TARGET = matematyka
EOF
qmake6 matematyka.pro
make
```
Wynik (przetestowane): `g++ -c -fPIC ... -o matematyka.o matematyka.cpp` a następnie
`ar cqs libmatematyka.a matematyka.o` — biblioteka statyczna `libmatematyka.a` (1364 B). Zwróć uwagę:
`qmake6` automatycznie dodaje `-fPIC` nawet dla biblioteki STATYCZNEJ na tym systemie (bezpieczna
wartość domyślna, przydatna gdyby ta sama biblioteka miała być później wlinkowana do bibliteki
współdzielonej innego modułu).

## Dodatkowy przepis 14 — przekierowanie katalogu wyjściowego (`DESTDIR`)

```
echo "DESTDIR = wyjscie" >> matematyka.pro
qmake6 matematyka.pro
make clean && make
ls wyjscie/
```
Wynik (przetestowane): `libmatematyka.a` trafia do podkatalogu `wyjscie/` zamiast katalogu bieżącego —
przydatne przy organizowaniu wielu wariantów budowy (debug/release, różne architektury) w osobnych
katalogach bez kolizji nazw plików.

## Tabela najważniejszych zmiennych `.pro`

| Zmienna | Znaczenie | Przykład |
|---|---|---|
| `TEMPLATE` | Typ celu budowy | `app` (domyślny), `lib`, `subdirs` |
| `QT` | Moduły Qt do dołączenia/wyłączenia | `QT += core gui widgets`, `QT -= gui` |
| `CONFIG` | Flagi budowy i tryby | `c++17`, `console`, `debug`/`release`, `staticlib` |
| `SOURCES` | Pliki `.cpp` | `SOURCES += a.cpp b.cpp` |
| `HEADERS` | Pliki `.h` (do MOC — system sygnałów/slotów Qt) | `HEADERS += widget.h` |
| `TARGET` | Nazwa binarki/biblioteki wynikowej | `TARGET = moja-aplikacja` |
| `DESTDIR` | Katalog wyjściowy binarki | `DESTDIR = build/wyjscie` |
| `INCLUDEPATH` | Dodatkowe katalogi nagłówków | `INCLUDEPATH += ../wspolne` |
| `LIBS` | Dodatkowe biblioteki do linkowania | `LIBS += -lssl -lcrypto` |
| `DEFINES` | Makra preprocesora | `DEFINES += WERSJA_DEBUG` |
| `RESOURCES` | Plik zasobów Qt (`.qrc`) — ikony, obrazy wbudowane w binarkę | `RESOURCES += zasoby.qrc` |
| `VERSION` | Numer wersji wbudowany w binarkę/bibliotekę | `VERSION = 1.2.3` |

## Typowe problemy CMake + Qt6 (poza tym, co już przetestowano w SKILL.md)

- **`Could not find a package configuration file provided by "Qt6"`** — CMake nie widzi instalacji Qt.
  Na tym serwerze Qt jest w standardowej ścieżce systemowej (`/usr/lib/x86_64-linux-gnu`), więc
  `find_package(Qt6 ...)` działa bez dodatkowych zmiennych (potwierdzone w przepisie 7 SKILL.md).
  Gdyby jednak Qt było zainstalowane w niestandardowej ścieżce (np. build lokalny), trzeba by dodać
  `-DCMAKE_PREFIX_PATH=<ścieżka_do_Qt>/lib/cmake` przy wywołaniu `cmake`.
- **Automatyczne MOC/UIC/RCC:** projekty CMake z klasami Qt używającymi `Q_OBJECT` (sygnały/sloty)
  wymagają `set(CMAKE_AUTOMOC ON)` w `CMakeLists.txt` (odpowiednik automatycznego wywołania `moc` przez
  `qmake6` dla plików wymienionych w `HEADERS`) — bez tego kompilacja klas z `Q_OBJECT` kończy się
  błędem linkowania o brakujących symbolach `vtable`.
- **`add_executable`/`add_library` przed czy po `find_package`?** Zawsze PO — `target_link_libraries`
  odwołujące się do `Qt6::Core` wymaga, żeby `find_package(Qt6 ...)` już wykonał się wcześniej w
  pliku, inaczej CMake zgłasza nieznany cel (`Qt6::Core`).

## Kiedy .pro, kiedy CMake — rekomendacja

Dla NOWEGO, prostego projektu klienta na tym serwerze: **CMake** (przepisy 7-8 SKILL.md) jest lepszym
domyślnym wyborem — to kierunek, w którym rozwija się cały ekosystem Qt (Qt Creator, dokumentacja
oficjalna Qt 6 przykłady w CMake), łatwiej integruje się z innymi bibliotekami C++ niebędącymi Qt
(`find_package` dla dowolnej biblioteki), i **`cmake`/`ninja` mają już własne, dojrzałe skille w
rejestrze serwera** do dalszych, bardziej zaawansowanych potrzeb budowania. `.pro`/`qmake6` zostaje
właściwym wyborem, gdy KLIENT DOSTARCZA istniejący projekt już zbudowany w tym systemie — wtedy trzeba
znać `qmake6`, żeby go w ogóle skompilować, niezależnie od własnych preferencji.

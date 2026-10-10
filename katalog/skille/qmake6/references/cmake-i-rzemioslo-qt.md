---
skill: qmake6
danaco-id: danaco-id-0842
program: qmake6
plik: references/cmake-i-rzemioslo-qt.md
temat: "Qt 6 w CMake, działanie moc i zasobów, sanitizery w qmake, dystrybucja i dobór qmake kontra CMake"
---

# CMake i rzemiosło Qt

## Kiedy czytać ten plik

Czytaj go, gdy projekt używa CMake zamiast pliku `.pro`, gdy trzeba zrozumieć moc, zasoby i tłumaczenia albo przygotować aplikację do dystrybucji.

## Spis treści

1. Qt 6 w CMake
2. Moc, zasoby i tłumaczenia
3. Testy i sanitizery
4. Dystrybucja
5. Dobór: qmake czy CMake

## 1. Qt 6 w CMake

```
cmake_minimum_required(VERSION 3.16)
project(aplikacja LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_AUTOMOC ON)
find_package(Qt6 REQUIRED COMPONENTS Core Widgets)
add_executable(aplikacja glowny.cpp)
target_link_libraries(aplikacja PRIVATE Qt6::Core Qt6::Widgets)
```

- `find_package(Qt6 …)` działa bez dodatkowych zmiennych, bo Qt leży w systemowej ścieżce `/usr/lib/x86_64-linux-gnu`. Dla Qt w innym
  miejscu dodaj `-DCMAKE_PREFIX_PATH=<prefiks>`.
- `find_package` musi poprzedzać `target_link_libraries` z `Qt6::…`.
- `CMAKE_AUTOMOC ON` (oraz `AUTORCC`, `AUTOUIC`) zastępuje ręczne reguły moc, rcc i uic; bez niego klasy z `Q_OBJECT` kończą się
  błędami `vtable`.
- Generator: `cmake -S . -B build -G Ninja && cmake --build build`. Szczegóły narzędzi: skille `cmake` i `ninja`.

## 2. Moc, zasoby i tłumaczenia

- **moc** przetwarza nagłówki z `Q_OBJECT`, tworząc kod metaobiektów (sygnały, sloty, właściwości). W `.pro` nagłówek musi być w `HEADERS`;
  klasa z `Q_OBJECT` zdefiniowana w pliku `.cpp` wymaga na końcu pliku `#include "nazwa.moc"`.
- **Zasoby `.qrc`** dołączają pliki do binarki; w kodzie ścieżka zaczyna się od `:/`. Działają niezależnie od katalogu roboczego.
- **Tłumaczenia:** teksty w `tr()`; liczby mnogie `tr("%n file(s)", nullptr, n)` — polski ma trzy formy, więc `lupdate` tworzy trzy pola
  `numerusform`. `CONFIG += lrelease embed_translations` kompiluje `.ts` do `.qm` i dołącza jako zasób `:/i18n/…`.
  Komunikat `Generated 1 translation(s) (1 finished and 0 unfinished)` powinien mieć zero niedokończonych.

## 3. Testy i sanitizery

- `QtTest`: `QT += testlib`, `CONFIG += testcase`; kod wyjścia równa się liczbie nieudanych testów; `-o plik.xml,junitxml` daje raport.
  `QSignalSpy` sprawdza sygnały bez pętli zdarzeń GUI. Testy widżetów uruchamiaj z `QT_QPA_PLATFORM=offscreen`.
- Sanitizery: `CONFIG += sanitizer sanitize_address sanitize_undefined debug`; błąd pamięci kończy program z raportem i wierszem kodu.
  Buduj wydanie bez sanitizerów.
- Ostrzeżenia: `CONFIG += warn_on`, a w CI `QMAKE_CXXFLAGS += -Werror`.

## 4. Dystrybucja

Binarka linkuje Qt dynamicznie (`ldd aplikacja | grep Qt6`). Na innym systemie potrzebne są te same lub nowsze biblioteki Qt 6 albo
paczka z zależnościami (`.deb`, Flatpak). Sprawdzaj w czystym kontenerze, nie tylko tutaj. Statyczne linkowanie Qt zmienia obowiązki
dystrybucyjne i wymaga osobnej decyzji właściciela projektu.

## 5. Dobór: qmake czy CMake

| Sytuacja | Wybór |
|---|---|
| projekt dostarczony z plikiem `.pro` | `qmake6` |
| nowy projekt Qt 6 | CMake z `find_package(Qt6)` |
| projekt łączony z innymi bibliotekami C++ | CMake |
| aplikacja Qt w Pythonie | `python-aplikacje` (PySide6) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qmake6` · danaco-id-0842 · plik `references/cmake-i-rzemioslo-qt.md`

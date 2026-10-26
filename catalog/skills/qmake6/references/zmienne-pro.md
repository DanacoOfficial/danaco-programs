---
skill: qmake6
danaco-id: danaco-id-0842
program: qmake6
plik: references/zmienne-pro.md
temat: "Zmienne plików .pro: moduły, konfiguracja, źródła, zasoby, biblioteki i wynik budowy"
---

# Zmienne plików .pro

## Kiedy czytać ten plik

Czytaj go, gdy piszesz albo czytasz plik `.pro` i potrzebujesz znaczenia zmiennej, operatora lub wzorca typu biblioteki.

## Spis treści

1. Najważniejsze zmienne
2. Operatory
3. Typy celów
4. Opcje wiersza poleceń qmake6

## 1. Najważniejsze zmienne

| Zmienna | Znaczenie | Przykład |
|---|---|---|
| `TEMPLATE` | typ celu | `app` (domyślny), `lib`, `subdirs` |
| `QT` | moduły Qt | `QT += core gui widgets`, `QT -= gui`, `QT += testlib` |
| `CONFIG` | flagi budowy | `c++17`, `console`, `debug`, `release`, `staticlib`, `testcase`, `lrelease`, `embed_translations` |
| `SOURCES` | pliki `.cpp` | `SOURCES += a.cpp b.cpp` |
| `HEADERS` | nagłówki; te z `Q_OBJECT` przechodzą przez `moc` | `HEADERS += widget.h` |
| `FORMS` | pliki Qt Designera `.ui` | `FORMS += okno.ui` |
| `RESOURCES` | zasoby `.qrc` wkompilowane w binarkę | `RESOURCES += zasoby.qrc` |
| `TRANSLATIONS` | pliki `.ts` tłumaczeń | `TRANSLATIONS += app_pl.ts` |
| `TARGET` | nazwa wyniku | `TARGET = moja-aplikacja` |
| `DESTDIR` | katalog wyjściowy wyniku | `DESTDIR = wyjscie` |
| `INCLUDEPATH` | dodatkowe katalogi nagłówków | `INCLUDEPATH += ../wspolne` |
| `LIBS` | dodatkowe biblioteki | `LIBS += -L../lib -lmoja` |
| `DEFINES` | makra preprocesora | `DEFINES += WERSJA_PROBNA` |
| `VERSION` | numer wersji wbudowany w wynik | `VERSION = 1.2.3` |
| `QMAKE_CXXFLAGS` | dodatkowe flagi kompilatora | `QMAKE_CXXFLAGS += -Werror` |

## 2. Operatory

`=` ustawia, `+=` dopisuje, `-=` usuwa, `*=` dopisuje, jeśli wartości jeszcze nie ma, `~=` podmienia przez wyrażenie. Warunki:
`win32 { … }`, `unix { … }`, `CONFIG(debug, debug|release) { … }`. Wartości z wiersza poleceń: `qmake6 projekt.pro "CONFIG+=debug"`.

## 3. Typy celów

- `app` — aplikacja; `CONFIG -= app_bundle` wyłącza pakiet na macOS.
- `lib` — biblioteka współdzielona; z `CONFIG += staticlib` statyczna (qmake dodaje `-fPIC`).
- `subdirs` — kilka projektów: `SUBDIRS += biblioteka aplikacja`, kolejność zależności przez `aplikacja.depends = biblioteka`.
- Testy: `CONFIG += testcase` i `QT += testlib` — cel `make check` uruchamia testy.

## 4. Opcje wiersza poleceń qmake6

| Opcja | Działanie |
|---|---|
| `qmake6 plik.pro` | Makefile z projektu |
| `qmake6 -project` | szkielet `.pro` z istniejących źródeł |
| `qmake6 -query [ZMIENNA…]` | ścieżki i wersja Qt (`QT_VERSION`, `QT_INSTALL_LIBS`, `QT_INSTALL_HEADERS`) |
| `qmake6 -o Makefile` | nazwa wygenerowanego pliku |
| `qmake6 "CONFIG+=debug"` | zmienna z wiersza poleceń |
| `qmake6 -recursive` | `Makefile` także w podkatalogach (`subdirs`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qmake6` · danaco-id-0842 · plik `references/zmienne-pro.md`

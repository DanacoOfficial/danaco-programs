---
name: qmake6
description: "Generator plików Makefile dla projektów Qt 6.10 (`qmake6`, QMake 3.1) — z plików `.pro` (klasyczne podejście Qt) albo jako cel `find_package(Qt6)` w nowoczesnym CMake. Użyj tego skilla, gdy zadanie klienta wymaga zbudowania aplikacji C++/Qt (konsolowej albo z interfejsem QtWidgets) na serwerze: kompilacja istniejącego projektu Qt, przygotowanie szkieletu nowego projektu, diagnoza błędu budowy („brak modułu Qt\", „nie widzi nagłówka\"), zbudowanie i URUCHOMIENIE aplikacji z oknem pod wirtualnym wyświetlaczem (`xvfb-run`) z weryfikacją zrzutem ekranu. Sięgaj po ten skill przy słowach „Qt\", „QMake\", „QtWidgets\", „aplikacja C++ z GUI\", „.pro\", „find_package(Qt6)\"."
license: >
  Qt 6 (moduły Core/Gui/Widgets użyte w tym skillu) — licencja podwójna: **LGPL-3.0-or-later** (albo
  GPL-2.0/GPL-3.0 dla niektórych modułów dodatkowych) dla wydania open source, ALBO licencja
  komercyjna Qt Company. LGPL-3 pozwala na użycie w projektach zamkniętych pod warunkiem dynamicznego
  linkowania (tak jak w tym skillu — biblioteki `.so`, nie statyczne) i możliwości podmiany biblioteki
  Qt przez użytkownika końcowego. ZAZNACZ klientowi wprost, gdy projekt ma być komercyjnie
  dystrybuowany: sprawdź, których modułów Qt faktycznie używa (niektóre dodatkowe moduły Qt bywają
  GPL-only, bez opcji LGPL) i czy wymagane jest dynamiczne linkowanie zamiast statycznego.
---

# qmake6 — budowanie aplikacji Qt 6 (QMake i CMake) na serwerze bez ekranu

## 1. Do czego służy i kiedy sięgać

`qmake6` generuje plik `Makefile` z opisu projektu `.pro` (klasyczny system budowania Qt) — deklaruje
się w nim moduły Qt (`QT += core gui widgets`), standard C++, pliki źródłowe, a `qmake6` produkuje
gotowy `Makefile` do `make`. Qt 6.10 na tym serwerze wspiera też nowoczesne podejście: CMake z
`find_package(Qt6 COMPONENTS ...)` — narzędzie równoważne, bez pliku `.pro`. Ten skill pokazuje OBA
podejścia, bo projekty klientów Nexusa mogą używać dowolnego z nich.

**Mocne strony:**
- Kompilacja aplikacji Qt (nawet z GUI, `QtWidgets`) **nie wymaga wyświetlacza** — potrzebny jest
  dopiero przy URUCHOMIENIU gotowej binarki z oknem, i to rozwiązuje `xvfb-run -a` (patrz sekcja 3).
- Diagnostyka środowiska jednym poleceniem: `qmake6 -query` pokazuje dokładne ścieżki instalacji Qt
  (biblioteki, nagłówki, wersja) bez przeszukiwania systemu plików ręcznie.
- `qmake6 -project` generuje szkielet `.pro` z istniejących źródeł — szybki start dla małego projektu
  bez pisania configu od zera.
- Błędy konfiguracji (brakujący moduł Qt) są zgłaszane jasno na etapie `qmake6`, PRZED kompilacją —
  szybsza pętla diagnostyczna niż czekanie na błąd konsolidatora.

**Kiedy NIE używać:**
- Projekt już używa czystego CMake bez `.pro` → używaj `cmake`/`ninja` bezpośrednio z
  `find_package(Qt6 ...)` (przepisy 7-8) — `qmake6` nie jest wtedy potrzebny wcale.
- Aplikacja QML/Qt Quick (deklaratywny interfejs) → wymaga dodatkowo modułu `Qml`/`Quick` i innego
  modelu uruchomienia (`QQmlApplicationEngine`) — poza zakresem tego skilla skupionego na
  QtCore/QtWidgets, choć mechanika `qmake6`/CMake jest analogiczna.
- Budowa na Windows/macOS z tego serwera Linux → to wymaga cross-kompilacji, osobne zagadnienie
  (rejestr serwera: sekcja narzędzi Windows-krzyżowo, jeśli dotyczy).

## 2. Uruchamianie na serwerze Nexusa

`qmake6` w PATH. Wersja: **QMake 3.1, Qt 6.10.2** (sprawdzone `qmake6 --version` →
`QMake version 3.1` / `Using Qt version 6.10.2 in /usr/lib/x86_64-linux-gnu`). Kompilator: `g++`
(GNU 15.2.0, potwierdzone przy budowie). Towarzyszące narzędzia potwierdzone obecne: `cmake`,
`ninja`, `xvfb-run`.

## 3. Warunki pracy agenta

Z `_zrodla/srodowisko-pracy-agenta.txt`:

> Ekranu serwera w piaskownicy nie ma: program z oknem uruchamiasz przez `xvfb-run -a`, który daje mu
> własny ekran na czas wywołania.

Konkretnie dla Qt: **KOMPILACJA nigdy nie wymaga wyświetlacza** (to zwykła kompilacja C++, `g++`
+ linkowanie z bibliotekami Qt, weryfikowane w przepisach 2 i 4 — działa identycznie z/bez `xvfb-run`).
Wyświetlacz jest potrzebny DOPIERO przy URUCHOMIENIU binarki, która tworzy okno (`QApplication` +
widget), np. `QLabel`/`QMainWindow` — taką binarkę uruchamiaj zawsze pod `xvfb-run -a ./aplikacja`
(przepis 5). Aplikacje czysto konsolowe (`QCoreApplication`, bez żadnego widoku) działają bez `xvfb-run`
identycznie jak zwykły program C++ (przepis 3). Do wizualnej weryfikacji wyniku (czy okno wygląda
poprawnie) agent może zrzucić ekran PROGRAMOWO z poziomu własnego kodu Qt (`QScreen::grabWindow` +
`QPixmap::save`, przepis 12) — nie potrzeba osobnego narzędzia do zrzutu ekranu z zewnątrz, wystarczy
dopisać to do kodu testowego aplikacji.

## 4. Przegląd opcji istotnych w praktyce

- `qmake6 plik.pro` — generuje `Makefile` z opisu `.pro` w bieżącym katalogu.
- `qmake6 -project` — generuje SZKIELET `.pro` na podstawie plików źródłowych już obecnych w katalogu
  (`SOURCES`, `TARGET` odgadnięte automatycznie z nazwy katalogu).
- `qmake6 -query [ZMIENNA...]` — wypisuje ścieżki/parametry instalacji Qt (`QT_INSTALL_LIBS`,
  `QT_INSTALL_HEADERS`, `QT_VERSION`, i inne) — bez argumentów wypisuje wszystkie.
- Zmienne kluczowe w pliku `.pro`:
  - `QT += core` / `QT += core gui widgets` — które moduły Qt dołączyć (bez GUI/Widgets dla aplikacji
    czysto konsolowej — mniejsza binarka, brak zależności od `libQt6Gui`/`libQt6Widgets`).
  - `CONFIG += c++17 console` — standard C++ i (dla aplikacji bez GUI) tryb konsolowy.
  - `CONFIG += debug` / `CONFIG += release` — tryb budowy (wpływa na obecność symboli debugowania
    `-g`, patrz przepis 11).
  - `SOURCES`, `HEADERS`, `TARGET` — pliki źródłowe/nagłówkowe i nazwa binarki wynikowej.
- CMake jako alternatywa: `find_package(Qt6 REQUIRED COMPONENTS Core Widgets)` +
  `target_link_libraries(cel PRIVATE Qt6::Core Qt6::Widgets)` — standardowy nowoczesny wzorzec,
  budowany zwykłym `cmake -G Ninja` + `ninja` (przepisy 7-8), bez potrzeby `qmake6` w ogóle.

## 5. Przepisy krok po kroku (przetestowane 28.09.2026 na ns341156)

**1. Sprawdzenie wersji i obecności narzędzi towarzyszących:**
```
qmake6 --version
which g++ cmake ninja xvfb-run
```
Wynik: `QMake version 3.1` / `Using Qt version 6.10.2 in /usr/lib/x86_64-linux-gnu`, wszystkie 4
narzędzia towarzyszące obecne (`/usr/bin/g++`, `/usr/bin/cmake`, `/usr/bin/ninja`,
`/usr/bin/xvfb-run`).

**2. Budowa aplikacji konsolowej QtCore (bez GUI) — `.pro` + `qmake6` + `make`:**
```
cat > console-app.pro << 'EOF'
QT -= gui
QT += core
CONFIG += c++17 console
CONFIG -= app_bundle
SOURCES += glowny.cpp
TARGET = console-app
EOF
qmake6 console-app.pro
make -j4
```
Wynik: `qmake6` — 0,029 s (tworzy `Makefile` + plik `.qmake.stash`); `make -j4` — 0,620 s, binarka
`console-app` (22 288 B). Polecenie kompilacji widoczne w logu: `g++ ... -DQT_CORE_LIB -I.
-I/usr/include/x86_64-linux-gnu/qt6 ... -o glowny.o glowny.cpp`.

**3. Uruchomienie binarki konsolowej — BEZ potrzeby `xvfb-run` (brak GUI):**
```
./console-app
```
Wynik: poprawne działanie (`Lista: QList("jeden", "dwa", "trzy")`, `Liczba elementow: 3`), kod
wyjścia 0 — dokładnie jak zwykły program C++, bez żadnych specjalnych wymagań środowiskowych.

**4. Budowa aplikacji QtWidgets (z oknem):**
```
cat > widgets-app.pro << 'EOF'
QT += core gui widgets
CONFIG += c++17
SOURCES += glowny.cpp
TARGET = widgets-app
EOF
qmake6 widgets-app.pro
make -j4
```
Wynik: `qmake6` — 0,014 s; `make -j4` — 0,772 s (dłużej niż wersja bez GUI — więcej bibliotek do
linkowania: `libQt6Widgets.so`, `libQt6Gui.so`, `libGLX.so`, `libOpenGL.so`), binarka `widgets-app`
(17 496 B). **Kompilacja zakończona sukcesem BEZ dostępu do wyświetlacza** — potwierdza, że budowa
GUI Qt nie wymaga X11/Wayland w żadnym momencie procesu `qmake6`/`make`.

**5. Uruchomienie aplikacji z oknem POD `xvfb-run` (wymagane dopiero na tym etapie):**
```
timeout 10 xvfb-run -a ./widgets-app
```
Wynik: kod wyjścia 0 (aplikacja pokazała etykietę i zamknęła się sama przez `QTimer::singleShot` po
500 ms — wzorzec do testów automatycznych: NIGDY nie uruchamiaj aplikacji GUI pod `wasmtime`-jak
agentem bez automatycznego zamknięcia, inaczej proces będzie czekał w nieskończoność na interakcję
użytkownika).

**6. Generowanie szkieletu `.pro` z istniejących źródeł (`qmake6 -project`):**
```
mkdir auto-projekt && cd auto-projekt
cp ../console-app/glowny.cpp .
qmake6 -project
cat *.pro
```
Wynik: gotowy plik `auto-projekt.pro` z `TEMPLATE = app`, `TARGET = auto-projekt` (nazwa z katalogu),
`SOURCES += glowny.cpp` (wykryte automatycznie) — dobry punkt startowy do ręcznego dopracowania
(dodania `QT +=`, `CONFIG +=` według potrzeb).

**7. Alternatywa — konfiguracja przez CMake z `find_package(Qt6)` (bez `.pro`/`qmake6` w ogóle):**
```
cat > CMakeLists.txt << 'EOF'
cmake_minimum_required(VERSION 3.16)
project(cmake-app LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
find_package(Qt6 REQUIRED COMPONENTS Core)
add_executable(cmake-app glowny.cpp)
target_link_libraries(cmake-app PRIVATE Qt6::Core)
EOF
mkdir build && cd build
cmake .. -G Ninja
```
Wynik: 0,207 s, poprawne wykrycie kompilatora (`GNU 15.2.0`) i modułu `Qt6::Core`, „Configuring done" /
„Generating done" — `find_package(Qt6 ...)` działa bez dodatkowych zmiennych środowiskowych na tym
serwerze (Qt zainstalowane w standardowej ścieżce systemowej `/usr/lib/x86_64-linux-gnu`, wykrywane
automatycznie przez CMake).

**8. Budowa przez Ninja (drugi krok CMake) i uruchomienie:**
```
ninja
./cmake-app
```
Wynik: 0,512 s (`[1/2] Building CXX object`, `[2/2] Linking CXX executable`), uruchomienie wypisuje
`CMake + Qt6 dziala poprawnie` — pełna równoważność funkcjonalna z podejściem `.pro`/`qmake6` z
przepisów 2-3, tylko innym systemem budowania.

**9. Diagnostyka środowiska Qt (`qmake6 -query`) — przydatne przy debugowaniu „nie znajduje Qt":**
```
qmake6 -query QT_INSTALL_LIBS QT_INSTALL_HEADERS QT_VERSION
```
Wynik:
```
QT_INSTALL_LIBS:/usr/lib/x86_64-linux-gnu
QT_INSTALL_HEADERS:/usr/include/x86_64-linux-gnu/qt6
QT_VERSION:6.10.2
```
Jedno polecenie zamiast ręcznego przeszukiwania systemu plików — dobry PIERWSZY krok diagnostyczny,
gdy CMake albo `qmake6` zgłasza, że nie znajduje Qt.

**10. Typowy błąd — nieistniejący moduł Qt w `QT +=` (rozpoznanie i czytelny komunikat):**
```
cat > blad.pro << 'EOF'
QT += core moduł_ktory_nie_istnieje
CONFIG += c++17 console
SOURCES += glowny.cpp
TARGET = blad-test
EOF
qmake6 blad.pro
```
Wynik: `Project ERROR: Unknown module(s) in QT: moduł_ktory_nie_istnieje`, kod wyjścia **3** — błąd
zgłoszony NATYCHMIAST na etapie `qmake6`, przed próbą kompilacji, z nazwą dokładnie tego modułu,
którego brakuje — dobry, jednoznaczny sygnał do poprawy pliku `.pro` (literówka w nazwie modułu albo
próba użycia modułu Qt Commercial/dodatkowego, którego nie ma w tej instalacji).

**11. Weryfikacja trybu debug/release — obecność flagi `-g` przy `CONFIG += debug`:**
```
echo "CONFIG += debug" >> console-app.pro
qmake6 console-app.pro
make clean && make | grep -o '\-g '
```
Wynik: `-g ` widoczne w wywołaniu kompilatora — potwierdza, że `CONFIG += debug` faktycznie włącza
symbole debugowania (przydatne przy przygotowywaniu buildu do debugowania klientowi vs buildu
produkcyjnego `release` bez tej flagi, mniejszego i szybszego).

**12. Weryfikacja WIZUALNA wyniku — zrzut ekranu aplikacji GUI pod `xvfb-run` zapisany do PNG:**
```cpp
QTimer::singleShot(300, [&](){
    QScreen *screen = QGuiApplication::primaryScreen();
    QPixmap pix = screen->grabWindow(etykieta.winId());
    pix.save("zrzut.png");
    QApplication::quit();
});
```
```
qmake6 widgets-app2.pro && make
timeout 10 xvfb-run -a ./widgets-app2
file zrzut.png
```
Wynik: `zrzut.png: PNG image data, 320 x 80, 8-bit/color RGB, non-interlaced` (4526 B) — REALNY,
sprawdzalny dowód, że okno faktycznie się wyrenderowało z oczekiwanym rozmiarem, gotowy do przekazania
klientowi jako podgląd albo do dalszej automatycznej kontroli (np. `magick compare` z wzorcem).

Razem 12 przetestowanych kroków. Pełny log w `proby/wynik-qmake1.txt` i `proby/wynik-qmake2.txt`,
przykładowy zrzut w `proby/zrzut.png`.

## 5a. Rzemiosło Qt, które decyduje o jakości (sprawdzone 01.10.2026)

**Zasady:**
- Każda klasa z `Q_OBJECT` (sygnały, sloty, `qobject_cast`, właściwości) musi przejść przez `moc`.
  W `.pro` nagłówek z `Q_OBJECT` **musi** być w `HEADERS`; klasa z `Q_OBJECT` zdefiniowana w `.cpp`
  wymaga na końcu pliku `#include "plik.moc"`. W CMake: `set(CMAKE_AUTOMOC ON)` (także `AUTORCC`,
  `AUTOUIC`) przed `add_executable`.
- Logikę oddzielaj od widoku (klasy `QObject` bez widżetów) — da się ją testować `QtTest` bez ekranu.
- Pliki dołączane do binarki (ikony, szablony, tłumaczenia) przez system zasobów `.qrc`
  (`:/ścieżka`), nie przez ścieżki względne do katalogu roboczego.
- Teksty dla użytkownika w `tr()`; liczby mnogie `tr("%n file(s)", nullptr, n)` — Qt zna 3 formy
  polskie.
- Kompilacja diagnostyczna: `CONFIG += debug sanitizer sanitize_address sanitize_undefined`;
  ostrzeżenia `CONFIG += warn_on`, w CI `QMAKE_CXXFLAGS += -Werror`.
- Budowa poza katalogiem źródeł (shadow build): `mkdir build && cd build && qmake6 ../projekt.pro`.

**Przepis 13 — brak `moc`: rozpoznanie i naprawa.**
Klasa `Licznik : public QObject` z `Q_OBJECT`, sygnałem `zmieniono(int)` i slotem `zwieksz()` w
`licznik.h`; `.pro` bez `HEADERS += licznik.h`. `make` kończy się:
```
undefined reference to `vtable for Licznik'
undefined reference to `Licznik::zmieniono(int)'
```
Ten objaw (brak `vtable` i brak ciała sygnału) = `moc` nie przetworzył nagłówka. Naprawa:
`HEADERS += licznik.h`, ponownie `qmake6` (konieczne — to qmake generuje reguły moc) i `make`.

**Przepis 14 — testy jednostkowe QtTest bez ekranu, z wynikiem dla CI.**
```cpp
#include <QtTest>
#include "licznik.h"
class TestLicznik : public QObject {
    Q_OBJECT
private slots:
    void zwieksza() { Licznik l; QSignalSpy spy(&l, &Licznik::zmieniono); l.zwieksz(); l.zwieksz();
        QCOMPARE(l.wartosc(), 2); QCOMPARE(spy.count(), 2); QCOMPARE(spy.last().at(0).toInt(), 2); }
    void celowoZly() { Licznik l; QCOMPARE(l.wartosc(), 1); }
};
QTEST_MAIN(TestLicznik)
#include "test_licznik.moc"
```
`.pro`: `QT += testlib`, `QT -= gui`, `CONFIG += c++17 console testcase`, `HEADERS += licznik.h`.
```bash
./test_licznik; echo $?                       # kod = liczba nieudanych testów (tu 1)
./test_licznik -o wynik.xml,junitxml          # raport JUnit dla CI
./test_licznik zwieksza                       # jeden test
```
Wynik: `PASS : TestLicznik::zwieksza()`, `FAIL! : TestLicznik::celowoZly() Compared values are not
the same / Actual (l.wartosc()): 0 / Expected (1): 1 / Loc: [test_licznik.cpp(8)]`,
`Totals: 3 passed, 1 failed`, kod **1**; `wynik.xml` z `tests="4" failures="1"`. `QSignalSpy`
sprawdza sygnały bez pętli zdarzeń GUI. Testy z widżetami: `QT_QPA_PLATFORM=offscreen ./test`.

**Przepis 15 — zasoby `.qrc` wkompilowane w binarkę.**
```xml
<RCC><qresource prefix="/"><file>powitanie.txt</file></qresource></RCC>
```
`.pro`: `RESOURCES += zasoby.qrc`; w kodzie `QFile f(":/powitanie.txt")`. Uruchomienie z katalogu
`/` (innego niż źródła): `Witaj z zasobu`, kod 0 — plik jest w binarce.

**Przepis 16 — tłumaczenie z polskimi formami mnogimi.**
```bash
/usr/lib/qt6/bin/lupdate main.cpp -ts app_pl.ts   # /usr/bin/lupdate to qtchooser: „Could not find qmake spec 'default'”
```
`app_pl.ts` dla `QCoreApplication::translate("main", "%n file(s)", nullptr, n)` zawiera **trzy**
`<numerusform>` (Qt zna reguły polskie). Po wpisaniu `%n plik` / `%n pliki` / `%n plików` i
`CONFIG += lrelease embed_translations`, `TRANSLATIONS += app_pl.ts` (qmake sam woła
`/usr/lib/qt6/bin/lrelease` i dołącza `.qm` jako zasób `:/i18n/app_pl.qm`) program wypisuje:
`1 plik`, `2 pliki`, `5 plików`, `22 pliki`. Kontrola kompletności: komunikat lrelease
`Generated 1 translation(s) (1 finished and 0 unfinished)` — `unfinished > 0` traktuj jako błąd.

**Przepis 17 — sanitizery w projekcie qmake.**
`.pro`: `CONFIG += c++17 console sanitizer sanitize_address sanitize_undefined debug`. Program
zapisujący `t[3]` w tablicy `new int[3]` kończy się
`ERROR: AddressSanitizer: heap-buffer-overflow … in main main.cpp:3` — miejsce błędu co do linii.
Przed wydaniem uruchom testy (przepis 14) w tej konfiguracji, a buduj wydanie bez sanitizerów
(`CONFIG += release`).

**Dystrybucja:** binarka linkuje Qt dynamicznie (`ldd aplikacja | grep Qt6`). Na innym systemie
potrzebne są te same lub nowsze biblioteki Qt 6 (pakiety `libqt6core6`, `libqt6widgets6`…) albo
paczka z bibliotekami (skill `pakowanie-wydan` — `.deb` z zależnościami; `pakowanie-aplikacji` —
Flatpak z runtime KDE/Qt). Sprawdzaj w czystym kontenerze, nie tylko tutaj.

## 6. Jakość, wydajność, pułapki

- **Wydajność:** `qmake6` sam w sobie jest natychmiastowy (0,01-0,03 s, tylko generuje Makefile).
  Kompilacja małego projektu jednoplikowego: 0,6-0,8 s (`make -j4`), z czego większość to link z
  bibliotekami Qt (`.so`, dynamiczne — nie statyczne, stąd szybki link). CMake+Ninja dla równoważnego
  projektu: konfiguracja 0,2 s + budowa 0,5 s — porównywalne czasy do `qmake6`/`make`, różnica
  praktycznie nieistotna dla małych projektów klienta.
- **Rozmiar binarki ≠ rozmiar aplikacji:** `widgets-app` (17 496 B) jest mniejsza od `console-app`
  (22 288 B), choć ciągnie więcej bibliotek (`libQt6Widgets`, `libQt6Gui`, `libGLX`, `libOpenGL`) —
  linkowanie dynamiczne zapisuje tylko odwołania. Realny rozmiar dystrybucji ocenisz przez
  `ldd aplikacja` i sumę bibliotek, które trzeba dostarczyć.
- **Pułapka — `undefined reference to vtable`:** prawie zawsze brak `moc` (przepis 13).
- **Pułapka — aplikacja GUI bez automatycznego zamknięcia zawiesza proces agenta:** każda binarka Qt
  z `app.exec()` czeka na zdarzenia (kliknięcia, zamknięcie okna) w nieskończoność — w kodzie
  testowym/automatyzacji ZAWSZE dodawaj mechanizm samozamknięcia (`QTimer::singleShot(N,
  &QApplication::quit)` jak w przepisach 5 i 12) i dodatkowo `timeout N xvfb-run -a ...` jako
  zabezpieczenie na wypadek, gdyby logika aplikacji się nie domknęła.
- **Pułapka — błąd „Unknown module" zamiast błędu kompilacji:** literówka w nazwie modułu Qt
  (`QT += widgts` zamiast `widgets`) daje jasny błąd NA ETAPIE `qmake6` (przepis 10) — jeśli zamiast
  tego widać dopiero błędy kompilacji typu „nie znaleziono nagłówka QWidget", sprawdź najpierw
  dokładną pisownię modułów w `QT +=`, zanim zaczniesz szukać problemu gdzie indziej.
- **Jakość — LGPL i dystrybucja:** dla klienta, który ma DYSTRYBUOWAĆ zbudowaną aplikację (nie tylko
  używać jej wewnętrznie), przypomnij o warunku LGPL-3 (patrz Licencja) — dynamiczne linkowanie
  (domyślne w tych przepisach) spełnia warunek, statyczne linkowanie Qt wymagałoby już licencji
  komercyjnej albo pełnego ujawnienia kodu na GPL.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`magick compare`** (rejestr serwera) — porównanie zrzutu ekranu z przepisu 12 z wzorcowym obrazem
  referencyjnym (regresja wizualna interfejsu przy zmianach kodu).
- **`ldd`** (narzędzie systemowe) — `ldd widgets-app` pokazuje pełną listę bibliotek dynamicznych,
  których binarka faktycznie szuka przy starcie — dobra pierwsza diagnostyka, gdy binarka nie
  uruchamia się na innej maszynie („error while loading shared libraries").
- **`gdb`**/`rust-gdb`-podobne (rejestr serwera ma `rust-gdb`, standardowy `gdb` jest narzędziem
  systemowym) — debugowanie binarki zbudowanej z `CONFIG += debug` (przepis 11) da pełne informacje o
  liniach kodu i zmiennych.
- **Weryfikacja wyniku:** (1) kod wyjścia `qmake6`/`make` — 0 oznacza sukces, niezerowy z komunikatem
  `Project ERROR:` to błąd configu (przepis 10), błąd z `g++`/`ld` to błąd kompilacji/linkowania;
  (2) dla aplikacji konsolowej — porównanie stdout z oczekiwanym wynikiem (przepis 3); (3) dla
  aplikacji GUI — kod wyjścia pod `xvfb-run` PLUS zrzut ekranu zweryfikowany `file`/`identify`
  (rejestr: ImageMagick) na poprawny format i rozmiar (przepis 12) — nigdy nie uznawaj zadania GUI za
  wykonane tylko po kodzie wyjścia 0, zawsze potwierdź też zawartość wizualną.

## 8. Licencja

Qt 6.10 (moduły `Core`, `Gui`, `Widgets` użyte w przepisach) — wydanie open source na licencji
**LGPL-3.0-or-later** dla większości modułów podstawowych (niektóre dodatkowe moduły Qt bywają
`GPL-2.0`/`GPL-3.0`-only, bez wariantu LGPL — SPRAWDŹ konkretny moduł przed obietnicą klientowi
swobodnej dystrybucji komercyjnej), alternatywnie licencja komercyjna Qt Company. W tym skillu
wszystkie przykłady linkują DYNAMICZNIE (`.so`) — warunek LGPL-3 dla swobodnego użycia w projekcie
zamkniętym jest spełniony automatycznie przez domyślne ustawienia `qmake6`/CMake na tym serwerze;
statyczne linkowanie Qt (`-static`) zmienia ten bilans i wymaga osobnej analizy licencyjnej.

## 9. Materiały uzupełniające

`references/pro-i-cmake-referencja.md` — 2 dodatkowe przetestowane przepisy (biblioteka statyczna
`TEMPLATE = lib`/`CONFIG += staticlib`, przekierowanie wyjścia `DESTDIR`), pełna tabela najważniejszych
zmiennych `.pro` (`QT`, `CONFIG`, `SOURCES`, `LIBS`, `DEFINES`, `RESOURCES`, `VERSION` i inne), typowe
problemy CMake+Qt6 (AUTOMOC, kolejność `find_package`/`target_link_libraries`, niestandardowa ścieżka
instalacji Qt) oraz rekomendacja kiedy wybrać `.pro`/`qmake6`, a kiedy CMake dla nowego projektu.

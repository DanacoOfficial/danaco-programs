---
name: qmake6
description: "qmake6 (QMake 3.1, Qt 6.10.2) generuje Makefile z pliku .pro projektu Qt w C++ (Core, Widgets, QtTest, zasoby, tłumaczenia) do budowy przez make; -project tworzy szkielet .pro, -query podaje ścieżki i wersję Qt. Sięgaj po ten skill przy zleceniach: zbuduj projekt Qt z pliku .pro, aplikacja C++ z oknem QtWidgets, testy QtTest, zasoby qrc, tłumaczenia lupdate i lrelease, napraw błędy undefined reference to vtable albo Unknown module in QT, zrób zrzut okna pod xvfb-run, sprawdź wersję i ścieżki Qt. Kompilacja nie wymaga ekranu, dopiero uruchomienie okna wymaga xvfb-run z timeout, a budowę prowadź poza katalogiem źródeł. Nowe projekty Qt 6 zwykle buduje cmake z find_package(Qt6), a aplikacje Qt w Pythonie to python-aplikacje."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0842
  program: qmake6
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.10.2"
---

# qmake6 — budowanie projektów Qt 6 z plików .pro

`qmake6` czyta opis projektu `.pro` (moduły Qt, standard C++, pliki, zasoby, tłumaczenia) i generuje `Makefile`, który buduje `make`.
Jest klasycznym systemem budowania Qt; nowe projekty Qt 6 zwykle prowadzi się w CMake (`references/cmake-i-rzemioslo-qt.md`), ale cudzy projekt
z plikiem `.pro` buduje się właśnie `qmake6`. Kompilacja nie potrzebuje ekranu, nawet dla aplikacji z oknem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `qmake6` → `/danaco-nexus/danaco-programs/bin/qmake6`, QMake 3.1, Qt 6.10.2 |
| biblioteki i nagłówki Qt | `/usr/lib/x86_64-linux-gnu`, `/usr/include/x86_64-linux-gnu/qt6` (`qmake6 -query`) |
| narzędzia Qt | `/usr/lib/qt6/bin` (`lupdate`, `lrelease`, `moc`, `rcc`); `lupdate` wołaj z tej ścieżki |
| kompilator i make | g++ 15.2.0, GNU Make 4.4.1; towarzyszą `cmake`, `ninja`, `xvfb-run` |
| PySide6 | w `python-aplikacje` to Qt 6.11 — nie mieszaj bibliotek obu wersji w jednym programie |
| locale | bez UTF-8 w `LANG` qmake6 wypisuje ostrzeżenie; ustaw `LANG=C.UTF-8` |

## Zasady pracy

1. **Buduj poza katalogiem źródeł:** `mkdir build && cd build && qmake6 ../projekt.pro`. `qmake6` zostawia `Makefile` i `.qmake.stash`
   w bieżącym katalogu. Skrypt `buduj-poza-zrodlami.sh` robi to z `nice` i `make -j4`.
2. **Moduły wymieniaj w `QT +=`.** Literówka daje natychmiast `Project ERROR: Unknown module(s) in QT: …` i kod 3 — jeszcze przed kompilacją.
3. **Nagłówek z `Q_OBJECT` musi być w `HEADERS`**, bo to qmake generuje regułę `moc`. Brak daje błędy `undefined reference to vtable`
   i do brakujących sygnałów; po poprawce uruchom `qmake6` ponownie.
4. **Okno uruchamiaj pod `timeout N xvfb-run -a ./aplikacja`** i dodaj samozamknięcie (`QTimer::singleShot` z `quit`), bo `exec()` czeka bez końca.
   Aplikacja konsolowa (`QCoreApplication`) działa bez ekranu.
5. **Zrzut okna z kodu:** `etykieta.grab().save("zrzut.png")` w czasomierzu — wiarygodny dowód, że okno się narysowało; sprawdź `file zrzut.png`.
6. **Wynik testów `QtTest` to kod wyjścia** (liczba nieudanych testów), a `-o plik.xml,junitxml` daje raport dla CI.
7. **Bez `-g` w release.** Do debuggera dodaj `CONFIG+=debug` (skrypt: trzeci argument `debug`).
8. **Wersja Qt jest systemowa.** Biblioteki linkowane są dynamicznie; na innym komputerze potrzebne są te same lub nowsze pakiety Qt 6 (`ldd binarka | grep Qt6`).

## Procedura

1. `qmake6 -query QT_VERSION QT_INSTALL_LIBS` — potwierdź instalację Qt.
2. Zbuduj: `bash $SKILL_DIR/scripts/buduj-poza-zrodlami.sh projekt.pro build [debug]`.
3. Uruchom: aplikację konsolową wprost, okno przez `timeout 20 xvfb-run -a`.
4. Błąd `Project ERROR` wskazuje plik `.pro`; błędy `undefined reference to vtable` oznaczają brak `moc` (zasada 3).
5. Testy: `./test_licznik; echo $?`; zrzut okna sprawdź poleceniem `file`.

## Przepisy

Pliki próbne w `assets/`: `konsola`, `licznik` (sygnały i sloty, `Q_OBJECT`), `test_licznik` (QtTest), `zasoby` (plik `.qrc`),
`okno` (QtWidgets ze zrzutem), `tlumaczenie` (formy liczby mnogiej), `matematyka` (biblioteka statyczna).

### Przepis 1: wersja i ścieżki Qt

```bash przepis
qmake6 --version > wersja.txt
qmake6 -query QT_VERSION QT_INSTALL_HEADERS > zapytanie.txt
sed -n '2p' wersja.txt
cat zapytanie.txt
# oczekiwane: Using Qt version 6.10.2
# oczekiwane: QT_VERSION:6.10.2
# oczekiwane: QT_INSTALL_HEADERS:/usr/include/x86_64-linux-gnu/qt6
```

### Przepis 2: aplikacja konsolowa zbudowana poza źródłami

```bash przepis
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/konsola.pro" build > wynik.txt
cut -d' ' -f1 wynik.txt
./build/konsola
# oczekiwane: zbudowano:
# oczekiwane: Elementow: 3 (jeden, dwa, trzy)
```

### Przepis 3: brak nagłówka w HEADERS psuje moc

```bash przepis
grep -v '^HEADERS' "$SKILL_DIR/assets/licznik.pro" > licznik_bez.pro
cp "$SKILL_DIR"/assets/licznik.h "$SKILL_DIR"/assets/glowny_licznik.cpp .
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" licznik_bez.pro zly > /dev/null 2> blad.txt || echo "kod=$?"
grep -m1 -o "undefined reference to .vtable for Licznik'" blad.txt
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/licznik.pro" dobry > /dev/null
./dobry/licznik
# oczekiwane: kod=1
# oczekiwane: undefined reference to `vtable for Licznik'
# oczekiwane: wartosc: 2
```

### Przepis 4: okno QtWidgets pod xvfb-run i zrzut

```bash przepis
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/okno.pro" build > /dev/null
cd build
timeout 20 xvfb-run -a ./okno
file zrzut.png | cut -d, -f1-2
# oczekiwane: zrzut.png: PNG image data, 320 x 80
```

### Przepis 5: szkielet .pro z istniejących źródeł

```bash przepis
mkdir projekt && cp "$SKILL_DIR/assets/konsola.cpp" projekt/ && cd projekt
qmake6 -project
grep -E '^(TEMPLATE|TARGET|SOURCES)' projekt.pro
# oczekiwane: TEMPLATE = app
# oczekiwane: TARGET = projekt
# oczekiwane: SOURCES += konsola.cpp
```

### Przepis 6: nieistniejący moduł Qt

```bash przepis
printf 'QT += core modul_ktory_nie_istnieje\nSOURCES += x.cpp\n' > blad.pro
LANG=C.UTF-8 qmake6 blad.pro > wynik.txt 2>&1 || echo "kod=$?"
grep -m1 'Project ERROR' wynik.txt
# oczekiwane: kod=3
# oczekiwane: Project ERROR: Unknown module(s) in QT: modul_ktory_nie_istnieje
```

### Przepis 7: tryb debug włącza -g

```bash przepis
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/konsola.pro" debug debug > /dev/null
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/konsola.pro" release release > /dev/null
echo "debug -g: $(grep -c ' -g ' debug/make.log)"
echo "release -g: $(grep -c ' -g ' release/make.log || true)"
# oczekiwane: debug -g: 1
# oczekiwane: release -g: 0
```

### Przepis 8: testy QtTest z raportem JUnit

```bash przepis
cp "$SKILL_DIR"/assets/licznik.h "$SKILL_DIR"/assets/test_licznik.cpp .
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/test_licznik.pro" build > /dev/null
./build/test_licznik > wynik.txt; echo "kod=$?"
grep -m1 -o 'Totals: 4 passed, 0 failed' wynik.txt
./build/test_licznik -o raport.xml,junitxml > /dev/null
grep -m1 -o 'failures="0"' raport.xml
# oczekiwane: kod=0
# oczekiwane: Totals: 4 passed, 0 failed
# oczekiwane: failures="0"
```

### Przepis 9: zasoby .qrc wkompilowane w binarkę

```bash przepis
cp "$SKILL_DIR"/assets/powitanie.txt "$SKILL_DIR"/assets/zasoby.qrc "$SKILL_DIR"/assets/zasoby.cpp .
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/zasoby.pro" build > /dev/null
cd / && "$OLDPWD/build/zasoby"
# oczekiwane: Witaj z zasobu wkompilowanego w binarke
```

### Przepis 10: tłumaczenie z polskimi formami liczby mnogiej

```bash przepis
cp "$SKILL_DIR/assets/tlumaczenie.cpp" "$SKILL_DIR/assets/tlumaczenie.pro" .
/usr/lib/qt6/bin/lupdate tlumaczenie.cpp -ts tlumaczenie_pl.ts > /dev/null 2>&1
grep -c '<numerusform></numerusform>' tlumaczenie_pl.ts
awk 'BEGIN { f[1]="%n plik"; f[2]="%n pliki"; f[3]="%n plików" } /<numerusform><\/numerusform>/ { k++; sub(/<numerusform><\/numerusform>/, "<numerusform>" f[k] "</numerusform>") } { sub(/ type="unfinished"/, ""); print }' tlumaczenie_pl.ts > t.ts && mv t.ts tlumaczenie_pl.ts
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" tlumaczenie.pro build > /dev/null
./build/tlumaczenie | tr '\n' ';'
# oczekiwane: 3
# oczekiwane: 1 plik;2 pliki;5 plików;22 pliki;
```

### Przepis 11: biblioteka statyczna w osobnym katalogu wyjściowym

```bash przepis
cp "$SKILL_DIR"/assets/matematyka.h "$SKILL_DIR"/assets/matematyka.cpp .
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" "$SKILL_DIR/assets/matematyka.pro" build > /dev/null
ls build/wyjscie
ar t build/wyjscie/libmatematyka.a
# oczekiwane: libmatematyka.a
# oczekiwane: matematyka.o
```

### Przepis 12: błędne użycie skryptu

```bash przepis
bash "$SKILL_DIR/scripts/buduj-poza-zrodlami.sh" nie-ma.pro > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: użycie: buduj-poza-zrodlami.sh PLIK.pro
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unknown module(s) in QT` | literówka lub brak modułu w instalacji | popraw `QT +=`; `qmake6 -query` sprawdza instalację |
| `undefined reference to vtable` | nagłówek z `Q_OBJECT` poza `HEADERS` | dodaj do `HEADERS`, uruchom `qmake6` ponownie |
| proces z oknem nie kończy się | `exec()` czeka na zdarzenia | `QTimer::singleShot(…, quit)` i `timeout N xvfb-run -a` |
| `cannot connect to X server` | brak wirtualnego ekranu | uruchom przez `xvfb-run -a` |
| ostrzeżenie o locale | brak UTF-8 w `LANG` | `LANG=C.UTF-8` |
| `Makefile` i `.qmake.stash` w źródłach | budowa w katalogu źródeł | `mkdir build && cd build && qmake6 ../x.pro` |
| `/usr/bin/lupdate` nie działa | opakowanie qtchooser | `/usr/lib/qt6/bin/lupdate` |
| binarka nie startuje na innym komputerze | brak bibliotek Qt | `ldd binarka`, doinstaluj pakiety Qt 6 |

Rozszerzenia: `references/cmake-i-rzemioslo-qt.md` (CMake, moc, zasoby, sanitizery, dystrybucja) i `references/zmienne-pro.md` (tabela zmiennych).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/cmake-i-rzemioslo-qt.md](references/cmake-i-rzemioslo-qt.md) | gdy projekt używa CMake, trzeba wiedzieć, jak działają moc i zasoby, albo włączyć sanitizery i przygotować dystrybucję |
| [references/zmienne-pro.md](references/zmienne-pro.md) | gdy piszesz lub czytasz plik `.pro` i potrzebujesz znaczenia zmiennych |
| [scripts/buduj-poza-zrodlami.sh](scripts/buduj-poza-zrodlami.sh) | gdy chcesz zbudować projekt `.pro` w osobnym katalogu jednym poleceniem |
| [assets/konsola.pro](assets/konsola.pro) | gdy potrzebujesz wzoru projektu konsolowego |
| [assets/konsola.cpp](assets/konsola.cpp) | gdy potrzebujesz źródła projektu konsolowego |
| [assets/licznik.pro](assets/licznik.pro) | gdy potrzebujesz wzoru projektu z `Q_OBJECT` |
| [assets/licznik.h](assets/licznik.h) | gdy potrzebujesz klasy z sygnałem i slotem |
| [assets/glowny_licznik.cpp](assets/glowny_licznik.cpp) | gdy potrzebujesz programu używającego klasy z sygnałem |
| [assets/test_licznik.pro](assets/test_licznik.pro) | gdy potrzebujesz wzoru projektu testów QtTest |
| [assets/test_licznik.cpp](assets/test_licznik.cpp) | gdy potrzebujesz testów z `QSignalSpy` |
| [assets/zasoby.pro](assets/zasoby.pro) | gdy potrzebujesz wzoru projektu z zasobami |
| [assets/zasoby.qrc](assets/zasoby.qrc) | gdy potrzebujesz opisu zasobów Qt |
| [assets/zasoby.cpp](assets/zasoby.cpp) | gdy potrzebujesz odczytu pliku z zasobów |
| [assets/powitanie.txt](assets/powitanie.txt) | gdy potrzebujesz pliku wkompilowanego jako zasób |
| [assets/okno.pro](assets/okno.pro) | gdy potrzebujesz wzoru projektu QtWidgets |
| [assets/okno.cpp](assets/okno.cpp) | gdy potrzebujesz okna ze zrzutem i samozamknięciem |
| [assets/tlumaczenie.pro](assets/tlumaczenie.pro) | gdy potrzebujesz wzoru projektu z tłumaczeniem |
| [assets/tlumaczenie.cpp](assets/tlumaczenie.cpp) | gdy potrzebujesz kodu z formami liczby mnogiej |
| [assets/matematyka.pro](assets/matematyka.pro) | gdy potrzebujesz wzoru biblioteki statycznej |
| [assets/matematyka.h](assets/matematyka.h) | gdy potrzebujesz nagłówka biblioteki |
| [assets/matematyka.cpp](assets/matematyka.cpp) | gdy potrzebujesz źródła biblioteki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qmake6` · danaco-id-0842 · plik `SKILL.md`

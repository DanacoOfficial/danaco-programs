---
name: pyside6-rcc
description: "Kompiluje plik zasobów Qt .qrc (ikony, obrazy, tłumaczenia .qm, pliki QML) do modułu Pythona dla PySide6 albo do binarnego pakietu .rcc (Qt Resource Compiler 6.11.2, środowisko python-aplikacje): -o, --binary, --list i --list-mapping, --project tworzący .qrc z katalogu, aliasy plików, kompresja --compress-algo zstd lub zlib, --threshold, --no-compress. Używaj zawsze, gdy trzeba wbudować zasoby w aplikację PySide6, żeby nie zginęły przy pakowaniu, przygotować plik .qrc, sprawdzić, pod jaką ścieżką :/… będzie zasób, albo gdy ikona z :/… jest pusta lub kompilacja kończy się „Cannot find file”, także gdy użytkownik nie wymienia rcc. Formularze .ui kompiluje pyside6-uic."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0834
  program: pyside6-rcc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.11.2"
---

# pyside6-rcc

Kompilator zasobów Qt. Plik `.qrc` wymienia pliki pod prefiksami; wynik to moduł Pythona z danymi,
który po imporcie rejestruje zasoby pod ścieżkami `:/prefiks/plik`, albo binarny `.rcc` ładowany
w czasie działania. Zasoby wbudowane w moduł nie giną przy pakowaniu PyInstallerem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pyside6-rcc` → `kod/python-aplikacje/srodowisko/bin/pyside6-rcc` |
| wersja | rcc 6.11.2 (PySide6 6.11.2) |
| uruchamianie aplikacji | `python-aplikacje`, bez ekranu z `QT_QPA_PLATFORM=offscreen` |
| kod wyjścia | 1 przy brakującym pliku z `.qrc` (`RCC: Error … Cannot find file`) |

## Kiedy pyside6-rcc, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ikony, obrazy, `.qm`, QML wbudowane w aplikację | `pyside6-rcc` |
| formularz `.ui` do kodu | `pyside6-uic` |
| tłumaczenia `.ts` → `.qm` | `pyside6-lupdate`, `pyside6-lrelease` w `kod/python-aplikacje/srodowisko/bin/` |
| duże pliki danych zmieniane bez przebudowy | zwykłe pliki obok programu (`QStandardPaths`) |
| spakowanie aplikacji | `pyinstaller`, `nuitka` |

## Zasady pracy

1. Ścieżki w `.qrc` są względne wobec katalogu pliku `.qrc` — przenosząc `.qrc`, przenieś zasoby.
2. Moduł zasobów importuj, zanim użyjesz ścieżek `:/…`: bez importu Qt nie znajdzie pliku i zwróci
   pustą ikonę bez błędu (`import zasoby_rc  # noqa: F401`).
3. Nazwa modułu musi odpowiadać temu, czego oczekuje kod z `pyside6-uic` (`zasoby_rc` albo
   `rc_zasoby` przy `--rc-prefix`).
4. `--binary` daje plik `.rcc` do `QResource.registerResource()` — wymienny bez przebudowy kodu
   (motywy, pakiety językowe).
5. Przed kompilacją sprawdzaj mapowanie (`--list-mapping`), zwłaszcza przy aliasach.

## Przepisy

### Moduł zasobów i odczyt ścieżki :/

```bash przepis
python-aplikacje -c "from PySide6.QtGui import QImage, QColor; i = QImage(16, 16, QImage.Format_RGB32); i.fill(QColor('red')); i.save('ikona.png')"
printf '<RCC><qresource prefix="/ikony"><file>ikona.png</file></qresource></RCC>\n' > zasoby.qrc
pyside6-rcc zasoby.qrc -o zasoby_rc.py
head -3 zasoby_rc.py | grep -o 'Resource Compiler for Qt version 6.11.2'
python-aplikacje -c "import zasoby_rc; from PySide6.QtCore import QFile; print('zasob', QFile.exists(':/ikony/ikona.png'))"
# oczekiwane: Resource Compiler for Qt version 6.11.2
# oczekiwane: zasob True
```

### Pakiet binarny .rcc

```bash przepis
printf 'tekst motywu\n' > motyw.txt
printf '<RCC><qresource prefix="/motyw"><file>motyw.txt</file></qresource></RCC>\n' > motyw.qrc
pyside6-rcc --binary motyw.qrc -o motyw.rcc
python-aplikacje -c "from PySide6.QtCore import QResource, QFile, QIODevice; print(QResource.registerResource('motyw.rcc')); f = QFile(':/motyw/motyw.txt'); f.open(QIODevice.ReadOnly); print(bytes(f.readAll()).decode().strip())"
# oczekiwane: True
# oczekiwane: tekst motywu
```

### Mapowanie, aliasy i .qrc z katalogu

```bash przepis
mkdir -p img && printf 'x' > img/logo-2026.png
printf '<RCC><qresource prefix="/i"><file alias="logo.png">img/logo-2026.png</file></qresource></RCC>\n' > al.qrc
pyside6-rcc --list-mapping al.qrc
pyside6-rcc --project | grep '<file>'
# oczekiwane: :/i/logo.png	img/logo-2026.png
# oczekiwane: <file>./img/logo-2026.png</file>
```

Alias oddziela ścieżkę w kodzie od nazwy pliku na dysku — nowe logo nie wymaga zmian w kodzie.
`--project` wypisuje `.qrc` ze wszystkimi plikami bieżącego katalogu (punkt startowy do edycji).

### Brakujący plik

```bash przepis
printf '<RCC><qresource prefix="/x"><file>brak.png</file></qresource></RCC>\n' > zly.qrc
pyside6-rcc zly.qrc -o zly_rc.py > wynik.txt 2>&1 || echo "kod=$?"
grep -o "Cannot find file 'brak.png'" wynik.txt
# oczekiwane: kod=1
# oczekiwane: Cannot find file 'brak.png'
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ikona `:/…` pusta, bez błędu | brak importu modułu zasobów albo zły prefiks | `import zasoby_rc`; sprawdź `--list-mapping` |
| `RCC: Error … Cannot find file` | ścieżka względem `.qrc` nie istnieje | popraw ścieżkę albo przenieś zasoby z `.qrc` |
| ogromny moduł `_rc.py` | duże pliki wbudowane w kod | `--binary` i `.rcc`, albo pliki zewnętrzne |
| `ModuleNotFoundError: zasoby_rc` w kodzie z uic | inna nazwa modułu | `-o zasoby_rc.py` albo `--rc-prefix` po obu stronach |
| zasoby giną po spakowaniu | luźne pliki obok skryptu | wbuduj je w `.qrc` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyside6-rcc` · danaco-id-0834 · plik `SKILL.md`

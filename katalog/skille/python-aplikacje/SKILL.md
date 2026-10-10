---
name: python-aplikacje
description: "Uruchamia Pythona 3.13.15 ze środowiskiem do aplikacji okienkowych: PySide6 6.11.2 (Qt 6: widżety, QML, QtWebEngine, QtCharts), PyInstaller 6.22.3 i narzędzia Qt (pyside6-lupdate, lrelease, qmllint, deploy). Na serwerze bez ekranu działa z QT_QPA_PLATFORM=offscreen: testy interfejsu QTest, zrzuty okien do PNG, polskie formaty QLocale, tłumaczenia .ts/.qm. Używaj zawsze, gdy pada „aplikacja desktopowa w Pythonie”, „okno Qt”, „PySide6”, „przetestuj interfejs Qt bez ekranu”, „zrzut okna aplikacji”, „tłumaczenie aplikacji Qt”, „QML”, także gdy użytkownik nie wymienia python-aplikacje."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0837
  program: python-aplikacje
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-aplikacje

Interpreter Pythona dedykowanego środowiska aplikacji okienkowych. Pisz w nim i testuj aplikacje
PySide6 (Qt 6), a gotowe pakuj PyInstallerem z tego samego środowiska. Serwer nie ma fizycznego
ekranu, ale wtyczka Qt `offscreen` pozwala uruchamiać logikę, testy interfejsu i zrzuty okien.

## 1. Kiedy python-aplikacje, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| aplikacja okienkowa Qt w Pythonie, test interfejsu, zrzut okna | `python-aplikacje` |
| formularz `.ui` z Qt Designer na klasę Pythona | `pyside6-uic` |
| zasoby `.qrc` (ikony, `.qm`) na moduł Pythona | `pyside6-rcc` |
| spakowanie gotowej aplikacji dla klienta | `pyinstaller` (katalog `--onedir`), `nuitka` |
| skrypt bez interfejsu, YAML, SQLite | `python3` (środowisko narzedzia) |
| numpy, pandas, analiza danych | `python-dane` |
| aplikacja Qt w C++ | `qmake6`, `cmake` |
| okno z interfejsem webowym | `tauri`, `electron` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-aplikacje` → `kod/python-aplikacje/srodowisko/bin/python` |
| interpreter | Python 3.13.15 (python-build-standalone, Clang) |
| pakiety | PySide6 6.11.2 (z Addons: QtWebEngine, QtCharts, QtQml), shiboken6, PyInstaller 6.22.3, pyinstaller-hooks-contrib 2026.7, setuptools; bez numpy, pandas, requests i bez `pip` |
| narzędzia Qt | `kod/python-aplikacje/srodowisko/bin/pyside6-{lupdate,lrelease,linguist,qmllint,qmlformat,qml,project,deploy,genpyi,designer}` — pełną ścieżką; w `PATH` tylko `pyside6-uic`, `pyside6-rcc`, `pyinstaller` |
| ekran | `DISPLAY=:99` ustawione w sesjach serwera; w zadaniach i testach używaj `QT_QPA_PLATFORM=offscreen` |

Środowisko jest wspólne i tylko do odczytu — nie instalujesz w nim pakietów (nie ma nawet `pip`).
Aplikacja z dodatkowymi zależnościami dostaje własny venv: `uv venv -p 3.13 .venv` i
`uv pip install --python .venv/bin/python pyside6 <pakiety>`.

## 3. Zasady pracy

1. Ustaw `QT_QPA_PLATFORM=offscreen` przed utworzeniem `QApplication` (zmienna środowiskowa albo
   `os.environ.setdefault` przed importem PySide6). Bez ekranu i bez tej zmiennej proces kończy się
   `could not connect to display` i sygnałem przerwania (kod 134, zrzut pamięci).
2. Interfejs projektuj w `.ui` albo QML, logikę trzymaj w zwykłych funkcjach testowalnych bez Qt;
   interfejs sprawdzaj `QTest` (przepis 3) — `pytest-qt` nie jest zainstalowany.
3. Widżety zmieniaj tylko w wątku interfejsu; praca w tle (`QThreadPool`, `QRunnable`) oddaje wynik
   sygnałem.
4. Liczby, kwoty i daty po polsku formatuj `QLocale(QLocale.Polish, QLocale.Poland)`, nie ręcznie;
   wejście z przecinkiem czytaj `toDouble`, bo `float("100,50")` rzuca `ValueError`.
5. `QSettings` i pamięć QML piszą do `~/.config` i `XDG_CACHE_HOME`; w testach ustaw
   `XDG_CONFIG_HOME` na katalog tymczasowy, żeby nie mieszać ustawień konta.
6. Wyjątek w slocie PySide6 przekazuje do `sys.excepthook` i aplikacja działa dalej — w testach
   ustaw własny hak zbierający wyjątki i sprawdź na końcu, że lista jest pusta.

## 4. Przepisy

### Przepis 1: zawartość środowiska

```bash przepis
python-aplikacje -c 'import sys, PySide6, PyInstaller; print(sys.version.split()[0], PySide6.__version__, PyInstaller.__version__)'
python-aplikacje -c 'import PySide6.QtWebEngineCore, PySide6.QtCharts, PySide6.QtQml; print("moduły Qt dostępne")'
python-aplikacje -c 'import numpy' 2>&1 | tail -1 || true
# oczekiwane: 3.13.15 6.11.2 6.22.3
# oczekiwane: moduły Qt dostępne
# oczekiwane: No module named 'numpy'
```

### Przepis 2: zrzut okna do PNG bez ekranu

```bash przepis
QT_QPA_PLATFORM=offscreen python-aplikacje -c '
from PySide6.QtWidgets import QApplication, QLabel
app = QApplication([])
etykieta = QLabel("Zażółć gęślą jaźń"); etykieta.resize(220, 40)
print("zapisano:", etykieta.grab().save("zrzut.png"))'
file zrzut.png
# oczekiwane: zapisano: True
# oczekiwane: PNG image data, 220 x 40
```

`grab()` renderuje widżet bez pokazywania go; tak powstają zrzuty do dokumentacji i porównań
wizualnych. Komunikat `This plugin does not support propagateSizeHints()` jest nieszkodliwy.

### Przepis 3: test interfejsu QTest — wpisywanie i kliknięcie

```bash przepis
cat > test_okno.py <<'EOF'
import os; os.environ["QT_QPA_PLATFORM"] = "offscreen"
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QLineEdit, QPushButton
app = QApplication([])
netto, licz, wynik = QLineEdit(), QPushButton("Oblicz"), QLabel()
licz.clicked.connect(lambda: wynik.setText(f"Brutto: {float(netto.text().replace(',', '.')) * 1.23:.2f} zł"))
QTest.keyClicks(netto, "100,50")
QTest.mouseClick(licz, Qt.LeftButton)
print(wynik.text())
EOF
python-aplikacje test_okno.py
# oczekiwane: Brutto: 123.61 zł
```

W pytest: jedna `QApplication` na sesję (`QApplication.instance() or QApplication([])`) w
`conftest.py`, zmienna `QT_QPA_PLATFORM` ustawiona przed importem PySide6.

### Przepis 4: polskie liczby, kwoty i daty

```bash przepis
python-aplikacje -c '
from PySide6.QtCore import QDate, QLocale
pl = QLocale(QLocale.Polish, QLocale.Poland)
print(repr(pl.toString(1234567.891, "f", 2)), pl.toCurrencyString(1234.5))
print(pl.toDouble("100,50"), pl.toString(QDate(2026, 10, 1), QLocale.LongFormat))'
# oczekiwane: '1\xa0234\xa0567,89'
# oczekiwane: (100.5, True) czwartek, 1 października 2026
```

Separator tysięcy i odstęp przed „zł” to spacje niełamliwe (`\xa0`) — pamiętaj o tym, porównując
teksty w testach.

### Przepis 5: tłumaczenie aplikacji — lupdate, lrelease, QTranslator

```bash przepis
B=/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin
printf 'from PySide6.QtCore import QCoreApplication\nprint(QCoreApplication.translate("Okno", "Save"))\n' > tekst.py
"$B/pyside6-lupdate" tekst.py -ts app_pl.ts
sed -i 's#<translation type="unfinished"></translation>#<translation>Zapisz</translation>#' app_pl.ts
"$B/pyside6-lrelease" app_pl.ts -qm app_pl.qm
python-aplikacje -c '
from PySide6.QtCore import QCoreApplication, QTranslator
app = QCoreApplication([]); t = QTranslator(); t.load("app_pl.qm"); app.installTranslator(t)
print("wynik:", QCoreApplication.translate("Okno", "Save"))'
# oczekiwane: Found 1 source text(s)
# oczekiwane: wynik: Zapisz
```

W klasach `QObject` teksty oznaczaj `self.tr("…")` (kontekst = nazwa klasy). Tłumacza instaluj przed
utworzeniem okien, a pliki `.qm` dołącz do zasobów `.qrc` (`pyside6-rcc`).

### Przepis 6: QML — kontrola i zrzut bez ekranu

```bash przepis
printf 'import QtQuick\nRectangle { width: 200; height: 80; color: "white"\n  Text { anchors.centerIn: parent; text: "Zażółć" } }\n' > widok.qml
/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin/pyside6-qmllint widok.qml && echo "qmllint czysto"
QT_QPA_PLATFORM=offscreen python-aplikacje -c '
from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView
app = QGuiApplication([]); v = QQuickView(); v.setSource(QUrl.fromLocalFile("widok.qml")); v.show()
print(v.status())
QTimer.singleShot(300, lambda: (print("zrzut:", v.grabWindow().save("qml.png")), app.quit()))
app.exec()'
# oczekiwane: qmllint czysto
# oczekiwane: Status.Ready
# oczekiwane: zrzut: True
```

QML wybieraj do animowanych, dotykowych interfejsów; widżety (`QtWidgets`) do klasycznych formularzy.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `qt.qpa.xcb: could not connect to display`, kod 134 | brak ekranu, brak `QT_QPA_PLATFORM` | `QT_QPA_PLATFORM=offscreen` albo `xvfb-run -a` |
| `ModuleNotFoundError: numpy` | środowisko ma tylko Qt i PyInstaller | własny venv aplikacji (`uv venv`) |
| `No module named pip` | środowisko wspólne bez `pip` | nie instaluj tu nic; venv projektu |
| ikona `:/…` pusta, bez błędu | brak `import zasoby_rc` albo zły prefiks w `.qrc` | import modułu zasobów przed użyciem ścieżek |
| okno zamarza | ciężka praca w wątku interfejsu | `QThreadPool` i sygnały |
| `QObject: Cannot create children for a parent that is in a different thread` | widżet zmieniany z wątku roboczego | wynik sygnałem do wątku GUI |
| `ValueError` przy „100,50” | `float()` wymaga kropki | `QLocale(...).toDouble()` |
| QtWebEngine nie startuje jako root | piaskownica Chromium | `QTWEBENGINE_CHROMIUM_FLAGS=--no-sandbox` |
| teksty się nie tłumaczą | tłumacz zainstalowany po utworzeniu okien albo zły kontekst | `installTranslator` na starcie; kontekst = nazwa klasy |

## 6. Pakowanie

Gotową aplikację pakuj `pyinstaller --onedir` (ok. 195 MB z całym Qt, wymóg glibc 2.34) — w trybie
katalogu biblioteki Qt zostają osobnymi plikami. Pakiet buduje się tylko dla systemu, na
którym powstaje: wersja Windows wymaga budowy na Windows.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-aplikacje` · danaco-id-0837 · plik `SKILL.md`

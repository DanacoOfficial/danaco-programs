---
name: pyside6
description: "PySide6 6.11.2 (Qt for Python, Python 3.13, środowisko python-aplikacje) na serwerze Danaco — aplikacje okienkowe w Pythonie budowane i testowane bez ekranu: pyside6-uic (formularz .ui z Qt Designer → klasa Pythona), pyside6-rcc (zasoby .qrc → moduł Pythona albo binarny .rcc), uruchamianie z QT_QPA_PLATFORM=offscreen, testy interfejsu QTest (wpisywanie, klikanie), zrzuty okien grab(), tłumaczenia pyside6-lupdate/lrelease, QML i qmllint, pakowanie PyInstaller/Nuitka. Użyj, gdy pada „aplikacja desktopowa w Pythonie”, „okno Qt”, „skompiluj plik .ui”, „zasoby .qrc”, „przetestuj interfejs Qt bez ekranu”, „tłumaczenie aplikacji Qt”, „QML”. Aplikacje webowe w oknie — tauri/electron; mobilne — flutter; skrypty bez interfejsu — zwykły Python."
license: "Qt for Python (PySide6) — LGPL-3.0 (biblioteki) i GPL dla części narzędzi; kod wygenerowany przez uic i rcc nie zmienia licencji aplikacji. Przy dystrybucji aplikacji z LGPL: dynamiczne łączenie i możliwość podmiany bibliotek Qt."
---

# PySide6 — aplikacje Qt w Pythonie: kompilacja interfejsu, zasoby, testy bez ekranu

## 1. Do czego służy, kiedy sięgać, a kiedy nie

PySide6 to oficjalne wiązania Pythona do Qt 6 — biblioteki interfejsów okienkowych (Windows, macOS,
Linux) z widżetami, QML, grafiką, multimediami i siecią. Na serwerze: **PySide6 6.11.2** (Qt 6.11.2)
w środowisku **python-aplikacje** (Python 3.13.15), razem z PyInstaller 6.22 i Nuitka (pakowanie).
Polecenia `pyside6-uic` i `pyside6-rcc` są w PATH; pozostałe narzędzia Qt są w
`/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin/` (pyside6-lupdate, -lrelease, -qmllint,
-qmlformat, -project, -deploy, -designer…).

Serwer nie ma ekranu, ale aplikacje Qt uruchamiają się z wtyczką **offscreen**: logika, testy
interfejsu i zrzuty okien działają bez Xvfb (sprawdzone 01.10.2026 — przepis 4).

Kiedy sięgać:
- narzędzie desktopowe dla klienta (formularze, kalkulatory, przeglądarki danych, panele) w Pythonie;
- przeniesienie skryptu Pythona na aplikację z oknem;
- utrzymanie istniejącej aplikacji PySide/PyQt (kompilacja .ui/.qrc, tłumaczenia, testy);
- automatyczne testy i zrzuty ekranów interfejsu w CI.

Kiedy NIE — i czym:

| Potrzeba | Narzędzie | Dlaczego |
|---|---|---|
| Aplikacja desktopowa z interfejsem webowym (HTML/CSS) | `tauri`, `electron`, `wails` (skill `aplikacje-desktop-wails-dioxus-avalonia`) | zespół webowy, wygląd stron |
| Aplikacja mobilna | `flutter` | Qt na Androida jest możliwe, ale cięższe |
| Narzędzie bez okna (CLI) | zwykły Python, `typer` | prościej |
| Panel w przeglądarce dla danych | `streamlit`, `gradio`, `marimo` | szybciej, bez instalacji u klienta |
| Kod C# / .NET na Windows | `dotnet`, Avalonia | ekosystem klienta |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| `pyside6-uic`, `pyside6-rcc` (w PATH) | `/danaco-nexus/danaco-programs/bin/` → `…/python-aplikacje/srodowisko/bin/` |
| Python ze środowiskiem | `python-aplikacje` (nakładka) albo `/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin/python` |
| Pozostałe narzędzia Qt | `…/python-aplikacje/srodowisko/bin/pyside6-{lupdate,lrelease,linguist,qmllint,qmlformat,qml,project,deploy,designer,metaobjectdump,genpyi,svgtoqml,balsam,qsb}` |
| Pakowanie | `pyinstaller` (6.22.3), `nuitka` — skille `pyinstaller`, `nuitka` |
| `pytest-qt` | brak w środowisku — testy przez `PySide6.QtTest` (przepis 5) |

## 3. Pliki tymczasowe i cache

- Wygenerowane `ui_*.py`, `*_rc.py`, `.rcc`, `.qm` trzymaj w projekcie (albo generuj w budowaniu i dodaj
  do `.gitignore` — jedna konwencja na projekt).
- Qt zapisuje ustawienia aplikacji (`QSettings`) w `~/.config/<Organizacja>/<Aplikacja>.conf` — na
  serwerze w testach ustaw `QSettings.setPath` albo `XDG_CONFIG_HOME` na katalog tymczasowy.
- Pamięć podręczna QML (`qmlcache`) trafia do `XDG_CACHE_HOME` (katalog konta w `/danaco-nexus/danaco-cache`).

## 4. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Formularz z Qt Designer → klasa Pythona (`pyside6-uic`)

```bash
pyside6-uic okno.ui -o ui_okno.py
```

Plik `.ui` to XML opisujący widżety i układ (tworzy go Qt Designer — `pyside6-designer`, program
okienkowy dla człowieka — albo ręcznie). Przykład sprawdzony na serwerze:

```xml
<ui version="4.0"><class>OknoGlowne</class>
 <widget class="QWidget" name="OknoGlowne"><property name="windowTitle"><string>Faktury</string></property>
  <layout class="QVBoxLayout" name="uklad">
   <item><widget class="QLabel" name="etykieta"><property name="text"><string>Kwota netto:</string></property></widget></item>
   <item><widget class="QLineEdit" name="netto"/></item>
   <item><widget class="QPushButton" name="licz"><property name="text"><string>Oblicz brutto</string></property></widget></item>
  </layout></widget></ui>
```

Wynik: `ui_okno.py` z klasą `Ui_OknoGlowne` i metodą `setupUi(okno)`. Zasada: **nie edytuj
wygenerowanego pliku** — zmiany w `.ui`, logikę w osobnej klasie (przepis 3). Alternatywa bez generowania:
`QUiLoader().load('okno.ui')` w czasie działania (wolniejsze, brak podpowiedzi typów w edytorze).

### Przepis 2. Zasoby (ikony, obrazy, tłumaczenia) — `pyside6-rcc`

```xml
<!-- zasoby.qrc -->
<RCC><qresource prefix="/ikony"><file>ikona.png</file></qresource></RCC>
```

```bash
pyside6-rcc zasoby.qrc -o zasoby_rc.py          # moduł Pythona (sprawdzone: 1,7 KB z ikoną 64×64)
pyside6-rcc --binary zasoby.qrc -o zasoby.rcc   # binarny pakiet (450 B) — ładowany QResource.registerResource()
```

W kodzie: `import zasoby_rc` (rejestruje zasoby), potem ścieżki `:/ikony/ikona.png`. Zasoby wbudowane
w aplikację nie giną przy pakowaniu (PyInstaller) — w przeciwieństwie do luźnych plików obok skryptu.
Opcje: `--compress-algo zstd|zlib`, `-threshold` (kompresuj tylko, gdy opłacalne).

### Przepis 3. Aplikacja: logika obok wygenerowanego interfejsu

```python
import sys
from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtGui import QIcon
import zasoby_rc  # noqa: F401
from ui_okno import Ui_OknoGlowne

class Okno(QWidget):
    def __init__(self):
        super().__init__()
        self.ui = Ui_OknoGlowne(); self.ui.setupUi(self)
        self.setWindowIcon(QIcon(':/ikony/ikona.png'))
        self.ui.licz.clicked.connect(self.oblicz)          # sygnał → slot
    def oblicz(self):
        n = float(self.ui.netto.text().replace(',', '.') or 0)    # polski przecinek dziesiętny
        self.ui.etykieta.setText(f'Brutto: {n * 1.23:.2f} zł')

if __name__ == '__main__':
    app = QApplication(sys.argv); o = Okno(); o.show(); sys.exit(app.exec())
```

Uruchomienie: `python-aplikacje app.py` (na komputerze z ekranem pokaże okno).

### Przepis 4. Uruchomienie na serwerze bez ekranu i zrzut okna

```bash
QT_QPA_PLATFORM=offscreen python-aplikacje app.py
```

Zrzut w kodzie: `okno.grab().save('zrzut.png')`. Sprawdzone: okno 360×160 zapisane do PNG z polskimi
znakami („Brutto: 123.61 zł”); komunikat `This plugin does not support propagateSizeHints()` jest
nieszkodliwy. Tak tworzysz zrzuty do dokumentacji i porównań wizualnych bez Xvfb. Gdy potrzebny jest
prawdziwy serwer X (np. test ze schowkiem albo przeciąganiem) — `xvfb-run -a python-aplikacje app.py`.

### Przepis 5. Testy interfejsu — QTest (bez pytest-qt)

```python
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
QTest.keyClicks(o.ui.netto, '100,50')                  # wpisywanie jak użytkownik
QTest.mouseClick(o.ui.licz, Qt.LeftButton)             # kliknięcie
assert o.ui.etykieta.text() == 'Brutto: 123.61 zł'      # sprawdzone
```

W pytest: fikstura tworząca jedną `QApplication` na sesję (`QApplication.instance() or QApplication([])`)
i środowisko `QT_QPA_PLATFORM=offscreen` (np. w `conftest.py`: `os.environ.setdefault(...)` przed
importem PySide6). `pytest-qt` (fikstura `qtbot`, `waitSignal`) nie jest zainstalowany — dodaj w projekcie,
jeśli testy intensywnie czekają na sygnały asynchroniczne. Logikę obliczeń wydziel do zwykłych funkcji
i testuj bez Qt (szybciej, prościej).

### Przepis 6. Tłumaczenia (pyside6-lupdate / lrelease)

```bash
B=/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin
$B/pyside6-lupdate tekst.py okno.ui -ts app_en.ts      # wyciąga teksty: sprawdzone „Found 4 source text(s)”
# … uzupełnij <translation> w app_en.ts (Qt Linguist albo ręcznie/skryptem) …
$B/pyside6-lrelease app_en.ts -qm app_en.qm            # „Generated 4 translation(s) (4 finished …)”, 358 B
```

W kodzie teksty przez `self.tr("…")` (w klasach QObject) lub `QCoreApplication.translate("Kontekst", "…")`;
ładowanie: `t = QTranslator(); t.load('app_en.qm'); app.installTranslator(t)`. Pliki `.qm` dołącz do
zasobów `.qrc`. Język źródłowy aplikacji dla polskiego klienta: polski w kodzie, tłumaczenia na inne.

### Przepis 7. QML (Qt Quick) — sprawdzanie i zrzut bez ekranu

```bash
B=/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin
$B/pyside6-qmllint widok.qml && echo ok          # analiza statyczna QML (sprawdzone)
$B/pyside6-qmlformat -i widok.qml                # formatowanie
```

```python
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView
from PySide6.QtCore import QUrl, QTimer
app = QGuiApplication([]); v = QQuickView(); v.setSource(QUrl.fromLocalFile('widok.qml')); v.show()
QTimer.singleShot(500, lambda: (v.grabWindow().save('qml.png'), app.quit()))
app.exec()
```

Sprawdzone z `QT_QPA_PLATFORM=offscreen`: `Status.Ready`, zrzut 200×80 z tekstem „Zażółć”. QML (deklaratywny
interfejs, animacje, dotyk) wybieraj dla nowoczesnych, animowanych interfejsów; widżety (QtWidgets, przepisy
1–5) — dla klasycznych formularzy i narzędzi biurowych.

### Przepis 8. Pakowanie do uruchomienia u klienta (PyInstaller)

```bash
pyinstaller --noconfirm --onedir --windowed --name Faktury --distpath dist --workpath build --specpath build app.py
```

Sprawdzone: budowa 4,2 s, katalog `dist/Faktury` (plik `Faktury` + `_internal/`) 196 MB — cały Qt;
uruchomienie z `QT_QPA_PLATFORM=offscreen` kod 0. Zmniejszanie: wykluczanie nieużywanych modułów Qt
(`--exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.Qt3DCore …`), `--onefile` (jeden plik,
wolniejszy start, ten sam rozmiar po spakowaniu). **Pakiet działa tylko na systemie, na którym go zbudowano**:
wersja dla Windows wymaga budowy na Windows (maszyna testowa właściciela — skill `maszyna-windows`, albo
CI z Windows), dla macOS — na macOS. Nuitka (kompilacja do C, mniejszy i szybszy plik) — skill `nuitka`.
Szczegóły pakowania: skill `pyinstaller`.

### Przepis 9. Długie operacje bez zamrażania okna

```python
from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot
class Sygnaly(QObject):
    gotowe = Signal(str)
class Zadanie(QRunnable):
    def __init__(self, plik):
        super().__init__(); self.plik = plik; self.s = Sygnaly()
    @Slot()
    def run(self):
        wynik = przetworz(self.plik)               # ciężka praca poza wątkiem interfejsu
        self.s.gotowe.emit(wynik)                  # wynik wraca sygnałem do wątku GUI
z = Zadanie('faktury.csv'); z.s.gotowe.connect(okno.pokaz_wynik); QThreadPool.globalInstance().start(z)
```

Zasada Qt: widżety zmieniasz **tylko** w wątku interfejsu; praca w tle komunikuje się sygnałami. Operacje
sieciowe — `QNetworkAccessManager` (asynchroniczne bez wątków) albo `httpx` w wątku.

### Przepis 10. Wygląd: arkusze stylów QSS, tryb ciemny, skalowanie HiDPI

```python
app.setStyle('Fusion')                                       # spójny wygląd na wszystkich systemach
app.setStyleSheet("""
  QPushButton { background: #4b3bff; color: white; border-radius: 6px; padding: 6px 14px; }
  QPushButton:hover { background: #3a2ce0; }
  QLineEdit { padding: 4px; border: 1px solid #c8c4e8; border-radius: 4px; }
""")
```

Tryb ciemny zgodny z systemem: Qt 6.5+ wykrywa schemat (`app.styleHints().colorScheme()`), styl Fusion
dobiera paletę. Kolory marki trzymaj w jednym miejscu (słownik → generowany QSS, albo tokeny z
`terrazzo`/`style-dictionary` wyeksportowane do JSON). Ekrany HiDPI: Qt 6 skaluje automatycznie — ikony
dostarczaj w SVG albo w rozdzielczości @2x.

### Przepis 11. Ustawienia aplikacji i ścieżki danych

```python
from PySide6.QtCore import QSettings, QStandardPaths
ust = QSettings('Danaco', 'Faktury')          # Linux: ~/.config/Danaco/Faktury.conf; Windows: rejestr
ust.setValue('stawka_vat', 0.23); vat = float(ust.value('stawka_vat', 0.23))
dane = QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)   # właściwy katalog danych użytkownika
```

Nie zapisuj danych obok pliku programu (w Windows „Program Files” jest tylko do odczytu). W testach na
serwerze ustaw `XDG_CONFIG_HOME` na katalog tymczasowy, żeby testy nie mieszały się z ustawieniami konta.

### Przepis 12. Struktura projektu (pyside6-project)

```text
faktury/
  pyproject.toml          # zależności (PySide6), punkt wejścia
  faktury/__main__.py     # QApplication + okno
  faktury/okno.py         # logika (klasa Okno)
  faktury/ui/okno.ui      # Qt Designer
  faktury/ui/ui_okno.py   # wygenerowane (uic) — nie edytować
  faktury/zasoby.qrc      # ikony, .qm
  tests/test_logika.py    # testy bez Qt; tests/test_okno.py — QTest offscreen
```

`pyside6-project build` (plik projektu `.pyproject`) kompiluje wszystkie `.ui`/`.qrc` naraz; prostsze w
utrzymaniu jest jedno polecenie w Makefile/skrypcie: `for f in faktury/ui/*.ui; do pyside6-uic "$f" -o
"${f%.ui}.py"; done` i `pyside6-rcc faktury/zasoby.qrc -o faktury/zasoby_rc.py`.

### Przepis 13. Polskie liczby, kwoty i daty przez QLocale (sprawdzone)

```python
from PySide6.QtCore import QLocale, QDate
l = QLocale(QLocale.Polish, QLocale.Poland)
l.toString(1234567.891, 'f', 2)         # '1 234 567,89'  (spacja niełamliwa jako separator tysięcy)
l.toCurrencyString(1234.5)               # '1234,50 zł'    (bez separatora tysięcy przy 4 cyfrach — norma PL)
l.toDouble("100,50")                     # (100.5, True)   — zamiast float(), który wymaga kropki
l.toString(QDate(2026,10,1), QLocale.LongFormat)   # 'czwartek, 1 października 2026'
```

Wynik sprawdzony na serwerze (`python-aplikacje lok.py`). Do pól liczbowych używaj `QDoubleSpinBox`
z `setLocale(l)` albo `QDoubleValidator` z polską lokalizacją — użytkownik wpisze przecinek, a program
dostanie liczbę. Porównując teksty w testach pamiętaj o spacji niełamliwej (`\u00a0` / `\u202f`).

### Przepis 14. Wyjątki w slotach nie mogą zginąć po cichu (sprawdzone)

Wyjątek rzucony w slocie (np. obsłudze kliknięcia) PySide6 przekazuje do `sys.excepthook`; domyślnie
wypisuje ślad i aplikacja działa dalej, więc błąd łatwo przeoczyć. Ustaw własny hak, który zapisze ślad do
dziennika i pokaże komunikat:

```python
import sys, logging, traceback
def hak(typ, wart, tb):
    logging.error("Nieobsłużony wyjątek:\n%s", "".join(traceback.format_exception(typ, wart, tb)))
    # w aplikacji: QMessageBox.critical(None, "Błąd", str(wart))
sys.excepthook = hak
```

Próba na serwerze: przycisk z `lambda: 1/0` kliknięty przez `QTimer.singleShot(0, b.click)` — hak
wypisał `ZeroDivisionError division by zero`, a `app.exec()` zakończyło się normalnie („aplikacja żyje
dalej”). W testach QTest ustaw hak, który zbiera wyjątki do listy, i sprawdzaj na końcu, że jest pusta.

### Przepis 15. Narzędzia projektu: pyside6-project, pyside6-deploy, pyside6-genpyi

W `/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin/` są także (wywołuj pełną ścieżką):

- `pyside6-project` — plik projektu `pyproject.toml` z sekcją `[tool.pyside6-project] files = [...]`;
  `pyside6-project build` uruchamia uic/rcc dla wszystkich plików naraz, `lupdate` odświeża tłumaczenia.
- `pyside6-deploy` — pakowanie przez Nuitkę według `pysidedeploy.spec` (tworzy go przy pierwszym
  uruchomieniu); wynik mniejszy niż z PyInstallera, budowa dłuższa (kompilacja C). Na serwerze buduje
  wyłącznie pakiet linuksowy.
- `pyside6-genpyi` — pliki `.pyi` dla modułów Qt (podpowiedzi typów dla basedpyright w projekcie).
- `pyside6-metaobjectdump` — opis klas QML zarejestrowanych w Pythonie (dla qmllint i Qt Creatora).

### Przepis 16. Dostępność i obsługa klawiaturą

- Każdy element sterujący ma tekst albo `setAccessibleName("Kwota netto")`; ikonowe przyciski — także
  `setToolTip`.
- Etykiety z `&`: `QLabel("&Kwota")` + `label.setBuddy(pole)` — Alt+K przenosi kursor do pola.
- Kolejność Tab: `QWidget.setTabOrder(a, b)`; w Designerze tryb „Edit Tab Order”.
- Skróty: `QShortcut(QKeySequence.Save, okno, activated=zapisz)` — standardowe sekwencje dopasowują się
  do systemu (Ctrl+S, Cmd+S).
- Kontrast i rozmiar czcionki: nie ustalaj sztywnych pikseli w QSS; korzystaj z palety systemu albo
  sprawdź kolory marki kontrastomierzem (skill `dostepnosc` / `pa11y` dotyczy WWW, zasada WCAG ta sama).
- Test: `QTest.keyClick(okno, Qt.Key_K, Qt.AltModifier)` i sprawdzenie `app.focusWidget()`.

## 5. Integracja z innymi programami serwera

- `pyinstaller`, `nuitka` — pakowanie aplikacji (skille o tych nazwach); `briefcase` — instalatory
  wieloplatformowe (BeeWare).
- `pytest`, `coverage` — testy logiki i interfejsu (QTest, offscreen).
- `ruff`, `basedpyright` — jakość i typy (`pyside6-genpyi` generuje podpowiedzi typów).
- `maszyna-windows` — budowa i test wersji Windows (narzędzie właściciela, dostęp przez admina).
- `magick`, `rsvg-convert` — ikony aplikacji (ICO dla Windows, ICNS dla macOS, PNG w wielu rozmiarach).
- `terrazzo`, `style-dictionary` — kolory marki dla arkuszy stylów QSS.
- `regresja-wizualna-obrazow` — porównanie zrzutów okien między wersjami.

## 6. Wydajność

- Import PySide6 i start QApplication: ułamek sekundy; pierwsze uruchomienie QML — dłużej (kompilacja,
  pamięć podręczna w `XDG_CACHE_HOME`).
- Aplikacja spakowana PyInstallerem: 196 MB w trybie katalogu (cały Qt) — wykluczaj nieużywane moduły.
- Listy z tysiącami wierszy: `QTableView` z własnym modelem (`QAbstractTableModel`), nie `QTableWidget`
  z tysiącami elementów.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `qt.qpa.xcb: could not connect to display` | brak ekranu | `QT_QPA_PLATFORM=offscreen` (przepis 4) albo `xvfb-run -a` |
| `This plugin does not support propagateSizeHints()` | ograniczenie wtyczki offscreen | nieszkodliwe |
| Zmiany w `ui_okno.py` znikają | plik generowany | zmieniaj `.ui`, logikę osobno (przepis 3) |
| Ikona `:/…` pusta | brak `import zasoby_rc` albo zły prefiks w `.qrc` | import modułu zasobów, sprawdź `prefix` i ścieżkę |
| Okno zamarza podczas operacji | praca w wątku GUI | `QThreadPool` + sygnały (przepis 9) |
| `QObject: Cannot create children for a parent that is in a different thread` | widżet zmieniany z wątku roboczego | wynik przez sygnał do wątku GUI |
| Pakiet z serwera nie działa na Windows | PyInstaller nie buduje krzyżowo | budowa na Windows (przepis 8) |
| Liczba z przecinkiem „100,50” rzuca ValueError | `float()` wymaga kropki | `.replace(',', '.')` albo `QLocale(QLocale.Polish).toDouble()` |
| `ModuleNotFoundError: pytestqt` | brak pakietu w środowisku | QTest (przepis 5) albo `pytest-qt` w projekcie |
| Teksty nie tłumaczą się | brak `installTranslator` przed utworzeniem okien albo zły kontekst | ładuj tłumacza na starcie; kontekst = nazwa klasy |

## 8. Checklista

- [ ] Interfejs w `.ui`/QML, logika w osobnych klasach i funkcjach testowalnych bez Qt.
- [ ] Zasoby w `.qrc` (ikony, tłumaczenia), żadnych luźnych ścieżek względnych do plików.
- [ ] Testy QTest z `QT_QPA_PLATFORM=offscreen`, zrzuty okien do dokumentacji.
- [ ] Długie operacje poza wątkiem GUI.
- [ ] Polskie formaty (przecinek dziesiętny, daty, waluta) przez `QLocale`.
- [ ] Pakiet budowany na systemie docelowym; licencja LGPL Qt opisana w dokumentacji aplikacji.

## 9. Ścieżka nauki

1. Przepisy 1–3 — formularz, zasoby, logika.
2. Przepisy 4–5 — uruchamianie i testy bez ekranu (podstawa pracy agenta na serwerze).
3. Przepisy 6, 10–11 — tłumaczenia, wygląd, ustawienia.
4. Przepisy 7–9, 12 — QML, pakowanie, wątki, struktura projektu.

## 10. Licencja

PySide6 i Qt — LGPL-3.0: aplikację zamkniętą można sprzedawać, jeśli Qt jest łączone dynamicznie
(PyInstaller w trybie katalogu spełnia to w praktyce), użytkownik może podmienić biblioteki Qt, a w
dokumentacji jest informacja o LGPL i źródłach Qt. Niektóre moduły Qt (np. Qt Charts w starszych
wersjach, narzędzia projektowe) mają licencje GPL/komercyjne — sprawdź listę modułów przed dystrybucją.

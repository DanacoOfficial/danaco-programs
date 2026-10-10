---
name: pyside6-uic
description: "Zamienia formularz .ui z Qt Designer (XML) na kod klasy Pythona Ui_… z metodami setupUi i retranslateUi dla PySide6 (Qt User Interface Compiler 6.11.2, środowisko python-aplikacje): -o plik wynikowy, odczyt ze stdin, --from-imports i --absolute-imports dla modułów zasobów, --rc-prefix, --star-imports, --tr dla własnej funkcji tłumaczeń. Używaj zawsze, gdy trzeba skompilować plik .ui do Pythona, wygenerować klasę okna PySide6 z projektu interfejsu, ułożyć logikę obok wygenerowanego kodu, przetestować formularz bez ekranu (QT_QPA_PLATFORM=offscreen, QTest) albo gdy po kompilacji znikają ręczne zmiany lub nie działa import modułu zasobów, także gdy użytkownik nie wymienia uic. Zasoby .qrc kompiluje pyside6-rcc, całą aplikację uruchamia python-aplikacje."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0835
  program: pyside6-uic
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.11.2"
---

# pyside6-uic

Kompilator formularzy Qt: plik `.ui` (XML z Qt Designer albo pisany ręcznie) zamienia na moduł
Pythona z klasą `Ui_<nazwa>`. Klasa nie jest widżetem — jej `setupUi(widzet)` buduje układ na
podanym obiekcie, a `retranslateUi` ustawia teksty przez `QCoreApplication.translate`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pyside6-uic` → `kod/python-aplikacje/srodowisko/bin/pyside6-uic` |
| wersja | uic 6.11.2 (PySide6 6.11.2, Python 3.13.15) |
| uruchamianie aplikacji | `python-aplikacje` (to samo środowisko), bez ekranu z `QT_QPA_PLATFORM=offscreen` |
| projektant | `kod/python-aplikacje/srodowisko/bin/pyside6-designer` — program okienkowy, na serwerze bez ekranu bezużyteczny |

## Kiedy pyside6-uic, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| formularz `.ui` do kodu Pythona | `pyside6-uic` |
| ikony, obrazy, tłumaczenia wbudowane w aplikację | `pyside6-rcc` |
| wczytanie `.ui` w czasie działania bez generowania kodu | `QUiLoader` z `PySide6.QtUiTools` (wolniej, bez podpowiedzi typów) |
| uruchomienie i testy aplikacji | `python-aplikacje` |
| spakowanie aplikacji dla klienta | `pyinstaller`, `nuitka` |

## Zasady pracy

1. Wygenerowanego pliku nie edytuj — każda kompilacja go nadpisuje. Zmiany interfejsu robisz
   w `.ui`, logikę w osobnej klasie, która tworzy `Ui_…` i woła `setupUi(self)`.
2. Zawsze `-o ui_nazwa.py`; bez `-o` kod idzie na stdout.
3. Formularz z ikonami z `.qrc` importuje moduł zasobów (`import zasoby_rc`) — skompiluj go
   `pyside6-rcc` obok. W pakiecie Pythona użyj `--from-imports` (`from . import zasoby_rc`).
4. Kompiluj wszystkie formularze jednym poleceniem w skrypcie budowania i trzymaj jedną konwencję:
   pliki generowane w repozytorium albo generowane przy budowie i w `.gitignore`.

## Przepisy

### Formularz do klasy Pythona

```bash przepis
printf '<ui version="4.0"><class>OknoGlowne</class><widget class="QWidget" name="OknoGlowne"><property name="windowTitle"><string>Faktury</string></property><layout class="QVBoxLayout" name="uklad"><item><widget class="QLabel" name="etykieta"><property name="text"><string>Kwota netto:</string></property></widget></item><item><widget class="QLineEdit" name="netto"/></item><item><widget class="QPushButton" name="licz"><property name="text"><string>Oblicz brutto</string></property></widget></item></layout></widget></ui>\n' > okno.ui
pyside6-uic okno.ui -o ui_okno.py
grep -E 'class Ui_|def setupUi|translate\("OknoGlowne", u"Faktury"' ui_okno.py
# oczekiwane: class Ui_OknoGlowne(object):
# oczekiwane: def setupUi(self, OknoGlowne):
# oczekiwane: QCoreApplication.translate("OknoGlowne", u"Faktury", None)
```

### Logika obok interfejsu i test bez ekranu

```bash przepis
printf '<ui version="4.0"><class>OknoGlowne</class><widget class="QWidget" name="OknoGlowne"><layout class="QVBoxLayout" name="uklad"><item><widget class="QLabel" name="etykieta"/></item><item><widget class="QLineEdit" name="netto"/></item><item><widget class="QPushButton" name="licz"/></item></layout></widget></ui>\n' > okno.ui
pyside6-uic okno.ui -o ui_okno.py
printf 'from PySide6.QtWidgets import QApplication, QWidget\nfrom PySide6.QtTest import QTest\nfrom PySide6.QtCore import Qt\nfrom ui_okno import Ui_OknoGlowne\n\nclass Okno(QWidget):\n    def __init__(self):\n        super().__init__()\n        self.ui = Ui_OknoGlowne()\n        self.ui.setupUi(self)\n        self.ui.licz.clicked.connect(self.oblicz)\n\n    def oblicz(self):\n        n = float(self.ui.netto.text().replace(",", ".") or 0)\n        self.ui.etykieta.setText(f"Brutto: {n * 1.23:.2f} zł")\n\napp = QApplication([])\no = Okno()\nQTest.keyClicks(o.ui.netto, "100,50")\nQTest.mouseClick(o.ui.licz, Qt.LeftButton)\nprint(o.ui.etykieta.text())\no.grab().save("zrzut.png")\n' > app.py
QT_QPA_PLATFORM=offscreen python-aplikacje app.py 2>/dev/null
file zrzut.png | grep -o 'PNG image data'
# oczekiwane: Brutto: 123.61 zł
# oczekiwane: PNG image data
```

`QTest.keyClicks` i `QTest.mouseClick` działają jak użytkownik, `grab().save()` daje zrzut okna do
dokumentacji. Komunikat `This plugin does not support propagateSizeHints()` jest nieszkodliwy.

### Moduł zasobów w imporcie

```bash przepis
printf '<RCC><qresource prefix="/ikony"><file>ikona.png</file></qresource></RCC>\n' > zasoby.qrc
printf '<ui version="4.0"><class>Okno</class><widget class="QWidget" name="Okno"><layout class="QVBoxLayout" name="u"><item><widget class="QPushButton" name="p"><property name="icon"><iconset resource="zasoby.qrc"><normaloff>:/ikony/ikona.png</normaloff></iconset></property></widget></item></layout></widget><resources><include location="zasoby.qrc"/></resources></ui>\n' > z.ui
pyside6-uic z.ui | grep zasoby_rc
pyside6-uic --from-imports z.ui | grep zasoby_rc
pyside6-uic --rc-prefix z.ui | grep rc_zasoby
# oczekiwane: import zasoby_rc
# oczekiwane: from . import zasoby_rc
# oczekiwane: import rc_zasoby
```

Nazwa modułu musi zgadzać się z plikiem z `pyside6-rcc zasoby.qrc -o zasoby_rc.py`.

### Kompilacja wszystkich formularzy projektu

```bash przepis
mkdir -p ui
for n in a b; do printf '<ui version="4.0"><class>%s</class><widget class="QWidget" name="%s"/></ui>\n' "$n" "$n" > "ui/$n.ui"; done
for f in ui/*.ui; do pyside6-uic "$f" -o "$(dirname "$f")/ui_$(basename "${f%.ui}").py"; done
ls ui
# oczekiwane: ui_a.py
# oczekiwane: ui_b.py
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ręczne zmiany w `ui_*.py` znikają | plik generowany | zmiany w `.ui`, logika w osobnej klasie |
| `ModuleNotFoundError: zasoby_rc` | nieskompilowany `.qrc` albo inna nazwa | `pyside6-rcc zasoby.qrc -o zasoby_rc.py` obok |
| `ImportError` przy `from . import zasoby_rc` | `--from-imports` poza pakietem | bez `--from-imports` albo moduł w pakiecie |
| `qt.qpa.xcb: could not connect to display` | brak ekranu | `QT_QPA_PLATFORM=offscreen` albo `xvfb-run -a` |
| `AttributeError` na nazwie widżetu | nazwa w `.ui` inna niż w kodzie | atrybuty `self.ui.<objectName>` z pliku `.ui` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyside6-uic` · danaco-id-0835 · plik `SKILL.md`

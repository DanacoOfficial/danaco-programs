---
name: pyinstaller
description: "Paczka pyinstaller (pakuje program Pythona z zależnościami w jeden plik/katalog wykonywalny, bez instalacji Pythona na maszynie docelowej) i python-aplikacje (środowisko Python z PySide6/Qt6 do budowy aplikacji desktopowych z interfejsem graficznym). Sięgaj po ten skill przy \"spakuj ten skrypt Python do samodzielnego programu .exe/binarki\", \"zbuduj aplikację desktopową w Pythonie z GUI\", \"przygotuj dystrybucję programu Python dla użytkownika bez zainstalowanego Pythona\". Razem dają pełną ścieżkę: napisz aplikację z GUI w PySide6 → spakuj przez PyInstaller w jeden plik do wysłania klientowi."
---

# pyinstaller + python-aplikacje (PySide6) — pakowanie aplikacji Python do dystrybucji

## 1. Do czego służą i co odróżnia dobrą paczkę

- **pyinstaller 6.22.3** — analizuje importy programu i pakuje go razem z interpreterem Pythona w
  katalog (`--onedir`, domyślnie) albo jeden plik (`--onefile`). Odbiorca nie potrzebuje Pythona.
- **python-aplikacje** — Python 3.13.15 z **PySide6 6.11.2** (Qt 6) i PyInstallerem; do aplikacji
  desktopowych z GUI.

**Dobra paczka:**
1. uruchamia się na **czystej** maszynie docelowej (sprawdzone w kontenerze, nie tylko tutaj);
2. zawiera wszystko, czego program potrzebuje — także moduły ładowane dynamicznie i pliki danych —
   i niczego ponad to (rozmiar świadomy);
3. odczytuje pliki danych przez ścieżkę zależną od `sys._MEIPASS`, nie od katalogu bieżącego;
4. jest budowana powtarzalnie z pliku `.spec` w repozytorium, w środowisku z przypiętymi wersjami;
5. zachowuje się identycznie jak `python program.py` (ten sam wynik i kod wyjścia).

**Kiedy NIE używać:**
- Program działa tylko na serwerze → zwykły interpreter, ewentualnie `uv run --script` (skill `uv`).
- Potrzebny `.exe` dla Windows → PyInstaller **nie** buduje krzyżowo; budowa na Windows (skill
  `windows-krzyzowo-z-linuksa` dotyczy C/C++, nie Pythona).
- Liczy się szybkość działania lub ukrycie kodu źródłowego → skill `nuitka` (kompilacja do C);
  PyInstaller przechowuje kod bajtowy `.pyc`, łatwy do odczytania.
- Paczka systemowa `.deb`/`.rpm` z zależnościami dystrybucji → skill `pakowanie-wydan`;
  Flatpak/briefcase → skill `pakowanie-aplikacji`.

## 2. Uruchamianie na serwerze Nexusa

| Polecenie | Co to jest (sprawdzone 01.10.2026) |
|---|---|
| `pyinstaller` | nakładka → `/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin/pyinstaller` (6.22.3) |
| `python-aplikacje` | Python 3.13.15 tego środowiska: PySide6 6.11.2, PyInstaller; **bez** numpy, requests itp. |
| `…/srodowisko/bin/pyi-archive_viewer`, `pyi-makespec` | narzędzia pomocnicze (poza `PATH` — pełna ścieżka) |

**Kluczowa zasada:** PyInstaller pakuje moduły z interpretera, **w którym sam działa**. Polecenie
`pyinstaller` widzi wyłącznie pakiety środowiska `python-aplikacje`. Program z innymi zależnościami
(httpx, numpy, pandas) buduj PyInstallerem zainstalowanym w **jego własnym** środowisku (przepis 5).

Praca bez ekranu: aplikacje Qt uruchamiaj z `QT_QPA_PLATFORM=offscreen` (natywny tryb Qt, bez
`xvfb-run`). Budowa to praca CPU: 8 s prosty skrypt, ok. 21 s aplikacja PySide6.

## 3. Wiedza, która decyduje o jakości

### 3.1 `--onefile` czy `--onedir` — decyzja z pomiaru
Pomiar `hyperfine` 01.10.2026 tego samego programu (import dynamiczny + plik danych):

| Wariant | Czas startu | Rozmiar |
|---|---|---|
| `python3 main.py` | 16,6 ms | — |
| `--onedir` | 29,1 ms | 34 MB (katalog, bez kompresji) |
| `--onefile` | 114,2 ms | 12 MB (jeden plik, skompresowany) |

`--onefile` przy każdym starcie rozpakowuje się do `$TMPDIR/_MEIxxxxxx` (sprawdzone: `sys._MEIPASS`
wskazuje ten katalog) — stąd ~4× wolniejszy start. Wybór:
- narzędzie CLI wywoływane wiele razy, aplikacja z Qt (rozpakowywanie ~74 MB przy każdym starcie) →
  `--onedir`, przekazane jako archiwum `tar.gz`/`zip`;
- program uruchamiany rzadko, wygoda „jednego pliku" ważniejsza niż start → `--onefile`.

### 3.2 Zgodność z systemem docelowym (glibc)
Binarka działa na systemach z glibc **nie starszą** niż najwyższa wersja symbolu wymagana przez
spakowane biblioteki. Sprawdzone 01.10.2026:
- program bez bibliotek natywnych z `python-aplikacje` (Python z python-build-standalone):
  maksymalnie `GLIBC_2.17` → działa na praktycznie każdym Linuksie z ostatniej dekady;
- biblioteki Qt z PySide6 6.11: `GLIBC_2.34` (`libQt6Core`, `libQt6Gui`) → wymaga m.in. Debiana 12+,
  Ubuntu 22.04+, RHEL 9+.
Sprawdzenie: `objdump -T plik | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1` dla binarki i każdego
`.so` w `--onedir`. Python systemowy (3.14, glibc 2.43) dałby paczkę wymagającą bardzo nowego
systemu — buduj na interpreterze z python-build-standalone (środowiska uv na serwerze takie są).

### 3.3 Czego analiza importów nie widzi
PyInstaller czyta `import` statycznie. Nie zobaczy: `importlib.import_module(f"…{zmienna}")`,
`__import__`, wtyczek z `entry_points`, plików danych (szablony, modele, `.json`), bibliotek ładowanych
przez `ctypes.CDLL`. Objaw: `python main.py` działa, spakowany program kończy się
`ModuleNotFoundError` albo `FileNotFoundError`. Lekarstwa: `--hidden-import`, `--collect-submodules`,
`--collect-data`, `--add-data`, `--add-binary` lub hak (`hookspath`).

### 3.4 Ścieżki do plików danych
Pliki z `--add-data "źródło:cel"` lądują w katalogu `sys._MEIPASS` (onefile: katalog tymczasowy;
onedir: `_internal/`). Wzorzec, który działa w obu trybach i bez pakowania:
```python
import sys
from pathlib import Path
def zasob(wzgledna: str) -> Path:
    baza = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return baza / wzgledna
```
Dane **zapisywane** przez program (ustawienia, wyniki) nigdy nie do `_MEIPASS` (znika po zakończeniu
`--onefile`) — do katalogu użytkownika (`platformdirs`) albo wskazanego argumentem.

## 4. Przegląd opcji istotnych w praktyce

| Opcja | Znaczenie |
|---|---|
| `--onedir` / `--onefile` | katalog (domyślnie) / jeden plik |
| `--name NAZWA`, `--distpath D`, `--workpath W` | nazwa wyniku, katalogi wyniku i roboczy |
| `--noconfirm` | nadpisz `dist/` bez pytania (konieczne w automatyzacji) |
| `--clean` | wyczyść cache analizy przed budową |
| `--hidden-import M` | dołącz moduł niewidoczny dla analizy |
| `--collect-submodules P`, `--collect-data P`, `--collect-all P` | podmoduły / dane / wszystko z pakietu |
| `--add-data "źródło:cel"`, `--add-binary "źródło:cel"` | pliki danych / biblioteki (separator `:` na Linuksie, `;` na Windows) |
| `--exclude-module M` | usuń zbędną bibliotekę (rozmiar) |
| `--paths KATALOG` | dodatkowe ścieżki wyszukiwania importów |
| `--windowed` | bez konsoli (efekt na Windows/macOS; na Linuksie bez znaczenia) |
| `--log-level WARN`, `--debug imports` | ciszej przy budowie / śledzenie importów w czasie działania |
| plik `.spec` | pełna konfiguracja (`Analysis`, `PYZ`, `EXE`, `COLLECT`) do wersjonowania |

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026 w `$TMPDIR`)

**Przepis 1 — pierwsza paczka i porównanie z oryginałem.**
```bash
python3 main.py csv                          # netto=100 Danaco - stopka
pyinstaller --onefile --noconfirm --log-level WARN main.py     # 8,0 s
cd / && "$OLDPWD/dist/main" csv              # uruchom z INNEGO katalogu
```
Program (`main.py`) ładuje moduł formatu dynamicznie (`importlib.import_module(f"formaty.{fmt}")`) i
czyta `szablony/stopka.txt`. Wynik paczki: `ModuleNotFoundError: No module named 'formaty'` i
`Failed to execute script 'main'` — typowy obraz z sekcji 3.3. Test z innego katalogu jest
obowiązkowy: z katalogu źródeł program mógłby przypadkiem znaleźć pliki obok.

**Przepis 2 — naprawa importów dynamicznych i plików danych.**
```bash
pyinstaller --onefile --noconfirm --log-level WARN \
  --hidden-import formaty.csv --hidden-import formaty.json \
  --add-data "szablony:szablony" main.py
cd / && "$OLDPWD/dist/main" csv              # netto=100 Danaco - stopka
```
Obserwacja z 01.10.2026: dla pakietu lokalnego obok skryptu `--collect-submodules formaty` z wiersza
poleceń **nie** dołączył podmodułów (nadal `ModuleNotFoundError`), choć
`collect_submodules("formaty")` w Pythonie zwraca `['formaty', 'formaty.csv', 'formaty.json']`.
Jawne `--hidden-import` zadziałało. Dla pakietów zainstalowanych w środowisku
`--collect-submodules`/`--collect-all` jest wygodniejsze. Zawsze weryfikuj wynikiem uruchomienia,
nie samą flagą.

**Przepis 3 — co naprawdę jest w paczce.**
```bash
/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin/pyi-archive_viewer -r -l dist/main | grep formaty
cat build/main/warn-main.txt          # moduły, których analiza nie znalazła
```
`-r` rekurencyjnie wchodzi w archiwum PYZ. Plik `warn-*.txt` ma dużo szumu (moduły innych
platform) — szukaj w nim nazw **własnych** pakietów i bibliotek, których używasz.

**Przepis 4 — onedir i pomiar startu.**
```bash
pyinstaller --onedir --noconfirm --log-level WARN --distpath dist-dir \
  --hidden-import formaty.csv --hidden-import formaty.json --add-data "szablony:szablony" main.py
hyperfine -w 2 -r 10 'dist/main csv' 'dist-dir/main/main csv' 'python3 main.py csv'
```
Wynik: 114,2 ms / 29,1 ms / 16,6 ms (tabela w 3.1); `du -sh dist-dir` → 34 MB.

**Przepis 5 — program z zależnościami spoza python-aplikacje.**
```bash
uv venv -q --python 3.13 .venv
uv pip install -q --python .venv/bin/python pyinstaller httpx
.venv/bin/pyinstaller --onefile --noconfirm --log-level WARN klient.py    # 8,5 s
./dist/klient                                                             # httpx 0.28.1
.venv/bin/pyi-archive_viewer -r -l dist/klient | grep -c httpx            # 23 wpisy
```
W projekcie z `pyproject.toml`: `uv add --dev pyinstaller` i `uv run pyinstaller …` — wersje
zależności z `uv.lock`, więc budowa jest powtarzalna. Interpreter 3.13 z uv (python-build-standalone)
utrzymuje niski wymóg glibc (3.2).

**Przepis 6 — test na czystym systemie (kontener).**
```bash
podman run --rm --network=none -v "$PWD/dist:/app:ro,Z" docker.io/library/debian:trixie /app/main csv
```
Wynik: `netto=100 Danaco - stopka`, kod 0 (Debian 13, glibc 2.41, bez Pythona). `--network=none`
dodatkowo ujawnia ukryte pobieranie czegoś z sieci przy starcie. Obraz `debian:trixie` jest w
lokalnym magazynie podmana; starszy system docelowy (np. RHEL 8) wymaga pobrania jego obrazu.

**Przepis 7 — wymóg glibc paczki.**
```bash
objdump -T dist/main | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1              # GLIBC_2.17
find dist-dir -name '*.so*' -exec objdump -T {} \; 2>/dev/null \
  | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1
```
Wynik porównaj z najstarszym systemem klienta (`ldd --version` u klienta).

**Przepis 8 — aplikacja PySide6 bez ekranu, test logiki i paczka.**
```python
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication, QMainWindow, QPushButton
app = QApplication(sys.argv)
okno = QMainWindow(); okno.setWindowTitle("Danaco Test")
przycisk = QPushButton("Kliknij"); licznik = []
przycisk.clicked.connect(lambda: licznik.append(1))
okno.setCentralWidget(przycisk); przycisk.click(); przycisk.click()
print("kliknięć:", len(licznik))
```
```bash
python-aplikacje qt_app.py                     # kliknięć: 2
pyinstaller --onedir --noconfirm qt_app.py     # ok. 21 s; hak pyi_rth_pyside6 wykrywany sam
QT_QPA_PLATFORM=offscreen ./dist/qt_app/qt_app
```
Sygnały/sloty i `.click()` działają w trybie `offscreen` — logikę interfejsu testuj w ten sposób
przed pakowaniem. Paczka Qt w `--onefile` waży ok. 74 MB (pomiar 28.09.2026), dlatego dla GUI
wybieraj `--onedir`. Wtyczki Qt (formaty obrazów, platformy) dołącza hak PyInstallera; brak wtyczki
objawia się komunikatem `Could not find the Qt platform plugin`.

**Przepis 9 — plik `.spec` jako źródło prawdy.**
```bash
/danaco-nexus/danaco-programs/kod/python-aplikacje/srodowisko/bin/pyi-makespec --onedir \
  --hidden-import formaty.csv --add-data "szablony:szablony" main.py
pyinstaller --noconfirm main.spec      # powtórna budowa bez zmian: 0,15 s (cache w build/)
```
Do repozytorium: `main.spec` (nie `build/`, nie `dist/`). Zmiany konfiguracji rób w `.spec`
(`hiddenimports=[…]`, `datas=[…]`, `excludes=[…]`), nie przez coraz dłuższą linię poleceń. Po
zmianie zależności: `--clean`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError` tylko w paczce | import dynamiczny / wtyczka | `--hidden-import`, `--collect-submodules` (przepis 2) |
| `ModuleNotFoundError: numpy` przy budowie lub starcie | budowa `pyinstaller` z python-aplikacje | PyInstaller we własnym środowisku (przepis 5) |
| `FileNotFoundError` dla szablonu/modelu | brak `--add-data` albo ścieżka od `cwd` | `--add-data` + funkcja `zasob()` (3.4) |
| `GLIBC_2.xx not found` u klienta | budowa na zbyt nowym systemie/bibliotece | interpreter python-build-standalone, sprawdzenie (przepis 7), test w kontenerze |
| `Could not find the Qt platform plugin "xcb"` | brak wtyczek lub brak ekranu | hak PyInstallera (nie wyłączaj), na serwerze `QT_QPA_PLATFORM=offscreen` |
| bardzo wolny start | `--onefile` z dużymi bibliotekami | `--onedir` (3.1) |
| paczka ogromna | ciągnięte zbędne biblioteki | `--exclude-module`, osobne lekkie środowisko budowy, przegląd `pyi-archive_viewer` |
| antywirus na Windows blokuje plik | heurystyki na bootloader `--onefile` | `--onedir`, podpis kodu (`osslsigncode`, skill `pakowanie-wydan`) |
| `dist/` nie nadpisany w skrypcie | pytanie o potwierdzenie | `--noconfirm` |

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Lista kontrolna przed przekazaniem paczki:**
1. Testy programu przechodzą przed pakowaniem (`pytest`, a dla GUI test w `offscreen`).
2. Paczka uruchomiona z **innego** katalogu daje ten sam wynik i kod wyjścia co `python main.py`.
3. Test w kontenerze bez Pythona i bez sieci (przepis 6).
4. Wymóg glibc zapisany w instrukcji dla klienta (przepis 7).
5. `pyi-archive_viewer -r -l` — brak plików, które nie powinny wyjść (`.env`, klucze, dane testowe).
6. Licencje dołączonych bibliotek zebrane (skill `zgodnosc-licencyjna-kodu`); dla PySide6 (LGPL)
   dołącz informację o licencji i możliwość podmiany bibliotek Qt (dlatego `--onedir`).
7. Archiwum wydania z sumą `sha256sum`; dla Windows/macOS podpis kodu.

**Powiązane skille:** `uv` (środowisko budowy z lockfile'em), `nuitka` (alternatywa kompilowana),
`pakowanie-wydan` (`.deb`/`.rpm` z gotowej paczki onedir, podpis Authenticode), `hyperfine` (czas
startu), `qmake6` (Qt w C++).

## 8. Licencja

PyInstaller — GPL v2+ z wyjątkiem dla bootloadera: spakowane programy można rozpowszechniać na
dowolnej licencji. PySide6 — LGPL v3 (lub licencja komercyjna Qt): w programie zamkniętym trzymaj
Qt jako osobne biblioteki dynamiczne podmienialne przez użytkownika i dołącz tekst licencji. Pozostałe
zależności zachowują własne licencje.

## 9. Materiały uzupełniające

`references/wzorce-produkcyjne.md` — fragmenty `.spec` (`datas`, `hiddenimports`, `excludes`), ikony
Windows/macOS, UPX (na serwerze **brak** `upx` — sprawdzone 01.10.2026), procedura diagnostyczna.

# Wzorce produkcyjne: PyInstaller + PySide6

## Edycja pliku .spec dla pełnej kontroli (zamiast długich argumentów CLI)

```python
# skrypt.spec, fragment
a = Analysis(
    ['skrypt.py'],
    pathex=[],
    binaries=[],
    datas=[('config.txt', '.'), ('assets/', 'assets/')],
    hiddenimports=['moj_dynamiczny_modul'],
    hookspath=[],
    excludes=['tkinter'],  # wyklucz nieuzywana biblioteke, mniejszy plik wynikowy
)
```

Dla projektów z wieloma plikami danych/ukrytymi importami edycja `.spec` jest czytelniejsza i
łatwiejsza do wersjonowania w git niż bardzo długa linia poleceń z wieloma powtórzeniami
`--add-data`/`--hidden-import`. `excludes` pozwala świadomie usunąć duże, nieużywane biblioteki
(np. `tkinter`, jeśli aplikacja używa tylko PySide6) ze spakowanego wyniku, zmniejszając jego rozmiar.

## Ikona aplikacji (Linux/Windows/macOS)

```
pyinstaller --onefile --icon=ikona.ico skrypt.py        # Windows
pyinstaller --onefile --icon=ikona.icns skrypt.py       # macOS
```

Na Linuksie `--icon` nie ma efektu w tym samym sensie (brak jednolitego standardu ikon plików
wykonywalnych jak w Windows/macOS) — ikonę aplikacji Linux ustawia się zwykle przez plik `.desktop`
osobno, poza zakresem samego PyInstallera.

## Redukcja rozmiaru przez UPX (kompresja bootloadera/bibliotek)

```
pyinstaller --onefile --upx-dir=/sciezka/do/upx skrypt.py
```

PyInstaller **umie** korzystać z UPX (osobne narzędzie kompresji plików wykonywalnych) do
dodatkowego zmniejszenia rozmiaru — nie testowane w tym skillu (UPX nie był dostępny w środowisku
testowym), wymaga osobnej instalacji `upx` i wskazania jej przez `--upx-dir`. Warto sprawdzić
dostępność `upx` w rejestrze serwera przed poleganiem na tej opcji w produkcyjnym procesie budowy.

## Diagnostyka: aplikacja działa jako skrypt, ale nie po spakowaniu

Standardowa procedura diagnostyczna, gdy `python skrypt.py` działa, ale `./dist/skrypt` nie:

1. Sprawdź `build/<nazwa>/warn-<nazwa>.txt` (przepis 10 głównego pliku) — lista modułów, których
   PyInstaller nie znalazł automatycznie.
2. Uruchom spakowany plik z konsoli (nie przez podwójne kliknięcie), żeby zobaczyć pełny traceback
   błędu — `--windowed`/`--noconsole` (przepis 9) ukryłoby ten traceback na Windows.
3. Dla brakującego modułu dodaj jawnie `--hidden-import nazwa_modulu` i przebuduj.
4. Dla brakujących plików danych (szablony, zasoby) dodaj `--add-data` (przepis 6) wskazujące
   dokładną ścieżkę źródłową i docelową wewnątrz paczki.
5. Jeśli problem dotyczy specyficznie PySide6/Qt (np. brakujący plugin platformy), sprawdź, czy
   projekt nie ustawia `QT_QPA_PLATFORM` na wartość niedostępną w środowisku docelowym — dla
   serwerów bez wyświetlacza zawsze `offscreen` (przepis 4/8 głównego pliku), nigdy domyślna
   wartość zakładająca prawdziwy ekran.

## Środowisko python-aplikacje jako pełne środowisko deweloperskie, nie tylko runtime

`python-aplikacje` (interpreter ze środowiskiem dziedzinowym) zawiera **jednocześnie** PySide6
(do pisania GUI) i PyInstaller (do pakowania) — pozwala na pełny cykl rozwoju w jednym środowisku
bez przełączania między różnymi interpreterami Pythona dla różnych etapów pracy (pisanie → test →
pakowanie), potwierdzone w przepisie 8 głównego pliku (`python-aplikacje -m PyInstaller ...`
zadziałało bez dodatkowej instalacji PyInstallera osobno w tym środowisku).

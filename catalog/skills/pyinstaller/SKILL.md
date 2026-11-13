---
name: pyinstaller
description: "Pakuje program Pythona razem z interpreterem i zależnościami w jeden plik wykonywalny (--onefile) albo katalog (--onedir) dla Linuksa (PyInstaller 6.22.3, środowisko python-aplikacje z PySide6): podpowiedzi --hidden-import i --add-data, plik .spec, podgląd zawartości pyi-archive_viewer, kontrola wymogu glibc. Używaj zawsze, gdy pada „zrób z tego skryptu binarkę”, „program dla klienta bez Pythona”, „spakuj aplikację PySide6”, „jeden plik wykonywalny”, „ModuleNotFoundError dopiero po spakowaniu”, „plik .spec”, także gdy użytkownik nie wymienia PyInstallera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0829
  program: pyinstaller
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.22.3"
---

# pyinstaller

Analizuje importy programu i pakuje go razem z interpreterem Pythona w katalog albo jeden plik.
Odbiorca nie potrzebuje Pythona, ale binarka działa tylko na systemie tego samego rodzaju co budujący
(tu: Linux x86_64) i z glibc nie starszą niż wymagana przez spakowane biblioteki.

## 1. Kiedy pyinstaller, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| program Pythona dla odbiorcy bez Pythona, szybka budowa, szeroka zgodność glibc | `pyinstaller` |
| kompilacja do C: trudniejsza dekompilacja, umiarkowane przyspieszenie | `nuitka` |
| instalator `.deb` z metadanymi i stroną man dla aplikacji Pythona | `briefcase` |
| napisanie i przetestowanie aplikacji Qt przed pakowaniem | `python-aplikacje` |
| narzędzie dla programistów, którzy mają Pythona | `uv tool install`, wheel (`uv build`) |
| `.exe` dla Windows albo `.app` dla macOS | budowa na tym systemie — PyInstaller nie buduje krzyżowo |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pyinstaller` (nakładka) → `kod/python-aplikacje/srodowisko/bin/pyinstaller` |
| wersja | `6.22.3`, hooki `pyinstaller-hooks-contrib 2026.7` |
| interpreter | Python 3.13.15 (python-build-standalone) z PySide6 6.11.2; bez numpy, requests, pandas |
| narzędzia pomocnicze | `pyi-makespec`, `pyi-archive_viewer`, `pyi-bindepend` — tylko pełną ścieżką z `kod/python-aplikacje/srodowisko/bin/` |
| rozpakowanie `--onefile` | przy każdym starcie do `$TMPDIR/_MEI<losowe>`, usuwane po zakończeniu |
| UPX | brak na serwerze — `--upx-dir` nie zadziała |

PyInstaller pakuje moduły z interpretera, w którym sam działa. Polecenie `pyinstaller` widzi tylko
pakiety środowiska python-aplikacje, więc program z innymi zależnościami buduj PyInstallerem
zainstalowanym w jego własnym venv (przepis „program z zależnościami spoza python-aplikacje”).

## 3. Zasady pracy

1. Kieruj pliki pośrednie do katalogu pracy: `--distpath`, `--workpath`, `--specpath`. Bez nich
   powstają `build/`, `dist/` i `<nazwa>.spec` w bieżącym katalogu — w repozytorium do `.gitignore`
   trafiają `build/` i `dist/`, plik `.spec` zostaje w repozytorium.
2. W skryptach zawsze `--noconfirm` (nadpisanie `dist/` bez pytania) i `--log-level WARN`.
3. Analiza importów jest statyczna. Nie widzi `importlib.import_module(f"…{zmienna}")`, wtyczek
   z `entry_points`, plików danych ani bibliotek ładowanych przez `ctypes`. Lekarstwa: `--hidden-import`,
   `--add-data "źródło:cel"`, `--add-binary`, `--collect-all` dla pakietów zainstalowanych.
4. Pliki danych czytaj przez `sys._MEIPASS` (funkcja `zasob()` w `scripts/projekt-formaty.sh`), nie
   od katalogu bieżącego. Danych zapisywanych nigdy nie kładź w `_MEIPASS` — w `--onefile` znika.
5. Testuj binarkę z innego katalogu niż źródła: z katalogu projektu program znajdzie pliki obok
   i ukryje brak w paczce.
6. `--onedir` dla aplikacji Qt i narzędzi wywoływanych często (start ok. 4 razy szybszy, brak
   rozpakowania); `--onefile` dla rzadko uruchamianych, gdy liczy się jeden plik.
7. Budowa to praca CPU: prosty skrypt ok. 10 s, aplikacja PySide6 ok. 22 s; powtórna budowa
   z istniejącym katalogiem roboczym trwa poniżej sekundy, po zmianie zależności dodaj `--clean`.

## 4. Przepisy

### Pierwsza binarka i uruchomienie z innego katalogu

```bash przepis
printf 'import sys\nprint("ok", sys.argv[1:])\n' > witaj.py
pyinstaller --onefile --noconfirm --log-level WARN --distpath dist --workpath build --specpath . witaj.py
(cd / && "$OLDPWD/dist/witaj" alfa "beta gamma")
ls witaj.spec
# oczekiwane: ok ['alfa', 'beta gamma']
# oczekiwane: witaj.spec
```

`sys.argv`, kody wyjścia i strumienie działają jak w `python3 witaj.py`. Binarka waży ok. 12 MB.

### Import dynamiczny i plik danych — objaw i naprawa

```bash przepis
"$SKILL_DIR/scripts/projekt-formaty.sh" .
pyinstaller --onefile --noconfirm --log-level WARN main.py 2>/dev/null
(cd / && "$OLDPWD/dist/main" csv) || echo "kod=$?"
pyinstaller --onefile --noconfirm --log-level WARN --hidden-import formaty.csv \
  --add-data "szablony:szablony" main.py 2>/dev/null
(cd / && "$OLDPWD/dist/main" csv)
# oczekiwane: ModuleNotFoundError: No module named 'formaty'
# oczekiwane: kod=1
# oczekiwane: netto=100 | stopka Danaco
```

Budowa kończy się sukcesem także wtedy, gdy paczka jest niepełna — błąd wychodzi dopiero przy
uruchomieniu. Dla lokalnego pakietu obok skryptu `--collect-submodules formaty` (także z `--paths .`)
nie dołączył podmodułów (sprawdzone 10.10.2026); jawne `--hidden-import` działa.

### Co naprawdę jest w paczce

```bash przepis
"$SKILL_DIR/scripts/projekt-formaty.sh" .
pyinstaller --onefile --noconfirm --log-level WARN --hidden-import formaty.csv --add-data "szablony:szablony" main.py 2>/dev/null
V=/danaco-nexus/danaco-programs/code/python-aplikacje/srodowisko/bin/pyi-archive_viewer
"$V" -r -b dist/main | grep -E 'formaty|stopka'
grep -c 'missing module' build/main/warn-main.txt
# oczekiwane: formaty.csv
# oczekiwane: szablony/stopka.txt
```

`-r` wchodzi rekurencyjnie w archiwum PYZ, `-b` wypisuje same nazwy. W `build/<nazwa>/warn-<nazwa>.txt`
jest dużo szumu (moduły innych systemów) — szukaj w nim nazw własnych pakietów. Przed wydaniem
sprawdź, czy w paczce nie ma `.env`, kluczy ani danych testowych.

### Tryb katalogu i wymóg glibc

```bash przepis
"$SKILL_DIR/scripts/projekt-formaty.sh" .
pyinstaller --onedir --noconfirm --log-level WARN --hidden-import formaty.csv --add-data "szablony:szablony" main.py 2>/dev/null
ls dist/main
dist/main/main csv
find dist/main -name '*.so*' -exec objdump -T {} \; 2>/dev/null | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1
# oczekiwane: _internal
# oczekiwane: netto=100 | stopka Danaco
# oczekiwane: GLIBC_2.17
```

Program bez bibliotek natywnych wymaga glibc 2.17 (praktycznie każdy Linux z ostatniej dekady), bo
interpreter pochodzi z python-build-standalone. Biblioteki Qt z PySide6 6.11 podnoszą wymóg do
`GLIBC_2.34` (Debian 12+, Ubuntu 22.04+, RHEL 9+). Systemowy Python 3.14 serwera (glibc 2.43) dałby
paczkę działającą tylko na najnowszych systemach — nie buduj na nim.

### Plik `.spec` jako źródło prawdy

```bash przepis
"$SKILL_DIR/scripts/projekt-formaty.sh" .
S=/danaco-nexus/danaco-programs/code/python-aplikacje/srodowisko/bin/pyi-makespec
"$S" --onefile --name raport --hidden-import formaty.csv --add-data "szablony:szablony" main.py
grep -E 'hiddenimports|datas=' raport.spec
pyinstaller --noconfirm --log-level WARN raport.spec 2>/dev/null
./dist/raport csv
# oczekiwane: hiddenimports=['formaty.csv']
# oczekiwane: netto=100 | stopka Danaco
```

Przy budowie z `.spec` nie podawaj opcji `--onefile`, `--hidden-import` itd. — konfiguracja jest
w pliku (`Analysis(hiddenimports=…, datas=…, excludes=…)`). Wzorce: `references/production-patterns.md`.

### Aplikacja PySide6 bez ekranu, test logiki i paczka

```bash przepis
# limit: 300
"$SKILL_DIR/scripts/okno-qt.sh" okno.py
python-aplikacje okno.py
pyinstaller --onedir --noconfirm --log-level WARN okno.py 2>/dev/null
./dist/okno/okno
du -sh dist/okno | cut -f1
# oczekiwane: kliknięć: 2
```

Hak `pyi_rth_pyside6` i wtyczki platform Qt dołączane są same. Paczka zajmuje ok. 195 MB (cały Qt);
`--exclude-module PySide6.QtNetwork` i podobne zmniejszają ją o kilka do kilkudziesięciu MB. Dla GUI
wybieraj `--onedir`: `--onefile` rozpakowywałby cały Qt przy każdym starcie.

### Program z zależnościami spoza python-aplikacje

```bash przepis
# limit: 300
export UV_LINK_MODE=copy
uv venv -q -p 3.13 .venv
uv pip install -q --python .venv/bin/python pyinstaller tomli_w
printf 'import tomli_w\nprint(tomli_w.dumps({"wersja": 2}).strip())\n' > konfig.py
.venv/bin/pyinstaller --onefile --noconfirm --log-level WARN konfig.py 2>/dev/null
./dist/konfig
# oczekiwane: wersja = 2
```

Pakiety pobierane są z PyPI albo ze wspólnej pamięci `/danaco-nexus/danaco-cache/packages/uv`. W projekcie
z `pyproject.toml`: `uv add --dev pyinstaller` i `uv run pyinstaller …` — wersje z `uv.lock` dają
powtarzalną budowę, a interpreter 3.13 z uv utrzymuje niski wymóg glibc.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError` tylko w paczce | import dynamiczny, wtyczka, lokalny pakiet | `--hidden-import` (przepis „import dynamiczny i plik danych”) |
| `ModuleNotFoundError: numpy` | budowa poleceniem `pyinstaller` z python-aplikacje | PyInstaller w venv projektu (przepis „program z zależnościami spoza python-aplikacje”) |
| `FileNotFoundError` dla szablonu | brak `--add-data` albo ścieżka od katalogu bieżącego | `--add-data` i `sys._MEIPASS` |
| `GLIBC_2.xx not found` u klienta | budowa na zbyt nowym interpreterze lub bibliotece | Python z python-build-standalone, kontrola (przepis „tryb katalogu i wymóg glibc”), test w kontenerze |
| `Could not find the Qt platform plugin "xcb"` | brak ekranu | `QT_QPA_PLATFORM=offscreen` na serwerze; u klienta wtyczki dołącza hak |
| wolny start | `--onefile` z dużymi bibliotekami | `--onedir` |
| skrypt CI czeka na odpowiedź | `dist/` istnieje, brak `--noconfirm` | `--noconfirm` |
| zmiany zależności nie trafiają do paczki | stara analiza w katalogu roboczym | `--clean` |
| antywirus na Windows blokuje `.exe` | heurystyki na bootloader `--onefile` | `--onedir`, podpis kodu |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/okno-qt.sh` | gdy potrzebna najmniejsza aplikacja PySide6 do sprawdzenia, czy pakowanie Qt działa (przepis „aplikacja PySide6 bez ekranu”) |
| `scripts/projekt-formaty.sh` | gdy potrzebny mały program z importem dynamicznym i plikiem danych do prób pakowania (przepisy od „import dynamiczny i plik danych” do „plik `.spec` jako źródło prawdy”) |
| `references/production-patterns.md` | fragmenty `.spec`, ikony, test w kontenerze, procedura diagnostyczna i lista kontrolna przed wydaniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyinstaller` · danaco-id-0829 · plik `SKILL.md`

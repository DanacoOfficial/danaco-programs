---
name: nuitka
description: "Kompiluje program Pythona do C i dalej gcc do natywnej binarki (Nuitka 4.2.2, Python 3.13): tryb accelerated (binarka korzystająca z Pythona serwera), standalone (katalog bez Pythona u odbiorcy), onefile (jeden plik), module (rozszerzenie .so importowane z Pythona); --follow-imports, pliki danych, raport XML. Używaj zawsze, gdy pada „skompiluj Pythona do binarki”, „ukryj kod źródłowy Pythona”, „program dla klienta bez Pythona”, „przyspiesz moduł kompilacją”, „zrób .so z modułu Pythona”, „porównaj z PyInstallerem”, także gdy użytkownik nie wymienia Nuitki."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0803
  program: nuitka
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.2.2"
---

# nuitka

Tłumaczy semantykę Pythona na C i kompiluje ją `gcc`, zachowując zgodność z CPython. W odróżnieniu
od PyInstallera (który pakuje kod bajtowy) daje kod maszynowy: trudniejszy do odczytania i zwykle
o 15–25% szybszy w pętlach czystego Pythona. Ceną jest dłuższa budowa i wyższy wymóg glibc.

## 1. Kiedy nuitka, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ochrona kodu źródłowego, program dla klienta bez Pythona | `nuitka --mode=standalone` albo `onefile` |
| szybka budowa, najszerszy zakres starszych systemów (glibc 2.17) | `pyinstaller` |
| przyspieszenie jednego gorącego modułu w projekcie | `nuitka --mode=module` albo `mypyc` |
| obliczenia na macierzach i sygnałach | `numpy` (Nuitka nie przyspiesza wnętrza bibliotek C) |
| instalator `.deb` z metadanymi | `briefcase` |
| binarka dla Windows, macOS albo ARM | budowa na tej platformie — brak kompilacji krzyżowej |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/nuitka` → `kod/nuitka/srodowisko/bin/python -m nuitka` |
| wersja | `4.2.2`, `Commercial: None` (edycja otwarta) |
| interpreter | Python 3.13.15 (python-build-standalone) z pakietem `zstandard` (kompresja onefile) |
| kompilator | `gcc 15.2.0` (wykrywany sam), `ccache 4.12.3`, `patchelf 0.18.0` — niczego nie trzeba doinstalowywać |
| pamięć podręczna | `$XDG_CACHE_HOME/Nuitka` = `/danaco-nexus/danaco-cache/konta/<konto>/xdg/Nuitka` (ccache, moduły, nagłówki) |
| sieć | sprawdza nowe wydanie (stan w pamięci podręcznej); kompilacja działa offline |

Zmierzone na serwerze (mały skrypt, ccache częściowo ciepły): accelerated ok. 13 s, module ok. 11 s,
standalone ok. 25 s (katalog 36 MB), onefile ok. 53 s (plik 9,9 MB, kompresja zstd 26%). Pierwsza
kompilacja w sesji jest wolniejsza; czas mierz w drugim przebiegu.

Zależności programu muszą być importowalne przez interpreter Nuitki. W środowisku `kod/nuitka` jest
tylko biblioteka standardowa i `zstandard`; projekt z zależnościami kompiluj Nuitką zainstalowaną
w jego venv (`uv pip install nuitka`, potem `.venv/bin/python -m nuitka`).

## 3. Zasady pracy

1. Zawsze `--output-dir=<katalog>` i `--remove-output`: bez nich obok źródła zostają `*.build/`
   (pliki C i obiekty), a przy onefile także `*.dist/` i `*.onefile-build/`.
2. Tryb wybieraj według odbiorcy: `accelerated` tylko na tej samej maszynie (binarka potrzebuje
   Pythona serwera i skryptu `.sh` ustawiającego `PYTHONHOME`), `standalone`/`onefile` do przeniesienia.
3. W trybie `accelerated` i `module` lokalne moduły obok skryptu nie są wkompilowane — dodaj
   `--follow-imports` albo `--follow-import-to=<moduł>` (przepis 2). `standalone`/`onefile` mają
   śledzenie importów włączone domyślnie.
4. Pliki danych dołączaj `--include-data-files=źródło=cel` albo `--include-data-dir`; czytaj je
   względem `__file__` skompilowanego modułu (przepis 3).
5. Zawsze uruchom wynik i porównaj z `python3 skrypt.py` na tych samych danych: kompilacja kończy się
   sukcesem także wtedy, gdy brakuje modułu.
6. Na współdzielonym serwerze nie podnoś `--jobs` ponad domyślne; długie budowy uruchamiaj z
   `nice -n 19`.

## 4. Przepisy

### Przepis 1: tryb accelerated — binarka dla tej maszyny

```bash przepis
printf 'def powitaj(imie):\n    return f"Czesc, {imie}!"\n\nprint(powitaj("Nexus"))\n' > prosty.py
nuitka --output-dir=wyn --remove-output prosty.py 2>&1 | grep -E 'Successfully created'
./wyn/prosty.bin
ls wyn
# oczekiwane: Successfully created 'wyn/prosty.bin'
# oczekiwane: Czesc, Nexus!
# oczekiwane: prosty.sh
```

`prosty.sh` ustawia `PYTHONHOME` i `PYTHONPATH` na interpreter serwera — plik `.bin` przeniesiony
bez niego (i bez tego interpretera) nie wystartuje. Do przenoszenia służą tryby z przepisów 3 i 5.

### Przepis 2: lokalny moduł obok skryptu — objaw i naprawa

```bash przepis
# limit: 300
printf 'def formatuj(x):\n    return f"[{x}]"\n' > pomocnik.py
printf 'from pomocnik import formatuj\nprint(formatuj("dziala"))\n' > main.py
nuitka --output-dir=a --remove-output main.py >/dev/null 2>&1
mkdir -p inny && cp a/main.bin inny/ && (cd inny && ./main.bin 2>&1 | tail -1) || true
nuitka --follow-imports --output-dir=b --remove-output main.py >/dev/null 2>&1
cp b/main.bin inny/ && (cd inny && ./main.bin)
# oczekiwane: ModuleNotFoundError: No module named 'pomocnik'
# oczekiwane: [dziala]
```

Pakiety zainstalowane w site-packages interpretera Nuitki znajdzie w czasie działania także bez
`--follow-imports`; luźnego pliku obok skryptu — nie. Wykluczenie wybranego modułu:
`--nofollow-import-to=<wzorzec>` (np. `*.tests`).

### Przepis 3: standalone z plikiem danych — katalog bez Pythona u odbiorcy

```bash przepis
# limit: 400
printf 'stopka Danaco\n' > dane.txt
printf 'from pathlib import Path\nprint(Path(__file__).with_name("dane.txt").read_text().strip())\n' > raport.py
nice -n 19 nuitka --mode=standalone --include-data-files=dane.txt=dane.txt --output-dir=st --remove-output raport.py >/dev/null 2>&1
ls st/raport.dist | grep -E 'dane.txt|libpython'
(cd / && "$OLDPWD/st/raport.dist/raport.bin")
# oczekiwane: dane.txt
# oczekiwane: libpython3.13.so
# oczekiwane: stopka Danaco
```

Przekazuj cały katalog `*.dist` (np. `tar czf raport.tar.gz -C st raport.dist`), nie sam plik `.bin`.

### Przepis 4: moduł .so importowany z Pythona

```bash przepis
printf 'def kwadrat(x):\n    return x * x\n' > mojmodul.py
nuitka --mode=module --output-dir=mod --remove-output mojmodul.py >/dev/null 2>&1
ls mod
cd mod && /danaco-nexus/danaco-programs/kod/nuitka/srodowisko/bin/python -c 'import mojmodul; print(mojmodul.kwadrat(7), mojmodul.__compiled__.module)'
# oczekiwane: mojmodul.cpython-313-x86_64-linux-gnu.so
# oczekiwane: 49 True
```

Importuj tym samym Pythonem 3.13 (tag ABI w nazwie pliku); systemowy `/usr/bin/python3` 3.14 go nie
wczyta. Moduł skompilowany rozpoznasz po atrybucie `__compiled__` — `__file__` nadal wskazuje `.py`.

### Przepis 5: onefile — jeden plik do przekazania

```bash przepis
# limit: 600
printf 'import sys\nprint("argumenty:", sys.argv[1:])\n' > narzedzie.py
nice -n 19 nuitka --mode=onefile --output-dir=of --remove-output narzedzie.py 2>&1 | grep -E 'compression ratio|Successfully' || true
./of/narzedzie.bin alfa "beta gamma"
objdump -T of/narzedzie.bin | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1
# oczekiwane: argumenty: ['alfa', 'beta gamma']
# oczekiwane: GLIBC_2.38
```

Onefile rozpakowuje się przy każdym starcie do katalogu tymczasowego (ok. 60 ms narzutu). Wymóg
`GLIBC_2.38` oznacza, że binarka nie ruszy na Debianie 12 ani Ubuntu 22.04 — dla starszych systemów
buduj w kontenerze najstarszej dystrybucji odbiorcy albo użyj PyInstallera.

### Przepis 6: raport kompilacji XML do automatycznej kontroli

```bash przepis
printf 'print("raport")\n' > r.py
nuitka --report=raport.xml --output-dir=r --remove-output r.py >/dev/null 2>&1
python3 -c "
import xml.etree.ElementTree as E
for e in E.parse('raport.xml').getroot().iter():
    if e.tag in ('scons_environment', 'c-cache'): print(e.tag, e.attrib)"
# oczekiwane: 'c_compiler': 'gcc'
# oczekiwane: 'tech': 'ccache'
```

Raport podaje też czasy przebiegów optymalizacji, rozmiary obiektów i szczyt pamięci; `--report-diffable`
pomija czasy, więc raporty dwóch budów da się porównać `diff`.

### Przepis 7: diagnoza zepsutego kompilatora C

```bash przepis
printf 'print(1)\n' > x.py
CC=/nie/ma/gcc nuitka --output-dir=x x.py 2>&1 | grep -m1 FATAL || true
CC=/nie/ma/gcc nuitka --output-dir=x x.py >/dev/null 2>&1 || echo "kod=$?"
ls nuitka-crash-report.xml
# oczekiwane: failed to detect GCC version of backend compiler '/nie/ma/gcc'
# oczekiwane: kod=1
# oczekiwane: nuitka-crash-report.xml
```

Na serwerze kompilator działa; ten błąd oznacza, że wcześniejszy krok zadania nadpisał `CC` albo `PATH`.
Nie ustawiaj `CC` bez potrzeby. Po awarii w katalogu bieżącym zostaje `nuitka-crash-report.xml`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError` po kompilacji, budowa bez błędu | lokalny moduł bez `--follow-imports` | `--follow-imports` (przepis 2) |
| `ImportError` zależności | pakiet nie jest w środowisku Nuitki | Nuitka w venv projektu |
| `GLIBC_2.38 not found` u klienta | serwer ma glibc 2.43 | budowa w kontenerze starszej dystrybucji albo PyInstaller |
| `.bin` z accelerated nie startuje po przeniesieniu | potrzebuje Pythona serwera i `.sh` | `--mode=standalone` |
| `*.build/`, `*.dist/` obok źródła | brak `--output-dir`, `--remove-output` | oba zawsze |
| `.so` nie importuje się w innym Pythonie | inny tag ABI | ten sam Python 3.13 |
| brak pliku danych w standalone | dane nie są śledzone | `--include-data-files`, `--include-data-dir` |
| pierwsza budowa trwa długo | zimny ccache | mierz drugi przebieg |
| `FATAL: … backend compiler` | błędne `CC` lub `PATH` | usuń `CC` (przepis 7) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nuitka` · danaco-id-0803 · plik `SKILL.md`

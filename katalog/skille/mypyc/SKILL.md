---
name: mypyc
description: "Kompiluje otypowany moduł Pythona do rozszerzenia C (.so) kompilatorem cc (mypyc z mypy 2.3.1): ten sam kod i to samo API, a pętle i rekurencja na liczbach działają zwykle 10–30 razy szybciej; przed kompilacją wykonuje pełną kontrolę typów mypy, a skompilowany kod sprawdza typy argumentów w czasie działania. Używaj zawsze, gdy pada „przyspiesz funkcję Pythona”, „skompiluj moduł do C”, „rozszerzenie .so z Pythona”, „gorąca pętla w czystym Pythonie”, po profilowaniu, które wskazało czas w interpreterze, a nie w bibliotekach."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0792
  program: mypyc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.3.1"
---

# mypyc

Kompilator otypowanego Pythona do rozszerzeń C. Używa silnika mypy: najpierw sprawdza typy, potem
generuje kod C i buduje go przez `setuptools` i `cc`. Wynik `modul.cpython-313-x86_64-linux-gnu.so`
leży obok `modul.py` i przy imporcie ma pierwszeństwo przed źródłem.

## 1. Kiedy mypyc, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| przyspieszenie gorącej funkcji w czystym Pythonie (pętle, rekurencja, logika na liczbach) | `mypyc` |
| operacje na całych tablicach liczb | numpy (wektoryzacja) |
| cały program jako jeden plik wykonywalny | `nuitka`, `pyinstaller` |
| kod numeryczny w Fortranie, rozszerzenie z C-API numpy | `f2py`, `numpy-config` |
| wskazanie, gdzie program traci czas | `pyinstrument`, `py-spy`, `scalene` |
| sama kontrola typów | `mypy` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/mypyc` → `kod/python/srodowiska/narzedzia/bin/mypyc` |
| wersja | mypy 2.3.1 (`mypyc --version` wypisuje `mypy 2.3.1 (compiled: yes)`) |
| Python wyniku | 3.13 środowiska `narzedzia` = `python3` w `PATH` |
| kompilator | systemowy `cc` (gcc), flagi `-O3 -fPIC -shared` |
| pliki pośrednie | `build/` w katalogu bieżącym |

Każde wywołanie, także `--version` i `--help`, najpierw zakłada `build/` w katalogu bieżącym — w katalogu
domowym (zamkniętym do zapisu) kończy się `PermissionError: … 'build'`. Pracuj w katalogu projektu
albo w `$TMPDIR`.

## 3. Zasady pracy

1. Najpierw profil, potem kompilacja jednego modułu z gorącymi funkcjami. Kod spędzający czas
   w numpy, pandas czy wywołaniach sieciowych nie przyspieszy.
2. Pełne adnotacje (`def f(a: int, b: int) -> int`). `Any` i brak typów kompilują się, ale bez zysku.
3. Błąd typu przerywa kompilację (kod 1) — naprawiaj go jak w `mypy`.
4. Skompilowany kod sprawdza typy w czasie działania: przekazanie `str` do parametru `int` daje
   `TypeError`, choć czysty Python by to przyjął. Testy uruchom na wersji skompilowanej.
5. Porównaj wynik i czas z wersją czystą na danych realnej wielkości, także brzegowych (0, ujemne,
   bardzo duże — przy liczbach poza 64 bitami zysk znika).
6. `.so` działa tylko w Pythonie 3.13 na x86_64. Inny interpreter (np. `/usr/bin/python3` 3.14) po cichu
   wczyta `modul.py` i cały zysk przepada. Na maszynie docelowej kompiluj od nowa.
7. Po pracy usuń `build/` albo dopisz go do `.gitignore`; poziom optymalizacji zmienia zmienna
   `MYPYC_OPT_LEVEL` (0–3, domyślnie 3).

## 4. Przepisy

### Przepis 1: kompilacja i import modułu

```bash przepis
# limit: 300
printf '[mypy]\n' > mypy.ini
cp "$SKILL_DIR/assets/typowany.py" .
mypyc typowany.py > kompilacja.txt 2>&1
ls *.so
python3 -c 'import typowany; print(typowany.__file__.rsplit("/", 1)[1], typowany.fib(20))'
# oczekiwane: typowany.cpython-313-x86_64-linux-gnu.so
# oczekiwane: typowany.cpython-313-x86_64-linux-gnu.so 6765
```

### Przepis 2: pomiar przyspieszenia względem czystego Pythona

```bash przepis
# limit: 300
printf '[mypy]\n' > mypy.ini
cp "$SKILL_DIR/assets/typowany.py" . && cp typowany.py czysty.py
mypyc typowany.py > /dev/null 2>&1
python3 "$SKILL_DIR/scripts/porownaj.py" typowany czysty fib 25
# oczekiwane: wyniki zgodne
# oczekiwane: przyspieszenie
```

W próbie z 10.10.2026 `fib(27)` trwał 0,0011 s po kompilacji i 0,0215 s w CPython (ok. 20×).

### Przepis 3: błąd typu zatrzymuje kompilację

```bash przepis
printf '[mypy]\n' > mypy.ini
printf 'def zle(a: int) -> int:\n    return a + "x"\n' > zly.py
mypyc zly.py || echo "kod=$?"
ls *.so 2> /dev/null || echo "brak .so"
# oczekiwane: Unsupported operand types for + ("int" and "str")  [operator]
# oczekiwane: kod=1
# oczekiwane: brak .so
```

### Przepis 4: kontrola typów w czasie działania i inny interpreter

```bash przepis
# limit: 300
printf '[mypy]\n' > mypy.ini
printf 'from typing import Any\n\n\ndef f(x: Any) -> int:\n    return x\n' > luzny.py
mypyc luzny.py > /dev/null 2>&1
python3 -c 'import luzny; luzny.f("tekst")' 2>&1 | tail -1 || true
/usr/bin/python3 -c 'import luzny; print("3.14 wczytal:", luzny.__file__.rsplit("/", 1)[1])'
# oczekiwane: TypeError: int object expected; got str
# oczekiwane: 3.14 wczytal: luzny.py
```

Czysty Python zwróciłby `"tekst"` bez błędu. Systemowy Python 3.14 nie pasuje do `cpython-313` i bierze
źródło `.py`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError: … 'build'` | katalog bieżący bez prawa zapisu (np. `~`) | uruchamiaj w projekcie albo w `$TMPDIR` |
| brak przyspieszenia | czas w bibliotekach, `Any`, brak adnotacji, liczby poza 64 bitami | profil, pełne typy, numpy dla tablic |
| `TypeError: int object expected` po kompilacji | kontrola typów w czasie działania | popraw wywołanie albo adnotację |
| moduł działa jak przed kompilacją | inny interpreter wczytał `.py` | `python3` 3.13 środowiska `narzedzia`, `modul.__file__` |
| `ImportError` po skopiowaniu `.so` na inną maszynę | inna wersja Pythona albo architektura | kompiluj na maszynie docelowej |
| `build/` i `.so` w repozytorium | artefakty kompilacji | `.gitignore` |
| kompilacja trwa kilkanaście sekund | `cc -O3` na obciążonym serwerze | `MYPYC_OPT_LEVEL=1` przy próbach |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/typowany.py` | moduł próbny z rekurencyjnym `fib` (przepisy 1–2) |
| `scripts/porownaj.py` | porównanie wyniku i czasu funkcji z modułu skompilowanego i czystego: `python3 "$SKILL_DIR/scripts/porownaj.py" MODUL_C MODUL_PY FUNKCJA ARG` |
| `references/dobor-techniki.md` | pomiary mypyc, cffi i numpy na dwóch zadaniach, tabela wyboru techniki przyspieszenia, lista kontrolna wyniku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mypyc` · danaco-id-0792 · plik `SKILL.md`

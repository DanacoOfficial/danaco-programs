---
skill: mypyc
danaco-id: danaco-id-0792
program: mypyc
plik: references/dobor-techniki.md
temat: "Wybór techniki przyspieszenia Pythona: mypyc, cffi, numpy, f2py — pomiary i lista kontrolna"
---

# Dobór techniki przyspieszenia

## Kiedy czytać ten plik

Sięgnij tu, gdy profil wskazał gorącą funkcję i trzeba zdecydować, czy kompilować ją `mypyc`,
przepisać fragment na C (`cffi`), zwektoryzować w numpy, czy owinąć istniejący Fortran (`f2py`).

## Pomiar 1 — pętla z rozgałęzieniami, nie do wektoryzacji (01.10.2026)

Najdłuższy ciąg Collatza poniżej 300 000, ta sama funkcja z adnotacjami typów:

| Wariant | Czas | Przyspieszenie | Koszt |
|---|---|---|---|
| CPython 3.13 | 2,09 s | 1× | — |
| `mypyc collatz.py` (ten sam plik) | 0,07 s | ok. 30× | kompilacja ok. 1,1 s, kod bez zmian |
| `cffi` + funkcja w C (`-O2`) | 0,039 s | ok. 54× | kod w C, ręczne typy |

Wszystkie trzy zwróciły `230631` — zawsze porównuj wynik z wersją referencyjną.

## Pomiar 2 — suma kwadratów `x*x` dla `range(n)` (01.10.2026)

| n | CPython | mypyc | numpy (`int64`) |
|---|---|---|---|
| 1 000 000 | 0,0408 s | 0,0013 s (31×) | 0,0021 s (19×) |
| 10 000 000 | 0,407 s | 0,285 s (1,4×) | 0,020 s — wynik błędny |

Przy n = 10 mln poprawny wynik `333333283333335000000` przekracza zakres `int64`: numpy po cichu
zwrócił `1291890006563070912`, a mypyc zachował poprawność, ale stracił przyspieszenie (przeszedł na
arytmetykę dużych liczb Pythona).

## Wybór techniki

| Sytuacja | Technika | Uwagi |
|---|---|---|
| operacje na całych tablicach liczb | numpy | sprawdź zakres typów; przepełnienie całkowite jest ciche |
| pętle z logiką na liczbach w zakresie 64 bitów, kod z typami | `mypyc` | zero zmian w kodzie; zysk znika przy dużych liczbach i `Any` |
| gotowa biblioteka C albo fragment algorytmu w C | `cffi` | pilnuj typów C i zwalniania pamięci |
| istniejący kod w Fortranie | `f2py` | kolejność tablic, `intent(in/out)` |
| rozszerzenie C korzystające z API numpy | `numpy-config --cflags` | nagłówki numpy poza ścieżką systemową |
| cały program do dystrybucji | `nuitka` | kompiluje także zależności, dłuższa budowa |

## Lista kontrolna wyniku

- Ten sam wynik co wersja czysta, także dla danych brzegowych (0, ujemne, bardzo duże).
- Pomiar na danych realnej wielkości (`scripts/porownaj.py`, `hyperfine`, `time.perf_counter`).
- Testy projektu uruchomione na module skompilowanym (kontrola typów w czasie działania).
- `.so` pasuje tylko do `cpython-313-x86_64-linux-gnu`; w pakiecie dystrybucyjnym budowa na maszynie
  docelowej albo w CI dla każdej wersji Pythona.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mypyc` · danaco-id-0792 · plik `references/dobor-techniki.md`

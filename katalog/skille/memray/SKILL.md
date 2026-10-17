---
name: memray
description: "Śledzi każdą alokację pamięci programu Pythona ze stosem wywołań (memray 1.20.0, Bloomberg): memray run nagrywa przebieg, stats i summary pokazują szczyt, liczbę alokacji i najbardziej łakome funkcje w terminalu, stats --json daje liczby do kontroli, flamegraph i table tworzą raport HTML szczytu, wycieków (--leaks) albo alokacji tymczasowych; attach dołącza się do działającego procesu. Używaj zawsze, gdy pada „skrypt zużywa za dużo RAM-u”, „gdzie Python alokuje pamięć”, „pamięć rośnie w długo działającym procesie”, „wyciek pamięci w Pythonie”, „sprawdź szczyt pamięci przed i po zmianie”, także gdy użytkownik nie wymienia memray."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0783
  program: memray
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.20.0"
---

# memray

Profiler pamięci CPythona. Przechwytuje `malloc`, `realloc`, `free` i alokator obiektów Pythona,
zapisuje każde zdarzenie ze stosem wywołań do pliku `.bin`, a raporty liczy z tego pliku później —
jedno nagranie, wiele widoków.

## 1. Kiedy memray, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| szczyt pamięci, która funkcja go zrobiła | `memray run` + `memray stats` / `summary` |
| pamięć rośnie i nie spada (cache, listy globalne) | `memray flamegraph --leaks` |
| liczba w kontroli CI: „szczyt poniżej 200 MB” | `memray stats --json` |
| przyrosty pamięci na wierszach bez śledzenia alokacji | `austin -m`, `scalene` |
| czas CPU, nie pamięć | `py-spy`, `pyinstrument` |
| sam szczyt RSS całego procesu | `/usr/bin/time -v` |
| wycieki w programie C/C++ | `heaptrack`, `valgrind` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/memray` → nakładka `exec …/kod/memray/srodowisko/bin/memray` |
| wersja | `memray 1.20.0` |
| interpreter | profilowany skrypt działa na Pythonie środowiska memray (CPython 3.13.15, tylko memray i zależności) |
| moduł | `/danaco-nexus/danaco-programs/kod/memray/srodowisko/bin/python -m memray` — równoważne poleceniu |

memray nie jest zainstalowany w innych środowiskach serwera ani w pamięci podręcznej uv: `python3 -m
memray` w środowisku narzedzia daje `No module named memray`. Kod projektu z zależnościami uruchamiaj
z `PYTHONPATH=<site-packages projektu dla 3.13>` albo zainstaluj memray w `.venv` projektu (sieć).

## 3. Zasady pracy

1. Nagranie i raport to osobne kroki: `memray run -o wynik.bin skrypt.py`, potem dowolne raporty z tego
   samego pliku. Nie nagrywaj ponownie, żeby zobaczyć inny widok.
2. `memray run` nie nadpisuje pliku `.bin` (kod 1) — podawaj nową nazwę albo `-f`.
3. Raporty dla człowieka: `flamegraph --no-web` (plik samodzielny, ok. 4,5 MB). Bez `--no-web` plik
   ma ok. 120 KB, ale ładuje skrypty z `cdn.jsdelivr.net` — odbiorca bez internetu zobaczy pustą stronę.
4. Do analizy przez agenta używaj `stats`, `summary` i `stats --json`, nigdy `memray tree` ani
   `memray live` — to interfejsy pełnoekranowe, bez terminala wiszą i zajmują rdzeń.
5. `--native` dokłada ramki C i mocno powiększa plik — włączaj tylko, gdy pamięć idzie w bibliotece
   natywnej (numpy, pandas), i trzymaj plik w `$TMPDIR`.
6. Komunikaty `Memray WARNING: Correcting symbol for malloc/free` na stderr są niegroźne.

## 4. Przepisy

### Przepis 1: szczyt pamięci i statystyki

```bash przepis
cat > pamiec.py <<'EOF'
def buduj(n):
    return [str(i) * 10 for i in range(n)]
def main():
    dane = buduj(200_000)
    print(len(dane))
main()
EOF
memray run -q -o wynik.bin pamiec.py 2>/dev/null
memray stats wynik.bin | grep -A1 -E 'Peak memory|Total allocations'
# oczekiwane: Peak memory usage
# oczekiwane: Total allocations
```

`stats` podaje też histogram rozmiarów alokacji, rozkład alokatorów (`MALLOC`, `REALLOC`…) i pięć
lokalizacji alokujących najwięcej (`-n 10` — więcej).

### Przepis 2: liczby do kontroli z JSON

```bash przepis
printf 'def buduj(n):\n    return [str(i) * 10 for i in range(n)]\nx = buduj(200_000)\n' > pamiec.py
memray run -q -o wynik.bin pamiec.py 2>/dev/null
memray stats --json -o stat.json wynik.bin >/dev/null
python3 - <<'EOF'
import json
d = json.load(open("stat.json"))
szczyt = d["metadata"]["peak_memory"] / 2**20
print(f"szczyt {szczyt:.1f} MiB; najwięcej: {d['top_allocations_by_size'][0]['location']}")
print("kontrola:", "OK" if szczyt < 200 else "PRZEKROCZONO")
EOF
# oczekiwane: najwięcej: buduj:pamiec.py:2
# oczekiwane: kontrola: OK
```

`metadata.peak_memory` (bajty) i `top_allocations_by_size[].location` (`funkcja:plik:wiersz`) to
stabilne pola do porównań przed i po zmianie.

### Przepis 3: ranking funkcji w terminalu

```bash przepis
printf 'def buduj(n):\n    return [str(i) * 10 for i in range(n)]\nx = buduj(200_000)\n' > pamiec.py
memray run -q -o wynik.bin pamiec.py 2>/dev/null
memray summary -r 5 wynik.bin | grep -o 'buduj at pamiec.py'
# oczekiwane: buduj at pamiec.py
```

`summary` pokazuje dla każdej funkcji pamięć całkowitą (z wywołanymi) i własną w chwili szczytu;
`-s` wybiera kolumnę sortowania.

### Przepis 4: pamięć, która nie wraca — raport wycieków

```bash przepis
cat > rosnie.py <<'EOF'
cache = []
def przetworz_partie(n):
    partia = [str(i) * 10 for i in range(n)]
    cache.append(partia)
    return len(partia)
for _ in range(20):
    przetworz_partie(5000)
EOF
memray run -q -o rosnie.bin rosnie.py 2>/dev/null
memray flamegraph --leaks --no-web -o wycieki.html rosnie.bin
grep -c przetworz_partie wycieki.html
# oczekiwane: Wrote wycieki.html
# oczekiwane: 1
```

`--leaks` pokazuje pamięć niezwolnioną do końca programu (tu lista `cache`), a domyślny widok — stan
w chwili szczytu. `--temporary-allocations` szuka alokacji zwalnianych od razu (koszt czasu, nie
pamięci). `memray table` daje tę samą treść jako przeszukiwalną tabelę HTML.

### Przepis 5: nadpisywanie wyników

```bash przepis
printf 'x = [0] * 100_000\n' > maly.py
memray run -q -o w.bin maly.py 2>/dev/null
memray run -q -o w.bin maly.py 2>&1 | grep -o 'already exists' || true
memray run -q -f -o w.bin maly.py 2>/dev/null && echo "nadpisano z -f"
# oczekiwane: already exists
# oczekiwane: nadpisano z -f
```

### Przepis 6: dołączenie do działającej usługi bez sudo

```bash przepis
M=/danaco-nexus/danaco-programs/kod/memray/srodowisko/bin/python
cat > usluga.py <<'EOF'
import ctypes, time
ctypes.CDLL(None).prctl(0x59616D61, ctypes.c_ulong(-1), 0, 0, 0)
dane = []
for _ in range(60):
    dane.append(bytearray(1024 * 1024)); time.sleep(0.05)
EOF
"$M" usluga.py & PID=$!
sleep 0.5
memray attach -o usluga.bin --duration 1 "$PID" 2>/dev/null; wait "$PID"
memray stats usluga.bin | grep -A1 'Peak memory'
# oczekiwane: Peak memory usage
```

`attach` wstrzykuje memray do procesu przez debuger, więc działa tylko, gdy: proces pozwolił się
śledzić (`prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY)` — przy `ptrace_scope = 1` inaczej `Failed to
attach a debugger`) i proces działa na interpreterze z zainstalowanym memray. `--duration` kończy
śledzenie po zadanym czasie, `memray detach PID` wcześniej.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Output file … already exists` (kod 1) | memray chroni wyniki | nowa nazwa `-o` albo `-f` |
| `memray tree` nie kończy się, rdzeń 100% | interfejs pełnoekranowy bez terminala | `summary`, `stats`, `table --no-web` |
| raport HTML pusty u odbiorcy | skrypty z CDN, brak internetu | `--no-web` |
| `ModuleNotFoundError` w profilowanym skrypcie | skrypt działa na Pythonie środowiska memray | `PYTHONPATH` z site-packages projektu (3.13) albo memray w `.venv` projektu |
| `No module named memray` | `python -m memray` z innego środowiska | polecenie `memray` albo `…/kod/memray/srodowisko/bin/python -m memray` |
| `Failed to attach a debugger to the process` | `ptrace_scope = 1` | uruchamiaj przez `memray run`; usługa: `prctl` z przepisu 6 |
| plik `.bin` ma setki MB | długi program, `--native` | `--aggregate` (tylko statystyki), krótszy przebieg, plik w `$TMPDIR` |
| szczyt w `stats` mniejszy niż RSS w `top` | memray liczy pamięć przydzieloną przez alokatory, nie strony procesu ani bibliotek | do RSS całego procesu `/usr/bin/time -v` |

## 6. Pliki paczki

Paczka składa się z tego pliku; przepisy tworzą dane wejściowe same.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `memray` · danaco-id-0783 · plik `SKILL.md`

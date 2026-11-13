---
name: flamegraph
description: "flamegraph 0.6.14 (flamegraph-rs) nagrywa profil CPU dowolnego polecenia albo procesu przez perf i rysuje interaktywny wykres płomieniowy SVG; czyta też gotowy perf.data (--perfdata), zapisuje foldowane stosy (--post-process), ma wykres odwrócony, flame chart, tytuły i palety. Na tym serwerze nagrywanie wymaga konta root (perf_event_paranoid=4), a wykres z gotowego perf.data działa bez uprawnień. Używaj, gdy pada „wykres płomieniowy”, „flame graph”, „gdzie program spędza czas”, „profil perf jako SVG”. Projekt Rust przez cargo to cargo-flamegraph, bez roota valgrind callgrind, JVM asprof."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0704
  program: flamegraph
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.6.14"
---

# flamegraph

Nakładka na `perf`: uruchamia `perf record` (domyślnie 997 Hz z wywołaniami w trybie DWARF),
potem `perf script`, zwija stosy i rysuje SVG. Szerokość ramki to udział próbek, wysokość — głębokość
wywołań; najszersze ramki u góry to funkcje, które naprawdę liczą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `flamegraph` → nakładka → `kod/cargo-narzedzia/program/bin/flamegraph` |
| wersja | `flamegraph 0.6.14` |
| jądro | `perf_event_paranoid=4` — zwykłe konto: `Failure to open any events for recording` |
| konto `danaco-official` | `sudo /danaco-nexus/danaco-programs/bin/flamegraph …` nagrywa; pliki wynikowe należą do roota |
| bez uprawnień | `flamegraph --perfdata perf.data` rysuje SVG z gotowego nagrania |

Kiedy co innego: projekt Rust budowany przez cargo — `cargo-flamegraph`; profil bez roota —
`valgrind --tool=callgrind`; profil w formacie Firefox Profiler — `samply`; JVM — `asprof`;
Python — `py-spy`; pamięć — `heaptrack`.

## Zasady pracy

1. Sprawdź `cat /proc/sys/kernel/perf_event_paranoid`; przy wartości > 1 nagrywa tylko root.
2. `sudo` nie widzi nakładek po nazwie (`secure_path`) — pisz pełną ścieżkę
   `sudo /danaco-nexus/danaco-programs/bin/flamegraph`, a po nagraniu oddaj pliki:
   `sudo chown "$USER": flamegraph.svg perf.data`.
3. Domyślne nagrywanie DWARF daje duże `perf.data` (program 3 s — 104 MB). Przy kodzie z ramkami
   (`-fno-omit-frame-pointer`) użyj `-c 'record -F 199 -g'`: 70 kB i te same funkcje.
4. Nazwy funkcji wymagają symboli (`-g`). Jednoliterowe nazwy funkcji C (`a`, `b`) perf demangluje
   jak typy C++ (`signed char`, `bool`) — w prawdziwym kodzie to rzadkie, w próbach używaj
   opisowych nazw.
5. `perf.data` jest powiązany z plikiem binarnym przez build-id: po przebudowie programu stary
   `perf.data` pokaże `[unknown]`.
6. Program zakończony sygnałem (np. SIGSEGV) daje `failed to sample program` bez SVG.

## Przepisy

### Diagnoza blokady nagrywania

```bash przepis
flamegraph --version
cat /proc/sys/kernel/perf_event_paranoid
flamegraph -o x.svg -- true > log.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'Failure to open any events for recording' log.txt
# oczekiwane: flamegraph 0.6.14
# oczekiwane: kod=1
# oczekiwane: Failure to open any events for recording
```

### Wykres z gotowego perf.data

```bash przepis
flamegraph --perfdata "$SKILL_DIR/assets/perf.data" --title "Profil obciążenia" -o wykres.svg > /dev/null 2>&1
grep -o '<title>s[^<]*</title>' wykres.svg
grep -c 'Profil obciążenia' wykres.svg
# oczekiwane: <title>suma_polowek (
# oczekiwane: <title>szereg_harmoniczny (
# oczekiwane: 1
```

`assets/perf.data` nagrano jako root z `assets/obciazenie` (`-c 'record -F 199 -g'`); obie funkcje
dzielą czas mniej więcej po połowie.

### Foldowane stosy i ranking bez przeglądarki

```bash przepis
flamegraph --perfdata "$SKILL_DIR/assets/perf.data" --post-process 'tee stosy.txt' -o w.svg > /dev/null 2>&1
grep -m1 -o 'main;suma_polowek' stosy.txt
bash "$SKILL_DIR/scripts/ranking-stosow.sh" stosy.txt 2
# oczekiwane: main;suma_polowek
# oczekiwane: szereg_harmoniczny
# oczekiwane: suma_polowek
```

`--post-process` dostaje foldowane stosy na standardowe wejście; `tee` zapisuje je do pliku i oddaje
dalej bez zmian. Ranking liczy czas własny funkcji (ostatnia ramka stosu).

### Wykres odwrócony i flame chart

```bash przepis
flamegraph --perfdata "$SKILL_DIR/assets/perf.data" --reverse --deterministic -o odwrocony.svg > /dev/null 2>&1
flamegraph --perfdata "$SKILL_DIR/assets/perf.data" --flamechart -o chart.svg > /dev/null 2>&1
ls odwrocony.svg chart.svg
# oczekiwane: odwrocony.svg
# oczekiwane: chart.svg
```

`--reverse` układa stosy od funkcji liściowych (kto woła gorącą funkcję), `--flamechart` zachowuje oś
czasu zamiast scalać stosy, `--deterministic` utrzymuje kolory między przebiegami (porównania
przed i po).

### Nagranie przez konto `danaco-official`

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4); sprawdzone ręcznie 10.10.2026 — 313 próbek, 35 kB perf.data
gcc -O1 -g -fno-inline -fno-omit-frame-pointer -o obciazenie "$SKILL_DIR/assets/obciazenie.c"
sudo /danaco-nexus/danaco-programs/bin/flamegraph -c 'record -F 199 -g' -o profil.svg -- ./obciazenie
sudo chown "$USER": profil.svg perf.data
```

Działający proces: `sudo /danaco-nexus/danaco-programs/bin/flamegraph -p PID -o profil.svg`
(Ctrl+C albo zakończenie procesu kończy nagranie).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failure to open any events for recording` | `perf_event_paranoid=4` | konto `danaco-official` przez `sudo` albo `valgrind --tool=callgrind` |
| `sudo: flamegraph: command not found` | `secure_path` sudo | pełna ścieżka `bin/flamegraph` |
| `rm` nie usuwa `perf.data` | plik roota po `sudo` | `sudo chown "$USER": perf.data flamegraph.svg` |
| `perf.data` ma setki MB | domyślny tryb DWARF | `-c 'record -F 199 -g'` i `-fno-omit-frame-pointer` |
| ramki `signed char`, `bool` | jednoliterowe nazwy funkcji C demanglowane jak C++ | opisowe nazwy funkcji |
| same `[unknown]` | brak symboli albo przebudowana binarka | `-g`, nagranie na tej samej binarce |
| `failed to sample program` | program zakończył się sygnałem | profiluj poprawny przebieg |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/ranking-stosow.sh` | gdy trzeba odczytać profil bez przeglądarki: ranking funkcji z foldowanych stosów |
| `assets/perf.data` | gdy chcesz sprawdzić `--perfdata`, opcje wykresu albo skrypt rankingu na znanym nagraniu |
| `assets/obciazenie`, `assets/obciazenie.c` | program, z którego nagrano `perf.data` (binarka musi zostać ta sama, bo `perf` szuka jej po build-id) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flamegraph` · danaco-id-0704 · plik `SKILL.md`

---
name: perf
description: "Profiler systemowy Linuksa (perf 7.0.14) dla programów w każdym języku: próbkowanie CPU ze stosem (perf record -g, perf report), liczniki sprzętowe cykli, instrukcji i chybień pamięci podręcznej (perf stat), profil na żywo całego systemu (perf top), dane do wykresu płomieniowego (perf script), testy mikroobciążeniowe (perf bench). Używaj, gdy trzeba znaleźć funkcję, która zjada CPU w programie natywnym albo w jądrze, porównać liczniki dwóch wersji programu lub zmierzyć IPC. Na danaco-nexus perf_event_paranoid=4: profilowanie wymaga sudo (konto admin); bez sudo działają tylko perf list i perf bench."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; record, stat, top i trace tylko z sudo (perf_event_paranoid=4); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0812
  program: perf
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "7.0.14"
---

# perf — profil CPU i liczniki sprzętowe

## Uprawnienia na danaco-nexus

`/proc/sys/kernel/perf_event_paranoid` = 4, najbardziej restrykcyjny poziom. Bez sudo `perf stat`,
`perf record` i `perf top` kończą się komunikatem „No supported events found. Access to performance
monitoring and observability operations is limited”. To polityka serwera, nie błąd instalacji: nie
próbuj innych zdarzeń `-e`. Profilowanie wykonuje konto admin przez `sudo perf …`. Bez sudo działają
`perf list`, `perf bench` i `perf --version`.

Plik `perf.data` zapisany przez roota ma prawa 600 i należy do roota. Czytaj go `sudo perf report`
albo zmień właściciela (`sudo chown "$USER" perf.data`).

## Kiedy `perf`, a kiedy inny program

| Pytanie | Program |
|---|---|
| która funkcja programu natywnego (C, C++, Rust, Go) zjada CPU | `sudo perf record -g`, `perf report` |
| cykle, instrukcje, IPC, chybienia pamięci podręcznej | `sudo perf stat -e cycles,instructions,cache-misses` |
| profil bez sudo, kosztem dużego spowolnienia | `valgrind --tool=callgrind` |
| profil Pythona | `py-spy` |
| czas i szczytowa pamięć programu | `/usr/bin/time -v` |
| porównanie czasu dwóch poleceń | `hyperfine` |
| opóźnienia planisty i blokowanie poza CPU | `runqlat-bpfcc`, `offcputime-bpfcc` |

## Polecenia

| Polecenie | Do czego |
|---|---|
| `perf stat -e zdarzenia program` | liczniki dla jednego uruchomienia |
| `perf record -g -o perf.data program` | próbkowanie ze stosem (`--call-graph dwarf` dla kodu bez wskaźnika ramki) |
| `perf report -i perf.data --stdio` | raport tekstowy, sortowanie `--sort comm,dso,sym` |
| `perf script -i perf.data` | surowe próbki do wykresu płomieniowego |
| `perf top -g` | profil całego systemu na żywo (sudo, tylko w terminalu) |
| `perf list sw`, `perf list hw` | dostępne zdarzenia |
| `perf bench mem memcpy`, `perf bench sched pipe` | testy mikroobciążeniowe bez uprawnień |

## Przepisy

### Przepis 1. Wersja i poziom uprawnień

```bash przepis
perf --version
echo "paranoid=$(cat /proc/sys/kernel/perf_event_paranoid)"
# oczekiwane: perf version 7.0
# oczekiwane: paranoid=4
```

### Przepis 2. Zdarzenia programowe dostępne w jądrze

```bash przepis
perf list sw 2>&1 | grep -E '^ +(context-switches|page-faults|cpu-migrations)' | head -3
# oczekiwane: context-switches
```

### Przepis 3. Przepustowość kopiowania pamięci (bez sudo)

```bash przepis
perf bench mem memcpy -s 64MB -l 3 2>&1 | grep -E 'GB/sec|MB/sec'
# oczekiwane: B/sec
```

### Przepis 4. Opóźnienie komunikacji między procesami (bez sudo)

```bash przepis
perf bench sched pipe -l 20000 2>&1 | grep -E 'usecs/op'
# oczekiwane: usecs/op
```

### Przepis 5. Liczniki sprzętowe programu

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4)
sudo perf stat -e task-clock,cycles,instructions,cache-misses -- ./program
```

Sprawdzone 10.10.2026 dla `true`: 0,38 ms task-clock, 1,77 mln cykli, 0,76 mln instrukcji. IPC
(instrukcje na cykl) poniżej 1 przy kodzie obliczeniowym sugeruje czekanie na pamięć.

### Przepis 6. Profil ze stosem i raport tekstowy

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4)
sudo perf record -g -o perf.data -- ./program
sudo perf report -i perf.data --stdio --sort dso,sym | head -40
```

Kod natywny buduj z `-fno-omit-frame-pointer`, inaczej stosy są urwane; alternatywa
`--call-graph dwarf` (duże pliki `perf.data`). Stosy Pythona, Javy i Node wymagają wsparcia JIT
(`python3 -X perf`, `node --perf-basic-prof`).

### Przepis 7. Profil działającej usługi przez 30 sekund

```bash przepis-bez-uruchomienia
# powód: wymaga sudo i działającej usługi
sudo perf record -g -p PID -o usluga.data -- sleep 30
sudo perf report -i usluga.data --stdio | head -60
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Access to performance monitoring … is limited” | `perf_event_paranoid=4` | `sudo perf …` albo `valgrind --tool=callgrind` |
| raport pełen adresów `[unknown]` | brak symboli albo urwane stosy | pakiety z symbolami, `-fno-omit-frame-pointer`, `--call-graph dwarf` |
| `perf report` odmawia odczytu | `perf.data` należy do roota | `sudo perf report`, `chown` |
| profil Pythona pokazuje tylko interpreter | brak wsparcia JIT | `python3 -X perf` albo `py-spy` |
| wyniki skaczą między uruchomieniami | inne zadania na 32 wątkach serwera | kilka powtórzeń, `perf stat -r 5` |

## Powiązane programy

`valgrind` (callgrind bez sudo), `py-spy` (Python), `hyperfine` (czas poleceń), `bpftrace`
(własne sondy), `offcputime-bpfcc` i `runqlat-bpfcc` (czas poza CPU), `strace` (wywołania systemowe),
`turbostat` (częstotliwości i stany C rdzeni).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `SKILL.md`

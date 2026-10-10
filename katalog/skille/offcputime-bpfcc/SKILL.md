---
name: offcputime-bpfcc
description: "offcputime-bpfcc (libbpf-tools z bcc 0.35.0, eBPF CO-RE): sumuje czas, który wątki spędzają poza procesorem (blokady, oczekiwanie na dysk i sieć, sen), według stosów wywołań jądra i programu, dla wybranych procesów (-p), wątków (-t), tylko wątków użytkownika (-u) albo jądra (-k), z progiem czasu blokady (-m, -M). Skrypt paczki liczy czas oczekiwania na proces i zwija stosy do formatu wykresu płomieniowego. Sięgaj po ten skill przy zleceniach: dlaczego proces jest wolny, choć nie zużywa procesora, na czym czeka usługa, gdzie wątki stoją na blokadach albo na I/O, wykres płomieniowy czasu oczekiwania."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie offcputime-bpfcc (nakładka wywołuje sudo -n); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1239
  program: offcputime-bpfcc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "bcc 0.35.0 libbpf-tools"
---

# offcputime-bpfcc — gdzie wątki czekają poza procesorem

Program mierzy w jądrze, ile czasu wątek był wywłaszczony albo uśpiony między zejściem z procesora
a powrotem, i sumuje ten czas według stosu wywołań w chwili zejścia. Odpowiada na pytanie „na co
czeka proces, który jest wolny, a nie zużywa procesora”.

Najważniejsza wiedza:

- `offcputime-bpfcc` na danaco-nexus to nakładka na binarkę CO-RE `diagnostyka/bcc-libbpf/bin/offcputime`
  (bcc 0.35.0); wersja Pythona z `/usr/sbin` nie kompiluje się na jądrze 7.0. Uruchamiaj bez `sudo`.
- Ta wersja **nie ma opcji `-f`** (format zwinięty). Wykres płomieniowy robisz skryptem
  `scripts/podsumuj-offcpu.py --zwin`.
- Na danaco-nexus `kernel.kptr_restrict = 2`: adresy jądra są ukryte nawet przed rootem, więc ramki
  jądra mają fałszywą nazwę (np. `zxe_hw_cache_event_ids` w każdym wierszu). Ramki programów bywają
  `[Missed User Stack]` (programy bez wskaźników ramek, JIT). Wiarygodna część wyniku to proces, PID
  i suma czasu; stosy jądra wymagają zmiany `kptr_restrict`, o której decyduje właściciel.
- Czas zapisuje się w chwili powrotu wątku na procesor: wątek śpiący przez cały pomiar nie pojawi się.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| co zużywa procesor (profil on-CPU) | `perf record -g`, `perf top` |
| ile wątki czekają w kolejce na procesor | `runqlat-bpfcc` |
| wywołania systemowe i ich czas w jednym procesie | `strace -c -f -p PID` |
| opóźnienia dysku | `biolatency-bpfcc`, `biosnoop-bpfcc` |
| zdarzenia planisty z osią czasu | `trace-cmd record -e sched` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `CZAS` | ostatni argument: czas pomiaru w sekundach |
| `-p PID[,PID]` | tylko te procesy |
| `-t TID[,TID]` | tylko te wątki |
| `-u` / `-k` | tylko wątki użytkownika / tylko wątki jądra |
| `-m US` / `-M US` | tylko blokady dłuższe / krótsze niż podana liczba mikrosekund |
| `--state N` | maska stanu wątku (2 = `TASK_UNINTERRUPTIBLE`, czyli czekanie na I/O) |
| `--perf-max-stack-depth`, `--stack-storage-size` | głębokość stosu (127), liczba różnych stosów (1024) |

## 3. Szybki start

```bash
offcputime-bpfcc -p "$(pgrep -o postgres)" -m 1000 10 > "$TMPDIR/offcpu.txt"
python3 $SKILL_DIR/scripts/podsumuj-offcpu.py "$TMPDIR/offcpu.txt"
python3 $SKILL_DIR/scripts/podsumuj-offcpu.py --zwin "$TMPDIR/offcpu.txt" > "$TMPDIR/offcpu.folded"
```

Pierwsze: 10 s pomiaru jednego procesu, tylko blokady powyżej 1 ms. Drugie: suma czasu poza
procesorem na proces. Trzecie: format zwinięty dla `flamegraph` (`inferno-flamegraph`).

## 4. Odczyt wyniku

```text
Tracing off-CPU time (us) of all threads for 2 secs.
    zxe_hw_cache_event_ids
    -                VM Thread        (2257263)
        1233462
```

Blok to ramki stosu (od najgłębszej), wiersz `-  nazwa (PID)` i suma czasu w mikrosekundach. Wiele
bloków tego samego procesu sumuje się; suma większa niż czas pomiaru oznacza wiele wątków.

## 5. Przepisy

### Przepis 1: wersja i brak opcji -f

```bash przepis
offcputime-bpfcc -V
(offcputime-bpfcc -f 1 2>&1 || true) | grep -o "invalid option -- 'f'"
# oczekiwane: offcputime 0.1
# oczekiwane: invalid option -- 'f'
```

### Przepis 2: krótki pomiar wątków użytkownika

```bash przepis
offcputime-bpfcc -u -m 100000 2 > wynik.txt 2>/dev/null
head -1 wynik.txt
python3 $SKILL_DIR/scripts/podsumuj-offcpu.py wynik.txt | head -1
# oczekiwane: Tracing off-CPU time (us)
# oczekiwane: razem
```

### Przepis 3: suma na proces i format zwinięty z pliku wzorcowego

```bash przepis
python3 $SKILL_DIR/scripts/podsumuj-offcpu.py $SKILL_DIR/assets/przyklad-offcpu.txt
python3 $SKILL_DIR/scripts/podsumuj-offcpu.py --zwin $SKILL_DIR/assets/przyklad-offcpu.txt
# oczekiwane: sleep (100): 2000.0 ms
# oczekiwane: postgres (200): 2.0 ms
# oczekiwane: postgres;io_schedule;schedule 2000
```

### Przepis 4: ukryte adresy jądra

```bash przepis
cat /proc/sys/kernel/kptr_restrict
# oczekiwane: 2
```

## 6. Pułapki

1. `sudo offcputime-bpfcc` uruchamia niedziałającą wersję Pythona z `/usr/sbin` — pisz bez `sudo`.
2. Brak `-f`: wykres płomieniowy tylko przez skrypt `--zwin`.
3. Ramki jądra są fałszywe przy `kptr_restrict = 2`; nie wyciągaj z nich wniosków.
4. Bez `-p` i progu `-m` wynik całego serwera ma tysiące bloków; zawężaj do procesu i blokad powyżej
   1 ms.
5. Wątek uśpiony przez cały pomiar nie zostanie policzony — mierz dłużej niż typowy okres oczekiwania.
6. Sen bezczynnych wątków puli (np. czekających na zadania) to normalny czas poza procesorem — oceniaj
   wątki obsługujące żądania, nie wszystkie.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Usługa wolna, CPU niskie” | `-p PID -m 1000 10`, suma na proces, porównanie z `--state 2` (I/O) |
| „Czy czeka na dysk?” | `--state 2 -p PID 10`; duża suma potwierdź `biolatency-bpfcc` |
| „Wykres płomieniowy oczekiwania” | `--zwin` i `inferno-flamegraph` (albo `flamegraph.pl`) |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/podsumuj-offcpu.py](scripts/podsumuj-offcpu.py) | gdy chcesz sumę czasu poza procesorem na proces albo stosy zwinięte do wykresu płomieniowego |
| [assets/przyklad-offcpu.txt](assets/przyklad-offcpu.txt) | gdy potrzebujesz małego wyniku wzorcowego do sprawdzenia skryptu bez roota |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `offcputime-bpfcc` · danaco-id-1239 · plik `SKILL.md`

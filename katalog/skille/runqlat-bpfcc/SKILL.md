---
name: runqlat-bpfcc
description: "runqlat-bpfcc (libbpf-tools z bcc 0.35.0, eBPF CO-RE): histogram czasu, przez jaki wątki gotowe do pracy czekają w kolejce planisty na procesor, w mikro- albo milisekundach (-m), dla całego systemu, jednego procesu (-p), osobno dla procesów (-P), wątków (-L) albo przestrzeni PID (--pidnss), z przedziałami czasu (interval count). Mierzy przeciążenie procesora lepiej niż load average. Nakładka sama podnosi uprawnienia przez sudo. Sięgaj po ten skill przy zleceniach: czy procesy czekają na CPU, usługi odpowiadają wolno przy wysokim obciążeniu, wpływ renderów, modeli AI i zadań wsadowych na usługi, czy pomaga nice."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie runqlat-bpfcc (nakładka wywołuje sudo -n); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1238
  program: runqlat-bpfcc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "bcc 0.35.0 libbpf-tools"
---

# runqlat-bpfcc — oczekiwanie w kolejce na procesor

Program mierzy w jądrze czas od wybudzenia wątku (gotowy do pracy) do chwili, gdy planista
rzeczywiście uruchomi go na procesorze, i wypisuje histogram. Duże wartości oznaczają, że procesorów
brakuje: usługi czekają, nawet jeśli każda z osobna zużywa niewiele.

Najważniejsza wiedza:

- `runqlat-bpfcc` na danaco-nexus to nakładka na binarkę CO-RE `diagnostyka/bcc-libbpf/bin/runqlat`
  (bcc 0.35.0). Wersja Pythona z `/usr/sbin/runqlat-bpfcc` nie działa na jądrze 7.0 (brak funkcji
  `ttwu_do_wakeup` do podpięcia kprobe), a `sudo runqlat-bpfcc` trafia na nią. Uruchamiaj bez `sudo`.
- Zawsze `interval count`, np. `-m 5 1`.
- Na danaco-nexus 10.10.2026 przy load average ok. 80 na 32 wątkach ok. 90% wybudzeń czekało poniżej
  2 ms, ale kilkaset na sekundę czekało 16–31 ms — to opóźnienie widoczne w czasie odpowiedzi usług.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| kto zużywa procesor | `top -b -n 1`, `pidstat -u`, `ps --sort=-%cpu` |
| obciążenie w czasie (historia) | `sar -u`, `sar -q` |
| na co czeka wolny proces poza CPU | `offcputime-bpfcc` |
| przełączenia kontekstu i migracje w czasie | `trace-cmd record -e sched`, `perf sched` |
| częstotliwość i moc rdzeni | `turbostat`, `cpupower` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `interval count` | przedział w sekundach i liczba przedziałów |
| `-m` | milisekundy (domyślnie mikrosekundy) |
| `-p PID` | tylko jeden proces |
| `-P` / `-L` | osobny histogram dla każdego procesu / wątku |
| `--pidnss` | osobno dla przestrzeni PID (kontenery) |
| `-T` | znacznik czasu przy przedziale |
| `-c ŚCIEŻKA` | tylko grupa cgroup |

## 3. Szybki start

```bash
runqlat-bpfcc -m 5 1 > "$TMPDIR/runqlat.txt"
python3 $SKILL_DIR/scripts/podsumuj-kolejke.py --prog-ms 4 "$TMPDIR/runqlat.txt"
runqlat-bpfcc -m -p "$(pgrep -o postgres)" 10 1
```

Pierwsze dwa: pięć sekund całego systemu i odsetek wybudzeń czekających 4 ms i dłużej. Trzecie: jeden
proces przez 10 s.

## 4. Odczyt wyniku

```text
     msecs               : count    distribution
         0 -> 1          : 109837   |****************************************|
         2 -> 3          : 8755     |***                                     |
        16 -> 31         : 472      |                                        |
```

Ocena: przy procesorach z zapasem prawie wszystko leży w `0 -> 1` w milisekundach (w mikrosekundach
w przedziałach do kilkudziesięciu µs). Przedziały od kilku milisekund wzwyż oznaczają przeciążenie;
pomoże obniżenie priorytetu zadań wsadowych (`nice -n 10`), ograniczenie wątków (`OMP_NUM_THREADS`)
albo przeniesienie pracy w czasie.

## 5. Przepisy

### Przepis 1: wersja i pomoc

```bash przepis
runqlat-bpfcc -V
runqlat-bpfcc --help | grep -E -- '-P, --pids'
# oczekiwane: runqlat 0.1
# oczekiwane: Print a histogram per process ID
```

### Przepis 2: jedna sekunda w milisekundach z podsumowaniem

```bash przepis
runqlat-bpfcc -m 1 1 > wynik.txt
python3 $SKILL_DIR/scripts/podsumuj-kolejke.py --prog-ms 4 wynik.txt
# oczekiwane: wybudzeń
# oczekiwane: od 4 ms
```

### Przepis 3: podsumowanie histogramu zapisanego wcześniej

```bash przepis
cat > zapis.txt <<'TXT'
     msecs               : count    distribution
         0 -> 1          : 900      |****************************************|
         2 -> 3          : 60       |***                                     |
         4 -> 7          : 30       |*                                       |
         8 -> 15         : 10       |                                        |
TXT
python3 $SKILL_DIR/scripts/podsumuj-kolejke.py --prog-ms 4 zapis.txt
# oczekiwane: wszystkie: 1000 wybudzeń, od 4 ms: 40 (4.00%), 99. percentyl w przedziale 4 -> 7 ms
```

### Przepis 4: osobno dla procesów

```bash przepis
runqlat-bpfcc -m -P 1 1 > procesy.txt
grep -m1 -o '^pid = ' procesy.txt
# oczekiwane: pid = 
```

## 6. Pułapki

1. `sudo runqlat-bpfcc` uruchamia niedziałającą wersję Pythona z `/usr/sbin` — pisz bez `sudo`.
2. Bez `interval count` program działa do Ctrl-C.
3. `-P` na zajętym serwerze wypisuje setki histogramów; zawężaj `-p PID` albo filtruj wynik.
4. Wynik zależy od chwili: przy 28 agentach pracujących równolegle podawaj w raporcie load average
   (`cat /proc/loadavg`) z chwili pomiaru i powtarzaj pomiar.
5. Sam pomiar dodaje niewielki narzut na każde przełączenie kontekstu — nie zostawiaj go na godziny.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Usługi wolne, load wysoki” | `-m 5 1`, odsetek od 4 ms; potem `top -b -n 1` dla winnych |
| „Czy nice pomaga?” | `-m -p PID_usługi 10 1` przed i po obniżeniu priorytetu zadań wsadowych |
| „Który proces czeka najdłużej?” | `-m -P 5 1` i przegląd histogramów z ogonem |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/podsumuj-kolejke.py](scripts/podsumuj-kolejke.py) | gdy chcesz z histogramu policzyć odsetek wybudzeń powyżej progu i przedział 99. percentyla |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `runqlat-bpfcc` · danaco-id-1238 · plik `SKILL.md`

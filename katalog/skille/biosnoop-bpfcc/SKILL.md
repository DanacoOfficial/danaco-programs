---
name: biosnoop-bpfcc
description: "biosnoop-bpfcc (libbpf-tools z bcc 0.35.0, eBPF CO-RE): wypisuje na żywo każdą operację dyskową z procesem, PID, dyskiem, typem (R, W, RM, WS), sektorem, rozmiarem i czasem wykonania, opcjonalnie z czasem w kolejce (-Q) i tylko powyżej progu (-m MS), dla jednego dysku (-d) albo grupy cgroup (-c); ostatni argument to czas śledzenia w sekundach. Nakładka sama podnosi uprawnienia przez sudo. Sięgaj po ten skill przy zleceniach: który proces obciąża dysk, skąd biorą się pojedyncze bardzo wolne operacje, jaki jest wzorzec zapisu programu, kto pisze po dysku w nocy, ile bajtów zapisał proces."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie biosnoop-bpfcc (nakładka wywołuje sudo -n); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1235
  program: biosnoop-bpfcc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "bcc 0.35.0 libbpf-tools"
---

# biosnoop-bpfcc — każda operacja dyskowa z procesem

Program śledzi w jądrze operacje blokowe i dla każdej wypisuje wiersz: czas od startu, proces, PID,
dysk, typ, sektor, bajty i opóźnienie. Odpowiada na pytanie „kto i jak używa dysku” oraz „która
konkretna operacja trwała długo”.

Najważniejsza wiedza:

- `biosnoop-bpfcc` na danaco-nexus to nakładka na binarkę CO-RE `diagnostyka/bcc-libbpf/bin/biosnoop`
  (bcc 0.35.0). Wersja Pythona z `/usr/sbin/biosnoop-bpfcc` nie kompiluje się na jądrze 7.0, a
  `sudo biosnoop-bpfcc` trafia właśnie na nią przez `secure_path`. Uruchamiaj bez `sudo` — nakładka
  sama wywołuje `sudo -n`.
- Na zajętym serwerze program wypisuje setki wierszy na sekundę: zawsze podawaj czas (ostatni argument,
  np. `5`) i najlepiej próg `-m MS` albo dysk `-d`.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| rozkład opóźnień bez szczegółów | `biolatency-bpfcc` |
| I/O na proces w sumie, na żywo | `iotop-c`, `pidstat -d` |
| obciążenie dysków w czasie | `sar -d` |
| które pliki otwiera proces | `lsof`, `strace -e trace=file` |
| zdrowie dysku | `smartctl`, `nvme` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `CZAS` | ostatni argument: czas śledzenia w sekundach |
| `-Q` | dodatkowa kolumna `QUE(ms)`: czas w kolejce systemu |
| `-m MS` | tylko operacje dłuższe niż `MS` milisekund |
| `-d DYSK` | tylko jeden dysk |
| `-t` | znacznik czasu zamiast czasu względnego |
| `-c ŚCIEŻKA` | tylko procesy z grupy cgroup |
| `-V`, `--help` | wersja, pomoc |

## 3. Szybki start

```bash
biosnoop-bpfcc -m 10 30
biosnoop-bpfcc -Q 5 > "$TMPDIR/bio.txt"; python3 $SKILL_DIR/scripts/podsumuj-procesy.py "$TMPDIR/bio.txt"
```

Pierwsze: przez 30 s tylko operacje dłuższe niż 10 ms. Drugie: 5 s pełnego śledzenia i ranking procesów
(liczba operacji, bajty, najdłuższa operacja).

## 4. Odczyt wyniku

```text
TIME(s)     COMM           PID     DISK    T    SECTOR     BYTES   QUE(ms) LAT(ms)
0.000000    ioq-5          2046920 nvme1n1 RM   1209136616 4096      0.000   0.060
```

| Kolumna | Znaczenie |
|---|---|
| `T` | `R` odczyt, `W` zapis, `RM` odczyt metadanych, `WS` zapis synchroniczny, `F` opróżnienie bufora |
| `COMM`, `PID` | proces, który zlecił operację w jądrze; zapis z pamięci podręcznej często przypada na wątki jądra (`kworker`, `jbd2`) |
| `QUE(ms)` | czas w kolejce (tylko z `-Q`) |
| `LAT(ms)` | czas od wysłania do urządzenia do zakończenia |

## 5. Przepisy

Przepisy uruchamiają nakładkę, która podnosi uprawnienia przez `sudo -n`.

### Przepis 1: wersja i pomoc

```bash przepis
biosnoop-bpfcc -V
biosnoop-bpfcc --help | grep -E -- '-m, --min'
# oczekiwane: biosnoop 0.1
# oczekiwane: Min latency to trace
```

### Przepis 2: dwie sekundy z kolejką

```bash przepis
biosnoop-bpfcc -Q 2 > wynik.txt
head -1 wynik.txt
# oczekiwane: QUE(ms) LAT(ms)
```

### Przepis 3: ranking procesów z zapisu

```bash przepis
cat > zapis.txt <<'TXT'
TIME(s)     COMM           PID     DISK    T    SECTOR     BYTES   LAT(ms)
0.000000    postgres       1200    nvme1n1 W    1209136616 8192      0.120
0.000495    postgres       1200    nvme0n1 W    896073440  8192      0.110
0.000174    jbd2/md2-8     612     nvme1n1 WS   410015728  4096     12.400
TXT
python3 $SKILL_DIR/scripts/podsumuj-procesy.py zapis.txt
# oczekiwane: postgres (1200): operacji 2, bajtów 16384, najdłuższa 0.120 ms
# oczekiwane: jbd2/md2-8 (612): operacji 1, bajtów 4096, najdłuższa 12.400 ms
```

### Przepis 4: tylko wolne operacje

```bash przepis
biosnoop-bpfcc -m 50 2 > wolne.txt
head -1 wolne.txt
# oczekiwane: LAT(ms)
```

## 6. Pułapki

1. `sudo biosnoop-bpfcc` uruchamia zepsutą wersję z `/usr/sbin` — pisz bez `sudo`.
2. Bez czasu na końcu program działa do Ctrl-C i zalewa wyjście.
3. Proces w `COMM` to zlecający w jądrze: zapisy buforowane aplikacji pojawiają się jako `kworker`
   albo `jbd2`. Proces aplikacji ustalisz przez `iotop-c` albo `pidstat -d`.
4. Operacje na macierzy `md` widać na urządzeniach składowych (`nvme0n1`, `nvme1n1`).
5. Nazwa procesu ma najwyżej 15 znaków (pole `comm` jądra).
6. Wynik wymaga roota i zawiera nazwy procesów innych kont — zapisuj go w `$TMPDIR`.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Kto mieli dyskiem?” | `biosnoop-bpfcc 10 > plik`, `podsumuj-procesy.py plik` |
| „Skąd pojedyncze skoki opóźnień?” | `biosnoop-bpfcc -Q -m 20 60`: duże `QUE` to kolejka w systemie, duże `LAT` przy małym `QUE` — urządzenie |
| „Czy baza robi zapisy synchroniczne?” | filtr typu `WS` w wyniku |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/podsumuj-procesy.py](scripts/podsumuj-procesy.py) | gdy chcesz z wyniku policzyć dla każdego procesu liczbę operacji, bajty i najdłuższą operację |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `biosnoop-bpfcc` · danaco-id-1235 · plik `SKILL.md`

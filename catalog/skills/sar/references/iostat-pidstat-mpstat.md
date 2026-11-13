---
skill: sar
danaco-id: danaco-id-1202
program: sar
plik: references/iostat-pidstat-mpstat.md
temat: "Pomiary na żywo aliasami pakietu sysstat: iostat -x (dyski), pidstat (procesy), mpstat (rdzenie)"
---

# `iostat`, `pidstat` i `mpstat` — pomiary na żywo

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy problem trwa teraz i trzeba wskazać dysk, proces albo rdzeń: `iostat -x`
mierzy wykorzystanie i opóźnienia urządzeń, `pidstat` przypisuje CPU, dysk i pamięć do procesów,
`mpstat` pokazuje rozkład pracy na rdzenie. Wszystkie pochodzą z sysstat 12.7.7, tak jak `sar`.

## Spis treści

1. `iostat` — dyski
2. `pidstat` — procesy
3. `mpstat` — rdzenie i przerwania
4. Wyjście JSON
5. Uprawnienia i danaco-kvm-gra2

## 1. `iostat` — dyski

| Opcja | Znaczenie |
|---|---|
| `-d` | tylko urządzenia (bez raportu CPU) |
| `-x` | statystyki rozszerzone (`r_await`, `w_await`, `aqu-sz`, `%util`) |
| `-y` | pomiń pierwszy raport (średnia od startu systemu) |
| `-z` | pomiń urządzenia bez ruchu |
| `-m` / `-k` | MB/s albo kB/s |
| `-p ALL` | także partycje |
| `-t` | znacznik czasu przy każdym raporcie |
| `-N` | nazwy urządzeń mapowania (LVM, `dm-*`) |
| `--human` | jednostki dobierane automatycznie (do oglądania) |
| `-o JSON` | wynik JSON |
| `INTERWAŁ LICZBA` | np. `1 5` — 5 raportów co sekundę |

Typowe wywołanie: `LC_ALL=C iostat -dxyz 1 5 nvme0n1 nvme1n1`.

Kolumny rozszerzone (sprawdzone na danaco-nexus):

| Kolumna | Znaczenie |
|---|---|
| `r/s`, `w/s`, `d/s`, `f/s` | odczyty, zapisy, discard, flush na sekundę |
| `rkB/s`, `wkB/s` | przepływność |
| `rrqm/s`, `%rrqm` | scalone żądania odczytu |
| `r_await`, `w_await` | średni czas odczytu i zapisu w ms |
| `rareq-sz`, `wareq-sz` | średni rozmiar żądania w KiB |
| `aqu-sz` | średnia kolejka |
| `%util` | odsetek czasu z aktywnym żądaniem |

Dla NVMe ważne są `r_await`, `w_await` i `aqu-sz`. Zmierzone 09.10.2026 na danaco-nexus:
`nvme0n1` `r_await` 0,11 ms, `w_await` 1,44 ms przy `%util` 1,12 — stan spokojny. Opóźnienie zapisu
rzędu kilkunastu ms przy małej kolejce wskazuje na flush (`f_await`) albo na zużycie nośnika — wtedy
`smartctl` i `nvme smart-log`.

Pierwszy raport bez `-y` to średnia od uruchomienia systemu. Do oceny „teraz” zawsze `-y` albo
odrzuć pierwszy raport.

## 2. `pidstat` — procesy

| Opcja | Raport |
|---|---|
| `-u` (domyślnie) | CPU procesu: `%usr %system %guest %wait %CPU CPU Command` |
| `-d` | dysk procesu: `kB_rd/s kB_wr/s kB_ccwr/s iodelay` |
| `-r` | pamięć: `minflt/s majflt/s VSZ RSS %MEM` |
| `-w` | przełączenia kontekstu: `cswch/s nvcswch/s` |
| `-t` | także wątki |
| `-p PID[,PID]` | wybrane procesy; `-p SELF`, `-p ALL` |
| `-C wzorzec` | procesy, których nazwa pasuje do wzorca |
| `-G nazwa` | procesy o danej nazwie (z wątkami przy `-t`) |
| `-U [użytkownik]` | nazwa użytkownika zamiast UID |
| `-l` | pełny wiersz polecenia |
| `-h` | wszystko w jednym wierszu na proces (wygodne do `awk`) |
| `-e program arg` | uruchom program i mierz tylko jego |

Przykłady:

```bash
LC_ALL=C pidstat -u 2 5 | sort -k8 -nr | head       # najwięcej CPU
LC_ALL=C pidstat -r -C postgres 5 1                  # pamięć procesów postgres
LC_ALL=C pidstat -u -t -p 1234 1 3                   # wątki procesu 1234
LC_ALL=C pidstat -l -U -u 1 1                        # pełne polecenia, nazwy kont
```

`%wait` to czas, w którym proces był gotowy, ale czekał na CPU — wysoki przy przeciążeniu. `iodelay`
w `-d` to opóźnienie bloków we/wy w taktach zegara: proces stojący na dysku.

`pidstat` pokazuje tylko procesy aktywne w przedziale. Proces bezczynny nie pojawi się w `-u`; użyj
`-p PID`.

## 3. `mpstat` — rdzenie i przerwania

| Opcja | Znaczenie |
|---|---|
| `-P ALL` | każdy rdzeń i wiersz `all` |
| `-P 0,1` | wybrane rdzenie |
| `-I SUM` / `-I CPU` / `-I ALL` | przerwania: suma, na rdzeń, programowe |
| `-N ALL` | węzły NUMA |
| `-u` | wykorzystanie CPU (domyślne) |
| `-o JSON` | wynik JSON |

Kolumny: `%usr %nice %sys %iowait %irq %soft %steal %guest %gnice %idle`. Jeden rdzeń z `%soft` bliskim
100 przy reszcie wolnej oznacza, że przerwania sieciowe obsługuje jeden rdzeń.

## 4. Wyjście JSON

`iostat -o JSON`, `mpstat -o JSON` i `pidstat -o JSON` dają JSON z liczbami z kropką, także w polskim
locale. Pole `date` jest jednak zapisane według locale (`09.10.2026`). Przykład:

```bash
iostat -dxy -o JSON 1 1 nvme0n1 | jq '.sysstat.hosts[0].statistics[0].disk[] | {disk_device, r_await, w_await, util}'
mpstat -P ALL -o JSON 1 1 | jq -r '.sysstat.hosts[0].statistics[0]["cpu-load"][] | select(.idle < 50) | .cpu'
```

## 5. Uprawnienia i danaco-kvm-gra2

| Polecenie | Bez roota | Z `sudo` |
|---|---|---|
| `iostat` | pełne dane | bez różnicy |
| `mpstat` | pełne dane | bez różnicy |
| `pidstat -u`, `-r`, `-w` | wszystkie procesy | bez różnicy |
| `pidstat -d` | tylko procesy własnego konta (zmierzone: 9 wierszy bez, 13 z `sudo`) | wszystkie procesy |

Na danaco-kvm-gra2 polecenia są w `/usr/bin` w tej samej wersji 12.7.7:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'LC_ALL=C iostat -dxyz 1 3'
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo LC_ALL=C pidstat -d 2 3'
```

danaco-kvm-gra2 nie ma urządzeń `dm-*`: `iostat` pokazuje tam `md3` (macierz RAID systemu) oraz dyski `nvme0n1` i
`nvme1n1`; `iostat -N` nie zmienia wyniku, bo nazwy mapowania urządzeń nie występują.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sar` · danaco-id-1202 · plik `references/iostat-pidstat-mpstat.md`

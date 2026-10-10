---
name: lsblk
description: "Drzewo urządzeń blokowych (util-linux 2.41.3): dyski NVMe, partycje, macierze RAID md, pliki loop maszyn wirtualnych i punkty montowania z rozmiarem, systemem plików i modelem dysku; wynik w JSON (-J) i w bajtach (-b). Używaj zawsze, gdy trzeba ustalić, jakie dyski i partycje ma serwer, na której macierzy RAID leży katalog, jaki to dysk (model, SSD czy HDD), albo przygotować dane o dyskach do skryptu lub raportu. Wolne miejsce pokazuje df, stan macierzy mdadm, zdrowie dysku smartctl i nvme."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, działa bez roota; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0299
  program: lsblk
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "util-linux 2.41.3"
---

# lsblk — dyski, partycje, RAID i montowania

## Układ dysków danaco-nexus (sprawdzone 10.10.2026)

Dwa dyski NVMe Samsung MZQL2960HCJR (894,3 GiB każdy). Partycje obu dysków tworzą macierze md:
`md1` RAID1 `/boot/efi`, `md2` RAID0 `/boot`, `md3` RAID0 `/` (30 GiB), `md5` RAID0 1,7 TiB
(`/danaco`, `/danaco-nexus` i bind mounty katalogów roota). Swap: `nvme0n1p4` i `nvme1n1p4` po 8 GiB.
Pliki `loop0`–`loop2` to dyski maszyn wirtualnych (android, linux, windows). RAID0 nie ma nadmiarowości:
awaria jednego dysku to utrata danych, więc zdrowie dysków (`smartctl`, `nvme`) ma tu pierwszorzędne
znaczenie.

## Kiedy `lsblk`, a kiedy inny program

| Pytanie | Program |
|---|---|
| jakie dyski, partycje, RAID i montowania | `lsblk` |
| wolne miejsce na systemie plików | `df -h` |
| na jakim systemie plików leży katalog | `findmnt -T katalog` (alias) |
| stan macierzy RAID, synchronizacja | `mdadm --detail`, `/proc/mdstat` |
| zdrowie dysku | `smartctl`, `nvme smart-log` |
| procesor, rdzenie, NUMA | `lscpu` (alias) |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS` | wybór kolumn (`lsblk -h` wypisuje wszystkie) |
| `-J` | JSON |
| `-b` | rozmiary w bajtach (do obliczeń) |
| `-d` | same dyski, bez partycji |
| `-n` | bez nagłówka |
| `-p` | pełne ścieżki `/dev/…` |
| `-s` | drzewo odwrócone: od urządzenia w górę do dysków |
| `-e 7` | pomiń urządzenia o numerze głównym 7 (loop) |

Kolumny warte uwagi: `ROTA` (1 = dysk obrotowy), `MODEL`, `SERIAL`, `MAJ:MIN` (numery z wyników
`biosnoop-bpfcc` i `iostat`), `DISC-GRAN` (obsługa TRIM).

## Przepisy

### Przepis 1. Drzewo dysków z systemami plików

```bash przepis
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS | head -20
# oczekiwane: NAME
# oczekiwane: disk
```

### Przepis 2. Same dyski fizyczne z modelem, bez urządzeń loop

```bash przepis
lsblk -d -n -e 7 -o NAME,ROTA,MODEL,SIZE
# oczekiwane: nvme
```

### Przepis 3. Rozmiary w bajtach z JSON do obliczeń

```bash przepis
LC_ALL=C lsblk -b -J -d -e 7 -o NAME,SIZE | python3 -c "import json, sys
d = json.load(sys.stdin)['blockdevices']
print('dyski=%d razem-GiB=%.0f' % (len(d), sum(int(x['size']) for x in d) / 2**30))"
# oczekiwane: dyski=
```

Bez `-b` rozmiar w JSON jest tekstem zależnym od lokalizacji (`894,3G`).

### Przepis 4. Na której macierzy i których dyskach leży katalog

```bash przepis
zr=$(findmnt -T "$PWD" -no SOURCE)
echo "zrodlo=$zr"
lsblk -s -n -o NAME,TYPE "$zr" | head -6
# oczekiwane: zrodlo=/dev/
```

`-s` odwraca drzewo: od macierzy `md5` w dół do partycji obu dysków NVMe.

### Przepis 5. Typy urządzeń w systemie

```bash przepis
lsblk -n -o TYPE | sort | uniq -c
# oczekiwane: disk
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| rozmiar `894,3G` nie daje się policzyć | tekst zależny od lokalizacji | `-b`, `LC_ALL=C` |
| ten sam katalog pod wieloma montowaniami | bind mounty (`/danaco` i `/danaco-nexus`) | `findmnt -T` |
| pusty `MODEL` albo `SERIAL` | urządzenia wirtualne albo brak uprawnień | `smartctl -i`, `nvme id-ctrl` (sudo) |
| lista zaśmiecona urządzeniami loop | dyski maszyn wirtualnych | `-e 7` |

## Aliasy

`lscpu` (procesor: rdzenie, wątki, NUMA, pamięci podręczne, `lscpu -J`) i `findmnt` (drzewo montowań
z opcjami, `findmnt -T ścieżka`, `findmnt --verify` dla fstab) pochodzą z util-linux i opisuje je ta paczka.

## Powiązane programy

`df` (miejsce), `mdadm` (macierze RAID), `smartctl` i `nvme` (zdrowie dysków), `du` (zajętość katalogów),
`iostat` (obciążenie urządzeń).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lsblk` · danaco-id-0299 · plik `SKILL.md`

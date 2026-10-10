---
name: mdadm
description: "mdadm 4.5: odczyt stanu programowych macierzy RAID Linuksa (md): poziom, stan, dyski składowe, uszkodzone i zapasowe dyski, postęp odbudowy i synchronizacji (--detail, /proc/mdstat), superblok partycji (--examine), lista macierzy (--detail --scan). Skrypt paczki ocenia /proc/mdstat bez roota i zwraca kod do skryptów. Operacje zmieniające (--fail, --remove, --add, --grow, --create, --stop) tylko na polecenie właściciela. Sięgaj po ten skill przy zleceniach: stan macierzy RAID serwera, czy dysk wypadł z macierzy, trwa odbudowa, z jakich dysków składa się /danaco-nexus albo /, co się stanie przy awarii dysku NVMe, alarm mdadm w dzienniku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie mdadm (--detail i --examine przez sudo, /proc/mdstat bez roota); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1232
  program: mdadm
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "4.5"
---

# mdadm — programowe macierze RAID

`mdadm` zarządza macierzami `md` jądra Linux. W diagnostyce służy do odczytu: jakie macierze istnieją,
na jakim poziomie RAID, z jakich partycji się składają, czy wszystkie dyski działają i czy trwa
odbudowa. Szybki przegląd bez roota daje plik `/proc/mdstat`; szczegóły — `sudo mdadm --detail`.

## 1. Układ dysków danaco-nexus (10.10.2026)

| Macierz | Poziom | Składowe | Montowanie | Rozmiar |
|---|---|---|---|---|
| `md1` | RAID1 (metadane 0.90) | `nvme0n1p1`, `nvme1n1p1` | `/boot/efi` (vfat) | 511 MiB |
| `md2` | RAID0 | `nvme0n1p2`, `nvme1n1p2` | `/boot` (ext4) | 1020 MiB |
| `md3` | RAID0 | `nvme0n1p3`, `nvme1n1p3` | `/` (ext4) | 30 GiB |
| `md5` | RAID0 | `nvme0n1p5`, `nvme1n1p5` | `/danaco-nexus`, `/danaco` (ext4) | 1,7 TiB |

Najważniejsza wiedza: `md2`, `md3` i `md5` to **RAID0** (striping) — awaria jednego dysku NVMe oznacza
utratę całego systemu i danych, nie odbudowę. Tylko `md1` (partycja EFI) ma kopię lustrzaną. Zdrowie
samych dysków trzeba więc śledzić `smartctl` i `nvme smart-log`, a kopie zapasowe są jedyną ochroną.

## 2. Kiedy inny program

| Pytanie | Program |
|---|---|
| zdrowie dysku, zużycie, błędy nośnika | `smartctl -a`, `nvme smart-log` |
| zajętość systemów plików | `df -h`, `du` |
| układ dysków i partycji | `lsblk` |
| opóźnienia operacji dyskowych | `biolatency-bpfcc` |
| komunikaty jądra o macierzy | `journalctl -k | grep md` |

## 3. Polecenia odczytu

| Polecenie | Uprawnienia | Wynik |
|---|---|---|
| `cat /proc/mdstat` | bez roota | macierze, poziomy, składowe, `[UU]` dla RAID1, postęp `recovery`/`resync` |
| `sudo mdadm --detail /dev/mdN` | root | stan (`clean`, `degraded`, `recovering`), liczby dysków aktywnych, uszkodzonych, zapasowych, zdarzenia, UUID |
| `sudo mdadm --detail --scan` | root | wiersze `ARRAY` jak w `mdadm.conf` |
| `sudo mdadm --examine /dev/nvme0n1p5` | root | superblok partycji: macierz, rola, licznik zdarzeń |
| `mdadm --version` | bez roota | wersja |

## 4. Szybki start

```bash
python3 $SKILL_DIR/scripts/ocen-mdstat.py
sudo mdadm --detail /dev/md5 | grep -E 'State|Devices|active sync|faulty'
```

## 5. Przepisy

### Przepis 1: wersja

```bash przepis
# opcja-spoza-pomocy: --version — mdadm --help-options i man mdadm
mdadm --version 2>&1
# oczekiwane: mdadm - v4.5
```

### Przepis 2: ocena macierzy serwera bez roota

```bash przepis
python3 $SKILL_DIR/scripts/ocen-mdstat.py
# oczekiwane: md5: raid0, dyski 2
# oczekiwane: ocena: wszystkie macierze sprawne
```

### Przepis 3: macierz zdegradowana w trakcie odbudowy (dane przykładowe)

```bash przepis
cat > mdstat.txt <<'TXT'
Personalities : [raid1]
md1 : active raid1 nvme0n1p1[0] nvme1n1p1[1](F)
      523200 blocks [2/1] [U_]
      [=====>...............]  recovery = 27.5% (143872/523200) finish=0.3min speed=20000K/sec
unused devices: <none>
TXT
python3 $SKILL_DIR/scripts/ocen-mdstat.py mdstat.txt || echo "kod=$?"
# oczekiwane: md1: raid1, dyski 2, uszkodzone: nvme1n1p1
# oczekiwane: odbudowa: recovery = 27.5%
# oczekiwane: kod=2
```

### Przepis 4: --detail wymaga roota

```bash przepis
# opcja-spoza-pomocy: --detail — mdadm --misc --help i man mdadm
mdadm --detail /dev/md5 2>&1 || echo "kod=$?"
# oczekiwane: must be super-user
```

### Przepis 5: szczegóły z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo mdadm --detail /dev/md5
```

## 6. Pułapki

1. RAID0 nie ma stanu „degraded” — po awarii dysku macierz po prostu przestaje działać. Brak ostrzeżeń
   w `/proc/mdstat` nie mówi nic o zdrowiu dysków; sprawdzaj `smartctl` i `nvme smart-log`.
2. `--fail`, `--remove`, `--add`, `--grow`, `--create`, `--stop`, `--zero-superblock` zmieniają albo
   niszczą macierz — wyłącznie na polecenie właściciela.
3. `md1` ma metadane 0.90 (na końcu partycji, wymagane przez EFI), pozostałe 1.2.
4. Nazwy `/dev/md/md5` i `/dev/md5` wskazują tę samą macierz.
5. Licznik `Events` różny na dyskach jednej macierzy (`--examine`) oznacza dysk, który wypadł wcześniej.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Czy RAID jest sprawny?” | `ocen-mdstat.py`, potem `smartctl -H` obu dysków NVMe |
| „Co się stanie, gdy padnie dysk?” | tabela układu: RAID0 = utrata systemu i danych; ochrona to kopie |
| „Alarm mdadm w dzienniku” | `journalctl -k -g md`, `sudo mdadm --detail`, `--examine` partycji |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/ocen-mdstat.py](scripts/ocen-mdstat.py) | gdy chcesz bez roota ocenić wszystkie macierze z /proc/mdstat i dostać kod wyjścia do skryptu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mdadm` · danaco-id-1232 · plik `SKILL.md`

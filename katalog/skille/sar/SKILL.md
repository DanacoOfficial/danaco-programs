---
name: sar
description: "sar z pakietu sysstat 12.7.7: historia obciążenia serwera Linux z plików /var/log/sysstat (CPU, pamięć, kolejka i load average, dyski, sieć, PSI) w dowolnym oknie czasu oraz pomiar na żywo; w paczce także iostat -x (wykorzystanie i opóźnienia dysków), pidstat (CPU, dysk i pamięć na proces), mpstat -P ALL (rdzenie) i sadf (eksport JSON i CSV). Sięgaj po ten skill przy zleceniach: co obciążało serwer w nocy albo wczoraj o 14, kiedy był szczyt CPU lub load average, czy dysk był wąskim gardłem (%util, await), który proces zjada CPU albo dysk, raport obciążenia z ostatnich dni, porównanie danaco-nexus i danaco-server. Liczby w polskim locale mają przecinek: do parsowania LC_ALL=C albo sadf -j."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program sar (sysstat): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie sar, iostat, pidstat, mpstat, sadf (bez roota); danaco-server: ten sam sysstat 12.7.7 przez ssh danaco-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1202
  program: sar
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "12.7.7"
---

# sar — historia i bieżące obciążenie serwera (sysstat)

Polecenie `sar` czyta dane zbierane co 10 minut przez usługę sysstat i pokazuje, co działo się na
serwerze w przeszłości: procesor, pamięć, kolejka procesów i load average, dyski, sieć oraz presję
zasobów (PSI). Uruchomione z interwałem (`sar -u 1 5`) mierzy też stan bieżący. Ten sam pakiet daje
polecenia pomocnicze opisane w tym skillu: `iostat`, `pidstat`, `mpstat` i `sadf`.

Najważniejsza wiedza: na danaco-nexus konto pracuje w locale `pl_PL.UTF-8`, więc `sar` pisze
„Średnia:” i liczby z przecinkiem dziesiętnym (`3,55`). Do parsowania zawsze `LC_ALL=C` albo eksport
`sadf -j` (JSON ma kropkę niezależnie od locale). Drugie: dane historyczne dotyczą całego serwera, nie
procesów — „który proces” w przeszłości trzeba ustalić z dzienników, `sar` wskaże tylko kiedy.

Ten plik jest rdzeniem paczki: kiedy użyć `sar` i jego aliasów, jak wybrać dzień i okno, jak czytać
wyniki, jakie są pułapki. Szczegóły i skrypty wymienia sekcja „Pliki paczki” na końcu.

## 1. Do czego służy `sar`

- Co obciążało serwer w nocy albo wczoraj o konkretnej godzinie (CPU, load, pamięć, dyski).
- Kiedy był szczyt CPU lub load average w danym dniu i jak długo trwał.
- Czy dysk był wąskim gardłem: `%util`, `await`, `aqu-sz` w historii (`sar -d`) i na żywo (`iostat -x`).
- Czy serwer brakowało pamięci: `%memused`, `kbavail`, wymiana (`sar -W`), presja PSI (`sar -q MEM`).
- Ruch sieciowy interfejsów w historii (`sar -n DEV`) i błędy (`sar -n EDEV`).
- Raport obciążenia z ostatnich dni do JSON lub CSV (`sadf`).
- Który proces zjada CPU, dysk albo pamięć teraz (`pidstat`), które rdzenie są zajęte (`mpstat -P ALL`).

## 2. Kiedy inny program zamiast `sar`

| Zadanie | Program | Dlaczego |
|---|---|---|
| jednorazowy obraz procesów teraz | `ps aux --sort=-%cpu`, `top -b -n 1` | prościej niż `pidstat` |
| interaktywny podgląd dla człowieka | `htop` | `sar` nie jest interaktywny |
| co się stało (komunikaty, błędy usług) | `journalctl` | `sar` daje liczby, nie zdarzenia |
| zdrowie dysku (SMART, zużycie NVMe) | `smartctl`, `nvme smart-log` | `sar -d` mierzy ruch, nie stan nośnika |
| temperatury | `sensors` | sysstat na serwerze nie zbiera `-m TEMP` |
| zajętość miejsca na dysku | `df`, `dust`, `du` | `sar -F` nie jest zbierane |
| śledzenie wywołań jądra | `bpftrace`, `strace` | `sar` daje tylko liczniki |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `sar`, plik `/danaco-nexus/danaco-programs/bin/sar` (dowiązanie do `/usr/bin/sar`) |
| Pakiet | sysstat 12.7.7 (`12.7.7-0ubuntu2`), pakiet systemowy |
| Aliasy z tego pakietu | `iostat`, `pidstat`, `mpstat`, `sadf` w `/danaco-nexus/danaco-programs/bin/` |
| Kolektor | `/usr/libexec/sysstat/sadc`, uruchamiany przez `sysstat-collect.timer` co 10 minut |
| Pliki danych | `/var/log/sysstat/saDD` (binarne, dzień miesiąca), `/var/log/sysstat/sarDD` (raport tekstowy dnia) |
| Konfiguracja | `/etc/sysstat/sysstat`: `HISTORY=7`, `SADC_OPTIONS="-S DISK"`, `ZIP="xz"`, `COMPRESSAFTER=10` |
| Włączenie | `/etc/default/sysstat`: `ENABLED="true"` |
| Strefa czasu plików | UTC |
| Uprawnienia | odczyt historii i pomiary na żywo bez roota; `pidstat -d` innych kont wymaga `sudo` |
| danaco-server | ten sam sysstat 12.7.7 w `/usr/bin`, 24 CPU, locale `C.UTF-8` |

## 4. Szybki start

```bash
LC_ALL=C sar -u                       # CPU dziś, co 10 minut, z wierszem Average
LC_ALL=C sar -q -1                    # kolejka i load average wczoraj
LC_ALL=C sar -d -p -s 14:00:00 -e 15:00:00   # dyski dziś między 14 a 15
LC_ALL=C sar -u 1 5                   # pomiar na żywo: 5 próbek co 1 s
LC_ALL=C iostat -dx 1 3               # dyski na żywo
```

Pierwsza próbka `iostat` bez `-y` to średnia od startu systemu, nie stan bieżący.

## 5. Skąd są dane historyczne

- `sysstat-collect.timer` co 10 minut uruchamia `sa1`, który dopisuje próbkę do `/var/log/sysstat/saDD`
  (DD = dzień miesiąca, np. `sa09`). Czas próbki to koniec przedziału (np. `14:10:02`).
- `sysstat-summary.timer` o 00:07 zapisuje raport tekstowy poprzedniego dnia do `sarDD`.
- `HISTORY=7`: pliki starsze niż tydzień są usuwane; `sa01` może być z bieżącego albo z poprzedniego
  miesiąca — sprawdź datę w nagłówku (`sadf -H plik`).
- `SADC_OPTIONS="-S DISK"`: zbierane są statystyki podstawowe i dyski. Nie ma w plikach systemów
  plików (`-F`), TCP (`-n TCP`), zasilania i temperatur (`-m`) — `sar` odpowie wtedy „Requested
  activities not available in file”.
- Własny zapis w dowolnym katalogu: `sar -o plik.sa 60 30` (30 próbek co minutę) zbiera wszystkie
  aktywności, także TCP. Odczyt: `sar -f plik.sa -n TCP`.

Szczegóły zbierania, plików i odczytu z innego serwera: `references/pliki-danych-i-zbieranie.md`.

## 6. Raporty `sar` — najważniejsze opcje

| Opcja | Raport | Kolumny kluczowe |
|---|---|---|
| `-u` | procesor (wszystkie rdzenie) | `%user %nice %system %iowait %steal %idle` |
| `-u ALL` | procesor rozszerzony | dodatkowo `%irq %soft %guest %gnice` |
| `-P ALL` | każdy rdzeń osobno | jak `-u`, wiersz na CPU |
| `-q` | kolejka i obciążenie | `runq-sz plist-sz ldavg-1 ldavg-5 ldavg-15 blocked` |
| `-q ALL` | dodatkowo presja PSI | `%scpu-10 %sio-10 %fio-10 %smem-10 %fmem-10` i średnie 60, 300 |
| `-r` | pamięć | `kbmemfree kbavail kbmemused %memused kbcached kbcommit %commit kbdirty` |
| `-S` | przestrzeń wymiany | `kbswpfree kbswpused %swpused kbswpcad` |
| `-W` | aktywność wymiany | `pswpin/s pswpout/s` |
| `-B` | stronicowanie | `pgpgin/s pgpgout/s fault/s majflt/s pgscank/s` |
| `-b` | operacje we/wy sumarycznie | `tps rtps wtps bread/s bwrtn/s` |
| `-d` | urządzenia blokowe | `tps rkB/s wkB/s areq-sz aqu-sz await %util` |
| `-d -p` | jak wyżej, z nazwami `nvme0n1`, `md5` | nazwa w kolumnie `DEV` |
| `-n DEV` | ruch interfejsów | `rxpck/s txpck/s rxkB/s txkB/s %ifutil` |
| `-n EDEV` | błędy interfejsów | `rxerr/s txerr/s rxdrop/s txdrop/s` |
| `-w` | tworzenie procesów i przełączenia | `proc/s cswch/s` |
| `-v` | tablice jądra | `dentunusd file-nr inode-nr` |
| `-h` | czytelny zapis (procenty ze znakiem `%`, jednostki) | do oglądania, nie do parsowania |

Opis kolumn i progi interpretacji: `references/raporty-i-interpretacja.md`.

## 7. Wybór dnia i okna czasu

| Zapis | Znaczenie |
|---|---|
| `sar -u` | dziś (plik `saDD` z bieżącą datą) |
| `sar -u -1` | wczoraj; `-2` przedwczoraj (liczba dni wstecz) |
| `sar -u -f /var/log/sysstat/sa05` | dzień 5 bieżącego (lub poprzedniego) miesiąca |
| `-s 14:00:00 -e 15:00:00` | okno od–do (czas pliku, UTC) |
| `-i 3600` | próbki agregowane do godzin (co najmniej tyle sekund między wierszami) |
| `sar -u 1 5` | na żywo, 5 próbek co sekundę, bez pliku |
| `sar -o plik.sa 60 30` | na żywo z zapisem do własnego pliku |

Okno `-s 12:00:00` pokazuje pierwszą próbkę `12:10:02`, bo próbka opisuje przedział, który się wtedy
skończył. Pytanie „co było o 14:05” dotyczy wiersza `14:10`.

## 8. Polskie locale i parsowanie

- W `pl_PL.UTF-8` (konta na danaco-nexus) wiersz średniej to `Średnia:`, a liczby mają przecinek:
  `Średnia:       all      1,26     23,29 ...`. `awk` traktuje `1,26` jak `1`.
- `LC_ALL=C sar ...` daje `Average:` i kropkę dziesiętną — tak pisz wszystkie przepisy i skrypty.
- `sadf -d` i `sadf -p` też zależą od locale (`35,03`), `sadf -j` nie (zawsze `35.03`).
- `iostat -o JSON` ma kropki w liczbach, ale pole `date` zapisuje według locale (`09.10.2026`).
- danaco-server pracuje w `C.UTF-8` — tam wyniki od razu mają kropki; `LC_ALL=C` nie szkodzi.
- Data w nagłówku tekstowym zależy od locale (`09.10.2026` albo `10/09/26`); datę bierz z `sadf -j`
  (`file-date`).

## 9. Aliasy: `iostat`, `pidstat`, `mpstat`, `sadf`

| Polecenie | Do czego | Najczęstsze wywołanie |
|---|---|---|
| `iostat` | dyski na żywo: wykorzystanie, opóźnienia, kolejka | `LC_ALL=C iostat -dxy 1 3 nvme0n1 nvme1n1` |
| `pidstat` | statystyki na proces: CPU, dysk, pamięć, przełączenia | `LC_ALL=C pidstat -u 1 5`, `pidstat -d 1 5`, `pidstat -r -p PID` |
| `mpstat` | każdy rdzeń osobno, przerwania | `LC_ALL=C mpstat -P ALL 1 1` |
| `sadf` | eksport plików `sa` do JSON, CSV, XML, SVG | `sadf -j /var/log/sysstat/sa09 -- -u -q` |

- `iostat` i `mpstat` bez `-y` w pierwszym raporcie pokazują średnią od startu systemu.
- `pidstat -d` bez roota pokazuje tylko procesy własnego konta (licznik `/proc/PID/io` innych kont
  jest zamknięty); pełny obraz: `sudo pidstat -d 1 5`.
- `sadf` przekazuje opcje raportu po `--` (np. `sadf -d plik -- -r`).

Pełne opcje i scenariusze: `references/iostat-pidstat-mpstat.md` i `references/sadf-eksport.md`.

## 10. Interpretacja w skrócie

| Wskaźnik | Spokojnie | Do sprawdzenia | Problem |
|---|---|---|---|
| `%idle` CPU (wszystkie rdzenie) | > 30 | 10–30 | < 10 długo, z rosnącym `runq-sz` |
| `%nice` | dowolny | wysoki to praca z obniżonym priorytetem (modele, kodowanie) | gdy ustępuje innym, nie jest problemem |
| `%iowait` | < 1 | 1–5 | > 5 długo: dysk albo sieciowy system plików |
| `%steal` | 0 | > 0 na maszynie wirtualnej | > 5: brak CPU u dostawcy |
| `ldavg-1` względem liczby CPU | < CPU | 1–2 × CPU | > 2 × CPU długo |
| `kbavail` / `%memused` | dużo dostępnej | `kbavail` < 10% RAM | wymiana `pswpout/s` > 0 długo |
| `%util` NVMe | mało mówi sam | `aqu-sz` > 1 | `await` > 5 ms na NVMe |
| `%util` HDD | < 60 | 60–90 | > 90 z rosnącym `await` |
| PSI `%smem-10`, `%sio-10` | 0 | > 1 | > 10 |

Na danaco-nexus (32 CPU) długie okresy `%nice` ponad 90% to zwykła praca zadań z obniżonym
priorytetem; liczy się wtedy `ldavg-1` i opóźnienie usług, nie samo `%idle`.

## 11. Uprawnienia

| Działanie | Bez roota | Uwagi |
|---|---|---|
| `sar` z plików `/var/log/sysstat` | tak | pliki mają prawa `rw-r--r--` |
| `sar` na żywo, `sar -o` do własnego pliku | tak | plik w katalogu projektu albo `$TMPDIR` |
| `iostat`, `mpstat` | tak | pełne dane |
| `pidstat -u`, `pidstat -r` | tak | widzi wszystkie procesy |
| `pidstat -d` | częściowo | tylko procesy własnego konta; pełny wynik przez `sudo` |
| zmiana konfiguracji zbierania | nie | `/etc/sysstat/sysstat` — tylko na polecenie właściciela |

## 12. danaco-server przez SSH

```bash
ssh -o BatchMode=yes danaco-server 'LC_ALL=C sar -q -1 | tail -3'
ssh -o BatchMode=yes danaco-server 'LC_ALL=C iostat -dxy 1 3'
ssh -o BatchMode=yes danaco-server 'sadf -j /var/log/sysstat/sa09 -- -u' > server-sa09.json
```

danaco-server ma ten sam sysstat 12.7.7, tę samą konfigurację (`HISTORY=7`, `-S DISK`), 24 CPU,
dyski `nvme0n1`, `nvme1n1` i urządzenia `dm-*`. `pidstat -d` z pełnym obrazem: `ssh danaco-server
'sudo pidstat -d 1 5'` (konto admin ma `sudo` bez hasła). Porównanie dwóch serwerów rób na JSON z
`sadf -j`, nie na tekście.

## 13. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/szczyty-cpu.sh` | `PLIK_SA [N]` | N przedziałów z największą zajętością CPU (TSV: data, czas, zajętość, user, nice, system, iowait) |
| `scripts/podsumowanie-dnia.sh` | `PLIK_SA` | średnia i szczyt CPU, szczyt `%iowait`, `ldavg-1`, pamięci i `%util` dysku z godzinami |

Oba czytają plik przez `sadf -j` i `jq`, więc działają niezależnie od locale.

## 14. Przepisy

Przepisy działają w pustym katalogu. Dane tworzy `sar -o` (własny plik z próbkami na żywo) albo czyta
pliki `/var/log/sysstat` (tylko odczyt). `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja programu

```bash przepis
LC_ALL=C sar -V | head -1
# oczekiwane: sysstat version 12.7.7
```

### Przepis 2: pomiar CPU na żywo

```bash przepis
LC_ALL=C sar -u 1 2 | tail -1
# oczekiwane: Average:
```

### Przepis 3: własny plik danych i odczyt kolejki

`sar -o` zapisuje próbki do pliku binarnego, `sar -f` czyta z niego dowolny raport.

```bash przepis
sar -o dane.sa 1 2 > /dev/null
LC_ALL=C sar -f dane.sa -q | grep -E 'runq-sz|Average:'
# oczekiwane: ldavg-1
# oczekiwane: Average:
```

### Przepis 4: polskie locale zmienia zapis liczb

```bash przepis
sar -o dane.sa 1 1 > /dev/null
LC_ALL=pl_PL.UTF-8 sar -f dane.sa -u | tail -1
LC_ALL=C sar -f dane.sa -u | tail -1
# oczekiwane: Średnia:
# oczekiwane: Average:
```

### Przepis 5: eksport CSV z `sadf -d`

```bash przepis
sar -o dane.sa 1 2 > /dev/null
LC_ALL=C sadf -d dane.sa -- -u | head -2
# oczekiwane: # hostname;interval;timestamp;CPU;%user;%nice;%system;%iowait;%steal;%idle
```

### Przepis 6: JSON z `sadf -j` i liczba próbek

```bash przepis
sar -o dane.sa 1 3 > /dev/null
echo "próbek: $(sadf -j dane.sa -- -q | jq '.sysstat.hosts[0].statistics | length')"
# oczekiwane: próbek: 3
```

### Przepis 7: szczyty CPU skryptem paczki

```bash przepis
sar -o dane.sa 1 3 > /dev/null
bash "$SKILL_DIR/scripts/szczyty-cpu.sh" dane.sa 2
# oczekiwane: zajetosc
```

### Przepis 8: podsumowanie pliku danych

```bash przepis
sar -o dane.sa 1 2 > /dev/null
bash "$SKILL_DIR/scripts/podsumowanie-dnia.sh" dane.sa
# oczekiwane: próbek: 2
# oczekiwane: cpu szczyt %:
```

### Przepis 9: wczorajszy plik w oknie godzinowym

Drugi najnowszy plik `saDD` to pełny poprzedni dzień.

```bash przepis
plik=$(ls -t /var/log/sysstat/sa[0-9][0-9] | sed -n 2p)
LC_ALL=C sar -f "$plik" -u -s 12:00:00 -e 13:00:00 | tail -1
# oczekiwane: Average:
```

### Przepis 10: dyski na żywo w JSON z `iostat`

```bash przepis
iostat -d -x -o JSON 1 1 | jq -r '.sysstat.hosts[0].statistics[0].disk[0] | keys | map(select(. == "util" or . == "r_await")) | join(",")'
# oczekiwane: r_await,util
```

### Przepis 11: pamięć własnego procesu z `pidstat`

```bash przepis
LC_ALL=C pidstat -r -p $$ 1 1 | grep -E 'minflt/s' | head -1
# oczekiwane: RSS
```

### Przepis 12: wszystkie rdzenie z `mpstat`

```bash przepis
LC_ALL=C mpstat -P ALL 1 1 | awk '$1 == "Average:" && $2 == "all" {print "wiersz-all"}'
# oczekiwane: wiersz-all
```

### Przepis 13: nagłówek pliku danych

```bash przepis
sar -o dane.sa 1 1 > /dev/null
LC_ALL=C sadf -H dane.sa | grep -E 'Genuine|sysstat version'
# oczekiwane: Genuine sa datafile: yes
```

### Przepis 14: brak pliku daje kod 2

```bash przepis
LC_ALL=C sar -u -f brak.sa > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=2
```

### Przepis 15: dysk wszystkich procesów (root)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) — bez niego pidstat -d widzi tylko procesy własnego konta
sudo env LC_ALL=C pidstat -d 5 3
```

### Przepis 16: historia danaco-server

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server (klucz konta admin)
ssh -o BatchMode=yes danaco-server 'LC_ALL=C sar -q -1' | tail -3
```

## 15. Wzorce użycia

| Chcę | Zapis |
|---|---|
| CPU wczoraj, godzinami | `LC_ALL=C sar -u -1 -i 3600` |
| load average dziś | `LC_ALL=C sar -q` |
| presja PSI | `LC_ALL=C sar -q ALL` |
| pamięć w oknie | `LC_ALL=C sar -r -s 02:00:00 -e 04:00:00` |
| dyski z nazwami | `LC_ALL=C sar -d -p` |
| sieć wczoraj | `LC_ALL=C sar -n DEV -1` |
| konkretny dzień | `LC_ALL=C sar -u -f /var/log/sysstat/sa05` |
| najgorsze przedziały CPU | `bash $SKILL_DIR/scripts/szczyty-cpu.sh /var/log/sysstat/sa08 10` |
| podsumowanie dnia | `bash $SKILL_DIR/scripts/podsumowanie-dnia.sh /var/log/sysstat/sa08` |
| dyski teraz | `LC_ALL=C iostat -dxy 1 3` |
| procesy na CPU teraz | `LC_ALL=C pidstat -u 2 3` |
| zapis na żywo na godzinę | `sar -o $TMPDIR/teraz.sa 60 60 > /dev/null &` |

## 16. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `awk` liczy `3,55` jako 3 | polskie locale | `LC_ALL=C` albo `sadf -j` |
| `grep Average` nic nie znajduje | wiersz `Średnia:` | `LC_ALL=C` |
| „Requested activities not available in file” | aktywność nie jest zbierana (`-F`, `-n TCP`, `-m`) | własny `sar -o`, albo inny program |
| „Cannot open /var/log/sysstat/saDD” | plik usunięty (`HISTORY=7`) albo dzień bez danych | `ls /var/log/sysstat`, inny dzień |
| wynik z innego miesiąca | `saDD` sprzed miesiąca | `sadf -H plik`, pole `File date` |
| pierwszy wiersz `iostat` zawyżony lub zaniżony | średnia od startu | `-y` albo drugi raport |
| `pidstat -d` pokazuje kilka procesów | brak roota | `sudo pidstat -d` |
| godziny przesunięte względem dziennika | pliki w UTC | porównuj w UTC (`journalctl --utc`) |
| szczyt „znika” po `-i 3600` | uśrednienie godzinowe | bez `-i`, próbki 10-minutowe |
| `%util` 100% na NVMe bez skutków | NVMe obsługuje równoległe żądania | patrz `await` i `aqu-sz` |
| wiersz `LINUX RESTART` | restart systemu w ciągu dnia | dane przed i po restarcie osobno |

## 17. Weryfikacja wyniku

1. Polecenie uruchomione z `LC_ALL=C` albo dane z `sadf -j` (kropka dziesiętna).
2. Sprawdzony dzień pliku (`sadf -H` albo `file-date` w JSON), nie tylko numer `DD`.
3. Godziny podane w UTC i opisane jako koniec przedziału 10-minutowego.
4. Wniosek o przeciążeniu oparty na co najmniej dwóch wskaźnikach (np. `%idle` i `runq-sz`).
5. Dla dysków: `await` i `aqu-sz`, nie sam `%util`.
6. Dla „który proces”: pomiar na żywo `pidstat` albo dziennik — `sar` historycznie tego nie wie.

## 18. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Co obciążało serwer w nocy?” | `sar -u -q -s 00:00:00 -e 06:00:00 -1`, potem `journalctl` dla godzin szczytu |
| „Kiedy był szczyt wczoraj?” | `szczyty-cpu.sh` na pliku wczoraj |
| „Czy dysk był wąskim gardłem?” | `sar -d -p` w oknie, `await`, `aqu-sz`; teraz `iostat -dxy` |
| „Który proces zjada CPU?” | `pidstat -u 2 5` |
| „Który proces pisze na dysk?” | `sudo pidstat -d 2 5` |
| „Raport z tygodnia” | `podsumowanie-dnia.sh` dla każdego pliku `saDD` |
| „Porównaj z danaco-server” | `sadf -j` z obu serwerów, te same pola |
| „Czy brakuje pamięci?” | `sar -r`, `sar -W`, `sar -q MEM` |

## 19. Kolejność działań przy diagnozie obciążenia

1. Ustal serwer, dzień i godzinę zdarzenia; przelicz czas lokalny na UTC.
2. Sprawdź, czy plik dnia istnieje: `ls -l /var/log/sysstat/` i `sadf -H` dla daty.
3. Obraz ogólny: `LC_ALL=C sar -u -q` w oknie ±1 godzina od zdarzenia.
4. Gdy CPU w normie, a usługi wolne: `sar -d -p` (dyski), `sar -r` i `sar -W` (pamięć), `sar -q ALL` (PSI).
5. Gdy podejrzana sieć: `sar -n DEV` i `sar -n EDEV`.
6. Znajdź szczyty skryptem `szczyty-cpu.sh` i zestaw je z `journalctl` dla tych godzin.
7. Jeśli problem trwa teraz: `iostat -dxy`, `pidstat -u`, `sudo pidstat -d`, `mpstat -P ALL`.
8. Zapisz wnioski z godzinami i wartościami w raporcie.

## 20. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| plik `saDD` | binarny plik dzienny sysstat, DD = dzień miesiąca |
| plik `sarDD` | tekstowy raport dnia tworzony o 00:07 |
| `sadc` | kolektor zapisujący próbki do plików `sa` |
| load average | średnia liczba procesów gotowych do pracy lub czekających na we/wy |
| `runq-sz` | długość kolejki do procesora w chwili próbki |
| PSI | pressure stall information: odsetek czasu, w którym zadania czekały na CPU, we/wy lub pamięć |
| `await` | średni czas obsługi żądania we/wy w milisekundach, z czekaniem w kolejce |
| `aqu-sz` | średnia długość kolejki żądań urządzenia |
| `%util` | odsetek czasu, w którym urządzenie miało choć jedno żądanie |
| `%steal` | czas odebrany maszynie wirtualnej przez hipernadzorcę |

## 21. Raport z użycia

Raport dla właściciela zawiera: serwer, dzień i okno (UTC), użyte raporty (`-u`, `-q`, `-d` …), szczyty
z godzinami, wartości średnie, wniosek z uzasadnieniem dwoma wskaźnikami, ograniczenia (brak
aktywności w plikach, restart w ciągu dnia, dane tylko co 10 minut) i rekomendowany następny krok.

## 22. Czego nie robić

- Nie parsuj wyniku `sar` w polskim locale.
- Nie zmieniaj `/etc/sysstat/sysstat` ani timerów bez polecenia właściciela.
- Nie zapisuj własnych plików `sar -o` w `/var/log/sysstat` ani w katalogu domowym.
- Nie wnioskuj o procesach z danych historycznych `sar`.
- Nie oceniaj NVMe po samym `%util`.
- Nie zostawiaj `sar -o` w tle bez limitu próbek.

## 23. Licencja programu

- sysstat (`sar`, `iostat`, `pidstat`, `mpstat`, `sadf`, `sadc`): GPL-2.0-or-later
  (`/usr/share/doc/sysstat/copyright`, autor Sébastien Godard).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 24. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/raporty-i-interpretacja.md](references/raporty-i-interpretacja.md) | gdy czytasz kolumny raportów `sar` i oceniasz, czy wartości oznaczają problem |
| [references/iostat-pidstat-mpstat.md](references/iostat-pidstat-mpstat.md) | gdy mierzysz dyski, procesy albo rdzenie na żywo |
| [references/sadf-eksport.md](references/sadf-eksport.md) | gdy eksportujesz dane do JSON lub CSV albo porównujesz dni i serwery |
| [references/pliki-danych-i-zbieranie.md](references/pliki-danych-i-zbieranie.md) | gdy brakuje danych, wybierasz plik dnia, nagrywasz własny plik albo czytasz dane z danaco-server |
| [scripts/szczyty-cpu.sh](scripts/szczyty-cpu.sh) | gdy szukasz przedziałów z największym obciążeniem CPU |
| [scripts/podsumowanie-dnia.sh](scripts/podsumowanie-dnia.sh) | gdy potrzebujesz krótkiego podsumowania dnia z godzinami szczytów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sar` · danaco-id-1202 · plik `SKILL.md`

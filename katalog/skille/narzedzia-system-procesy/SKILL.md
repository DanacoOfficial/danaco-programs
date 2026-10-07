---
name: narzedzia-system-procesy
description: "Diagnoza stanu serwera i zarządzanie procesami podstawowymi narzędziami (ps, top, free, uptime, lsof, lsblk, kill, date, id, uname, which, sync, sleep, hostname) oraz /proc/pressure: czy serwer jest przeciążony przed ciężkim zadaniem, co zjada CPU, pamięć i dysk, kto trzyma plik albo port, jak bezpiecznie zatrzymać proces w tle, jak liczyć daty i strefy czasowe. Sięgaj po ten skill przy „serwer zwolnił”, „ile mam wolnej pamięci”, „czy mogę puścić model”, „który proces”, „plik zajęty”, „dysk pełny, a du nie widzi”, „zabij proces”, „jaka data za 7 dni / w Warszawie”."
license: "GNU coreutils, util-linux, procps-ng, lsof — GPL-2.0/GPL-3.0-or-later; użycie komercyjne bez ograniczeń."
---

# narzedzia-system-procesy — diagnoza serwera i procesów

## 1. Do czego służy i jak myśleć

Ten skill odpowiada na pytanie „co się dzieje na serwerze TERAZ i czy mogę bezpiecznie zrobić swoje”.
Pojedyncze polecenia są proste; umiejętność polega na kolejności sprawdzeń i na czytaniu liczb.
Trzymaj się trzech pytań dla każdego zasobu (CPU, pamięć, dysk, sieć):

1. **Wykorzystanie** — ile zajęte (`top`, `free`, `df`).
2. **Nasycenie** — czy coś czeka w kolejce (`/proc/pressure/*`, load average względem liczby rdzeni,
   procesy w stanie `D`).
3. **Błędy** — czy jądro coś zgłasza (`journalctl -k`: OOM, błędy dysku).

Wykorzystanie bez nasycenia nie jest problemem: 90% pamięci zajęte przez pamięć podręczną to zdrowy
serwer, a nie brak pamięci.

| Narzędzie | Pytanie | Pułapka |
|---|---|---|
| `uptime`, `/proc/loadavg` | czy jest kolejka do CPU/dysku | load liczy też procesy czekające na dysk (stan D) |
| `cat /proc/pressure/{cpu,memory,io}` | czy zadania faktycznie czekają (PSI) | czytaj `avg10`/`avg60`, nie `total` |
| `free -m` | ile pamięci dostanie nowy proces | patrz na „dostępne”, nie „wolne” |
| `ps -eo … --sort` | które procesy, ile CPU/RSS | `%CPU` w `ps` to średnia z całego życia procesu |
| `top -bn1` | migawka bieżącego CPU | bez `-b` wisi w skrypcie; pierwszy pomiar `%CPU` jest przybliżony |
| `lsof`, `ss -ltnp` | kto trzyma plik/port | bez `sudo` widzisz tylko własne procesy |
| `lsblk`, `df`, `findmnt` | dyski i punkty montowania | `df` ≠ suma `du` przy skasowanych otwartych plikach |
| `kill`, `timeout` | zatrzymanie procesu | `kill` wraca od razu — trzeba poczekać na koniec |
| `date` | daty, strefy, arytmetyka | serwer działa w UTC |
| `id`, `which`/`command -v`, `uname`, `hostname` | kto, co, gdzie | `which` nie widzi funkcji powłoki (`find`, `grep` w sesji Claude) |

**Gdzie to działa:** w sesji konta (admin, agent) widzisz cały serwer; `sudo` daje pełne `lsof`
i dziennik jądra. W piaskownicy `run_program` agenta Nexusa widać tylko procesy własnego zadania,
a `free`/`uptime`/`/proc/pressure` nadal pokazują całą maszynę.

## 2. Liczby referencyjne danaco-nexus (sprawdzone 01.10.2026)

- 32 wątki CPU (`nproc`), 125 GiB RAM, 16 GiB swap (dwie partycje po 8 GiB), jądro 7.0.0-34,
  strefa czasowa systemu **UTC** (`timedatectl show -p Timezone --value`).
- Typowy stan wieczorny: load 4–6, PSI cpu `some avg10` ≈ 0,0, `free -m`: użyte 15 GB, wolne 21 GB,
  buf/cache 93 GB, **dostępne 113 GB**; swap zajęty 11,5 GB (stare, nieużywane strony — `vmstat 1`
  pokazywał `si`/`so` = 0, więc to nie problem).
- Dyski: `/` 30 GB (52%), `/danaco` 1,7 TB (82%, ~300 GB wolne), `/tmp` tmpfs 63 GB.
- Największe procesy: maszyna wirtualna `windows` (root, 7,8 GB RSS, 60% jednego rdzenia), `java`
  (LanguageTool), przeglądarki Chrome, procesy Claude Code.

## 3. Przepisy krok po kroku

### Przepis 1. Czy mogę teraz puścić ciężkie zadanie (model AI, render, kompilację)

```bash
nproc; cat /proc/loadavg
cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io
free -m | awk '/^Pam|^Mem/ {print "dostępne MB:", $7}'
df -h --output=avail,target / /danaco "$TMPDIR"
```

Decyzja:
- load (1 min) < połowa wątków (16) **i** PSI cpu `some avg10` < 10 → CPU wolne. Load 24 przy 32
  wątkach to jeszcze nie przeciążenie; PSI `some avg10` > 25 — zadania realnie czekają, ogranicz
  wątki (`--threads 8`, `OMP_NUM_THREADS=8`) i uruchom z `nice -n 19 ionice -c3`.
- pamięć dostępna ≥ 2 × rozmiar modelu (model + bufory + zapas dla innych) → można; PSI memory
  `full avg10` > 0 → system już zwalnia przez brak pamięci, nie dokładaj.
- PSI io `full avg10` > 5 → dysk nasycony; ciężkie I/O odłóż albo `ionice -c3`.
- wolne miejsce na dysku wyniku ≥ 2 × spodziewany wynik.

### Przepis 2. Co zjada CPU — migawka bieżąca, nie średnia z życia procesu

```bash
top -bn2 -d1 -o %CPU | awk '/^top -/{n++} n==2' | sed -n '7,17p'   # drugi pomiar = rzetelny
ps -eo pid,user,pcpu,etime,comm --sort=-pcpu | head            # średnia od startu procesu
```

`ps` pokazał `windows 62,6%` — to średnia z ponad doby. Do „co jest gorące teraz” bierz drugą
próbkę `top` (pierwsza liczy od startu `top` i bywa myląca). `top -bn1` trwa ~0,2 s. Procesy
krótkotrwałe (setki `exec` na sekundę) nie złapią się w `top` — wtedy skill `bpftrace` (przepis 8).

### Przepis 3. Co zjada pamięć

```bash
ps -eo pid,user,rss,comm --sort=-rss | head -6     # RSS w KiB
free -m; vmstat 1 5                                   # si/so > 0 w kolejnych sekundach = aktywny swap
sudo journalctl -k --since -7d | grep -i 'out of memory'   # ofiary OOM-killera
```

RSS liczy pamięć współdzieloną w każdym procesie osobno (dziesięć procesów Chrome nie zajmuje 10 ×
RSS). Zajęty swap przy `si`/`so` = 0 to tylko odłożone, nieużywane strony. Rośnie z minuty na minutę
RSS jednego procesu → wyciek; sprawdź `ps -o rss= -p PID` kilka razy w odstępach.

### Przepis 4. Dysk pełny, a `du` nie widzi, gdzie — skasowane, ale otwarte pliki

```bash
sudo lsof -nP +L1 | awk 'NR>1 && $NF ~ /^\// && $0 !~ /\/dev\/(zero|shm)|memfd/' | sort -k7 -rn | head
```

Plik skasowany, który jakiś proces trzyma otwarty, nadal zajmuje miejsce, dopóki proces go nie
zamknie. **Sprawdzone 01.10.2026:** surowe `lsof +L1` zsumowało 33 GB — ale to głównie pamięć
współdzielona PostgreSQL (`/dev/zero`, ten sam segment liczony w każdym procesie) i Chrome. Po
odfiltrowaniu zostało realne trafienie: `.chrome.4141218 (deleted)` — 198 MB na `/danaco`, ten sam
i-węzeł trzymany przez kilkanaście procesów Chrome (liczy się raz). Naprawa: restart procesu
trzymającego plik, nie kasowanie czegokolwiek.

### Przepis 5. Kto trzyma plik, katalog albo port

```bash
lsof -nP /sciezka/plik            # własne procesy; sudo — wszystkie
lsof -nP +D katalog | head        # rekurencyjnie (wolne na dużych drzewach)
ss -ltnp 'sport = :16000'          # kto słucha na porcie (z sudo — także cudze procesy)
fuser -v /sciezka/plik
```

„Device or resource busy” przy odmontowaniu albo „Text file busy” przy podmianie binarki → `lsof`
na ścieżce. Port zajęty przy starcie serwera testowego → `ss -ltnp`, zatrzymaj własny proces po PID.

### Przepis 6. Bezpieczne zatrzymanie procesu w tle (i sprawdzenie, że naprawdę się skończył)

```bash
serwer --port 16010 & PID=$!
# … praca …
kill "$PID"                                   # SIGTERM: proces może posprzątać
for i in $(seq 50); do kill -0 "$PID" 2>/dev/null || break; sleep 0.1; done
kill -0 "$PID" 2>/dev/null && { echo "nie reaguje na TERM — KILL"; kill -9 "$PID"; }
wait "$PID" 2>/dev/null                        # zbiera kod wyjścia, nie zostawia zombie
```

Sprawdzone: `sleep 100` zakończył się po pierwszym TERM. Zasady: najpierw TERM, KILL dopiero po
odczekaniu (KILL nie daje szansy zapisania danych — baza po KILL robi odtwarzanie przy starcie);
zatrzymuj **po PID**, nie po nazwie — `pkill -f wzorzec` trafia też własną powłokę i cudze procesy
(`pkill -x` nie dopasuje nazw dłuższych niż 15 znaków). Usługa z pidfile: `kill "$(cat plik.pid)"`.
Proces, który nie kończy się nawet po KILL, wisi w stanie `D` (czeka na dysk/NFS/FUSE) —
`ps -o pid,stat,wchan:30 -p PID`.

### Przepis 7. Ograniczenie czasu polecenia

```bash
timeout 3 sleep 10; echo $?        # 124 = przekroczono czas
timeout -k 5 300 program …         # po 300 s TERM, po kolejnych 5 s KILL
```

Kod 124 odróżnia „przekroczono czas” od błędu programu. `-k` jest konieczne dla programów
ignorujących TERM (np. `soffice`). W skrypcie czekającym na gotowość serwera zamiast `sleep 10`
odpytuj w pętli z limitem: `for i in $(seq 50); do curl -sf http://127.0.0.1:16010/ && break; sleep 0.2; done`.

### Przepis 8. Drzewo procesów i procesy osierocone

```bash
ps -o pid,ppid,stat,etime,cmd --forest -u "$USER" | cut -c1-120
ps -eo stat,pid,ppid,cmd | awk '$1 ~ /^Z/'      # zombie: rodzic nie zrobił wait
```

Stan: `R` działa, `S` śpi, `D` czeka nieprzerywalnie (I/O), `Z` zombie, `T` zatrzymany. Zombie nie
zajmuje pamięci; przeszkadza tylko, gdy jest ich tysiące — zabić trzeba rodzica. Serwery testowe po
zakończonych próbach: `ps -o pid,etime,cmd -u "$USER" | grep -E 'postgres|node|python -m http'` —
długi `etime` to zapomniane procesy.

### Przepis 9. Daty, strefy czasowe, arytmetyka

```bash
date '+%Y-%m-%d_%H%M%S'                                   # znacznik do nazwy pliku
date -d '+7 days' +%F                                     # termin za 7 dni
date -d 'next monday 09:00' '+%F %T %Z'                   # → 2026-10-05 09:00:00 UTC
TZ=Europe/Warsaw date -d '2026-10-25 01:30 UTC' '+%F %T %Z'   # → 2026-10-25 02:30:00 CET
date -u -d 'TZ="Europe/Warsaw" 2026-10-25 02:30' '+%F %T %Z'  # → 2026-10-25 00:30:00 UTC
date -d @1735689600 -u '+%F %T'                           # znacznik Unix → 2025-01-01 00:00:00
echo $(( ($(date -d 2026-12-24 +%s) - $(date +%s)) / 86400 ))   # dni do daty
```

Serwer działa w UTC — „godzina 9:00” dla klienta to `TZ=Europe/Warsaw`. Zapis
`date -d '2026-10-25 02:30 Europe/Warsaw'` daje `invalid date`; strefę wejścia podaje się jako
`TZ="Europe/Warsaw"` na początku napisu. 25.10.2026 (zmiana czasu) godzina 02:30 lokalna występuje
dwa razy — zapisuj terminy w UTC albo z przesunięciem (`+%FT%T%:z`).

### Przepis 10. Kim jestem, gdzie jestem, co uruchomię

```bash
id; hostname; uname -r
command -v find; type -a find       # w sesji Claude `find`/`grep` to funkcje powłoki
```

`which` szuka tylko w PATH; `type -a` pokazuje też funkcje i aliasy — w sesji Claude `find` jest
funkcją (bfs), a `grep` funkcją (ugrep). W skryptach i pomiarach pisz `/usr/bin/find`,
`/usr/bin/grep`, żeby wynik nie zależał od powłoki.

### Przepis 11. Dyski i punkty montowania

```bash
lsblk -o NAME,SIZE,TYPE,MOUNTPOINTS,MAJ:MIN
findmnt -T "$TMPDIR" -no SOURCE,FSTYPE,TARGET     # na jakim systemie plików leży katalog
df -h --output=source,size,used,avail,pcent,target -x tmpfs -x overlay
```

`findmnt -T` rozstrzyga, czy dwa katalogi są na tym samym systemie plików (ważne dla `mv` bez
kopiowania i dla kosza). `MAJ:MIN` przyda się do wyników `bpftrace` (urządzenie `259:0` = NVMe).

### Przepis 12. `sync` przed odczytem wyniku z innego procesu albo odłączeniem dysku

```bash
sync -f plik_wynikowy      # tylko system plików tego pliku, nie wszystkie dyski
```

Między procesami na jednej maszynie `sync` nie jest potrzebne (pamięć podręczna jest wspólna).
Potrzebne przed odłączeniem nośnika, przed twardym restartem i przed zrobieniem migawki dysku.

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt wisi na `top` | brak trybu wsadowego | `top -bn1` |
| „mało pamięci”, bo `wolne` 2 GB | pamięć podręczna liczona jako zajęta | patrz na „dostępne” |
| `%CPU` procesu wysoki, a serwer luźny | średnia z całego życia (`ps`) | drugi pomiar `top -bn2 -d1` |
| `df` 100%, `du` pokazuje mniej | skasowane, otwarte pliki | przepis 4, restart procesu |
| `lsof` pusty, a plik jest zajęty | bez `sudo` widać tylko własne procesy | `sudo lsof …` |
| `kill` przeszedł, port nadal zajęty | proces jeszcze się kończy albo to inny PID | pętla z `kill -0` (przepis 6), `ss -ltnp` |
| `pkill -f nazwa` zabił sesję | wzorzec pasuje do własnej powłoki | zatrzymuj po PID |
| godzina terminu przesunięta o 1–2 h | serwer w UTC | `TZ=Europe/Warsaw date …` |
| `which find` pokazuje coś innego niż działa | funkcja powłoki | `type -a`, pełna ścieżka |

## 5. Łączenie z innymi skillami

- `bpftrace` — gdy trzeba zobaczyć zdarzenia (krótkie procesy, opóźnienia dysku, sygnały).
- `narzedzia-pliki-katalogi` — `du`, `df`, porządki w katalogach po diagnozie miejsca.
- `narzedzia-archiwa-siec` — `ss`, `mtr`, `dig` dla problemów sieciowych.
- `lnav` — przegląd dzienników (`journalctl -o short-iso > log.txt`) po diagnozie.
- `shell-potoki-rownolegle` — dobór `-j` w `parallel` według przepisu 1.

## 6. Licencja

GNU coreutils (`date`, `sleep`, `sync`, `uname`, `id`, `hostname`), util-linux (`lsblk`, `findmnt`,
`kill`), procps-ng (`ps`, `top`, `free`, `uptime`, `vmstat`), lsof — licencje GPL, bez ograniczeń
użycia komercyjnego.

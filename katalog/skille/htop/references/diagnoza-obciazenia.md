---
skill: htop
danaco-id: danaco-id-0281
program: htop
plik: references/diagnoza-obciazenia.md
temat: "Diagnoza obciążenia serwera w trybie wsadowym: load, PSI, pamięć dostępna, migawka top, progi decyzji przed ciężkim zadaniem"
---

# Diagnoza obciążenia serwera bez htop

## Kiedy czytać ten plik

Czytaj go, gdy trzeba ocenić, czy serwer jest przeciążony, zanim uruchomisz ciężkie zadanie (model AI, render,
kompilację), gdy pytasz, co zjada CPU lub pamięć, albo gdy `htop` nie wchodzi w grę, bo sesja nie ma terminala. Polecenia
podglądu procesów i drzewa opisuje `references/procesy-tryb-wsadowy.md`.

## Trzy pytania dla każdego zasobu

1. **Wykorzystanie:** ile jest zajęte (`top`, `free`, `df`).
2. **Nasycenie:** czy coś czeka w kolejce (`/proc/pressure/*`, load względem liczby rdzeni, procesy w stanie `D`).
3. **Błędy:** czy jądro coś zgłasza (`journalctl -k`: OOM, błędy dysku).

Wykorzystanie bez nasycenia nie jest problemem. Dziewięćdziesiąt procent pamięci zajęte przez pamięć podręczną to
zdrowy serwer, a nie brak pamięci.

## Narzędzia i pułapki

| Narzędzie | Pytanie | Pułapka |
|---|---|---|
| `uptime`, `/proc/loadavg` | czy jest kolejka do CPU lub dysku | load liczy też procesy czekające na dysk (stan D) |
| `cat /proc/pressure/{cpu,memory,io}` | czy zadania faktycznie czekają (PSI) | czytaj `avg10` i `avg60`, nie `total` |
| `free -m` | ile pamięci dostanie nowy proces | patrz na kolumnę "dostępne", nie "wolne" |
| `ps -eo ... --sort` | które procesy, ile CPU i RSS | `%CPU` w `ps` to średnia z całego życia procesu |
| `top -bn1` | migawka bieżącego CPU | bez `-b` wisi w skrypcie; pierwszy pomiar jest przybliżony |

## Liczby referencyjne danaco-nexus

Pomiary z 01.10.2026:

- 32 wątki CPU (`nproc`), 125 GiB RAM, 16 GiB swap (dwie partycje po 8 GiB), jądro 7.0.0-34, strefa systemu UTC.
- Typowy stan wieczorny: load 4–6, PSI cpu `some avg10` około 0,0; `free -m`: użyte 15 GB, wolne 21 GB, bufory i cache 93 GB,
  dostępne 113 GB; swap zajęty 11,5 GB (stare, nieużywane strony: `vmstat 1` pokazywał `si` i `so` równe 0).
- Dyski: `/` 30 GB (52%), `/danaco` 1,7 TB (82%, około 300 GB wolne), `/tmp` tmpfs 63 GB.
- Największe procesy: maszyna wirtualna `windows` (7,8 GB RSS, 60% jednego rdzenia), `java` (LanguageTool), przeglądarki
  Chrome, procesy Claude Code.

Liczby mogą się zmienić; przed decyzją wykonaj pomiar.

## Czy mogę teraz puścić ciężkie zadanie

```bash
nproc; cat /proc/loadavg
cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io
free -m | awk '/^Pam|^Mem/ {print "dostępne MB:", $7}'
df -h --output=avail,target / /danaco "$TMPDIR"
```

Decyzja według progów:

| Wskaźnik | Próg | Wniosek |
|---|---|---|
| load (1 min) | poniżej połowy wątków (16) i PSI cpu `some avg10` poniżej 10 | CPU wolne |
| PSI cpu `some avg10` | powyżej 25 | zadania realnie czekają; ogranicz wątki (`--threads 8`, `OMP_NUM_THREADS=8`) i użyj `nice -n 19 ionice -c3` |
| pamięć dostępna | co najmniej 2 razy rozmiar modelu | można uruchomić |
| PSI memory `full avg10` | powyżej 0 | system zwalnia przez brak pamięci; nie dokładaj |
| PSI io `full avg10` | powyżej 5 | dysk nasycony; odłóż ciężkie I/O lub `ionice -c3` |
| wolne miejsce na dysku wyniku | co najmniej 2 razy spodziewany wynik | można |

Load 24 przy 32 wątkach to jeszcze nie przeciążenie. Decyzję oprzyj na PSI, a nie na samym load.

## Co zjada CPU: migawka bieżąca

```bash
top -bn2 -d1 -o %CPU | awk '/^top -/{n++} n==2' | sed -n '7,17p'
ps -eo pid,user,pcpu,etime,comm --sort=-pcpu | head
```

`ps` pokazał `windows 62,6%`, ale to średnia z ponad doby. Do pytania "co jest gorące teraz" użyj drugiej próbki `top`,
bo pierwsza liczy od startu `top` i bywa myląca. Wywołanie `top -bn1` trwa około 0,2 s. Procesy krótkotrwałe (setki
`exec` na sekundę) nie złapią się w `top`; do nich służy skill `bpftrace`.

## Co zjada pamięć

```bash
ps -eo pid,user,rss,comm --sort=-rss | head -6
free -m; vmstat 1 5
sudo journalctl -k --since -7d | grep -i 'out of memory'
```

RSS liczy pamięć współdzieloną w każdym procesie osobno, więc dziesięć procesów Chrome nie zajmuje dziesięciokrotności
RSS. Zajęty swap przy `si` i `so` równych 0 to tylko odłożone, nieużywane strony. RSS jednego procesu rosnący z minuty
na minutę wskazuje wyciek; sprawdź `ps -o rss= -p PID` kilka razy w odstępach.

## Gdzie to działa

W sesji konta (admin, agent) widzisz cały serwer; `sudo` daje pełne `lsof` i dziennik jądra. W piaskownicy `run_program`
agenta Nexusa widać tylko procesy własnego zadania, a `free`, `uptime` i `/proc/pressure` nadal pokazują całą maszynę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `htop` · danaco-id-0281 · plik `references/diagnoza-obciazenia.md`

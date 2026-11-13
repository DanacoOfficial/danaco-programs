---
skill: free
danaco-id: danaco-id-0270
program: free
plik: references/decyzja-o-ciezkim-zadaniu-i-diagnoza.md
temat: "Czy puścić ciężkie zadanie: pamięć, CPU, dysk i nasycenie (PSI); który proces zjada pamięć; OOM; liczby referencyjne serwera"
---

# Decyzja o ciężkim zadaniu i diagnoza pamięci

## Kiedy czytać ten plik

Czytaj go przed uruchomieniem modelu AI, renderu lub kompilacji, gdy serwer „zwolnił”, gdy trzeba ustalić,
który proces zjada pamięć albo gdy sprawdzasz, czy pamięć była przyczyną zabicia procesu.

## Trzy pytania dla zasobu

1. **Wykorzystanie.** Ile zajęte (`free`, `top`, `df`).
2. **Nasycenie.** Czy coś czeka w kolejce (`/proc/pressure/*`, obciążenie względem liczby rdzeni, procesy w
   stanie `D`).
3. **Błędy.** Czy jądro coś zgłasza (`journalctl -k`: OOM, błędy dysku).

Wykorzystanie bez nasycenia nie jest problemem.

## Przepis: czy mogę puścić ciężkie zadanie

```bash
nproc; cat /proc/loadavg
cat /proc/pressure/cpu /proc/pressure/memory /proc/pressure/io
LC_ALL=C free -m | awk '/^Mem:/ {print "dostepne MB:", $7}'
df -h --output=avail,target / /danaco-nexus "$TMPDIR"
```

Decyzja:

| Sprawdzenie | Warunek zgody |
|---|---|
| CPU | obciążenie (1 min) poniżej połowy wątków i PSI cpu `some avg10` poniżej 10 |
| pamięć | `available` co najmniej dwukrotność rozmiaru modelu (model, bufory, zapas dla innych) |
| pamięć, nasycenie | PSI memory `full avg10` równe 0; wartość większa oznacza, że system już zwalnia |
| dysk, nasycenie | PSI io `full avg10` poniżej 5; w przeciwnym razie odłóż ciężkie I/O albo `ionice -c3` |
| miejsce na dysku wyniku | co najmniej dwukrotność spodziewanego wyniku |

Przy PSI cpu `some avg10` powyżej 25 zadania realnie czekają: ogranicz wątki (`--threads 8`,
`OMP_NUM_THREADS=8`) i uruchom z `nice -n 19 ionice -c3`. Czytaj `avg10` i `avg60`, nie `total`.

## Co zjada pamięć

```bash
ps -eo pid,user,rss,comm --sort=-rss | head -6
LC_ALL=C free -m
vmstat 1 5
sudo journalctl -k --since -7d | grep -i 'out of memory'
```

- `ps` pokazuje RSS w KiB. RSS liczy pamięć współdzieloną w każdym procesie osobno: dziesięć procesów Chrome
  nie zajmuje 10 razy RSS.
- `vmstat 1 5`: `si` i `so` większe od zera w kolejnych sekundach oznaczają aktywny swap.
- Dziennik jądra z frazą „out of memory” wskazuje ofiary OOM-killera.
- Rosnący RSS jednego procesu z minuty na minutę sugeruje wyciek: `ps -o rss= -p PID` w odstępach.

Która aplikacja zjada pamięć: `ps aux --sort=-rss | head` albo `top -b -n 1`.

## Liczby referencyjne serwera danaco-nexus

Sprawdzone 01.10.2026:

| Element | Wartość |
|---|---|
| wątki CPU (`nproc`) | 32 |
| RAM | 125 GiB |
| swap | 16 GiB (dwie partycje po 8 GiB) |
| typowy stan wieczorny | użyte 15 GB, wolne 21 GB, buf/cache 93 GB, dostępne 113 GB |
| zajęty swap | 11,5 GB przy `si` i `so` równym 0 |
| dyski | `/` 30 GB, `/danaco-nexus` 1,7 TB, `/tmp` tmpfs 63 GB |
| największe procesy | maszyna wirtualna `windows` (7,8 GB RSS), `java`, przeglądarki, procesy Danaco Code CLI |

## Gdzie co widać

W sesji konta `danaco-official` widać cały serwer; `sudo` daje pełny dziennik jądra. W piaskownicy `run_program`
agenta widać tylko procesy własnego zadania, a `free`, `uptime` i `/proc/pressure` nadal pokazują całą
maszynę.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zadanie zabite bez komunikatu | OOM-killer | `journalctl -k` i frazą „out of memory” |
| serwer zwolnił, a pamięć „wolna” | nasycenie CPU lub dysku | PSI, `top`, `vmstat` |
| model nie mieści się mimo `free` | porównanie z `free`, nie z `available` | kolumna `available` |
| zadanie zalewa CPU | domyślna liczba wątków | `--threads`, `nice`, `ionice` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `free` · danaco-id-0270 · plik `references/decyzja-o-ciezkim-zadaniu-i-diagnoza.md`

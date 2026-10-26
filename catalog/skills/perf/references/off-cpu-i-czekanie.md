---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/off-cpu-i-czekanie.md
temat: "Czekanie zamiast liczenia: jak to rozpoznać w perf stat, offcputime-bpfcc i bpftrace, dowód zysku z usunięcia czekania"
---

# Off-CPU: gdy program czeka

## Kiedy czytać ten plik

Gdy `pomiar.py` pokazał wykorzystanie procesora poniżej 0,3, gdy usługa jest wolna przy niskim obciążeniu
albo gdy `perf record` nie wskazuje niczego znaczącego. `perf record` próbkuje **tylko to, co działa na
procesorze**; czasu snu, I/O i blokad w nim nie ma. Profil CPU programu czekającego jest poprawny i
nie mówi nic o przyczynie.

## Rozpoznanie w `perf stat`

Próba: 20 razy `sleep(0,05)` w Pythonie. Czas zegarowy 1037 ms, `task-clock` 18,5 ms, wykorzystanie
0,02 (procesor zajęty 2% czasu), skok przełączeń kontekstu przy małej pracy. Hipoteza skryptu:
czekanie. Profil CPU takiego programu ma kilkanaście milisekund próbek i nic nie wyjaśnia.

## Gdzie czeka: `offcputime-bpfcc`

```bash przepis-bez-uruchomienia
# powód: wymaga procesu i uprawnień eBPF (nakładka sama woła sudo; nie pisz sudo przed nazwą)
offcputime-bpfcc -p "$PID" -m 1000 5 > "$TMPDIR/offcpu.txt"
```

Program (osobny wpis i skill `offcputime-bpfcc`) sumuje czas poza procesorem według stosu. W próbie
`czekanie.py` przez 3 s pomiaru: stos `clock_nanosleep ← time_sleep ← _PyEval_EvalFrameDefault`, suma
`python3 (PID)` 2 953 223 µs, czyli 98% czasu. To jest dowód: program śpi, a nie liczy.
Pułapki wpisu: ramki jądra mają fałszywe nazwy (`kptr_restrict=2`), a ramki Pythona i JIT bywają
`[Missed User Stack]`. Wiarygodne: nazwa wywołania systemowego u góry stosu (`clock_nanosleep`,
`futex`, `read`, `epoll_wait`, `io_schedule`) i suma czasu.

| Wywołanie na szczycie stosu | Czeka na |
|---|---|
| `clock_nanosleep`, `nanosleep` | sen (`sleep`, odstęp ponowień) |
| `futex` | blokadę, wątek, zmienną warunkową |
| `read`, `recvfrom`, `epoll_wait` | sieć, potok, gniazdo |
| `io_schedule`, `ext4_*` | dysk |

Wywołania systemowe procesu zlicza też `strace -c -f -p PID` (spowalnia proces; krótko i na własnym
programie). Własne sondy i histogramy opóźnień: `bpftrace` (osobny wpis).

## Co jest w kolejce na procesor

Wątek gotowy do pracy, który czeka na wolny rdzeń, nie jest „off-CPU z własnej winy": to przeciążenie
serwera. Rozpoznanie: `runqlat-bpfcc` (osobny wpis) albo obciążenie `uptime` wyższe od liczby rdzeni
(w próbach 100–140 przy 32 rdzeniach). Wtedy czas zegarowy jest zawyżony, a czas procesora nie.

## Dowód zysku po usunięciu czekania

Poprawka: 20 żądań po kolei → pula 10 wątków. Pomiar:

| metryka | przed | po | zysk |
|---|---|---|---|
| czas zegarowy | 1112 ms | 175 ms | 6,3x |
| czas procesora | 34 ms | 30 ms | 1,2x |

Zysk widać **tylko** w czasie zegarowym; liczniki procesora stoją w miejscu, bo praca jest ta sama.
Przy czekaniu nie wolno więc mierzyć zysku `task-clock` (wynik wyglądałby na brak poprawy) ani
raportować go bez liczby powtórzeń i obciążenia serwera.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/off-cpu-i-czekanie.md`

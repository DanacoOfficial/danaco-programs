---
name: top
description: "Bieżące obciążenie serwera i procesów (procps-ng 4.0.4) w trybie wsadowym: średnie obciążenie, rozkład CPU (us, sy, wa, st), pamięć i swap, procesy posortowane po CPU albo pamięci. Używaj zawsze, gdy trzeba ustalić, co zjada CPU teraz, dlaczego serwer zwolnił, czy obciążenie to procesor czy oczekiwanie na dysk (wa), albo zapisać migawkę obciążenia w skrypcie lub raporcie. W skrypcie i w sesji agenta wyłącznie top -b -n N, bo tryb interaktywny zawiesza wywołanie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, tylko tryb wsadowy -b; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0352
  program: top
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "procps-ng 4.0.4"
---

# top — bieżące obciążenie w trybie wsadowym

`top` próbkuje stan systemu co zadany odstęp. Agent używa go wyłącznie w trybie wsadowym (`-b`)
z liczbą próbek (`-n`), bo tryb interaktywny czeka na klawiaturę i zawiesza wywołanie.

## Kiedy `top`, a kiedy inny program

| Pytanie | Program |
|---|---|
| co zużywa CPU teraz | `top -b -n 2 -d 1`, druga próbka |
| migawka procesów do skryptu, stały format | `ps -eo …` |
| historia: kto obciążał w nocy | `atop -r`, `sar` |
| obciążenie dysków na urządzenie | `iostat` (alias `sar`) |
| I/O na proces na żywo | `iotop-c` |
| nasycenie zasobów | `/proc/pressure/{cpu,memory,io}` |

## Zasady

1. Pierwsza próbka `top` liczy `%CPU` od startu procesu i bywa myląca. Bierz drugą: `-n 2 -d 1`
   i odfiltruj blok od drugiego nagłówka `top -`.
2. Nagłówki są po polsku przy `LANG=pl_PL` (`%MEM` to `%PAM`, `RES` to `REZ`), a `-o %MEM` wtedy nie
   działa. W skryptach zawsze `LC_ALL=C`.
3. Średnie obciążenie porównuj z liczbą wątków (`nproc`, na danaco-nexus 32). Obciążenie liczy także
   procesy czekające na dysk (stan `D`), więc wysoki load przy wysokim `wa` to dysk, nie CPU.
4. Wiersz `%Cpu(s)`: `us` programy, `sy` jądro, `ni` procesy z `nice`, `wa` oczekiwanie na I/O,
   `st` czas zabrany przez hiperwizor (na serwerze fizycznym 0).

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-b` | tryb wsadowy (wymagany w skryptach) |
| `-n N` | liczba próbek |
| `-d S` | odstęp między próbkami w sekundach (ułamki dozwolone) |
| `-o POLE` | sortowanie (`%CPU`, `%MEM`, `TIME+`), tylko z `LC_ALL=C` |
| `-p PID[,PID]` | tylko wskazane procesy |
| `-u konto` | tylko procesy konta |
| `-E g` / `-e m` | jednostki pamięci w nagłówku / w kolumnach |
| `-H` | wątki zamiast procesów |
| `-c` | pełna linia poleceń |
| `-w 200` | szerokość wiersza w trybie wsadowym |

## Przepisy

### Przepis 1. Migawka obciążenia: nagłówek z pięcioma wierszami

```bash przepis
LC_ALL=C top -b -n 1 | head -5
# oczekiwane: load average
# oczekiwane: MiB Mem
```

### Przepis 2. Druga próbka: bieżące CPU zamiast średniej od startu

```bash przepis
LC_ALL=C top -b -n 2 -d 0.5 -o %CPU | awk '/^top -/{n++} n==2' | sed -n '7,12p'
# oczekiwane: COMMAND
```

### Przepis 3. Procesy według pamięci, jednostki w GiB

```bash przepis
LC_ALL=C top -b -n 1 -o %MEM -E g -e m | sed -n '4p;7,9p'
# oczekiwane: GiB Mem
# oczekiwane: %MEM
```

### Przepis 4. Jeden wskazany proces

```bash przepis
sleep 40 & P=$!
LC_ALL=C top -b -n 1 -p "$P" | tail -1
kill "$P"
# oczekiwane: sleep
```

### Przepis 5. Udział oczekiwania na dysk (wa) jako liczba

```bash przepis
LC_ALL=C top -b -n 2 -d 0.5 | awk -F'[ ,]+' '/^%Cpu/ {for (i=1;i<NF;i++) if ($(i+1)=="wa") w=$i} END {print "wa=" w}'
# oczekiwane: wa=
```

`wa` powyżej kilku procent przy wysokim obciążeniu kieruje diagnozę do dysków: `iostat -x 1 3`,
`iotop-c`, `biolatency-bpfcc`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wywołanie wisi | tryb interaktywny | `-b -n 1` |
| `-o %MEM` zgłasza błąd pola | nagłówki po polsku | `LC_ALL=C` |
| proces ma 100% CPU w pierwszej próbce, potem 0 | pierwsza próbka liczona od startu | druga próbka |
| procesy krótkotrwałe nie pojawiają się | żyją krócej niż odstęp próbkowania | `execsnoop-bpfcc`, `atop` |
| `%CPU` powyżej 100 | proces wielowątkowy, 100 = jeden wątek | podziel przez liczbę wątków |

## Powiązane programy

`ps` (migawka do skryptu), `uptime` (średnie obciążenie), `free` (pamięć), `atop` (historia procesów),
`sar` (historia systemu), `iotop-c` (I/O procesów).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `top` · danaco-id-0352 · plik `SKILL.md`

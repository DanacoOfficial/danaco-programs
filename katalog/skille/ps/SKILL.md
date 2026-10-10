---
name: ps
description: "Migawka procesów serwera (procps-ng 4.0.4): wybrane kolumny (-o), sortowanie po pamięci i CPU (--sort), wybór po PID (-p), nazwie (-C) i koncie (-u), drzewo procesów (--forest), stan procesu (R, S, D, Z), czas działania (etimes). Używaj zawsze, gdy pytanie brzmi: czy proces albo usługa działa, który proces zjada pamięć, od kiedy działa proces, jaka jest jego pełna linia poleceń, czy są procesy zombie albo zawieszone na dysku (stan D), a także w skryptach, które muszą znaleźć PID przed zatrzymaniem procesu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, widzi procesy wszystkich kont; w piaskownicy run_program tylko procesy zadania; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0319
  program: ps
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "procps-ng 4.0.4"
---

# ps — migawka procesów

`ps` wypisuje stan procesów w jednej chwili. Nadaje się do skryptów (stały format, własne kolumny),
w przeciwieństwie do `top`, który pokazuje obraz zmieniający się w czasie.

## Kiedy `ps`, a kiedy inny program

| Pytanie | Program |
|---|---|
| czy proces działa, jaki ma PID, od kiedy działa | `ps -C nazwa -o pid,etimes,cmd` albo `pgrep -a` |
| który proces zużywa najwięcej pamięci | `ps -eo pid,user,rss,comm --sort=-rss` |
| co zużywa CPU teraz (nie średnio od startu) | `top -b -n 2 -d 1` (druga próbka) |
| otwarte pliki i porty procesu | `lsof -p PID`, `ss -ltnp` |
| historia obciążenia procesów (kto obciążał o 3:00) | `atop -r` |
| procesy krótkotrwałe, których `ps` nie złapie | `execsnoop-bpfcc` |

## Zasady

1. Kolumna `%CPU` w `ps` to średnia z całego życia procesu. Proces, który dobę temu liczył, a teraz
   śpi, nadal ma wysokie `%CPU`. Bieżące obciążenie pokazuje druga próbka `top`.
2. `RSS` liczy pamięć współdzieloną w każdym procesie osobno: dziesięć procesów przeglądarki nie zajmuje
   dziesięciokrotności RSS.
3. Komunikaty i nagłówki są po polsku (`LANG=pl_PL`), a `ps --help` w tej lokalizacji nie działa.
   W skryptach ustaw `LC_ALL=C` i pomiń nagłówki przez `=` po nazwie kolumny (`-o pid=`).
4. `ps aux | grep nazwa` znajduje też sam `grep`. Szukaj przez `ps -C nazwa` (dokładna nazwa
   polecenia, do 15 znaków) albo `pgrep -a -f wzorzec`.
5. Wiersze poleceń innych kont mogą zawierać hasła i tokeny. Nie przepisuj ich do raportów.

## Kolumny i opcje używane najczęściej

| Element | Znaczenie |
|---|---|
| `-e` | wszystkie procesy |
| `-p PID`, `-C nazwa`, `-u konto` | wybór po PID, nazwie polecenia, koncie |
| `-o pid,ppid,user,stat,etimes,rss,pcpu,cmd` | własne kolumny; `kolumna=` bez nagłówka |
| `--sort=-rss`, `--sort=-pcpu` | sortowanie malejąco (minus) |
| `--forest` | drzewo rodzic–dziecko |
| `-L` | wątki (kolumna `lwp`) |
| `-ww` | pełne wiersze poleceń bez obcinania |
| `etimes`, `lstart` | czas działania w sekundach, data startu |
| `stat` | `R` działa, `S` śpi, `D` czeka na I/O, `Z` zombie, `T` zatrzymany |
| `wchan:30` | funkcja jądra, na której proces czeka (przy stanie `D`) |

## Przepisy

### Przepis 1. Proces działa: PID, stan i czas działania

```bash przepis
sleep 30 & P=$!
LC_ALL=C ps -o pid=,stat=,comm= -p "$P"
kill "$P"
# oczekiwane: sleep
```

### Przepis 2. Wyszukanie po nazwie bez trafienia w grep

```bash przepis
sleep 31 & P=$!
LC_ALL=C ps -C sleep -o pid= | grep -qw "$P" && echo znaleziony
kill "$P"
# oczekiwane: znaleziony
```

### Przepis 3. Procesy według zużycia pamięci

```bash przepis
LC_ALL=C ps -eo pid,user,rss,comm --sort=-rss | head -4
# opcja-spoza-pomocy: --sort — ps(1), pomoc po polsku nie wypisuje długich opcji
# oczekiwane: RSS COMMAND
```

### Przepis 4. Czas działania w sekundach (do progów w skryptach)

```bash przepis
sleep 33 & P=$!; sleep 1.2
s=$(ps -o etimes= -p "$P" | tr -d ' ')
kill "$P"
[ "$s" -ge 1 ] && echo "dziala-od-sekund=$s"
# oczekiwane: dziala-od-sekund=
```

### Przepis 5. Liczba procesów w każdym stanie (zombie, czekające na dysk)

```bash przepis
LC_ALL=C ps -eo stat= | cut -c1 | sort | uniq -c | awk '{print $2"="$1}' | tr '\n' ' '; echo
# oczekiwane: S=
```

Wiele procesów w stanie `D` przy wysokim obciążeniu oznacza kolejkę do dysku, nie do CPU. Zombie (`Z`)
nie zajmują pamięci; usuwa je dopiero zakończenie albo `wait` rodzica.

### Przepis 6. Drzewo własnych procesów

```bash przepis
sleep 34 & P=$!
LC_ALL=C ps -o pid=,cmd= --forest -u "$(id -un)" | awk -v p="$P" '$1 == p' | grep -qF '\_ sleep 34' && echo dziecko-powloki
kill "$P"
# opcja-spoza-pomocy: --forest — ps(1)
# oczekiwane: dziecko-powloki
```

### Przepis 7. Na czym czeka proces w stanie D

```bash przepis-bez-uruchomienia
# powód: wymaga procesu zawieszonego na I/O w chwili diagnozy
ps -eo pid,stat,wchan:30,cmd | awk '$2 ~ /^D/'
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ps --help` zwraca „nieznana długa opcja” | lokalizacja polska | `LC_ALL=C ps --help all`, `man ps` |
| proces ma 60% CPU, a serwer jest luźny | średnia z całego życia | `top -b -n 2 -d 1` |
| skrypt nie znajduje kolumny | nagłówki po polsku | `LC_ALL=C`, `-o kolumna=` |
| `ps -C nazwa` nic nie znajduje | nazwa dłuższa niż 15 znaków jest obcinana | `pgrep -a -f wzorzec` |
| obcięta linia poleceń | szerokość terminala | `-ww` |

## Aliasy

`pgrep` (PID po nazwie lub wzorcu, `-a` pełne polecenie, `-u konto`) i `pkill` (sygnał po nazwie)
pochodzą z tego samego pakietu. Przed `pkill` zawsze uruchom `pgrep -a` z tym samym wzorcem: `pkill -f`
potrafi trafić we własną powłokę. Bezpieczniej zatrzymywać proces po PID: `kill PID`, odczekać,
dopiero potem `kill -9`.

## Powiązane programy

`top` (bieżące CPU), `lsof` (otwarte pliki), `ss` (porty), `atop` (historia procesów), `free` (pamięć),
`execsnoop-bpfcc` (procesy krótkotrwałe).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ps` · danaco-id-0319 · plik `SKILL.md`

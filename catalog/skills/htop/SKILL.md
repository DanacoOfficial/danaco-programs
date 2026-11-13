---
name: htop
description: "Interaktywny podgląd procesów, rdzeni CPU, pamięci, swapu i obciążenia na żywo (htop 3.4.1): sortowanie (-s), filtr nazwy (-F), wybrane PID (-p), procesy użytkownika (-u), drzewo (-t), tryb tylko do odczytu (--readonly) i liczba odświeżeń (-n). Sięgaj po ten skill, gdy człowiek chce obserwować serwer w terminalu albo w tmux, gdy trzeba pokazać obłożenie każdego z 32 rdzeni jednym obrazem, albo gdy agent ma zrobić zrzut ekranu htop jako tekst — skrypt paczki rysuje go w pseudoterminalu bez zawieszania sesji. Liczby do skryptów dają ps i top -b, nasycenie /proc/pressure, historię sar."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie w terminalu; bez terminala tylko przez scripts/htop-ekran.sh; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0281
  program: htop
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.4.1"
---

# htop

`htop` 3.4.1 rysuje pełnoekranowy widok w terminalu i czeka na klawisze. Uruchomiony wprost w sesji
agenta, potoku albo zadaniu w tle nie ma terminala i nie zakończy się sam. Dwie bezpieczne drogi:

- człowiek w swoim terminalu lub w `tmux`: `htop -u danaco-official -t`;
- agent: `scripts/htop-ekran.sh [opcje]` — uruchamia `htop -n 1 --readonly` w pseudoterminalu
  (`script`) i oddaje jeden ekran jako tekst (rdzenie, pamięć, swap, load, lista procesów).

## Kiedy htop, a kiedy inny program

| Potrzeba | Program |
|---|---|
| obserwacja na żywo przez człowieka, drzewo i filtr | `htop` |
| obraz obłożenia każdego rdzenia i pamięci w raporcie | `scripts/htop-ekran.sh` |
| liczby do skryptu (PID, %CPU, RSS) | `ps -eo … --sort=-pcpu`, `top -b -n 1` |
| nasycenie CPU, pamięci, dysku | `cat /proc/pressure/{cpu,memory,io}` |
| historia obciążenia | `sar` |
| zatrzymanie procesu | `kill` po PID (w htop klawisz F9 — `--readonly` go wyłącza) |

## Opcje

| Opcja | Działanie |
|---|---|
| `-u [UŻYTKOWNIK]` | tylko procesy użytkownika (bez nazwy: bieżący) |
| `-p PID[,PID]` | tylko wskazane procesy |
| `-F TEKST` | filtr po poleceniu |
| `-t` | drzewo rodzic–dziecko |
| `-s KOLUMNA` | sortowanie (`PERCENT_CPU`, `PERCENT_MEM`, `M_RESIDENT`, `TIME`; lista: `--sort-key=help`) |
| `-d N` | odświeżanie co N dziesiątych sekundy |
| `-n N` | koniec po N odświeżeniach |
| `--readonly` | bez zabijania procesów i zmiany priorytetów |
| `-C`, `-U`, `-M` | bez kolorów, bez znaków Unicode, bez myszy (czytelny zrzut tekstowy) |

## Przepisy

### Wersja i lista kolumn sortowania

```bash przepis
htop --version
htop --sort-key=help 2>&1 | grep -E '^ *PERCENT_CPU'
# oczekiwane: htop 3.4.1
# oczekiwane: PERCENT_CPU
```

### Ekran htop jako tekst dla wybranego procesu

```bash przepis
sleep 60 & P=$!
bash "$SKILL_DIR/scripts/htop-ekran.sh" -p "$P" > ekran.txt
kill "$P"; wait "$P" 2>/dev/null || true
grep -c 'Load average' ekran.txt
grep -E "^ *$P .*sleep 60" ekran.txt | grep -o 'sleep 60'
# oczekiwane: 1
# oczekiwane: sleep 60
```

### Drzewo procesów z filtrem

```bash przepis
bash -c 'sleep 61 & sleep 62 & wait' & P=$!
for _ in $(seq 100); do [ "$(pgrep -c -P "$P")" -ge 2 ] && break; sleep 0.1; done
bash "$SKILL_DIR/scripts/htop-ekran.sh" -u "$(id -un)" -t -F 'sleep 6' > drzewo.txt
pkill -P "$P"; wait "$P" 2>/dev/null || true
grep -c -E '`- sleep 6[12]' drzewo.txt
# oczekiwane: 2
```

Gałąź drzewa (`` `- ``) pokazuje, że oba `sleep` są dziećmi tej samej powłoki.

### Migawka procesów bez htop (liczby do skryptu)

```bash przepis
sh "$SKILL_DIR/scripts/migawka-procesow.sh" 3
# oczekiwane: == CPU (srednia od startu procesu) ==
# oczekiwane: dostepne MB:
```

`%CPU` z `ps` to średnia od startu procesu; bieżące zużycie pokazuje druga próbka
`top -bn2 -d1 -o %CPU` albo ekran htop.

### Obserwacja na żywo przez człowieka

```bash przepis-bez-uruchomienia
# powód: tryb interaktywny wymaga terminala człowieka i klawiatury
tmux new -s obciazenie 'htop -u danaco-official -t -s PERCENT_CPU'
```

## Czytanie ekranu

- Wiersze `0[…]`–`31[…]`: obłożenie każdego wątku CPU. `Mem` i `Swp`: użyta / całkowita pamięć.
- `Load average` z trzema średnimi; porównuj z liczbą wątków (`nproc` = 32).
- `S` = stan (`R` działa, `S` śpi, `D` czeka na dysk, `Z` zombie); `CPU%` powyżej 100 to kilka rdzeni.
- `RES` liczy pamięć współdzieloną w każdym procesie osobno — suma `RES` przekracza rzeczywiste zużycie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sesja agenta wisi po `htop` | brak terminala, htop czeka na klawisze | `scripts/htop-ekran.sh` albo `ps`/`top -b` |
| zrzut pełen sekwencji `\e[…` | surowe wyjście pseudoterminala | skrypt paczki czyści sekwencje |
| ucięte wiersze poleceń | szerokość pseudoterminala | `KOLUMNY=220 scripts/htop-ekran.sh …` |
| przypadkowe zabicie procesu | F9 w trybie interaktywnym | `--readonly` |
| ustawienia widoku nie przetrwały | htop zapisuje `~/.config/htop/htoprc` przy wyjściu | parametry podawaj opcjami |
| pełne polecenia z hasłami w raporcie | kolumna `Command` pokazuje argumenty | przed oddaniem raportu przejrzyj i wytnij sekrety |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/htop-ekran.sh` | agent potrzebuje ekranu htop jako tekstu (rdzenie, pamięć, load, lista procesów); przyjmuje opcje htop |
| `scripts/migawka-procesow.sh` | liczby do skryptu bez htop: load, procesy po CPU i RSS, dostępna pamięć |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `htop` · danaco-id-0281 · plik `SKILL.md`

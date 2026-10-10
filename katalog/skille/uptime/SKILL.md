---
name: uptime
description: "Czas pracy systemu, data ostatniego startu i średnie obciążenie z 1, 5 i 15 minut (procps-ng 4.0.4). Używaj zawsze, gdy pytanie brzmi: czy serwer był restartowany i kiedy, jak duże jest obciążenie i czy rośnie, czy można teraz puścić ciężkie zadanie, a także jako pierwszy krok diagnozy „serwer zwolnił”. Do skryptów służą -s (data startu) i /proc/loadavg; wynik średniego obciążenia zawsze porównuj z liczbą wątków (nproc) i z nasyceniem w /proc/pressure."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0358
  program: uptime
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "procps-ng 4.0.4"
---

# uptime — czas pracy i średnie obciążenie

`uptime` wypisuje godzinę, czas pracy systemu, liczbę sesji i średnie obciążenie (load average)
z 1, 5 i 15 minut. Te same liczby leżą w `/proc/loadavg`, które lepiej czytać w skryptach.

## Jak czytać średnie obciążenie

- Średnie obciążenie to liczba procesów gotowych do pracy albo czekających nieprzerywalnie na I/O
  (stan `D`). Porównuj je z liczbą wątków: na danaco-nexus `nproc` = 32.
- Wartość 1-minutowa wyższa od 15-minutowej oznacza, że obciążenie rośnie; niższa — że spada.
- Wysokie obciążenie przy niskim `us` w `top` i wysokim `wa` to kolejka do dysku, nie do CPU.
- Średnie obciążenie nie mówi, czy zadania faktycznie czekają. Rozstrzyga to PSI:
  `/proc/pressure/cpu` (`some avg10` powyżej 25 to realne czekanie na CPU).

| Pytanie | Program |
|---|---|
| kiedy był restart | `uptime -s`, `journalctl --list-boots` |
| obciążenie teraz i trend | `uptime`, `/proc/loadavg` |
| co powoduje obciążenie | `top -b -n 2 -d 1`, `ps` |
| obciążenie w przeszłości | `sar -q`, `atop -r` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-s` | data i godzina startu systemu (`RRRR-MM-DD GG:MM:SS`), stały format do skryptów |
| `-p` | czas pracy słownie (`up 1 day, 23 hours`) |
| bez opcji | pełny wiersz; liczby z przecinkiem dziesiętnym przy `LANG=pl_PL` |

## Przepisy

### Przepis 1. Data ostatniego startu w stałym formacie

```bash przepis
uptime -s | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9:]{8}$' && echo format-ok
# oczekiwane: format-ok
```

### Przepis 2. Średnie obciążenie względem liczby wątków

```bash przepis
read l1 l5 l15 _ < /proc/loadavg
awk -v l="$l1" -v n="$(nproc)" 'BEGIN {printf "obciazenie-na-watek=%.2f\n", l/n}'
# oczekiwane: obciazenie-na-watek=
```

Wynik poniżej 0,5 oznacza wolny procesor; powyżej 1 — kolejkę (sprawdź PSI i `top`).

### Przepis 3. Trend: rośnie czy spada

```bash przepis
read l1 l5 l15 _ < /proc/loadavg
awk -v a="$l1" -v c="$l15" 'BEGIN {print (a > c ? "trend=rosnie" : "trend=spada-lub-stale")}'
# oczekiwane: trend=
```

### Przepis 4. Pełny wiersz z liczbami do obliczeń

```bash przepis
LC_ALL=C uptime | grep -oE 'load average: [0-9.]+, [0-9.]+, [0-9.]+'
# oczekiwane: load average:
```

Bez `LC_ALL=C` liczby mają przecinek dziesiętny (`29,36, 20,25`) i łatwo pomylić separator liczb
z separatorem dziesiętnym.

### Przepis 5. Czy zadania faktycznie czekają na CPU (PSI)

```bash przepis
awk '/^some/ {split($2, a, "="); print "psi-cpu-avg10=" a[2]}' /proc/pressure/cpu
# oczekiwane: psi-cpu-avg10=
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| obciążenie 40, a CPU w połowie wolne | procesy w stanie `D` czekają na dysk | `top` (`wa`), `iostat -x` |
| skrypt źle parsuje liczby | przecinek dziesiętny w polskiej lokalizacji | `/proc/loadavg` albo `LC_ALL=C` |
| liczba „users” rośnie | sesje tmux, ssh i Claude Code liczą się osobno | `loginctl list-sessions` |
| alarm przy obciążeniu 30 | brak odniesienia do 32 wątków | dziel przez `nproc` |

## Powiązane programy

`top` (co obciąża), `ps` (procesy w stanie `D`), `sar` (historia obciążenia `-q`), `atop` (historia
procesów), `journalctl --list-boots` (historia startów), `free` (pamięć).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uptime` · danaco-id-0358 · plik `SKILL.md`

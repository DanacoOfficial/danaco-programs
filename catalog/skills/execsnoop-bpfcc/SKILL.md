---
name: execsnoop-bpfcc
description: "execsnoop-bpfcc (libbpf-tools z bcc 0.35.0, eBPF CO-RE): śledzi na żywo uruchomienia programów (wywołanie execve) w całym systemie z nazwą, PID, PPID, kodem powrotu i argumentami; -T czas, -t znacznik, -U i -u UID, -x także nieudane, -n i -l filtr nazwy lub argumentu, -c grupa cgroup. Nakładka sama podnosi uprawnienia przez sudo. Sięgaj po ten skill przy zleceniach: co uruchamia krótkotrwałe procesy obciążające serwer, czego nie widać w top, jakie polecenia wykonuje usługa, cron albo timer systemd, kto uruchamia podejrzane programy, audyt uruchomień w oknie czasu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie execsnoop-bpfcc (nakładka wywołuje sudo -n); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1233
  program: execsnoop-bpfcc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "bcc 0.35.0 libbpf-tools"
---

# execsnoop-bpfcc — każde uruchomienie programu

Program podpina się w jądrze pod wywołanie `execve` i wypisuje wiersz na każde uruchomienie programu:
nazwę, PID, PID rodzica, kod powrotu i argumenty. Pokazuje procesy żyjące milisekundy, których `top`
i `ps` nie zdążą zobaczyć, a które razem potrafią zająć procesor.

Najważniejsza wiedza:

- `execsnoop-bpfcc` na danaco-nexus to nakładka na binarkę CO-RE `diagnostyka/bcc-libbpf/bin/execsnoop`
  (bcc 0.35.0). Wersja Pythona z `/usr/sbin/execsnoop-bpfcc` nie działa na jądrze 7.0 (nie ma
  `sys_execve` do podpięcia kprobe), a `sudo execsnoop-bpfcc` trafia na nią przez `secure_path`.
  Uruchamiaj bez `sudo`; nakładka sama wywołuje `sudo -n`.
- Program nie ma argumentu czasu: zawsze `timeout -s INT N`, wtedy kończy się kodem 124 i zapisuje cały
  wynik.
- Program widzi tylko wywołanie systemowe `execve` przez tracepoint `syscalls`. Na danaco-nexus
  10.10.2026 uruchomienia z powłok sesji Danaco Code CLI nie trafiały do tego tracepointu, choć widział je
  `sched:sched_process_exec` w `bpftrace`. Brak procesu w wyniku nie dowodzi więc, że nie był
  uruchomiony — pełne pokrycie daje `bpftrace` z `sched:sched_process_exec` (przepis 4).

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| długotrwałe procesy i ich zużycie | `ps`, `top -b`, `pidstat` |
| wywołania systemowe jednego procesu | `strace` |
| każde uruchomienie bez luk w pokryciu | `bpftrace -e 'tracepoint:sched:sched_process_exec …'` |
| historia uruchomień z przeszłości | `atop -r` (zapis co 10 min), dziennik `journalctl` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `-T` | kolumna czasu `HH:MM:SS` |
| `-t` | czas w sekundach od startu |
| `-U`, `-u UID` | kolumna UID, tylko jeden UID |
| `-x` | także nieudane `exec` (kod różny od 0) |
| `-n NAZWA` | tylko polecenia o tej nazwie |
| `-l TEKST` | tylko polecenia z tym tekstem w argumentach |
| `-q` | argumenty w cudzysłowach |
| `--max-args N` | najwyżej N argumentów (domyślnie 20) |
| `-c ŚCIEŻKA` | tylko procesy z grupy cgroup |

## 3. Szybki start

```bash
timeout -s INT 30 execsnoop-bpfcc -T -U > "$TMPDIR/exec.txt"
awk 'NR>1 {print $4}' "$TMPDIR/exec.txt" | sort | uniq -c | sort -rn | head
```

Pierwsze: 30 s śledzenia z czasem i UID. Drugie: ranking najczęściej uruchamianych programów
(kolumna 4 przy `-T -U` to `PCOMM`).

## 4. Odczyt wyniku

```text
TIME     UID    PCOMM            PID    PPID   RET ARGS
04:18:51 1001   sed              1858747 1858742   0 /danaco-nexus/danaco-programs/bin/sed -n /^description/p ...
```

`RET` 0 to udane uruchomienie; z `-x` pojawiają się kody ujemne (`-2` brak pliku, `-13` brak uprawnień).
`PPID` wskazuje rodzica — po nim ustalasz, która usługa albo skrypt uruchamia serię procesów
(`ps -o pid,cmd -p PPID`, dopóki rodzic żyje).

## 5. Przepisy

Przepisy uruchamiają nakładkę, która podnosi uprawnienia przez `sudo -n`. Na zajętym serwerze w ciągu
kilku sekund zawsze ktoś uruchamia programy, ale przepisy sprawdzają tylko nagłówki, bo procesy samego
przepisu mogą nie trafić do wyniku (pułapka 3).

### Przepis 1: wersja i pomoc

```bash przepis
execsnoop-bpfcc -V
execsnoop-bpfcc --help | grep -E -- '-x, --fails'
# oczekiwane: execsnoop 0.1
# oczekiwane: include failed exec()s
```

### Przepis 2: pięć sekund z czasem i UID

```bash przepis
timeout -s INT 5 execsnoop-bpfcc -T -U > wynik.txt || echo "kod=$?"
head -1 wynik.txt
# oczekiwane: kod=124
# oczekiwane: TIME     UID    PCOMM
```

### Przepis 3: ranking programów z zapisu

```bash przepis
cat > zapis.txt <<'TXT'
TIME     UID    PCOMM            PID    PPID   RET ARGS
04:18:51 1001   sed              101    100      0 /usr/bin/sed -n 1p
04:18:51 1001   sed              102    100      0 /usr/bin/sed -n 2p
04:18:52 0      runc             103    1        0 /usr/bin/runc --version
TXT
awk 'NR>1 {print $3}' zapis.txt | sort | uniq -c | sort -rn | head -1
# oczekiwane: 2 sed
```

### Przepis 4: nakładka sama podnosi uprawnienia

```bash przepis
nakladka=$(command -v execsnoop-bpfcc)
grep -q 'sudo -n' "$nakladka" && echo "nakładka podnosi uprawnienia"
# oczekiwane: nakładka podnosi uprawnienia
```

### Przepis 5: pełne pokrycie przez sched_process_exec

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) i działa do przerwania
sudo timeout -s INT 30 bpftrace -e 'tracepoint:sched:sched_process_exec { printf("%s %d %s\n", strftime("%H:%M:%S", nsecs), pid, str(args->filename)); }'
```

## 6. Pułapki

1. `sudo execsnoop-bpfcc` uruchamia niedziałającą wersję z `/usr/sbin` — pisz bez `sudo`.
2. Bez `timeout` program działa do Ctrl-C.
3. Śledzony jest tylko tracepoint `sys_enter_execve`; uruchomienia, które go omijają (na danaco-nexus
   procesy z powłok sesji Danaco Code CLI), nie pojawią się. Do audytu bez luk użyj `bpftrace` z
   `sched:sched_process_exec`.
4. Argumenty są ucięte do 20 (`--max-args`) i do długości bufora; długie polecenia kończą się ` ...`.
5. `PCOMM` ma najwyżej 15 znaków (`2.1.293-6320161`), pełną ścieżkę daje kolumna `ARGS`.
6. Wynik zawiera argumenty poleceń innych kont, także hasła podane w wierszu poleceń — zapisuj go
   w `$TMPDIR` i usuń po diagnozie.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Load jest wysoki, a top nic nie pokazuje” | `timeout -s INT 30 execsnoop-bpfcc -T > plik`, ranking nazw, rodzice z `PPID` |
| „Co robi cron o 3:00?” | w oknie zadania `execsnoop-bpfcc -T -n nazwa` albo `-l ścieżka` |
| „Czy coś uruchamia programy z /tmp?” | `execsnoop-bpfcc -x -l /tmp` w oknie czasu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `execsnoop-bpfcc` · danaco-id-1233 · plik `SKILL.md`

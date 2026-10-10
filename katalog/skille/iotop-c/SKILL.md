---
name: iotop-c
description: "iotop-c 1.31: operacje dyskowe na proces na żywo: odczyt i zapis w KB/s dla każdego procesu albo wątku, tylko aktywne (-o), tylko procesy (-P), tryb wsadowy do skryptów (-b, -n, -d, -t), suma narastająca (-a), filtr procesu (-p) i konta (-u). Wymaga roota (sudo). Skrypt paczki robi ranking procesów z wyniku wsadowego. Sięgaj po ten skill przy zleceniach: który proces teraz pisze albo czyta z dysku, kto obciąża dysk, dlaczego dysk jest zajęty w 100%, ile zapisuje baza albo usługa, porównanie zapisu procesów w czasie zadania."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie iotop-c przez sudo; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1254
  program: iotop-c
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "1.31"
---

# iotop-c — dysk na proces na żywo

`iotop-c` (implementacja `iotop` w C) czyta z jądra liczniki operacji blokowych każdego procesu i co
przedział pokazuje, ile kto czyta i zapisuje. Odpowiada na pytanie „kto teraz obciąża dysk”.

Najważniejsza wiedza:

- Wymaga roota: bez niego kończy się kodem 1 z komunikatem o CVE-2011-2494. Zawsze
  `sudo iotop-c -b …` (pakiet `iotop-c` 1.31 zainstalowany 10.10.2026, decyzja właściciela).
- Agent używa wyłącznie trybu wsadowego `-b` z liczbą iteracji `-n` — bez tego program jest
  interaktywny i nie kończy się.
- Na danaco-nexus `kernel.task_delayacct = 0`: kolumny `SWAPIN` i `IO` (odsetek czasu oczekiwania)
  są zawsze 0, a program wypisuje ostrzeżenie. Włączenie to zmiana systemu — decyzja właściciela.
  Kolumny `DISK READ` i `DISK WRITE` działają.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| historia I/O procesów z przeszłości | `atop -r … -P PRD` |
| pojedyncze operacje z opóźnieniem i sektorem | `biosnoop-bpfcc` |
| rozkład opóźnień dysku | `biolatency-bpfcc` |
| obciążenie dysków w czasie | `sar -d` |
| ruch sieciowy na proces | `nethogs` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `-b` | tryb wsadowy (tekst, bez interakcji) |
| `-n N`, `-d S` | liczba iteracji, odstęp w sekundach (domyślnie 1) |
| `-o` | tylko procesy z I/O w przedziale |
| `-P` | procesy zamiast wątków |
| `-k` | zawsze kilobajty (łatwiej porównywać) |
| `-t` | czas przy każdej iteracji |
| `-a` | suma narastająca od startu pomiaru zamiast prędkości |
| `-p PID`, `-u KONTO` | filtr procesu, konta |

## 3. Szybki start

```bash
sudo iotop-c -b -o -P -k -n 5 -d 2 > "$TMPDIR/io.txt"
python3 $SKILL_DIR/scripts/ranking-io.py "$TMPDIR/io.txt"
```

Pierwsza iteracja ma zerowe prędkości (punkt odniesienia); skrypt dzieli sumę przez liczbę iteracji.

## 4. Przepisy

Przepisy uruchamiane działają bez roota; pomiar z roota jest przepisem bez uruchomienia.

### Przepis 1: wersja

```bash przepis
iotop-c --version
# oczekiwane: iotop-c 1.31
```

### Przepis 2: bez roota program odmawia

```bash przepis
iotop-c -b -n 1 2>&1 || echo "kod=$?"
# oczekiwane: require root privileges
# oczekiwane: kod=1
```

### Przepis 3: ranking z wyniku przykładowego (przecinek dziesiętny)

```bash przepis
cat > io.txt <<'TXT'
  Total DISK READ:  628,77 K/s |   Total DISK WRITE: 76500,89 K/s
Current DISK READ: 1300,18 K/s | Current DISK WRITE: 8236,83 K/s
   PID PRIO     USER   DISK READ  DISK WRITE SWAPIN     IO COMMAND
  1309 be/3 root          0,00 K/s   39,08 K/s 0,00 % 0,00 % systemd-journald
660139 be/4 admin        24,87 K/s   29,60 K/s 0,00 % 0,00 % server
TXT
python3 $SKILL_DIR/scripts/ranking-io.py io.txt
# oczekiwane: server (660139, admin): odczyt 24.9, zapis 29.6
# oczekiwane: systemd-journald (1309, root): odczyt 0.0, zapis 39.1
```

### Przepis 4: opcje trybu wsadowego w pomocy

```bash przepis
iotop-c --help | grep -E -- '--batch|--only|--processes'
# oczekiwane: non-interactive mode
```

### Przepis 5: pomiar z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo iotop-c -b -o -P -k -n 5 -d 2 | python3 $SKILL_DIR/scripts/ranking-io.py
```

## 5. Pułapki

1. Bez `-b` i `-n` program jest interaktywny i nie kończy się.
2. `SWAPIN` i `IO` są zerowe przy `task_delayacct = 0` — nie wnioskuj z nich o braku oczekiwania.
3. Zapisy buforowane trafiają na dysk później i bywają przypisane wątkom jądra albo pokazane jako
   `<unknown>`; do przypisania zapisów aplikacji porównaj z `biosnoop-bpfcc`.
4. Lokalizacja `pl_PL` daje przecinek dziesiętny (`24,87 K/s`) — skrypt paczki go obsługuje,
   własne `awk` nie.
5. Pierwsza iteracja nie ma prędkości — mierz co najmniej 3 iteracje.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Kto teraz mieli dyskiem?” | `sudo iotop-c -b -o -P -k -n 5 -d 2`, ranking skryptem |
| „Ile zapisuje usługa w czasie zadania?” | `-p PID -a -b -n 60 -d 1`, ostatnia iteracja = suma |
| „Dysk był zajęty w nocy” | to przeszłość: `atop -r … -P PRD` |

## 7. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/ranking-io.py](scripts/ranking-io.py) | gdy chcesz z wyniku wsadowego policzyć średni odczyt i zapis każdego procesu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iotop-c` · danaco-id-1254 · plik `SKILL.md`

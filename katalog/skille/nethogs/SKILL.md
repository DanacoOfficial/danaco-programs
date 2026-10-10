---
name: nethogs
description: "nethogs 0.8.8: ruch sieciowy na proces na żywo: ile każdy program (ścieżka, PID, konto) wysyła i odbiera przez wskazane interfejsy, w KB/s albo sumach (-v), tryb śledzenia do skryptów (-t) z liczbą odświeżeń (-c) i odstępem (-d), krótkie nazwy (-b), także UDP (-C). Wymaga roota (sudo). Skrypt paczki sumuje wynik śledzenia na program. Sięgaj po ten skill przy zleceniach: który proces zajmuje łącze, kto wysyła albo pobiera dane, dlaczego sieć jest zapchana, ile ruchu generuje przeglądarka headless, model albo usługa, ruch per proces na enp6s0 albo danaco-vrack."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie nethogs przez sudo; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1255
  program: nethogs
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "0.8.8"
---

# nethogs — ruch sieciowy na proces

`nethogs` przechwytuje pakiety (libpcap) i przypisuje je do gniazd, a gniazda do procesów, więc pokazuje
przepustowość na program, a nie na interfejs. Odpowiada na pytanie „kto teraz zajmuje łącze”.

Najważniejsza wiedza:

- Wymaga roota: bez niego kończy się kodem 1 bez danych. Zawsze `sudo nethogs -t …` (pakiet `nethogs`
  0.8.8 zainstalowany 10.10.2026, decyzja właściciela).
- Agent używa trybu śledzenia `-t` z `-c` (liczba odświeżeń) — bez nich program jest interaktywny.
- Podawaj interfejs (`enp6s0` publiczny, `enp7s0` sieć 10.10.0.0/24, `danaco-vrack` tunel): bez niego
  nethogs otwiera wszystkie interfejsy, w tym kilkanaście `veth*` Dockera, i wypisuje długi wstęp.
- Wiersz wyniku: `ścieżka/PID/UID<TAB>wysłane<TAB>odebrane` (domyślnie KB/s); z `-b` sama nazwa programu.
  Pomiar 10.10.2026 na danaco-nexus: najwięcej odbierała przeglądarka `chrome-headless-shell`
  (ok. 243 KB/s), wysyłał proces `ccd-cli` sesji Claude.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| połączenia z bajtami i czasem trwania | `tcplife-bpfcc` |
| otwarte gniazda i ich właściciele | `ss -tnp` |
| treść pakietów | `tcpdump` |
| przepustowość łącza między serwerami | `iperf3` |
| liczniki interfejsu w czasie | `sar -n DEV`, `ip -s link` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `-t` | tryb śledzenia (tekst do skryptów) |
| `-c N`, `-d S` | liczba odświeżeń, odstęp w sekundach |
| `-v 0…5` | KB/s (0), suma KB (1), bajty (2), MB (3), MB/s (4), GB/s (5) |
| `-b` | krótka nazwa programu zamiast pełnej ścieżki z argumentami |
| `-C` | także UDP (domyślnie tylko TCP) |
| `-P PID` | tylko proces |
| `-a` | wszystkie urządzenia, także pętla zwrotna |
| `INTERFEJS…` | interfejsy do nasłuchu |

## 3. Szybki start

```bash
sudo nethogs -t -b -c 5 -d 2 enp6s0 > "$TMPDIR/ruch.txt" 2>/dev/null
python3 $SKILL_DIR/scripts/sumuj-ruch.py "$TMPDIR/ruch.txt"
```

## 4. Przepisy

Przepisy uruchamiane działają bez roota; pomiar z roota jest przepisem bez uruchomienia.

### Przepis 1: wersja

```bash przepis
nethogs -V
# oczekiwane: version 0.8.8
```

### Przepis 2: bez roota brak pomiaru

```bash przepis
nethogs -t -c 1 enp6s0 > wynik.txt 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 3: suma z wyniku przykładowego

```bash przepis
printf 'Refreshing:\nchrome-headless-shell/3345632/1001\t55.51\t243.03\nccd-cli/1636464/1001\t225.51\t5.04\n\nRefreshing:\nchrome-headless-shell/3345632/1001\t44.49\t156.97\n' > ruch.txt
python3 $SKILL_DIR/scripts/sumuj-ruch.py ruch.txt
# oczekiwane: odświeżeń: 2
# oczekiwane: chrome-headless-shell: wysłane 50.00, odebrane 200.00
```

### Przepis 4: tryby widoku w pomocy

```bash przepis
nethogs -h 2>&1 | grep -E -- '-v : view mode|-t : tracemode'
# oczekiwane: tracemode
```

### Przepis 5: pomiar z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo nethogs -t -b -c 5 -d 2 enp6s0 2>/dev/null | python3 $SKILL_DIR/scripts/sumuj-ruch.py
```

## 5. Pułapki

1. Bez `-t` i `-c` program jest interaktywny i nie kończy się.
2. Bez interfejsu nasłuchuje na wszystkich (także `veth*`), co daje długi wstęp i więcej narzutu.
3. Ruch, którego nie da się przypisać do procesu (np. gniazda jądra, WireGuard), trafia do wiersza
   `unknown TCP/0/0`.
4. Domyślnie tylko TCP; DNS, WireGuard i inne UDP wymagają `-C`.
5. Pełne ścieżki z argumentami (bez `-b`) mogą zawierać tokeny i dane z wiersza poleceń — w raportach
   używaj `-b`.
6. Na zajętym łączu nethogs sam zużywa procesor (przechwyt pakietów) — mierz krótko.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Kto zapycha łącze?” | `sudo nethogs -t -b -c 10 -d 2 enp6s0`, suma skryptem |
| „Ile ruchu robi tunel do danaco-server?” | interfejs `danaco-vrack` z `-C` |
| „Ile pobrał proces w czasie zadania?” | `-v 1` (suma KB) przez czas zadania, ostatnie odświeżenie |

## 7. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/sumuj-ruch.py](scripts/sumuj-ruch.py) | gdy chcesz z wyniku `nethogs -t` dostać średni ruch na program ze wszystkich odświeżeń |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nethogs` · danaco-id-1255 · plik `SKILL.md`

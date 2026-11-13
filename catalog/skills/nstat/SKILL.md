---
name: nstat
description: "nstat (iproute2 6.19): liczniki sieciowe jądra z /proc/net/snmp i /proc/net/netstat: segmenty i retransmisje TCP (TcpRetransSegs), przepełnienia i odrzucenia kolejki połączeń (TcpExtListenOverflows, TcpExtListenDrops), błędy i bufory UDP (UdpRcvbufErrors), resety, przyrosty od poprzedniego wywołania albo wartości bezwzględne (-a), z zerami (-z), w JSON (-j). Skrypt paczki liczy przyrost i odsetek retransmisji w oknie czasu. Sięgaj po ten skill przy zleceniach: czy rosną retransmisje TCP, czy serwer odrzuca połączenia, przepełniona kolejka listen, gubione datagramy UDP, przeciążony stos sieciowy, porównanie liczników przed i po zmianie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie nstat (bez roota); danaco-kvm-gra2: /usr/bin/nstat przez ssh danaco-kvm-gra2; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1226
  program: nstat
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "iproute2 6.19.0"
---

# nstat — liczniki sieciowe jądra

`nstat` czyta liczniki protokołów jądra (IP, TCP, UDP, ICMP i rozszerzone `TcpExt*`) i pokazuje ich
przyrost od poprzedniego wywołania tego samego konta albo wartości od startu systemu. To szybka
odpowiedź na pytanie „czy stos sieciowy gubi albo odrzuca ruch” — zanim sięgniesz po `tcpdump`.

Najważniejsza wiedza:

- Domyślnie wynik to **przyrost** względem pliku historii konta (`/tmp/.nstat.u<UID>`), który każde
  wywołanie aktualizuje. Dwa agenty na tym samym koncie psują sobie nawzajem przyrosty. Do pomiarów
  ustaw własną historię: `NSTAT_HISTORY=$TMPDIR/nstat.hist` (zarazem nie pisze na dysk systemowy `/`).
- `-a` ignoruje historię i daje wartości od startu systemu; `-z` pokazuje też zera; nazwy liczników
  (albo wzorce) jako argumenty zawężają wynik.
- Stan danaco-nexus 10.10.2026 od startu: `TcpOutSegs` 725 mln, `TcpRetransSegs` 296 tys. (0,04%),
  `TcpExtListenOverflows` 161, `TcpExtListenDrops` 162, `UdpRcvbufErrors` 0.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| które połączenie ma retransmisje | `tcpretrans-bpfcc`, `ss -tni` |
| liczniki karty sieciowej (zgubione w sprzęcie) | `ethtool -S` |
| lista gniazd i kolejek listen | `ss -ltn` (kolumny Recv-Q, Send-Q) |
| treść ruchu | `tcpdump` |
| strata na trasie | `mtr` |

## 2. Najważniejsze liczniki

| Licznik | Znaczenie | Kiedy niepokoi |
|---|---|---|
| `TcpRetransSegs` / `TcpOutSegs` | retransmisje względem wysłanych segmentów | odsetek powyżej ok. 1% w oknie |
| `TcpExtListenOverflows`, `TcpExtListenDrops` | pełna kolejka akceptacji — klient dostał brak odpowiedzi | każdy przyrost w czasie ruchu |
| `TcpExtTCPTimeouts`, `TcpExtTCPLostRetransmit` | przekroczenia czasu, utracone retransmisje | rosnące razem z retransmisjami |
| `TcpAttemptFails`, `TcpEstabResets` | nieudane nawiązania, zerwane połączenia | skoki |
| `UdpRcvbufErrors`, `UdpInErrors` | datagramy odrzucone przez pełny bufor | każdy przyrost (DNS, WireGuard) |
| `IpExtInOctets`, `IpExtOutOctets` | bajty IP | kontekst do przyrostów |

## 3. Opcje

| Opcja | Znaczenie |
|---|---|
| `-a` | wartości bezwzględne, bez historii |
| `-z` | także liczniki zerowe |
| `-s` | nie aktualizuj historii |
| `-n` | tylko zapisz historię (punkt startowy pomiaru) |
| `-r` | wyzeruj historię |
| `-j`, `-p` | JSON, czytelny JSON |
| `-t S`, `-d S` | średnia z ostatnich S sekund (z demonem `-d`) |

## 4. Szybki start

```bash
nstat -az TcpRetransSegs TcpOutSegs TcpExtListenOverflows TcpExtListenDrops UdpRcvbufErrors
python3 $SKILL_DIR/scripts/przyrost.py --sekundy 30
```

Pierwsze: wartości od startu. Drugie: przyrost w 30 s z odsetkiem retransmisji, z własną historią w
katalogu tymczasowym.

## 5. Przepisy

### Przepis 1: wersja

```bash przepis
nstat -V
# oczekiwane: iproute2-6.19.0
```

### Przepis 2: wartości od startu wybranych liczników

```bash przepis
nstat -az TcpRetransSegs TcpOutSegs
# oczekiwane: TcpRetransSegs
# oczekiwane: TcpOutSegs
```

### Przepis 3: przyrost z własną historią

```bash przepis
export NSTAT_HISTORY="$PWD/nstat.hist"
nstat -n
sleep 2
nstat -z TcpOutSegs
ls nstat.hist
# oczekiwane: TcpOutSegs
# oczekiwane: nstat.hist
```

### Przepis 4: odsetek retransmisji w oknie

```bash przepis
python3 $SKILL_DIR/scripts/przyrost.py --sekundy 2
# oczekiwane: retransmisje:
# oczekiwane: kolejka listen:
```

### Przepis 5: JSON do skryptów

```bash przepis
nstat -j -az TcpRetransSegs
# oczekiwane: {"kernel":{"TcpRetransSegs":
```

## 6. Pułapki

1. Pierwsze wywołanie bez historii pokazuje sumy od startu, kolejne — przyrosty; bez `-a` łatwo pomylić
   jedno z drugim.
2. Wspólny plik historii konta (`/tmp/.nstat.u1001`) jest aktualizowany przez każde wywołanie każdej
   sesji tego konta — zawsze `NSTAT_HISTORY` w `$TMPDIR` przy pomiarach.
3. Bez `-z` liczniki z przyrostem 0 nie są wypisywane; skrypt, który oczekuje wiersza, musi używać `-z`.
4. Liczniki są globalne dla przestrzeni sieciowej: kontenery Docker z własną siecią mają własne
   (`nsenter -t PID -n nstat`, root).
5. Ostatnia kolumna (średnia) jest wypełniana tylko w trybie demona `-d`.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Klienci dostają timeout przy łączeniu” | przyrost `TcpExtListenOverflows`; potem `ss -ltn` (Recv-Q przy usłudze) |
| „Transfery są wolne” | odsetek retransmisji skryptem; przy wzroście `tcpretrans-bpfcc`, `ethtool -S` |
| „Czy zmiana pomogła?” | `nstat -n` przed, pomiar po, przyrost z tą samą historią |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/przyrost.py](scripts/przyrost.py) | gdy chcesz zmierzyć przyrost liczników w oknie czasu z odsetkiem retransmisji i oceną kolejki listen |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nstat` · danaco-id-1226 · plik `SKILL.md`

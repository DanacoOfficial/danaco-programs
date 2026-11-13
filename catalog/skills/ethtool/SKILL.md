---
name: ethtool
description: "ethtool 6.19: odczyt ustawień i liczników karty sieciowej na serwerach Linux: prędkość, dupleks i wykrycie łącza (ethtool IFACE), sterownik i oprogramowanie karty (-i), liczniki karty z błędami, zgubionymi i odrzuconymi pakietami (-S), rozmiary kolejek pierścieniowych (-g), kanały i kolejki (-l), odciążenia (-k). Skrypt paczki liczy przyrost liczników błędów w oknie czasu. Zmiany (-s, -K, -G) wymagają roota i mogą zerwać łącze. Sięgaj po ten skill przy zleceniach: jaka jest prędkość łącza serwera, czy karta gubi pakiety albo ma błędy, wolna albo zrywająca się sieć na poziomie sprzętu, sterownik i firmware karty, czy rosną rx_missed_errors."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie ethtool (odczyt bez roota); danaco-kvm-gra2: /usr/sbin/ethtool przez ssh danaco-kvm-gra2; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1225
  program: ethtool
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "6.19"
---

# ethtool — łącze, sterownik i liczniki karty sieciowej

`ethtool` czyta ze sterownika karty to, czego nie widać w `ip`: wynegocjowaną prędkość i dupleks, czy
kabel ma łącze, wersję sterownika i firmware, sprzętowe liczniki błędów i zgubionych pakietów oraz
rozmiary kolejek. Odpowiada na pytanie „czy problem z siecią leży w karcie i łączu fizycznym”.

Stan danaco-nexus (10.10.2026):

| Interfejs | Rola | Karta | Łącze |
|---|---|---|---|
| `enp6s0` | publiczny (Internet) | Intel, sterownik `igb`, firmware 3.25 | 1000 Mb/s, Full, łącze jest |
| `enp7s0` | sieć prywatna 10.10.0.0/24 do danaco-kvm-gra2 | `igb` | 1000 Mb/s, Full, łącze jest |
| `enx923778c3e698` | USB `cdc_ether` (interfejs zarządzania płyty) | `cdc_ether` | brak łącza |
| `danaco-vrack`, `docker0`, `br-*`, `veth*` | wirtualne (WireGuard, Docker) | — | liczniki sprzętowe nie dotyczą |

Na `enp6s0` licznik `rx_missed_errors` = 2036 (pakiety zgubione przy pełnej kolejce odbiorczej) przy
kolejce RX 256 z możliwych 4096. Pojedyncze tysiące na setki milionów pakietów to mało, ale rosnący
licznik w czasie szczytu wskazuje na zbyt małą kolejkę — zmiana `-G` należy do właściciela.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| adresy, trasy, stan interfejsu w jądrze | `ip -s link`, `ip route` |
| liczniki protokołów (retransmisje, odrzucone połączenia) | `nstat` |
| ruch pakietów | `tcpdump` |
| przepustowość między serwerami | `iperf3` |
| strata na trasie | `mtr`, `ping` |

## 2. Polecenia odczytu

| Polecenie | Wynik |
|---|---|
| `ethtool IFACE` | prędkość, dupleks, autonegocjacja, port, `Link detected` |
| `ethtool -i IFACE` | sterownik, wersja, firmware, adres PCI |
| `ethtool -S IFACE` | liczniki karty: pakiety, błędy, `rx_missed_errors`, `rx_fifo_errors`, `*_csum_err` |
| `ethtool -g IFACE` | kolejki pierścieniowe: maksimum i bieżące |
| `ethtool -l IFACE` | kanały (kolejki) karty |
| `ethtool -k IFACE` | odciążenia (sumy kontrolne, TSO, GRO) |
| `ethtool -a IFACE` | sterowanie przepływem (pause) |

## 3. Szybki start

```bash
ethtool enp6s0 | grep -E 'Speed|Duplex|Link detected'
ethtool -S enp6s0 | grep -iE 'err|drop|miss' | grep -v ': 0$'
python3 $SKILL_DIR/scripts/przyrost-licznikow.py enp6s0 --sekundy 10
```

Trzecie polecenie robi dwa odczyty `-S` w odstępie 10 s i wypisuje liczniki błędów, które wzrosły.

## 4. Przepisy

### Przepis 1: wersja

```bash przepis
ethtool --version
# oczekiwane: ethtool version 6.19
```

### Przepis 2: łącze publiczne

```bash przepis
ethtool enp6s0 | grep -E 'Speed|Duplex|Link detected'
# oczekiwane: Speed: 1000Mb/s
# oczekiwane: Link detected: yes
```

### Przepis 3: sterownik i firmware

```bash przepis
ethtool -i enp7s0 | head -3
# oczekiwane: driver: igb
# oczekiwane: firmware-version:
```

### Przepis 4: przyrost liczników błędów

```bash przepis
python3 $SKILL_DIR/scripts/przyrost-licznikow.py enp6s0 --sekundy 2 || echo "kod=$?"
# oczekiwane: enp6s0:
```

### Przepis 5: zmiana ustawień bez roota jest odrzucana

```bash przepis
ethtool -s enp6s0 speed 1000 2>&1 || echo "kod=$?"
# oczekiwane: Operation not permitted
```

## 5. Pułapki

1. `ethtool -s`, `-K`, `-G`, `-L` zmieniają kartę: na zdalnym serwerze błędna prędkość albo autonegocjacja
   zrywa łącze i odcina dostęp SSH. Tylko na polecenie właściciela, z dostępem awaryjnym.
2. Liczniki `-S` są narastające od startu sterownika; ocena wymaga przyrostu w czasie (skrypt).
3. Nazwy liczników zależą od sterownika (`igb` inne niż `ixgbe`, `mlx5`); porównuj ten sam sterownik.
4. Na interfejsach wirtualnych (`veth*`, `br-*`, `danaco-vrack`) większość poleceń nie ma sensu albo
   zwraca „Operation not supported”.
5. `--json` działa tylko z poleceniami przez netlink (komunikat „can be used only with netlink” dla `-S`).
6. Bez roota zmiana ustawień kończy się `netlink error: Operation not permitted` — to dobrze, nie obchodź.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Sieć wolna” | prędkość i dupleks (`ethtool IFACE`), przyrost błędów (skrypt), potem `nstat` i `iperf3` |
| „Zrywa połączenia” | `Link detected`, przyrost `rx_missed_errors`, `-g` (kolejka), dziennik `journalctl -k | grep igb` |
| „Jaki firmware karty” | `ethtool -i` na obu serwerach |

## 7. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/przyrost-licznikow.py](scripts/przyrost-licznikow.py) | gdy chcesz sprawdzić, które liczniki błędów, odrzuceń i strat karty rosną w podanym oknie czasu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ethtool` · danaco-id-1225 · plik `SKILL.md`

---
skill: ip
danaco-id: danaco-id-1209
program: ip
plik: references/odczyt-stanu.md
temat: "Odczyt stanu sieci poleceniem ip: adresy, łącza, flagi, szczegóły typu, liczniki z -s -s, sąsiedzi, wynik JSON i jego obróbka"
---

# Odczyt stanu sieci poleceniem ip

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy czytasz wynik `ip a`, `ip link`, `ip -s link`, `ip -d link` albo `ip neigh` i
trzeba ustalić, co oznacza konkretne pole, albo gdy piszesz skrypt, który przetwarza `ip -j`. Wszystkie
przykłady są z danaco-nexus z 09.10.2026; adresy publiczne pominięto.

## 1. Formy wyniku

| Forma | Opcja | Zastosowanie |
|---|---|---|
| pełna | brak | szczegóły jednego interfejsu |
| skrócona | `-br` | przegląd wszystkich interfejsów |
| jednowierszowa | `-o` | `grep` i `awk` po adresach (ukośnik `\` zastępuje nowe wiersze) |
| JSON | `-j` (z `-p` czytelny) | skrypty, agenci, porównania |
| kolorowa | `-c` | tylko w terminalu; w potoku dodaje kody sterujące |
| z jednostkami | `-h` (z `-s`) | liczniki czytelne dla człowieka (`32.2G`) |

`-br` łączy się z filtrami: `ip -br -4 a show up` to działające interfejsy z adresami IPv4.
`ip -br link show type veth` liczy interfejsy kontenerów (na nexusie 13 par 09.10.2026).

## 2. Flagi łącza

| Flaga | Znaczenie |
|---|---|
| `UP` | włączony administracyjnie (`ip link set up`) |
| `LOWER_UP` | warstwa fizyczna lub nadrzędna działa |
| `NO-CARRIER` | brak nośnika |
| `BROADCAST`, `MULTICAST` | obsługa rozgłoszeń i grup |
| `POINTOPOINT`, `NOARP` | łącze punkt-punkt bez ARP (WireGuard `danaco-vrack`) |
| `LOOPBACK` | pętla zwrotna |
| `M-DOWN` | druga końcówka pary `veth` jest wyłączona |
| `PROMISC` | tryb nasłuchu wszystkich ramek (np. uruchomiony `tcpdump` bez `-p` na części kart) |

`state UNKNOWN` dla `lo` i `danaco-vrack` jest normalny: te interfejsy nie raportują stanu łącza.

## 3. Szczegóły typu: `ip -d link`

`ip -d link show danaco-vrack` dla tunelu pokazuje w trzecim wierszu `wireguard`, a `ip -d link show
enp6s0` m.in. `parentbus pci parentdev 0000:06:00.0`, `minmtu 68 maxmtu ...`, `numtxqueues`. Zastosowania:

- typ interfejsu (`bridge`, `veth`, `wireguard`, `dummy`, `vlan`) bez zgadywania po nazwie;
- maksymalne MTU karty (`maxmtu 9216` na `enp7s0` danaco-kvm-gra2);
- adres PCI karty do zestawienia z `lspci` i dziennikiem jądra;
- członkostwo w moście (`master br-...` przy `veth`).

## 4. Liczniki szczegółowe: `ip -s -s link`

```text
    RX:  bytes packets errors dropped  missed   mcast
    2842030236 2591792      0       0       0       0
    RX errors:  length    crc   frame    fifo overrun
                     0      0       0       0       0
    TX:  bytes packets errors dropped carrier collsns
    3316990844 2765691    397       0       0       0
    TX errors: aborted   fifo  window heartbt transns
                     0      0       0       0       0
```

To wynik dla `danaco-vrack` na nexusie. Interpretacja:

- 397 błędów wysyłki na 2,7 mln pakietów (0,014%) przy zerowych błędach odbioru. Dla WireGuard
  błąd wysyłki oznacza zwykle pakiet do adresu, dla którego peer nie ma znanego punktu końcowego albo
  pasującego `allowed-ips`. Narzędzia `wg` (pakiet `wireguard-tools`) nie ma na nexusie ani na danaco-kvm-gra2,
  więc stan peerów sprawdzasz pośrednio: `networkctl status danaco-vrack` i `ping` do drugiego końca.
- Rozbicie `RX errors` (`crc`, `frame`) dotyczy kart fizycznych; na tunelu zawsze 0.
- Ocena: zapisz liczniki, odczekaj, odczytaj ponownie. Przyrost w czasie obciążenia mówi więcej niż
  suma od startu systemu.

Szybkie porównanie w odstępie 10 sekund:

```bash
ip -j -s link show enp6s0 > przed.json; sleep 10; ip -j -s link show enp6s0 > po.json
python3 -c 'import json; a=json.load(open("przed.json"))[0]["stats64"]; b=json.load(open("po.json"))[0]["stats64"]
for k in ("rx","tx"): print(k, {p: b[k][p]-a[k][p] for p in ("bytes","packets","errors","dropped")})'
```

Przyrost bajtów podzielony przez 10 daje średnią przepustowość w bajtach na sekundę.

## 5. Sąsiedzi

`ip neigh show dev enp6s0` na nexusie:

```text
5.39.69.254 lladdr 00:00:0c:9f:f0:01 REACHABLE
2001:41d0:8:87ff:ff:ff:ff:ff lladdr 00:05:73:a0:00:00 router REACHABLE
fe80::727d:b9ff:fe02:deed lladdr 70:7d:b9:02:de:ed router STALE
```

- Router IPv4 (adres z `ip route show default`) musi mieć adres MAC i stan inny niż `FAILED`.
- `ip -s neigh` dodaje `used A/B/C` (sekundy od ostatniego użycia, potwierdzenia, aktualizacji) i `probes`.
- Wpisy w kontenerowych mostach (`172.17.0.2 dev docker0 ... STALE`) to kontenery.
- `ip neigh show nud failed` pokazuje tylko nieudane wpisy; pusty wynik jest dobrym znakiem.

## 6. JSON w skryptach

Klucze tablicy `ip -j -s a`: `ifindex`, `ifname`, `flags`, `mtu`, `qdisc`, `operstate`, `group`,
`txqlen`, `link_type`, `address`, `broadcast`, `addr_info`, `stats64`. Każdy element `addr_info` ma
`family`, `local`, `prefixlen`, `scope`, a adresy dynamiczne także `valid_life_time`.

Wzorce:

| Pytanie | Polecenie |
|---|---|
| adresy globalne | `ip -j a \| python3 -c 'import json,sys; [print(i["ifname"], a["local"]) for i in json.load(sys.stdin) for a in i["addr_info"] if a.get("scope")=="global"]'` |
| interfejsy z błędami | `ip -j -s link \| python3 -c 'import json,sys; [print(i["ifname"]) for i in json.load(sys.stdin) if i["stats64"]["rx"]["errors"] or i["stats64"]["tx"]["errors"]]'` |
| router domyślny | `ip -j route show default \| python3 -c 'import json,sys; print(json.load(sys.stdin)[0]["gateway"])'` |
| interfejs do celu | `ip -j route get 10.10.0.1 \| python3 -c 'import json,sys; print(json.load(sys.stdin)[0]["dev"])'` |

Skrypt `scripts/podsumowanie-sieci.py` łączy te wzorce w jeden raport z uwagami i kodem wyjścia 1, gdy
uwagi są.

## 7. Czego `ip` nie pokaże

- Gniazd i procesów: `ss -tlnp`.
- Reguł zapory: `sudo nft list ruleset`, `sudo ufw status`.
- Stanu peerów WireGuard: narzędzie `wg` nie jest zainstalowane; `networkctl status danaco-vrack` i `ping`.
- Ustawień karty (prędkość, pierścienie, odciążenia): `ethtool` (jeśli zainstalowany).
- Konfiguracji trwałej: pliki netplan i systemd-networkd, `networkctl status IFACE`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ip` · danaco-id-1209 · plik `references/odczyt-stanu.md`

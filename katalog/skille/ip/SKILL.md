---
name: ip
description: "ip z iproute2 6.19.0: odczyt stanu sieci serwera Linux, czyli adresy (ip -br a), łącza i ich stan (ip -br link), liczniki błędów i odrzuceń (ip -s link), trasy i wybór trasy do celu (ip route get), sąsiedzi ARP i NDP (ip neigh), reguły trasowania, wyjście JSON (ip -j) do skryptów. Odczyt działa bez roota na danaco-nexus i danaco-server. Sięgaj po ten skill obowiązkowo przy zleceniach: jaki adres ma serwer, czy interfejs działa, którędy idzie ruch do hosta, czy są błędy lub odrzucone pakiety na karcie, jakie MTU ma tunel, brak łączności z bramą, sprawdź sieć na danaco-server. Zmiany (ip addr add, ip link set, ip route add) są ulotne i wymagają roota: opisuj je wyłącznie jako ostrzeżenie."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program ip (iproute2): GPL-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie ip, odczyt bez roota; danaco-server: /usr/sbin/ip z iproute2-6.19.0 przez ssh danaco-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1209
  program: ip
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "iproute2-6.19.0"
---

# ip — stan sieci serwera: adresy, łącza, trasy, sąsiedzi

`ip` z pakietu iproute2 jest podstawowym narzędziem do oglądania i zmiany konfiguracji sieci jądra
Linuksa. Zastępuje dawne `ifconfig`, `route` i `arp`. W diagnozie serwerów służy prawie wyłącznie do
odczytu: jakie adresy ma serwer, czy interfejs ma nośnik, którędy jądro wyśle pakiet do danego celu,
ile pakietów odrzucono na karcie, czy brama odpowiada na ARP.

Najważniejsze: każde polecenie odczytu (`show`, `get`, `list`) działa bez roota. Każda zmiana (`add`,
`del`, `set`, `flush`, `replace`) wymaga roota, działa natychmiast, nie pyta o potwierdzenie i znika po
restarcie, bo trwała konfiguracja jest w netplan i systemd-networkd. Błędna zmiana na `enp6s0` odcina
serwer od Internetu razem z Twoją sesją SSH. Zmiany opisuj tylko jako ostrzeżenie i przekazuj
właścicielowi; ćwicz je w izolowanej przestrzeni nazw (`unshare -rn`).

Ten plik jest rdzeniem paczki: kiedy sięgnąć po `ip`, najważniejsze polecenia odczytu, stan sieci
serwerów Danaco, przepisy sprawdzalne i pułapki. Szczegóły są w plikach tematycznych w sekcji „Pliki
paczki”.

## 1. Do czego służy `ip`

- Adresy IPv4 i IPv6 interfejsów: `ip -br a`.
- Stan łączy (UP, DOWN, NO-CARRIER), MTU, adresy MAC: `ip -br link`, `ip link show`.
- Liczniki ruchu, błędów i odrzuceń: `ip -s link`, szczegóły `ip -s -s link`.
- Wybór trasy do konkretnego celu, z interfejsem i adresem źródłowym: `ip route get`.
- Tablica tras IPv4 i IPv6, reguły wyboru tablic: `ip route`, `ip -6 route`, `ip rule`.
- Sąsiedzi (ARP dla IPv4, NDP dla IPv6) i ich stan: `ip neigh`.
- Szczegóły typu interfejsu (WireGuard, most, veth, VLAN): `ip -d link show`.
- Wynik JSON dla skryptów i agentów: `ip -j`.

## 2. Kiedy inny program zamiast `ip`

| Pytanie | Pierwszy wybór | Kiedy `ip` |
|---|---|---|
| jakie porty nasłuchują, jakie są połączenia | `ss -tlnp`, `ss -tn` | `ip` nie pokazuje gniazd |
| czy host odpowiada, ile trwa podróż pakietu | `ping`, `mtr` | gdy ping nie działa: sprawdź trasę i sąsiada |
| ścieżka i MTU do celu | `tracepath` | MTU interfejsów lokalnych |
| reguły zapory | `sudo ufw status`, `sudo nft list ruleset` | `ip` nie widzi zapory |
| czy pakiety dochodzą | `sudo tcpdump` | `ip -s link` daje tylko liczniki |
| przepustowość | `iperf3` | `ip -s link` w odstępie czasu daje bajty na sekundę |
| stan tunelu WireGuard | `networkctl status danaco-vrack`, `ping 10.77.0.1` (narzędzia `wg` nie ma na serwerach) | `ip -d link` potwierdza typ i MTU |
| trwała konfiguracja | `/etc/netplan/`, `/etc/systemd/network/`, `networkctl` | `ip` pokazuje stan bieżący |

## 3. Instalacja, wersja, uprawnienia

| Rzecz | Wartość |
|---|---|
| Polecenie | `ip`, dowiązanie `/danaco-nexus/danaco-programs/bin/ip` do `/usr/sbin/ip` |
| Wersja | `ip utility, iproute2-6.19.0, libbpf 1.6.3` (`ip -V`) |
| Pakiet | systemowy `iproute2`, licencja w `/usr/share/doc/iproute2/copyright` |
| Dział | devops |
| Odczyt bez roota | `ip a`, `ip link`, `ip -s link`, `ip route`, `ip route get`, `ip neigh`, `ip rule`, `ip -d link`, `ip -j` |
| Zmiana bez roota | `RTNETLINK answers: Operation not permitted`, kod 2 |
| danaco-server | `/usr/sbin/ip`, ta sama wersja iproute2-6.19.0 |

Zmiana w izolowanej przestrzeni nazw (`unshare -rn`) działa bez roota i nie dotyka sieci serwera: tam
możesz bezpiecznie sprawdzić składnię `ip addr add`, `ip link set`, `ip route add`.

## 4. Sieć serwerów Danaco (stan z 09.10.2026)

| Interfejs | danaco-nexus | danaco-server | Konfiguracja trwała |
|---|---|---|---|
| `enp6s0` | publiczny IPv4 `/24` i IPv6 `/64`, MTU 1500, trasa domyślna przez DHCP | to samo, inna podsieć | netplan `danaco-cloud-init.yaml` |
| `enp7s0` | `10.10.0.2/24`, MTU 9000 | `10.10.0.1/24`, MTU 9000 | netplan na nexusie, `danaco-vrack-enp7s0.network` na serwerze |
| `danaco-vrack` | `10.77.0.2/24`, WireGuard, MTU 1420 | `10.77.0.1/24` | systemd-networkd `danaco-vrack.netdev`, `danaco-vrack.network` |
| `docker0` | `172.17.0.1/16` | `172.17.0.1/16` | Docker |
| `br-*` | mosty sieci Dockera 172.18–172.23 | mosty 172.18–172.21 | Docker; bez kontenerów stan `DOWN` z `NO-CARRIER` |
| `veth*@if2` | jedna para na kontener | jedna para na kontener | Docker |
| `enx...` | interfejs USB (sterownik `cdc_ether`), `DOWN`, bez adresu | to samo | nieużywany |

Ruch do `10.10.0.0/24` idzie przez `enp7s0`, do `10.77.0.0/24` przez tunel `danaco-vrack`, reszta przez
`enp6s0` do bramy dostawcy. Potwierdzisz to poleceniem `ip route get ADRES`. Karta `enp6s0` ma drugą
nazwę (`altname enx9c6b00d77cbc`); obie nazwy działają w poleceniach.

## 5. Najważniejsze polecenia odczytu

| Polecenie | Wynik |
|---|---|
| `ip -br a` | jeden wiersz na interfejs: nazwa, stan, adresy |
| `ip -br -4 a show up` | tylko interfejsy działające, tylko IPv4 |
| `ip a show dev enp7s0` | pełne dane adresu: zakres, `valid_lft`, `dynamic` |
| `ip -br link` | nazwa, stan, MAC, flagi (`UP`, `LOWER_UP`, `NO-CARRIER`) |
| `ip link show type bridge` | tylko mosty (także `veth`, `wireguard`, `dummy`) |
| `ip -d link show danaco-vrack` | typ (`wireguard`), MTU, szczegóły sterownika |
| `ip -s link show enp6s0` | bajty, pakiety, `errors`, `dropped`, `missed` |
| `ip -s -s link show enp6s0` | rozbicie błędów (`crc`, `frame`, `fifo`, `carrier`) |
| `ip -s -h link` | liczniki w jednostkach (`32.2G`, `209M`) |
| `ip route` / `ip -6 route` | tablica `main` |
| `ip route get 10.10.0.1` | trasa, interfejs i adres źródłowy dla celu |
| `ip route show table all` | wszystkie tablice, także `local` |
| `ip rule` | reguły wyboru tablicy (polityka trasowania) |
| `ip neigh` | sąsiedzi: adres MAC i stan (`REACHABLE`, `STALE`, `FAILED`) |
| `ip -o a` | jeden wiersz na adres, do `grep` |
| `ip -j ...` | JSON; `-p` dodaje wcięcia |

Opcje globalne skracasz: `-br` (`-brief`), `-s` (`-statistics`), `-d` (`-details`), `-j` (`-json`),
`-o` (`-oneline`), `-c` (`-color`), `-4`, `-6`. Obiekty też: `a` (`address`), `r` (`route`), `n` (`neigh`),
`l` (`link`). Pełna lista pól wyniku i ich znaczenie: `references/odczyt-stanu.md`.

## 6. Diagnoza w pięciu krokach

1. **Czy interfejs żyje?** `ip -br link`: `UP` i `LOWER_UP` oznaczają nośnik. `NO-CARRIER` na karcie
   fizycznej to brak łącza (kabel, przełącznik dostawcy); na moście Dockera to brak kontenerów.
2. **Czy ma właściwy adres?** `ip -br a`: adres i maska; dla DHCP `ip a show dev enp6s0` pokazuje
   `dynamic` i `valid_lft`.
3. **Którędy pójdzie pakiet?** `ip route get CEL`: interfejs, brama (`via`) i adres źródłowy (`src`).
   Zły interfejs albo źródło to błąd trasy, nie zapory.
4. **Czy sąsiad odpowiada?** `ip neigh show dev IFACE`: brama w stanie `FAILED` albo `INCOMPLETE` to brak
   odpowiedzi ARP/NDP, czyli problem warstwy łącza.
5. **Czy karta gubi pakiety?** `ip -s link show IFACE` dwa razy w odstępie 10 s: rosnące `errors` i
   `dropped` to problem karty, sterownika albo przeciążenia; stała wartość to historia.

Skrypt `scripts/podsumowanie-sieci.py` wykonuje kroki 1, 2 i 5 dla wszystkich interfejsów naraz i
wypisuje uwagi; z `--host danaco-server` robi to samo na serwerze przez SSH.

## 7. Odczyt pełnego wyniku `ip a`

```text
4: enp7s0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 9000 qdisc mq state UP group default qlen 1000
    link/ether 9c:6b:00:d7:84:a9 brd ff:ff:ff:ff:ff:ff
    inet 10.10.0.2/24 brd 10.10.0.255 scope global enp7s0
       valid_lft forever preferred_lft forever
```

| Fragment | Znaczenie |
|---|---|
| `4:` | indeks interfejsu w jądrze (`ifindex`) |
| `<...UP,LOWER_UP>` | `UP`: włączony administracyjnie; `LOWER_UP`: jest nośnik |
| `mtu 9000` | największy pakiet IP bez fragmentacji na tym łączu |
| `qdisc mq` | kolejka wysyłki (wielokolejkowa karta) |
| `state UP` | stan operacyjny (`UP`, `DOWN`, `UNKNOWN`, `LOWERLAYERDOWN`) |
| `link/ether ...` | adres MAC; na WireGuard `link/none` |
| `inet 10.10.0.2/24` | adres IPv4 z maską |
| `brd 10.10.0.255` | adres rozgłoszeniowy |
| `scope global` | adres używalny poza hostem; `host` tylko lokalnie, `link` tylko w segmencie |
| `valid_lft forever` | adres statyczny; przy DHCP czas w sekundach i słowo `dynamic` |

## 8. Stany sąsiadów (`ip neigh`)

| Stan | Znaczenie | Czy problem |
|---|---|---|
| `REACHABLE` | sąsiad niedawno potwierdził adres MAC | nie |
| `STALE` | wpis stary, zostanie sprawdzony przy następnym użyciu | nie |
| `DELAY`, `PROBE` | trwa sprawdzanie | nie, jeśli przejdzie w `REACHABLE` |
| `INCOMPLETE` | wysłano zapytanie ARP/NDP, brak odpowiedzi | tak, jeśli trwa |
| `FAILED` | sąsiad nie odpowiedział | tak: brama lub host nieosiągalny w warstwie łącza |
| `PERMANENT` | wpis ręczny, nie wygasa | sprawdź, kto go dodał |
| `router` (słowo w wierszu IPv6) | sąsiad ogłasza się jako router | informacja |

Na `enp6s0` nexusa brama IPv4 jest w stanie `REACHABLE`, a routery IPv6 dostawcy w `STALE` i `REACHABLE`.
Na `danaco-vrack` (WireGuard, `NOARP`) tablicy sąsiadów nie ma i nie powinno jej być.

## 9. Liczniki błędów: co znaczą

| Licznik | Znaczenie | Typowa przyczyna |
|---|---|---|
| `RX errors` | odebrane uszkodzone ramki | kabel, port przełącznika, sterownik |
| `RX dropped` | jądro odrzuciło poprawne ramki | brak bufora, nieobsługiwany protokół, filtr |
| `RX missed` | karta nie nadążyła (bufor sprzętowy) | przeciążenie, zbyt mały pierścień karty |
| `TX errors` | błędy wysyłki | sterownik; na WireGuard wysyłka do peera bez znanego punktu końcowego albo poza `allowed-ips` |
| `TX dropped` | odrzucone przed wysyłką | kolejka pełna; na mostach Dockera bez kontenerów zwykle pojedyncze pakiety IPv6 |
| `carrier` | utrata nośnika przy wysyłce | łącze fizyczne |
| `crc`, `frame` (z `-s -s`) | uszkodzone ramki | warstwa fizyczna |

Stan zaobserwowany 09.10.2026: na danaco-nexus `danaco-vrack` ma 397 `TX errors` na 2,7 mln pakietów, a
mosty `br-*` bez kontenerów po około 390 `TX dropped`; na `enp6s0` i `enp7s0` obu serwerów liczniki
błędów są zerowe. Liczniki są narastające od startu systemu: oceniaj przyrost, nie wartość.

## 10. Wyjście JSON

`ip -j` daje tablicę obiektów. Najważniejsze klucze:

| Polecenie | Klucze |
|---|---|
| `ip -j a` | `ifname`, `operstate`, `mtu`, `flags`, `addr_info[].local`, `addr_info[].prefixlen`, `addr_info[].scope` |
| `ip -j -s link` | jak wyżej oraz `stats64.rx.errors`, `stats64.rx.dropped`, `stats64.tx.errors`, `stats64.tx.dropped` |
| `ip -j route get CEL` | `dst`, `gateway` (gdy jest brama), `dev`, `prefsrc` |
| `ip -j route show default` | `gateway`, `dev`, `protocol` (`dhcp`, `static`), `metric` |
| `ip -j neigh` | `dst`, `dev`, `lladdr`, `state` (lista) |

Do obróbki używaj `python3 -c 'import json,sys; ...'` albo `jq`. Wynik JSON nie zależy od języka
systemu, więc jest pewniejszy niż parsowanie tekstu. Przykłady skryptów: `references/odczyt-stanu.md`.

## 11. Przepisy

Przepisy uruchamiane nie używają `sudo` i nie zmieniają sieci serwera: czytają stan pętli zwrotnej
albo pracują w izolowanej przestrzeni nazw `unshare -rn`, która znika po zakończeniu przepisu. Zmienna
`SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja

```bash przepis
ip -V
# oczekiwane: iproute2-6.19.0
```

### Przepis 2: adres pętli zwrotnej w formie skróconej

```bash przepis
ip -br a show lo
ip -o -4 a show lo
# oczekiwane: 127.0.0.1/8
# oczekiwane: inet 127.0.0.1/8 scope host lo
```

### Przepis 3: wybór trasy do celu lokalnego

```bash przepis
ip route get 127.0.0.1
# oczekiwane: local 127.0.0.1 dev lo
```

### Przepis 4: MTU i stan z wyniku JSON

```bash przepis
ip -j link show lo | python3 -c 'import json,sys; i=json.load(sys.stdin)[0]; print(i["ifname"], i["mtu"], i["operstate"])'
# oczekiwane: lo 65536 UNKNOWN
```

### Przepis 5: liczniki ruchu i błędów

```bash przepis
ip -s link show lo | sed -n '3,6p'
ip -j -s link show lo | python3 -c 'import json,sys; s=json.load(sys.stdin)[0]["stats64"]; print("błędy rx/tx:", s["rx"]["errors"], s["tx"]["errors"])'
# oczekiwane: RX:
# oczekiwane: TX:
# oczekiwane: błędy rx/tx: 0 0
```

### Przepis 6: adres, trasa i wybór trasy w izolowanej przestrzeni nazw

```bash przepis
unshare -rn sh -c '
ip link add proba0 type dummy
ip addr add 10.99.0.1/24 dev proba0
ip link set proba0 up
ip route add 10.98.0.0/24 via 10.99.0.254
ip -br a show proba0
ip route get 10.98.0.7'
# oczekiwane: 10.99.0.1/24
# oczekiwane: 10.98.0.7 via 10.99.0.254 dev proba0 src 10.99.0.1
```

### Przepis 7: interfejs wyłączony, cel nieosiągalny

```bash przepis
unshare -rn sh -c '
ip link add proba0 type dummy
ip addr add 10.99.0.1/24 dev proba0
ip link set proba0 up
ip route add 10.98.0.0/24 via 10.99.0.254
ip link set proba0 down
ip -br link show proba0
ip route get 10.98.0.7 2>&1 || echo "kod-$?"'
# oczekiwane: Network is unreachable
# oczekiwane: kod-2
```

### Przepis 8: sąsiad dopisany na stałe i zmiana MTU

```bash przepis
unshare -rn sh -c '
ip link add proba0 type dummy
ip link set proba0 up mtu 1420
ip neigh add 10.99.0.5 lladdr 02:00:00:00:00:05 dev proba0 nud permanent
ip neigh show dev proba0
ip -j link show proba0' | python3 -c 'import sys; t=sys.stdin.read(); print(t.splitlines()[0]); print("mtu 1420" if "\"mtu\":1420" in t else "inne mtu")'
# oczekiwane: 10.99.0.5 lladdr 02:00:00:00:00:05 PERMANENT
# oczekiwane: mtu 1420
```

### Przepis 9: podsumowanie sieci z uwagami

```bash przepis
unshare -rn sh -c "
ip link set lo up
ip link add proba0 type dummy
ip addr add 10.99.0.1/24 dev proba0
python3 $SKILL_DIR/scripts/podsumowanie-sieci.py" || echo "kod-$?"
# oczekiwane: uwaga: proba0: interfejs DOWN, a ma adresy 10.99.0.1/24
# oczekiwane: uwaga: brak trasy domyślnej IPv4
# oczekiwane: kod-1
```

### Przepis 10: reguły trasowania i tablica local

```bash przepis
ip rule show
ip route show table local | grep -c '^local 127.0.0.1 '
# oczekiwane: from all lookup main
# oczekiwane: 1
```

### Przepis 11: dodanie adresu na prawdziwym interfejsie

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) i zmienia sieć serwera; tylko jako ostrzeżenie, nie wykonuj bez polecenia właściciela
sudo ip addr add 10.10.0.20/24 dev enp7s0
```

### Przepis 12: wyłączenie interfejsu

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); na enp6s0 odcina serwer od Internetu razem z sesją SSH
sudo ip link set enp7s0 down
```

## 12. Obserwacja zmian na żywo i sieć kontenerów

`ip monitor` wypisuje zdarzenia netlink w chwili, gdy się dzieją: zmianę stanu łącza, nowy adres, nową
trasę, zmianę sąsiada. Działa bez roota, ale nie kończy się sam, więc zawsze z `timeout`:

```bash
timeout 60 ip -t monitor link address route
```

Opcja `-t` dodaje znacznik czasu do każdego zdarzenia. Zastosowanie: interfejs „mruga” (na przemian
`state DOWN` i `state UP`), DHCP odnawia adres, Docker tworzy i usuwa pary `veth` przy restarcie
kontenerów.

Kontenery Dockera mają własne przestrzenie nazw sieci. Z hosta widać tylko końcówkę `vethXXXX@if2`
i most. Adres kontenera daje `docker inspect`; pełny stan sieci wewnątrz kontenera wymaga roota
(`sudo nsenter -t PID -n ip -br a`, gdzie PID to proces kontenera) albo polecenia `ip` w obrazie
kontenera. `ip netns list` nie pokazuje przestrzeni Dockera, bo Docker nie rejestruje ich w
`/run/netns`.

## 13. Polecenia zmieniające: tylko jako ostrzeżenie

| Polecenie | Skutek | Ryzyko |
|---|---|---|
| `ip addr add A/M dev IFACE` | drugi adres na interfejsie | konflikt adresów w sieci prywatnej |
| `ip addr del A/M dev IFACE` | usunięcie adresu | utrata łączności, jeśli to adres sesji |
| `ip addr flush dev IFACE` | usunięcie wszystkich adresów | natychmiastowe odcięcie interfejsu |
| `ip link set IFACE down` | wyłączenie interfejsu | na `enp6s0` koniec SSH i usług publicznych |
| `ip link set IFACE mtu N` | zmiana MTU | czarne dziury MTU, zerwane sesje TLS |
| `ip route add/del/replace` | zmiana trasy | ruch idzie złym interfejsem albo nigdzie |
| `ip route flush cache` | czyszczenie pamięci tras | zwykle bez skutków ubocznych |
| `ip neigh flush dev IFACE` | wyczyszczenie sąsiadów | chwilowa strata pakietów do czasu nowego ARP |

Każda taka zmiana jest ulotna: netplan, systemd-networkd albo Docker przywrócą swój stan po restarcie
usługi lub serwera. Zmianę trwałą robi się w plikach konfiguracji i decyduje o niej właściciel. Zasady
bezpiecznej zmiany, kolejność i powrót: `references/zmiany-i-przestrzenie-nazw.md`.

## 14. Praca na danaco-server

Na danaco-server jest ta sama wersja (`/usr/sbin/ip`, iproute2-6.19.0). Odczyt nie wymaga `sudo`:

```bash
ssh -o BatchMode=yes danaco-server 'ip -br a; ip route get 10.10.0.2; ip -s link show enp7s0'
ssh -o BatchMode=yes danaco-server 'ip -j -s link' > "$TMPDIR/serwer-link.json"
python3 $SKILL_DIR/scripts/podsumowanie-sieci.py --host danaco-server --bez-veth
```

Porównując oba serwery, sprawdź zgodność MTU na końcach łącza (`enp7s0`: 9000 i 9000, `danaco-vrack`:
1420 i 1420) oraz to, że trasa w drugą stronę idzie tym samym interfejsem (`ip route get 10.10.0.2` na
serwerze daje `dev enp7s0`).

## 15. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `RTNETLINK answers: Operation not permitted` | zmiana bez roota | to dobrze: zmiany tylko na polecenie właściciela |
| `Cannot find device "eth0"` | na serwerach nie ma `eth0` | nazwy z `ip -br link` (`enp6s0`, `enp7s0`) |
| `state UNKNOWN` na `lo` i `danaco-vrack` | interfejsy bez stanu łącza | to normalne; liczy się `UP` i `LOWER_UP` |
| most `br-*` w stanie `DOWN` z adresem | sieć Dockera bez kontenerów | to normalne (`NO-CARRIER`) |
| `ip route get` pokazuje `uid 1001` i `cache` | informacje pomocnicze | nie są częścią trasy |
| adres IPv6 bez `scope global` | tylko `fe80::` (link-local) | adres globalny ma `scope global` |
| liczniki w milionach | narastają od startu | porównuj przyrost |
| tekst wyniku zależy od wersji | parsowanie kolumn | `ip -j` |
| `ip neigh` pokazuje `STALE` | wpis dawno nieużywany | to nie błąd; `FAILED` jest błędem |
| zmiana znika po restarcie | konfiguracja trwała w netplan i networkd | zmiana w plikach, za zgodą właściciela |

## 16. Weryfikacja wyniku

1. Stan zebrano poleceniami odczytu, bez `sudo`, na właściwym serwerze (nexus lokalnie, serwer przez SSH).
2. Wybór trasy sprawdzono `ip route get` dla konkretnego celu, nie tylko lekturą tablicy.
3. Liczniki błędów oceniono jako przyrost w czasie, nie wartość bezwzględną.
4. Obraz potwierdzono drugim narzędziem: `ping` do bramy, `ss` dla połączeń, `tcpdump` dla pakietów.
5. W raporcie nie ma zmian konfiguracji wykonanych bez polecenia właściciela.

## 17. Typowe zlecenia

| Zlecenie | Polecenia |
|---|---|
| „Jaki adres ma serwer?” | `ip -br a`, `ip -6 -br a show enp6s0` |
| „Czy sieć prywatna działa?” | `ip -br link show enp7s0`, `ip route get 10.10.0.1`, `ping -c 3 10.10.0.1` |
| „Tunel nie działa” | `ip -d link show danaco-vrack`, `ip -s link show danaco-vrack`, `networkctl status danaco-vrack`, `ping -c 3 10.77.0.1` |
| „Serwer nie ma Internetu” | `ip route show default`, `ip neigh show dev enp6s0`, `ping -c 3` bramy |
| „Kontener nie wychodzi do sieci” | `ip -br a show docker0`, `ip route get 1.1.1.1 from 172.17.0.2 iif docker0` |
| „Czy karta gubi pakiety?” | `ip -s -s link show enp6s0` dwa razy w odstępie |
| „Porównaj sieć obu serwerów” | `podsumowanie-sieci.py` lokalnie i z `--host danaco-server` |

## 18. Pytania i odpowiedzi

**Czy `ip` zastępuje `ifconfig`?** Tak. `ifconfig` z net-tools jest na nexusie (`/usr/sbin/ifconfig`),
ale nie pokazuje czytelnie wielu adresów na interfejsie, tras według polityki ani JSON; w diagnozie i w
skryptach używaj `ip`.

**Dlaczego trasa domyślna IPv6 ma `metric 1024` i `onlink`?** Jest ustawiona statycznie przez konfigurację
dostawcy, a brama leży poza podsiecią `/64`; `onlink` każe jądru uznać ją za osiągalną bezpośrednio.

**Skąd wiem, czy adres pochodzi z DHCP?** `ip a show dev enp6s0` ma przy adresie słowo `dynamic` i czasy
`valid_lft`, a trasa domyślna `proto dhcp`.

**Czy mogę zmienić MTU na próbę?** Nie na serwerze bez polecenia właściciela. Sprawdź skutki w
`unshare -rn` albo zmierz właściwe MTU `ping -M do -s` i `tracepath`.

## 19. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| iproute2 | pakiet z poleceniami `ip`, `ss`, `tc`, `bridge` |
| netlink (RTNETLINK) | interfejs jądra, przez który `ip` czyta i zmienia sieć |
| MTU | największy pakiet IP przesyłany bez fragmentacji |
| `LOWER_UP` | flaga nośnika: warstwa fizyczna działa |
| `NO-CARRIER` | brak nośnika: kabel, port, most bez członków |
| tablica tras `main` / `local` | zwykłe trasy / adresy samego hosta i rozgłoszeniowe |
| reguła (`ip rule`) | wybór tablicy tras według źródła, znacznika, interfejsu |
| ARP / NDP | odwzorowanie adresu IP na MAC w IPv4 / IPv6 |
| przestrzeń nazw sieci | osobny zestaw interfejsów, tras i zapory (`ip netns`, `unshare -n`) |
| `altname` | druga nazwa interfejsu nadana przez udev |

## 20. Licencja programu

- `ip` (iproute2): GNU GPL w wersji 2 (`/usr/share/doc/iproute2/copyright`).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/odczyt-stanu.md](references/odczyt-stanu.md) | gdy czytasz wynik `ip a`, `ip link`, `ip -s link`, `ip neigh` albo przetwarzasz JSON |
| [references/trasy-i-reguly.md](references/trasy-i-reguly.md) | gdy ustalasz, którędy idzie ruch: `ip route get`, tablice, reguły, IPv6, trasy Dockera i tunelu |
| [references/zmiany-i-przestrzenie-nazw.md](references/zmiany-i-przestrzenie-nazw.md) | gdy ktoś każe zmienić adres, trasę lub MTU: ryzyka, trwała konfiguracja, ćwiczenie w `unshare -rn` |
| [scripts/podsumowanie-sieci.py](scripts/podsumowanie-sieci.py) | gdy chcesz jednym poleceniem zobaczyć stan wszystkich interfejsów i uwagi, lokalnie lub na danaco-server |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ip` · danaco-id-1209 · plik `SKILL.md`

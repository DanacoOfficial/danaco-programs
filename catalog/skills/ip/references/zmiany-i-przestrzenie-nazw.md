---
skill: ip
danaco-id: danaco-id-1209
program: ip
plik: references/zmiany-i-przestrzenie-nazw.md
temat: "Zmiany konfiguracji ip: ryzyka, ulotność, trwała konfiguracja w netplan i systemd-networkd, bezpieczna kolejność, ćwiczenie zmian w unshare -rn"
---

# Zmiany konfiguracji i izolowane przestrzenie nazw

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie dotyczy zmiany sieci: dodania adresu, zmiany MTU, nowej trasy,
wyłączenia interfejsu, wyczyszczenia sąsiadów. Asystent diagnostyczny takich zmian nie wykonuje sam:
opisuje je jako ostrzeżenie z ryzykiem i przekazuje właścicielowi. Ten plik mówi, co dokładnie zrobi
dane polecenie, dlaczego zmiana jest ulotna, gdzie leży konfiguracja trwała i jak sprawdzić składnię bez
dotykania sieci serwera.

## 1. Właściwości zmian przez `ip`

- Wymagają roota. Bez `sudo` każde `add`, `del`, `set`, `flush` kończy się `RTNETLINK answers:
  Operation not permitted` z kodem 2. To zabezpieczenie, nie usterka do obejścia.
- Działają natychmiast i bez pytania. Nie ma trybu próbnego ani cofnięcia.
- Są ulotne: po restarcie serwera albo usługi sieciowej stan wraca do konfiguracji trwałej.
- Mogą odciąć sesję: zmiana na interfejsie, przez który idzie Twoje SSH (`enp6s0` dla połączeń z
  zewnątrz, `danaco-vrack` lub `enp7s0` dla połączeń między serwerami), przerywa pracę w pół polecenia.

## 2. Konfiguracja trwała na serwerach Danaco

| Element | danaco-nexus | danaco-kvm-gra2 | Narzędzie |
|---|---|---|---|
| `enp6s0` (publiczny, DHCP) | `/etc/netplan/danaco-cloud-init.yaml` | `/etc/netplan/50-cloud-init.yaml` | netplan, systemd-networkd |
| `enp7s0` (10.10.0.0/24) | `/etc/netplan/danaco-vrack-enp7s0.yaml` | `/etc/systemd/network/danaco-vrack-enp7s0.network` | netplan / networkd |
| `danaco-vrack` (WireGuard) | `/etc/systemd/network/danaco-vrack.netdev`, `.network` | to samo | systemd-networkd |
| mosty i `veth` | Docker | Incus (`veth` kontenerów, bez mostów) | `docker network`, `incus network` |

Katalogi `/etc/netplan` i `/etc/systemd/network` mają własne pliki `README.md` z opisem. Klucze
prywatne WireGuard leżą w `/etc/systemd/network/danaco-vrack-key-*`; nie wypisuj ich treści.
Stan zarządzania sprawdzisz bez roota: `networkctl list` (kolumna `SETUP`: `configured`, `unmanaged`).

## 3. Ryzyko poleceń zmieniających

| Polecenie | Co zrobi | Najgorszy skutek | Bezpieczniejsza droga |
|---|---|---|---|
| `ip addr add 10.10.0.20/24 dev enp7s0` | drugi adres w sieci prywatnej | konflikt z innym hostem | uzgodnić adres, wpisać do netplan |
| `ip addr del ... dev enp6s0` | usuwa adres publiczny | serwer niedostępny z Internetu | nie wykonywać zdalnie |
| `ip addr flush dev IFACE` | usuwa wszystkie adresy | odcięcie interfejsu | nigdy na `enp6s0` |
| `ip link set IFACE down` | wyłącza interfejs | koniec sesji, usług, tunelu | konsola awaryjna dostawcy |
| `ip link set IFACE mtu N` | zmienia MTU | czarne dziury MTU, zrywane TLS | najpierw pomiar `ping -M do`, `tracepath` |
| `ip route add/replace default ...` | zmienia trasę domyślną | brak Internetu | konfiguracja netplan i `netplan try` |
| `ip route del 10.10.0.0/24 ...` | usuwa trasę sieci prywatnej | ruch między serwerami przez Internet albo wcale | nie usuwać tras `proto kernel` |
| `ip neigh flush dev IFACE` | czyści sąsiadów | chwilowa strata pakietów | zwykle niepotrzebne |
| `ip link add ... type dummy` | nowy interfejs | śmieci w konfiguracji | tylko w `unshare -rn` |

`netplan try` stosuje konfigurację z automatycznym wycofaniem po 120 sekundach bez potwierdzenia; to
właściwa droga trwałej zmiany na serwerze zdalnym i decyzja właściciela.

## 4. Kolejność bezpiecznej zmiany (dla właściciela)

1. Zapisz stan: `ip -j a`, `ip -j route`, `ip -j rule` do plików w katalogu projektu.
2. Upewnij się, że sesja nie idzie przez zmieniany interfejs (`ss -tnp | grep ssh`, `ip route get`
   adresu, z którego jesteś połączony).
3. Przygotuj powrót: zaplanowane polecenie przywracające stan (np. przez `systemd-run --on-active=5min`)
   albo dostęp do konsoli awaryjnej dostawcy.
4. Wykonaj zmianę jednym poleceniem i sprawdź `ip route get`, `ping` do routera i drugiego serwera.
5. Jeśli zmiana ma przetrwać restart, przenieś ją do netplan lub networkd i zastosuj `netplan try`.

## 5. Ćwiczenie zmian bez roota: `unshare -rn`

`unshare -rn` tworzy nową przestrzeń nazw użytkownika i sieci; konto jest w niej rootem, ale widzi tylko
pustą sieć z wyłączoną pętlą zwrotną. Na obu serwerach jest to dozwolone
(`kernel.apparmor_restrict_unprivileged_userns = 0`). Wszystko znika po zakończeniu polecenia.

Sprawdzone 09.10.2026:

```bash
unshare -rn sh -c '
ip link set lo up
ip link add proba0 type dummy
ip addr add 10.99.0.1/24 dev proba0
ip link set proba0 up mtu 1420
ip route add 10.98.0.0/24 via 10.99.0.254
ip neigh add 10.99.0.5 lladdr 02:00:00:00:00:05 dev proba0 nud permanent
ip -br a; ip route; ip route get 10.98.0.7; ip neigh'
```

Wynik: `proba0` z adresem `10.99.0.1/24`, trasa `10.98.0.0/24 via 10.99.0.254 dev proba0`, wybór trasy
`10.98.0.7 via 10.99.0.254 dev proba0 src 10.99.0.1`, sąsiad `PERMANENT`. Po `ip link set proba0 down`
pytanie o trasę daje `Network is unreachable`. W tej przestrzeni można też tworzyć pary `veth`
(`ip link add veth-a type veth peer name veth-b`) i kolejki `tc` (np. `tc qdisc add dev lo root netem
delay 25ms`), co pozwala odtworzyć opóźnienia i straty do ćwiczeń z `ping` i `iperf3`.

Ograniczenia: w `unshare -rn` nie ma dostępu do kart fizycznych, tras serwera ani zapory; to piaskownica
do nauki składni i do przepisów sprawdzalnych, nie do diagnozy sieci serwera.

## 6. `ip netns` a `unshare`

`ip netns add NAZWA` tworzy nazwaną przestrzeń w `/run/netns` i wymaga roota. Na nexusie katalog
`/run/netns` nie istnieje (09.10.2026), więc `ip netns list` nic nie zwraca; Docker używa własnych,
nienazwanych przestrzeni. Do ćwiczeń bez roota wystarcza `unshare -rn`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ip` · danaco-id-1209 · plik `references/zmiany-i-przestrzenie-nazw.md`

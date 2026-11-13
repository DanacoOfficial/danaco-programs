---
skill: ip
danaco-id: danaco-id-1209
program: ip
plik: references/trasy-i-reguly.md
temat: "Trasowanie: ip route get, tablice main i local, reguły ip rule, trasy IPv6, trasy sieci prywatnej, tunelu i Dockera, typowe błędy trasowania"
---

# Trasy i reguły trasowania

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy ustalasz, którędy jądro wyśle pakiet: ruch do drugiego serwera idzie złym
interfejsem, odpowiedź wraca inną drogą niż zapytanie, kontener nie wychodzi do sieci, adres źródłowy
jest nie ten, którego oczekuje zapora po drugiej stronie, albo `ip route` pokazuje coś, czego nie
rozumiesz. Przykłady pochodzą z danaco-nexus (09.10.2026).

## 1. `ip route get`: jedyna wiarygodna odpowiedź

Tablica tras to dane wejściowe; o wyborze decyduje jądro na podstawie reguł, tablic, metryk i
najdłuższego dopasowania prefiksu. `ip route get CEL` zadaje jądru to samo pytanie, które zada przy
wysyłce pakietu:

```text
$ ip route get 1.1.1.1
1.1.1.1 via 5.39.69.254 dev enp6s0 src 5.39.69.152 uid 1001
$ ip route get 10.10.0.1
10.10.0.1 dev enp7s0 src 10.10.0.2 uid 1001
$ ip route get 10.77.0.1
10.77.0.1 dev danaco-vrack src 10.77.0.2 uid 1001
```

| Pole | Znaczenie |
|---|---|
| `via` | router; brak `via` oznacza cel w tej samej podsieci |
| `dev` | interfejs wyjściowy |
| `src` | adres źródłowy, który dostanie pakiet (ważne dla zapór po drugiej stronie) |
| `uid`, `cache` | informacje pomocnicze, nie są częścią trasy |
| `local` | cel to adres tego hosta (`ip route get 127.0.0.1` daje `local 127.0.0.1 dev lo`) |

Warianty pytania:

| Pytanie | Polecenie |
|---|---|
| trasa przy wymuszonym źródle | `ip route get 10.10.0.1 from 10.77.0.2` |
| trasa pakietu przychodzącego z kontenera | `ip route get 1.1.1.1 from 172.17.0.2 iif docker0` |
| trasa pakietu ze znacznikiem zapory | `ip route get 8.8.8.8 mark 0x1` |
| IPv6 | `ip -6 route get 2606:4700:4700::1111` |
| JSON do skryptu | `ip -j route get 10.10.0.1` |

Błąd `RTNETLINK answers: Network is unreachable` (kod 2) oznacza, że żadna trasa nie pasuje albo
interfejs trasy jest wyłączony.

## 2. Tablica `main`

```text
default via 5.39.69.254 dev enp6s0 proto dhcp src 5.39.69.152 metric 100
5.39.69.0/24 dev enp6s0 proto kernel scope link src 5.39.69.152 metric 100
10.10.0.0/24 dev enp7s0 proto kernel scope link src 10.10.0.2
10.77.0.0/24 dev danaco-vrack proto kernel scope link src 10.77.0.2
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1
172.18.0.0/16 dev br-07aa37444edc proto kernel scope link src 172.18.0.1 linkdown
213.186.33.99 via 5.39.69.254 dev enp6s0 proto dhcp src 5.39.69.152 metric 100
```

| Słowo | Znaczenie |
|---|---|
| `proto kernel` | trasa dodana automatycznie z adresu interfejsu |
| `proto dhcp` | trasa z DHCP (router domyślny, trasa do serwera DNS dostawcy) |
| `proto static` | trasa z konfiguracji (netplan, networkd) |
| `scope link` | cel bezpośrednio w segmencie, bez routera |
| `metric` | priorytet przy kilku trasach do tego samego celu; mniejsza wygrywa |
| `linkdown` | trasa nieaktywna, interfejs bez nośnika (most Dockera bez kontenerów) |

Najdłuższy prefiks wygrywa: trasa `/32` do jednego hosta jest ważniejsza od `/24`, a ta od `default`.

## 3. Tablica `local` i inne tablice

`ip route show table local` zawiera adresy samego hosta (`local 10.10.0.2 dev enp7s0 ...`) i adresy
rozgłoszeniowe. Jądro sprawdza ją przed `main`, dlatego pakiet do własnego adresu nigdy nie wychodzi
na kabel. `ip route show table all` pokazuje wszystkie tablice, także IPv6 i `fe80::/64` na każdym
interfejsie z IPv6.

## 4. Reguły: `ip rule`

```text
0:      from all lookup local
32766:  from all lookup main
32767:  from all lookup default
```

To stan domyślny na obu serwerach: brak polityki trasowania. Dodatkowe reguły (np. `from 10.77.0.0/24
lookup 100` albo `fwmark 0x1 lookup 200`) pojawiają się przy VPN-ach i wielu łączach; wtedy
`ip route` (tablica `main`) nie mówi całej prawdy, a `ip route get` z `from` lub `mark` tak.

## 5. IPv6

- `ip -6 route` pokazuje trasy IPv6; trasa domyślna na serwerach ma `proto static`, `metric 1024`
  i `onlink` (router poza prefiksem `/64`, ustawiony przez konfigurację dostawcy).
- Każdy interfejs z IPv6 ma trasę `fe80::/64`; to adresy link-local i ich obecność jest normalna.
- Adres globalny serwera ma `scope global`; sam `fe80::` nie wystarczy do ruchu z Internetem.
- Sąsiedzi IPv6 (NDP) z flagą `router` to routery dostawcy.

## 6. Ruch między serwerami Danaco

| Cel z nexusa | Interfejs | MTU | Uwagi |
|---|---|---|---|
| `10.10.0.1` (danaco-kvm-gra2) | `enp7s0` | 9000 | sieć prywatna; `ping -M do -s 8972` przechodzi |
| `10.77.0.1` (danaco-kvm-gra2) | `danaco-vrack` | 1420 | WireGuard; `ping -M do -s 1392` przechodzi, `1393` nie |
| adres publiczny danaco-kvm-gra2 | `enp6s0` | 1500 | przez Internet i router dostawcy |

Trasa w drugą stronę na danaco-kvm-gra2: `ip route get 10.10.0.2` daje `dev enp7s0 src 10.10.0.1`. Gdy obie
strony wybierają ten sam rodzaj łącza, ruch jest symetryczny; asymetria (zapytanie przez `enp7s0`,
odpowiedź przez `danaco-vrack`) kończy się odrzuceniem przez zapory ze stanem.

## 7. Kontenery Dockera

- Każda sieć Dockera to most (`docker0`, `br-<id>`) z trasą `172.x.0.0/16 dev br-... proto kernel`.
- Ruch kontenera do Internetu: `ip route get 1.1.1.1 from 172.17.0.2 iif docker0` daje `via` routera
  dostawcy i `dev enp6s0`; NAT (maskarada) robi zapora, nie `ip`.
- Most bez kontenerów ma trasę z `linkdown`, co jest normalne.

## 8. Typowe błędy trasowania

| Objaw | Sprawdzenie | Przyczyna |
|---|---|---|
| ruch do drugiego serwera idzie przez Internet | `ip route get 10.10.0.1` | brak adresu na `enp7s0`, interfejs `DOWN` |
| `Network is unreachable` | `ip route`, `ip -br link` | brak trasy albo interfejs wyłączony |
| odpowiedzi nie wracają | `ip route get` po obu stronach | asymetria tras, filtr `rp_filter` |
| zapora po drugiej stronie odrzuca | `ip route get CEL` (pole `src`) | inny adres źródłowy niż oczekiwany |
| brak Internetu po zmianie sieci | `ip route show default` | zniknęła trasa domyślna (DHCP, ręczny `flush`) |
| tylko część celów osiągalna | `ip rule`, `ip route show table all` | reguła polityki kieruje ruch do innej tablicy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ip` · danaco-id-1209 · plik `references/trasy-i-reguly.md`

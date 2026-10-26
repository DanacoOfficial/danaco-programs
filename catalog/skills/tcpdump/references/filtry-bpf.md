---
skill: tcpdump
danaco-id: danaco-id-1203
program: tcpdump
plik: references/filtry-bpf.md
temat: "Filtry BPF tcpdump: prymitywy host, net, port, flagi TCP, przesunięcia w nagłówkach, gotowe filtry diagnostyczne, kontrola składni"
---

# Filtry BPF dla tcpdump

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy budujesz filtr dla `tcpdump`: chcesz złapać tylko nowe połączenia, zerwania,
odpowiedzi DNS, pakiety z flagą DF, ruch jednej podsieci albo treść zaczynającą się od konkretnych
bajtów. Każdy filtr z tabel poniżej sprawdzono na próbce z `scripts/generuj-pcap.py` (16 pakietów); liczba
w ostatniej kolumnie to wynik `tcpdump -nn -r probka.pcap 'FILTR' | wc -l`.

## 1. Zasady składni

- Filtr to ostatni argument (albo kilka argumentów), najlepiej cały w apostrofach: `'tcp port 443'`.
- Prymitywy łączysz `and` (`&&`), `or` (`||`), `not` (`!`) i nawiasami; bez apostrofów powłoka zje
  nawiasy i wykrzykniki.
- Kwalifikatory: kierunek (`src`, `dst`), typ (`host`, `net`, `port`, `portrange`), protokół (`ip`,
  `ip6`, `tcp`, `udp`, `icmp`, `icmp6`, `arp`, `ether`).
- Wyrażenie `proto[przesunięcie:rozmiar]` czyta bajty nagłówka: `tcp[13]` to bajt flag TCP, `ip[8]` to
  TTL, `ip[6:2]` to pole flag i przesunięcia fragmentu.
- Nazwane stałe: `tcpflags`, `tcp-syn`, `tcp-ack`, `tcp-fin`, `tcp-rst`, `tcp-push`, `tcp-urg`,
  `icmptype`, `icmp-echo`, `icmp-echoreply`, `icmp-unreach`, `icmp-timxceed`, `icmp6type`, `icmp6-echo`.
- Składnię sprawdzasz bez roota: `tcpdump -y EN10MB -d 'FILTR'`. Błąd daje kod 1 i komunikat
  `can't parse filter expression: syntax error`. Opcja `-y EN10MB` usuwa ostrzeżenie `assuming Ethernet`.

## 2. Adresy, porty, protokoły

| Cel | Filtr | Próbka |
|---|---|---|
| jeden host w obie strony | `host 10.10.0.53` | 2 |
| ruch z podsieci na port SSH | `src net 10.10.0.0/24 and dst port 22` | 1 |
| port w obie strony | `port 443` | 8 |
| TCP poza portem 443 | `tcp and not port 443` | 3 |
| zakres portów | `portrange 5000-6000` | 2 |
| tylko IPv6 | `ip6` | 1 |
| ICMPv6 echo | `icmp6[icmp6type] == icmp6-echo` | 1 |
| ICMP echo request | `icmp[icmptype] == icmp-echo` | 1 |
| adres MAC | `ether host 9c:6b:00:cc:4e:93` | 16 |

Filtr `ether` działa tylko na interfejsach z nagłówkiem Ethernet. Na `danaco-vrack` (WireGuard, typ łącza
`RAW (Raw IP)`) i na `any` (typ `LINUX_SLL2`) adresów MAC nie ma.

## 3. Flagi TCP

Bajt flag TCP (`tcp[13]`, nazwa `tcp[tcpflags]`): FIN=1, SYN=2, RST=4, PSH=8, ACK=16, URG=32.

| Cel | Filtr | Próbka |
|---|---|---|
| sam SYN (nowe połączenia przychodzące i wychodzące) | `tcp[tcpflags] == tcp-syn` | 3 |
| to samo liczbowo | `tcp[13] == 2` | 3 |
| SYN albo SYN-ACK | `tcp[tcpflags] & tcp-syn != 0` | 4 |
| tylko SYN-ACK (serwer przyjął) | `tcp[tcpflags] & (tcp-syn\|tcp-ack) == (tcp-syn\|tcp-ack)` | 1 |
| zerwania | `tcp[tcpflags] & tcp-rst != 0` | 1 |
| otwarcia i zamknięcia razem | `tcp[tcpflags] & (tcp-syn\|tcp-fin) != 0` | 6 |
| segmenty z danymi aplikacji | `tcp[tcpflags] & tcp-push != 0 and tcp port 443` | 1 |

W tabeli znak `|` jest poprzedzony ukośnikiem tylko ze względu na składnię tabeli; w poleceniu wpisujesz
`(tcp-syn|tcp-ack)`.

Rozpoznanie sytuacji po flagach:

- `SYN` bez `SYN-ACK` w odpowiedzi: zapora po drodze albo na celu odrzuca pakiet po cichu.
- `SYN` i natychmiast `RST` od celu: port zamknięty, nikt nie słucha.
- `RST` w środku sesji: aplikacja zamknęła gniazdo z nieodczytanymi danymi, limit czasu urządzenia
  pośredniego albo odrzucenie przez zaporę ze stanem.
- `FIN` z obu stron: zwykłe zamknięcie.

## 4. Pola nagłówka IP i rozmiary

| Cel | Filtr | Próbka |
|---|---|---|
| pakiety z flagą DF (nie fragmentować) | `ip[6:2] & 0x4000 != 0` | 15 |
| fragmenty IP | `ip[6:2] & 0x3fff != 0` | 0 |
| mały TTL (pętle, dalekie źródła) | `ip[8] < 10` | 0 |
| pakiety większe niż 60 bajtów | `greater 60` | 6 |
| pakiety mniejsze niż 60 bajtów | `less 60` | 10 |
| ICMP „wymagana fragmentacja” (problem MTU) | `icmp[icmptype] == icmp-unreach and icmp[icmpcode] == 4` | 0 |
| ICMP „przekroczony TTL” (traceroute) | `icmp[icmptype] == icmp-timxceed` | 0 |

`greater` i `less` porównują długość całej ramki, nie pole `length` z wiersza wyniku.

## 5. Treść pakietu

Długość nagłówka TCP jest zmienna, więc dane aplikacji zaczynają się pod przesunięciem
`(tcp[12:1] & 0xf0) >> 2`.

| Cel | Filtr | Próbka |
|---|---|---|
| żądanie HTTP `GET` (bajty `GET `) | `tcp[((tcp[12:1] & 0xf0) >> 2):4] = 0x47455420` | 1 |
| żądanie HTTP `POST` (bajty `POST`) | `tcp[((tcp[12:1] & 0xf0) >> 2):4] = 0x504f5354` | 0 |
| odpowiedzi DNS (bit QR) | `udp port 53 and udp[10] & 0x80 != 0` | 1 |
| zapytania DNS | `udp port 53 and udp[10] & 0x80 = 0` | 1 |
| TLS ClientHello (początek sesji HTTPS) | `tcp port 443 and tcp[((tcp[12:1] & 0xf0) >> 2)] = 0x16` | 0 |

Filtry na treści działają tylko na ruchu nieszyfrowanym i tylko na początku segmentu.

## 6. Gotowe filtry diagnostyczne dla serwerów Danaco

| Zlecenie | Interfejs | Filtr |
|---|---|---|
| czy dochodzą połączenia HTTPS | `enp6s0` | `tcp port 443 and tcp[tcpflags] & (tcp-syn\|tcp-rst) != 0` |
| ruch między serwerami w sieci prywatnej | `enp7s0` | `net 10.10.0.0/24 and not port 22` |
| ruch tunelu WireGuard | `danaco-vrack` | `host 10.77.0.1 and not port 22` |
| zaszyfrowany ruch tunelu na łączu publicznym | `enp6s0` | `udp port 51820` |
| usługa diagnostyczna | `danaco-vrack` | `tcp port 9180` |
| DNS serwera | `any` | `port 53` |
| poczta przychodząca | `enp6s0` | `tcp port 25 and tcp[tcpflags] == tcp-syn` |
| ruch kontenera | `docker0` | `host 172.17.0.2` |
| problemy MTU | `any` | `icmp[icmptype] == icmp-unreach and icmp[icmpcode] == 4` |

## 7. Błędy i ich znaczenie

| Komunikat | Przyczyna |
|---|---|
| `can't parse filter expression: syntax error` | literówka, brak apostrofów, nieznane słowo albo kwalifikator w złym miejscu (`port src 80` zamiast `src port 80`) |
| `unknown host 'nazwa'` | nazwa hosta w filtrze nie rozwiązuje się; używaj adresów IP |
| `ether proto` / brak wyników na `danaco-vrack` | interfejs bez warstwy Ethernet |
| filtr przechodzi, a wynik pusty | filtr za wąski albo zdarzenie nie wystąpiło; wywołaj je ręcznie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tcpdump` · danaco-id-1203 · plik `references/filtry-bpf.md`

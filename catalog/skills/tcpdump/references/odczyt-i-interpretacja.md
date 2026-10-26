---
skill: tcpdump
danaco-id: danaco-id-1203
program: tcpdump
plik: references/odczyt-i-interpretacja.md
temat: "Odczyt wyniku tcpdump: wiersze TCP, UDP, DNS, ICMP, formaty czasu, statystyki z pliku pcap, obrazy typowych awarii"
---

# Odczyt i interpretacja wyniku tcpdump

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz już wynik `tcpdump` (na ekranie albo w pliku pcap) i trzeba ocenić, co
oznacza: czy połączenie się nawiązało, kto je zamknął, czy DNS odpowiedział, czy są retransmisje albo
problem MTU. Przykłady pochodzą z próbki `scripts/generuj-pcap.py`, której zawartość opisuje sekcja 1.

## 1. Zawartość próbki z generatora

| Nr | Czas (UTC) | Pakiet | Co ilustruje |
|---|---|---|---|
| 1–3 | 10:00:00.000–.050 | `10.10.0.2.50000 > 10.10.0.1.443` SYN, SYN-ACK, ACK | uzgodnienie TCP |
| 4–5 | .075–.100 | `GET / HTTP/1.1` (32 bajty) i ACK | dane aplikacji, `-A` |
| 6–7 | .125–.150 | SYN na port 5432, odpowiedź `Flags [R.]` | port zamknięty |
| 8–9 | .175–.200 | DNS `A? example.com.` i odpowiedź `1/0/0 A 192.0.2.10` | zapytanie i odpowiedź DNS |
| 10–11 | .225–.250 | ICMP echo request i reply, id 77 | ping |
| 12–14 | .275–.325 | `Flags [F.]` z obu stron i ACK | uporządkowane zamknięcie |
| 15 | .350 | samotny SYN na port 22 | brak odpowiedzi (zapora) |
| 16 | .375 | `IP6 2001:db8::2 > 2001:db8::1: ICMP6, echo request` | IPv6 |

Adresy MAC w ramkach odpowiadają kartom `enp7s0` obu serwerów, ale ruch jest sztuczny. Adresy
`192.0.2.10` i `2001:db8::/32` są zarezerwowane do dokumentacji.

## 2. Wiersz TCP

```text
10:00:00.025000 IP 10.10.0.1.443 > 10.10.0.2.50000: Flags [S.], seq 5000, ack 1001, win 64240, length 0
10:00:00.075000 IP 10.10.0.2.50000 > 10.10.0.1.443: Flags [P.], seq 1:33, ack 1, win 64240, length 32
```

- `Flags [S.]` to SYN-ACK, `[P.]` to PSH z ACK (dane), `[.]` to sam ACK, `[F.]` to FIN, `[R.]` to RST.
- Po uzgodnieniu `tcpdump` pokazuje numery względne: `seq 1:33` to bajty 1–32 tej sesji. Opcja `-S`
  wyłącza tę zamianę, gdy porównujesz z przechwytem z drugiego serwera.
- `length 32` to długość danych TCP. Długość całego pakietu IP pokazuje `-v` (`length 72` w nawiasie).
- Na prawdziwym ruchu widać jeszcze `options [mss 1460,sackOK,TS val ... ecr ...,nop,wscale 7]`. MSS w SYN
  mówi, jaki rozmiar segmentu przyjmuje strona: 1460 dla MTU 1500, 8960 dla MTU 9000 na `enp7s0`, około
  1380 przez tunel `danaco-vrack` z MTU 1420.

## 3. Wiersz UDP i DNS

```text
10:00:00.175000 IP 10.10.0.2.40000 > 10.10.0.53.53: 6699+ A? example.com. (29)
10:00:00.200000 IP 10.10.0.53.53 > 10.10.0.2.40000: 6699 1/0/0 A 192.0.2.10 (45)
```

- `6699` to identyfikator zapytania (dziesiętnie); odpowiedź ma ten sam numer.
- `+` po numerze to flaga rekursji w zapytaniu. `A?` to typ pytania, `(29)` długość danych UDP.
- `1/0/0` to liczba rekordów w sekcjach odpowiedzi, autorytatywnej i dodatkowej.
- Odpowiedź z błędem ma postać `6699 NXDomain 0/1/0` (nazwa nie istnieje) albo `ServFail` (awaria
  resolwera). `NXDomain` to poprawna odpowiedź DNS, nie problem sieci.
- Z `-q` każdy datagram jest skrócony do `UDP, length 29` bez dekodowania DNS.

## 4. Wiersz ICMP

```text
10:00:00.225000 IP 10.10.0.2 > 10.10.0.1: ICMP echo request, id 77, seq 1, length 40
```

Komunikaty ICMP ważne w diagnozie:

| Wiersz | Znaczenie |
|---|---|
| `ICMP echo request` / `echo reply` | ping; brak `reply` przy obecnym `request` to strata albo filtr na celu |
| `ICMP host X unreachable` | router nie dostarczył pakietu |
| `ICMP X tcp port N unreachable` / `udp port N unreachable` | na celu nie ma usługi (dla UDP, np. `tracepath`) |
| `ICMP X unreachable - need to frag (mtu 1420)` | pakiet z DF za duży dla łącza; problem MTU |
| `ICMP time exceeded in-transit` | TTL wyczerpany: `tracepath`, `mtr` albo pętla trasowania |

## 5. Formaty czasu

| Opcja | Postać | Zastosowanie |
|---|---|---|
| domyślnie | `10:00:00.025000` | godzina w strefie serwera (UTC na serwerach Danaco) |
| `-tttt` | `2026-10-09 10:00:00.025000` | raport z datą |
| `-ttttt` | ` 00:00:00.025000` | czas od pierwszego pakietu, do pomiaru odstępów |
| `-ttt` | odstęp od poprzedniego pakietu | szukanie przerw i opóźnień odpowiedzi |
| `-tt` | `1791540000.025000` | znacznik Unix do łączenia z dziennikami |

Zmienna `TZ` zmienia strefę wypisywania (`TZ=Europe/Warsaw tcpdump -tttt -r plik.pcap`); plik pcap
zawsze przechowuje czas Unix.

## 6. Statystyki z pliku pcap

Bez roota, na dowolnym pliku:

| Pytanie | Polecenie |
|---|---|
| ile pakietów | `tcpdump -r plik.pcap --count` |
| ile pasuje do filtra | `tcpdump -r plik.pcap --count 'tcp[tcpflags] & tcp-rst != 0'` |
| kto wysyła najwięcej | `tcpdump -nn -q -r plik.pcap ip \| awk '{print $3}' \| sed 's/\.[0-9]*$//' \| sort \| uniq -c \| sort -rn` |
| do jakich portów idą nowe połączenia | `tcpdump -nn -r plik.pcap 'tcp[tcpflags] == tcp-syn' \| awk '{print $5}' \| sed 's/.*\.//' \| sort \| uniq -c` |
| wycinek jednej sesji do nowego pliku | `tcpdump -r plik.pcap -w sesja.pcap 'host 10.10.0.1 and port 50000'` |
| pierwsze i ostatnie pakiety | `tcpdump -nn -tttt -r plik.pcap -c 1` oraz `... \| tail -1` |

Na próbce z generatora adres `10.10.0.2` wysyła 8 pakietów IPv4 (najwięcej), a sam SYN ma 3 pakiety:
do portów 443, 5432 i 22.

## 7. Obrazy typowych awarii

| Obraz w przechwycie | Interpretacja | Następny krok |
|---|---|---|
| tylko SYN od klienta, powtarzany po 1, 2, 4 s | pakiet dociera, odpowiedź nie wychodzi: zapora serwera (`ufw` z `deny`) | `sudo ufw status`, `ss -tlnp` |
| brak jakiegokolwiek pakietu przy próbie połączenia | ruch nie dociera do interfejsu | zły adres, zapora dostawcy, inna trasa (`ip route get`) |
| SYN i od razu RST od serwera | nikt nie słucha na porcie albo usługa słucha na 127.0.0.1 | `ss -tlnp` |
| uzgodnienie OK, dane, potem RST od serwera | aplikacja zamyka połączenie (błąd, limit, odrzucenie) | dziennik aplikacji |
| małe pakiety przechodzą, duże giną, brak ICMP | czarna dziura MTU (tunel z MTU 1420) | `ping -M do -s` na celu, `tracepath` |
| ten sam `seq` powtórzony kilka razy | retransmisje: strata albo przeciążony cel | `ss -ti` (licznik `retrans`), `mtr` |
| zapytanie DNS bez odpowiedzi | resolwer nie odpowiada albo zapora blokuje port 53 | `resolvectl status`, inny resolwer |
| `packets dropped by kernel` większe od zera | przechwyt nie nadążał | węższy filtr, `-s 128`, zapis `-w` zamiast wypisywania |

## 8. Wiarygodność obrazu

- Przechwyt na serwerze widzi pakiet przed zaporą `nftables` dla ruchu przychodzącego i po niej dla
  wychodzącego. SYN widoczny w `tcpdump` i odrzucony przez zaporę to normalny obraz blokady.
- Sumy kontrolne ruchu wychodzącego bywają `incorrect`, bo liczy je karta sieciowa po przechwycie.
- Pakiety większe niż MTU w przechwycie to skutek GSO/GRO, nie błąd łącza.
- Na `any` ten sam pakiet może pojawić się dwa razy (na moście `docker0` i na `veth`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tcpdump` · danaco-id-1203 · plik `references/odczyt-i-interpretacja.md`

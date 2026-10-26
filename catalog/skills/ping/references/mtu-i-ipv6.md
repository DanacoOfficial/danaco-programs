---
skill: ping
danaco-id: danaco-id-1210
program: ping
plik: references/mtu-i-ipv6.md
temat: "MTU ścieżki ping -M do -s, rozmiary nagłówków, czarne dziury MTU, MTU łączy Danaco, IPv6: ping -6, adresy link-local, NDP"
---

# MTU ścieżki i IPv6

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy małe pakiety przechodzą, a duże nie (zawieszone transfery, zrywane sesje TLS,
`git push` przez tunel stoi), gdy trzeba ustalić MTU ścieżki do hosta albo sprawdzić łączność IPv6.
Wartości dla łączy Danaco zmierzono 09.10.2026 na danaco-nexus.

## 1. Rozmiar pakietu w `ping`

`-s N` to liczba bajtów danych ICMP. Pakiet na łączu jest większy o nagłówki:

| Rodzina | Nagłówek IP | Nagłówek ICMP | Pakiet |
|---|---|---|---|
| IPv4 | 20 | 8 | `N + 28` |
| IPv6 | 40 | 8 | `N + 48` |

Wiersz `PING 10.10.0.1 (10.10.0.1) 1472(1500) bytes of data.` pokazuje obie liczby: dane i pakiet.
Zakres `-s` to 0–65507 (`ping: invalid -s value: '70000': out of range: 0 <= value <= 65507`).

## 2. Tryby `-M`

| Tryb | Znaczenie |
|---|---|
| `do` | zakaz fragmentacji (flaga DF); za duży pakiet zostaje odrzucony |
| `want` | DF ustawione, ale jądro może fragmentować lokalnie |
| `dont` | bez DF; pakiet może być fragmentowany po drodze |
| `probe` | DF i ignorowanie zapamiętanego PMTU (pomiar od zera) |

Do pomiaru MTU służy wyłącznie `-M do`.

## 3. Pomiary na łączach Danaco

| Cel | Droga | `-s` przechodzi | `-s` nie przechodzi | MTU |
|---|---|---|---|---|
| `10.10.0.1` | `enp7s0` | 8972 (pakiet 9000) | 8973: `sendmsg: Komunikat za długi`, `+1 errors` | 9000 |
| `10.77.0.1` | `danaco-vrack` | 1392 (pakiet 1420) | 1393: `+1 errors` | 1420 |
| `1.1.1.1` | `enp6s0`, Internet | 1472 (pakiet 1500) | 1473 | 1500 |

Za duży pakiet względem MTU własnego interfejsu odrzuca od razu jądro (`+1 errors`, kod 1, komunikat
w języku systemu). Za duży względem dalszego odcinka powinien wywołać komunikat ICMP od routera z MTU
tego odcinka; jądro zapamiętuje wtedy PMTU dla celu.

Skrypt `scripts/mtu-sciezki.sh HOST [MAKS_MTU]` wyszukuje binarnie największy przechodzący ładunek
(domyślnie od MTU 9000 w dół). Wyniki 09.10.2026: `10.77.0.1` daje 1420, `10.10.0.1` daje 9000,
`1.1.1.1` z `MAKS_MTU` 1500 daje 1500. Gdy próby giną bez odpowiedzi, każda czeka 1 s (`-W 1`), więc
pomiar trwa do kilkunastu sekund (dla tunelu około 8 s).

## 4. Czarna dziura MTU

Objawy: połączenie TCP nawiązuje się (małe pakiety SYN), krótkie odpowiedzi przechodzą, a transfer
dużych danych stoi do limitu czasu. Przyczyna: na ścieżce jest odcinek z mniejszym MTU, a komunikaty
ICMP o fragmentacji są blokowane po drodze, więc nadawca nie zmniejsza pakietów.

Diagnoza:

1. `ping -M do -s 1472 CEL` przechodzi, a odpowiedź z serwera przy dużym transferze nie: podejrzenie MTU.
2. `scripts/mtu-sciezki.sh CEL`: rzeczywiste MTU ścieżki.
3. `tracepath -n CEL`: PMTU zgłoszone przez jądro (pierwszy wiersz `1?: [LOCALHOST] pmtu N`).
4. Porównanie z MTU interfejsu (`ip -br link`, `ip link show IFACE`).

Rozwiązania (decyzja właściciela, nie zmiany asystenta): mniejsze MTU interfejsu, obcinanie MSS w
zaporze, przepuszczenie ICMP typu 3 kod 4 (IPv4) i ICMPv6 „Packet Too Big”.

## 5. Tunel WireGuard

WireGuard dodaje własne nagłówki do każdego pakietu, dlatego `danaco-vrack` ma MTU 1420 przy MTU
1500 łącza publicznego, przez które płynie zaszyfrowany ruch (UDP 51820). Pakiet wewnętrzny większy niż
1420 jest odrzucany lokalnie. Aplikacje TCP dopasowują się same przez MSS (około 1380); problem dotyczy
głównie UDP i aplikacji ustawiających DF.

## 6. IPv6

| Zadanie | Polecenie |
|---|---|
| ping IPv6 | `ping -6 -n -c 3 2606:4700:4700::1111` |
| pętla zwrotna IPv6 | `ping -6 -c 2 ::1` |
| adres link-local (wymaga interfejsu) | `ping -6 -c 2 fe80::1%enp6s0` |
| MTU ścieżki IPv6 | `ping -6 -M do -s 1452 CEL` (1452 + 48 = 1500) |
| ścieżka IPv6 | `tracepath -6 -n CEL` |

Na danaco-nexus `ping -6` do `2606:4700:4700::1111` daje około 6,6 ms i 0% strat; `tracepath -6` pokazuje
pierwsze przeskoki w sieci dostawcy. Adres link-local (`fe80::`) jest ważny tylko w jednym segmencie,
dlatego wymaga wskazania interfejsu po znaku `%`.

Sieć prywatna 10.10.0.0/24 i tunel `danaco-vrack` mają tylko adresy IPv4; IPv6 na `enp7s0` to wyłącznie
link-local, a `danaco-vrack` nie ma IPv6 wcale.

## 7. Pułapki

- Mylenie `-s` z rozmiarem pakietu: `-s 1500` daje pakiet 1528 i nie przejdzie przez łącze 1500.
- Pomiar bez `-M do`: jądro pofragmentuje pakiet i test „przejdzie” bez względu na MTU.
- Zapamiętane PMTU: po zmianie łącza jądro może pamiętać stare PMTU dla celu; `-M probe` je pomija.
- Zapora celu filtrująca ICMP: brak odpowiedzi na każdy rozmiar to nie MTU, tylko filtr.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ping` · danaco-id-1210 · plik `references/mtu-i-ipv6.md`

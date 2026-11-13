---
skill: iperf3
danaco-id: danaco-id-1219
program: iperf3
plik: references/opcje-i-tryby.md
temat: "Opcje iperf3 3.22: tryby serwera i klienta, kierunki, strumienie równoległe, UDP, okno, MSS, algorytm przeciążenia, wiązanie, czas, formaty wyniku"
---

# Opcje i tryby iperf3

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz opcje testu: który kierunek mierzyć, ile strumieni, jak ustawić UDP,
okno TCP, MSS albo algorytm przeciążenia, jak związać test z adresem i interfejsem, jak ograniczyć czas
i jak zapisać wynik. Wszystkie opcje pochodzą z `iperf3 --help` wersji 3.22 na danaco-nexus; zachowania
oznaczone jako sprawdzone przetestowano 09.10.2026 na 127.0.0.1 i w `unshare -rn`.

## 1. Role i połączenia

- Klient ustala wszystkie parametry testu i przesyła je serwerowi połączeniem sterującym (TCP).
- Dane płyną osobnymi połączeniami (TCP) albo przepływami (UDP) na ten sam port serwera.
- Przechwyt krótkiego testu TCP pokazał dwa pakiety SYN: połączenie sterujące i połączenie danych.
- Serwer obsługuje jeden test naraz; drugi klient dostaje `the server is busy running a test. try again later`.

## 2. Opcje serwera

| Opcja | Działanie | Uwagi |
|---|---|---|
| `-s` | tryb serwera | bez `-1` działa do zatrzymania |
| `-1`, `--one-off` | jeden klient, potem koniec | zawsze w diagnozie |
| `-D`, `--daemon` | odłączenie od terminala | z `-I PLIK` zapisuje PID |
| `--idle-timeout N` | restart lub koniec po N sekundach bez klienta | z `-1` kończy pracę (sprawdzone: kod 0) |
| `--server-max-duration N` | najdłuższy dozwolony test | chroni przed `-t 3600` klienta |
| `--server-bitrate-limit N` | limit łącznej przepływności serwera | test nie zajmie całego łącza |
| `-B ADRES` | wiązanie do adresu | prywatny adres zamiast wszystkich |
| `--rsa-private-key-path`, `--authorized-users-path` | uwierzytelnianie klientów | klucze przygotowuje właściciel |

## 3. Opcje klienta: kierunek i strumienie

| Opcja | Kierunek danych | Kiedy |
|---|---|---|
| (brak) | klient → serwer | wysyłka z hosta klienta |
| `-R`, `--reverse` | serwer → klient | pobieranie na host klienta, bez zamiany ról |
| `--bidir` | oba naraz | obciążenie dupleksowe; wynik ma `[TX-C]` i `[RX-C]` |
| `-P N` | N strumieni | ograniczenie okna lub jednego rdzenia |
| `--cport PORT` | stały port klienta | reguły zapory po stronie klienta |

`-R` pozwala zmierzyć oba kierunki bez uruchamiania serwera po drugiej stronie drugi raz. Sprawdzone
przy paśmie ograniczonym do 200 Mbit/s: `-R` odbiorca 199 Mbit/s, `-P 4` suma odbiorcy 197 Mbit/s,
`--bidir` 89 Mbit/s i 105 Mbit/s (oba kierunki dzieliły tę samą kolejkę pętli zwrotnej).

## 4. Czas i ilość danych

| Opcja | Działanie |
|---|---|
| `-t SEK` | czas testu (domyślnie 10) |
| `-n ILOŚĆ[KMG]` | koniec po przesłaniu ilości danych |
| `-k BLOKI[KMG]` | koniec po liczbie bloków |
| `-O SEK` | pominięcie pierwszych sekund (rozbieg TCP) |
| `-i SEK` | odstęp raportów okresowych; `0` wyłącza |
| `--connect-timeout MS` | limit nawiązania połączenia sterującego |
| `--rcv-timeout MS` | limit bezczynności odbioru (domyślnie 120000) |
| `--snd-timeout MS` | limit niepotwierdzonych danych TCP |

Bez `--connect-timeout` klient czeka na połączenie z serwerem za zaporą, która odrzuca po cichu, tyle,
ile pozwala system. Sprawdzone: `--connect-timeout 2000` do portu 5201 danaco-kvm-gra2 (brak reguły w zaporze nftables)
kończy się po 2 s komunikatem `Connection timed out` i kodem 1.

## 5. UDP

| Opcja | Działanie |
|---|---|
| `-u` | test UDP |
| `-b N[KMG]` | przepływność docelowa (dla UDP domyślnie 1 Mbit/s; `0` bez limitu) |
| `-b N/M` | tryb paczek: M datagramów naraz |
| `-l N` | rozmiar datagramu (domyślnie dobierany, zwykle 1460) |
| `--dont-fragment` | flaga DF dla IPv4 (test MTU pod obciążeniem) |
| `--udp-counters-64bit` | liczniki 64-bitowe przy bardzo długich testach |
| `--gsro` | GSO/GRO dla UDP (wysokie przepływności) |

Sprawdzone: `-u -b 50M` przy paśmie 200 Mbit/s dało `50.0 Mbits/sec`, `0/382 (0%)` utraconych i jitter
0,007 ms. UDP nie zwalnia przy stratach jak TCP, więc zbyt wysokie `-b` zalewa łącze.

## 6. Strojenie TCP

| Opcja | Działanie | Kiedy |
|---|---|---|
| `-w N[KMG]` | rozmiar bufora gniazda (pośrednio okno) | długie, szybkie łącza, gdy `-P` pomaga |
| `-M N` | MSS (MTU − 40) | test zachowania przy mniejszym MTU, np. 1380 dla tunelu |
| `-C ALGORYTM` | algorytm przeciążenia (`cubic`, `bbr`, jeśli jądro ma) | porównanie algorytmów |
| `-N` | wyłączenie algorytmu Nagle'a | małe komunikaty |
| `-Z` | wysyłka bez kopiowania (`sendfile`) | odciążenie procesora nadawcy |
| `--skip-rx-copy` | odbiór bez kopiowania danych | odciążenie procesora odbiorcy |
| `-A N[,M]` | przypięcie do rdzenia | powtarzalne pomiary |
| `--fq-rate N` | ograniczenie tempa gniazda (fair queueing) | test bez zalewania łącza |

## 7. Adres, interfejs, rodzina

| Opcja | Działanie |
|---|---|
| `-B ADRES` | adres lokalny (serwer: nasłuch; klient: źródło) |
| `-B ADRES%IFACE`, `-c ADRES%IFACE` | adres i interfejs jednocześnie |
| `--bind-dev IFACE` | wiązanie do interfejsu (`SO_BINDTODEVICE`) |
| `-4`, `-6` | wymuszenie IPv4 lub IPv6 |
| `-S N`, `--dscp N` | pole TOS/DSCP |
| `-L N` | etykieta przepływu IPv6 |
| `-m`, `--mptcp` | MPTCP zamiast TCP |

## 8. Formaty wyniku

| Opcja | Wynik |
|---|---|
| `-f m`, `-f g` | jednostki raportu (Mbit, Gbit) |
| `-J` | JSON po zakończeniu; przy błędzie klucz `error` i kod wyjścia 1 |
| `--json-stream` | JSON wierszami na bieżąco (`event`: `start`, przedziały, `end`) |
| `--json-stream-full-output` | strumień oraz pełny JSON |
| `--logfile PLIK` | wynik do pliku |
| `--timestamps[=FORMAT]` | znacznik czasu przy każdym wierszu (format `strftime`) |
| `--forceflush` | natychmiastowe wypisywanie |
| `-T TEKST` | prefiks każdego wiersza (rozróżnianie testów w jednym dzienniku) |
| `--extra-data TEKST` | dowolny tekst w JSON klienta i serwera (np. nazwa drogi) |
| `--get-server-output` | wynik serwera dołączony do wyniku klienta |
| `-V` | więcej szczegółów (parametry gniazd, MSS) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iperf3` · danaco-id-1219 · plik `references/opcje-i-tryby.md`

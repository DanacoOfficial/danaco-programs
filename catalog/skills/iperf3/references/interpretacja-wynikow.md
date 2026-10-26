---
skill: iperf3
danaco-id: danaco-id-1219
program: iperf3
plik: references/interpretacja-wynikow.md
temat: "Interpretacja wyniku iperf3: sender i receiver, retransmisje, okno, jitter i utrata UDP, obciążenie CPU, pola JSON, wzorce wąskich gardeł"
---

# Interpretacja wyników iperf3

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz wynik `iperf3` (tekst albo JSON) i trzeba orzec, co ogranicza
przepustowość: łącze, straty, okno TCP, procesor czy konfiguracja testu. Liczby w przykładach pochodzą z
testów na danaco-nexus z 09.10.2026 (127.0.0.1 oraz `unshare -rn` z `tc netem rate`).

## 1. `sender` a `receiver`

- `sender` liczy dane oddane do gniazda przez nadawcę, także te, które pod koniec testu leżą jeszcze w
  buforach i kolejkach.
- `receiver` liczy dane, które dotarły do aplikacji odbiorcy. To jest wynik pomiaru.
- Różnica rośnie przy wąskim gardle z dużą kolejką: przy limicie 100 Mbit/s nadawca pokazywał 107–114
  Mbit/s, a odbiorca 98–100 Mbit/s; przy `-P 4` nadawca 155 Mbit/s, odbiorca 98 Mbit/s.
- Czas odbiorcy bywa dłuższy niż `-t` (np. `0.00-2.27 sec`), bo odbiorca czeka na ostatnie dane.

## 2. Retransmisje (`Retr`)

| Obraz | Znaczenie |
|---|---|
| 0 przy wyniku bliskim łącza | łącze bez strat |
| kilka przy wyniku bliskim limitu | normalne sondowanie pasma przez TCP |
| dziesiątki lub setki i niski wynik | straty na drodze albo przepełnione kolejki |
| retransmisje tylko w jednym kierunku (`-R` vs zwykły) | problem jednego kierunku |

Przy limicie netem 100 Mbit/s i `-P 2` lub `-P 4` pojawiło się 3–8 retransmisji: kilka strumieni
konkuruje o jedną kolejkę. W JSON retransmisje są w `end.sum_sent.retransmits`, a dla kierunku
zwrotnego `--bidir` w `end.sum_sent_bidir_reverse.retransmits`.

## 3. UDP: jitter i utrata

- `Jitter` to zmienność odstępów między datagramami po stronie odbiorcy; dla łącza prywatnego
  pojedyncze milisekundy lub mniej.
- `Lost/Total Datagrams` daje utratę; `0/382 (0%)` przy 50 Mbit/s w paśmie 200 Mbit/s.
- Utrata rosnąca z `-b` wyznacza granicę przepustowości drogi dla UDP.
- Utrata przy niskim `-b` oznacza problem łącza albo bufory odbiorcy za małe dla paczek (`-b N/M`).
- Wiersz `sender` w UDP pokazuje zawsze jitter 0 i utratę 0: liczy je tylko odbiorca.

## 4. Procesor

`end.cpu_utilization_percent` ma `host_total` (strona, która uruchomiła klienta) i `remote_total`
(serwer). Na 127.0.0.1 bez ograniczeń: wynik 111–149 Gbit/s, klient 100% (`host_system` 98%), serwer
55–66%. Wynik jest wtedy miarą procesora i pamięci, nie sieci.

Zasada: jeśli którakolwiek strona ma ponad 90%, nie wnioskuj o łączu. Spróbuj `-P 4`, `-Z`
(sendfile), `--skip-rx-copy` albo przypięcia `-A`.

## 5. Pola JSON

| Ścieżka | Zawartość |
|---|---|
| `start.version` | wersja programu (`iperf 3.22`) |
| `start.connected[]` | adresy i porty połączeń |
| `start.test_start` | parametry: `protocol`, `num_streams`, `duration`, `reverse`, `bidir`, `omit`, `blksize` |
| `start.tcp_mss_default` | domyślny MSS (zależy od MTU drogi) |
| `start.sock_bufsize`, `sndbuf_actual`, `rcvbuf_actual` | bufory gniazd |
| `intervals[]` | wyniki co `-i` sekund: `sum.bits_per_second`, `streams[]` |
| `end.sum_sent`, `end.sum_received` | podsumowanie TCP nadawcy i odbiorcy |
| `end.sum` | podsumowanie UDP: `jitter_ms`, `lost_packets`, `packets`, `lost_percent` |
| `end.sum_sent_bidir_reverse`, `end.sum_received_bidir_reverse` | kierunek zwrotny `--bidir` |
| `end.cpu_utilization_percent` | obciążenie procesora obu stron |
| `end.sender_tcp_congestion`, `receiver_tcp_congestion` | algorytm przeciążenia |
| `error` | opis błędu, gdy test się nie udał (wtedy kod wyjścia 1) |

Skrypt `scripts/ocena-iperf3.py` czyta te pola i wypisuje streszczenie: protokół, strumienie, kierunek,
nadawcę, odbiorcę, retransmisje, UDP, CPU oraz uwagi (CPU ponad 90%, odbiorca poniżej 80% wartości
`--oczekiwane`, utrata UDP od 1%). Kody: 0 zgodna, 1 do sprawdzenia, 2 błąd testu lub odczytu.

## 6. Wzorce wąskich gardeł

| Obraz | Wąskie gardło | Sprawdzenie |
|---|---|---|
| wynik bliski prędkości karty (około 940 Mbit/s na 1 Gbit/s) | łącze fizyczne | nic do poprawy w sieci |
| `-P 4` dużo wyżej niż `-P 1` | okno TCP, opóźnienie, jeden rdzeń | `-w`, CPU w JSON |
| zwykły kierunek dobry, `-R` słaby | kierunek do klienta | pomiar z drugiej strony, liczniki `ip -s link` |
| dużo retransmisji, `ping` bez strat | straty pod obciążeniem, kolejki | test UDP z rosnącym `-b` |
| tunel dużo wolniejszy niż vRack | szyfrowanie, MTU 1420, ruch publiczny | CPU, `-M 1380`, porównanie godzin |
| wynik zmienny między powtórzeniami | ruch innych usług | kilka powtórzeń, inne pory |
| wynik w JSON ma `error` | test się nie odbył | komunikat w `error`, gotowość serwera |

## 7. Jak raportować

Podawaj odbiorcę (`receiver`) w Mbit/s z jednym miejscem po przecinku, retransmisje, liczbę strumieni,
kierunek, czas testu i pominięty rozbieg, CPU obu stron oraz datę i godzinę. Wynik pojedynczego testu
traktuj jako wskazówkę; wniosek opieraj na co najmniej dwóch powtórzeniach w obu kierunkach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iperf3` · danaco-id-1219 · plik `references/interpretacja-wynikow.md`

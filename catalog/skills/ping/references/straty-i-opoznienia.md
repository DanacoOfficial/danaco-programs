---
skill: ping
danaco-id: danaco-id-1210
program: ping
plik: references/straty-i-opoznienia.md
temat: "Interpretacja strat i opóźnień z ping: wielkość próby, progi, wzorce awarii, zmienność, skoki, odtwarzanie warunków kolejką netem"
---

# Straty i opóźnienia: jak czytać wynik ping

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz wynik `ping` i trzeba orzec, czy łącze jest zdrowe: ile pakietów może
zginąć, kiedy opóźnienie jest za duże, co znaczy wysokie `mdev`, jak odróżnić awarię sieci od
przeciążonego hosta i jak odtworzyć opóźnienia i straty do ćwiczeń bez dotykania sieci serwera.

## 1. Wielkość próby

Strata to zdarzenie losowe; mała próba nie wykryje małej straty.

| Próba | Czas przy `-i 0.2` | Co wykryje |
|---|---|---|
| `-c 3` | 0,4 s | osiągalność |
| `-c 20` | 4 s | stratę rzędu 10% i więcej |
| `-c 100` | 20 s | stratę rzędu 1–2% |
| `-c 600 -i 1` | 10 min | problemy okresowe (z `-D` i `-O`) |

Pomiar odtworzony w `unshare -rn` z `tc netem loss 30%` dał w kolejnych próbach 25%, 45% i 47,5% straty
przy 20–40 pakietach: przy małej próbie rozrzut wyniku jest duży. Wniosek o stracie formułuj dopiero
po powtórzeniu pomiaru.

## 2. Wskaźniki i progi

| Wskaźnik | Skąd | Norma w sieciach Danaco |
|---|---|---|
| strata | `N% packet loss` | 0% w sieci prywatnej i tunelu; w Internecie pojedyncze pakiety na setki |
| `min` | najlepszy przypadek; zbliżony do opóźnienia fizycznego drogi | 1,8 ms do danaco-kvm-gra2 (oba łącza prywatne) |
| `avg` | średnia | do kilku ms między serwerami |
| `max` | najgorszy przypadek | do 2–3 razy `avg` |
| `mdev` | zmienność | mała część średniej (0,05–0,6 ms w pomiarach z 09.10.2026) |

Różnica `avg − min` mówi, ile czasu pakiety spędzają w kolejkach. Duże `avg` przy małym `min` to
przeciążenie po drodze lub na celu, a nie odległość.

Skrypt `scripts/ocena-ping.py` przyjmuje progi `--prog-straty` (domyślnie 1%) i `--prog-rtt` (domyślnie
50 ms), a dodatkowo zgłasza `mdev` ponad połowę średniej (gdy `mdev` > 1 ms) oraz `max` ponad czterokrotną
średnią (gdy `max` > 10 ms). Kod wyjścia: 0 ocena dobra, 1 problem, 2 brak podsumowania (np. błąd DNS).

## 3. Wzorce i ich znaczenie

| Wzorzec | Prawdopodobna przyczyna | Następny krok |
|---|---|---|
| 100% straty od początku | host wyłączony, zła trasa, zapora filtruje ICMP | `ip route get`, `ip neigh`, `nc -zv` na port usługi |
| 100% straty, a `mtr` pokazuje odpowiedzi do przedostatniego przeskoku | cel lub jego zapora | konsola dostawcy, dziennik zapory |
| stała strata kilku procent | uszkodzone łącze, błędy na karcie | `ip -s link` (rosnące `errors`), `mtr` |
| strata seriami (kilka kolejnych `icmp_seq`) | chwilowe przerwy: restart urządzenia, przełączenie trasy, przeciążenie | pomiar z `-D -O`, zestawienie z dziennikami |
| strata tylko przy dużych pakietach | MTU | `references/mtu-i-ipv6.md` |
| rosnące RTT w czasie, potem spadek | kolejki przy transferze (bufferbloat) | pomiar w czasie `iperf3` i bez niego |
| regularne skoki co N sekund | zadanie okresowe na celu lub po drodze | `-D`, porównanie z harmonogramem zadań |
| `DUP!` | pętla, błąd przełącznika, adres rozgłoszeniowy | `tcpdump icmp` |
| `Destination Host Unreachable` od własnego adresu | brak odpowiedzi ARP w lokalnym segmencie | `ip neigh` (stan `FAILED`) |
| `Time to live exceeded` | pętla trasowania albo zbyt małe `-t` | `tracepath`, `ip route` |

## 4. Host a sieć

- Opóźnienie odpowiedzi ICMP zależy też od obciążenia celu: przeciążony procesor odpowiada wolniej,
  a routery w Internecie odpowiadają na ICMP z niskim priorytetem.
- Strata na pośrednim przeskoku w `mtr`, której nie ma na kolejnych przeskokach, to ograniczanie
  odpowiedzi ICMP przez router, a nie strata ruchu.
- Pomiar z drugiej strony (`ssh danaco-kvm-gra2 'ping ...'`) odróżnia problem jednego kierunku od
  problemu łącza.
- Pomiar dwiema drogami do tego samego serwera (`10.10.0.1` przez `enp7s0` i `10.77.0.1` przez tunel)
  odróżnia problem serwera (obie drogi złe) od problemu jednej sieci (jedna droga zła).

## 5. Odtwarzanie warunków kolejką netem

W izolowanej przestrzeni nazw (`unshare -rn`) konto bez roota może dodać kolejkę `tc netem` na pętli
zwrotnej. Opóźnienie dotyczy każdego kierunku osobno, więc `delay 25ms` daje RTT około 50 ms.

| Kolejka | Wynik `ping` zmierzony 09.10.2026 |
|---|---|
| `netem delay 25ms` | `rtt min/avg/max/mdev = 50.012/50.017/50.027/0.006 ms` |
| `netem delay 20ms loss 30%` | strata 45%, RTT około 40 ms |
| `netem delay 30ms 20ms loss 10%` | strata 23%, `rtt 29.3/61.5/85.5`, `mdev 17.0` (zmienność i strata) |
| `netem loss 100%` | `100% packet loss`, kod wyjścia 1 |
| `netem rate 100mbit` | `iperf3` mierzy 100 Mbit/s |

Strata na pętli zwrotnej dotyczy obu kierunków, więc zmierzona strata jest wyższa niż ustawiona
(30% na każdym przejściu daje około 50% utraconych par zapytanie-odpowiedź). Wzór:
`1 − (1 − p)²`.

Przykład ćwiczenia:

```bash
unshare -rn sh -c 'ip link set lo up; tc qdisc add dev lo root netem delay 30ms 20ms loss 10%
ping -n -c 30 -i 0.05 127.0.0.1' | python3 $SKILL_DIR/scripts/ocena-ping.py
```

Wynik takiego ćwiczenia uczy odczytu, ale nie mówi nic o łączach serwera.

## 6. Zapis pomiaru do raportu

Do raportu kopiuj dwa ostatnie wiersze wyniku (`packets transmitted ...` i `rtt min/avg/max/mdev ...`)
oraz polecenie z opcjami. Pojedyncze wiersze `64 bytes from` cytuj tylko wtedy, gdy ilustrują wzorzec
(seria strat, skok RTT). Podawaj czas pomiaru, bo straty i opóźnienia zmieniają się w ciągu doby.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ping` · danaco-id-1210 · plik `references/straty-i-opoznienia.md`

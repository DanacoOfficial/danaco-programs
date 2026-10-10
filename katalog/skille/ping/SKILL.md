---
name: ping
description: "ping z iputils 20250605: sprawdzenie osiągalności hosta przez ICMP echo, pomiar strat i opóźnień (rtt min/avg/max/mdev), IPv4 i IPv6, test MTU ścieżki z -M do -s, oraz tracepath z tego samego pakietu: ścieżka i PMTU bez roota. Działa bez sudo (cap_net_raw) na danaco-nexus i danaco-server. Sięgaj po ten skill obowiązkowo przy zleceniach: czy serwer odpowiada, czy sieć prywatna 10.10.0.0/24 albo tunel danaco-vrack działa, gubi pakiety, rosną opóźnienia, jaka jest strata do bramy, jakie MTU przejdzie przez tunel, którędy idą pakiety do hosta, porównanie z mtr. Zawsze z limitem -c i -W, wynik oceniaj po podsumowaniu, nie po pojedynczym pakiecie."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program ping (iputils): BSD-3-Clause; tracepath (iputils): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie ping i tracepath, bez roota; danaco-server: /usr/bin/ping i /usr/bin/tracepath z iputils 20250605 przez ssh danaco-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1210
  program: ping
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "iputils 20250605"
---

# ping — osiągalność, straty, opóźnienia i MTU (z tracepath)

`ping` wysyła pakiety ICMP echo request i mierzy czas do odpowiedzi echo reply. Odpowiada na trzy
pytania diagnostyczne: czy host w ogóle odpowiada, ile pakietów ginie po drodze i ile trwa podróż tam
i z powrotem (RTT) oraz jak bardzo się waha. Z opcją `-M do` i rozmiarem `-s` sprawdza też, jaki
największy pakiet przechodzi bez fragmentacji, czyli MTU ścieżki.

`tracepath` z tego samego pakietu iputils pokazuje kolejne przeskoki do celu i wykrywa MTU ścieżki
(PMTU), bez roota i bez dodatkowych uprawnień. W tej paczce jest opisany jako alias: sekcja 12 i plik
`references/tracepath.md`.

Najważniejsze: `ping` działa na kontach `admin` i `agent` bez `sudo` (plik `/usr/bin/ping` ma
`cap_net_raw=ep`). Zawsze podawaj limit `-c N` i czas oczekiwania `-W`, bo bez `-c` program działa do
przerwania i zawiesza skrypt. Wynik oceniasz po wierszu podsumowania (`packets transmitted`,
`packet loss`, `rtt min/avg/max/mdev`), a nie po pojedynczym pakiecie. Kod wyjścia 0 nie oznacza braku
strat: przy częściowej stracie `ping` kończy się kodem 0.

## 1. Do czego służy `ping`

- Czy host odpowiada (serwer, brama, drugi koniec tunelu).
- Strata pakietów w procentach na zadanej próbie.
- Opóźnienie: minimalne, średnie, maksymalne i rozrzut (`mdev`).
- Porównanie dróg: sieć prywatna `enp7s0` (10.10.0.0/24) i tunel `danaco-vrack` (10.77.0.0/24).
- Test MTU: `ping -M do -s ROZMIAR` (zakaz fragmentacji) i wyszukiwanie największego pakietu.
- IPv6: `ping -6` albo adres IPv6.
- Oznaczanie czasu każdego pakietu (`-D`) do zestawienia z dziennikami.

## 2. Kiedy inny program zamiast `ping`

| Pytanie | Pierwszy wybór | Uwagi |
|---|---|---|
| na którym przeskoku giną pakiety | `mtr -r -c 50 -n HOST` | `mtr` łączy `ping` i trasę; jest w katalogu (skill `narzedzia-archiwa-siec`) |
| którędy idą pakiety, jakie MTU ścieżki | `tracepath -n HOST` | bez roota, UDP; sekcja 12 |
| czy port TCP odpowiada | `nc -zv HOST PORT`, `curl -v` | ICMP nie mówi nic o usłudze |
| przepustowość | `iperf3` | `ping` mierzy opóźnienie, nie pasmo |
| czy pakiety dochodzą do interfejsu | `sudo tcpdump -i IFACE icmp` | gdy `ping` milczy, a host na pewno działa |
| którędy jądro wyśle pakiet | `ip route get HOST` | przed `ping`, gdy wynik jest zaskakujący |
| rozwiązywanie nazw | `getent hosts NAZWA`, `dig` | kod 2 z `ping` to zwykle błąd DNS |

Host, który nie odpowiada na `ping`, nie musi być wyłączony: zapora może odrzucać ICMP. Serwery Danaco
odpowiadają na ICMP echo (zasady `ufw` przepuszczają echo), ale wiele hostów w Internecie nie.

## 3. Instalacja, wersja, uprawnienia

| Rzecz | Wartość |
|---|---|
| Polecenie | `ping`, dowiązanie `/danaco-nexus/danaco-programs/bin/ping` do `/usr/bin/ping` |
| Wersja | `ping from iputils 20250605` (`ping -V`) |
| Uprawnienia | `/usr/bin/ping cap_net_raw=ep` (działa bez `sudo`) |
| Alias | `tracepath` (`/usr/bin/tracepath`, `tracepath from iputils 20250605`) |
| Pakiety | `iputils-ping`, `iputils-tracepath` |
| Dział | devops |
| danaco-server | `/usr/bin/ping` i `/usr/bin/tracepath`, ta sama wersja, `cap_net_raw=ep` |

Ograniczenia konta bez roota (sprawdzone): najmniejszy odstęp `-i 0.002` (2 ms); `-i 0.001` i `-f`
(flood) kończą się komunikatem `cannot flood, minimal interval for user must be >= 2 ms`. Rozmiar
`-s` ma zakres 0–65507.

## 4. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-c N` | wyślij N pakietów i zakończ (zawsze) |
| `-W SEK` | czas oczekiwania na każdą odpowiedź |
| `-w SEK` | twardy limit czasu całego polecenia |
| `-i SEK` | odstęp między pakietami (domyślnie 1 s, bez roota najmniej 0.002) |
| `-q` | tylko podsumowanie |
| `-n` | bez odwrotnego DNS adresów odpowiedzi |
| `-4` / `-6` | wymuszenie IPv4 / IPv6 |
| `-s N` | rozmiar danych ICMP (pakiet IPv4 = N + 28 bajtów, IPv6 = N + 48) |
| `-M do` | zakaz fragmentacji (test MTU); `want`, `dont`, `probe` to inne tryby |
| `-I IFACE` | wysyłka przez interfejs albo z adresu (`-I enp7s0`, `-I 10.10.0.2`) |
| `-t TTL` | czas życia pakietu (`-t 1` dochodzi tylko do pierwszego routera) |
| `-D` | znacznik czasu Unix przed każdym wierszem |
| `-O` | zgłaszaj brak odpowiedzi na bieżąco (`no answer yet`) |
| `-A` | tryb adaptacyjny: następny pakiet zaraz po odpowiedzi |
| `-V` | wersja |

## 5. Przepisy

Przepisy uruchamiane działają bez `sudo`. Opóźnienia, straty i małe MTU odtwarzają w izolowanej
przestrzeni nazw `unshare -rn` z kolejką `tc netem` na pętli zwrotnej, więc nie zależą od stanu sieci i
nie dotykają sieci serwera. Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja

```bash przepis
ping -V
tracepath -V
# oczekiwane: ping from iputils 20250605
# oczekiwane: tracepath from iputils 20250605
```

### Przepis 2: osiągalność z limitem i podsumowanie

```bash przepis
ping -n -c 3 -i 0.2 -W 1 127.0.0.1 | tail -2
# oczekiwane: 3 packets transmitted, 3 received, 0% packet loss
```

### Przepis 3: IPv6

```bash przepis
ping -6 -n -c 2 -i 0.2 -W 1 ::1 | tail -2
# oczekiwane: 2 packets transmitted, 2 received, 0% packet loss
```

### Przepis 4: opóźnienie odtworzone kolejką netem

Opóźnienie 25 ms w każdą stronę daje RTT co najmniej 50 ms.

```bash przepis
unshare -rn sh -c '
ip link set lo up
tc qdisc add dev lo root netem delay 25ms
ping -n -c 3 -i 0.2 -q 127.0.0.1' | python3 $SKILL_DIR/scripts/ocena-ping.py --prog-rtt 100
# oczekiwane: strata: 0%
# oczekiwane: ocena: dobra
```

### Przepis 5: pełna strata i kod wyjścia 1

```bash przepis
unshare -rn sh -c '
ip link set lo up
tc qdisc add dev lo root netem loss 100%
ping -n -c 3 -i 0.2 -W 1 -q 127.0.0.1; echo "kod-$?"'
# oczekiwane: 3 packets transmitted, 0 received, 100% packet loss
# oczekiwane: kod-1
```

### Przepis 6: częściowa strata a kod wyjścia 0

Przy 30% strat `ping` kończy się kodem 0, dlatego stratę ocenia się z podsumowania.

```bash przepis
unshare -rn sh -c '
ip link set lo up
tc qdisc add dev lo root netem loss 30%
ping -n -c 40 -i 0.02 -q 127.0.0.1 > wynik.txt; echo "kod-$?"
python3 '"$SKILL_DIR"'/scripts/ocena-ping.py < wynik.txt || echo "ocena-kod-$?"'
# oczekiwane: kod-0
# oczekiwane: ocena: problem
# oczekiwane: ocena-kod-1
```

### Przepis 7: test MTU z zakazem fragmentacji

Pętla zwrotna z MTU 1420 (jak tunel `danaco-vrack`): ładunek 1392 przechodzi, 1393 nie.

```bash przepis
unshare -rn sh -c '
ip link set lo up mtu 1420
ping -n -c 1 -W 1 -M do -s 1392 127.0.0.1 > /dev/null && echo "1392 przechodzi"
ping -n -c 1 -W 1 -M do -s 1393 127.0.0.1 2>/dev/null | grep -o "+1 errors"'
# oczekiwane: 1392 przechodzi
# oczekiwane: +1 errors
```

### Przepis 8: MTU ścieżki wyznaczone skryptem

```bash przepis
unshare -rn sh -c "
ip link set lo up mtu 1420
bash $SKILL_DIR/scripts/mtu-sciezki.sh 127.0.0.1"
# oczekiwane: MTU ścieżki do 127.0.0.1: 1420 (największy ładunek ping -s 1392)
```

### Przepis 9: nazwa nie do rozwiązania daje kod 2

```bash przepis
ping -c 1 -W 1 nieistniejacy-host.invalid > /dev/null 2>&1 || echo "kod-$?"
# oczekiwane: kod-2
```

### Przepis 10: tracepath do celu lokalnego i PMTU

```bash przepis
tracepath -n 127.0.0.1 | tail -1
unshare -rn sh -c 'ip link set lo up mtu 1420; tracepath -n 127.0.0.1 | tail -1'
# oczekiwane: Resume: pmtu 65535 hops 1 back 1
# oczekiwane: Resume: pmtu 1420 hops 1 back 1
```

### Przepis 11: znacznik czasu przy pakietach

```bash przepis
ping -n -D -c 2 -i 0.2 127.0.0.1 | grep -cE '^\[[0-9]+\.[0-9]+\] 64 bytes from 127.0.0.1'
# oczekiwane: 2
```

### Przepis 12: sieć prywatna i tunel do danaco-server

```bash przepis-bez-uruchomienia
# powód: zależy od stanu sieci prywatnej i tunelu (wynik zmienny); przy awarii łącza przepis nie przejdzie
ping -n -c 20 -i 0.2 -W 1 -q 10.10.0.1 | python3 $SKILL_DIR/scripts/ocena-ping.py
ping -n -c 20 -i 0.2 -W 1 -q 10.77.0.1 | python3 $SKILL_DIR/scripts/ocena-ping.py
bash $SKILL_DIR/scripts/mtu-sciezki.sh 10.77.0.1
```

## 6. Odczyt wyniku

```text
PING 10.77.0.1 (10.77.0.1) 56(84) bytes of data.
64 bytes from 10.77.0.1: icmp_seq=1 ttl=64 time=1.99 ms
...
--- 10.77.0.1 ping statistics ---
10 packets transmitted, 10 received, 0% packet loss, time 1803ms
rtt min/avg/max/mdev = 1.822/2.032/2.514/0.172 ms
```

| Fragment | Znaczenie |
|---|---|
| `56(84)` | 56 bajtów danych ICMP, 84 bajty całego pakietu IPv4 |
| `icmp_seq=1` | numer pakietu; luka w numeracji to pakiet zgubiony |
| `ttl=64` | TTL odpowiedzi; 64 od Linuksa w tym samym segmencie, mniejszy o liczbę przeskoków |
| `time=1.99 ms` | RTT tego pakietu |
| `+N errors` | błędy lokalne lub komunikaty ICMP o błędzie (np. za duży pakiet) |
| `N% packet loss` | strata w próbie |
| `mdev` | odchylenie RTT, miara zmienności (jitter) |
| `DUP!` | zdublowana odpowiedź: pętla, błąd przełącznika albo adres rozgłoszeniowy |
| `From X icmp_seq=1 Destination Host Unreachable` | router lub host lokalny nie dostarczył pakietu |
| `From X icmp_seq=1 Time to live exceeded` | skończył się TTL (`-t`) albo pętla trasowania |

Komunikaty błędów (`sendmsg: Komunikat za długi`, `Ta nazwa lub usługa jest nieznana`) są tłumaczone
według języka systemu (`pl_PL.UTF-8`); wiersze podsumowania pozostają po angielsku, więc skrypty
analizują podsumowanie, a nie komunikaty.

## 7. Kody wyjścia (sprawdzone)

| Sytuacja | Kod |
|---|---|
| wszystkie odpowiedzi | 0 |
| część pakietów zgubiona (np. 25–45% straty) | 0 |
| żadnej odpowiedzi (`100% packet loss`) | 1 |
| za duży pakiet z `-M do` (`+1 errors`) | 1 |
| nazwa nie do rozwiązania | 2 |
| `-c N` z `-w SEK`, gdy do końca czasu nie przyszło N odpowiedzi | 1 |

## 8. Ocena wyniku

| Wskaźnik | Dobrze | Do sprawdzenia | Problem |
|---|---|---|---|
| strata | 0% | pojedynczy pakiet na 100 | 1% i więcej w powtarzalnych próbach |
| RTT w sieci prywatnej i tunelu Danaco | około 2 ms (vRack 1,8–2,1 ms, `enp7s0` 1,8–4 ms) | do 10 ms | więcej albo skoki |
| RTT do bramy dostawcy | poniżej 1 ms | 1–5 ms | więcej |
| `mdev` | mniej niż 10–20% średniej | do 50% | ponad 50% średniej |
| `max` | do 2–3 razy średnia | pojedyncze skoki | regularne skoki wielokrotne |

Próbka ma znaczenie: 3 pakiety wystarczą do sprawdzenia osiągalności, do oceny strat potrzeba co
najmniej 50–100 pakietów (`-c 100 -i 0.2` trwa 20 s). Skrypt `scripts/ocena-ping.py` stosuje progi:
strata od 1% (`--prog-straty`), średnie RTT od 50 ms (`--prog-rtt`), `mdev` ponad połowę średniej,
`max` ponad czterokrotność średniej. Szczegóły interpretacji i przyczyny strat:
`references/straty-i-opoznienia.md`.

## 9. MTU w skrócie

| Łącze | MTU interfejsu | Największe `-s` z `-M do` (IPv4) |
|---|---|---|
| `enp6s0` (Internet) | 1500 | 1472 |
| `enp7s0` (10.10.0.0/24) | 9000 | 8972 |
| `danaco-vrack` (WireGuard) | 1420 | 1392 |

Wzór: `-s` = MTU − 28 dla IPv4 i MTU − 48 dla IPv6. Za duży pakiet z `-M do` na interfejsie lokalnym daje
od razu `+1 errors` i kod 1; za duży na dalszym odcinku daje komunikat ICMP o wymaganej fragmentacji
z MTU następnego odcinka albo ciszę (czarna dziura MTU). Skrypt `scripts/mtu-sciezki.sh HOST` wyszukuje największy
przechodzący pakiet binarnie (około 15 prób, do kilkunastu sekund). Więcej: `references/mtu-i-ipv6.md`.

## 10. Typowe zlecenia krok po kroku

### 10.1. „danaco-server nie odpowiada”

1. `ping -n -c 3 -W 1 10.77.0.1` i `ping -n -c 3 -W 1 10.10.0.1`: czy działa któraś droga prywatna.
2. `ping -n -c 3 -W 1` adresu publicznego serwera: czy działa droga przez Internet.
3. Żadna droga nie działa: serwer wyłączony albo zapora; sprawdź konsolę dostawcy.
4. Działa tylko droga publiczna: problem sieci prywatnej (`ip -br link show enp7s0`, stan tunelu).
5. Działa `ping`, nie działa usługa: to nie sieć, tylko usługa lub zapora dla portu (`ss`, `ufw`).

### 10.2. „Połączenia są wolne”

1. `ping -n -c 100 -i 0.2 -q CEL | python3 $SKILL_DIR/scripts/ocena-ping.py`.
2. Strata albo duże `mdev`: `mtr -r -c 100 -n CEL`, żeby znaleźć przeskok, od którego rośnie strata.
3. Strata zero i niskie RTT: wąskie gardło nie jest w sieci; zmierz przepustowość `iperf3` albo
   sprawdź serwer docelowy.

### 10.3. „Duże pliki przez tunel się zawieszają, małe działają”

1. `bash $SKILL_DIR/scripts/mtu-sciezki.sh 10.77.0.1` (oczekiwane 1420).
2. `tracepath -n 10.77.0.1`: PMTU zgłaszane przez jądro.
3. Wynik mniejszy niż MTU interfejsu: gdzieś po drodze mniejsze MTU bez komunikatów ICMP.

## 11. Praca na danaco-server

`ping` i `tracepath` na danaco-server to te same wersje z `cap_net_raw`. Pomiar w drugą stronę:

```bash
ssh -o BatchMode=yes danaco-server 'ping -n -c 20 -i 0.2 -q 10.77.0.2' | python3 $SKILL_DIR/scripts/ocena-ping.py
ssh -o BatchMode=yes danaco-server 'tracepath -n -m 20 1.1.1.1'
```

Pomiar z obu stron pozwala odróżnić problem jednego kierunku (np. kolejka wysyłki jednego serwera) od
problemu łącza.

## 12. Alias `tracepath`: ścieżka i PMTU bez roota

`tracepath HOST` wysyła pakiety UDP z rosnącym TTL (od 1) na porty od 44444 w górę i zbiera komunikaty
ICMP `time exceeded` od routerów po drodze. Jednocześnie wysyła pakiety o rozmiarze MTU interfejsu z
zakazem fragmentacji i obniża rozmiar, gdy router zgłosi mniejsze MTU, więc na końcu wypisuje
`Resume: pmtu N`.

| Opcja | Znaczenie |
|---|---|
| `-n` | bez nazw (zawsze w diagnozie) |
| `-m N` | najwyżej N przeskoków (domyślnie 30) |
| `-l N` | początkowy rozmiar pakietu |
| `-p PORT` | port docelowy pierwszej próby |
| `-4` / `-6` | wymuszenie rodziny adresów |
| `-b` | nazwa i adres |

Wynik na serwerach Danaco (09.10.2026):

| Cel | Wynik |
|---|---|
| `127.0.0.1` | `1:  127.0.0.1 ... reached`, `Resume: pmtu 65535 hops 1 back 1` |
| `10.77.0.1` (tunel) | `1?: [LOCALHOST] pmtu 1420`, potem `no reply` do limitu |
| `10.10.0.1` | `pmtu 9000`, potem `no reply` do limitu |
| `1.1.1.1` | 10 przeskoków sieci dostawcy, `pmtu 1500` |

`no reply` przy samym celu (danaco-server) oznacza, że zapora celu odrzuca po cichu UDP na wysokich
portach (domyślna polityka `ufw`: `deny` przychodzących), więc cel nie odsyła `port unreachable`.
PMTU z pierwszego wiersza jest nadal wiarygodne. `tracepath` nie wymaga roota, w przeciwieństwie do
`traceroute -I` i `-T` (`traceroute` nie jest zainstalowany na nexusie). Porównanie z `mtr`, odczyt kolumn i `asymm`: `references/tracepath.md`.

## 13. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt wisi | brak `-c` | zawsze `-c N` i `-W` |
| kod 0 mimo strat | częściowa strata daje 0 | oceniaj `packet loss` z podsumowania |
| `cannot flood, minimal interval for user must be >= 2 ms` | `-f` lub `-i` poniżej 0.002 bez roota | `-i 0.002` lub więcej |
| 100% strat, a host działa | zapora filtruje ICMP | `nc -zv HOST PORT`, `tcpdump` |
| `+1 errors` przy `-M do` | pakiet większy niż MTU interfejsu | mniejsze `-s`, skrypt MTU |
| wolny start, pierwsze wiersze opóźnione | odwrotny DNS | `-n` |
| `Ta nazwa lub usługa jest nieznana`, kod 2 | DNS | `getent hosts`, adres IP zamiast nazwy |
| pierwszy pakiet wolniejszy od reszty | ARP, budzenie karty, pamięć tras | oceniaj `avg` i `mdev` z większej próby |
| `tracepath` kończy `no reply` przy celu | zapora celu odrzuca UDP | to normalne na serwerach Danaco |
| opóźnienia w przepisach różne od produkcji | netem w przestrzeni nazw | przepisy uczą odczytu, nie mierzą łącza |

## 14. Weryfikacja wyniku

1. Polecenie miało `-c` i `-W`, próba była wystarczająco duża do postawionego pytania.
2. Wynik oceniono z podsumowania (strata, `avg`, `mdev`, `max`), a nie z kodu wyjścia.
3. Wynik potwierdzono drugą drogą lub narzędziem (`mtr`, druga sieć, pomiar z drugiej strony).
4. Dla MTU sprawdzono zarówno wielkość przechodzącą, jak i najmniejszą nieprzechodzącą.
5. W raporcie są polecenie, cel, czas pomiaru i cytowane wiersze podsumowania.

## 15. Pomiar długotrwały i problemy okresowe

Problem, który pojawia się co kilka minut, wymaga pomiaru ciągłego z czasem każdego pakietu:

```bash
timeout 3600 ping -n -D -O -i 1 10.77.0.1 > "$TMPDIR/ping-vrack.txt"
grep -c 'no answer yet' "$TMPDIR/ping-vrack.txt"
awk -F'time=' '/time=/{split($2,a," "); if (a[1] > 20) print}' "$TMPDIR/ping-vrack.txt"
```

- `-D` dodaje znacznik Unix (`[1791570357.991025]`), który zestawisz z `journalctl --since`.
- `-O` wypisuje `no answer yet for icmp_seq=N` od razu, więc luki są widoczne w pliku.
- `timeout` ogranicza pomiar; plik leży w `$TMPDIR` (czyszczony po 2 dniach).
- Wynik dzielisz na okna (np. minutowe) i szukasz okien ze stratą lub skokami RTT.

## 16. Porównanie narzędzi ścieżki

| Narzędzie | Protokół | Root | Co daje | Kiedy |
|---|---|---|---|---|
| `ping` | ICMP echo | nie (`cap_net_raw`) | strata i RTT do celu | pierwsze sprawdzenie |
| `tracepath` | UDP, rosnący TTL | nie | przeskoki, PMTU | ścieżka i MTU bez uprawnień |
| `mtr -r -c N` | ICMP, opcjonalnie TCP/UDP | nie (`cap_net_raw`) | strata i RTT dla każdego przeskoku | gdzie po drodze giną pakiety |
| `sudo tcpdump icmp` | przechwyt | tak | które pakiety doszły | gdy wyniki są sprzeczne |

## 17. Raport z diagnozy

Raport zawiera: cel i drogę (interfejs z `ip route get`), polecenie z opcjami, czas i wielkość próby,
wiersze podsumowania (strata, `rtt min/avg/max/mdev`), ocenę według progów z sekcji 8, wynik pomiaru z
drugiej strony lub drugiej drogi oraz następny krok (`mtr`, `tracepath`, `iperf3`, zgłoszenie do dostawcy).

## 18. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| ICMP echo request / reply | zapytanie i odpowiedź `ping` |
| RTT | czas podróży pakietu tam i z powrotem |
| `mdev` | odchylenie RTT od średniej, miara zmienności (jitter) |
| strata | odsetek pakietów bez odpowiedzi w próbie |
| TTL | licznik przeskoków; router zmniejsza go o 1 i odrzuca pakiet przy 0 |
| MTU / PMTU | największy pakiet na łączu / na całej ścieżce |
| DF | flaga „nie fragmentuj” (`-M do`) |
| czarna dziura MTU | duże pakiety giną bez komunikatu ICMP o fragmentacji |
| netem | kolejka jądra odtwarzająca opóźnienia i straty (`tc qdisc ... netem`) |

## 19. Pytania i odpowiedzi

**Czy `ping` potrzebuje `sudo`?** Nie; plik ma `cap_net_raw`. `sudo` daje tylko odstępy poniżej 2 ms i flood.

**Dlaczego RTT do 10.10.0.1 bywa wyższe niż do 10.77.0.1?** Obie drogi prowadzą do tego samego serwera; w
pomiarach 09.10.2026 obie miały średnio około 2 ms, a `enp7s0` sporadyczne wartości do 4 ms. Pojedyncze
różnice w milisekundach na łączach prywatnych nie są problemem; oceniaj straty i zmienność.

**Jak długo mierzyć?** Osiągalność: 3 pakiety. Strata: 100 pakietów lub więcej. Problem okresowy:
`ping -D -i 1` przez dłuższy czas do pliku w `$TMPDIR` i zestawienie znaczników czasu z dziennikami.

**Czy `ping` sprawdza zaporę dla usługi?** Nie. ICMP przechodzi inną regułą niż TCP na porcie usługi.

**Którym interfejsem pójdzie `ping`?** Tym, który wskaże `ip route get CEL`. Wymuszenie drogi:
`ping -I enp7s0 10.10.0.1` albo `ping -I 10.77.0.2 10.77.0.1` (adres źródłowy).

**Dlaczego pierwszy pakiet IPv6 bywa zgubiony?** Przed pierwszym pakietem trwa wykrywanie sąsiada (NDP);
przy krótkiej próbie jeden zgubiony pakiet na początku nie świadczy o problemie łącza.

**Czy mogę pingować adres rozgłoszeniowy?** Tylko z `-b`; w diagnozie serwerów nie ma takiej potrzeby,
a odpowiedzi wielu hostów zaciemniają wynik (`DUP!`).

## 20. Licencja programu

- `ping` (iputils): licencja BSD 3-klauzulowa (`/usr/share/doc/iputils-ping/copyright`).
- `tracepath` (iputils): GNU GPL w wersji 2 lub późniejszej (`/usr/share/doc/iputils-tracepath/copyright`).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/straty-i-opoznienia.md](references/straty-i-opoznienia.md) | gdy oceniasz wynik: przyczyny strat, zmienność, skoki, próbka, wzorce awarii, odtwarzanie warunków netem |
| [references/mtu-i-ipv6.md](references/mtu-i-ipv6.md) | gdy badasz MTU ścieżki, fragmentację, czarne dziury MTU albo łączność IPv6 |
| [references/tracepath.md](references/tracepath.md) | gdy używasz aliasu `tracepath`: odczyt kolumn, `no reply`, `asymm`, porównanie z `mtr` i `traceroute` |
| [scripts/ocena-ping.py](scripts/ocena-ping.py) | gdy chcesz ocenić wynik `ping` progami straty i opóźnienia (kod 0 dobra, 1 problem) |
| [scripts/mtu-sciezki.sh](scripts/mtu-sciezki.sh) | gdy trzeba wyznaczyć MTU ścieżki IPv4 do hosta wyszukiwaniem binarnym |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ping` · danaco-id-1210 · plik `SKILL.md`

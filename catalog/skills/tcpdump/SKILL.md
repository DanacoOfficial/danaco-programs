---
name: tcpdump
description: "tcpdump 4.99.6 (libpcap 1.10.6): przechwyt i odczyt pakietów sieciowych z filtrem BPF na serwerach Linux danaco-nexus i danaco-kvm-gra2. Przechwyt z interfejsu wymaga sudo (tcpdump -D, odczyt pliku -r i kompilacja filtra -d działają bez roota). Sięgaj po ten skill obowiązkowo, gdy zlecenie brzmi: co przychodzi na port, czy pakiety docierają do serwera, kto łączy się z usługą, dlaczego połączenie jest zrywane (RST), czy działa DNS, zapisz ruch do pliku pcap, przeanalizuj plik pcap, sprawdź ruch na enp6s0, enp7s0, danaco-vrack albo docker0. Zawsze z limitem -c i timeout, z filtrem host/port/tcp[tcpflags], z -nn i zapisem -w do TMPDIR; ruch jest poufny."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie tcpdump, przechwyt z interfejsu przez sudo; danaco-kvm-gra2: /usr/bin/tcpdump 4.99.6 przez ssh danaco-kvm-gra2 z sudo -n; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1203
  program: tcpdump
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "4.99.6"
---

# tcpdump — przechwyt i analiza pakietów na serwerze

`tcpdump` czyta pakiety z interfejsu sieciowego (albo z pliku pcap), przepuszcza je przez filtr BPF
wykonywany w jądrze i wypisuje jeden wiersz na pakiet albo zapisuje surowe pakiety do pliku. Odpowiada
na pytania, na które `ss`, dzienniki usług i `curl` nie odpowiadają: czy pakiet w ogóle dotarł do
serwera, kto wysłał `RST`, czy odpowiedź DNS wróciła, jaki jest rozmiar segmentów i czy powtarzają się
retransmisje.

Najważniejsze: przechwyt z interfejsu wymaga roota. Na koncie `danaco-official` bez `sudo` polecenie
`tcpdump -i lo` kończy się komunikatem `You don't have permission to perform this capture on that
device`. Bez roota działają: lista interfejsów `tcpdump -D`, odczyt pliku `tcpdump -r`, kompilacja
filtra `tcpdump -d` oraz przechwyt w izolowanej przestrzeni nazw (`unshare -rn`, skrypt paczki).

Ten plik jest rdzeniem paczki: kiedy sięgnąć po `tcpdump`, jak bezpiecznie przechwycić ruch na
serwerach Danaco, najważniejsze filtry i formaty wyjścia, przepisy sprawdzalne i pułapki. Szczegóły są
w plikach tematycznych wymienionych w sekcji „Pliki paczki”.

## 1. Do czego służy `tcpdump`

- Sprawdzenie, czy pakiety do usługi docierają do interfejsu (zapora, routing, NAT Dockera).
- Ustalenie, kto i skąd łączy się z portem (`tcp[tcpflags] == tcp-syn`).
- Diagnoza zrywanych połączeń: kto wysyła `RST`, czy jest `FIN`, czy uzgadnianie się kończy.
- Diagnoza DNS: czy zapytanie wychodzi, czy odpowiedź wraca, z jakim kodem (`NXDomain`, `ServFail`).
- Sprawdzenie MTU i fragmentacji (ICMP `frag needed`, pakiety większe niż MTU tunelu WireGuard).
- Zapis próbki ruchu do pliku pcap dla Wiresharka albo dla dalszej analizy `tcpdump -r`.
- Analiza gotowego pliku pcap bez roota: filtry, liczenie pakietów, wycinanie strumieni.

## 2. Kiedy inny program zamiast `tcpdump`

| Pytanie | Pierwszy wybór | Kiedy `tcpdump` |
|---|---|---|
| jakie gniazda nasłuchują, kto jest połączony | `ss -tlnp`, `ss -tnp` | gdy trzeba zobaczyć pakiety, nie stan gniazd |
| czy port jest otwarty z zewnątrz | `nc -zv`, `curl -v` | gdy połączenie wisi i nie wiadomo, czy SYN dociera |
| strata i opóźnienie do hosta | `ping`, `mtr` | gdy trzeba zobaczyć, który pakiet ginie |
| przepustowość łącza | `iperf3` | gdy przepustowość jest niska i szukasz retransmisji |
| ruch HTTP aplikacji z treścią | dziennik serwera WWW, `curl -v` | ruch nieszyfrowany, gdy dziennika brak |
| reguły zapory | `sudo ufw status`, `sudo nft list ruleset` | gdy reguła wygląda dobrze, a ruchu nie widać |
| adresy i trasy | `ip -br a`, `ip route get` | gdy trasa jest dobra, a pakiet idzie innym interfejsem |
| zdarzenia jądra (connect, retransmisje) bez pakietów | `bpftrace`, `ss -ti` | gdy potrzebne są same pakiety |

Ruch TLS (HTTPS, IMAPS, SSH) jest szyfrowany: `tcpdump` pokaże adresy, porty, flagi i rozmiary, ale nie
treść. Do treści potrzebny jest dziennik aplikacji albo proxy HTTP.

## 3. Uprawnienia: co działa bez roota (sprawdzone 09.10.2026)

| Wywołanie | Konto `danaco-official` bez `sudo` | Uwagi |
|---|---|---|
| `tcpdump --version` | działa | wersja programu i libpcap |
| `tcpdump -D` | działa, kod 0 | lista interfejsów z ich stanem |
| `tcpdump -r plik.pcap ...` | działa | odczyt, filtr, zapis wycinka `-w` |
| `tcpdump -d 'filtr'` | działa (z ostrzeżeniem `assuming Ethernet`) | kontrola składni filtra |
| `tcpdump -i enp6s0 ...` | `You don't have permission to perform this capture` | wymaga `sudo` |
| `sudo tcpdump -i ...` | działa (konto ma `sudo` bez hasła) | plik `-w` dostaje właściciela `tcpdump` |
| `unshare -rn` + `tcpdump -Z root` | działa | tylko ruch wewnątrz izolowanej przestrzeni nazw |

Przepisy uruchamiane w tej paczce nie używają `sudo`. Przechwyt z prawdziwego interfejsu jest opisany
w przepisach bez uruchomienia z powodem „wymaga roota (sudo)”. Szczegóły: `references/przechwyt-na-serwerach.md`.

## 4. Instalacja i ścieżki

| Rzecz | Wartość |
|---|---|
| Polecenie | `tcpdump`, dowiązanie `/danaco-nexus/danaco-programs/bin/tcpdump` do `/usr/bin/tcpdump` |
| Wersja | `tcpdump version 4.99.6`, `libpcap version 1.10.6 (64-bit time_t, with TPACKET_V3)` |
| Pakiet | systemowy `tcpdump` (Ubuntu) |
| Dział | devops |
| danaco-kvm-gra2 | `/usr/bin/tcpdump` 4.99.6, przez `ssh danaco-kvm-gra2` i `sudo -n` |
| Pliki pcap | `$TMPDIR` (`/danaco-nexus/danaco-cache/accounts/<konto>/tmp`) albo katalog projektu |

Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.
Pliki pcap zapisuj w `$TMPDIR` (czyszczony po 2 dniach) albo w katalogu projektu, nigdy w `~`.

## 5. Interfejsy serwerów

| Interfejs | danaco-nexus | danaco-kvm-gra2 | Co tam płynie |
|---|---|---|---|
| `enp6s0` | publiczny IPv4 i IPv6 | publiczny IPv4 i IPv6 | ruch z Internetu: HTTP(S), SSH, poczta, WireGuard UDP 51820 |
| `enp7s0` | `10.10.0.2/24`, MTU 9000 | `10.10.0.1/24`, MTU 9000 | sieć prywatna 10.10.0.0/24 między serwerami |
| `danaco-vrack` | `10.77.0.2/24`, WireGuard, MTU 1420 | `10.77.0.1/24`, WireGuard, MTU 1420 | tunel prywatny; na danaco-nexus usługa diagnostyczna na porcie 9180/tcp |
| `docker0`, `br-*` | `172.17.0.1/16` i mosty sieci Dockera | brak (nie ma Dockera) | ruch kontenerów przed NAT |
| `veth*` | jedna para na kontener Dockera | jedna para na kontener Incus (adres `169.254.0.1/32`, trasy do kontenerów przez `veth*`) | ruch pojedynczego kontenera |
| `any` | pseudointerfejs wszystkich | to samo | ogląd całości, bez nagłówka Ethernet (typ `LINUX_SLL2`) |
| `lo` | pętla zwrotna | pętla zwrotna | usługi słuchające na 127.0.0.1 |

Na `danaco-vrack` (WireGuard) nie ma nagłówka Ethernet: filtr `ether host` nie działa, a `tcpdump -e`
nie pokaże adresów MAC. Ruch tunelu widziany na `enp6s0` to wyłącznie zaszyfrowane datagramy UDP na
porcie 51820. Aktualny stan interfejsów zawsze sprawdzaj poleceniem `tcpdump -D` albo `ip -br a`.

## 6. Bezpieczny przechwyt: siedem zasad

1. **Limit liczby i czasu.** Zawsze `-c N` i `timeout N`. Przechwyt bez limitu na `enp6s0` zapełni
   dysk i nie skończy się sam. Wzór: `sudo timeout 30 tcpdump -c 1000 ...`.
2. **Filtr BPF od razu.** `host`, `port`, `net`, `tcp[tcpflags]`. Filtr działa w jądrze, więc tnie
   koszt i objętość. Bez filtra na `enp6s0` w kilka sekund zbierzesz tysiące pakietów.
3. **`-nn`.** Bez tego `tcpdump` odpytuje DNS o każdy adres (i sam generuje ruch DNS, który widzi) oraz
   zamienia porty na nazwy usług.
4. **Konkretny interfejs `-i`.** `any` miesza ruch i zmienia nagłówek łącza; `enp7s0` i `danaco-vrack`
   dają czysty obraz ruchu między serwerami.
5. **Zapis `-w` do `$TMPDIR` z `-Z "$USER"`.** Plik należy wtedy do Twojego konta. Bez `-Z` plik
   dostaje właściciela `tcpdump`, a przy rotacji `-G`/`-C` zapis w `$TMPDIR` kończy się `Permission denied`.
6. **`-s` tylko wtedy, gdy trzeba.** Domyślna długość przechwytu to 262144 bajty (cały pakiet). Do
   analizy nagłówków wystarczy `-s 128`, co zmniejsza plik i ilość danych wrażliwych.
7. **Ruch jest poufny.** Plik pcap zawiera adresy klientów, treść nieszyfrowanych protokołów, zapytania
   DNS, czasem hasła. Nie wklejaj pakietów do raportu w całości, nie wysyłaj pliku poza serwery Danaco,
   usuń plik po diagnozie (`rm`, przez kosz).

## 7. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-i IFACE` | interfejs (`enp6s0`, `enp7s0`, `danaco-vrack`, `docker0`, `any`, `lo`) |
| `-D` | lista interfejsów z numerami i stanem |
| `-c N` | zakończ po N pakietach pasujących do filtra |
| `-nn` | bez nazw hostów i usług |
| `-w PLIK` / `-r PLIK` | zapis surowych pakietów / odczyt pliku pcap |
| `-U` | zapis każdego pakietu od razu (bez buforowania pliku) |
| `--immediate-mode` | dostarczanie pakietów od razu, bez czekania na blok bufora jądra |
| `-s LEN` | ile bajtów pakietu zapisać |
| `-v`, `-vv` | więcej pól nagłówka (TTL, ID, suma kontrolna, opcje TCP) |
| `-e` | adresy MAC i typ ramki |
| `-A` / `-X` | treść jako ASCII / szesnastkowo z ASCII |
| `-q` | krótki wiersz bez szczegółów protokołu |
| `-tttt` / `-ttttt` | data i godzina / czas od pierwszego pakietu |
| `-l` | wyjście buforowane wierszami (do potoku `grep`) |
| `-Q in`, `-Q out` | tylko ruch przychodzący albo wychodzący |
| `-Z USER` | konto, na które `tcpdump` przechodzi po otwarciu interfejsu |
| `-G SEK`, `-C MB`, `-W N` | rotacja plików po czasie, rozmiarze, liczba plików |
| `--count` | przy `-r`: tylko liczba pakietów pasujących do filtra |
| `-d` | wypisz skompilowany filtr BPF (kontrola składni) |

Pełny opis opcji, formatów czasu i rotacji: `references/przechwyt-na-serwerach.md`.

## 8. Filtry BPF w skrócie

| Cel | Filtr |
|---|---|
| ruch jednego hosta | `host 10.10.0.1` |
| ruch z hosta / do hosta | `src host 10.10.0.2` / `dst host 10.10.0.1` |
| port w obie strony | `port 443` |
| zakres portów | `portrange 5200-5210` |
| podsieć | `net 10.10.0.0/24` |
| nowe połączenia TCP (sam SYN) | `tcp[tcpflags] == tcp-syn` |
| SYN i SYN-ACK | `tcp[tcpflags] & tcp-syn != 0` |
| zerwania | `tcp[tcpflags] & tcp-rst != 0` |
| zamknięcia | `tcp[tcpflags] & tcp-fin != 0` |
| DNS | `udp port 53 or tcp port 53` |
| ICMP bez echo | `icmp and icmp[icmptype] != icmp-echo and icmp[icmptype] != icmp-echoreply` |
| tylko IPv6 | `ip6` |
| bez własnej sesji SSH | `not port 22` |

Operatory łączysz przez `and`, `or`, `not` i nawiasy; cały filtr podawaj w apostrofach. Filtr sprawdzisz
bez roota: `tcpdump -d 'filtr'` (kod 1 i `syntax error` przy błędzie). Pełna składnia, przesunięcia w
nagłówkach i gotowe filtry diagnostyczne: `references/filtry-bpf.md`.

## 9. Odczyt wiersza wyniku

```text
10:00:00.000000 IP 10.10.0.2.50000 > 10.10.0.1.443: Flags [S], seq 1000, win 64240, length 0
```

| Fragment | Znaczenie |
|---|---|
| `10:00:00.000000` | czas pakietu (strefa serwera to UTC) |
| `IP` / `IP6` | wersja protokołu |
| `10.10.0.2.50000` | adres i port źródłowy (port po ostatniej kropce) |
| `Flags [S]` | flagi TCP: `S` SYN, `.` ACK, `P` PSH, `F` FIN, `R` RST; `[S.]` to SYN-ACK |
| `seq`, `ack` | numery sekwencyjne; po uzgodnieniu względne (bez `-S`) |
| `win` | okno odbiorcy |
| `length` | długość danych TCP (nie całej ramki) |

Wiersze DNS mają postać `6699+ A? example.com. (29)` (zapytanie, `+` to rekursja) i
`6699 1/0/0 A 192.0.2.10 (45)` (odpowiedź: 1 rekord odpowiedzi, 0 autorytatywnych, 0 dodatkowych).
Pełny przewodnik po wierszach TCP, UDP, ICMP i DNS oraz po typowych obrazach awarii:
`references/odczyt-i-interpretacja.md`.

## 10. Próbka do ćwiczeń: `scripts/generuj-pcap.py`

Skrypt tworzy bez roota deterministyczny plik pcap z 16 pakietami: uzgodnienie TCP i zapytanie HTTP na
porcie 443, `SYN` do zamkniętego portu 5432 z odpowiedzią `RST`, zapytanie i odpowiedź DNS, ICMP echo,
zamknięcie `FIN`, samotny `SYN` na port 22 i jeden pakiet ICMPv6. Czas pierwszego pakietu to
2026-10-09 10:00:00 UTC, kolejne co 25 ms. Na tej próbce działają wszystkie przepisy z filtrami.

## 11. Przepisy

Przepisy uruchamiane nie używają `sudo`: sprawdzają wersję, listę interfejsów, filtry na próbce z
generatora i przechwyt w izolowanej przestrzeni nazw. Przepisy z przechwytem z prawdziwego interfejsu
są oznaczone jako bez uruchomienia. Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja programu i biblioteki

```bash przepis
tcpdump --version
# oczekiwane: tcpdump version 4.99.6
# oczekiwane: libpcap version 1.10.6
```

### Przepis 2: lista interfejsów bez roota

```bash przepis
tcpdump -D
# oczekiwane: any (Pseudo-device that captures on all interfaces)
```

### Przepis 3: próbka i liczba pakietów

```bash przepis
python3 $SKILL_DIR/scripts/generuj-pcap.py probka.pcap
tcpdump -r probka.pcap --count 2>&1
# oczekiwane: zapisano: probka.pcap (16 pakietów)
# oczekiwane: 16 packets
```

### Przepis 4: kto zerwał połączenie (RST)

```bash przepis
python3 $SKILL_DIR/scripts/generuj-pcap.py probka.pcap > /dev/null
tcpdump -nn -r probka.pcap 'tcp[tcpflags] & tcp-rst != 0' 2>/dev/null
# oczekiwane: IP 10.10.0.1.5432 > 10.10.0.2.50001: Flags [R.]
```

### Przepis 5: nowe połączenia (sam SYN) i ich liczba

```bash przepis
python3 $SKILL_DIR/scripts/generuj-pcap.py probka.pcap > /dev/null
tcpdump -nn -r probka.pcap 'tcp[tcpflags] == tcp-syn' 2>/dev/null | awk '{print $5}' | sort
echo "nowe połączenia: $(tcpdump -nn -r probka.pcap 'tcp[tcpflags] == tcp-syn' 2>/dev/null | wc -l)"
# oczekiwane: 10.10.0.1.22:
# oczekiwane: nowe połączenia: 3
```

### Przepis 6: zapytanie i odpowiedź DNS

```bash przepis
python3 $SKILL_DIR/scripts/generuj-pcap.py probka.pcap > /dev/null
tcpdump -nn -r probka.pcap 'udp port 53' 2>/dev/null
# oczekiwane: A? example.com.
# oczekiwane: 1/0/0 A 192.0.2.10
```

### Przepis 7: wycinek do nowego pliku i data UTC

```bash przepis
python3 $SKILL_DIR/scripts/generuj-pcap.py probka.pcap > /dev/null
tcpdump -nn -r probka.pcap -w port-443.pcap 'tcp port 443' 2>/dev/null
tcpdump -r port-443.pcap --count 2>/dev/null
TZ=UTC tcpdump -nn -tttt -c 1 -r port-443.pcap 2>/dev/null
# oczekiwane: 8 packets
# oczekiwane: 2026-10-09 10:00:00.000000
```

### Przepis 8: treść nieszyfrowanego pakietu (-A)

```bash przepis
python3 $SKILL_DIR/scripts/generuj-pcap.py probka.pcap > /dev/null
tcpdump -nn -A -r probka.pcap 'tcp[tcpflags] & tcp-push != 0' 2>/dev/null | grep -a 'GET'
# oczekiwane: GET / HTTP/1.1
```

### Przepis 9: kontrola składni filtra bez roota

```bash przepis
tcpdump -y EN10MB -d 'tcp port 443 and tcp[tcpflags] & tcp-syn != 0' | tail -1
tcpdump -y EN10MB -d 'tcp portt 443' 2>&1 || echo "kod-$?"
# oczekiwane: ret      #0
# oczekiwane: syntax error
# oczekiwane: kod-1
```

### Przepis 10: przechwyt na żywo bez sudo w izolowanej przestrzeni nazw

```bash przepis
bash $SKILL_DIR/scripts/przechwyt-izolowany.sh ping.pcap icmp ping -c 3 -i 0.2 127.0.0.1
echo "odpowiedzi: $(tcpdump -nn -r ping.pcap 'icmp[icmptype] == icmp-echoreply' 2>/dev/null | wc -l)"
# oczekiwane: 6 packets captured
# oczekiwane: odpowiedzi: 3
```

### Przepis 11: najaktywniejsze adresy źródłowe

```bash przepis
python3 $SKILL_DIR/scripts/generuj-pcap.py probka.pcap > /dev/null
tcpdump -nn -q -r probka.pcap ip 2>/dev/null | awk '{print $3}' | sed 's/\.[0-9]*$//' | sort | uniq -c | sort -rn | head -2
# oczekiwane: 8 10.10.0.2
```

### Przepis 12: czy SYN dociera do usługi na porcie (nexus, interfejs publiczny)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo timeout 30 tcpdump -nn -i enp6s0 -c 50 'tcp port 443 and tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'
```

### Przepis 13: próbka ruchu sieci prywatnej do pliku

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo timeout 60 tcpdump -nn -i danaco-vrack -c 2000 -s 128 -Z "$USER" -w "$TMPDIR/vrack-$(date +%H%M).pcap" 'not port 22'
```

### Przepis 14: przechwyt na danaco-kvm-gra2

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) na danaco-kvm-gra2
ssh -o BatchMode=yes danaco-kvm-gra2 "sudo -n timeout 20 tcpdump -nn -i enp7s0 -c 100 'host 10.10.0.2'"
```

## 12. Typowe zlecenia krok po kroku

### 12.1. „Usługa na porcie nie odpowiada z zewnątrz”

1. `ss -tlnp` na serwerze: czy coś słucha i na jakim adresie (0.0.0.0 czy 127.0.0.1).
2. `sudo ufw status`: czy port jest dopuszczony (domyślnie przychodzące `deny`).
3. `sudo timeout 30 tcpdump -nn -i enp6s0 -c 20 'tcp port PORT'` i próba połączenia z zewnątrz.
4. Brak `SYN` w wyniku: pakiet nie dociera do serwera (DNS klienta, zapora dostawcy, zły adres).
5. `SYN` bez `SYN-ACK`: zapora serwera odrzuca po cichu (ufw z `deny` daje brak odpowiedzi).
6. `SYN` i `RST` z serwera: nikt nie słucha na porcie albo usługa słucha tylko na 127.0.0.1.

### 12.2. „Połączenia między nexusem a danaco-kvm-gra2 zrywają się”

1. `ip route get 10.10.0.1` lub `ip route get 10.77.0.1`: którym interfejsem idzie ruch.
2. `sudo timeout 60 tcpdump -nn -i danaco-vrack -c 500 'host 10.77.0.1 and tcp[tcpflags] & (tcp-rst|tcp-fin) != 0'`.
3. `RST` po długiej bezczynności: limit czasu bezczynności po stronie aplikacji albo tunelu.
4. Duże pakiety nie przechodzą przez tunel (MTU 1420): `ping -M do -s 1392 10.77.0.1` działa, większe nie.

### 12.3. „Czy serwer w ogóle pyta DNS i dostaje odpowiedź”

1. `sudo timeout 20 tcpdump -nn -i any -c 20 'port 53'` i w drugim oknie `getent hosts example.com`.
2. Zapytania na `127.0.0.53` to lokalny `systemd-resolved`; dalej idą przez `enp6s0` do resolwerów.
3. `NXDomain` w odpowiedzi to brak nazwy, nie awaria sieci; brak odpowiedzi to problem resolwera albo drogi.

### 12.4. „Kontener nie ma sieci”

1. `docker inspect` daje adres kontenera w sieci `172.17.0.0/16` albo w sieci mostu `br-*`.
2. `sudo timeout 20 tcpdump -nn -i docker0 -c 50 'host 172.17.0.2'`: czy ruch wychodzi z kontenera.
3. To samo na `enp6s0` z adresem publicznym: czy ruch po NAT opuszcza serwer.

Więcej obrazów awarii i ich odczyt: `references/odczyt-i-interpretacja.md`.

## 13. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `You don't have permission to perform this capture on that device` | brak roota | `sudo`, albo `-r` na pliku, albo `unshare -rn` |
| `0 packets captured` przy krótkim przechwycie przerwanym sygnałem | bufor TPACKET_V3 nie oddał bloku | `--immediate-mode` albo `-c N` |
| `Permission denied` przy `-w` z `-G`/`-C` w `$TMPDIR` | po zrzuceniu uprawnień pisze konto `tcpdump` | `-Z "$USER"` |
| plik pcap należy do `tcpdump:tcpdump` | domyślne zrzucenie uprawnień | `-Z "$USER"` przy zapisie |
| `Couldn't change ownership of savefile` w `unshare -rn` | brak konta `tcpdump` w przestrzeni nazw | `-Z root` |
| wynik pełen własnej sesji SSH | brak filtra | `not port 22` |
| przechwyt nie kończy się | brak `-c` i `timeout` | zawsze oba limity |
| powolne wypisywanie, dodatkowy ruch DNS | brak `-nn` | `-nn` |
| `grep` na wyjściu nic nie pokazuje do końca | buforowanie wyjścia | `-l` |
| `ether host` nie działa na `danaco-vrack` | WireGuard nie ma warstwy Ethernet | filtry `host`, `net` |
| ten sam pakiet dwa razy na `any` | widać go na moście i na interfejsie fizycznym | konkretny `-i` |
| `length` mniejsze niż rozmiar ramki | `length` to dane TCP/UDP | `-v` pokazuje długość IP |
| `cksum ... incorrect` na ruchu wychodzącym | odciążenie sum kontrolnych w karcie sieciowej | to nie błąd; porównaj z ruchem przychodzącym |
| pakiety większe niż MTU w przechwycie | GSO/GRO skleja segmenty przed przechwytem | to nie błąd; MTU sprawdzaj `ping -M do` |

Pełna tabela komunikatów i obejść: `references/przechwyt-na-serwerach.md`.

## 14. Weryfikacja wyniku

1. Przechwyt miał limit (`-c`, `timeout`) i filtr; w raporcie podaj polecenie, interfejs i czas trwania.
2. Wynik zestawiono z niezależnym źródłem: `ss -tn` (połączenia), dziennik usługi, `ufw status`.
3. Zdarzenie, które ma być złapane, wywołano w trakcie przechwytu (połączenie testowe, `getent`).
4. Wiersz końcowy `N packets captured` i `0 packets dropped by kernel` (straty jądra zniekształcają obraz).
5. Plik pcap leży w `$TMPDIR` albo w katalogu projektu i zostanie usunięty po diagnozie.

## 15. Raport z diagnozy

Raport zawiera: pytanie, serwer i interfejs, polecenie z filtrem, czas obserwacji, liczbę pakietów,
zacytowane wiersze kluczowe (ze skróconymi adresami klientów, jeśli to nie serwery Danaco), interpretację
i następny krok. Nie wklejaj całych plików pcap ani treści pakietów z danymi osobowymi.

## 16. Praca na danaco-kvm-gra2

Na danaco-kvm-gra2 jest ten sam `tcpdump` 4.99.6 (`/usr/bin/tcpdump`), a konto `danaco-official` ma tam `sudo -n` bez
hasła. Zaporą hosta jest nftables (tablica `inet danaco_host`, polityka `input` i `forward` równa `drop`; sprawdzone
13.11.2026), więc `ufw` i `fail2ban` tam nie istnieją: stan reguł czyta `sudo -n nft list ruleset`. Polecenie wysyłasz przez `ssh -o BatchMode=yes danaco-kvm-gra2 "..."`; cały filtr w apostrofach
wewnątrz cudzysłowu. Przechwyt zawsze z `timeout` po stronie serwera, bo przerwanie `ssh` nie zawsze
zatrzymuje proces na drugim końcu.

| Zadanie | Polecenie |
|---|---|
| lista interfejsów | `ssh danaco-kvm-gra2 'tcpdump -D'` |
| ruch z nexusa w sieci prywatnej | `ssh danaco-kvm-gra2 "sudo -n timeout 20 tcpdump -nn -i enp7s0 -c 100 'host 10.10.0.2'"` |
| zapis do pliku na serwerze | `... -Z danaco-official -w /tmp/serwer.pcap` (na danaco-kvm-gra2 nie ma katalogu pamięci podręcznej Danaco; plik w `/tmp` usuń po pobraniu) |
| przeniesienie pliku na nexusa | `scp danaco-kvm-gra2:ŚCIEŻKA "$TMPDIR/"`, potem `tcpdump -r` bez roota |
| przechwyt strumieniem bez pliku po stronie serwera | `ssh danaco-kvm-gra2 "sudo -n timeout 20 tcpdump -nn -i enp7s0 -c 200 -U -w - 'port 9180'" > "$TMPDIR/serwer.pcap"` |

Przechwyt na serwerze, na którym działa Twoja sesja SSH, zawsze wyklucza port 22 (`not port 22`), inaczej
każdy wypisany wiersz generuje kolejne pakiety SSH i wynik puchnie bez końca.

## 17. Pytania i odpowiedzi

**Czy mogę przechwycić ruch bez `sudo`?** Z prawdziwego interfejsu nie. Bez roota działa odczyt plików
`-r`, kontrola filtra `-d`, lista `-D` oraz przechwyt własnego polecenia w `unshare -rn`
(`scripts/przechwyt-izolowany.sh`).

**Dlaczego plik z `sudo tcpdump -w` należy do konta `tcpdump`?** Po otwarciu interfejsu `tcpdump`
zrzuca uprawnienia na konto `tcpdump`. Z `-Z "$USER"` plik należy do Ciebie.

**Czy przechwyt obciąża serwer?** Z filtrem i limitem w praktyce nie. Bez filtra na `enp6s0` przy dużym
ruchu rośnie zużycie CPU i dysku, a jądro zaczyna gubić pakiety (`packets dropped by kernel`).

**Czy widać treść HTTPS?** Nie. Widać adresy, porty, flagi, rozmiary i nazwę serwera w `ClientHello`
(SNI) z `-A`; reszta jest szyfrowana.

**Ile pakietów wystarczy?** Do sprawdzenia, czy ruch dociera: 10–50. Do analizy zrywanych połączeń: kilka
pełnych sesji z filtrem na jeden port, zwykle poniżej 2000 pakietów.

## 18. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| pcap | format pliku z surowymi pakietami (czyta go Wireshark i `tcpdump -r`) |
| BPF | język filtrów wykonywanych w jądrze; `tcpdump -d` pokazuje kod |
| SYN, SYN-ACK, ACK | trzy kroki uzgodnienia połączenia TCP |
| RST | natychmiastowe zerwanie połączenia albo odmowa na zamkniętym porcie |
| FIN | uporządkowane zamknięcie jednej strony połączenia |
| snaplen (`-s`) | ile bajtów pakietu zapisuje przechwyt |
| `any` | pseudointerfejs zbierający ruch ze wszystkich interfejsów |
| GSO/GRO | sklejanie segmentów przez jądro, stąd pakiety większe niż MTU |

## 19. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/filtry-bpf.md](references/filtry-bpf.md) | gdy budujesz filtr: flagi TCP, porty, podsieci, przesunięcia w nagłówkach, gotowe filtry diagnostyczne |
| [references/odczyt-i-interpretacja.md](references/odczyt-i-interpretacja.md) | gdy masz wynik albo plik pcap i oceniasz, co oznaczają wiersze, flagi i obrazy awarii |
| [references/przechwyt-na-serwerach.md](references/przechwyt-na-serwerach.md) | gdy przechwytujesz na nexusie lub danaco-kvm-gra2: sudo, rotacja plików, `-Z`, poufność, komunikaty błędów |
| [scripts/generuj-pcap.py](scripts/generuj-pcap.py) | gdy potrzebujesz bez roota próbki pcap do ćwiczenia filtrów lub do testu |
| [scripts/przechwyt-izolowany.sh](scripts/przechwyt-izolowany.sh) | gdy chcesz bez sudo przechwycić ruch własnego polecenia w izolowanej przestrzeni nazw |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tcpdump` · danaco-id-1203 · plik `SKILL.md`

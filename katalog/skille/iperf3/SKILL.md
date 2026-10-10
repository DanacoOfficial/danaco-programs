---
name: iperf3
description: "iperf 3.22 zbudowany ze źródeł: pomiar przepustowości sieci TCP i UDP między dwoma hostami, w trybie serwer (-s, jednorazowo -s -1) i klient (-c), z kierunkiem odwrotnym -R, dwukierunkowym --bidir, strumieniami równoległymi -P, czasem -t, wynikiem JSON -J i wiązaniem do adresu --bind. Sięgaj po ten skill obowiązkowo przy zleceniach: zmierz przepustowość między nexusem a danaco-server, ile da sieć prywatna 10.10.0.0/24 albo tunel danaco-vrack, czy łącze ma retransmisje lub utratę UDP, czy transfer jest wolny przez sieć czy przez serwer. Na danaco-server iperf3 nie jest zainstalowany, a zapora ufw nie przepuszcza portu 5201: pomiar między serwerami wymaga decyzji właściciela. Lokalnie test na 127.0.0.1 działa bez roota."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program iperf3: BSD-3-Clause (wariant Lawrence Berkeley National Laboratory)"
compatibility: "danaco-nexus: uruchamianie po nazwie iperf3, bez roota; danaco-server: brak iperf3 (pakiet iperf3 3.20-2 dostępny w apt, nowa instalacja wymaga zgody właściciela); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1219
  program: iperf3
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "3.22"
---

# iperf3 — pomiar przepustowości sieci między serwerami

`iperf3` mierzy, ile danych na sekundę przechodzi przez sieć między dwoma hostami. Jedna strona działa
jako serwer (`iperf3 -s`), druga jako klient (`iperf3 -c ADRES`); klient ustala parametry testu,
strony wymieniają dane przez czas `-t` i obie wypisują wynik: przepustowość nadawcy i odbiorcy,
retransmisje TCP, a dla UDP także jitter i utracone datagramy.

Najważniejsze: pomiar wymaga programu po obu stronach i otwartego portu u serwera (domyślnie 5201/tcp,
dla UDP także 5201/udp). Na danaco-nexus `iperf3` 3.22 jest zainstalowany i działa bez roota. Na
danaco-server programu nie ma, a zapora `ufw` ma domyślną politykę `deny (incoming)` bez reguły dla
5201. Pomiar między serwerami jest więc dziś niemożliwy bez decyzji właściciela (sekcja 11). Lokalnie,
na 127.0.0.1 albo w izolowanej przestrzeni nazw z ograniczeniem pasma, test działa od razu.

Ten plik jest rdzeniem paczki: kiedy sięgnąć po `iperf3`, jak bezpiecznie uruchomić serwer i klienta,
najważniejsze opcje, odczyt wyniku, przepisy sprawdzalne, pułapki i warunki pomiaru między serwerami.

## 1. Do czego służy `iperf3`

- Przepustowość TCP między dwoma hostami w jedną stronę (`-c`), w drugą (`-R`) i w obie naraz (`--bidir`).
- Wpływ liczby strumieni (`-P 4`): czy łącze daje więcej przy wielu połączeniach.
- Utrata i jitter UDP przy zadanej przepływności (`-u -b 100M`).
- Retransmisje TCP jako znak strat albo przeciążenia na łączu.
- Wynik JSON (`-J`) do raportu i porównań w czasie.
- Odróżnienie wąskiego gardła sieci od wąskiego gardła dysku lub aplikacji (iperf3 nie dotyka dysku).

## 2. Kiedy inny program zamiast `iperf3`

| Pytanie | Pierwszy wybór | Kiedy `iperf3` |
|---|---|---|
| czy host odpowiada, strata, opóźnienie | `ping`, `mtr` | gdy łącze działa, a transfer jest wolny |
| ile ruchu płynie teraz przez kartę | `ip -s link` w odstępie czasu | gdy trzeba zmierzyć możliwości, nie bieżące użycie |
| szybkość pobierania z Internetu | `curl -o /dev/null -w '%{speed_download}'` | gdy po drugiej stronie jest Twój serwer |
| wolne kopiowanie plików | `rsync --progress`, pomiar dysku | gdy trzeba wykluczyć sieć |
| przechwyt pakietów i retransmisji | `sudo tcpdump` | gdy `iperf3` pokazuje retransmisje i szukasz przyczyny |
| obciążenie aplikacji WWW | `k6`, `hey` | `iperf3` mierzy sieć, nie HTTP |

## 3. Instalacja i ścieżki

| Rzecz | Wartość |
|---|---|
| Polecenie | `iperf3`, dowiązanie `/danaco-nexus/danaco-programs/bin/iperf3` |
| Instalacja | `/danaco-nexus/danaco-programs/devops/iperf3` (`bin/iperf3`, `lib/libiperf.a`, `include/iperf_api.h`, `share/man`, `LICENSE`, `WERSJA`) |
| Wersja | `iperf 3.22 (cJSON 1.7.15)`; plik `WERSJA` zawiera `3.22` |
| Zależności | `libcrypto.so.3`, `libz.so.1`, `libzstd.so.1`, `libm`, `libc` (`ldd`) |
| Funkcje | `CPU affinity`, `TCP congestion algorithm setting`, `sendfile / zerocopy`, `authentication`, `bind to device`, `IPv4 don't fragment`, `GSO/GRO support` |
| Strona podręcznika | `man -l /danaco-nexus/danaco-programs/devops/iperf3/share/man/man1/iperf3.1` |
| Uprawnienia | bez roota (porty powyżej 1024) |
| danaco-server | brak; apt ma kandydata `iperf3 3.20-2` |

## 4. Bezpieczne uruchomienie: sześć zasad

1. **Serwer jednorazowy.** `iperf3 -s -1` obsługuje jednego klienta i kończy pracę. Serwer bez `-1`
   działa do zatrzymania i zostaje jako otwarty port; po teście trzeba go zabić.
2. **Wiązanie do adresu.** `-B 10.77.0.1` (albo `-B 127.0.0.1`) zamiast słuchania na wszystkich
   adresach, także publicznym `enp6s0`.
3. **Krótki test.** `-t 5` do `-t 10` wystarcza; `-O 1` pomija pierwszą sekundę (rozbieg TCP).
4. **Własny port przy testach lokalnych.** `-p 52xx`, żeby nie kolidować z innym testem na 5201.
5. **Pasmo ruchu produkcyjnego.** Test TCP zajmuje całe dostępne łącze; na `enp6s0` i w tunelu odbiera
   pasmo usługom. Testuj krótko, poza godzinami ruchu, a UDP zawsze z `-b`.
6. **Bez zmian systemu.** Instalacja pakietu i reguła zapory na danaco-server to decyzja właściciela;
   asystent sprawdza gotowość (`scripts/sprawdz-gotowosc.sh`) i opisuje braki.

## 5. Najważniejsze opcje

| Opcja | Strona | Znaczenie |
|---|---|---|
| `-s` | serwer | tryb serwera |
| `-1`, `--one-off` | serwer | jeden klient, potem koniec |
| `-D`, `--daemon` | serwer | praca w tle (z `-I plik.pid` zapis PID) |
| `-c ADRES` | klient | tryb klienta, łączy się z serwerem |
| `-p PORT` | obie | port (domyślnie 5201) |
| `-B ADRES`, `--bind` | obie | wiązanie do adresu lokalnego (`ADRES%IFACE` także do interfejsu) |
| `--bind-dev IFACE` | obie | wiązanie do interfejsu (`SO_BINDTODEVICE`) |
| `-t SEK` | klient | czas testu (domyślnie 10) |
| `-R`, `--reverse` | klient | serwer wysyła, klient odbiera |
| `--bidir` | klient | oba kierunki jednocześnie |
| `-P N`, `--parallel` | klient | N strumieni równoległych |
| `-u`, `-b 100M` | klient | UDP z zadaną przepływnością (domyślnie 1 Mbit/s dla UDP) |
| `-O N`, `--omit` | klient | pomija pierwsze N sekund w statystyce |
| `-J`, `--json` | obie | wynik JSON |
| `-i N` | obie | odstęp raportów okresowych (`-i 0` wyłącza) |
| `--connect-timeout MS` | klient | limit nawiązania połączenia sterującego |
| `--get-server-output` | klient | dołącz wynik serwera |
| `--logfile PLIK` | obie | wynik do pliku zamiast na ekran |
| `-w ROZMIAR`, `-C ALGORYTM`, `-M MSS` | klient | okno gniazda, algorytm przeciążenia, MSS |

Pełny opis opcji, trybów i ich wpływu na wynik: `references/opcje-i-tryby.md`.

## 6. Odczyt wyniku

```text
[ ID] Interval           Transfer     Bitrate         Retr
[  4]   0.00-2.00   sec  51.2 MBytes   212 Mbits/sec    0            sender
[  4]   0.00-2.00   sec  47.5 MBytes   199 Mbits/sec                  receiver
```

| Element | Znaczenie |
|---|---|
| `sender` | ile wysłał nadawca (z danymi w buforach, które jeszcze nie doszły) |
| `receiver` | ile odebrał odbiorca: **to jest wynik pomiaru** |
| `Retr` | retransmisje TCP po stronie nadawcy |
| `[SUM]` | suma strumieni przy `-P` |
| `[TX-C]`, `[RX-C]` | kierunki przy `--bidir` (wysyłka i odbiór klienta) |
| `Jitter`, `Lost/Total Datagrams` | dla UDP: zmienność odstępów i utrata |

Przy ograniczeniu pasma do 200 Mbit/s nadawca pokazał 212 Mbit/s, a odbiorca 199 Mbit/s; przy `-P 4`
nadawca 250 Mbit/s, odbiorca 197 Mbit/s. Zawsze raportuj wiersz `receiver`. Interpretacja retransmisji,
jittera, utraty i wpływu CPU: `references/interpretacja-wynikow.md`.

## 7. Przepisy

Przepisy uruchamiane działają bez `sudo`: na 127.0.0.1 hosta albo w izolowanej przestrzeni nazw
`unshare -rn` z kolejką `tc netem rate`, która ogranicza pasmo i daje przewidywalny wynik. Każdy
serwer jest jednorazowy (`-s -1`), więc po przepisie nie zostaje otwarty port. Zmienna `SKILL_DIR`
wskazuje katalog paczki.

### Przepis 1: wersja i funkcje

```bash przepis
iperf3 --version
# oczekiwane: iperf 3.22
# oczekiwane: GSO/GRO support
```

### Przepis 2: serwer jednorazowy w tle i klient na 127.0.0.1

```bash przepis
iperf3 -s -1 -D -p 5291 -B 127.0.0.1
sleep 0.5
iperf3 -c 127.0.0.1 -p 5291 -t 1 | tail -4
# oczekiwane: receiver
# oczekiwane: iperf Done.
```

### Przepis 3: wynik JSON, ograniczenie -b i ocena

Bez `-b` test na 127.0.0.1 zajmuje cały rdzeń (100% CPU klienta) i ocena zgłasza ograniczenie
procesora; z `-b 500M` TCP jest dławiony do 500 Mbit/s przy około 1% CPU.

```bash przepis
iperf3 -s -1 -p 5292 -B 127.0.0.1 > /dev/null &
sleep 0.5
iperf3 -c 127.0.0.1 -p 5292 -t 1 -b 500M -J > wynik.json
wait
python3 $SKILL_DIR/scripts/ocena-iperf3.py wynik.json --oczekiwane 500
# oczekiwane: protokół: TCP, strumienie: 1, czas: 1 s
# oczekiwane: odbiorca: 500.
# oczekiwane: ocena: zgodna
```

### Przepis 4: łącze ograniczone do 100 Mbit/s

```bash przepis
bash $SKILL_DIR/scripts/test-lokalny.sh tcp.json 100mbit
python3 $SKILL_DIR/scripts/ocena-iperf3.py tcp.json --oczekiwane 100
# oczekiwane: kierunek: zwykły (klient wysyła)
# oczekiwane: ocena: zgodna
```

### Przepis 5: kierunek odwrotny i dwa strumienie

```bash przepis
bash $SKILL_DIR/scripts/test-lokalny.sh odwrotny.json 100mbit -R -P 2
python3 $SKILL_DIR/scripts/ocena-iperf3.py odwrotny.json --oczekiwane 100
# oczekiwane: strumienie: 2
# oczekiwane: kierunek: odwrotny (-R, serwer wysyła)
```

### Przepis 6: UDP z zadaną przepływnością

```bash przepis
bash $SKILL_DIR/scripts/test-lokalny.sh udp.json 100mbit -u -b 20M
python3 $SKILL_DIR/scripts/ocena-iperf3.py udp.json
# oczekiwane: protokół: UDP
# oczekiwane: utracone: 0/
```

### Przepis 7: oba kierunki naraz

```bash przepis
bash $SKILL_DIR/scripts/test-lokalny.sh oba.json 200mbit --bidir
python3 $SKILL_DIR/scripts/ocena-iperf3.py oba.json
# oczekiwane: kierunek: dwukierunkowy (--bidir)
# oczekiwane: kierunek zwrotny: odbiorca
```

### Przepis 8: brak serwera, czytelny błąd i kod wyjścia

```bash przepis
iperf3 -c 127.0.0.1 -p 5299 -t 1 -J > blad.json || echo "kod-$?"
python3 $SKILL_DIR/scripts/ocena-iperf3.py blad.json || echo "ocena-kod-$?"
# oczekiwane: kod-1
# oczekiwane: Connection refused
# oczekiwane: ocena-kod-2
```

### Przepis 9: pomiar między nexusem a danaco-server

```bash przepis-bez-uruchomienia
# powód: na danaco-server brak iperf3, a ufw nie przepuszcza portu 5201; wymaga decyzji właściciela
ssh -o BatchMode=yes danaco-server 'timeout 60 iperf3 -s -1 -p 5201 -B 10.77.0.1' &
sleep 1
iperf3 -c 10.77.0.1 -p 5201 -t 10 -O 1 -J > "$TMPDIR/vrack.json"
python3 $SKILL_DIR/scripts/ocena-iperf3.py "$TMPDIR/vrack.json"
```

### Przepis 10: kontrola gotowości do pomiaru

```bash przepis-bez-uruchomienia
# powód: wynik zależy od stanu danaco-server (program, zapora) i wymaga sudo -n na serwerze
bash $SKILL_DIR/scripts/sprawdz-gotowosc.sh danaco-server 10.77.0.1 5201
```

## 8. Interpretacja w skrócie

| Obraz | Znaczenie |
|---|---|
| `receiver` bliski przepustowości łącza, `Retr` 0 lub kilka | łącze zdrowe |
| dużo retransmisji przy niskiej przepustowości | straty na łączu albo przepełnione kolejki |
| `-P 4` daje dużo więcej niż `-P 1` | ogranicza okno TCP lub opóźnienie, nie łącze |
| `-R` daje inny wynik niż kierunek zwykły | asymetria łącza albo jednej strony |
| UDP: utrata rośnie z `-b` | przekroczona przepustowość ścieżki |
| CPU powyżej 90% po jednej stronie | wynik ogranicza procesor, nie sieć |
| wynik na 127.0.0.1 rzędu 100–150 Gbit/s | prędkość pamięci i procesora, nie sieci |

Na danaco-nexus test na 127.0.0.1 bez ograniczeń dał 111–149 Gbit/s przy 100% CPU klienta; to granica
procesora, przydatna tylko jako dowód, że program działa. Pełna interpretacja:
`references/interpretacja-wynikow.md`.

## 9. Typowe zlecenia krok po kroku

### 9.1. „Kopiowanie między serwerami jest wolne”

1. `ping -c 20 -q 10.77.0.1` i `10.10.0.1`: strata i opóźnienie obu dróg.
2. `bash $SKILL_DIR/scripts/sprawdz-gotowosc.sh danaco-server 10.77.0.1`: czy pomiar jest możliwy.
3. Jeśli braki: raport dla właściciela z listą (program na serwerze, reguła zapory) i propozycją.
4. Po decyzji właściciela: test `-t 10 -O 1` w obu kierunkach (`-R`) i z `-P 4`.
5. Wynik bliski możliwościom łącza: wąskie gardło jest w dysku albo aplikacji, nie w sieci.

### 9.2. „Który link między serwerami jest szybszy”

Ten sam test do `10.10.0.1` (`enp7s0`, MTU 9000) i do `10.77.0.1` (WireGuard, MTU 1420, szyfrowanie).
Tunel jest zwykle wolniejszy przez koszt szyfrowania i mniejsze MTU; `-P 4` pokazuje, czy ograniczeniem
jest jeden rdzeń procesora.

### 9.3. „Sprawdź, czy skrypt pomiarowy działa”

Lokalnie: `bash $SKILL_DIR/scripts/test-lokalny.sh wynik.json 100mbit` i ocena; bez dostępu do drugiego
serwera i bez roota.

### 9.4. „Czy łącze gubi pakiety pod obciążeniem”

1. Test UDP z rosnącą przepływnością: `-u -b 100M`, `-b 300M`, `-b 600M`, `-b 900M`, każdy `-t 5`.
2. Dopóki utrata (`lost_percent`) jest bliska zera, łącze przenosi zadaną przepływność.
3. Próg, od którego utrata rośnie skokowo, to praktyczna przepustowość drogi dla UDP.
4. Jitter rosnący razem z przepływnością oznacza zapełniające się kolejki po drodze.
5. Porównaj z wynikiem TCP: TCP zwalnia przy stratach (retransmisje), UDP je pokazuje wprost.

### 9.5. „Czy wąskim gardłem jest procesor”

1. Test z `-J` i odczyt `cpu_utilization_percent` (`host_total`, `remote_total`).
2. Wartość bliska 100% po jednej stronie (na 127.0.0.1 nexusa klient miał 100%): wynik ogranicza CPU.
3. `-P 4` rozkłada pracę na kilka rdzeni; wzrost wyniku potwierdza ograniczenie procesora.
4. Dla tunelu WireGuard ograniczeniem bywa szyfrowanie; porównaj z wynikiem przez `enp7s0`.

## 10. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unable to connect to server ... Connection refused`, kod 1 | brak serwera lub zły port | uruchom `-s -1`, sprawdź `-p` |
| `... Connection timed out` po długim czasie | zapora odrzuca po cichu | `--connect-timeout 3000`, reguła zapory (decyzja właściciela) |
| `the server is busy running a test. try again later` | serwer obsługuje innego klienta | jeden test naraz albo drugi port |
| `unable to start listener for connections: Address already in use` | port zajęty (np. pozostawiony serwer) | inny port albo zakończ stary serwer |
| po teście zostaje proces `iperf3 -s` | serwer bez `-1` albo `-D` bez zakończenia | zawsze `-1`; zatrzymanie po PID z `-I` |
| `sender` dużo wyższy niż `receiver` | dane w buforach przy końcu testu | raportuj `receiver` |
| wynik zaniżony w pierwszej sekundzie | rozbieg TCP | `-O 1` |
| UDP pokazuje 1 Mbit/s | domyślne `-b` dla UDP | podaj `-b` |
| test UDP zalewa łącze | `-b 0` (bez limitu) | zawsze konkretne `-b` |
| wynik na 127.0.0.1 nic nie mówi o sieci | pętla zwrotna | test między hostami |
| serwer w `unshare -rn` z `-D` nie znika | demon zostaje w przestrzeni nazw | w przestrzeni nazw tylko `-s -1` bez `-D` |

## 11. Pomiar między nexusem a danaco-server: czego brakuje (09.10.2026)

| Warunek | Stan | Co by trzeba |
|---|---|---|
| `iperf3` na nexusie | jest, 3.22 | nic |
| `iperf3` na danaco-server | brak (`command -v iperf3` nic nie zwraca) | pakiet systemowy `iperf3` (kandydat apt 3.20-2; straż pakietów na serwerze wymaga zatwierdzenia nowej instalacji przez właściciela) albo jednorazowa kopia binarki nexusa (zależności `libcrypto.so.3`, `libz.so.1`, `libzstd.so.1` są na serwerze) |
| zgodność wersji | nie sprawdzono (po instalacji pakietu byłyby 3.22 i 3.20) | pierwszy test krótki, `-t 3`, z kontrolą błędów w JSON |
| port u serwera pomiaru | `ufw` na danaco-server: `deny (incoming)`, brak reguły 5201 | reguła ograniczona do tunelu, np. `ufw allow in on danaco-vrack to any port 5201 proto tcp` (i `udp` dla testów UDP), po teście usunięta |
| port przy odwrotnym układzie (serwer na nexusie) | `ufw` na nexusie: także `deny (incoming)`, brak reguły 5201 | analogiczna reguła na nexusie |
| droga | `danaco-vrack` (10.77.0.0/24) i `enp7s0` (10.10.0.0/24) działają, ping około 2 ms | nic |

Wariant bez zmiany zapory: tunel SSH (`ssh -L 5201:127.0.0.1:5201 danaco-server`) i klient na
`127.0.0.1:5201`. Działa tylko dla TCP i mierzy przepustowość przez szyfrowanie SSH, więc wynik jest
niższy niż możliwości łącza. Szczegóły, polecenia dla właściciela i kolejność: `references/pomiar-miedzy-serwerami.md`.

## 12. Czego oczekiwać na łączach Danaco

Karty `enp6s0` i `enp7s0` obu serwerów zgłaszają prędkość 1000 Mbit/s (`/sys/class/net/IFACE/speed`).
Tunel `danaco-vrack` jest zestawiony przez adresy publiczne (punkt końcowy peera na porcie UDP 51820
łącza `enp6s0`), więc dzieli pasmo z ruchem internetowym i dodaje koszt szyfrowania.

| Droga | Górna granica | Wynik TCP uznawany za zdrowy | Co obniża wynik |
|---|---|---|---|
| `enp7s0`, 10.10.0.0/24 (vRack, MTU 9000) | 1 Gbit/s | około 900–990 Mbit/s | ruch innych usług, przeciążony procesor |
| `danaco-vrack`, 10.77.0.0/24 (WireGuard, MTU 1420) | łącze publiczne 1 Gbit/s minus narzut tunelu | kilkaset Mbit/s i więcej | szyfrowanie na jednym rdzeniu, ruch publiczny, MTU |
| `enp6s0`, adresy publiczne | 1 Gbit/s i limity dostawcy | zależnie od drogi w Internecie | ruch usług publicznych |

Wartości w drugiej i trzeciej kolumnie to oczekiwania wynikające z prędkości kart, nie pomiary: pomiaru
między serwerami nie wykonano, bo brakuje programu na danaco-server (sekcja 11). Pierwszy pomiar po
decyzji właściciela ustala punkt odniesienia; zapisz go w raporcie z datą.

## 13. Serwer w tle i sprzątanie

| Sposób | Polecenie | Kiedy |
|---|---|---|
| jednorazowy na pierwszym planie | `iperf3 -s -1 -p 5201 -B ADRES` | w osobnym oknie lub sesji |
| jednorazowy w tle powłoki | `iperf3 -s -1 -p 5201 -B ADRES > serwer.txt 2>&1 &` | w skrypcie; `wait` po teście |
| demon jednorazowy | `iperf3 -s -1 -D -p 5201 -B ADRES -I "$TMPDIR/iperf3.pid"` | gdy powłoka się kończy przed testem |
| z limitem bezczynności | `iperf3 -s -1 --idle-timeout 60 ...` | serwer kończy się sam, jeśli klient nie przyjdzie |
| z limitem czasu testu | `iperf3 -s --server-max-duration 30 ...` | ochrona przed zbyt długimi testami klientów |
| zdalnie przez SSH | `ssh HOST 'timeout 60 iperf3 -s -1 -p 5201 -B ADRES'` | `timeout` po stronie serwera |

Sprawdzone: `iperf3 -s -1 --idle-timeout 1` bez klienta kończy się po sekundzie z kodem 0. Po teście
sprawdź `pgrep -a iperf3`; zatrzymuj po PID z pliku `-I`, nie przez `pkill -f`, żeby nie zabić cudzego
testu.

## 14. Raporty okresowe i zapis wyniku

| Opcja | Wynik |
|---|---|
| `-i 1` | wiersz co sekundę (domyślnie) |
| `-i 0` | tylko podsumowanie |
| `--timestamps` | data i godzina na początku każdego wiersza |
| `--forceflush` | wypisywanie wiersza od razu (do potoku i pliku) |
| `--logfile PLIK` | cały wynik do pliku zamiast na ekran |
| `-J` | jeden obiekt JSON na końcu testu |
| `--json-stream` | jeden obiekt JSON na wiersz, na bieżąco (`{"event":"start",...}`, potem zdarzenia przedziałów) |

Wyniki zapisuj w `$TMPDIR` albo w katalogu projektu, z datą w nazwie pliku
(`"$TMPDIR/iperf3-vrack-$(date +%Y%m%d-%H%M).json"`), żeby porównywać pomiary w czasie.

## 15. Wybór drogi: adres i interfejs

Droga testu wynika z adresu, z którym łączy się klient, i z tablicy tras. Żeby mieć pewność:

| Cel | Polecenie klienta |
|---|---|
| sieć prywatna vRack | `iperf3 -c 10.10.0.1 -B 10.10.0.2 ...` |
| tunel WireGuard | `iperf3 -c 10.77.0.1 -B 10.77.0.2 ...` |
| wymuszony interfejs | `iperf3 -c 10.10.0.1 --bind-dev enp7s0 ...` albo `-c 10.10.0.1%enp7s0` |
| tylko IPv4 / IPv6 | `-4` / `-6` |

Przed testem sprawdź drogę poleceniem `ip route get ADRES` (interfejs i adres źródłowy), a po teście
porównaj liczniki `ip -s link show IFACE`: bajty testu muszą przybyć na właściwym interfejsie.

## 16. Ochrona serwera pomiarowego

Serwer `iperf3` przyjmuje każdego klienta, który dosięgnie portu. Ograniczenia, od najprostszego:

- wiązanie `-B` do adresu prywatnego (10.77.0.x albo 10.10.0.x), nigdy do wszystkich adresów;
- tryb jednorazowy `-1` i limit `--idle-timeout`, żeby port nie był otwarty dłużej niż test;
- reguła zapory ograniczona do interfejsu tunelu i usunięta po teście (decyzja właściciela);
- uwierzytelnianie wbudowane w program (funkcja `authentication` w `iperf3 --version`): serwer z
  `--rsa-private-key-path` i `--authorized-users-path`, klient z `--username` i `--rsa-public-key-path`.
  Klucze i plik użytkowników wymagają przygotowania przez właściciela; nie wypisuj ich treści.

## 17. Weryfikacja wyniku

1. Serwer był jednorazowy (`-s -1`) i po teście nie został żaden proces `iperf3` (`pgrep -a iperf3`).
2. Raportowany jest wiersz `receiver` (albo `sum_received` z JSON), z liczbą retransmisji.
3. Test powtórzono co najmniej dwa razy i w obu kierunkach (`-R`).
4. Sprawdzono obciążenie CPU (`cpu_utilization_percent` w JSON) po obu stronach.
5. Wynik zestawiono z `ping` (strata, RTT) i z MTU drogi.
6. Ewentualne zmiany na danaco-server (pakiet, reguła zapory) wykonał lub zatwierdził właściciel i są
   cofnięte po teście, jeśli tak ustalono.

## 18. Raport z pomiaru

Raport zawiera: drogę (adresy i interfejsy z `ip route get`), wersje programu po obu stronach, polecenia
serwera i klienta, czas testu i pominięty rozbieg, wyniki `receiver` dla kierunku zwykłego, odwrotnego i
z `-P`, retransmisje, CPU, porównanie z oczekiwaniem i wniosek: sieć czy inne wąskie gardło.

## 19. Pytania i odpowiedzi

**Czy `iperf3` potrzebuje roota?** Nie, przy portach powyżej 1024. Root jest potrzebny tylko do zmiany
zapory i instalacji pakietu, czego asystent nie robi sam.

**Dlaczego nie zostawić serwera `iperf3 -s` na stałe?** To otwarty port, który każdy w sieci może użyć do
zajęcia łącza. Serwer uruchamia się na czas testu, jednorazowo, związany z adresem prywatnym.

**Ile trwa test?** Domyślnie 10 s; do diagnozy wystarcza 5–10 s z `-O 1`. Dłuższe testy (60 s) tylko
przy szukaniu niestabilności.

**Czy wynik na 127.0.0.1 coś znaczy?** Tylko tyle, że program działa. Na nexusie to 111–149 Gbit/s,
ograniczone procesorem.

**Czy test zakłóci usługi?** Test TCP zajmuje całe wolne pasmo drogi przez czas `-t`. Na `enp7s0` ruch
usług jest mały (licznik `enp7s0` na danaco-server miał 09.10.2026 około 200 pakietów od startu), na `enp6s0` i w
tunelu dzieli łącze z ruchem publicznym, dlatego testy tam są krótkie.

**Dlaczego `-P 4` daje więcej niż `-P 1`?** Jedno połączenie TCP bywa ograniczone oknem, opóźnieniem albo
jednym rdzeniem procesora; kilka połączeń omija te limity. Duża różnica wskazuje na ograniczenie
po stronie hosta, nie łącza.

**Czy można mierzyć z kontenera?** Tak, jeśli kontener ma `iperf3`; wynik obejmuje wtedy NAT i most
Dockera.

## 20. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| przepustowość | ilość danych na sekundę (Mbit/s, Gbit/s) |
| nadawca / odbiorca | strona wysyłająca / odbierająca dane w teście |
| retransmisja | ponowne wysłanie segmentu TCP po stracie |
| jitter | zmienność odstępów między datagramami UDP |
| strumień | jedno połączenie TCP lub przepływ UDP; `-P` dodaje kolejne |
| połączenie sterujące | dodatkowe połączenie TCP klienta z serwerem do uzgodnienia testu |
| rozbieg TCP (slow start) | stopniowe zwiększanie okna na początku połączenia |
| netem | kolejka jądra ograniczająca pasmo i dodająca opóźnienia (`tc qdisc ... netem rate`) |

## 21. Licencja programu

- `iperf3`: licencja BSD 3-klauzulowa w wariancie Lawrence Berkeley National Laboratory (plik
  `/danaco-nexus/danaco-programs/devops/iperf3/LICENSE`: „iperf, Copyright (c) 2014-2026, The Regents of
  the University of California”); bez ograniczeń komercyjnych.
- Fragmenty wbudowane w program (wymienione w tym samym pliku `LICENSE`): cJSON (licencja MIT) oraz
  fragmenty `net.c`, `queue.h`, `units.c` i `portable_endian.h` na licencjach typu BSD i MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 22. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/opcje-i-tryby.md](references/opcje-i-tryby.md) | gdy dobierasz opcje: kierunki, strumienie, UDP, okno, MSS, wiązanie, JSON, raporty okresowe |
| [references/interpretacja-wynikow.md](references/interpretacja-wynikow.md) | gdy oceniasz wynik: sender i receiver, retransmisje, jitter, utrata, CPU, pola JSON |
| [references/pomiar-miedzy-serwerami.md](references/pomiar-miedzy-serwerami.md) | gdy trzeba zmierzyć łącze nexus i danaco-server: braki, decyzje właściciela, kolejność, tunel SSH |
| [scripts/test-lokalny.sh](scripts/test-lokalny.sh) | gdy chcesz bez roota wykonać test w izolowanej przestrzeni nazw z ograniczonym pasmem |
| [scripts/ocena-iperf3.py](scripts/ocena-iperf3.py) | gdy masz wynik `-J` i chcesz go streścić i ocenić względem oczekiwanej przepustowości |
| [scripts/sprawdz-gotowosc.sh](scripts/sprawdz-gotowosc.sh) | gdy sprawdzasz odczytem, czy pomiar do serwera zdalnego jest możliwy (program, trasa, ping, zapora) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iperf3` · danaco-id-1219 · plik `SKILL.md`

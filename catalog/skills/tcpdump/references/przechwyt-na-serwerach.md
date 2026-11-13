---
skill: tcpdump
danaco-id: danaco-id-1203
program: tcpdump
plik: references/przechwyt-na-serwerach.md
temat: "Przechwyt na danaco-nexus i danaco-kvm-gra2: sudo, zrzucanie uprawnień -Z, zapis i rotacja plików, bufory, przestrzeń nazw bez roota, poufność, komunikaty błędów"
---

# Przechwyt na serwerach Danaco

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy przechwytujesz ruch na prawdziwym interfejsie danaco-nexus albo danaco-kvm-gra2:
potrzebujesz `sudo`, zapisu do pliku z rotacją, przechwytu przez SSH, przechwytu bez roota w izolowanej
przestrzeni nazw, albo `tcpdump` zgłasza błąd uprawnień lub gubi pakiety. Wszystkie zachowania opisane
niżej sprawdzono 09.10.2026 na koncie `danaco-official`.

## 1. Uprawnienia i zrzucanie uprawnień

`tcpdump` potrzebuje `CAP_NET_RAW`, żeby otworzyć gniazdo pakietowe. Program nie ma nadanych uprawnień
plikowych (`getcap /usr/bin/tcpdump` nic nie zwraca), więc bez `sudo` otrzymasz:

```text
tcpdump: lo: You don't have permission to perform this capture on that device
(Attempt to create packet socket failed - CAP_NET_RAW may be required)
```

Uruchomiony przez `sudo` program po otwarciu interfejsu przechodzi na konto `tcpdump` (zachowanie
pakietu Ubuntu). Skutki sprawdzone na serwerze:

| Wywołanie | Wynik |
|---|---|
| `sudo tcpdump -w "$TMPDIR/a.pcap" ...` | plik powstaje, właściciel `tcpdump:tcpdump`, prawa 0644 |
| `sudo tcpdump -G 1 -W 3 -w "$TMPDIR/r-%S.pcap" ...` | `Permission denied`: plik otwiera już konto `tcpdump`, które nie pisze w `$TMPDIR` (0700) |
| `sudo tcpdump -Z "$USER" -G 1 -W 3 -w 'r-%S.pcap' ...` | trzy pliki konta `danaco-official`, komunikat `Maximum file limit reached: 3` |
| `sudo tcpdump -Z "$USER" -w - ... > plik` | strumień pcap na standardowe wyjście, plik zapisuje powłoka |

Zasada: przy każdym zapisie `-w` z `sudo` dodawaj `-Z "$USER"`. Zmienną `$USER` rozwija powłoka przed
`sudo`, więc trafia tam nazwa Twojego konta.

## 2. Zapis, bufory i rotacja

| Opcja | Działanie | Kiedy |
|---|---|---|
| `-w PLIK` | zapis surowych pakietów | zawsze, gdy analiza potrwa dłużej niż jeden rzut oka |
| `-U` | zapis każdego pakietu od razu | gdy plik czyta się w trakcie albo przechwyt może zostać przerwany |
| `--immediate-mode` | pakiety oddawane bez czekania na blok bufora | krótki przechwyt kończony sygnałem |
| `-s 128` | tylko nagłówki | długi przechwyt, ochrona treści |
| `-C 100 -W 5` | pliki po 100 MB, pierścień 5 plików | obserwacja całodzienna z ograniczonym miejscem |
| `-G 300 -w 'ruch-%H%M.pcap'` | nowy plik co 5 minut, nazwa ze wzorca `strftime` | zestawianie z dziennikami według czasu |
| `-G 60 -W 10` | 10 plików minutowych, potem koniec | przechwyt z wbudowanym limitem czasu |
| `-B 8192` | bufor jądra 8 MB | gdy rośnie `packets dropped by kernel` |

Bez `--immediate-mode` libpcap z `TPACKET_V3` oddaje pakiety blokami. Sprawdzono: przechwyt
przerwany sygnałem po 1 s z trzema pingami dał `0 packets captured` przy `12 packets received by
filter`; ten sam przechwyt z `--immediate-mode` zapisał 6 pakietów. Przy `-c N` problem nie występuje,
bo program czeka na N pakietów.

Licznik `received by filter` nie jest liczbą pakietów pasujących do filtra. Miarodajne są `captured`
i `dropped by kernel`.

## 3. Wzorce poleceń na nexusie

Każde z poleceń wymaga `sudo` i ma limit czasu, liczby pakietów oraz filtr.

```bash
sudo timeout 30 tcpdump -nn -i enp6s0 -c 200 'tcp port 443 and tcp[tcpflags] & (tcp-syn|tcp-rst) != 0'
sudo timeout 60 tcpdump -nn -i enp7s0 -c 1000 -Z "$USER" -w "$TMPDIR/prywatna.pcap" 'net 10.10.0.0/24'
sudo timeout 60 tcpdump -nn -i danaco-vrack -c 1000 -s 128 -Z "$USER" -w "$TMPDIR/vrack.pcap" 'not port 22'
sudo timeout 20 tcpdump -nn -l -i any -c 50 'port 53' | grep -E 'NXDomain|ServFail'
sudo timeout 3600 tcpdump -nn -i enp6s0 -s 128 -Z "$USER" -G 300 -W 12 -w "$TMPDIR/godzina-%H%M.pcap" 'tcp port 25'
```

Typ łącza zależy od interfejsu: `enp6s0`, `enp7s0`, `docker0` mają `EN10MB (Ethernet)`, `danaco-vrack`
ma `RAW (Raw IP)`, `any` ma `LINUX_SLL2`. Wiersz `listening on ..., link-type ...` na początku przechwytu
to potwierdza.

## 4. Przechwyt na danaco-kvm-gra2 przez SSH

Na danaco-kvm-gra2 jest `/usr/bin/tcpdump` 4.99.6, a konto `danaco-official` ma `sudo -n`. Sprawdzony wzorzec
strumienia pcap bez pliku po stronie serwera:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 \
  "sudo -n timeout 20 tcpdump -nn -i danaco-vrack -c 200 -U -w - 'icmp or tcp port 9180'" \
  > "$TMPDIR/serwer.pcap"
tcpdump -nn -r "$TMPDIR/serwer.pcap"
```

Komunikaty `listening on`, `N packets captured` idą na standardowe wyjście błędów i nie psują pliku.
`timeout` stoi po stronie serwera: przerwanie `ssh` nie zawsze kończy zdalny proces. Przy przechwycie na
`enp6s0` serwera wyklucz własną sesję (`not port 22`).

## 5. Przechwyt bez roota w izolowanej przestrzeni nazw

Jądro danaco-nexus pozwala tworzyć przestrzenie nazw użytkownika (`kernel.apparmor_restrict_unprivileged_userns
= 0`); na danaco-kvm-gra2 wartość wynosi 1 (sprawdzone 13.11.2026), więc `unshare -rn` bez roota tam nie jest dostępne.
Na danaco-nexus `unshare -rn` daje nową, pustą sieć, w której konto jest rootem; `tcpdump` może
tam przechwytywać, ale widzi tylko ruch tej przestrzeni, nie ruch serwera.

Wymagania sprawdzone w praktyce:

- `ip link set lo up`, bo nowa przestrzeń ma wyłączoną pętlę zwrotną;
- `-Z root`, bo w przestrzeni nie ma konta `tcpdump` (bez tego: `Couldn't change ownership of savefile`);
- `--immediate-mode` i `-U`, bo przechwyt kończy sygnał.

Skrypt `scripts/przechwyt-izolowany.sh PLIK 'FILTR' POLECENIE...` robi to wszystko: przykładowo trzy pingi
na 127.0.0.1 dają `6 packets captured`, a krótki test `iperf3` pokazuje dwa SYN (połączenie sterujące i
połączenie danych). Zastosowanie: nauka filtrów na żywym ruchu, test własnego klienta lub serwera,
przepisy sprawdzalne.

## 6. Poufność ruchu

- Plik pcap jest daną poufną: zawiera adresy klientów, zapytania DNS, nagłówki i treść protokołów bez
  szyfrowania (HTTP, SMTP przed `STARTTLS`, Redis, PostgreSQL bez TLS).
- Zbieraj minimum: filtr na konkretny port i host, `-s 128`, gdy treść nie jest potrzebna.
- Pliki trzymaj w `$TMPDIR` (czyszczony po 2 dniach) lub w katalogu projektu, nie w katalogach
  współdzielonych i nie w repozytorium.
- Po diagnozie usuń plik poleceniem `rm` (przez kosz) i odnotuj to w raporcie.
- W raporcie cytuj pojedyncze wiersze, skracaj adresy klientów z Internetu, nie cytuj treści pakietów
  z danymi osobowymi ani poświadczeniami.

## 7. Komunikaty i ich przyczyny

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `You don't have permission to perform this capture on that device` | brak `CAP_NET_RAW` | `sudo` |
| `PLIK: Permission denied` przy `-w` | konto `tcpdump` nie pisze w katalogu | `-Z "$USER"` |
| `Couldn't change ownership of savefile` | brak konta `tcpdump` (przestrzeń nazw) | `-Z root` |
| `nazwa: No such device exists` | zła nazwa interfejsu | `tcpdump -D`, `ip -br link` |
| `Warning: assuming Ethernet` | `-d` bez interfejsu i bez `-y` | `-y EN10MB` |
| `Maximum file limit reached: N` | koniec rotacji `-G` z `-W` | zamierzone zakończenie |
| `N packets dropped by kernel` | przechwyt nie nadąża | węższy filtr, `-s`, `-B`, zapis `-w` |
| `truncated-ip` / `[|tcp]` w wierszu | za mały `-s` | większy `-s` albo pomiń, jeśli nagłówki wystarczają |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tcpdump` · danaco-id-1203 · plik `references/przechwyt-na-serwerach.md`

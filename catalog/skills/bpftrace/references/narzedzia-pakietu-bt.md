---
skill: bpftrace
danaco-id: danaco-id-0252
program: bpftrace
plik: references/narzedzia-pakietu-bt.md
temat: "Gotowe narzędzia .bt z pakietu bpftrace (execsnoop.bt, biolatency.bt, tcplife.bt i inne): co mierzą, jak je uruchamiać na danaco-nexus, pułapki wersji 0.25 i zamiennik niedziałających narzędzi bcc"
---

# Gotowe narzędzia `.bt` z pakietu bpftrace

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz gotowej sondy do typowego pytania diagnostycznego (nowe procesy,
opóźnienia dysku, czas życia połączeń TCP, kolejka procesora, ofiary OOM) i nie chcesz pisać własnego
skryptu, albo gdy narzędzie z rodziny bcc (`execsnoop-bpfcc`, `biolatency-bpfcc`, `tcplife-bpfcc`) kończy
się błędem kompilacji.

## Skąd są i dlaczego zamiast bcc

Pakiet systemowy `bpftrace` instaluje w `/usr/sbin` zestaw skryptów `*.bt` z nagłówkiem
`#!/usr/bin/env bpftrace`. Katalog programów ma dowiązania 23 z nich w `/danaco-nexus/danaco-programs/bin`
(wpisy w `catalog/aliases.json`, rodzaj `polecenie-pakietu`, pozycja główna `bpftrace`).

Na danaco-nexus (jądro 7.0.0-38, 09.10.2026) narzędzia bcc z pakietu `bpfcc-tools` 0.35 nie działają:
kompilują program C w chwili uruchomienia na nagłówkach jądra i kończą się błędem
`include/linux/fs.h: static assertion failed ... sizeof(struct filename) % 64 == 0` (a `tcplife-bpfcc`
dodatkowo `no member named 'ns_id' in 'struct ns_common'`). Narzędzia `.bt` korzystają z BTF jądra
i działają. Dlatego w katalogu nie ma wpisów `*-bpfcc`; ich odpowiedniki to narzędzia z tabeli niżej.

## Wszystkie wymagają roota

Każde narzędzie uruchamiaj przez `sudo` i zawsze z limitem czasu sygnałem INT, żeby wypisało mapy:

```bash
sudo timeout -s INT 10 execsnoop.bt
sudo timeout -s INT 10 bpftrace /usr/sbin/biolatency.bt
```

Sprawdzenie, że sondy dają się wpiąć, bez obserwacji: `sudo bpftrace --dry-run /usr/sbin/<nazwa>.bt`
(kod 0 dla wszystkich 23 narzędzi, sprawdzone 09.10.2026). Bez `sudo` każde kończy się
`Permission denied`, tak jak sam `bpftrace`.

## Tabela narzędzi

| Polecenie | Pytanie diagnostyczne | Odpowiednik bcc |
|---|---|---|
| `execsnoop.bt` | jakie procesy powstają (także krótkotrwałe), z PID, PPID i argumentami | `execsnoop-bpfcc` |
| `opensnoop.bt` | jakie pliki otwierają procesy i z jakim wynikiem | `opensnoop-bpfcc` |
| `statsnoop.bt` | kto sprawdza istnienie plików (`stat`) | `statsnoop-bpfcc` |
| `syncsnoop.bt` | kto wymusza `sync` (przestoje zapisu) | `syncsnoop-bpfcc` |
| `biolatency.bt` | histogram opóźnień operacji blokowych w mikrosekundach | `biolatency-bpfcc` |
| `biosnoop.bt` | każda operacja dyskowa z procesem, rozmiarem i czasem | `biosnoop-bpfcc` |
| `bitesize.bt` | rozkład rozmiarów operacji dyskowych na proces | `bitesize-bpfcc` |
| `writeback.bt` | zdarzenia zapisu brudnych stron na dysk | — |
| `swapin.bt` | które procesy wczytują strony z wymiany | — |
| `vfsstat.bt` | liczba wywołań VFS na sekundę | `vfsstat-bpfcc` |
| `syscount.bt` | najczęstsze wywołania systemowe i procesy | `syscount-bpfcc` |
| `runqlat.bt` | ile wątki czekają w kolejce procesora (przeciążenie CPU) | `runqlat-bpfcc` |
| `runqlen.bt` | długość kolejki procesora | `runqlen-bpfcc` |
| `pidpersec.bt` | ile nowych procesów na sekundę | `pidpersec-bpfcc` |
| `oomkill.bt` | które procesy zabija OOM killer i z jakim obciążeniem | `oomkill-bpfcc` |
| `killsnoop.bt` | kto wysyła sygnały `kill` do kogo | `killsnoop-bpfcc` |
| `capable.bt` | które procesy sprawdzają uprawnienia (capabilities) | `capable-bpfcc` |
| `tcpconnect.bt` | połączenia wychodzące TCP z procesem | `tcpconnect-bpfcc` |
| `tcpaccept.bt` | połączenia przychodzące TCP przyjęte przez proces | `tcpaccept-bpfcc` |
| `tcplife.bt` | czas życia połączeń TCP, bajty wysłane i odebrane | `tcplife-bpfcc` |
| `tcpretrans.bt` | retransmisje TCP (problemy łącza lub celu) | `tcpretrans-bpfcc` |
| `tcpdrop.bt` | pakiety TCP odrzucone przez jądro, ze stosem | `tcpdrop-bpfcc` |
| `gethostlatency.bt` | czas rozwiązywania nazw przez `getaddrinfo` w procesach | `gethostlatency-bpfcc` |

## Zmierzone zachowania (09.10.2026)

| Narzędzie | Wynik krótkiego przebiegu |
|---|---|
| `execsnoop.bt` | `Attached 3 probes`, nagłówek `TIME PID PPID ARGS`, wiersze z uruchamianymi poleceniami |
| `tcplife.bt` | nagłówek `PID COMM LADDR LPORT RADDR RPORT TX_KB RX_KB MS`, wiersze zamkniętych połączeń |
| `runqlat.bt`, `oomkill.bt`, `tcpretrans.bt` | `Tracing ... Hit Ctrl-C to end.`, wynik po sygnale INT |
| `biolatency.bt`, `opensnoop.bt` | na stderr ostrzeżenie `WARNING: Return value discarded.` przy `delete()`; nie wpływa na wynik |
| `syscount.bt` | na liście `Top 10 syscalls IDs` numery wywołań (np. `@syscall[262]`), nazwy w drugiej mapie |
| `vfsstat.bt` | klucze map jako adresy (`@[0xffffffffa68e1f31]`) zamiast nazw funkcji VFS |

## Pułapki

- **Ostrzeżenia na stderr.** Skrypty pisano dla starszych wersji; bpftrace 0.25 zgłasza
  `Return value discarded` przy `delete()`. Przy zapisie wyniku przekieruj stderr osobno
  (`2>ostrzezenia.txt`), żeby ostrzeżenia nie mieszały się z danymi.
- **Adresy zamiast nazw w `vfsstat.bt`.** Liczby wywołań są poprawne, ale klucze to adresy funkcji
  jądra. Nazwę ustalisz przez `sudo grep -i <adres bez 0x> /proc/kallsyms`, a zwykle wystarcza
  porównanie wielkości liczb między przebiegami.
- **Brak limitu czasu.** Bez `timeout -s INT` narzędzie działa do przerwania; `timeout` z domyślnym
  sygnałem TERM może przerwać przed wypisaniem map.
- **Obciążenie przy gorących sondach.** `opensnoop.bt`, `statsnoop.bt` i `biosnoop.bt` wypisują wiersz na
  każde zdarzenie; na zajętym serwerze to tysiące wierszy na sekundę. Ogranicz czas do kilku sekund
  albo skopiuj skrypt do `$TMPDIR` i dodaj filtr `/comm == "nazwa"/`.
- **Dane poufne.** Argumenty procesów (`execsnoop.bt`) i ścieżki plików (`opensnoop.bt`) mogą zawierać
  hasła podane w wierszu poleceń i nazwy plików klientów. Wyniki zapisuj w katalogu projektu, nie
  wklejaj ich w całości do raportu.
- **Skrypty są tylko do odczytu.** Nie edytuj plików w `/usr/sbin`; własną wersję kopiuj do `$TMPDIR`
  i uruchamiaj `sudo bpftrace $TMPDIR/kopia.bt`.

## Typowe zestawy do zleceń

| Zlecenie | Narzędzia |
|---|---|
| „Serwer zwalnia, procesor zajęty” | `runqlat.bt`, `runqlen.bt`, `pidpersec.bt`, `execsnoop.bt` |
| „Dysk jest wolny” | `biolatency.bt`, `biosnoop.bt`, `bitesize.bt`, porównanie z `iostat -x 1` |
| „Proces znika” | `oomkill.bt`, `killsnoop.bt`, potem `journalctl -k` i dziennik usługi |
| „Połączenia zrywają się albo są wolne” | `tcpretrans.bt`, `tcpdrop.bt`, `tcplife.bt`, `gethostlatency.bt` |
| „Kto łączy się z usługą” | `tcpaccept.bt` |
| „Brakuje pamięci” | `swapin.bt`, `oomkill.bt`, `free -h`, `vmstat 1` |

Każdy wynik zestaw z niezależnym źródłem (sekcja „Weryfikacja wyniku” w `SKILL.md`) i opisz w raporcie
czas obserwacji oraz to, co uznajesz za normę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bpftrace` · danaco-id-0252 · plik `references/narzedzia-pakietu-bt.md`

---
skill: sar
danaco-id: danaco-id-1202
program: sar
plik: references/raporty-i-interpretacja.md
temat: "Kolumny raportów sar (CPU, kolejka, PSI, pamięć, wymiana, dyski, sieć) i progi oceny wyników"
---

# Raporty `sar` i ich interpretacja

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz wynik `sar` (z historii albo na żywo) i trzeba ocenić, czy wartości
oznaczają problem: co znaczy kolumna, jakie są typowe wartości na danaco-nexus i danaco-kvm-gra2, które
wskaźniki łączyć, żeby wniosek był pewny.

## Spis treści

1. Procesor: `-u`, `-u ALL`, `-P ALL`
2. Kolejka, load average i PSI: `-q`, `-q ALL`
3. Pamięć i wymiana: `-r`, `-S`, `-W`, `-B`
4. Dyski: `-b`, `-d`
5. Sieć: `-n DEV`, `-n EDEV`
6. Łączenie wskaźników

## 1. Procesor

| Kolumna | Znaczenie | Uwagi |
|---|---|---|
| `%user` | kod użytkownika z normalnym priorytetem | usługi, bazy, kompilacja |
| `%nice` | kod użytkownika z obniżonym priorytetem (`nice` > 0) | na danaco-nexus zadania obliczeniowe; ustępują innym |
| `%system` | jądro | wysoki przy dużym ruchu sieciowym, wielu wątkach, `find` po wielkich drzewach |
| `%iowait` | CPU bezczynny, ale są oczekujące we/wy | mówi o dysku, nie o CPU; na 32 rdzeniach rozmywa się |
| `%steal` | czas zabrany przez hipernadzorcę | na serwerach fizycznych 0 |
| `%idle` | bezczynność | 100 minus suma pozostałych |
| `%irq`, `%soft` (`-u ALL`) | obsługa przerwań sprzętowych i programowych | `%soft` rośnie przy dużym ruchu sieciowym |
| `%guest`, `%gnice` | czas maszyn wirtualnych KVM | strefy środowisk na danaco-nexus |

`-P ALL` pokazuje każdy rdzeń. Jeden rdzeń na 100% przy niskiej średniej oznacza proces
jednowątkowy, którego nie przyspieszy więcej rdzeni.

## 2. Kolejka, load average i PSI

| Kolumna | Znaczenie |
|---|---|
| `runq-sz` | procesy gotowe do uruchomienia w chwili próbki |
| `plist-sz` | liczba zadań (procesów i wątków) w systemie |
| `ldavg-1`, `ldavg-5`, `ldavg-15` | load average z 1, 5 i 15 minut |
| `blocked` | zadania zablokowane na we/wy |
| `%scpu-10` | odsetek czasu, w którym choć jedno zadanie czekało na CPU (średnia 10 s) |
| `%sio-10`, `%fio-10` | czekanie na we/wy: część zadań (`s`) i wszystkie (`f`) |
| `%smem-10`, `%fmem-10` | czekanie na pamięć (odzyskiwanie stron) |

Load average w Linuksie liczy także procesy czekające na dysk (stan D). `ldavg-1` = 113 przy 32 CPU
(zmierzone 08.10.2026 o 14:40 na danaco-nexus) przy `%nice` ponad 90% to długa kolejka zadań
obliczeniowych; o tym, czy usługi cierpią, rozstrzyga PSI `%scpu` i czas odpowiedzi usług.
`%fmem` większe od zera oznacza, że wszystkie zadania stały, czekając na pamięć — to poważny sygnał.

## 3. Pamięć i wymiana

| Kolumna | Znaczenie | Uwagi |
|---|---|---|
| `kbmemfree` | pamięć zupełnie wolna | zwykle mała, bo Linux używa jej na pamięć podręczną |
| `kbavail` | pamięć dostępna dla nowych procesów bez wymiany | najważniejszy wskaźnik |
| `%memused` | odsetek pamięci zajętej | bez pamięci podręcznej |
| `kbcached`, `kbbuffers` | pamięć podręczna plików | oddawana na żądanie |
| `kbcommit`, `%commit` | pamięć zadeklarowana przez procesy | > 100% możliwe; ryzyko OOM przy pełnym wykorzystaniu |
| `kbdirty` | dane czekające na zapis | duże wartości przy intensywnym zapisie |
| `%swpused` (`-S`) | zajęta przestrzeń wymiany | sama zajętość nie jest problemem |
| `pswpin/s`, `pswpout/s` (`-W`) | strony wczytywane i wypychane | ciągłe `pswpout/s` > 0 oznacza brak pamięci |
| `majflt/s` (`-B`) | błędy stron wymagające odczytu z dysku | skoki przy uruchamianiu programów |
| `pgscank/s`, `pgscand/s` | skanowanie stron przez kswapd i bezpośrednie | `pgscand/s` > 0 długo: presja pamięci |

Na danaco-nexus (128 GiB RAM) typowe `%memused` to 7–33%, `kbcached` ponad 80 GB. Sam wysoki
`kbcached` jest zdrowy.

## 4. Dyski

`sar -b` daje sumy dla całego systemu (`tps`, `bread/s`, `bwrtn/s` w blokach 512 B). `sar -d -p`
daje urządzenia:

| Kolumna | Znaczenie |
|---|---|
| `tps` | żądania na sekundę |
| `rkB/s`, `wkB/s`, `dkB/s` | odczyt, zapis, discard (TRIM) w KiB/s |
| `areq-sz` | średni rozmiar żądania w KiB |
| `aqu-sz` | średnia długość kolejki |
| `await` | średni czas żądania w ms (kolejka i obsługa) |
| `%util` | odsetek czasu z co najmniej jednym żądaniem |

Na danaco-nexus są `nvme0n1`, `nvme1n1` (Samsung PM9A3 960 GB) i macierze programowe `md1`, `md2`,
`md3`, `md5` złożone z partycji obu dysków. Ruch macierzy `md5` liczy się drugi raz na dyskach
fizycznych, więc nie sumuj `md` z `nvme`. Macierz pokazuje, ile pracy zleciły systemy plików, a dyski
fizyczne — ile faktycznie wykonały (zapis RAID1 trafia na oba dyski).

NVMe obsługuje wiele żądań równolegle: `%util` 78% (`md5`, 08.10.2026 14:00) przy `await` 0,18 ms nie
jest nasyceniem. Sygnałem problemu jest rosnący `await` (dla NVMe kilka ms) i `aqu-sz` stale > 1.

## 5. Sieć

| Kolumna (`-n DEV`) | Znaczenie |
|---|---|
| `rxpck/s`, `txpck/s` | pakiety na sekundę |
| `rxkB/s`, `txkB/s` | przepływność w KiB/s |
| `%ifutil` | wykorzystanie łącza (gdy znana prędkość) |

`-n EDEV` dodaje `rxerr/s`, `txerr/s`, `coll/s`, `rxdrop/s`, `txdrop/s`, `rxfifo/s`. Interfejsy
fizyczne danaco-nexus to `enp6s0` i `enp7s0` (Intel I210, 1 Gb/s); `veth*` i `docker0` to sieci
kontenerów. Filtruj interfejsy w `sadf --iface=enp6s0` albo `grep`.

## 6. Łączenie wskaźników

| Objaw w zleceniu | Wskaźniki | Wniosek |
|---|---|---|
| „serwer wolny” | `%idle` niski + `runq-sz` > CPU + `%scpu` wysoki | brak CPU |
| „serwer wolny”, CPU wolny | `%iowait` > 5, `await` rośnie, `%sio` > 1 | dysk |
| „procesy giną” | `kbavail` bliskie 0, `pswpout/s`, `%fmem` | pamięć, sprawdź OOM w `journalctl -k` |
| „przerwy w sieci” | `rxdrop/s`, `rxerr/s` > 0 | interfejs lub przeciążenie |
| „noc była ciężka” | `%nice` wysoki, `%user` niski | zadania tła z obniżonym priorytetem — sprawdź, czy usługi odpowiadały |

Zawsze opieraj wniosek na dwóch niezależnych wskaźnikach i podawaj godzinę w UTC.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sar` · danaco-id-1202 · plik `references/raporty-i-interpretacja.md`

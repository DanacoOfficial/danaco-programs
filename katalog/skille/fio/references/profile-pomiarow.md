---
skill: fio
danaco-id: danaco-id-1257
program: fio
plik: references/profile-pomiarow.md
temat: "Profile pomiarów fio dla typowych obciążeń: sekwencyjny, losowy, mieszany, dziennik z fsync, kolejka, kilka klientów"
---

# Profile pomiarów fio

## Kiedy czytać ten plik

Czytaj, gdy trzeba dobrać parametry fio do rodzaju obciążenia (baza danych, dziennik transakcji, kopie
zapasowe, serwer plików) i nie wiesz, jaki rozmiar bloku, głębokość kolejki i liczbę zadań wybrać.

## Jak wybrać profil

Pytanie, na które odpowiada pomiar, określa wzorzec dostępu. Najpierw ustal, co aplikacja robi na
dysku, dopiero potem dobierz parametry; ten sam dysk ma zupełnie inne liczby dla bloku 4 KB losowego
i 1 MB sekwencyjnego.

| Obciążenie | Wzorzec | Blok | Kolejka | Zadania | Metryka decydująca |
|---|---|---|---|---|---|
| kopie zapasowe, kopiowanie dużych plików, wideo | `rw=read` / `write` | 1 MB | 4–8 | 1–2 | przepustowość (`bw`) |
| baza danych (odczyty indeksów) | `rw=randread` | 8 KB (PostgreSQL), 16 KB (MariaDB) | 16–32 | 4 | IOPS i opóźnienie p99 |
| baza danych (mieszane) | `rw=randrw --rwmixread=70` | 8 KB | 16 | 4 | IOPS, p99 zapisu |
| dziennik transakcji (WAL) | `rw=write --fsync=1` | 8 KB | 1 | 1 | opóźnienie `fsync`, p99 |
| serwer plików, strony WWW | `rw=randread` | 4–64 KB | 1–4 | 8+ | IOPS przy niskim opóźnieniu |
| najgorszy przypadek dla dysku | `rw=randrw` | 4 KB | 1 | 1 | opóźnienie jednego żądania |

## Gotowe zadania

Wszystkie poniższe działają na pliku; rozmiar i czas dopasuj do uzgodnionego okna pomiaru. Dla
rzeczywistego dysku użyj `direct=1`, a `size` większego niż pamięć podręczna.

### Przepustowość sekwencyjna

```ini
[global]
filename=plik.dat
size=1g
direct=1
ioengine=psync
bs=1m
runtime=10
time_based

[odczyt]
rw=read
stonewall

[zapis]
rw=write
```

`stonewall` rozdziela fazy: zapis czeka, aż odczyt się skończy. Bez niego obie fazy konkurują o dysk i
żadna liczba nie opisuje samego dysku.

### Losowy odczyt baz danych

```ini
[global]
filename=plik.dat
size=2g
direct=1
ioengine=io_uring
rw=randread
bs=8k
iodepth=16
numjobs=4
group_reporting
runtime=10
time_based

[baza]
```

`numjobs=4` z `group_reporting` daje jedną sumę dla czterech zadań. Głębokość kolejki mnoży się przez
liczbę zadań: tu 64 żądania jednocześnie.

### Dziennik z wymuszonym zapisem

```ini
[global]
filename=dziennik.dat
size=256m
direct=0
ioengine=psync
rw=write
bs=8k
fsync=1
runtime=10
time_based

[wal]
```

`fsync=1` wywołuje `fsync` po każdym zapisie, czyli tak, jak baza zatwierdza transakcję. Liczy się
opóźnienie `sync` w wyniku (pole `sync` w JSON), nie przepustowość.

### Opóźnienie jednego żądania

```ini
[global]
filename=plik.dat
size=1g
direct=1
ioengine=psync
rw=randread
bs=4k
iodepth=1
runtime=10
time_based

[qd1]
```

Pomiar przy kolejce 1 pokazuje czas, jaki widzi pojedyncze żądanie bez kolejkowania. To najlepszy
sposób porównania dwóch dysków pod kątem responsywności.

## Dobór parametrów

- **Rozmiar pliku.** Dla `direct=1` wystarczy kilka GB. Dla `direct=0` plik musi przekraczać pamięć
  podręczną, inaczej mierzysz RAM; na tym serwerze to ponad 100 GB, więc użyj `direct=1`.
- **Czas.** Dysk potrzebuje kilku sekund na ustalenie wydajności; dodaj `ramp_time=2`, który pomija
  początek pomiaru. Dyski flash po zapełnieniu bufora zapisu zwalniają — krótki pomiar tego nie pokaże.
- **Głębokość kolejki.** Zwiększaj `iodepth` 1, 2, 4, 8, 16, 32 i obserwuj IOPS oraz p99; punkt, w którym
  IOPS przestają rosnąć, a opóźnienie rośnie, to wydajność użyteczna.
- **Silnik.** `psync` dla głębokości 1; `io_uring` dla wyższych. `libaio` nie jest w tej wersji
  wkompilowany.
- **Dyski i macierz.** Dla macierzy mdadm (`/dev/md5`) pomiar na pliku w systemie plików obejmuje koszt
  systemu plików, co jest właściwe przy ocenie usług; pomiar na urządzeniu blokowym wymaga polecenia
  właściciela (zapis niszczy dane).

## Raportowanie

Podaj: profil (wzorzec, blok, kolejka, zadania), `direct`, rozmiar pliku, czas, silnik, wersję `fio-3.43`,
pory pomiaru, liczby (IOPS, `bw`, średnia i p99 opóźnienia) i stan obciążenia serwera w tym czasie.
Dwa pomiary porównuj tylko przy identycznych parametrach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fio` · danaco-id-1257 · plik `references/profile-pomiarow.md`

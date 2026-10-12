---
name: fio
description: "Mierzy wydajność dysków i systemów plików (fio 3.43): przepustowość, IOPS i opóźnienia dla odczytu i zapisu sekwencyjnego, losowego i mieszanego, z wynikiem w JSON, terse albo tekście i z plikami zadań. Używaj zawsze, gdy pada: benchmark dysku, ile IOPS daje dysk, jak szybki jest zapis, opóźnienie p99, porównaj dyski albo systemy plików, dobierz parametry bazy danych do dysku, test przed i po zmianie macierzy, także gdy użytkownik nie wymienia fio. Bieżące obciążenie dysków pokazują iostat i sar, a obciążenie procesora i pamięci stress-ng."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/fio), bez roota i bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1257
  program: fio
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "3.43"
---

# fio — pomiar wydajności dysków

fio generuje obciążenie wejścia-wyjścia według opisu zadania (silnik, wzorzec dostępu, rozmiar bloku,
głębokość kolejki, czas) i zwraca przepustowość, IOPS oraz rozkład opóźnień. Daje liczby, które
można porównać przed i po zmianie sprzętu, systemu plików albo ustawień, czego `dd` nie zapewnia:
`dd` mierzy jeden sekwencyjny strumień, a rzeczywiste obciążenie baz i usług jest losowe i równoległe.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/fio` → `diagnostyka/fio/bin/fio` |
| wersja | `fio-3.43`, zbudowany bez libaio |
| silniki | `psync`, `sync`, `vsync`, `pvsync`, `mmap`, `posixaio`, `io_uring` (lista: `fio --enghelp`) |
| system plików katalogu roboczego | ext4 na macierzy `/dev/md5` (`/danaco-nexus`), `O_DIRECT` działa |
| narzędzia obok | `fio2gnuplot`, `fiologparser.py`, `fio-genzipf` w `diagnostyka/fio/bin/` |

## Zasady bezpiecznego pomiaru na serwerze

- Mierz na **pliku** w `$TMPDIR` albo katalogu projektu, nigdy na urządzeniu blokowym (`/dev/md5`,
  `/dev/nvme*`) bez wyraźnego polecenia właściciela: zapis na urządzenie niszczy dane systemu plików.
  Odczyt z urządzenia jest bezpieczny, gdy dodasz `--readonly`.
- Serwer pracuje i ma kopie zapasowe: pomiary trzymaj krótkie (`--runtime` kilka sekund, `--size` od
  kilku do kilkuset MB), z `nice -n 10`, jeden pomiar naraz. Długie pomiary (minuty, gigabajty) uzgodnij
  z właścicielem i nie planuj ich w oknie kopii 21:50–04:00 UTC.
- Po pomiarze usuń plik testowy (`rm` z pełną ścieżką; w `$TMPDIR` kasuje od razu). Plik o rozmiarze
  `--size` zostaje po każdym zadaniu zapisu.
- Z `--direct=0` mierzysz pamięć podręczną systemu (serwer ma ponad 100 GB RAM): wynik 50 tys. IOPS
  na pliku 4 MB to prędkość pamięci, nie dysku. Do pomiaru dysku użyj `--direct=1` i pliku większego
  niż pamięć podręczna.

## Kiedy fio, a kiedy inny program

| Pytanie | Wybór |
|---|---|
| ile IOPS i jakie opóźnienia daje dysk albo plik | `fio` |
| co dysk robi teraz, kto go obciąża | `iostat`, `sar -d`, `pidstat -d` |
| czy dysk jest zdrowy | `smartctl`, `nvme smart-log` |
| obciążenie procesora, pamięci, wielu podsystemów naraz | `stress-ng` |
| szybkie przybliżenie przepustowości jednego strumienia | `dd`, ale bez wniosków o IOPS |

## Najczęstsze polecenia

```bash
fio --name=zapis --filename=plik.dat --size=64m --rw=write --bs=1m --ioengine=psync --direct=1
fio --name=odczyt --filename=plik.dat --size=64m --rw=randread --bs=4k --iodepth=16 --ioengine=io_uring --direct=1 --runtime=5 --time_based
fio --name=mieszany --filename=plik.dat --size=64m --rw=randrw --rwmixread=70 --bs=4k --runtime=5 --time_based --output-format=json --output=wynik.json
```

Opcje zadania (`--name`, `--filename`, `--size`, `--rw`, `--bs`, `--iodepth`, `--ioengine`,
`--direct`, `--runtime`, `--time_based`, `--numjobs`, `--rwmixread`) opisuje `fio --cmdhelp=all`, a
opcje wywołania (`--output-format`, `--output`, `--readonly`, `--parse-only`, `--minimal`) `fio --help`.
Wiele zadań w jednym pliku opisuje format INI (sekcja `[global]` plus sekcje zadań).

## Przepisy

### Zapis sekwencyjny do pliku i odczyt wyniku z JSON

```bash przepis
fio --name=zapis --filename=plik.dat --size=4m --rw=write --bs=64k --ioengine=psync --direct=0 --output-format=json --output=zapis.json
python3 -c "import json; j = json.load(open('zapis.json'))['jobs'][0]; print('bajty', j['write']['io_bytes'], 'blad', j['error'])"
# oczekiwane: bajty 4194304 blad 0
# opcja-spoza-pomocy: --name — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --filename — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --size — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --rw — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --bs — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --ioengine — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --direct — opcja zadania, opis w fio --cmdhelp=all
```

Plik `plik.dat` powstaje przy pierwszym zapisie i ma dokładnie `--size` bajtów. Pole `error` równe 0
oznacza, że zadanie zakończyło się bez błędu wejścia-wyjścia.

### Losowy odczyt 4 KB z ograniczeniem czasu: IOPS i opóźnienie p99

```bash przepis
fio --name=przygotuj --filename=plik.dat --size=4m --rw=write --bs=1m --ioengine=psync --output=/dev/null
fio --name=odczyt --filename=plik.dat --size=4m --rw=randread --bs=4k --ioengine=psync --runtime=1 --time_based --output-format=json --output=odczyt.json
python3 -c "
import json
r = json.load(open('odczyt.json'))['jobs'][0]['read']
print('iops>0', r['iops'] > 0, 'p99>0', r['clat_ns']['percentile']['99.000000'] > 0)"
# oczekiwane: iops>0 True p99>0 True
# opcja-spoza-pomocy: --name — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --filename — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --size — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --rw — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --bs — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --ioengine — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --runtime — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --time_based — opcja zadania, opis w fio --cmdhelp=all
```

`--time_based` powtarza wzorzec do upływu `--runtime`, nawet gdy plik jest mały. Opóźnienia w JSON są w
nanosekundach (`clat_ns`), a przepustowość `bw` w KiB/s.

### Mieszany odczyt i zapis 70/30 oraz plik zadania z dwiema sekcjami

```bash przepis
cat > zadanie.fio <<'E'
[global]
filename=plik.dat
size=4m
ioengine=psync
direct=0
bs=4k

[czytelnik]
rw=randread

[pisarz]
rw=randwrite
E
fio zadanie.fio --output-format=json --output=zadanie.json
python3 -c "
import json
for j in json.load(open('zadanie.json'))['jobs']:
    print(j['jobname'], j['read']['io_bytes'], j['write']['io_bytes'])"
# oczekiwane: czytelnik 4194304 0
# oczekiwane: pisarz 0 4194304
```

Sekcje zadań w pliku INI uruchamiają się równolegle, chyba że dodasz `stonewall` (następne zadanie
czeka na koniec poprzedniego). Wspólne ustawienia stoją w `[global]`.

### Silnik io_uring jest dostępny, a pomiar z kolejką działa

```bash przepis
fio --enghelp | grep -x -E '\s*io_uring'
fio --name=kolejka --filename=plik.dat --size=4m --rw=randread --bs=4k --ioengine=io_uring --iodepth=8 --direct=0 --runtime=1 --time_based --output-format=json --output=uring.json
python3 -c "import json; print('engine', json.load(open('uring.json'))['jobs'][0]['job options']['ioengine'])"
# oczekiwane: io_uring
# oczekiwane: engine io_uring
# opcja-spoza-pomocy: --name — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --filename — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --size — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --rw — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --bs — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --ioengine — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --iodepth — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --direct — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --runtime — opcja zadania, opis w fio --cmdhelp=all
# opcja-spoza-pomocy: --time_based — opcja zadania, opis w fio --cmdhelp=all
```

`--iodepth` ma sens tylko dla silników asynchronicznych (`io_uring`, `posixaio`); silniki `psync` i `sync`
zawsze mają głębokość 1.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ogromne IOPS na małym pliku | `--direct=0`: obsługa z pamięci podręcznej | `--direct=1` i plik większy niż pamięć podręczna |
| `engine libaio not loadable` | ta wersja jest zbudowana bez libaio | `--ioengine=io_uring` albo `psync` |
| zadanie nie kończy się | brak `--runtime` przy dużym `--size`, albo `--time_based` bez `--runtime` | zawsze podaj oba razem |
| plik `jobname.0.0` w katalogu bieżącym | brak `--filename` | podaj `--filename` w `$TMPDIR` |
| `fio: pid=...: failed to open` przy `--direct=1` | system plików bez `O_DIRECT` (np. tmpfs) | `--direct=0` albo inny katalog |
| różne wyniki z powtórzeń | zimna i ciepła pamięć podręczna, obciążenie innych usług | powtórz 3 razy, podaj medianę i porę |
| osobny blok wyników dla każdego zadania z `numjobs` | domyślnie wyniki zadań nie są sumowane | `--group_reporting` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/profile-pomiarow.md](references/profile-pomiarow.md) | gdy dobierasz profil do rodzaju obciążenia: baza danych, dziennik, kopie zapasowe, serwer plików |
| [references/odczyt-wynikow.md](references/odczyt-wynikow.md) | gdy czytasz JSON, terse albo porównujesz dwa pomiary i raportujesz opóźnienia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fio` · danaco-id-1257 · plik `SKILL.md`

---
skill: fio
danaco-id: danaco-id-1257
program: fio
plik: references/odczyt-wynikow.md
temat: "Odczyt wyników fio: pola JSON, jednostki, opóźnienia i percentyle, format terse, porównanie dwóch pomiarów"
---

# Odczyt wyników fio

## Kiedy czytać ten plik

Czytaj, gdy masz wynik fio (tekst, JSON albo terse) i trzeba wyciągnąć z niego liczby do raportu,
sprawdzić jednostki albo porównać dwa pomiary tym samym skryptem.

## Układ JSON

`--output-format=json --output=wynik.json` zapisuje dokument z kluczami najwyższego poziomu `fio version`,
`timestamp`, `time`, `jobs` i `disk_util`. Wynik każdego zadania jest elementem listy `jobs`.

| Pole | Znaczenie | Jednostka |
|---|---|---|
| `jobname` | nazwa z `--name` | — |
| `error` | kod błędu zadania, 0 = bez błędu | — |
| `job options` | parametry zadania w postaci tekstowej, dowód wykonanego profilu | — |
| `read`, `write`, `trim` | wyniki dla kierunku | — |
| `read.io_bytes` | liczba przesłanych bajtów | bajty |
| `read.bw`, `read.bw_bytes` | przepustowość | KiB/s, B/s |
| `read.iops` | operacje na sekundę | 1/s |
| `read.runtime` | czas pomiaru | ms |
| `read.slat_ns` | czas wysłania żądania (`mean`, `min`, `max`, `stddev`) | ns |
| `read.clat_ns` | czas od wysłania do ukończenia, z `percentile` | ns |
| `read.lat_ns` | całkowite opóźnienie (slat + clat) | ns |
| `sync` | wyniki `fsync` przy `--fsync` | ns |
| `usr_cpu`, `sys_cpu` | zużycie procesora przez zadanie | % |
| `latency_ns`, `latency_us`, `latency_ms` | histogram opóźnień w przedziałach | % żądań |
| `disk_util` | wykorzystanie urządzeń w czasie pomiaru | % |

Percentyle leżą w `clat_ns.percentile` pod kluczami tekstowymi: `"50.000000"`, `"90.000000"`,
`"99.000000"`, `"99.900000"`, `"99.990000"`. Klucz jest tekstem z sześcioma miejscami po przecinku.

## Wyciągnięcie liczb

```bash
fio --name=a --filename=plik.dat --size=4m --rw=randread --bs=4k --runtime=2 --time_based --output-format=json --output=a.json
python3 -c "
import json
j = json.load(open('a.json'))['jobs'][0]['read']
print('iops', round(j['iops']), 'MiB/s', round(j['bw'] / 1024, 1))
print('lat sred us', round(j['lat_ns']['mean'] / 1000, 1), 'p99 us', j['clat_ns']['percentile']['99.000000'] / 1000)"
```

Przy `--numjobs` bez `--group_reporting` lista `jobs` ma po jednym elemencie na zadanie — sumuj
przepustowości i IOPS sam albo dodaj `--group_reporting`.

## Format terse

`--output-format=terse` (z `--terse-version=3`) daje jeden wiersz na zadanie, pola oddzielone średnikami.
Pola 1–2 to wersje (`3;fio-3.43`), potem nazwa zadania, numer grupy, kod błędu i kolejno dla odczytu:
ilość w KiB, przepustowość w KiB/s, IOPS, czas w ms; za nimi opóźnienia i percentyle w postaci
`99.000000%=wartość`. Układ jest stały dla danej wersji terse, ale dłuższy od JSON i trudniejszy do
utrzymania — do skryptów używaj JSON, terse tylko do wklejenia w arkusz.

## Jak czytać opóźnienia

- **Średnia ukrywa ogon.** Dla usług liczy się p99 i p99,9: 1% żądań wolnych o rząd wielkości jest
  widoczny dla użytkowników, a średnia tego nie pokaże.
- **slat** jest narzutem po stronie programu, **clat** czasem dysku i kolejki. Duży clat przy kolejce 1
  to wolne urządzenie, a duży clat przy kolejce 32 to kolejkowanie — porównuj przy tej samej kolejce.
- **Rozkład wielomodalny** (p50 = 20 µs, p99 = 2 ms) oznacza dwie ścieżki: trafienie w pamięć
  podręczną i dostęp do nośnika. Sprawdź `direct`.

## Porównanie dwóch pomiarów

Porównanie ma sens, gdy `job options` są identyczne poza tym, co badasz. Zapisz oba wyniki w JSON i
wypisz tabelę:

```bash
python3 -c "
import json, sys
for plik in sys.argv[1:]:
    j = json.load(open(plik))['jobs'][0]['read']
    print(plik, round(j['iops']), round(j['clat_ns']['percentile']['99.000000'] / 1000, 1))" przed.json po.json
```

Zmiana mniejsza niż 5% mieści się w rozrzucie między powtórzeniami; powtórz pomiar 3 razy i porównaj
mediany. Podaj w raporcie obciążenie serwera w czasie pomiaru (`uptime`).

## Dzienniki szczegółowe

`--write_lat_log=nazwa` i `--write_bw_log=nazwa` zapisują opóźnienie i przepustowość w czasie
(`nazwa_lat.1.log`, `nazwa_bw.1.log`; kolumny: czas w ms, wartość, kierunek, rozmiar bloku). Skrypty
`fiologparser.py` i `fio2gnuplot` z `diagnostyka/fio/bin/` zamieniają je w statystyki i wykresy.
Dzienniki zapisuj w `$TMPDIR`, bo rosną z czasem pomiaru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fio` · danaco-id-1257 · plik `references/odczyt-wynikow.md`

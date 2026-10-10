---
name: mlr
description: "Miller 6.16.0 (mlr) przetwarza dane rekordowe CSV, TSV, JSON, JSON Lines, NIDX, PPRINT i Markdown: filtruje (filter), dodaje pola wyliczane (put), liczy agregaty per grupa (stats1, count-distinct, top), sortuje, złącza pliki po kluczu (join, także niedopasowane rekordy), przestawia long i wide (reshape), uzupełnia braki (fill-down), liczy sumy narastające (step), dzieli plik na części (split) i konwertuje formaty. Sięgaj po ten skill, gdy trzeba przefiltrować lub zsumować CSV z wiersza poleceń, wczytać CSV z polskiego Excela (średnik, przecinek dziesiętny), złączyć dwie tabele, porównać dwie listy, zamienić CSV na JSON lub Markdown. Duże dane i SQL to duckdb, statystyki i walidacja dużych CSV to qsv, zagnieżdżony JSON to jq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0152
  program: mlr
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "6.16.0"
---

# mlr (Miller 6)

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mlr` → `/danaco-nexus/danaco-programs/bin/mlr` (skrypt ustawiający `LD_LIBRARY_PATH`) → `/danaco-nexus/danaco-programs/kod/miller/program/usr/bin/mlr` |
| wersja | Miller 6.16.0 (Go); składnia Millera 5 z sieci różni się w szczegółach typów i `nest` |
| pomoc | `mlr --help` jest szczątkowe; flagi formatów: `mlr help flags`, czasowniki: `mlr help list-verbs`, `mlr CZASOWNIK --help`, funkcje: `mlr help function NAZWA` |

Formaty: `--icsv --ojson`, skróty `--c2p` (CSV → tabela), `--c2j`, `--c2l` (JSON Lines), `--c2m`
(Markdown), `--csv`, `--tsv`. Czasowniki łączy się słowem `then`. Plik `-f` w `join` jest wczytywany
do pamięci — podawaj tam mniejszą tabelę.

Kiedy co innego: miliony wierszy, wiele złączeń, SQL — `duckdb` (1 mln wierszy GROUP BY: 0,06 s
i 74 MB, `mlr stats1` 0,52 s i 444 MB); szybkie statystyki, indeks, walidacja — `qsv`; JSON
zagnieżdżony — `jq`; arkusz XLSX — najpierw eksport do CSV.

## Typy wartości — źródło większości błędów

Miller sam rozpoznaje liczby w danych. Co z tego wynika (sprawdzone):

- `45,20` to napis. Porównanie `$netto > 500` z napisem nie jest liczbowe, a suma go pomija.
- `sub()` działa tylko na napisach i zwraca napis: na polu, które już jest liczbą (`600`), daje
  `(error)`, a `"45.20"` z jego wyniku nie jest liczbą. `stats1` pomija jedno i drugie bez ostrzeżenia.
  Zamieniaj przecinek przez `float(sub(string($netto), ",", "."))`.
- `007`, `08` zostają napisami (zera wiodące), ale `$kod + 1` daje `(error)`.
- `0x1F` i `1e3` są liczbami: CSV na wyjściu zachowuje zapis, ale JSON dostaje `31` i `1000`.
  Identyfikatory przy konwersji do JSON czytaj z `-S` (`--infer-none`, wszystko jako napisy).
- `sort -f` i `-r` sortują tekstowo (`10000` przed `9500`), liczbowo `-nf` i `-nr`.
- Sumy zmiennoprzecinkowe dają `99.94999999999999` — formatuj `--ofmt '%.2f'` albo `fmtnum($x, "%.2f")`.

## Przepisy

### CSV z polskiego Excela: średnik i przecinek dziesiętny

```bash przepis
printf 'region;netto\nMazowsze;45,20\nŚląsk;600\n' > pl.csv
# opcja-spoza-pomocy: --icsv — mlr help flags
# opcja-spoza-pomocy: --ifs — mlr help flags
# opcja-spoza-pomocy: --ocsv — mlr help flags
mlr --icsv --ifs ';' --ocsv put '$x = sub($netto, ",", ".")' then stats1 -a sum -f x pl.csv | tail -1
mlr --icsv --ifs ';' --ocsv put '$netto = float(sub(string($netto), ",", "."))' then stats1 -a sum -f netto pl.csv | tail -1
# oczekiwane: 0
# oczekiwane: 645.2
```

Pierwsze wywołanie daje sumę 0 bez komunikatu: wynik `sub()` jest napisem, a `600` zamienia się
w `(error)` — `stats1` pomija oba. Dlatego `float(…)` i `string(…)` są obowiązkowe. Do Excela
z powrotem: `--ocsv --ofs ';'`. `--fs` zmieniłoby separator także na wyjściu.

### Pole wyliczane, agregat per grupa, ranking

```bash przepis
printf 'region,ilosc,cena\nMazowsze,3,19.99\nŚląsk,5,19.99\nMazowsze,2,35\n' > s.csv
# opcja-spoza-pomocy: --c2p — mlr help flags
# opcja-spoza-pomocy: --ofmt — mlr help flags
mlr --c2p --ofmt '%.2f' put '$wartosc = $ilosc * $cena' then stats1 -a count,sum -f wartosc -g region then sort -nr wartosc_sum s.csv
# oczekiwane: Mazowsze 2             129.97
```

Polskie nagłówki i wartości są poprawnie wyrównane w tabeli. Nazwy pól ze spacją lub polskimi
literami w wyrażeniach pisz jako `${nazwa pola}`.

### Złączenie i kontrola niedopasowanych rekordów

```bash przepis
printf 'sku,nazwa\nA1,Kubek\nB2,Talerz\nC3,Miska\n' > sklep.csv
printf 'sku,stan\nA1,10\nC3,0\nD4,5\n' > magazyn.csv
mlr --csv join -j sku -f magazyn.csv sklep.csv | tail -n +2 | paste -sd' '
# opcja-spoza-pomocy: --np — mlr join --help
# opcja-spoza-pomocy: --ur — mlr join --help
# opcja-spoza-pomocy: --ul — mlr join --help
mlr --csv join --np --ur -j sku -f magazyn.csv sklep.csv | tail -1
mlr --csv join --np --ul -j sku -f magazyn.csv sklep.csv | tail -1
# oczekiwane: A1,10,Kubek C3,0,Miska
# oczekiwane: B2,Talerz
# oczekiwane: D4,5
```

Domyślny `join` jest wewnętrzny — rekordy bez pary znikają bez ostrzeżenia. `--ul` to plik z `-f`,
`--ur` wejście główne; do pełnego wyniku dodaj `--ul --ur` i `then unsparsify`.

### Identyfikatory przy konwersji do JSON

```bash przepis
printf 'id,kod,hex\n1,007,0x1F\n' > id.csv
mlr --c2j cat id.csv | tr -d ' \n'; echo
mlr -S --c2j cat id.csv | tr -d ' \n'; echo
# opcja-spoza-pomocy: --c2j — mlr help flags
# oczekiwane: [{"id":1,"kod":"007","hex":31}]
# oczekiwane: [{"id":"1","kod":"007","hex":"0x1F"}]
```

### Puste komórki pod nagłówkiem grupy, suma narastająca

```bash przepis
printf 'region,wartosc\nMazowsze,10\n,12\nŚląsk,7\n,9\n' > b.csv
mlr --csv fill-down -f region then step -a rsum -f wartosc b.csv | tail -1
mlr --csv fill-down -a -f region b.csv | sed -n 3p
# oczekiwane: Śląsk,9,38
# oczekiwane: ,12
```

`fill-down -a` uzupełnia tylko pola nieobecne, a pusta komórka CSV jest obecna — dlatego drugie
wywołanie nic nie zmienia. `step` liczy w kolejności rekordów: sortuj wcześniej.

### CSV bez nagłówka, logi ze znacznikiem czasu, wyjście Markdown

```bash przepis
printf '1790683891,GET,200,12\n1790683895,POST,400,3\n' > log.csv
# opcja-spoza-pomocy: --implicit-csv-header — mlr help flags
# opcja-spoza-pomocy: --c2m — mlr help flags
mlr --c2m --implicit-csv-header label czas,metoda,status,ms then sec2gmt czas then head -n 1 log.csv
# oczekiwane: | czas | metoda | status | ms |
# oczekiwane: | 2026-09-29T12:11:31Z | GET | 200 | 12 |
```

### Podział na pliki per grupa

```bash przepis
printf 'region,v\nŚląsk,1\nMazowsze,2\n' > r.csv
mkdir czesci && cd czesci && mlr --csv split -g region ../r.csv && ls | sort | paste -sd' '
# oczekiwane: split_%C5%9Al%C4%85sk.csv split_Mazowsze.csv
```

Polskie znaki w nazwach plików są kodowane procentowo — przed wysyłką zmień nazwy albo dziel po
polu bez znaków diakrytycznych.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cały wiersz w jednej kolumnie | CSV ze średnikiem | `--ifs ';'` |
| średniki w tabeli wyjściowej | `--fs` zmienia też wyjście | `--ifs` |
| suma za mała, bez błędu | `(error)` z `sub()` na liczbie albo kwoty z przecinkiem | `float(sub(string($x), ",", "."))`, kontrola `summary` |
| `9500` po `10000` | sortowanie tekstowe | `-nf` / `-nr` |
| `0x1F` → `31`, `1e3` → `1000` w JSON | wnioskowanie typów | `-S` |
| rekordy zniknęły po `join` | złączenie wewnętrzne | `--np --ul --ur` do kontroli |
| `mlr: mlr: CSV header/data length mismatch` | wiersze o różnej liczbie pól | `--allow-ragged-csv-input` albo naprawa źródła |
| plik źródłowy nadpisany | `-I` edytuje w miejscu | kopia albo git przed `-I` |
| nazwy dni po angielsku | `strftime` bez lokalizacji | mapa nazw w DSL |
| GB pamięci przy `sort` na dużym pliku | Miller trzyma rekordy w RAM | `--records-per-batch 100` albo `duckdb` |

Pierwsza kontrola nieznanego pliku: `mlr --icsv --opprint summary plik.csv` (typy, braki, zakresy);
kodowanie Windows-1250 z Excela przekoduj wcześniej `iconv -f WINDOWS-1250 -t UTF-8`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mlr` · danaco-id-0152 · plik `SKILL.md`

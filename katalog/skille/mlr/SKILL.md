---
name: mlr
description: "Miller (mlr 6.16.0) — przetwarzanie danych rekordowych CSV, TSV, JSON/JSON Lines, DKVP, NIDX, XTAB, PPRINT i Markdown jednym poleceniem: filtr, pola wyliczane (DSL put), agregacje grupowane (stats1: sumy, średnie, percentyle), sortowanie, złączenia (także lewe/prawe), reshape long/wide, rozbijanie list (nest), wypełnianie braków, sumy narastające (step), podsumowanie kolumn (summary), podział na pliki (split), edycja w miejscu (-I), pliki .gz. Użyj, gdy pada „przefiltruj/zsumuj CSV z wiersza poleceń”, „CSV z polskiego Excela (średnik, przecinek dziesiętny)”, „złącz dwie tabele po kolumnie”, „suma sprzedaży per region”, „CSV na JSON/Markdown”, „podziel plik na osobne CSV per klient”. Duże dane i SQL → duckdb; JSON zagnieżdżony → jq; YAML/TOML → yq; statystyka zaawansowana → R/Python."
license: >
  Miller (`mlr`) — BSD-2-Clause. Licencja w pełni permisywna, bez ograniczeń użycia komercyjnego.
---

# mlr (Miller) — CSV, TSV i JSON jako rekordy

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Miller czyta każdy wiersz jako **rekord** (mapa nazwa kolumny → wartość), a nie linię tekstu. Dzięki temu
„dodaj kolumnę”, „zsumuj per grupa”, „złącz z drugą tabelą” to pojedyncze czasowniki (`put`, `stats1`,
`join`) łączone w potok słowem `then`. Format wejścia i wyjścia ustawia się niezależnie (`--icsv --ojson`,
skróty `--c2j`, `--c2p`…), więc Miller jest też konwerterem formatów tabelarycznych. Rozumie nagłówki
z polskimi znakami i poprawnie wyrównuje je w tabelach PPRINT (sprawdzone: „Małopolska”, „Śląsk”).

Kiedy sięgać:
- szybkie czyszczenie i przekształcanie eksportów CSV (sklep, księgowość, CRM, logi) bez pisania skryptu;
- agregaty per grupa, rankingi, sumy narastające, rozkłady;
- złączenia dwóch plików po kluczu, porównanie list (co jest w jednym, a nie ma w drugim);
- konwersja CSV ↔ JSON/JSONL ↔ TSV ↔ Markdown (tabela do dokumentacji).

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Dlaczego (sprawdzone 29.09.2026) |
|---|---|---|
| duże pliki, SQL, wiele złączeń | `duckdb` (skill `duckdb`) | 1 mln wierszy: `duckdb` GROUP BY 0,06 s / 74 MB, `mlr stats1` 0,52 s / 444 MB |
| JSON zagnieżdżony, API | `jq` (skill `jq`) | Miller spłaszcza struktury (`flatten`) |
| YAML, TOML, XML | `yq` (skill `yq`) | — |
| szybkie statystyki kolumn, indeksowanie CSV | `qsv` (skill `qsv`) | — |
| regresja, testy statystyczne, wykresy | R / Python (`pandas`) | Miller przygotowuje dane |
| arkusz XLSX | najpierw eksport do CSV (`soffice --convert-to csv`, `duckdb` z rozszerzeniem excel) | Miller nie czyta XLSX |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/mlr` (pakiet `miller`), `mlr --version` → `mlr 6.16.0` |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/dane.json`, `"polecenie": "mlr"`, dział `dane` |
| Wywołanie z rejestru | `mlr --icsv --ojson filter '$netto > 500' f.csv` |
| Pomoc | `mlr help topics`, `mlr help list-verbs` (70 czasowników), `mlr CZASOWNIK --help`, `mlr help function NAZWA`, `mlr help format-conversion-keystroke-saver-flags` |
| Materiały skilla | `references/separatory-i-funkcje-dsl.md` — polskie CSV z Excela (`--ifs`/`--ofs`, przecinek dziesiętny), `top`, `unsparsify`, `having-fields`, funkcje tekstowe DSL, `--from` |

## 3. Pliki tymczasowe i cache

Miller nie ma cache ani plików tymczasowych. Pisze na stdout albo — z `-I` — nadpisuje pliki wejściowe
w miejscu (bez kopii!). `split` tworzy pliki w bieżącym katalogu. Wyniki pośrednie i próby trzymaj
w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`; przed `-I` na ważnym pliku zrób kopię albo pracuj pod gitem.

## 4. Przegląd opcji i czasowników

Formaty: `--icsv/--itsv/--ijson/--ijsonl/--inidx/--ixtab/--ipprint/--imd`, wyjście `--ocsv … --opprint
--oxtab --omd --ojsonl`; oba naraz: `--csv`, `--tsv`, `--json`; skróty `--c2p`, `--c2j`, `--c2t`, `--c2m`,
`--t2c`, `--j2c`, `--l2c`… (`mlr help format-conversion-keystroke-saver-flags`).

| Opcja globalna | Znaczenie |
|---|---|
| `--ifs`, `--ofs`, `--fs` | separator pól wejścia / wyjścia / obu (`';'`, `semicolon`, `tab`) |
| `--implicit-csv-header`, `--headerless-csv-output`, `--allow-ragged-csv-input` | CSV bez nagłówka, wyjście bez nagłówka, wiersze o różnej liczbie pól |
| `--ofmt %.2f` | format liczb zmiennoprzecinkowych na wyjściu |
| `--from PLIK` | wejście przed czasownikiem (wygodne przy długich potokach) |
| `-I` | edycja pliku w miejscu |
| `--gzin`, `--bz2in`, `--zin`, `--prepipe 'polecenie'` | wejście skompresowane (`.gz` rozpoznawane też po rozszerzeniu) |
| `--records-per-batch N` | mniejsze partie = mniej pamięci (przepis 15) |
| `--load plik.mlr` | skrypt DSL z pliku |

| Czasownik | Do czego |
|---|---|
| `cat`, `head -n N [-g pole]`, `tail`, `cut -f a,b` / `cut -x -f …`, `rename`, `reorder` | wybór i kolejność |
| `filter 'wyrażenie'`, `put '$x = …'` (DSL), `having-fields`, `grep` | warunki i pola wyliczane |
| `sort -f` (tekst rosnąco), `-r` (tekst malejąco), `-nf`/`-nr` (liczby), wiele kluczy | sortowanie |
| `stats1 -a count,sum,mean,min,max,p50,p90,… -f pole -g grupa`, `stats2`, `count`, `count-distinct`, `uniq`, `top`, `histogram`, `summary` | agregacje |
| `join -j klucz -f lewy.csv [--np --ul --ur]` | złączenia |
| `reshape -i … -o klucz,wartosc` / `-s klucz,wartosc` | long ↔ wide |
| `nest`, `flatten`/`unflatten`, `unsparsify`, `fill-down`, `fill-empty`, `sec2gmt`, `split`, `step`, `case`, `format-values`, `template`, `tee` | przekształcenia specjalne |

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `mkdir -p "$TMPDIR/mlr-proba" && cd "$TMPDIR/mlr-proba"`.

```bash
cat > sprzedaz.csv <<'EOF'
data,region,produkt,ilosc,cena
2026-09-01,Mazowsze,Kubek,3,19.99
2026-09-01,Małopolska,Talerz,1,35.00
2026-09-02,Mazowsze,Talerz,2,35.00
2026-09-03,Śląsk,Kubek,5,19.99
2026-09-03,Mazowsze,Miska,1,24.50
2026-09-04,Małopolska,Kubek,2,19.99
EOF
printf 'region;kierownik;prowizja\nMazowsze;Nowak;2,5\nMałopolska;Kowalska;3,0\nPomorze;Zieliński;1,5\n' > regiony_pl.csv
```

### Przepis 1. Podgląd i profil nieznanego pliku

```bash
mlr --c2p cat sprzedaz.csv          # tabela wyrównana, polskie znaki poprawnie
mlr --icsv --opprint summary -a field_type,count,null_count,distinct_count,min,max,mean sprzedaz.csv
# field_name field_type count null_count distinct_count mean               min        max
# ilosc      int        6     0          4              2.3333333333333335 1          5
# cena       float      6     0          3              25.745             19.99      35
mlr --icsv --oxtab head -n 1 sprzedaz.csv    # jeden rekord pionowo: data 2026-09-01 / region Mazowsze …
```

`summary` od razu pokazuje typy (int/float/string), braki i zakresy — pierwsza kontrola jakości eksportu.

### Przepis 2. Pola wyliczane, agregacja per grupa, ranking

```bash
mlr --c2p --ofmt '%.2f' put '$wartosc = $ilosc * $cena' \
  then stats1 -a count,sum,mean -f wartosc -g region then sort -nr wartosc_sum sprzedaz.csv
# region     wartosc_count wartosc_sum wartosc_mean
# Mazowsze   3             154.47      51.49
# Śląsk      1             99.95       99.95
# Małopolska 2             74.98       37.49
```

Bez `--ofmt` sumy wychodzą jako `99.94999999999999` (arytmetyka zmiennoprzecinkowa). Formatuj na końcu:
`--ofmt` dla wszystkich liczb albo `fmtnum($x, "%.2f")` dla wybranego pola.

### Przepis 3. CSV z polskiego Excela: średnik i przecinek dziesiętny

```bash
mlr --icsv --ifs ';' --opprint cat regiony_pl.csv       # prowizja: 2,5 — jako TEKST
mlr --icsv --ifs ';' --ocsv put '$prowizja = float(sub($prowizja, ",", "."))' regiony_pl.csv > regiony.csv
mlr --icsv --ojson head -n 1 regiony.csv                  # "prowizja": 2.5 — liczba
mlr --icsv --ocsv --ofs ';' put '$cena = sub(string($cena), "\.", ",")' sprzedaz.csv   # z powrotem do Excela
```

`--ifs` dotyczy tylko wejścia — przy `--fs` separator zmieniłby się też na wyjściu (szczegóły
w `references/separatory-i-funkcje-dsl.md`). Liczby z przecinkiem trzeba zamienić, zanim cokolwiek zsumujesz.

### Przepis 4. Złączenia: wewnętrzne, niedopasowane, lewe

```bash
mlr --icsv --opprint join -j region -f regiony.csv sprzedaz.csv | head -3
# region     kierownik prowizja data       produkt ilosc cena
# Mazowsze   Nowak     2.5      2026-09-01 Kubek   3     19.99
mlr --icsv --opprint join --np --ul --ur -j region -f regiony.csv sprzedaz.csv
# 2026-09-03 Śląsk  Kubek 5 19.99      ← sprzedaż bez regionu w słowniku
# Pomorze    Zieliński 1.5             ← region bez sprzedaży
mlr --icsv --opprint join --ul -j region -f regiony.csv then unsparsify sprzedaz.csv | tail -1
# Pomorze    Zieliński 1.5      -          -       -     -
```

Domyślnie `join` to złączenie **wewnętrzne** — rekordy bez pary znikają bez ostrzeżenia (tu sprzedaż
w „Śląsku”). `--np --ul --ur` wypisuje tylko niedopasowane (świetne do kontroli słowników), `--ul`/`--ur`
dokłada je do wyniku, a `unsparsify` wyrównuje brakujące kolumny. Plik z `-f` jest wczytywany do pamięci —
podawaj tam mniejszą tabelę.

### Przepis 5. Sumy narastające, różnice, poprzednia wartość

```bash
mlr --c2p --ofmt '%.2f' put '$wartosc = $ilosc * $cena' then step -a shift,delta,rsum -f wartosc \
  then cut -f data,wartosc,wartosc_shift,wartosc_delta,wartosc_rsum sprzedaz.csv
# data       wartosc wartosc_shift wartosc_delta wartosc_rsum
# 2026-09-01 59.97   -             0             59.97
# 2026-09-01 35.00   59.97         -24.97        94.97 …
```

`step` działa w kolejności rekordów — posortuj wcześniej (`sort -f data`); z `-g klient` liczy osobno
dla każdej grupy. Inne kroki (`mlr step --help`): `counter`, `ratio`, `shift_lead` (następna wartość),
`ewma` (średnia wykładnicza, `-d 0.1`), `slwin_2_2` (średnia w oknie ±2 rekordy).

### Przepis 6. Najlepsze w grupie, liczności, rozkłady

```bash
mlr --c2p top -n 1 -f ilosc -g produkt -a sprzedaz.csv            # cały rekord z max ilością per produkt
mlr --c2p count-distinct -f produkt then sort -nr count sprzedaz.csv   # Kubek 3, Talerz 2, Miska 1
mlr --c2p uniq -g region -c sprzedaz.csv                           # liczba rekordów per region
mlr --icsv --opprint histogram -f ilosc --lo 0 --hi 10 --nbins 5 sprzedaz.csv
```

### Przepis 7. Daty

```bash
mlr --c2p put '$dzien_tyg = strftime(strptime($data, "%Y-%m-%d"), "%A");
               $tydzien = strftime(strptime($data, "%Y-%m-%d"), "%V")' then cut -f data,dzien_tyg,tydzien sprzedaz.csv
# 2026-09-01 Tuesday 36 …
```

`strptime` zamienia tekst na sekundy od epoki, `strftime` z powrotem; nazwy dni i miesięcy są po
angielsku (bez lokalizacji) — polskie nazwy mapuj w DSL (`{"Monday":"poniedziałek",…}[…]`).
`sec2gmt` zamienia znaczniki czasu z logów na datę.

### Przepis 8. Logika w DSL: bloki begin/end i emit

```bash
mlr --icsv --opprint --from sprzedaz.csv put -q '
  begin { @suma = {} }
  @suma[$region] += $ilosc * $cena;
  end { emit @suma, "region" }'
# region     suma
# Mazowsze   154.47 …
```

`@zmienne` przeżywają między rekordami, `-q` wyłącza wypisywanie rekordów, `emit` wypisuje mapę jako
tabelę. Dłuższy skrypt zapisz w pliku i wczytaj `--load plik.mlr` albo `put -f plik.mlr`.

### Przepis 9. Listy w komórce: rozbijanie i sklejanie

```bash
printf 'sku,tagi\nA1,kuchnia;prezent\nB2,kuchnia\n' | mlr --icsv --opprint nest --explode --values --across-records -f tagi --nested-fs ';'
# A1 kuchnia / A1 prezent / B2 kuchnia
... | mlr --icsv --ocsv nest --implode --values --across-records -f tagi --nested-fs ';'   # z powrotem
```

### Przepis 10. Uzupełnianie pustych komórek

```bash
printf 'region,miesiac,wartosc\nMazowsze,wrz,10\n,paz,12\nŚląsk,wrz,7\n,paz,9\n' > braki.csv
mlr --icsv --opprint fill-down -f region braki.csv      # Mazowsze paz 12, Śląsk paz 9 — uzupełnione
mlr --icsv --opprint fill-down -a -f region braki.csv   # NIE uzupełnia: -a = tylko pola nieobecne
mlr --icsv --opprint fill-empty -v BRAK braki.csv       # puste komórki → BRAK
```

Eksporty z Excela z scalonymi komórkami mają puste pola pod nagłówkiem grupy — `fill-down -f` bez `-a`.

### Przepis 11. Long ↔ wide

```bash
mlr --icsv --opprint reshape -i ilosc,cena -o miara,wartosc sprzedaz.csv | head -3     # szeroki → długi
mlr --icsv --opprint put '$wartosc = $ilosc * $cena' then cut -f data,region,wartosc \
  then stats1 -a sum -f wartosc -g data,region then reshape -s region,wartosc_sum then unsparsify --fill-with 0 sprzedaz.csv
# data       Mazowsze Małopolska Śląsk      ← długi → szeroki: regiony w kolumnach, brak sprzedaży = 0
# 2026-09-01 59.97    35         0 …
```

### Przepis 12. Podział na pliki per grupa

```bash
mkdir -p podzial && cd podzial && mlr --csv split -g region ../sprzedaz.csv && ls
# split_Mazowsze.csv  split_Ma%C5%82opolska.csv  split_%C5%9Al%C4%85sk.csv
```

Polskie znaki w nazwach plików są kodowane procentowo — do wysyłki klientom zmień nazwy
(`--prefix`, późniejsze `mv`) albo grupuj po polu bez znaków diakrytycznych.

### Przepis 13. Edycja w miejscu i pliki skompresowane

```bash
cp sprzedaz.csv kopia.csv
mlr -I --csv put '$cena = fmtnum($cena * 1.23, "%.2f")' kopia.csv && head -2 kopia.csv   # cena brutto: 24.59
gzip -k sprzedaz.csv && mlr --icsv --ojsonl head -n 1 sprzedaz.csv.gz   # .gz rozpoznany po rozszerzeniu
mlr --icsv --gzin --ojsonl head -n 1 < sprzedaz.csv.gz                   # ze stdin trzeba --gzin
```

### Przepis 14. Tabele do dokumentacji i JSON dla aplikacji

```bash
mlr --icsv --omd head -n 2 then cut -f region,produkt sprzedaz.csv
# | region | produkt |
# | --- | --- |
# | Mazowsze | Kubek |
mlr --c2j cat sprzedaz.csv          # tablica obiektów; liczby jako liczby ("ilosc": 3)
mlr --c2l cat sprzedaz.csv          # JSON Lines — rekord na wiersz, dobre dla jq i duckdb
```

### Przepis 15. Duży plik: czas i pamięć

```bash
/usr/bin/python3 -c "…"   # generator 1 000 000 wierszy (35 MB) — patrz rozdz. 7
mlr --icsv --opprint stats1 -a count,sum,p50,p90 -f ilosc -g region duzy.csv   # 0,52 s, 444 MB
mlr --records-per-batch 100 --icsv --opprint stats1 -a count,sum -f ilosc -g region duzy.csv   # 0,84 s, 169 MB
```

Percentyle (`p50`, `p90`) w `stats1` liczą się dokładnie, więc buforują wartości grupy — przy
milionach wierszy to kosztuje pamięć.

### Przepis 16. Porównanie dwóch list: czego brakuje po każdej stronie

```bash
printf 'sku,nazwa\nA1,Kubek\nB2,Talerz\nC3,Miska\n' > sklep.csv
printf 'sku,stan\nA1,10\nC3,0\nD4,5\n' > magazyn.csv
mlr --icsv --ocsv join --np --ur -j sku -f magazyn.csv sklep.csv   # w sklepie, brak w magazynie: B2,Talerz
mlr --icsv --ocsv join --np --ul -j sku -f magazyn.csv sklep.csv   # w magazynie, brak w sklepie: D4,5
```

`--ul` to rekordy z pliku `-f` (lewego), `--ur` — z wejścia głównego (prawego). Klasyczna kontrola
spójności katalogu, cenników, list mailingowych i eksportów z dwóch systemów.

### Przepis 17. Czyszczenie i deduplikacja kontaktów

```bash
printf 'imie,email\n  Anna ,ANNA@Example.com\nanna,anna@example.com \nBartek,b@x.pl\nBartek,b@x.pl\n' > klienci.csv
mlr --icsv --opprint clean-whitespace then put '$email = tolower($email); $imie = capitalize(tolower($imie))' then uniq -a -c klienci.csv
# count imie   email
# 2     Anna   anna@example.com
# 2     Bartek b@x.pl
mlr --icsv --opprint sort -nr ilosc then head -n 1 -g region sprzedaz.csv   # najlepsza sprzedaż w każdym regionie
```

`clean-whitespace` usuwa spacje na brzegach i podwójne w środku (także w nazwach kolumn), normalizacja
wielkości liter pozwala `uniq -a` wykryć duplikaty; `-c` pokazuje, ile razy rekord wystąpił. `head -n 1 -g`
po sortowaniu daje „najlepszy w grupie” bez pisania DSL.

### Przepis 18. Pliki bez nagłówka i logi ze znacznikami czasu

```bash
printf '1790683891,GET,/api/produkty,200,12\n1790683895,POST,/api/zamowienia,400,3\n1790683899,GET,/api/produkty,200,9\n' > log.csv
mlr --icsv --opprint --implicit-csv-header label czas,metoda,sciezka,status,ms \
  then stats1 -a count,mean -f ms -g metoda,status log.csv
# metoda status ms_count ms_mean
# GET    200    2        10.5
# POST   400    1        3
mlr --icsv --opprint --implicit-csv-header label czas,metoda,sciezka,status,ms then sec2gmt -3 czas then head -n 1 log.csv
# 2026-09-29T12:11:31.000Z GET /api/produkty 200 12
mlr --inidx --ifs ' ' --ocsv label pole1,pole2 <<< 'ala ma'     # tekst rozdzielany spacjami → CSV
```

`--implicit-csv-header` numeruje kolumny (`1`, `2`…), a `label` nadaje im nazwy. `sec2gmt` (z `-3` —
milisekundy) zamienia czasy uniksowe na ISO 8601 w UTC. Format NIDX (`--inidx --ifs ' '`) czyta wyjście
poleceń systemowych (`ls -l`, `df`, `ps`) jako rekordy.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `jq` | `mlr --c2l …` → `jq` dla dalszej logiki na JSON; `jq -c '.[]' plik.json \| mlr --ijsonl --ocsv cat` |
| `duckdb` | cięższe zapytania: `mlr` czyści (`put`, `fill-down`, przecinki), `duckdb` liczy SQL-em na wyniku |
| `qsv` | indeksowanie i szybkie statystyki dużych CSV |
| `yq` | `yq -p csv` tylko dla małych CSV; Miller poprawnie obsługuje cudzysłowy i przecinki w polach |
| `soffice` | `soffice --headless --convert-to csv plik.xlsx` przed Millerem |
| `k6`, `hyperfine`, `lychee` | ich raporty CSV/JSON podsumujesz Millerem (`--out csv` z k6) |
| `bramka` | nie dotyczy (to nie narzędzie do kodu) |

## 7. Wydajność

Pomiar na 1 000 000 wierszy (35 MB CSV, 32 rdzenie):

| Operacja | Czas | Pamięć |
|---|---|---|
| `stats1 -a count,sum -g region` | 0,52 s | 444 MB |
| `put` + `stats1` po dwóch kluczach | 0,65 s | 469 MB |
| `filter` (dwa warunki) | 0,48 s | 456 MB |
| `sort -nr ilosc` | 1,95 s | 1,44 GB |
| to samo `stats1` z `--records-per-batch 100` | 0,84 s | 169 MB |
| `duckdb` GROUP BY (porównanie) | 0,06 s | 74 MB |

- Miller 6 czyta równolegle w partiach — szybko, ale z dużym zapasem pamięci; na współdzielonym serwerze
  przy dużych plikach dodaj `--records-per-batch 100`–`500`.
- `sort`, `tac`, `join` (plik `-f`), percentyle i `nest --implode` trzymają dane w pamięci.
- Powyżej kilku milionów wierszy albo przy wielokrotnych złączeniach przejdź na `duckdb`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sumy z polskiego CSV = 0 albo błąd typów | liczby z przecinkiem to tekst | `float(sub($pole, ",", "."))` (przepis 3) |
| cały wiersz w jednej kolumnie | CSV rozdzielany średnikiem | `--ifs ';'` |
| średniki w tabeli PPRINT | `--fs` zmienił też separator wyjścia | `--ifs` zamiast `--fs` |
| `99.94999999999999` w raporcie | arytmetyka zmiennoprzecinkowa | `--ofmt %.2f` / `fmtnum` |
| część rekordów zniknęła po `join` | złączenie wewnętrzne | `--ul`/`--ur` + `unsparsify`; kontrola `--np --ul --ur` |
| `fill-down -a` nic nie uzupełnia | `-a` = tylko pola nieobecne | `fill-down -f pole` bez `-a` |
| `9500` przed `10000` po sortowaniu | sortowanie tekstowe (`-f`/`-r`) | `-nf`/`-nr` |
| nazwy plików `split_%C5%9A…` | kodowanie znaków w nazwach | zmiana nazw po `split` |
| nadpisany plik źródłowy | `-I` bez kopii | kopia albo git przed `-I` |
| nazwy dni po angielsku | `strftime` bez lokalizacji | mapa nazw w DSL |
| `mlr: mlr: CSV header/data length mismatch 2 != 3 at filename (stdin) row 3.` | wiersze o różnej liczbie pól | `--allow-ragged-csv-input` (nadmiarowe pola dostają nazwy `3`, `4`…) albo naprawa źródła |

## 9. Checklista

- [ ] Profil pliku: `summary`, separator (`--ifs`), kodowanie UTF-8, przecinki dziesiętne.
- [ ] Liczby zamienione na liczby przed agregacją; wynik sformatowany (`--ofmt`).
- [ ] Złączenia sprawdzone pod kątem niedopasowań (`--np --ul --ur`).
- [ ] Sortowanie liczbowe `-nf/-nr`; `step` po sortowaniu.
- [ ] `-I` tylko na kopii lub pod gitem; wyniki pośrednie w `$TMPDIR`.
- [ ] Wyjście w formacie odbiorcy (`--ocsv --ofs ';'` dla Excela PL, `--omd` do dokumentacji, JSONL dla narzędzi).
- [ ] Duże pliki: `--records-per-batch` albo `duckdb`.

## 10. Ścieżka nauki

1. **Podstawy (20 min).** Przepisy 1–2: formaty i skróty, `put`, `stats1`, `then`, `--ofmt`.
2. **Dane z życia.** Przepisy 3, 10, 13: polskie CSV, braki, edycja w miejscu, `.gz`.
3. **Relacje.** Przepis 4: złączenia i kontrola niedopasowań.
4. **Analiza.** Przepisy 5–7, 11: sumy narastające, rankingi, rozkłady, daty, reshape.
5. **DSL.** Przepisy 8–9: zmienne `@`, `begin/end`, `emit`, mapy, funkcje (`mlr help usage-functions-by-class`).
6. **Skala i przepływy.** Przepisy 12, 14–15 i rozdz. 7: podział, formaty wyjściowe, pamięć, przekazanie
   do `duckdb`/`jq`; `references/separatory-i-funkcje-dsl.md` dla dalszych funkcji tekstowych.

## 11. Licencja

Miller — BSD-2-Clause. Bez ograniczeń użycia komercyjnego.

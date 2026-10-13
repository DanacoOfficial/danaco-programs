---
name: duckdb
description: "duckdb: DuckDB 1.5.5, analityczny SQL wprost na plikach CSV, JSON, Parquet, Excel i bazach SQLite bez ładowania do bazy, zamiast pętli w Pythonie: wiele plików wzorcem, schemat i typy, polskie dane (średnik, przecinek dziesiętny, CP1250, daty dd.mm.rrrr, zł), złączenia, okna, agregacje, ASOF, eksport do Parquet, CSV i XLSX, pomiar czasu i pamięci na gigabajtach. Uczy pilnować poprawności (rozmnożenie wierszy po JOIN, NULL, rozliczenie odrzuconych wierszy). Sięgaj przy: analiza pliku CSV lub Excela, raport z danych klienta, złączenie plików, konwersja do Parquet, wolny skrypt na dużym pliku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie duckdb; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0130
  program: duckdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.5.5"
---

# duckdb: SQL na plikach zamiast pętli w Pythonie

`duckdb` to wbudowana, kolumnowa baza analityczna. Jedno polecenie czyta pliki jak tabele
(`FROM 'sprzedaz.csv'`, `FROM 'dane/*.parquet'`, `read_xlsx(...)`), liczy wielowątkowo i zapisuje wynik do
pliku. Nie ma serwera ani importu.

Model zwykle robi z plikiem trzy rzeczy: pisze pętlę w Pythonie, ufa autodetekcji typów i oddaje liczbę bez
rozliczenia z wejściem. Wynik wygląda wiarygodnie, a bywa zły o rozmnożone wiersze, zgubione zero z NIP,
zamienione dni z miesiącami albo kwoty w `DOUBLE`. Ta paczka uczy pętli: **obejrzyj plik, wczytaj jawnie, policz
w SQL, rozlicz z wejściem, zapisz do pliku, pokaż człowiekowi**.

Zmierzone na serwerze (10.10.2026, `references/duze-dane.md`):

| Pomiar | Wynik |
|---|---|
| grupowanie 5 mln wierszy: pętla Python `csv` wobec `duckdb` | 8,75 s wobec 0,45 s |
| 60 mln wierszy, 5,5 GB CSV, `GROUP BY` (4 wątki) | 5,4 s, 0,28 GB pamięci |
| ten sam plik po konwersji do Parquet (25 s, 628 MB) | 0,37 s; filtr 0,11 s |
| okno z sumą narastającą na 60 mln wierszy | 9,7 s, 4,9 GB pamięci |
| polski eksport CP1250 z `zł`, datami i `brak` | 4 wiersze wejścia, 4 wyniku, 1 data i 1 kwota rozliczone |

## 1. Kiedy duckdb, a kiedy inny program

| Zadanie | Program |
|---|---|
| Agregacja, złączenie, okno, wiele plików, polskie dane, Parquet, XLSX | **`duckdb`** |
| Zliczenie, podgląd, wybór kolumn, walidacja układu CSV | `qsv` |
| Przekształcenie rekord po rekordzie w potoku | `mlr` |
| Głębokie drzewa JSON, wybór pól z odpowiedzi API | `jq` |
| Baza aplikacji z wieloma zapisami | `psql` (PostgreSQL) |
| Plik bazy jednej aplikacji | `sqlite3` |
| Wykresy, modele, testy statystyczne | `python-dane`, `Rscript` na wyniku z `duckdb` |
| Raport jako strona z wykresami | `observable`, `evidence-nowy` |

Zasada: bez agregacji i złączeń wystarcza `qsv`/`mlr`; z agregacją, złączeniem lub oknem `duckdb`.
Uzasadnienie i pomiary: `references/dobor-narzedzia.md`.

## 2. Jak myśleć o zadaniu

1. **Jednostka wiersza i pytanie.** Zanim napiszesz SQL, powiedz, czym jest wiersz (faktura, pozycja,
   zdarzenie) i co liczysz. Od tego zależy, czy `JOIN` rozmnaża.
2. **Plik oglądasz, zanim go wczytasz**: `head -c 600`, `file -i`, `wc -l`; potem `scripts/profil-pliku.sh`
   (wiersze, typy, statystyki kolumn).
3. **Wczytanie jest jawne.** `read_csv` z `delim`, `decimal_separator`, `dateformat`, `encoding`, `types`;
   dla brudnych danych `all_varchar=true` i czyszczenie funkcjami `try_*` **z rozliczeniem** (ile wartości
   stało się NULL).
4. **Liczność i suma po każdym kroku.** Wejście = wynik + odrzucone; po `JOIN` liczba wierszy i suma jak przed.
5. **Wynik trafia do pliku** (`COPY`), zapytanie do pliku `.sql`; człowiek dostaje tabelę, XLSX albo wykres.
6. **Zasoby są ustawione**: `SET threads=4; SET memory_limit='6GB';` na serwerze współdzielonym.

Pełny przepływ: `references/przeplyw-pracy.md`. Progi i lista przed oddaniem: `references/kryteria-jakosci.md`.
Błędy, które model popełnia najczęściej: `references/bledy-typowe-agenta.md`.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `duckdb`, nakładka `/danaco-nexus/danaco-programs/bin/duckdb` |
| Wersja | 1.5.5 (`duckdb -version` wypisuje `v1.5.5`) |
| Rozszerzenia | wbudowane: `parquet`, `json`, `icu`; zainstalowane: `excel` (`LOAD excel;`), `encodings`, `httpfs`, `sqlite_scanner`; `spatial`, `postgres` przez `INSTALL` z siecią |
| Katalog rozszerzeń | `$XDG_CACHE_HOME/duckdb/extensions` (ustawia nakładka; katalog domowy jest zamknięty do zapisu); `excel`, `encodings`, `httpfs`, `sqlite_scanner` nakładka dokopiowuje tam z `kod/duckdb/rozszerzenia` przy każdym uruchomieniu |
| Serwer | tylko danaco-nexus |

Wyniki i bazy zapisuj w katalogu projektu albo w `$TMPDIR`. Szczegóły: `references/srodowisko-i-rozszerzenia.md`.

## 4. Tryby uruchamiania i formaty wyjścia

| Wywołanie | Zastosowanie |
|---|---|
| `duckdb -c "SQL"` | baza w pamięci, nic nie zapisuje |
| `duckdb baza.duckdb -c "SQL"` | trwała baza w pliku |
| `duckdb -readonly baza.duckdb -c "SQL"` | odczyt bazy otwartej przez inny proces |
| `duckdb -f skrypt.sql` | zapytania z pliku |
| `-csv`, `-json`, `-markdown`, `-line`, `-noheader` | formaty wyjścia |

Wyjście domyślne zawiera kody ANSI nawet w potoku; w skryptach `-csv` albo `-json`. Błąd SQL daje kod 1.

## 5. Szybki start

```bash
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY ALL ORDER BY suma DESC"
bash $SKILL_DIR/scripts/profil-pliku.sh sprzedaz.csv
```

Dane próbne: sumy po miastach to Warszawa 33600, Krakow 12000, Wroclaw 9500, Gdansk 3800 (razem 58900).

## 6. Ściągawka SQL

| Potrzeba | Zapis |
|---|---|
| typy i statystyki kolumn | `DESCRIBE SELECT * FROM 'p.csv'`, `SUMMARIZE SELECT * FROM 'p.csv'` |
| grupowanie po wszystkim niezagregowanym | `GROUP BY ALL` |
| filtr po funkcji okna | `QUALIFY row_number() OVER (...) = 1` |
| kolumny z wartości | `PIVOT (SELECT k, kwota FROM 'p.csv') ON k USING sum(kwota)` |
| wiele plików, skąd wiersz | `read_csv('dane/*.csv', union_by_name=true, filename=true)` |
| polski CSV | `read_csv(f, encoding='CP1250', delim=';', decimal_separator=',', dateformat='%d.%m.%Y')` |
| bezpieczna konwersja | `try_cast(x AS DECIMAL(12,2))`, `try_strptime(x, '%d.%m.%Y')::DATE` |
| kurs lub cennik z dnia zdarzenia | `ASOF LEFT JOIN kursy k ON z.ts >= k.od` |
| brak odpowiednika | `ANTI JOIN b USING (klucz)` |
| kalendarz miesięcy | `generate_series(DATE '2026-01-01', DATE '2026-12-01', INTERVAL 1 MONTH)` |
| zapis | `COPY (SELECT ...) TO 'x.parquet' (FORMAT parquet, COMPRESSION zstd)`; `TO 'x.xlsx' (FORMAT xlsx)` po `LOAD excel` |
| plan z czasami | `EXPLAIN ANALYZE SELECT ...` |

## 7. Najgroźniejsze pułapki w skrócie

| Pułapka | Naprawa |
|---|---|
| autodetekcja zgaduje daty, typy, gubi zero z NIP | jawne opcje, `types={'NIP':'VARCHAR'}`, `DESCRIBE` |
| `encoding='windows-1250'`, `latin-1` na CP1250 | `encoding='CP1250'` |
| `strptime` przerywa na złej dacie, `try_*` ukrywa błąd | `try_*` i policzone NULL-e |
| suma po złączeniu za duża | kontrola unikalności klucza, `kontrola-joinu.sql` |
| `NOT IN` z NULL | `ANTI JOIN` |
| sumy jako napisy w `-json` | `::BIGINT` / `::DECIMAL(18,2)` |
| `count(*)` nie wykrywa złych wierszy | wczytaj pełne wiersze z `store_rejects` |
| 32 wątki i 100 GiB domyślnie | `SET threads`, `SET memory_limit` |

Pełna tabela objawów: `references/diagnoza.md`.

## 8. Raport z analizy

1. dane wejściowe (pliki, wiersze, kodowanie, typy); 2. wiersze odrzucone i przyczyny; 3. zapytania (pliki `.sql`)
i polecenia powtórzenia; 4. wynik: ścieżka i format; 5. kontrole (liczności po `JOIN`, sumy kontrolne,
niezależne źródło); 6. założenia (formaty dat, obsługa NULL); 7. wersja `duckdb` 1.5.5; 8. następny krok.

Wynik dla człowieka jako strona z wykresem: `references/raport-i-wykres.md` (dane gotowe dla `observable` i
`evidence-nowy`).

## 9. Przepisy podstawowe

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki.

### Przepis 1: wersja

```bash przepis
duckdb -version
# oczekiwane: v1.5.5
```

### Przepis 2: agregacja na pliku CSV

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' GROUP BY ALL ORDER BY suma DESC"
# oczekiwane: Warszawa,33600
# oczekiwane: Gdansk,3800
```

### Przepis 3: suma jako napis w JSON i po rzutowaniu

W trybie `-json` suma całkowita (`HUGEINT`) jest napisem. Rzutowanie `::BIGINT` daje liczbę.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -json -c "SELECT miasto, sum(kwota) AS suma FROM 'sprzedaz.csv' WHERE miasto = 'Krakow' GROUP BY 1"
duckdb -json -c "SELECT miasto, sum(kwota)::BIGINT AS suma FROM 'sprzedaz.csv' WHERE miasto = 'Krakow' GROUP BY 1"
# oczekiwane: "suma":"12000"
# oczekiwane: "suma":12000
```

### Przepis 4: suma narastająca w oknie

Dla `Strona WWW` sumy narastające to 4500, 8300, 12400.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT produkt, data, kwota, sum(kwota) OVER (PARTITION BY produkt ORDER BY data) AS narastajaco FROM 'sprzedaz.csv' ORDER BY produkt, data"
# oczekiwane: Strona WWW,2026-02-28,4100,12400
```

### Przepis 5: najlepsza sprzedaż każdego produktu

`QUALIFY` filtruje po funkcji okna bez podzapytania.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT * FROM 'sprzedaz.csv' QUALIFY row_number() OVER (PARTITION BY produkt ORDER BY kwota DESC) = 1 ORDER BY produkt"
# oczekiwane: 2026-01-05,Strona WWW,Warszawa,4500
# oczekiwane: 2026-02-02,System AI,Warszawa,25000
```

### Przepis 6: PIVOT

Wartości miast stają się kolumnami. `PIVOT` grupuje po wszystkich pozostałych kolumnach źródła, więc
z całym plikiem dałby wiersz na każdą datę i produkt; jeden wiersz sum wymaga podzapytania z samymi
kolumnami `miasto` i `kwota`.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "PIVOT (SELECT miasto, kwota FROM 'sprzedaz.csv') ON miasto USING sum(kwota)"
# oczekiwane: Gdansk,Krakow,Warszawa,Wroclaw
# oczekiwane: 3800,12000,33600,9500
```

### Przepis 7: złączenie CSV z JSON

W JSON nie ma Wroclawia, więc `JOIN` zwraca 5 z 6 wierszy.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -c "SELECT k.nazwa, s.kwota FROM 'sprzedaz.csv' s JOIN read_json_auto('klienci.json') k USING (miasto) ORDER BY 1, 2"
duckdb -csv -c "SELECT count(*) AS wiersze FROM 'sprzedaz.csv' s JOIN read_json_auto('klienci.json') k USING (miasto)"
# oczekiwane: Firma Alfa,25000
# oczekiwane: Firma Gamma,3800
```

### Przepis 8: konwersja CSV do Parquet

Parquet jest 8,6 raza mniejszy od CSV i około 10 razy szybszy w zapytaniach.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -c "COPY (SELECT * FROM 'sprzedaz.csv') TO 'sprzedaz.parquet' (FORMAT PARQUET, COMPRESSION zstd)"
duckdb -csv -c "SELECT count(*) AS wiersze, sum(kwota) AS suma FROM 'sprzedaz.parquet'"
# oczekiwane: 6,58900
```

### Przepis 9: polski CSV

Średnik, przecinek dziesiętny i data w formacie dzień.miesiąc.rok.

```bash przepis
printf 'data;kwota\n05.03.2026;1,5\n' > polski.csv
duckdb -csv -c "SELECT * FROM read_csv('polski.csv', delim=';', decimal_separator=',', dateformat='%d.%m.%Y')"
# oczekiwane: 2026-03-05,1.5
```

### Przepis 10: odrzucone wiersze

Plik ma 20 poprawnych wierszy i jeden z tekstem w kolumnie liczbowej. Zapytania wykonuje jedna sesja,
bo `reject_errors` istnieje tylko w niej. Wczytaj całe wiersze (`CREATE TABLE ... AS FROM read_csv`):
samo `count(*)` nie czyta kolumny `kwota`, więc nie wykrywa błędu konwersji i zwraca 21 wierszy przy
pustej tabeli odrzuconych.

```bash przepis
bash $SKILL_DIR/scripts/brudny-csv.sh 20 brudne.csv
duckdb -csv -c "CREATE TABLE t AS FROM read_csv('brudne.csv', types={'kwota':'DOUBLE'}, store_rejects=true); SELECT count(*) AS wczytane FROM t; SELECT line, error_type FROM reject_errors ORDER BY line"
# oczekiwane: 20
# oczekiwane: 22,CAST
```

### Przepis 11: rozmnożenie wierszy po JOIN

Warszawa ma dwóch opiekunów, więc suma po złączeniu rośnie z 45600 do 79200, a wierszy jest 7.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -f $SKILL_DIR/scripts/kontrola-joinu.sql
# oczekiwane: Warszawa,2
# oczekiwane: 45600,79200,7
```

### Przepis 12: NULL w NOT IN

Warunek `3 NOT IN (1, 2, NULL)` daje NULL, nie `true`.

```bash przepis
duckdb -csv -c "SELECT (3 NOT IN (1, 2, NULL)) IS NULL AS jest_null"
# oczekiwane: true
```

### Przepis 13: szereg czasowy bez luk

Marzec nie ma sprzedaży, ale dzięki kalendarzowi jest w wyniku z sumą 0.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb -csv -f $SKILL_DIR/scripts/szereg-czasowy.sql
# oczekiwane: 2026-01-01,20300
# oczekiwane: 2026-02-01,38600,90.1
# oczekiwane: 2026-03-01,0
```

### Przepis 14: SQLite, kolumna bez typu jako BLOB

Plik SQLite z kolumną bez typu zwraca polski tekst jako bajty.

```bash przepis
sqlite3 aplikacja.sqlite "CREATE TABLE kontakty(id, nazwa); INSERT INTO kontakty VALUES (1, 'Żółw');"
duckdb -csv -c "ATTACH 'aplikacja.sqlite' AS s (TYPE sqlite, READ_ONLY); SELECT * FROM s.kontakty"
# oczekiwane: \xC5\xBB
```

### Przepis 15: SQLite, naprawa przez sqlite_all_varchar

Ustawienie przed `ATTACH` zwraca poprawny tekst.

```bash przepis
sqlite3 aplikacja.sqlite "CREATE TABLE kontakty(id, nazwa); INSERT INTO kontakty VALUES (1, 'Żółw');"
duckdb -csv -c "SET sqlite_all_varchar=true; ATTACH 'aplikacja.sqlite' AS s (TYPE sqlite, READ_ONLY); SELECT * FROM s.kontakty"
# oczekiwane: Żółw
```

### Przepis 16: eksport bazy do Parquet

`EXPORT DATABASE` zapisuje schemat, skrypt ładowania i pliki danych.

```bash przepis
bash $SKILL_DIR/scripts/dane-przykladowe.sh
duckdb baza.duckdb -c "CREATE TABLE sprzedaz AS SELECT * FROM 'sprzedaz.csv'"
duckdb baza.duckdb -c "EXPORT DATABASE 'eksport' (FORMAT PARQUET)"
test -s eksport/schema.sql && test -s eksport/load.sql && echo eksport-zapisany
# oczekiwane: eksport-zapisany
```

### Przepis 17: rozszerzenie spatial

```bash przepis-bez-uruchomienia
# powód: INSTALL pobiera rozszerzenie z sieci do katalogu pamięci podręcznej
duckdb -c "INSTALL spatial; LOAD spatial;"
```


## 10. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | na początku każdej analizy: kolejność kroków i decyzje |
| [references/kryteria-jakosci.md](references/kryteria-jakosci.md) | przed oddaniem wyniku: progi i lista kontrolna |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | zanim napiszesz zapytanie: czego model zwykle nie robi, wzory złe i dobre |
| [references/polskie-dane.md](references/polskie-dane.md) | dane z polskiego eksportu: CP1250, kwoty z zł, daty, NIP, czyszczenie z rozliczeniem |
| [references/wiele-plikow-i-xlsx.md](references/wiele-plikow-i-xlsx.md) | katalog plików, zmienny układ kolumn, JSON zagnieżdżony, odczyt i zapis XLSX |
| [references/okna-i-zlaczenia.md](references/okna-i-zlaczenia.md) | ranking, narastająco, ASOF, anty-złączenie, ROLLUP, deduplikacja |
| [references/analiza-i-poprawnosc.md](references/analiza-i-poprawnosc.md) | rozmnożenie JOIN, NULL, szereg czasowy, duplikaty, zapytania w plikach |
| [references/wczytywanie-danych.md](references/wczytywanie-danych.md) | opcje `read_csv`, odrzucone wiersze, daty, SQLite |
| [references/zapis-i-formaty-wyjscia.md](references/zapis-i-formaty-wyjscia.md) | zapis do CSV, Parquet, JSON, XLSX, eksport bazy |
| [references/duze-dane.md](references/duze-dane.md) | pliki w gigabajtach: pomiary czasu i pamięci, limity, `EXPLAIN ANALYZE` |
| [references/wydajnosc-i-zasoby.md](references/wydajnosc-i-zasoby.md) | zapytanie wolne, brak pamięci, katalog tymczasowy |
| [references/raport-i-wykres.md](references/raport-i-wykres.md) | wynik dla człowieka: tabela, Excel, dane dla `observable` i `evidence-nowy` |
| [references/dobor-narzedzia.md](references/dobor-narzedzia.md) | wybór między `duckdb`, `qsv`, `mlr`, `jq`, `sqlite3`, `psql` |
| [references/srodowisko-i-rozszerzenia.md](references/srodowisko-i-rozszerzenia.md) | rozszerzenia, tryby uruchamiania, inne bazy |
| [references/diagnoza.md](references/diagnoza.md) | błąd lub dziwny wynik: objaw, przyczyna, naprawa |
| [scripts/dane-przykladowe.sh](scripts/dane-przykladowe.sh) | dane do prób zapytań |
| [scripts/profil-pliku.sh](scripts/profil-pliku.sh) | pierwszy kontakt z plikiem: wiersze, typy, statystyki |
| [scripts/polski-eksport.sh](scripts/polski-eksport.sh) | wzorcowy polski eksport CP1250 do prób |
| [scripts/czysc-polskie-faktury.sql](scripts/czysc-polskie-faktury.sql) | czyszczenie z rozliczeniem NULL-i |
| [scripts/brudny-csv.sh](scripts/brudny-csv.sh) | próba odrzucania błędnych wierszy |
| [scripts/kontrola-joinu.sql](scripts/kontrola-joinu.sql) | kontrola złączenia ze słownikiem |
| [scripts/szereg-czasowy.sql](scripts/szereg-czasowy.sql) | szereg miesięczny bez luk |
| [scripts/pomiar-duzych-danych.sh](scripts/pomiar-duzych-danych.sh) | pomiar czasu i pamięci CSV wobec Parquet |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `SKILL.md`

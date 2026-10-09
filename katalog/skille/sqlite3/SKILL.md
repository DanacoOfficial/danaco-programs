---
name: sqlite3
description: "SQLite 3.53.4 — baza w jednym pliku bez serwera z wiersza poleceń: zapytania SQL, import/eksport CSV, wynik jako tabela/JSON/CSV/Markdown/box, pełnotekstowe FTS5, funkcje JSON, tryb tylko do odczytu, zrzut SQL (.dump), analiza planu zapytania. Sięgaj po ten skill, gdy trzeba szybko odpytać/zmodyfikować plikową bazę `.db`/`.sqlite`, zaimportować CSV do zapytań SQL, wyeksportować dane, zdiagnozować schemat albo zrobić kopię. Wyzwalacze: „zapytanie SQL do pliku bazy\", „import CSV do SQLite\", „eksport tabeli do JSON/CSV\", „schemat bazy sqlite\", „FTS5 wyszukiwanie\". Do SQL wprost na CSV/Parquet lepszy `duckdb`; do bazy wielu klientów `PostgreSQL`."
---

# sqlite3 — plikowa baza SQL z wiersza poleceń

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`sqlite3` (wersja 3.53.4) to klient bazy SQLite — kompletnej bazy SQL w JEDNYM pliku, bez serwera,
bez konfiguracji. Uruchamiasz zapytania SQL, importujesz/eksportujesz CSV, formatujesz wynik na wiele
sposobów, korzystasz z FTS5 (pełny tekst), funkcji JSON i trybu tylko do odczytu. Idealne do
lokalnych danych, konfiguracji aplikacji, pośrednich zbiorów, szybkiej analizy — wszędzie tam, gdzie
serwer bazy byłby przesadą.

**Mocne strony (zweryfikowane):**
- **Zero konfiguracji** — baza to plik; `sqlite3 baza.db "SQL"` po prostu działa.
- **Wiele formatów wyniku** — domyślny, `.mode json`/`csv`/`markdown`/`box`/`table` (zweryfikowano
  json, csv, box) — od potoku do `jq` po ładną tabelę do raportu.
- **Import/eksport CSV** wbudowany (`.import --csv`), **`.dump`** (zrzut SQL do kopii/migracji).
- **FTS5** (wyszukiwanie pełnotekstowe) i **funkcje JSON** (`json_extract` itd.) — zweryfikowane.
- **`-readonly`** — bezpieczny wgląd bez ryzyka modyfikacji; **`EXPLAIN QUERY PLAN`** — czy zapytanie
  używa indeksu (zweryfikowano `SEARCH ... USING INDEX`).

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **SQL wprost na plikach CSV/Parquet** (analityka bez ładowania do bazy) — `duckdb` czyta je
  bezpośrednio i jest szybszy dla dużych zbiorów kolumnowych.
- **Baza wielu klientów jednocześnie, zapis współbieżny na dużą skalę** — `PostgreSQL` (SQLite blokuje
  zapis na poziomie pliku; wielu piszących = rywalizacja).
- **Migracje/uniwersalny klient wielu baz** — `dbmate`/`usql` (skill `administracja-baz-danych`), które
  i tak obsługują SQLite.
- **Ogromne zbiory analityczne (miliardy wierszy, agregacje kolumnowe)** — `duckdb` (kolumnowy, szybszy).

## 2. Ścieżki na serwerze

| Element | Ścieżka |
|---|---|
| `sqlite3` | `/danaco-nexus/danaco-programs/bin/sqlite3` (3.53.4, w PATH, bez nakładki) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/dane.json`, dział `dane` |
| Alternatywy | `duckdb` (CSV/Parquet), `usql`/`dbmate` (uniwersalny klient/migracje), PostgreSQL (serwer) |

Praca bez okna, CPU, bez sieci. Baza to zwykły plik — przenośna między maszynami tej samej architektury.

## 3. Pliki tymczasowe, cache i pliki towarzyszące

- Bazy `.db` i wyniki (eksporty CSV/JSON, zrzuty `.dump`) trzymaj w **`$TMPDIR`** =
  `/danaco-nexus/danaco-cache/konta/admin/tmp` (próby) albo w katalogu projektu; NIGDY w `~` (0750) ani
  `/danaco-nexus/danaco-programs`.
- **`:memory:`** jako nazwa bazy = baza w pamięci (znika po zakończeniu) — do jednorazowych obliczeń/
  testów bez pliku (`sqlite3 :memory: "SELECT 1+1"`).
- **Pliki towarzyszące WAL:** w trybie WAL (`PRAGMA journal_mode=WAL`) obok `baza.db` powstają
  `baza.db-wal` i `baza.db-shm` — kopiując bazę, skopiuj też je (albo wcześniej `PRAGMA wal_checkpoint`),
  inaczej kopia może być niespójna. Do prostej kopii spójnej: `.backup` (sekcja 5) albo `.dump`.
- **`-readonly`** otwiera bazę bez blokady zapisu — bezpieczne do wglądu w bazę używaną przez inny
  proces (nie zablokujesz go), i do baz w katalogach tylko do odczytu.

## 4. Model CLI i przegląd

`sqlite3 [OPCJE] [BAZA] [SQL...]` — bez SQL wchodzi w tryb interaktywny, z SQL wykonuje i kończy.
**Polecenia kropkowe** (meta, nie SQL): `.tables`, `.schema [tabela]`, `.mode FORMAT`, `.headers on`,
`.import`, `.output PLIK`, `.dump`, `.backup PLIK`, `.read PLIK`, `.indexes`, `.quit`. **SQL** to pełny
dialekt SQLite (SELECT/INSERT/UPDATE/DELETE/CREATE, CTE, okienkowe, JSON, FTS5).

**Opcje wiersza poleceń:** `-readonly`, `-json`/`-csv`/`-markdown`/`-html`/`-line`/`-box` (format
wyniku bez `.mode`), `-header`, `-separator`, `-cmd 'polecenie'` (wykonaj polecenie kropkowe PRZED
SQL — np. `.import`), `-init PLIK` (wczytaj skrypt startowy), `-batch`/`-interactive`.

**Formaty (`.mode`):** `list` (domyślny, `|`), `csv`, `json`, `markdown` (tabela MD do dokumentów),
`box`/`table` (ramki Unicode do terminala), `line` (pole na wiersz — czytelne dla szerokich rekordów),
`html`, `insert` (jako `INSERT`), `quote`.

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Próby: `$TMPDIR/sq/`.

### Przepis 1 — zapytanie i formaty wyniku — ZWERYFIKOWANE
```bash
sqlite3 baza.db "SELECT * FROM klienci;"                    # domyślny: 1|Danaco|100.5
sqlite3 baza.db ".mode json"     "SELECT * FROM klienci;"   # [{"id":1,"nazwa":"Danaco",...}]
sqlite3 baza.db ".mode csv"      "SELECT * FROM klienci;"   # 1,Danaco,100.5
sqlite3 baza.db ".mode box"      "SELECT nazwa,saldo FROM klienci;"   # ramki Unicode
```
Zweryfikowano wszystkie formaty. `.mode json` + `jq` do skryptów, `.mode csv` do arkusza/`duckdb`,
`.mode box`/`markdown` do czytelnego raportu. Polecenie kropkowe podaj PRZED SQL w tym samym wywołaniu
(albo `-json`/`-csv`/`-box` jako flagę).

### Przepis 2 — schemat i struktura (`.tables`/`.schema`) — ZWERYFIKOWANE
```bash
sqlite3 baza.db ".tables"                 # lista tabel
sqlite3 baza.db ".schema klienci"         # CREATE TABLE ... (definicja)
sqlite3 baza.db ".indexes klienci"        # indeksy tabeli
```
Zweryfikowano `.tables` i `.schema` (zwrócił `CREATE TABLE klienci(...)`). PIERWSZY krok przy nieznanej
bazie: co jest w środku (`.tables`), jak zbudowane (`.schema`). `.schema` bez argumentu pokazuje całą
bazę.

### Przepis 3 — import CSV (z pułapką kolumn) — ZWERYFIKOWANE
```bash
# PUŁAPKA: .import mapuje kolumny CSV POZYCYJNIE do tabeli
sqlite3 baza.db ".mode csv" ".import --skip 1 dane.csv klienci"
#   -> "expected 3 columns but found 2" gdy tabela ma id, a CSV nie
# DOBRZE: tabela pasująca do CSV (albo utwórz automatycznie)
sqlite3 baza.db "CREATE TABLE tmp(nazwa TEXT, saldo REAL);" \
  ".mode csv" ".import --skip 1 dane.csv tmp"
```
Zweryfikowano OBIE ścieżki: import do tabeli z dodatkową kolumną `id` PADA (`datatype mismatch`), import
do tabeli pasującej do CSV DZIAŁA. `.import` przypisuje kolumny CSV do kolumn tabeli po KOLEJNOŚCI —
liczba i porządek muszą się zgadzać. `--skip 1` pomija wiersz nagłówka. Do tabeli nieistniejącej
`.import` tworzy ją z nagłówka CSV (bez `--skip`).

### Przepis 4 — eksport do pliku (`.output`/`.once`) — WZORZEC
```bash
sqlite3 baza.db ".mode csv" ".headers on" ".output wynik.csv" "SELECT * FROM klienci;" ".output stdout"
sqlite3 baza.db -json "SELECT * FROM klienci;" > wynik.json
```
`.output PLIK` kieruje wynik do pliku (`.once PLIK` tylko dla następnego zapytania), `.headers on`
dodaje nagłówki. Prościej: flaga `-json`/`-csv` + przekierowanie `>`. Do eksportu tabeli/wyniku
zapytania do arkusza czy dalszej analizy.

### Przepis 5 — kopia bazy (`.dump` vs `.backup`) — ZWERYFIKOWANE
```bash
sqlite3 baza.db ".dump" > kopia.sql          # zrzut SQL (przenośny, edytowalny, do migracji)
sqlite3 baza.db ".backup kopia.db"           # binarna kopia spójna (nawet przy WAL)
sqlite3 nowa.db < kopia.sql                   # odtworzenie z .dump
```
Zweryfikowano `.dump` (zwraca `CREATE TABLE ... BEGIN TRANSACTION ...`). `.dump` daje tekstowy SQL —
przenośny, edytowalny, dobry do migracji/repozytorium. `.backup` robi spójną kopię binarną (bezpieczne
nawet na bazie z aktywnym WAL — inaczej niż zwykłe `cp` pliku). Odtworzenie z `.dump`: przekieruj do
nowej bazy.

### Przepis 6 — tryb tylko do odczytu (`-readonly`) — ZWERYFIKOWANE
```bash
sqlite3 -readonly baza.db "SELECT * FROM klienci;"    # bezpieczny wgląd
sqlite3 -readonly baza.db "INSERT ..."                 # Error: attempt to write a readonly database
```
Zweryfikowano odmowę zapisu. `-readonly` gwarantuje, że NIC nie zmodyfikujesz — do inspekcji bazy
używanej przez inny proces (nie zablokujesz go, nie uszkodzisz) i do baz w katalogach tylko do odczytu.
Domyślnie sięgaj po `-readonly`, gdy tylko czytasz.

### Przepis 7 — analiza planu zapytania i indeksy (`EXPLAIN QUERY PLAN`) — ZWERYFIKOWANE
```bash
sqlite3 baza.db "EXPLAIN QUERY PLAN SELECT * FROM klienci WHERE nazwa='Danaco';"
#   bez indeksu: SCAN klienci
sqlite3 baza.db "CREATE INDEX ix ON klienci(nazwa);"
#   po indeksie: SEARCH klienci USING INDEX ix (nazwa=?)   <- zweryfikowano
```
Zweryfikowano: po utworzeniu indeksu plan zmienił się na `SEARCH ... USING INDEX ix`. `EXPLAIN QUERY
PLAN` pokazuje, czy zapytanie SKANUJE całą tabelę (`SCAN` — wolno dla dużych) czy używa INDEKSU
(`SEARCH`). Podstawa optymalizacji: wolne zapytanie → sprawdź plan → dodaj indeks na kolumnie z `WHERE`/
`JOIN`/`ORDER BY`.

### Przepis 8 — funkcje JSON — ZWERYFIKOWANE
```bash
sqlite3 :memory: "SELECT json_extract('{\"a\":{\"b\":42}}','\$.a.b');"   # -> 42
sqlite3 baza.db "SELECT json_group_array(nazwa) FROM klienci;"           # tablica JSON z kolumny
```
Zweryfikowano `json_extract` (→ 42). SQLite ma pełny zestaw funkcji JSON (`json_extract`, `json_object`,
`json_array`, `json_group_array`, `->`/`->>` operatory) — do przechowywania i odpytywania danych JSON
w kolumnie TEXT bez osobnej bazy dokumentowej.

### Przepis 9 — pełnotekstowe wyszukiwanie (FTS5) — ZWERYFIKOWANE
```bash
sqlite3 baza.db "CREATE VIRTUAL TABLE dok USING fts5(tytul, tresc);"
sqlite3 baza.db "INSERT INTO dok VALUES('Serwer','Danaco serwer produkcyjny');"
sqlite3 baza.db "SELECT * FROM dok WHERE dok MATCH 'serwer';"
```
Zweryfikowano dopasowanie FTS5 (`MATCH 'serwer'` znalazło rekord). FTS5 to indeks pełnotekstowy z
rankingiem (`bm25()`), operatorami (`AND`/`OR`/`NEAR`/prefiks `serw*`) — do wyszukiwarki treści bez
zewnętrznego silnika (Elasticsearch). Dla dokumentów/notatek/logów w SQLite.

### Przepis 10 — transakcja i wsad (`.read`, transakcje) — WZORZEC
```bash
sqlite3 baza.db <<'SQL'
BEGIN;
INSERT INTO klienci(nazwa,saldo) VALUES('A',10),('B',20);
UPDATE klienci SET saldo=saldo*1.1 WHERE saldo>0;
COMMIT;
SQL
sqlite3 baza.db ".read migracja.sql"    # wykonaj skrypt SQL z pliku
```
Wiele operacji w jednej transakcji (`BEGIN`/`COMMIT`) jest DUŻO szybsze niż osobne INSERT-y (każdy
domyślnie to osobna transakcja z fsync). `.read PLIK` wykonuje skrypt SQL z pliku — do migracji/seedów.
Heredoc podaje wieloliniowy SQL bez pliku.

### Przepis 11 — PRAGMA (konfiguracja i diagnostyka) — WZORZEC
```bash
sqlite3 baza.db "PRAGMA journal_mode=WAL;"       # tryb WAL (lepsza współbieżność odczyt/zapis)
sqlite3 baza.db "PRAGMA integrity_check;"        # sprawdź spójność bazy
sqlite3 baza.db "PRAGMA table_info(klienci);"    # kolumny, typy, klucze
sqlite3 baza.db "PRAGMA foreign_keys=ON;"        # egzekwuj klucze obce (domyślnie OFF!)
```
`PRAGMA` steruje zachowaniem i diagnozuje. **`foreign_keys` jest domyślnie WYŁĄCZONE** — jeśli
polegasz na kluczach obcych, włącz je w każdej sesji. `integrity_check` wykrywa uszkodzenie pliku;
`journal_mode=WAL` poprawia współbieżność (kosztem plików `-wal`/`-shm`, sekcja 3).

### Przepis 12 — raport Markdown do dokumentacji (`-markdown`) — WZORZEC
```bash
sqlite3 baza.db -markdown -header "SELECT nazwa, saldo FROM klienci ORDER BY saldo DESC;"
```
`-markdown` daje tabelę Markdown gotową do wklejenia w dokumentację/raport (jak `hyperfine
--export-markdown`). Do podsumowań danych w dokumencie bez ręcznego formatowania. `-box` dla terminala,
`-html` dla strony.

### Przepis 13 — łączenie wielu baz (`ATTACH`) — WZORZEC
```bash
sqlite3 glowna.db <<'SQL'
ATTACH DATABASE 'archiwum.db' AS arch;
INSERT INTO klienci SELECT * FROM arch.klienci WHERE saldo > 0;   -- kopiuj między bazami
SELECT count(*) FROM klienci; 
DETACH DATABASE arch;
SQL
```
`ATTACH` podłącza drugą bazę pod aliasem (`arch.`) w tej samej sesji — pozwala zapytać/kopiować MIĘDZY
plikami baz (np. scalić archiwum z bieżącą, porównać dwie wersje). To sposób na „join między bazami"
bez importu. `DETACH` odłącza. Uwaga: transakcja obejmująca wiele podłączonych baz wymaga trybu bez
WAL dla pełnej atomowości — do prostego kopiowania danych działa wprost.

## 5a. Model CLI: polecenia kropkowe vs SQL, formaty (jak to działa)

`sqlite3` łączy DWA języki w jednej sesji. SQL to standardowe zapytania (`SELECT`, `INSERT`, `CREATE`...)
— kończone średnikiem, wykonywane przez silnik bazy. POLECENIA KROPKOWE (`.mode`, `.import`, `.schema`,
`.output`) to komendy SAMEGO KLIENTA CLI — nie SQL, nie kończone średnikiem, sterują tym, JAK klient
wyświetla/importuje/eksportuje. To rozróżnienie jest kluczowe: `.mode json` nie zmienia bazy, tylko
format wypisu następnych zapytań. W jednym wywołaniu podajesz je w kolejności (`sqlite3 baza.db ".mode
json" "SELECT ..."` — najpierw ustaw format, potem zapytaj), a w skrypcie/potoku często wygodniej flagą
(`-json`), która robi to samo bez polecenia kropkowego.

Formaty wyniku dobiera się do CELU. Do PROGRAMU: `json` (+`jq`) albo `csv` (do arkusza/`duckdb`). Do
CZŁOWIEKA w terminalu: `box`/`table` (ramki, czytelne dla wąskich tabel) albo `line` (pole na wiersz,
czytelne dla rekordów z wieloma szerokimi kolumnami). Do DOKUMENTU: `markdown` albo `html`. Do MIGRACJI/
kopii: `insert` (wynik jako instrukcje `INSERT`) albo `.dump` (cały schemat + dane jako SQL). Wybór
formatu to nie kosmetyka — zła (np. domyślny `list` z `|` do skryptu oczekującego CSV) generuje trudne
błędy parsowania w kroku dalej. Ustawiaj format ŚWIADOMIE pod odbiorcę wyniku.

## 5b. SQLite jako silnik wbudowany: współbieżność, WAL, i kiedy coś innego

SQLite nie jest „małym PostgreSem" — to INNY model: baza wbudowana, jeden plik, brak procesu serwera.
Konsekwencje decydują, kiedy SQLite pasuje, a kiedy nie. WSPÓŁBIEŻNOŚĆ: domyślnie zapis blokuje CAŁĄ
bazę (jeden piszący naraz; wielu czytających OK, gdy nikt nie pisze). Tryb WAL (`PRAGMA journal_mode=
WAL`) poprawia to znacząco — czytający nie blokują piszącego i odwrotnie — ale nadal JEDEN piszący.
Dlatego SQLite jest doskonały dla: aplikacji jednoprocesowej, danych lokalnych, konfiguracji, cache,
zbiorów pośrednich, odczytu współbieżnego — a słaby dla: wielu procesów piszących intensywnie
równocześnie (tam PostgreSQL). WAL zostawia pliki `baza.db-wal`/`-shm` — o czym trzeba pamiętać przy
kopiowaniu (sekcja 3): kopiuj przez `.backup`/`.dump`, nie surowe `cp` w trakcie zapisu.

Granica z `duckdb` przebiega gdzie indziej: SQLite jest WIERSZOWY (dobry do OLTP — pojedyncze wiersze,
transakcje, punktowe zapytania), DuckDB KOLUMNOWY (dobry do OLAP — agregacje na milionach wierszy,
`GROUP BY`, analityka, czytanie CSV/Parquet WPROST bez importu). Reguła: „aplikacja zapisuje i czyta
rekordy" → SQLite; „analizuję duży zbiór CSV/Parquet agregacjami" → DuckDB; „wielu klientów pisze naraz
do wspólnej bazy" → PostgreSQL. Na tym serwerze wszystkie trzy są dostępne — dobór silnika do wzorca
dostępu jest ważniejszy niż przyzwyczajenie. `usql`/`dbmate` (skill `administracja-baz-danych`)
obsługują SQLite tym samym interfejsem co inne bazy, gdy chcesz uniwersalnego klienta/migracji.

## 6. Łączenie z innymi programami serwera

- **`duckdb`** — SQL na CSV/Parquet bez importu, analityka kolumnowa (gdy SQLite za wolny na agregacje).
- **`usql`/`dbmate`** (`administracja-baz-danych`) — uniwersalny klient i migracje, obsługują SQLite
  (`sqlite:./baza.db`).
- **PostgreSQL** — baza serwerowa wielu klientów (gdy SQLite nie wystarcza przy współbieżnym zapisie).
- **`jq`** — obróbka `-json`/`.mode json`; **arkusz/`duckdb`** — `csv`.
- **`pandoc`/dokumentacja** — `-markdown` daje gotowe tabele do wklejenia.
- **`bramka`** — sam SQL nie jest „kodem" bramki; skrypt (Python/JS) używający sqlite przechodzi przez
  `bramka` jak każdy kod.
- **Weryfikacja:** kod wyjścia, `PRAGMA integrity_check` (spójność), `EXPLAIN QUERY PLAN` (wydajność),
  `.schema`/`PRAGMA table_info` (struktura), `.dump` do porównania zawartości.

## 7. Wydajność

- **Transakcje!** Osobne INSERT-y to osobne transakcje z fsync — DUŻO wolniejsze niż `BEGIN ... COMMIT`
  wokół wsadu (przepis 10). To najczęstszy błąd wydajnościowy: 10000 pojedynczych INSERT vs jeden
  wsad w transakcji to różnica rzędów wielkości.
- **Indeksy** — wolne zapytanie z `WHERE`/`JOIN`/`ORDER BY` → `EXPLAIN QUERY PLAN` → dodaj indeks
  (przepis 7). `SCAN` całej tabeli na dużych danych jest kosztowny.
- **WAL** (`journal_mode=WAL`) poprawia współbieżność odczyt/zapis; rozważ dla bazy używanej przez
  aplikację z równoległymi odczytami.
- **`duckdb` dla analityki** — SQLite (wierszowy) jest wolny na agregacjach milionów wierszy; DuckDB
  (kolumnowy) tam wygrywa wielokrotnie.
- **`.import` dużych CSV** owiń w transakcję (sqlite3 robi to dla `.import`, ale przy własnym wsadzie —
  pamiętaj); rozważ `PRAGMA synchronous=OFF` TYLKO dla jednorazowego ładowania (ryzykowne przy awarii).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `.import`: „expected N columns but found M" | kolumny CSV ≠ kolumny tabeli (pozycyjnie) | tabela pasująca do CSV / `--skip 1` / import do tabeli bez `id` (przepis 3) |
| klucz obcy nie egzekwowany | `foreign_keys` domyślnie WYŁĄCZONE | `PRAGMA foreign_keys=ON` w każdej sesji |
| wsad INSERT bardzo wolny | każdy INSERT osobną transakcją (fsync) | owiń w `BEGIN ... COMMIT` (przepis 10) |
| zapytanie wolne na dużej tabeli | `SCAN` (brak indeksu) | `EXPLAIN QUERY PLAN` → dodaj indeks (przepis 7) |
| kopia `cp baza.db` niespójna | aktywny WAL / zapis w trakcie | `.backup`/`.dump`, nie surowe `cp` (sekcja 3) |
| „database is locked" | inny proces pisze (blokada) | `-readonly` do odczytu; WAL dla współbieżności; poczekaj/ponów |
| wynik nie parsuje się dalej | zły `.mode` (domyślny `|` zamiast CSV/JSON) | ustaw format pod odbiorcę (`-json`/`-csv`, sekcja 5a) |
| agregacja milionów wierszy wolna | SQLite jest wierszowy | użyj `duckdb` (kolumnowy) |
| `Permission denied` na `~` | baza/eksport w `~` (0750) | `$TMPDIR`/projekt |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; bazy i eksporty tam/w projekcie, nie w `~`.
2. Tylko odczyt → `-readonly` (bezpieczeństwo, brak blokady innego procesu).
3. Format wyniku pod odbiorcę: `-json`+`jq` (skrypt), `-csv` (arkusz), `-markdown`/`-box` (raport).
4. Import CSV: kolumny CSV = kolumny tabeli (pozycyjnie); `--skip 1` na nagłówek (przepis 3).
5. Wsad: `BEGIN ... COMMIT` (wydajność); `.read PLIK` dla skryptów SQL.
6. Wolne zapytanie → `EXPLAIN QUERY PLAN` → indeks na `WHERE`/`JOIN`/`ORDER BY`.
7. Klucze obce → `PRAGMA foreign_keys=ON` (domyślnie OFF).
8. Kopia → `.backup`/`.dump` (spójne przy WAL), nie surowe `cp`.
9. Analityka dużych zbiorów/CSV/Parquet → `duckdb`; wielu piszących → PostgreSQL.
10. Weryfikacja: `PRAGMA integrity_check`, `.schema`, kod wyjścia.

## 10. Ścieżka nauki

1. **Zapytania i formaty.** Przepisy 1–2 + sekcja 5a: SQL vs polecenia kropkowe, `.mode`; dobór formatu
   pod odbiorcę.
2. **Dane w i na zewnątrz.** Przepisy 3–5: import CSV (pułapka kolumn!), eksport, `.dump`/`.backup`.
3. **Bezpieczeństwo i integralność.** Przepisy 6, 11: `-readonly`, `PRAGMA` (foreign_keys, integrity).
4. **Wydajność.** Przepisy 7, 10 + sekcja 7: `EXPLAIN QUERY PLAN`, indeksy, transakcje.
5. **Funkcje zaawansowane.** Przepisy 8–9: JSON, FTS5 — SQLite jako baza dokumentowa/wyszukiwarka.
6. **Model silnika.** Sekcja 5b: współbieżność/WAL; kiedy SQLite, kiedy `duckdb`, kiedy PostgreSQL.
7. **Integracja.** Sekcja 6: `duckdb`/PostgreSQL/`usql`/`jq`; dobór silnika do wzorca dostępu, nie do
   przyzwyczajenia.

## Licencja

SQLite: **domena publiczna** (public domain) — całkowita swoboda użycia, modyfikacji i redystrybucji,
także komercyjnie, bez jakichkolwiek warunków ani obowiązku atrybucji. Bazy i dane są w całości Twoje,
a sam format pliku SQLite jest stabilny i wstecznie kompatybilny od lat.

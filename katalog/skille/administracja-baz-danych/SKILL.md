---
name: administracja-baz-danych
description: "Paczka trzech narzędzi administracji bazami SQL — dbmate (migracje schematu niezależne od języka aplikacji, sterowniki PostgreSQL/MySQL/SQLite/ClickHouse), usql (jeden klient wiersza poleceń do PostgreSQL/MySQL/SQLite/SQL Server/Oracle/ClickHouse/DuckDB) i pgbadger (raport HTML/tekstowy/JSON z dziennika PostgreSQL — najwolniejsze zapytania, blokady, pliki tymczasowe). Sięgaj po tę paczkę przy zarządzaniu schematem bazy klienta, szybkiej inspekcji danych bez GUI, eksporcie wyników do CSV/JSON, albo audycie wydajności zapytań z realnego dziennika serwera. Wyzwalacze: „migracja schematu bazy\", „up/down migracji\", „klient SQL z wiersza poleceń\", „jeden klient do wielu baz\", „raport wolnych zapytań PostgreSQL\", „analiza dziennika Postgresa\"."
license: dbmate (MIT), usql (MIT), pgbadger (PostgreSQL License, zbliżona do MIT/BSD) — bez ograniczeń użycia komercyjnego.
---

# administracja-baz-danych — dbmate, usql, pgbadger

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

Trzy uzupełniające się narzędzia do pracy z bazami SQL na serwerze Danaco:

- **`dbmate` 2.36.0** — migracje schematu: pliki `.sql` z sekcjami `-- migrate:up` /
  `-- migrate:down`, niezależne od frameworka i języka aplikacji. Sterowniki: PostgreSQL,
  MySQL/MariaDB, SQLite, ClickHouse.
- **`usql` 0.19.19** — jeden, uniwersalny klient wiersza poleceń zamiast osobnego
  `psql`/`mysql`/`sqlite3` per silnik. Obsługuje PostgreSQL, MySQL, SQLite, SQL Server, Oracle,
  ClickHouse, DuckDB; polecenia „backslash" jak w `psql` (`\dt`, `\l`), wyjście w tabeli, CSV,
  JSON, HTML.
- **`pgbadger` 13.2** — analiza dziennika PostgreSQL: raport HTML/tekst/JSON z najwolniejszymi
  zapytaniami, statystyką połączeń, blokad, plików tymczasowych.

**Mocne strony (zweryfikowane w tej sesji):**
- Pełny cykl `dbmate new` → edycja SQL → `up` → `status` → `down` → `up` — migracja poniżej 2 ms
  na operację, w pełni odwracalna, na SQLite BEZ potrzeby serwera bazy (przepis 1).
- `usql` działa identycznie na PostgreSQL (TCP) i SQLite tym samym poleceniem `-c`, a wynik
  eksportuje do CSV/JSON dla dalszej obróbki (`jq`).
- `pgbadger` z realnego dziennika (nie próbki) dał precyzyjne liczby: 158 zapytań, 73 unikalne
  znormalizowane, 57 ms łącznego czasu — w ~2 s.

**Kiedy NIE używać i czym zastąpić — na tym serwerze:**
- Pełny, interaktywny klient z podświetlaniem i historią specyficzną dla PostgreSQL → `psql`
  (skill `postgresql-narzedzia-cli`); `usql` jest uniwersalny kosztem głębi funkcji jednego
  silnika.
- Praca tylko z jednym plikiem SQLite bez migracji → `sqlite3` (skill `sqlite3`) wystarcza.
- Migracje ZINTEGROWANE z frameworkiem aplikacji (Django `manage.py migrate`, skill `python-web`)
  → mechanizm frameworka, nie osobny `dbmate` równolegle.
- Analiza logów aplikacyjnych ogólnie (nie samego PostgreSQL) → `lnav` (program systemowy).

## 2. Ścieżki na serwerze

| Narzędzie | Ścieżka / wersja | Rejestr |
|---|---|---|
| `dbmate` | w PATH, wersja 2.36.0 | `/danaco-nexus/danaco-programs/katalog/rejestr/dane.json` |
| `usql` | w PATH, wersja 0.19.19 | `dane.json` |
| `pgbadger` | w PATH, wersja 13.2 | `dane.json` |
| Skill | `/danaco-nexus/danaco-programs/katalog/skille/administracja-baz-danych/` (+ `references/`, `proby/`) | dział `dane` |

Powiązane narzędzia natywne PostgreSQL (`initdb`, `pg_ctl`, `pg_dump`, `psql`) opisuje skill
`postgresql-narzedzia-cli` — `dbmate`/`usql` są warstwą wyższego poziomu budowaną NA nich
(`dbmate dump` woła pod spodem `pg_dump`).

## 3. Pliki tymczasowe, cache i prywatny klaster testowy

- **Próby i eksperymenty rób w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/admin/tmp`** (podkatalog na
  zadanie). NIGDY w `~` (od 29.09.2026 `~` jest 0750 — `Permission denied` przy zakładaniu pliku)
  ani w `/danaco-nexus/danaco-programs`. Wyniki pracy — w katalogu projektu.
- **Do testów `dbmate`/`usql` NIE potrzebujesz serwera** — użyj SQLite (`DATABASE_URL=sqlite:./demo.db`,
  `usql "sqlite:./x.db"`). To najtańsza droga weryfikacji migracji i klienta (przepisy 1–4).
- **Do testów funkcji specyficznych dla PostgreSQL** (`pgbadger`, `dbmate dump` przez `pg_dump`,
  gniazdo Unix) załóż WŁASNY, prywatny klaster w `$TMPDIR` — produkcyjny `postgres` systemowy jest
  niedotykalny (zasada serwera):
  ```bash
  initdb -D "$TMPDIR/pg/dane" -U demo --auth=trust
  pg_ctl -D "$TMPDIR/pg/dane" -l "$TMPDIR/pg/srv.log" \
    -o "-p 5610 -k $TMPDIR/pg/run -c listen_addresses='127.0.0.1' \
        -c log_min_duration_statement=0 -c logging_collector=on \
        -c log_directory=$TMPDIR/pg/logi" start
  ```
  Wzorzec identyczny jak w skillu `postgresql-narzedzia-cli`. **Zawsze sprzątaj:**
  `pg_ctl -D "$TMPDIR/pg/dane" stop -m fast` i usuń katalog — pusty klaster waży ~47 MB.
- **`log_min_duration_statement=0`** loguje KAŻDE zapytanie — dla `pgbadger` w teście to dobre,
  na produkcji klienta z ruchem to lawina danych; tam ustaw próg (np. `100` ms).

## 3a. Wiedza dziedzinowa: dobra migracja i rzetelny audyt

### Kryteria dobrej migracji (sprawdzaj przed `dbmate up` na produkcji)

1. **Odwracalna** — `-- migrate:down` naprawdę cofa `up` (test: `up` → `down` → `up` na kopii).
   Wyjątek świadomy: usunięcie kolumny z danymi — `down` odtworzy kolumnę, ale nie dane; zapisz
   to w komentarzu migracji i zrób kopię (`pg_dump -t tabela`) przed wdrożeniem.
2. **Krótkie blokady** — każda zmiana DDL bierze blokadę tabeli. Groźna nie jest sama zmiana, lecz
   **kolejka**: `ALTER TABLE` czeka na długą transakcję czytającą, a za nim stają WSZYSTKIE kolejne
   zapytania aplikacji (pomiar w przepisie 17: zwykły `SELECT` po kluczu czekał 6 s). Każda migracja
   PostgreSQL na tabeli z ruchem zaczyna się od `SET lock_timeout = '2s';` — lepiej, żeby migracja
   padła i została ponowiona, niż żeby zatrzymała aplikację.
3. **Bez przepisywania dużej tabeli** — zmiany „tylko metadane” trwają milisekundy, przepisanie
   tabeli trwa proporcjonalnie do rozmiaru i trzyma blokadę wyłączną przez cały czas (przepis 18).
4. **Wdrożenie w dwóch krokach (expand/contract)** dla zmian niezgodnych wstecz: (a) dodaj nową
   kolumnę/tabelę i pisz do obu, (b) przenieś dane partiami, (c) przełącz odczyt w aplikacji,
   (d) dopiero w następnym wydaniu usuń stare. Zmiana nazwy kolumny w jednej migracji = przestój
   dla starej wersji aplikacji, która jeszcze działa w czasie wdrożenia.
5. **Jedna sprawa na migrację** — mały plik łatwiej cofnąć, a przy błędzie wiadomo, co nie przeszło.
6. **Dane osobno od schematu** — masowe `UPDATE` milionów wierszy w migracji to jedna długa
   transakcja (blokady wierszy, rozrost WAL); rób je partiami poza migracją albo w migracji
   `transaction:false` z pętlą po zakresach `id`.

### Kryteria rzetelnego audytu `pgbadger`

- **Optymalizuj według „Queries that took up the most time”** (suma czasu), nie według „Slowest
  queries”. Najwolniejsze pojedyncze wpisy to zwykle czekanie na blokadę albo jednorazowe operacje
  (w przepisie 20 pierwsze miejsca „Slowest” zajęły `pg_sleep` i migracja czekająca na blokadę);
  suma czasu wskazała dwa zapytania wykonane po 344 razy (48,9 s i 31,2 s).
- **Próg logowania**: `log_min_duration_statement` na produkcji 100–250 ms (0 tylko w testach —
  lawina danych i dane osobowe w logu). Zapytania szybsze od progu są niewidoczne dla raportu —
  „brak problemu” w raporcie to „brak problemu powyżej progu”.
- **Ustawienia, bez których raport jest ślepy**: `log_lock_waits=on` (sekcja Locks),
  `log_temp_files=0` (sortowania na dysku — sygnał za małego `work_mem` albo brakującego indeksu),
  `log_checkpoints=on`, `log_autovacuum_min_duration=0`, a `log_line_prefix` z użytkownikiem i bazą,
  np. `'%m [%p] user=%u,db=%d,app=%a,client=%h '` — domyślny PG 18 to tylko `%m [%p] ` (sprawdzone),
  wtedy raport nie rozbije ruchu na bazy i aplikacje.
- **Okno czasu**: raport z 5 minut po restarcie nie jest reprezentatywny; bierz co najmniej typowy
  dzień roboczy (`-b`/`-e` dla porównań przed/po).
- **Przed/po**: każdą poprawkę (indeks, zmiana zapytania) potwierdź drugim raportem z tym samym
  obciążeniem — w przepisie 20 jeden indeks podniósł przepustowość z 17 do 170 tps.

## 4. Przegląd poleceń i opcji

### dbmate — polecenia i opcje globalne (z `--help`)

| Polecenie | Działanie |
|---|---|
| `new, n NAZWA` | nowy plik migracji ze szkieletem `-- migrate:up`/`-- migrate:down` |
| `up` | zakłada bazę (jeśli trzeba) i stosuje wszystkie oczekujące migracje |
| `create` / `drop` | zakłada / usuwa bazę |
| `migrate` | stosuje oczekujące migracje (bez zakładania bazy) |
| `rollback`, `down` | cofa OSTATNIĄ migrację |
| `status` | lista zastosowanych/oczekujących |
| `dump` | zapisuje schemat do pliku (`dbmate dump -- --extra-flag` przekazuje flagi do `pg_dump`/`mysqldump`) |
| `load` | wczytuje plik schematu do bazy |
| `wait` | czeka aż baza odpowie (skrypty startowe) |

Opcje globalne: `-u/--url`, `--driver`, `-e/--env` (domyślnie `DATABASE_URL`), `--env-file`
(domyślnie `.env`), `-d/--migrations-dir` (`./db/migrations`), `--migrations-table`
(`schema_migrations`), `-s/--schema-file` (`./db/schema.sql`), `--no-dump-schema`, `--wait`
(+ `--wait-timeout`/`--wait-interval`).

### usql — kluczowe flagi

`-c "SQL"` (pojedyncze polecenie), `-f PLIK` (skrypt), `-o PLIK` (wyjście do pliku),
`--csv`, `--json`, `-H/--html`, `-x` (rozszerzony układ), `-F` (separator pól), `-t` (tylko wiersze),
`-1` (jedna transakcja), `-X` (bez skryptów startowych), `-N NAME=DSN` (nazwane połączenia),
`-P VAR=ARG` (opcje druku). Polecenia meta: `\dt` (tabele), `\l` (bazy), `\d TABELA` (opis),
`\g` (wykonaj), `\q` (wyjście).

### pgbadger — kluczowe opcje

`-o/--outfile` (plik wyniku), `-x/--extension` (`text`, `html`, `bin`, `json`), `-f/--format`
(typ logu: `syslog`, `stderr`, `jsonlog`...), `-p/--prefix` (własny `log_line_prefix`),
`-b/--begin`, `-e/--end` (zakres czasu), `-t/--top` (ile zapytań, domyślnie 20),
`-j/--jobs` (równolegle w jednym logu), `-J/--Jobs` (równolegle wiele logów), `-I/--incremental`
(+ `-l/--last-parsed`, `-R/--retention`), `-q/--quiet`, `-P/--no-prettify`.

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `. /etc/profile.d/51-danaco-cache.sh; . /danaco-nexus/danaco-programs/katalog/sciezki.sh;
export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Próby: `$TMPDIR/adm-db/`.

### Przepis 1 — pełny cykl migracji na SQLite (bez serwera) — ZWERYFIKOWANE
```bash
export DATABASE_URL="sqlite:./demo.db"
dbmate new utworz_klientow            # Creating migration: db/migrations/2026..._utworz_klientow.sql
# w pliku wpisz w sekcji up: CREATE TABLE klienci (...);  w down: DROP TABLE klienci;
dbmate up                             # Creating: ./demo.db  Applying: ...  Writing: ./db/schema.sql
dbmate status                         # [X] ...  Applied: 1  Pending: 0
```
Zweryfikowano cały cykl na SQLite — baza zakładana automatycznie, migracja w ~1 ms, `schema.sql`
zapisany. To najtańszy sposób nauki i weryfikacji `dbmate` na serwerze — nie wymaga PostgreSQL.

### Przepis 2 — cofnięcie migracji, pełna odwracalność — ZWERYFIKOWANE (na PostgreSQL)
```bash
dbmate down       # Rolling back: ..._utworz_klientow.sql  Rolled back in ~1.3ms
```
Sekcja `-- migrate:down` (`DROP TABLE klienci`) wykonana, `schema.sql` cofnięty do stanu sprzed
migracji. Odwracalność potwierdzona w praktyce, nie tylko deklaratywnie.

### Przepis 3 — `usql`: jeden klient, ten sam SQL na PostgreSQL i SQLite — ZWERYFIKOWANE
```bash
usql "sqlite:./demo.db" -c "INSERT INTO klienci(nazwa) VALUES('Danaco'); SELECT * FROM klienci;"
usql "postgres://demo@127.0.0.1:5610/baza?sslmode=disable" -c "SELECT 1 AS jedynka;"
```
Ta sama składnia wywołania, inny schemat URI. Zweryfikowano tabelę wynikową na obu silnikach —
zespół uczy się JEDNEGO klienta zamiast wielu.

### Przepis 4 — `usql`: eksport do CSV i JSON (do `jq`/arkusza) — ZWERYFIKOWANE
```bash
usql "sqlite:./demo.db" --csv  -c "SELECT * FROM klienci;"   # id,nazwa\n1,Danaco
usql "sqlite:./demo.db" --json -c "SELECT * FROM klienci;"   # [{"id":1,"nazwa":"Danaco"}]
usql "sqlite:./demo.db" --json -c "SELECT * FROM klienci;" | jq '.[].nazwa'
```
Zweryfikowano dokładny format CSV i JSON. `--json` + `jq` to gotowy potok do skryptów; `--csv`
wprost do arkusza/`duckdb`.

### Przepis 5 — `usql`: wyjście do pliku i polecenia meta — ZWERYFIKOWANE
```bash
usql "sqlite:./demo.db" -o wynik.txt -c "SELECT COUNT(*) FROM klienci;"   # zapis do wynik.txt
usql "sqlite:./demo.db" -c '\dt'                                          # lista tabel (jak psql)
```
`\dt`/`\l`/`\d TABELA` działają jak w `psql` — znajomy interfejs eksploracji schematu.

### Przepis 6 — PUŁAPKA: `usql` ignoruje `?host=`/`?port=` dla gniazda Unix — ZWERYFIKOWANE
```bash
usql "postgres://demo@?host=/sciezka/run&port=5610&dbname=baza&sslmode=disable" -c "SELECT 1;"
#  -> error: dial tcp 127.0.0.1:5432: connect: connection refused
```
`usql` ZIGNOROWAŁ `host`/`port` z query stringu i próbował domyślnego TCP 5432 — mimo że TEN SAM
zapis działa w `dbmate` i `psql`. **Dla `usql` do PostgreSQL zawsze podawaj TCP wprost w części
autorytatywnej URL** (`postgres://user@host:port/baza`), nie licz na konwencję query-string.

### Przepis 7 — `dbmate dump`/`load`: schemat do pliku i z powrotem — ZWERYFIKOWANE
```bash
export DATABASE_URL="sqlite:./demo.db"
dbmate dump                    # Writing: ./db/schema.sql (pełny schemat + wpisy schema_migrations)
dbmate load                    # odtwarza bazę z db/schema.sql (szybciej niż seria migracji)
```
Dla PostgreSQL `dump` deleguje do `pg_dump` (nagłówek `-- Dumped by pg_dump version 18.6`,
`SET client_encoding='UTF8'`) — nie własny, niepełny mechanizm. `schema.sql` w repozytorium to
punkt odniesienia „jak wygląda baza po wszystkich migracjach".

### Przepis 8 — `dbmate wait`: bramka gotowości bazy w skrypcie startowym — ZWERYFIKOWANE
```bash
dbmate wait && dbmate up       # kontynuuj dopiero, gdy baza przyjmuje połączenia
```
Kod 0, gdy baza gotowa. W skrypcie startowym (kontener aplikacja+baza) POWSTRZYMUJE `up` zamiast
zgadywać `sleep` — koniec z „migracja odpaliła zanim baza wstała".

### Przepis 9 — `pgbadger`: raport HTML z realnego dziennika — ZWERYFIKOWANE
```bash
pgbadger "$TMPDIR/pg/logi/postgresql-"*.log -o raport.html
```
Zweryfikowano na realnym dzienniku 76 KB (`log_min_duration_statement=0`, 250 zapytań) → raport
HTML ~1,6 MB z wykresami i statystykami — kompletny dokument audytu wydajności z JEDNEGO polecenia.

### Przepis 10 — `pgbadger -x text`: ten sam dziennik w terminalu — ZWERYFIKOWANE
```bash
pgbadger -x text "$TMPDIR/pg/logi/postgresql-"*.log -o raport.txt
```
Zweryfikowano: `Number of unique normalized queries: 73`, `Number of queries: 158`, `Total query
duration: 57ms`. ZNORMALIZOWANE zapytania (parametry `'Test1'`/`'Test2'` zwinięte do wzorca) dają
realny obraz różnorodności zapytań, nie mylą jej z liczbą surowych wywołań. Format tekstowy do
szybkiego podglądu w CI bez przeglądarki. **Uczciwe ograniczenie:** raport tekstowy zawiera wprost
`Hourly statistics ... Report not supported by text format` — wykresy godzinowe tylko w HTML.

### Przepis 11 — `pgbadger` tylko najwolniejsze zapytania (`-t`)
```bash
pgbadger -x text -t 5 "$TMPDIR/pg/logi/postgresql-"*.log -o top5.txt
```
`-t 5` ogranicza raport do 5 najcięższych wzorców zapytań (domyślnie 20) — zwięzły przegląd „co
optymalizować najpierw" bez całego dokumentu.

### Przepis 12 — `pgbadger` przyrostowo (`-I`) dla stałego monitoringu
```bash
pgbadger -I -O "$TMPDIR/pg/raporty" -l "$TMPDIR/pg/last.txt" "$TMPDIR/pg/logi/"*.log
```
Tryb przyrostowy (`-I`) + `-l` (znacznik ostatniego przetworzonego miejsca) buduje raporty
dzień po dniu, doczytując tylko nowe wpisy — do cyklicznego audytu bazy klienta bez przetwarzania
całego dziennika od nowa.

### Przepis 13 — `dbmate` z bazą w innym katalogu i innej tabeli migracji
```bash
dbmate -d ./migracje --migrations-table moje_migracje -u "sqlite:./app.db" up
```
`-d` zmienia katalog migracji, `--migrations-table` nazwę tabeli rejestrującej — przydatne, gdy
w jednej bazie żyje kilka niezależnych zestawów migracji (np. rdzeń i wtyczka).

### Przepis 14 — `usql`: skrypt SQL z pliku (`-f`) — ZWERYFIKOWANE
```bash
printf 'SELECT 10+5 AS wynik;\nSELECT 2*21 AS drugie;\n' > skrypt.sql
usql "sqlite:./demo.db" -f skrypt.sql        # wykonuje kolejno oba zapytania, po jednym wyniku
```
Zweryfikowano: oba zapytania wykonane, dwa wyniki (15, 42). `-f` uruchamia gotowy skrypt (seed,
zestaw raportów) jednym wywołaniem — taniej niż pętla osobnych `-c`. Dodaj `-1`, by całość poszła
w jednej transakcji.

### Przepis 15 — PUŁAPKA: sterownik DuckDB NIE jest wkompilowany w tę wersję `usql` — ZWERYFIKOWANE
```bash
usql "duckdb:./analiza.duckdb" -c "SELECT 1;"
#  -> error: duckdb: driver not available   (podpowiada rekompilację z tagiem 'duckdb')
```
Mimo że DuckDB figuruje na liście obsługiwanych baz `usql`, **ta binarka na serwerze nie ma
wkompilowanego sterownika DuckDB** (zweryfikowane). Do DuckDB użyj samodzielnego programu
`duckdb` (skill `duckdb`). Wniosek ogólny: zanim oprzesz się na rzadszym sterowniku `usql`
(Oracle, SQL Server, ClickHouse), sprawdź go krótkim `-c "SELECT 1"` — potwierdzone działają
PostgreSQL (TCP) i SQLite.

### Przepis 16 — migracja poza transakcją i pionowy podgląd rekordu — ZWERYFIKOWANE
```bash
# dbmate: wyłącz transakcję dla poleceń, które nie mogą działać w transakcji
#   (np. CREATE INDEX CONCURRENTLY w PostgreSQL) — nagłówek sekcji up:
#   -- migrate:up transaction:false
dbmate up                                    # zweryfikowano: składnia rozpoznana, migracja zastosowana
# usql: rozszerzony (pionowy) układ dla szerokich tabel, jak \x w psql
usql "sqlite:./tx.db" -x -c "SELECT 1 AS id, 'Danaco' AS nazwa, 'aktywny' AS status;"
#   -[ RECORD 1 ]-----
#    id     | 1
#    nazwa  | Danaco
#    status | aktywny
```
`-- migrate:up transaction:false` (zweryfikowane, migracja zastosowana) jest niezbędne dla
poleceń DDL, których PostgreSQL nie wykonuje w transakcji — bez tego `dbmate` owija migrację
w transakcję i takie polecenie pada. `usql -x` rozbija wiersz na pary „kolumna | wartość" —
czytelne dla tabel z wieloma kolumnami, gdzie zwykła tabela nie mieści się w terminalu.

### Przepis 17 — kolejka blokad i `lock_timeout` (PostgreSQL) — ZWERYFIKOWANE 02.10.2026

Prywatny klaster PG 18.6, tabela `zamowienia` 2 mln wierszy (181 MB). Sesja A trzyma otwartą
transakcję czytającą (`BEGIN; SELECT count(*) FROM zamowienia; SELECT pg_sleep(8); COMMIT;`),
migracja `ALTER TABLE zamowienia ADD COLUMN rabat numeric;` startuje sekundę później, a sekundę po
niej inny klient wykonuje `SELECT … WHERE id=5`:

| Wariant migracji | Migracja | `SELECT` innego klienta |
|---|---|---|
| bez `lock_timeout` | czekała 7,05 s | **czekał 6,05 s** (zablokowany za migracją) |
| `SET lock_timeout = '2s';` na początku sekcji up | `pq: canceling statement due to lock timeout (55P03)` po 2,03 s | czekał 1,03 s |

```sql
-- migrate:up
SET lock_timeout = '2s';
ALTER TABLE zamowienia ADD COLUMN rabat numeric;
-- migrate:down
ALTER TABLE zamowienia DROP COLUMN rabat;
```
Po błędzie 55P03: znajdź blokującego (`SELECT pid, state, xact_start, query FROM pg_stat_activity
WHERE state <> 'idle' ORDER BY xact_start;`) i ponów migrację, gdy długa transakcja się skończy.

### Przepis 18 — które zmiany schematu są tanie, a które przepisują tabelę — ZWERYFIKOWANE

Ta sama tabela 2 mln wierszy, czasy z `dbmate up`:

| Migracja | Czas | Dlaczego |
|---|---|---|
| `ADD COLUMN kanal text NOT NULL DEFAULT 'www'` | **0,76 ms** | stała domyślna — tylko metadane (PG ≥ 11) |
| `ADD COLUMN publiczny_id uuid NOT NULL DEFAULT gen_random_uuid()` | **2,0 s** | funkcja zmienna — przepisanie tabeli pod blokadą wyłączną |
| `CREATE INDEX zam_utw_idx ON zamowienia (utworzono)` | 0,38 s | blokuje zapisy na czas budowy |
| `CREATE INDEX CONCURRENTLY …` z `-- migrate:up transaction:false` | 0,81 s | wolniej, ale zapisy działają w trakcie |
| `CREATE INDEX CONCURRENTLY …` bez `transaction:false` | błąd | `CREATE INDEX CONCURRENTLY cannot run inside a transaction block (25001)` |
| `ALTER COLUMN status SET NOT NULL` | 0,10 s | pełny skan pod blokadą; rośnie z rozmiarem |

Decyzje: na tabeli z ruchem indeks zawsze `CONCURRENTLY` w osobnej migracji `transaction:false`
(i `DROP INDEX CONCURRENTLY` w `down` też z `transaction:false`). Wartości z funkcji zmiennej —
dodaj kolumnę bez domyślnej, wypełnij partiami, potem ustaw `DEFAULT` i `NOT NULL`. `SET NOT NULL`
na dużej tabeli — najpierw `ADD CONSTRAINT … CHECK (kol IS NOT NULL) NOT VALID`, potem
`VALIDATE CONSTRAINT` (bez blokady wyłącznej), dopiero potem `SET NOT NULL`. Nieudany
`CONCURRENTLY` zostawia indeks `INVALID` — sprawdź `\d tabela` i usuń go przed ponowieniem.

### Przepis 19 — błąd w środku migracji: co zostaje w bazie i jak to rozpoznać — ZWERYFIKOWANE

```sql
-- migrate:up
ALTER TABLE zamowienia ADD COLUMN uwagi text;
ALTER TABLE zamowienia ADD CONSTRAINT kwota_dodatnia CHECK (kwota > 500);   -- część wierszy łamie
```
Wynik: `Error: pq: check constraint "kwota_dodatnia" … is violated by some row (23514)`, kod wyjścia
**2**, `dbmate status` → `[ ] …_blad.sql  Applied: 6  Pending: 1`, kolumna `uwagi` **nie istnieje**
(PostgreSQL wycofał całą transakcję migracji). Uwaga: `dbmate` wypisuje wiersz
`Applied: …_blad.sql in 607µs` PRZED komunikatem błędu — w skryptach sprawdzaj kod wyjścia, nie
`grep Applied`. W MySQL/MariaDB DDL nie jest transakcyjny, a w migracji `transaction:false` też nie —
tam pierwsza instrukcja zostaje, więc dziel migrację na pojedyncze instrukcje albo pisz je
idempotentnie (`ADD COLUMN IF NOT EXISTS`).

### Przepis 20 — audyt przed/po z `pgbench` i `pgbadger` — ZWERYFIKOWANE

```bash
# klaster z logowaniem jak w sekcji 3a (próg 50 ms, lock_waits, temp_files, checkpoints)
cat > obciazenie.sql <<'EOF'
\set k random(1, 50000)
SELECT sum(kwota) FROM zamowienia WHERE klient_id = :k;
SELECT count(*) FROM zamowienia WHERE status = 'nowe' AND kwota > 990;
SELECT * FROM zamowienia ORDER BY kwota DESC LIMIT 20;
EOF
nice -n 19 pgbench -h 127.0.0.1 -p PORT -U demo -n -c 4 -j 4 -T 20 -f obciazenie.sql app
pgbadger -q -x text -t 5 logi/*.log -o przed.txt
psql … -c "CREATE INDEX zam_kwota_idx ON zamowienia (kwota); ANALYZE zamowienia; SELECT pg_rotate_logfile();"
nice -n 19 pgbench … ; pgbadger -q -x text "$(ls -t logi/*.log | head -1)" -o po.txt
```
Wyniki: przed — 17 tps, średnie opóźnienie 235 ms; raport (2 207 wpisów, 2,1 s): 698 zapytań powyżej
progu, „most time” → `ORDER BY kwota DESC LIMIT ?` (344×, śr. 142 ms, razem 48,9 s) i `status = ? AND
kwota > ?` (344×, śr. 90 ms); 9 plików tymczasowych do 26,7 MiB (sortowanie bez indeksu przy
`work_mem=1MB`); sekcja Locks pokazała `AccessExclusiveLock` 7 s z przepisu 17. Po jednym indeksie
na `kwota` — **170 tps, 23,5 ms**, w nowym logu 1 zapytanie powyżej progu. Zapytanie po `klient_id`
(z indeksem) nie pojawiło się w raporcie wcale — było poniżej progu 50 ms.
`EXPLAIN (ANALYZE, BUFFERS)` przed decyzją o indeksie: `Parallel Seq Scan … Filter: (kwota > 990 AND
status = 'nowe')` → po indeksie `Bitmap Index Scan on zam_kwota_idx`.

## 6. Łączenie z innymi programami serwera

- **`postgresql-narzedzia-cli`** — `psql`/`pg_dump`/`pg_restore`/`initdb`/`pg_ctl` jako warstwa
  natywna; `dbmate`/`usql` budowane na niej. Prywatny klaster z sekcji 3 to wspólny wzorzec.
- **`sqlite3`** — dla samego SQLite bez migracji; `usql`/`dbmate` dokładają uniwersalny klient
  i migracje ponad `sqlite3`.
- **`jq`** — obróbka `usql --json` (przepis 4); **`duckdb`** — analiza CSV z `usql --csv`.
- **`python-web`** — jeśli aplikacja ma własny mechanizm migracji frameworka, NIE dubluj go
  `dbmate`; użyj jednego.
- **`lnav`** — przegląd surowych logów PostgreSQL zanim rzucisz je w `pgbadger`.
- **`bramka`** — sam SQL migracji nie jest „kodem" bramki, ale skrypt/aplikacja wywołująca
  `dbmate`/`usql` (Python/JS/Go) przechodzi przez `bramka` jak każdy kod; migracje trzymaj
  w repozytorium, by `bramka` widziała je w diffie zmiany.
- **Weryfikacja wyniku:** kod wyjścia (0 = sukces), `dbmate status` jako bramka stanu przed/po
  wdrożeniu, obecność i rozmiar pliku raportu `pgbadger`.

## 7. Wydajność

- **`dbmate`**: operacja migracji ~1–2 ms na SQLite/PostgreSQL — koszt pomijalny; wąskim gardłem
  jest sam SQL migracji (indeksy, `ALTER TABLE` na dużych tabelach), nie `dbmate`.
- **`usql`**: narzut startu klienta na pojedyncze `-c`; do wielu poleceń użyj `-f` (skrypt) albo
  sesji interaktywnej, nie pętli osobnych wywołań.
- **`pgbadger`**: ~2 s na dziennik 76 KB; dla dużych dzienników (GB) użyj `-j`/`-J` (równoległość)
  i `-I` (przyrostowo), by nie przetwarzać wszystkiego od nowa.
- **Prywatny klaster** ~47 MB pusty — sprzątaj po teście na współdzielonym dysku (91–92% zajęcia).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `dbmate`: `invalid url, have you set your --url flag or DATABASE_URL...` | brak `DATABASE_URL`/`-u` (env resetuje się między wywołaniami skryptu) | `export DATABASE_URL="..."` albo dodaj `-u "..."` do każdego wywołania |
| `usql`: `dial tcp 127.0.0.1:5432: connection refused` przy gnieździe Unix | `usql` ignoruje `?host=`/`?port=` w query stringu | podaj TCP wprost: `postgres://user@host:port/baza` (przepis 6) |
| `pgbadger`: pusty/mały raport | zły `-f/--format` albo `log_line_prefix` niezgodny z `-p` | dopasuj `-f` do typu logu i `-p` do `log_line_prefix` serwera |
| `pgbadger`: `Hourly statistics ... not supported by text format` | wykresy godzinowe tylko w HTML | użyj `-x html`, jeśli potrzebne wykresy |
| brak zapytań w raporcie `pgbadger` | `log_min_duration_statement` nie ustawione (nic nie logowane) | ustaw `log_min_duration_statement=0` (test) lub próg (produkcja) |
| `dbmate dump` błąd wersji | `pg_dump` innej wersji niż serwer docelowy | użyj `pg_dump` zgodnego z wersją serwera (na Danaco spójny PG 18) |
| migracja zastosowana „w połowie" | brak transakcyjności DDL (np. MySQL) albo błąd w środku pliku | rozbij na mniejsze migracje; dla PostgreSQL DDL jest transakcyjny |
| `usql`: hasło w URL widoczne w historii/procesach | hasło w części autorytatywnej URL | użyj `-W` (prompt) albo nazwanych połączeń `-N NAME=DSN`/pliku konfiguracji |
| inne zapytania aplikacji stoją podczas wdrożenia | `ALTER TABLE` w kolejce za długą transakcją | `SET lock_timeout = '2s';` w migracji (przepis 17) |
| `CREATE INDEX CONCURRENTLY cannot run inside a transaction block` | migracja w transakcji | `-- migrate:up transaction:false` (przepis 18) |
| skrypt uznał migrację za udaną mimo błędu | `dbmate` wypisuje `Applied:` przed błędem | sprawdzaj kod wyjścia (2 przy błędzie) i `dbmate status` |
| raport `pgbadger` bez podziału na bazy/użytkowników | domyślny `log_line_prefix` = `%m [%p] ` | prefiks z `user=%u,db=%d,app=%a,client=%h` (sekcja 3a) |
| `usql`: `duckdb: driver not available` | sterownik DuckDB nie wkompilowany w tę binarkę | użyj samodzielnego `duckdb` (przepis 15); potwierdzone w `usql`: PostgreSQL, SQLite |

## 9. Checklista

1. Środowisko: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
2. Test lekki (migracje/klient): SQLite (`sqlite:./x.db`), bez serwera.
3. Test funkcji PG (pgbadger, dump, gniazdo): prywatny klaster w `$TMPDIR`, NIE produkcja; sprzątanie zaplanowane.
4. `DATABASE_URL` ustawione albo `-u` w każdym wywołaniu `dbmate`.
5. `usql` do PostgreSQL: TCP w URL (nie `?host=`/`?port=`).
6. Migracje mają WYPEŁNIONĄ sekcję `down` (odwracalność) — sprawdź `dbmate status` przed/po.
6a. Migracja PostgreSQL na tabeli z ruchem: `SET lock_timeout`, indeksy `CONCURRENTLY` z `transaction:false`, bez funkcji zmiennej w `DEFAULT` (przepisy 17–18).
7. `pgbadger`: `log_min_duration_statement` ustawione; `-f`/`-p` zgodne z serwerem.
8. Hasła nie w gołym URL (prompt `-W` albo nazwane połączenia).
9. Schemat (`schema.sql`) i migracje w repozytorium (widoczne dla `bramka` i przeglądu).
10. Klaster testowy zatrzymany (`pg_ctl stop -m fast`) i usunięty.

## Licencja

`dbmate` (MIT), `usql` (MIT), `pgbadger` (PostgreSQL License — permisywna, zbliżona do BSD/MIT) —
wszystkie bez ograniczeń użycia komercyjnego.

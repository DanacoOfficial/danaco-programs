---
name: psql
description: "Konsola SQL PostgreSQL 18.6 do skryptów i pracy agenta: zapytania -c, pliki -f w jednej transakcji (-1) z -X -v ON_ERROR_STOP=1, wynik --csv albo -At do potoków, import i eksport CSV przez \\copy, zmienne -v z podstawianiem :'nazwa', \\gset, włączanie pgvector i PostGIS (CREATE EXTENSION vector, postgis). Używaj zawsze, gdy trzeba wykonać zapytanie albo migrację w bazie PostgreSQL projektu, wczytać lub wyeksportować CSV, sprawdzić schemat, nadać uprawnienia, zbudować wyszukiwanie wektorowe albo zapytanie przestrzenne, także gdy zlecenie mówi tylko o bazie Postgres. Inne silniki: usql, sqlite3, mariadb; praca ręczna z podpowiedziami: pgcli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0194
  program: psql
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# psql

`psql` (PostgreSQL 18.6) to podstawowy klient PostgreSQL. Dla agenta jest narzędziem nieinteraktywnym:
wykonuje zapytanie albo plik SQL, zwraca wynik w formacie do dalszej obróbki i kod wyjścia, na którym można
polegać. Pozostałe programy PostgreSQL w katalogu (`pg_dump`, `vacuumdb`, `pgbench` i inne) odsyłają tu po
podstawy połączenia i pisania skryptów.

## Kiedy psql, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zapytanie, migracja, uprawnienia, schemat w PostgreSQL | `psql` |
| import i eksport CSV tabeli lub wyniku zapytania | `psql` z `\copy` albo `--csv` |
| pgvector, PostGIS w bazie projektu | `psql` (`CREATE EXTENSION`), klaster z ustawionymi ścieżkami |
| ręczne przeglądanie bazy z podpowiedziami | `pgcli` |
| MySQL, MariaDB, SQL Server, kilka silników jednym klientem | `usql`, `mariadb` |
| plik SQLite | `sqlite3` |
| migracje wersjonowane up/down w repozytorium | `dbmate` |
| kopia bazy, odtworzenie | `pg_dump`, `pg_restore` |

## Połączenie z klastrem

Klastry projektów na serwerze słuchają na gnieździe w katalogu projektu, nie na `/var/run/postgresql`.
Porty 5432 i 5433 należą do usług serwera (produkcja), nie łącz się z nimi przy próbach.

```bash
psql -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep -X -c 'select version()'
export PGHOST=/danaco-nexus/danaco-projects/sklep/pg PGPORT=55432 PGUSER=admin PGDATABASE=sklep
```

Bez `-d` (albo `PGDATABASE`) `psql` łączy się z bazą o nazwie roli, więc w świeżym klastrze kończy się
błędem `database "admin" does not exist`. Hasło podawaj plikiem `PGPASSFILE` (prawa 0600), nigdy w poleceniu.

## Składnia do skryptów

```bash
psql -X -q -v ON_ERROR_STOP=1 -1 -d sklep -f migracja.sql
psql -X -At -d sklep -c "select count(*) from zamowienia"
psql -X --csv -d sklep -c "select * from klienci" > klienci.csv
```

| Opcja | Znaczenie i powód |
|---|---|
| `-X` | pomija `~/.psqlrc`; cudzy plik startowy zmienia format i zachowanie skryptu |
| `-v ON_ERROR_STOP=1` | przerywa na pierwszym błędzie i zwraca kod 3; bez niej wykonuje dalej i kończy kodem 0 |
| `-1` | cały plik `-f` w jednej transakcji: błąd wycofuje wszystko, nic nie zostaje w połowie |
| `-c SQL` | jedno polecenie; zmiennych `:nazwa` w nim nie podstawia |
| `-f PLIK` | plik SQL, z podstawianiem zmiennych i poleceniami `\` |
| `-At` | bez wyrównania i nagłówków: jedna wartość w wierszu, gotowa do `$(...)` |
| `--csv` | wynik w CSV z nagłówkiem i poprawnym cytowaniem |
| `-F ZNAK` | separator pól przy `-A` |
| `-q` | bez komunikatów `CREATE TABLE`, `INSERT 0 1` |
| `-o PLIK` | wynik do pliku |
| `-L PLIK` | dziennik sesji |
| `-h`, `-p`, `-U`, `-d` | katalog gniazda, port, rola, baza |

Kody wyjścia: 0 sukces, 1 błąd `psql` (np. brak pliku), 2 brak połączenia, 3 błąd SQL przy `ON_ERROR_STOP`.

## Zasady i pułapki

1. **Zawsze `-X -v ON_ERROR_STOP=1`, dla plików także `-1`.** Domyślnie `psql` po błędzie wykonuje kolejne
   polecenia i zwraca 0 (przepis 2): migracja zostaje w połowie, a skrypt uznaje ją za udaną.
2. **Zmienne tylko w `-f` i na wejściu standardowym.** `-v miasto='Łódź'` i w SQL `:'miasto'` (literał) albo
   `:"kolumna"` (identyfikator). W `-c` zapis `:'m'` daje błąd składni; użyj heredoc (przepis 4).
3. **`\copy` a `COPY`.** `\copy` czyta i pisze plik po stronie klienta, względem bieżącego katalogu; `COPY ...
   FROM 'plik'` działa po stronie serwera i wymaga `pg_read_server_files`. Agent używa `\copy`.
4. **Kodowanie CSV.** Klaster i klient pracują w UTF8; plik w CP1250 przekoduj przed importem (`iconv`) albo
   dodaj `ENCODING 'WIN1250'` w opcjach `\copy`.
5. **pgvector i PostGIS.** `CREATE EXTENSION vector` kończy się `extension "vector" is not available`, dopóki
   `postgresql.conf` klastra nie ma `extension_control_path` i `dynamic_library_path` ze ścieżkami
   `serwery/pgvector` i `serwery/postgis` (przepis 7). Szczegóły: `references/rozszerzenia.md`.
6. **`-c` z kilkoma poleceniami** to jedna transakcja niejawna; wypisuje tylko wynik ostatniego zapytania.
   Do wielu kroków użyj `-f` albo kilku `-c` (każde osobno, w kolejności).
7. **Zrzuty `pg_dump` w SQL** zaczynają się od `\restrict`; nie usuwaj tych wierszy, odtwarzaj przez
   `psql -X -v ON_ERROR_STOP=1 -1 -f zrzut.sql`.

## Przepisy

Przepisy zakładają klaster próbny skryptem `scripts/klaster-probny.sh` (gniazdo w katalogu przepisu, bez TCP,
ICU pl-PL, rola `admin`) i zatrzymują go w `trap`. Każdy przepis ma własny port.

### Przepis 1: plik SQL w jednej transakcji

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17300
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17300 PGUSER=admin PGDATABASE=postgres
printf 'create table a (id int);\nselect 1/0;\ncreate table b (id int);\n' > migracja.sql
psql -X -q -v ON_ERROR_STOP=1 -1 -f migracja.sql || echo kod=$?
echo tabel: $(psql -X -At -c "select count(*) from pg_tables where tablename in ('a','b')")
# limit: 300
# oczekiwane: kod=3
# oczekiwane: tabel: 0
```

Błąd w drugim poleceniu przerwał plik (kod 3), a `-1` wycofało także tabelę `a`.

### Przepis 2: bez ON_ERROR_STOP błąd przechodzi po cichu

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17301
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17301 PGUSER=admin PGDATABASE=postgres
printf 'create table a (id int);\nselect 1/0;\ncreate table b (id int);\n' > migracja.sql
psql -X -q -f migracja.sql 2>/dev/null; echo kod=$?
echo tabel: $(psql -X -At -c "select count(*) from pg_tables where tablename in ('a','b')")
# limit: 300
# oczekiwane: kod=0
# oczekiwane: tabel: 2
```

### Przepis 3: import i eksport CSV przez \copy

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17302
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17302 PGUSER=admin PGDATABASE=postgres
printf 'miasto,ludnosc\nWarszawa,1860000\nŁódź,655000\nKraków,800000\n' > miasta.csv
psql -X -q -v ON_ERROR_STOP=1 -c "create table miasta (miasto text, ludnosc int)" \
  -c "\copy miasta from 'miasta.csv' with (format csv, header true)"
psql -X -At -c "select string_agg(miasto, ',' order by miasto) from miasta"
psql -X -q -c "\copy (select * from miasta where ludnosc > 700000 order by 1) to 'duze.csv' with (format csv, header true)"
cat duze.csv
# limit: 300
# oczekiwane: Kraków,Łódź,Warszawa
# oczekiwane: Kraków,800000
```

Kolejność „Kraków, Łódź, Warszawa” to polskie sortowanie ICU; przy kolacji `C` Łódź trafiłaby na koniec.

### Przepis 4: zmienne -v i \gset

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17303
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17303 PGUSER=admin PGDATABASE=postgres
psql -X -q -At -v ON_ERROR_STOP=1 -v miasto='Łódź' <<'SQL'
select :'miasto' as nazwa, length(:'miasto') as dlugosc \gset
\echo miasto :nazwa ma :dlugosc znaki
SQL
# limit: 300
# oczekiwane: miasto Łódź ma 4 znaki
```

`:'miasto'` wstawia wartość jako bezpieczny literał SQL (z cytowaniem), a `\gset` zapisuje kolumny wyniku do
zmiennych o nazwach kolumn.

### Przepis 5: pgvector, indeks HNSW i najbliższy sąsiad

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17304 --rozszerzenia
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17304 PGUSER=admin PGDATABASE=postgres
psql -X -q -v ON_ERROR_STOP=1 -f $SKILL_DIR/scripts/wektory.sql
psql -X -At -c "select tytul from dok order by e <=> '[0.9,0.1,0]' limit 1"
psql -X -At -c "select extversion from pg_extension where extname = 'vector'"
# limit: 300
# oczekiwane: Faktury i płatności
# oczekiwane: 0.8.1
```

### Przepis 6: PostGIS, odległość w układzie EPSG:2180

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17305 --rozszerzenia
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17305 PGUSER=admin PGDATABASE=postgres
psql -X -q -v ON_ERROR_STOP=1 -c "create extension postgis"
psql -X -At -c "select round(ST_Distance(
  ST_Transform(ST_SetSRID(ST_MakePoint(21.012, 52.230), 4326), 2180),
  ST_Transform(ST_SetSRID(ST_MakePoint(19.945, 50.065), 4326), 2180)) / 1000) || ' km'"
# limit: 300
# oczekiwane: 252 km
```

Odległość Warszawa–Kraków liczona w metrach układu PL-1992 (EPSG:2180); w stopniach (4326) wynik byłby bez
sensu jako długość.

### Przepis 7: rozszerzenie niedostępne bez ścieżek

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17306
trap 'sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k' EXIT
export PGHOST=$PWD/k/sock PGPORT=17306 PGUSER=admin PGDATABASE=postgres
psql -X -v ON_ERROR_STOP=1 -c "create extension vector" 2>&1 || true
# limit: 300
# oczekiwane: extension "vector" is not available
```

### Przepis 8: migracja w bazie projektu

```bash przepis-bez-uruchomienia
# powód: wymaga działającego klastra projektu /danaco-nexus/danaco-projects/sklep/pg i pliku migracji projektu
psql -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U admin -d sklep -X -q -v ON_ERROR_STOP=1 -1 -f migracje/0007_rabaty.sql
```

## Weryfikacja wyniku

- Kod wyjścia `psql` sprawdzony (0, a przy `ON_ERROR_STOP` nie 3).
- Po migracji obiekt istnieje: `select to_regclass('schemat.tabela')` nie zwraca pustej wartości.
- Po imporcie liczba wierszy zgodna z plikiem (`wc -l` minus nagłówek).
- Po pracy próbnej klaster zatrzymany (`pg_ctl -D ... stop -m fast`), katalog usunięty przez `rm`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/skrypty.md` | gdy piszesz skrypt lub migrację: polecenia `\`, formaty wyjścia, transakcje, hasła, zrzuty `pg_dump` |
| `references/rozszerzenia.md` | gdy włączasz pgvector lub PostGIS w klastrze projektu, dobierasz indeks wektorowy albo układ współrzędnych |
| `scripts/klaster-probny.sh` | gdy potrzebujesz klastra próbnego (opcja `--rozszerzenia` dla pgvector i PostGIS) |
| `scripts/wektory.sql` | gdy chcesz sprawdzić pgvector: tabela `dok` z wektorami i indeksem HNSW (przepis 5) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `psql` · danaco-id-0194 · plik `SKILL.md`

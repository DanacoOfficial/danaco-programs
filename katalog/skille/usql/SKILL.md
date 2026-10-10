---
name: usql
description: "Jeden klient wiersza poleceń dla kilku silników SQL (usql 0.19.19): PostgreSQL (także przez gniazdo pg+unix), MySQL i MariaDB, SQLite oraz zgodne z nimi CockroachDB, TiDB, Vitess i Redshift, z poleceniami jak w psql (\\dt, \\d, \\l) i wynikiem w CSV, JSON, HTML albo surowych wierszach. Używaj zawsze, gdy trzeba wykonać zapytanie w bazie MySQL lub MariaDB bez osobnego klienta, przenieść ten sam skrypt SQL między silnikami, wyeksportować wynik do CSV lub JSON albo szybko obejrzeć schemat bazy o nieznanym typie. Sterowników SQL Server, Oracle, ClickHouse i DuckDB w tej wersji nie ma. Skrypty PostgreSQL wykonuj przez psql, pliki SQLite przez sqlite3, migracje przez dbmate."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie usql; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0231
  program: usql
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.19.19"
---

# usql

usql 0.19.19 (Go) łączy się z bazą wskazaną adresem (DSN) i przyjmuje te same polecenia
niezależnie od silnika. Zbudowano go z ograniczonym zestawem sterowników — przed pracą z rzadszym
silnikiem sprawdź `usql -c '\drivers'`.

## Sterowniki w tej instalacji

| Sterownik (aliasy) | Adres |
|---|---|
| `postgres` (`pg`, `pgsql`, `postgresql`) | `postgres://rola@127.0.0.1:5432/baza`, gniazdo: `pg+unix:rola@/katalog/gniazda:PORT/baza` |
| `mysql` (`my`, `maria`, `mariadb`, `percona`) | `mysql://rola:hasło@127.0.0.1:3306/baza` |
| `sqlite3` (`sq`, `sqlite`) | `sqlite:./plik.db` |
| `cockroachdb`, `redshift` (przez postgres), `memsql`, `tidb`, `vitess` (przez mysql), `mymysql` | jak wyżej |

Brak: `sqlserver`, `oracle`, `clickhouse`, `duckdb` — kończą się `driver not available` (kod 1).
DuckDB obsługuje samodzielny `duckdb`.

## Kiedy usql, a kiedy inny program

| Zadanie | Program |
|---|---|
| MySQL lub MariaDB bez osobnego klienta, ten sam skrypt na kilku silnikach | `usql` |
| skrypty i migracje PostgreSQL z gwarancją przerwania i wycofania | `psql -X -v ON_ERROR_STOP=1 -1 -f` |
| MariaDB z pełnią opcji klienta (zrzuty, `--batch`) | `mariadb` |
| plik SQLite, polecenia kropkowe | `sqlite3` |
| wersjonowane migracje | `dbmate` |
| ręczne przeglądanie PostgreSQL z podpowiedziami | `pgcli` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-c SQL` / `-f PLIK` | jedno polecenie / plik poleceń |
| `-C` (`--csv`), `-J` (`--json`), `-H`, `-G` (pionowo), `-x` | format wyniku |
| `-t`, `-A`, `-q`, `-P footer=off` | same wiersze, bez wyrównania, bez komunikatów, bez stopki `(N rows)` |
| `-v ON_ERROR_STOP=1` | przerwij plik na pierwszym błędzie |
| `-1` | jedna transakcja (patrz pułapka 2) |
| `-o PLIK` | wynik do pliku |
| `-N NAZWA=DSN`, `--config` | nazwane połączenia i plik konfiguracji |
| `-X` | bez skryptów startowych |

Polecenia wewnętrzne: `\dt`, `\d tabela`, `\l`, `\drivers`, `\copy`, `\set`.

## Zasady i pułapki

1. **Bez `-v ON_ERROR_STOP=1` plik wykonuje się dalej po błędzie** (kod wyjścia 1 na końcu, ale
   kolejne instrukcje już weszły do bazy). Każde `-f` uruchamiaj z `-v ON_ERROR_STOP=1`.
2. **`-1` nie cofa wcześniejszych instrukcji w SQLite.** Po błędzie w drugim `INSERT` pierwszy
   zostaje w bazie (przepis 3). Skrypt, który ma przejść w całości albo wcale, wykonuj w PostgreSQL
   przez `psql -1`, a w SQLite przez `sqlite3` z jawnym `BEGIN` i `.bail on`.
3. **Gniazdo PostgreSQL tylko w postaci `pg+unix:`.** Zapis `postgres://…?host=/katalog` usql
   ignoruje i łączy się z `/baza/.s.PGSQL.5432` albo TCP 5432.
4. **`-t -A` zostawia stopkę `(1 row)`**; do jednej wartości w zmiennej powłoki użyj `-C -t`
   albo `-P footer=off -t -A`.
5. **Hasło w adresie trafia do historii i listy procesów.** Używaj `-W` (pytanie), nazwanych
   połączeń w pliku `--config` z prawami 600 albo pliku `.pgpass` dla PostgreSQL.
6. Bez nazwy roli w adresie usql użyje nazwy konta systemowego (`admin`, `agent`).

## Przepisy

### Przepis 1: SQLite — CSV, JSON i jedna wartość

```bash przepis
usql sqlite:./a.db -q -c "create table k(id integer primary key, nazwa text); insert into k values (1, 'Łódź'), (2, 'Kraków');"
usql sqlite:./a.db -C -c "select * from k order by id"
usql sqlite:./a.db -J -c "select * from k order by id"
echo "liczba=$(usql sqlite:./a.db -C -t -c 'select count(*) from k')"
# oczekiwane: 1,Łódź
# oczekiwane: [{"id":1,"nazwa":"Łódź"},{"id":2,"nazwa":"Kraków"}]
# oczekiwane: liczba=2
```

### Przepis 2: PostgreSQL przez gniazdo i dostępne sterowniki

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/k" 17360
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/k"' EXIT
usql "pg+unix:admin@$PWD/k/sock:17360/postgres" -C -t -c "select current_user, current_setting('port')"
{ usql "postgres://admin@/postgres?host=$PWD/k/sock&port=17360" -c "select 1" 2>&1 || true; } | grep -o 'dial unix /postgres/.s.PGSQL.5432'
usql -c '\drivers' | grep -E '^  (postgres|mysql|sqlite3) '
{ usql duckdb:./x.duckdb -c "select 1" 2>&1 || true; } | grep -o 'driver not available'
# oczekiwane: admin,17360
# oczekiwane: dial unix /postgres/.s.PGSQL.5432
# oczekiwane: mysql [my, maria, aurora, mariadb, percona]
# oczekiwane: driver not available
```

### Przepis 3: błąd w pliku — ON_ERROR_STOP i -1

```bash przepis
usql sqlite:./a.db -q -c "create table k(id integer primary key)"
printf 'insert into k values (1);\ninsert into k values (1);\ninsert into k values (2);\n' > m.sql
usql sqlite:./a.db -f m.sql > /dev/null 2>&1 || echo "bez stop: kod=$? stan=$(usql sqlite:./a.db -C -t -c 'select group_concat(id) from k')"
usql sqlite:./b.db -q -c "create table k(id integer primary key)"
usql sqlite:./b.db -v ON_ERROR_STOP=1 -1 -f m.sql > /dev/null 2>&1 || echo "stop i -1: kod=$? stan=$(usql sqlite:./b.db -C -t -c 'select group_concat(id) from k')"
# oczekiwane: bez stop: kod=1 stan="1,2"
# oczekiwane: stop i -1: kod=1 stan=1
```

Bez `ON_ERROR_STOP` trzecia instrukcja weszła mimo błędu; z nim plik się zatrzymał, ale `-1` nie
wycofał pierwszej instrukcji.

### Przepis 4: MariaDB projektu

```bash przepis-bez-uruchomienia
# powód: wymaga działającej instancji MariaDB i hasła z pliku konfiguracji usql (prawa 600)
usql --config /danaco-nexus/danaco-projects/sklep/usql.yaml -N sklep=mysql://sklep_app@127.0.0.1:33306/sklep -C -c 'select count(*) from zamowienia'
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy próba wymaga PostgreSQL: `start KATALOG PORT ["OPCJE_SERWERA"]`, `stop KATALOG` (gniazdo w `KATALOG/sock`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `usql` · danaco-id-0231 · plik `SKILL.md`

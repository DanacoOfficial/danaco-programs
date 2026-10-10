---
name: dbmate
description: "Migracje schematu baz SQL niezależne od języka projektu (dbmate 2.36): pliki db/migrations/*.sql z sekcjami -- migrate:up i -- migrate:down, polecenia new, up, migrate, down (rollback), status, dump i load schematu, wait na gotowość bazy; sterowniki PostgreSQL, MySQL i MariaDB, SQLite, ClickHouse; adres z DATABASE_URL albo -u. Używaj zawsze, gdy projekt bez ORM potrzebuje wersjonowanych migracji, trzeba zastosować lub cofnąć migrację, sprawdzić, które są oczekujące, zapisać db/schema.sql albo bezpiecznie zmienić tabelę z ruchem (lock_timeout, CREATE INDEX CONCURRENTLY z transaction:false). Projekt z Alembic, Prisma, Django lub Laravel migruj ich narzędziem, jednorazowy skrypt SQL wykonaj psql -f."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie dbmate; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0127
  program: dbmate
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "2.36.0"
---

# dbmate

dbmate 2.36.0 trzyma migracje jako zwykłe pliki SQL i zapisuje zastosowane wersje w tabeli
`schema_migrations`. Działa z każdym językiem aplikacji, bo nie generuje SQL — wykonuje to, co
napiszesz.

## Kiedy dbmate, a kiedy inny program

| Zadanie | Program |
|---|---|
| wersjonowane migracje up/down w projekcie bez ORM | `dbmate` |
| projekt z Alembic, Prisma, Django, Laravel | narzędzie frameworka (jedno źródło migracji) |
| jednorazowy skrypt SQL | `psql -X -v ON_ERROR_STOP=1 -1 -f`, `mariadb < plik`, `sqlite3` |
| kopia bazy przed ryzykowną migracją | `pg_dump -Fc`, `mariadb-dump` |
| kontrola stylu SQL migracji | `sqlfluff` |

## Polecenia i opcje

| Polecenie | Działanie |
|---|---|
| `new NAZWA` | plik `db/migrations/RRRRMMDDGGMMSS_nazwa.sql` ze szkieletem sekcji |
| `up` | zakłada bazę, jeśli jej nie ma, i stosuje oczekujące migracje |
| `migrate` | stosuje oczekujące migracje bez zakładania bazy |
| `down` (`rollback`) | cofa ostatnią migrację |
| `status` | `[X]` zastosowane, `[ ]` oczekujące, podsumowanie `Applied: N`, `Pending: M` |
| `dump` / `load` | zapis schematu do `db/schema.sql` / wczytanie go do pustej bazy |
| `wait` | czeka, aż baza przyjmie połączenie |

Opcje globalne: `-u URL` (albo `DATABASE_URL`, także z pliku `.env` bieżącego katalogu; `--env-file`),
`-d KATALOG_MIGRACJI`, `--migrations-table`, `-s PLIK_SCHEMATU`, `--no-dump-schema`, `--wait`.

Adresy: `sqlite:./app.db`; `postgres://rola@/baza?socket=/katalog/gniazda&port=55432` (klaster
projektu na gnieździe; bez `socket` łączy się przez TCP z localhost:5432);
`mysql://rola:hasło@127.0.0.1:3306/baza`.

## Zasady i pułapki

1. **Sprawdzaj kod wyjścia, nie tekst.** Przy błędzie dbmate wypisuje wiersz `Applied: …` przed
   komunikatem `Error:` i kończy się kodem 2 (przepis 2).
2. **PostgreSQL wycofuje całą migrację**, bo każdy plik idzie w jednej transakcji. MySQL i MariaDB
   nie mają transakcyjnego DDL, a migracja `transaction:false` też nie — tam pierwsze instrukcje
   zostają; dziel pliki na pojedyncze instrukcje albo pisz je idempotentnie (`IF NOT EXISTS`).
3. **`CREATE INDEX CONCURRENTLY` wymaga `-- migrate:up transaction:false`**, inaczej błąd 25001
   (przepis 3). Nieudany `CONCURRENTLY` zostawia indeks `INVALID` — usuń go przed ponowieniem.
4. **Tabela z ruchem: zacznij od `SET lock_timeout = '2s';`.** `ALTER TABLE` czeka w kolejce za długą
   transakcją, a za nim stają wszystkie zapytania aplikacji; lepiej, żeby migracja padła i została
   ponowiona. Szczegóły i pomiary: `references/bezpieczne-migracje.md`.
5. **`down` musi naprawdę cofać `up`.** Przed wdrożeniem wykonaj na kopii `up`, `down`, `up`.
   Usunięcie kolumny z danymi cofa się bez danych — zrób kopię tabeli przed wdrożeniem.
6. **`dump` po każdym `up`** woła `pg_dump` albo `mariadb-dump` z PATH; przy niezgodnej wersji
   albo braku programu użyj `--no-dump-schema`. `db/schema.sql` trzymaj w repozytorium.
7. **`DATABASE_URL` i `.env`.** dbmate czyta `.env` z bieżącego katalogu — uruchamiaj go z katalogu
   projektu albo podawaj `-u` jawnie, żeby nie trafić w bazę innego środowiska.

## Przepisy

### Przepis 1: pełny cykl na SQLite

```bash przepis
mkdir -p db/migrations
printf -- '-- migrate:up\nCREATE TABLE klienci (id integer PRIMARY KEY, nazwa text NOT NULL);\n-- migrate:down\nDROP TABLE klienci;\n' > db/migrations/20261010120000_klienci.sql
export DATABASE_URL=sqlite:./app.db
dbmate up
dbmate status | tail -2
grep -c 'CREATE TABLE klienci' db/schema.sql
dbmate down > /dev/null
dbmate status | tail -1
# oczekiwane: Applying: 20261010120000_klienci.sql
# oczekiwane: Applied: 1
# oczekiwane: 1
# oczekiwane: Pending: 1
```

### Przepis 2: błąd w środku migracji na PostgreSQL

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/k" 17365
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/k"' EXIT
mkdir -p db/migrations; export DATABASE_URL="postgres://admin@/app?socket=$PWD/k/sock&port=17365&sslmode=disable"
printf -- '-- migrate:up\nCREATE TABLE zam (id int, kwota numeric);\nINSERT INTO zam VALUES (1, 100);\n-- migrate:down\nDROP TABLE zam;\n' > db/migrations/20261010120000_zam.sql
printf -- '-- migrate:up\nALTER TABLE zam ADD COLUMN uwagi text;\nALTER TABLE zam ADD CONSTRAINT k CHECK (kwota > 500);\n-- migrate:down\n' > db/migrations/20261010120100_blad.sql
dbmate --no-dump-schema up > wynik.txt 2>&1 || echo "kod=$?"; grep -o 'is violated by some row' wynik.txt
dbmate status | tail -1
psql -X -h "$PWD/k/sock" -p 17365 -U admin -d app -Atc "SELECT count(*) FROM information_schema.columns WHERE table_name = 'zam' AND column_name = 'uwagi'"
# oczekiwane: kod=2
# oczekiwane: is violated by some row
# oczekiwane: Pending: 1
# oczekiwane: 0
```

Kolumna `uwagi` nie powstała: PostgreSQL wycofał cały plik.

### Przepis 3: indeks CONCURRENTLY wymaga transaction:false

```bash przepis
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/k" 17366
trap 'sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/k"' EXIT
export DATABASE_URL="postgres://admin@/app?socket=$PWD/k/sock&port=17366&sslmode=disable"
mkdir -p db/migrations
printf -- '-- migrate:up\nCREATE TABLE zam AS SELECT g AS id, g %% 100 AS klient FROM generate_series(1, 10000) g;\n-- migrate:down\nDROP TABLE zam;\n' > db/migrations/20261010120000_zam.sql
printf -- '-- migrate:up\nCREATE INDEX CONCURRENTLY zam_klient ON zam (klient);\n-- migrate:down\nDROP INDEX zam_klient;\n' > db/migrations/20261010120100_idx.sql
{ dbmate --no-dump-schema up 2>&1 || true; } | grep -o 'cannot run inside a transaction block'
printf -- '-- migrate:up transaction:false\nCREATE INDEX CONCURRENTLY zam_klient ON zam (klient);\n-- migrate:down transaction:false\nDROP INDEX CONCURRENTLY zam_klient;\n' > db/migrations/20261010120100_idx.sql
dbmate --no-dump-schema up > /dev/null && dbmate status | tail -1
# oczekiwane: cannot run inside a transaction block
# oczekiwane: Pending: 0
```

### Przepis 4: dump, load i wait

```bash przepis
mkdir -p db/migrations
printf -- '-- migrate:up\nCREATE TABLE t (id integer);\n-- migrate:down\nDROP TABLE t;\n' > db/migrations/20261010120000_t.sql
dbmate -u sqlite:./a.db up > /dev/null
dbmate -u sqlite:./b.db wait && echo gotowa
dbmate -u sqlite:./b.db load
sqlite3 b.db "SELECT version FROM schema_migrations"
# oczekiwane: gotowa
# oczekiwane: 20261010120000
```

`load` odtwarza schemat razem z listą zastosowanych wersji — szybciej niż seria migracji.

### Przepis 5: migracja w klastrze projektu

```bash przepis-bez-uruchomienia
# powód: wymaga klastra i bazy projektu; zawsze z katalogu projektu i z jawnym adresem
cd /danaco-nexus/danaco-projects/sklep && dbmate -u "postgres://sklep_app@/sklep?socket=/danaco-nexus/danaco-projects/sklep/pg&port=55432" status
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/klaster-probny.sh` | gdy próba wymaga PostgreSQL: `start KATALOG PORT ["OPCJE_SERWERA"]`, `stop KATALOG` (gniazdo w `KATALOG/sock`) |
| `references/bezpieczne-migracje.md` | gdy migracja dotyka tabeli z ruchem: kolejka blokad, zmiany tanie i przepisujące tabelę, expand/contract |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dbmate` · danaco-id-0127 · plik `SKILL.md`

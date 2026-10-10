---
name: sqlc
description: "Generuje typowany kod Go (database/sql albo pgx/v5) z plików schematu i zapytań SQL dla PostgreSQL, MySQL i SQLite (sqlc 1.31): zapytania sprawdzane względem schematu w czasie generowania (literówka w kolumnie to błąd, nie awaria w produkcji), struktury modeli z typami NULL, funkcje :one, :many, :exec, sqlc diff do wykrywania dryfu w CI, sqlc compile i vet. Używaj zawsze, gdy pada „sqlc”, „kod Go z zapytań SQL”, „typowane zapytania SQL w Go”, „warstwa dostępu do PostgreSQL bez ORM”, „sqlc generate nie działa”, „czy wygenerowany kod jest aktualny”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/sqlc); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0887
  program: sqlc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.31.1"
---

# sqlc — kod Go z zapytań SQL

sqlc czyta schemat (pliki `CREATE TABLE` albo katalog migracji) i zapytania opisane komentarzem
`-- name: Nazwa :one|:many|:exec`, sprawdza je parserem wybranego silnika i generuje funkcje Go z
typowanymi parametrami i wynikami. Nie łączy się z bazą — testy na prawdziwym silniku pozostają
obowiązkowe.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sqlc` → nakładka `bin/sqlc` → `kod/sqlc/program/sqlc` |
| wersja | `sqlc version` → `v1.31.1` (opcji `--version` nie ma) |
| czas | ok. 0,15 s na `generate` |
| sterowniki Go we wspólnej pamięci modułów | `modernc.org/sqlite` v1.60.1, `github.com/jackc/pgx` — budowa bez sieci z `GOPROXY=off` |

Polecenia: `generate`, `diff`, `compile`, `vet`, `init`, `parse`; `push`, `verify`, `createdb`
wymagają usługi sqlc Cloud.

## Przepisy

### Generowanie dla SQLite i typy NULL

```bash przepis
cp "$SKILL_DIR"/assets/schema.sql "$SKILL_DIR"/assets/sqlc.yaml .
printf -- '-- name: DodajFakture :one\nINSERT INTO faktury (numer, kwota_gr, uwagi) VALUES (?, ?, ?) RETURNING *;\n-- name: PobierzFakture :one\nSELECT * FROM faktury WHERE id = ?;\n-- name: SumaOd :one\nSELECT CAST(COALESCE(SUM(kwota_gr), 0) AS INTEGER) AS suma FROM faktury WHERE id >= ?;\n' > queries.sql
sqlc generate && ls db
grep -A5 'type Faktury struct' db/models.go
grep -o 'func (q \*Queries) [A-Za-z]*(ctx context.Context[^)]*) ([^)]*)' db/queries.sql.go
# oczekiwane: queries.sql.go
# oczekiwane: Uwagi   sql.NullString
# oczekiwane: SumaOd(ctx context.Context, id int64) (int64
```

`NOT NULL` daje typ prosty, kolumna dopuszczająca NULL — `sql.NullString`. Wyrażeniom nadawaj
aliasy (`AS suma`), inaczej pola dostają nazwy `Column1`. Sam `SUM(kwota_gr)` w SQLite daje
`sql.NullFloat64`; `CAST(COALESCE(SUM(…), 0) AS INTEGER)` daje `int64`.

### Błąd w zapytaniu wykryty przy generowaniu

```bash przepis
cp "$SKILL_DIR"/assets/schema.sql "$SKILL_DIR"/assets/sqlc.yaml .
printf -- '-- name: Pobierz :one\nSELECT * FROM faktury WHERE identyfikator = ?;\n' > queries.sql
sqlc generate 2>&1 || echo "kod=$?"
# oczekiwane: column "identyfikator" does not exist
# oczekiwane: kod=1
```

sqlc łapie literówki w tabelach i kolumnach, liczbę parametrów i typy wyników. Nie łapie
wydajności (brak indeksu), logiki zapytania ani różnic dialektu, jeśli `engine` nie odpowiada bazie
produkcyjnej.

### Dryf wygenerowanego kodu w CI

```bash przepis
cp "$SKILL_DIR"/assets/schema.sql "$SKILL_DIR"/assets/sqlc.yaml .
printf -- '-- name: DodajFakture :one\nINSERT INTO faktury (numer, kwota_gr, uwagi) VALUES (?, ?, ?) RETURNING *;\n-- name: PobierzFakture :one\nSELECT * FROM faktury WHERE id = ?;\n-- name: SumaOd :one\nSELECT CAST(COALESCE(SUM(kwota_gr), 0) AS INTEGER) AS suma FROM faktury WHERE id >= ?;\n' > queries.sql
sqlc generate && sqlc diff && echo "zgodny kod=0"
printf -- '-- name: Liczba :one\nSELECT count(*) AS n FROM faktury;\n' >> queries.sql
sqlc diff > roznica.txt 2>&1 || echo "dryf kod=$?"
grep -m1 'func (q \*Queries) Liczba' roznica.txt
# oczekiwane: zgodny kod=0
# oczekiwane: dryf kod=1
# oczekiwane: +func (q *Queries) Liczba
```

W CI: `sqlc diff` (albo `sqlc generate && git diff --exit-code`) — kod 1 oznacza zmienione zapytania
bez ponownego generowania.

### Test na prawdziwym silniku (SQLite w pamięci)

```bash przepis
# limit: 600
cp "$SKILL_DIR"/assets/schema.sql "$SKILL_DIR"/assets/sqlc.yaml .
printf -- '-- name: DodajFakture :one\nINSERT INTO faktury (numer, kwota_gr, uwagi) VALUES (?, ?, ?) RETURNING *;\n-- name: PobierzFakture :one\nSELECT * FROM faktury WHERE id = ?;\n-- name: SumaOd :one\nSELECT CAST(COALESCE(SUM(kwota_gr), 0) AS INTEGER) AS suma FROM faktury WHERE id >= ?;\n' > queries.sql
cp "$SKILL_DIR"/assets/faktury_test.go db_test.go
sqlc generate && go mod init przyklad.pl/faktury > /dev/null 2>&1
export GOTOOLCHAIN=local GOPROXY=off GOFLAGS=-mod=mod GOMAXPROCS=4
go get modernc.org/sqlite@v1.60.1 > /dev/null 2>&1
go test -p 4 -v . 2>&1 | grep -E 'suma|^ok'
# oczekiwane: suma 12300
# oczekiwane: ok  	przyklad.pl/faktury
```

Test wczytuje schemat przez `//go:embed`, wstawia fakturę, sprawdza błąd `UNIQUE` i sumę. Pierwsza
kompilacja sterownika `modernc.org/sqlite` (czysty Go, bez cgo) trwa ok. 25 s, kolejne korzystają
ze wspólnej pamięci kompilacji.

## PostgreSQL i pgx

```yaml
version: "2"
sql:
  - engine: postgresql
    schema: migracje/
    queries: zapytania/
    gen:
      go: {package: db, out: internal/db, sql_package: pgx/v5, emit_json_tags: true}
```

Sprawdzone: `timestamptz NOT NULL` → `pgtype.Timestamptz`, `text[]` → `[]string`. Parametr bez
nazwy (`$1::text[]`) staje się argumentem `dollar_1` — nazywaj go `sqlc.arg(nipy)::text[]`.
`schema:` może wskazywać katalog migracji; sqlc składa schemat z kolejnych plików.

## Pułapki

- **Brak `-- name:`** — zapytanie jest pomijane albo generowanie kończy się błędem.
- **Schemat z plików, nie z bazy** — po nowej migracji uruchom `sqlc generate` ponownie.
- **Wygenerowanego kodu nie edytuj** — rozszerzenia w osobnych plikach pakietu; `sqlc diff` je wykryje.
- **Silnik w `sqlc.yaml` musi odpowiadać bazie** — zapytanie poprawne dla SQLite bywa błędne w PostgreSQL.
- **Polskie znaki w komentarzach `queries.sql` przy silniku `sqlite`** przesuwają wycinanie tekstu
  zapytania (liczenie w bajtach): po komentarzu „Zażółć gęślą jaźń” zapytanie w kodzie Go urwało się
  na `SELECT count(*) AS m FRO`. Silnik `postgresql` tego nie robi. Komentarze w plikach zapytań SQLite
  pisz bez polskich znaków.
- **Wersja sqlc wpisuje się w nagłówek plików** (`//   sqlc v1.31.1` w komentarzu `versions`) — przypnij ją w projekcie, żeby
  `diff` nie zgłaszał różnic po aktualizacji narzędzia.

## Kiedy nie sqlc

- bezpieczeństwo migracji PostgreSQL (blokady) — `squawk`; formatowanie i lint SQL — `sqlfluff`;
- klienci API z OpenAPI — `openapi-generator`, `kiota`; Protobuf — `buf`, `protoc`;
- zapytania ad hoc na plikach — `duckdb`, `sqlite3`.

## Pliki paczki

- `assets/schema.sql`, `assets/sqlc.yaml` — tabela faktur i konfiguracja SQLite; punkt startu nowego
  projektu albo próby (zapytania przepisy tworzą same).
- `assets/faktury_test.go` — test Go na SQLite w pamięci dla kodu wygenerowanego z tych plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sqlc` · danaco-id-0887 · plik `SKILL.md`

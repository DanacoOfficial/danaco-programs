---
name: sqlfluff
description: "Sprawdza i automatycznie formatuje kod SQL w 28 dialektach (SQLFluff 4.3.0): postgres, sqlite, mysql, mariadb, tsql, bigquery, snowflake, duckdb, clickhouse i inne; sqlfluff lint z kodami reguł (LT01, LT09, CP01) i pozycjami, sqlfluff fix i format nadpisujące pliki, raport --format json, wybór i wykluczanie reguł, konfiguracja .sqlfluff, wyciszenie -- noqa, szablony Jinja i dbt. Używaj zawsze, gdy trzeba sprawdzić albo sformatować zapytania, widoki i migracje SQL, ujednolicić styl SQL w repozytorium, wpiąć regułę stylu SQL w kontrolę w CI albo gdy pojawia się błąd „No dialect was specified” lub „Found unparsable section”, także gdy użytkownik nie wymienia sqlfluff. Ryzyko blokad w migracjach PostgreSQL ocenia squawk."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0888
  program: sqlfluff
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.3.0"
---

# sqlfluff

Linter i formater SQL, który parsuje zapytania według gramatyki wybranego dialektu. Bez dialektu
nie działa — podawaj `--dialect` albo trzymaj go w `.sqlfluff` projektu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/sqlfluff` → `kod/python-jakosc/srodowisko/bin/sqlfluff` |
| wersja | sqlfluff 4.3.0 (środowisko `python-jakosc`) |
| dialekty | 28: ansi, athena, bigquery, clickhouse, databricks, db2, doris, duckdb, exasol, flink, greenplum, hive, impala, mariadb, materialize, mysql, oracle, postgres, redshift, snowflake, soql, sparksql, sqlite, starrocks, teradata, trino, tsql, vertica |
| kody wyjścia | 0 czysto, 1 naruszenia albo błąd parsowania, 2 błąd użycia (np. brak dialektu) |

## Kiedy sqlfluff, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| styl i formatowanie zapytań, widoków, migracji | `sqlfluff` |
| ryzyko blokad i niebezpieczne operacje w migracjach PostgreSQL | `squawk` |
| typowany kod Go z zapytań SQL | `sqlc` |
| sprawdzenie, czy zapytanie działa na danych | `psql`, `sqlite3`, `duckdb` |
| SQL zaszyty w kodzie Pythona | `ruff` (reguły S608) — sqlfluff czyta tylko pliki SQL |

## Zasady pracy

1. Dialekt dopasuj do docelowej bazy: składnia poprawna w jednym dialekcie (`LIMIT` w postgres)
   w innym jest błędem parsowania (`PRS` w tsql). Domyślny `ansi` nie nadaje się do realnego kodu.
2. W projekcie trzymaj konfigurację w `.sqlfluff` w katalogu głównym — ta sama dla wszystkich
   i dla CI; sqlfluff szuka jej w katalogach nadrzędnych.
3. `fix` i `format` nadpisują pliki w miejscu — uruchamiaj na czystym drzewie gita i przejrzyj diff.
   `format` zmienia tylko układ, `fix` także treść według reguł (np. wielkość liter).
4. Plik z błędem parsowania (`PRS`) nie zostanie poprawiony — najpierw dialekt albo składnia.
5. Kontrola w CI: `sqlfluff lint --format json` albo `github-annotation`; wyłączenia reguł zapisuj
   w `.sqlfluff` (`exclude_rules`), pojedyncze wiersze wyciszaj `-- noqa: KOD`.

## Przepisy

### Lint z kodami reguł i kodem wyjścia

```bash przepis
printf 'select  a,b from tabela where a=1 AND b = 2\n' > zapytanie.sql
sqlfluff lint zapytanie.sql --dialect postgres || echo "kod=$?"
# oczekiwane: LT09
# oczekiwane: L:   1 | P:  25 | LT14 | The 'where' keyword should always start a new line.
# oczekiwane: CP01 | Keywords must be consistently lower case.
# oczekiwane: kod=1
```

### Automatyczna naprawa w miejscu

```bash przepis
printf 'select  a,b from tabela where a=1 AND b = 2\n' > zapytanie.sql
sqlfluff fix zapytanie.sql --dialect postgres | grep -o '7 fixable linting violations found'
cat zapytanie.sql
sqlfluff lint zapytanie.sql --dialect postgres && echo "czysto"
# oczekiwane: 7 fixable linting violations found
# oczekiwane: where a = 1 and b = 2
# oczekiwane: czysto
```

### Konfiguracja .sqlfluff i raport JSON

```bash przepis
printf '[sqlfluff]\ndialect = postgres\nmax_line_length = 100\n\n[sqlfluff:rules:capitalisation.keywords]\ncapitalisation_policy = upper\n' > .sqlfluff
printf 'select a from t\n' > k.sql
sqlfluff fix k.sql > /dev/null
cat k.sql
sqlfluff lint k.sql --format json | jq -c '.[0].violations | length'
# oczekiwane: SELECT a FROM t
# oczekiwane: 0
```

### Zły dialekt i brak dialektu

```bash przepis
echo 'SELECT a FROM t LIMIT 5' > q.sql
sqlfluff lint q.sql --dialect tsql 2>&1 | grep -o 'Found unparsable section' | head -1 || true
sqlfluff lint q.sql > brak.txt 2>&1 || echo "kod=$?"
grep -o 'No dialect was specified' brak.txt
# oczekiwane: Found unparsable section
# oczekiwane: kod=2
# oczekiwane: No dialect was specified
```

### Wybór i wykluczanie reguł, wyciszenie wiersza

```bash przepis
printf 'select a from t where b = 1\n' > r.sql
sqlfluff lint r.sql --dialect postgres --rules LT01 && echo "LT01 czysto"
printf 'SELECT a FROM t -- noqa: CP01\n' > n.sql
sqlfluff lint n.sql --dialect postgres && echo "wyciszone noqa"
# oczekiwane: LT01 czysto
# oczekiwane: wyciszone noqa
```

`--exclude-rules LT14,CP01` wyłącza reguły z wiersza poleceń; `sqlfluff rules` wypisuje wszystkie
reguły z kodami i nazwami (`layout.spacing`, `capitalisation.keywords`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik ponad 20 000 bajtów „czysty” (kod 0) | `large_file_skip_byte_limit = 20000` — plik pominięty z ostrzeżeniem | `large_file_skip_byte_limit = 0` w `.sqlfluff` |
| `User Error: No dialect was specified` (kod 2) | brak `--dialect` i `.sqlfluff` | `--dialect postgres` albo `.sqlfluff` |
| `PRS … Found unparsable section` | składnia spoza dialektu albo szablon | właściwy dialekt; Jinja: `templater = jinja` |
| `fix` nie zmienił pliku z `PRS` | plik nieparsowalny jest pomijany | napraw parsowanie, potem `fix` |
| różne wyniki u kolegów i w CI | inna konfiguracja albo wersja | `.sqlfluff` w repozytorium, ta sama wersja |
| bardzo wolno na katalogu migracji | wiele plików, wszystkie reguły | `--processes 4`, `--rules` |
| zapytania dbt z `ref()` nie parsują się | szablon nieobsłużony | `templater = dbt` (wymaga dbt) albo `jinja` z makrami zastępczymi |

## Pliki paczki

- `references/konfiguracja-i-ci.md` — czytaj, gdy piszesz `.sqlfluff` dla projektu (reguły, długość
  wiersza, wielkość liter, szablony Jinja), wpinasz sqlfluff w pre-commit albo CI, albo przyjmujesz
  istniejący kod z setkami naruszeń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sqlfluff` · danaco-id-0888 · plik `SKILL.md`

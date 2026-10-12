---
name: pg-prove
description: "Uruchamia testy jednostkowe bazy PostgreSQL napisane w pgTAP (pg_prove 3.37, pgTAP 1.3.4) i podsumowuje je w formacie TAP z kodem wyjścia do CI: kontrakt schematu po migracji, ograniczenia CHECK i UNIQUE, wyzwalacze, polityki RLS, uprawnienia ról, funkcje PL/pgSQL, testy xUnit przez runtests(). Używaj zawsze, gdy pada „przetestuj migrację”, „testy bazy danych”, „sprawdź, czy ograniczenie działa”, „pgTAP”, „testy RLS”, „testy funkcji SQL”, także gdy użytkownik nie wymienia pg_prove. Testy aplikacji łączącej się z bazą to pytest albo vitest, ręczne zapytania to psql."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1044
  program: pg_prove
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "3.37"
---

# pg_prove

pg_prove uruchamia pliki testów pgTAP przez `psql` i zbiera ich wyjście TAP w jedno podsumowanie
(`Result: PASS` albo `FAIL`, kod 0 albo 1). Testy żyją w SQL, więc sprawdzają to, czego testy
aplikacji nie widzą: czy ograniczenie naprawdę odrzuca złe dane, czy polityka RLS odcina cudze
wiersze, czy migracja dała właściwe typy i indeksy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pg_prove` → `/danaco-nexus/danaco-programs/bin/pg_prove` (nakładka na `/usr/bin/pg_prove`, Perl, App::Prove) |
| wersja | pg_prove 3.37, pgTAP 1.3 (`SELECT pgtap_version()`), PostgreSQL 18.6 (`initdb`, `pg_ctl`, `psql`, `createdb`) |
| pgTAP | **nie** jako rozszerzenie: `CREATE EXTENSION pgtap` zawiedzie; funkcje ładuje się plikiem `/danaco-nexus/danaco-programs/kod/pgtap/program/sql/pgtap.sql` raz na bazę |
| połączenie | opcje `-h -p -U -d` albo zmienne `PGHOST PGPORT PGUSER PGDATABASE` |
| pliki testów | domyślnie rozszerzenie `.pg`; inne przez `--ext .sql` |

Nigdy nie testuj na produkcyjnym PostgreSQL Nexusa (port 5433). Testy biegną na prawdziwej bazie,
więc stawiaj własny klaster w katalogu roboczym: `$SKILL_DIR/scripts/klaster-testowy.sh start
<katalog> [baza]` zakłada go z gniazdem uniksowym w `<katalog>/run` (bez nasłuchu TCP, losowy port),
ładuje pgTAP i wypisuje wiersz `export PG…` do `eval`; `… stop <katalog>` go zatrzymuje. Start
trwa ok. 1 s.

## Przepisy

### Plik testów: schemat i ograniczenie

```bash przepis
eval "$($SKILL_DIR/scripts/klaster-testowy.sh start k sklep)"
trap "$SKILL_DIR/scripts/klaster-testowy.sh stop k" EXIT
mkdir t
cat > t/01_schemat.pg <<'SQL'
BEGIN;
SELECT plan(3);
CREATE TABLE produkty (nazwa text NOT NULL, cena numeric(10,2) CHECK (cena >= 0));
SELECT has_table('produkty');
SELECT col_type_is('produkty', 'cena', 'numeric(10,2)');
SELECT throws_ok($$INSERT INTO produkty VALUES ('x', -1)$$, '23514', NULL, 'ujemna cena odrzucona');
SELECT * FROM finish(); ROLLBACK;
SQL
pg_prove t/
# oczekiwane: t/01_schemat.pg .. ok
# oczekiwane: Result: PASS
```

`BEGIN … ROLLBACK` zostawia bazę bez zmian, więc pliki są niezależne i można je powtarzać.
`plan(N)` pilnuje, że żaden test nie zniknął po cichu: zła liczba to `Bad plan` i `FAIL`; przy
zmiennej liczbie testów `SELECT * FROM no_plan();`. Dowodem ograniczenia jest `throws_ok` z kodem
SQLSTATE (`23514` CHECK, `23505` UNIQUE, `23503` klucz obcy), nie samo `has_column`.

### Porażka: diagnostyka have/want i kod 1

```bash przepis
eval "$($SKILL_DIR/scripts/klaster-testowy.sh start k)"
trap "$SKILL_DIR/scripts/klaster-testowy.sh stop k" EXIT
cat > rabat.pg <<'SQL'
BEGIN;
SELECT plan(1);
SELECT is(round(100 * 0.9, 2), 999.00, 'rabat 10%');
SELECT * FROM finish();
ROLLBACK;
SQL
pg_prove -f rabat.pg || echo "kod=$?"
# oczekiwane: not ok 1 - rabat 10%
# oczekiwane: have: 90.00
# oczekiwane: want: 999.00
# oczekiwane: Result: FAIL
# oczekiwane: kod=1
```

`-f` pokazuje rozwinięte tylko testy nieudane, `-v` każdy wiersz TAP, `-Q` samo podsumowanie
(do logów CI). Plik, który rzuci wyjątek SQL, też jest porażką (kod `psql`), nawet gdy wcześniejsze
asercje przeszły.

### Pliki `.sql`, przegląd bez wykonania i samo podsumowanie

```bash przepis
eval "$($SKILL_DIR/scripts/klaster-testowy.sh start k)"
trap "$SKILL_DIR/scripts/klaster-testowy.sh stop k" EXIT
mkdir -p testy/fun
printf 'SELECT plan(1);\nSELECT ok(true, %s);\nSELECT * FROM finish();\n' "'dziala'" > testy/fun/a.sql
pg_prove testy/ || echo "bez --ext: kod=$?"
pg_prove --dry -r --ext .sql testy/
pg_prove -Q -r --ext .sql testy/
# oczekiwane: Result: NOTESTS
# oczekiwane: testy/fun/a.sql
# oczekiwane: Result: PASS
```

Bez `--ext .sql` pliki `.sql` są pomijane (`Result: NOTESTS`), a bez `-r` podkatalogi.
`--dry` wypisuje pliki, które by się uruchomiły. `-a wynik.tgz` (archiwum TAP dla CI) działa: nakładka
`bin/pg_prove` dodaje do `PERL5LIB` moduły z `testy/pg-prove-moduly/perl5` (TAP::Harness::Archive, YAML::Tiny).

### Testy xUnit w bazie: `runtests()`

```bash przepis
eval "$($SKILL_DIR/scripts/klaster-testowy.sh start k)"
trap "$SKILL_DIR/scripts/klaster-testowy.sh stop k" EXIT
psql -qX <<'SQL'
CREATE SCHEMA testy;
CREATE FUNCTION testy.test_dodawanie() RETURNS SETOF text LANGUAGE sql AS $$ SELECT is(2 + 2, 4, 'dwa plus dwa') $$;
CREATE FUNCTION testy.test_napis() RETURNS SETOF text LANGUAGE sql AS $$ SELECT is(upper('łódź'), 'ŁÓDŹ', 'polskie litery') $$;
SQL
pg_prove --schema testy
pg_prove -s testy -x '^test_napis$' | grep Subtest
# oczekiwane: Subtest: testy.test_dodawanie()
# oczekiwane: Result: PASS
# oczekiwane: Subtest: testy.test_napis()
```

`--schema` i `--match` same włączają `--runtests`. Skrypt paczki zakłada klaster z lokalizacją
`builtin C.UTF-8`, więc `upper('łódź')` daje `ŁÓDŹ`; przy `initdb --no-locale` zmiana wielkości
polskich liter nie działa, a w obu przypadkach sortowanie idzie po kodach znaków (ą po z) —
testy polskiego porządku wymagają kolacji ICU `pl-PL-x-icu` w kolumnie lub zapytaniu. Funkcje testowe zostają w bazie — trzymaj je
w osobnym schemacie i nie wdrażaj na produkcję. Każda funkcja biegnie w transakcji wycofywanej
przez `runtests()`.

## Co testować w bazie

| Obszar | Funkcje pgTAP |
|---|---|
| kontrakt schematu po migracji | `has_table`, `col_type_is`, `col_not_null`, `col_default_is`, `has_index`, `has_pk`, `fk_ok` |
| reguły (CHECK, UNIQUE, wyzwalacze) | `throws_ok(sql, 'SQLSTATE')`, `lives_ok`, `has_trigger` + efekt wyzwalacza |
| RLS i uprawnienia ról | `SET LOCAL ROLE`, `set_config(…, true)`, `results_eq`, `table_privs_are` |
| logika funkcji SQL i PL/pgSQL | `is`, `results_eq` (z `ORDER BY`), `bag_eq` i `set_eq` (bez kolejności) |
| strażnik wydajności zapytania | `performs_ok(sql, ms)` |

## Pliki paczki

- `scripts/klaster-testowy.sh` — tymczasowy klaster z pgTAP; używaj przed każdym przebiegiem
  testów poza CI z gotową bazą.
- `references/rls-i-role.md` — czytaj, gdy testujesz polityki RLS, uprawnienia ról albo izolację
  danych klientów: przepis z rolą aplikacji i pułapka właściciela tabeli.
- `assets/rls-schemat.sql`, `assets/rls.pg` — wzorcowa tabela z RLS i plik testu izolacji
  klientów; kopiuj jako punkt wyjścia własnych testów RLS.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `extension "pgtap" is not available` | pgTAP nie jest rozszerzeniem serwera | `psql -f …/pgtap.sql` raz na bazę (robi to skrypt paczki) |
| `Result: NOTESTS` | pliki `.sql`, a domyślnie `.pg` | `--ext .sql`, dla podkatalogów `-r` |
| `Bad plan`, `Result: FAIL` przy zielonych asercjach | `plan(N)` niezgodny z liczbą testów | popraw `plan` albo `no_plan()` |
| test RLS przechodzi, a aplikacja widzi cudze dane | test biegł jako właściciel tabeli | `SET LOCAL ROLE <rola aplikacji>` (references) |
| `results_eq` losowo pada | brak `ORDER BY` | `ORDER BY` albo `bag_eq` |
| `-j 4` wolniejsze niż bez | narzut osobnego połączenia na plik | `-j` dopiero przy dziesiątkach plików; pliki nie dzielą stanu |
| `could not connect … socket` | ścieżka gniazda dłuższa niż 107 znaków | krótszy katalog klastra |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pg-prove` · danaco-id-1044 · plik `SKILL.md`

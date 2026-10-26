---
skill: psql
danaco-id: danaco-id-0194
program: psql
plik: references/skrypty.md
temat: "psql w skryptach: polecenia z ukośnikiem, formaty wyjścia, transakcje, zmienne, hasła, odtwarzanie zrzutów"
---

# psql w skryptach i migracjach

## Kiedy czytać ten plik

Czytaj, gdy piszesz skrypt powłoki lub migrację wykonywaną przez `psql`, gdy potrzebujesz konkretnego formatu
wyniku, gdy skrypt ma reagować na wynik zapytania albo gdy odtwarzasz zrzut SQL z `pg_dump`.

## Wzorzec wywołania

```bash
psql -X -q -v ON_ERROR_STOP=1 -1 -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d sklep -f plik.sql
```

`-1` nie działa z poleceniami, których PostgreSQL nie wykonuje w transakcji (`CREATE INDEX CONCURRENTLY`,
`VACUUM`, `CREATE DATABASE`); takie kroki uruchamiaj osobnym wywołaniem bez `-1`.

## Polecenia z ukośnikiem przydatne w skryptach

| Polecenie | Działanie |
|---|---|
| `\copy tabela FROM 'plik.csv' WITH (FORMAT csv, HEADER true)` | import CSV po stronie klienta |
| `\copy (SELECT ...) TO 'plik.csv' WITH (FORMAT csv, HEADER true)` | eksport wyniku zapytania |
| `\gset` | kolumny ostatniego wyniku do zmiennych |
| `\if :{?zmienna}` ... `\endif` | warunek w skrypcie (czy zmienna ustawiona) |
| `\echo` | komunikat na wyjście |
| `\set ON_ERROR_STOP on` | to samo co `-v ON_ERROR_STOP=1`, wewnątrz pliku |
| `\i plik.sql` | dołącza inny plik |
| `\d tabela`, `\dt`, `\dn`, `\du`, `\l` | opis tabeli, tabele, schematy, role, bazy |
| `\timing on` | czas każdego zapytania |
| `\x auto` | układ pionowy dla szerokich wierszy |

`\copy` musi mieścić się w jednym wierszu. Ścieżka pliku jest względna wobec bieżącego katalogu procesu `psql`.

## Formaty wyjścia

| Cel | Opcje |
|---|---|
| jedna wartość do zmiennej powłoki | `-At -c "select ..."` |
| CSV z nagłówkiem | `--csv` |
| TSV bez nagłówka | `-At -F $'\t'` |
| JSON | `-At -c "select json_agg(t) from (select ...) t"` |
| HTML | `-H` |
| bajt zerowy jako separator | `-Atz` (do `xargs -0`) |

## Zmienne

- `-v nazwa=wartość` z wiersza poleceń, `\set nazwa wartość` w pliku.
- `:nazwa` wstawia tekst dosłownie, `:'nazwa'` jako literał w cudzysłowie, `:"nazwa"` jako identyfikator.
- Wartości od użytkownika wstawiaj wyłącznie przez `:'nazwa'`; zwykłe `:nazwa` jest podatne na wstrzyknięcie SQL.
- W `-c` zmienne nie są podstawiane; użyj heredoc albo `-f`.

## Hasła i połączenie

- Klaster próbny i lokalne gniazdo: `trust` albo `peer`, bez hasła.
- Hasło: plik `PGPASSFILE` z wierszem `gniazdo:port:baza:rola:hasło`, prawa 0600. Zmienna `PGPASSWORD` jest
  widoczna w środowisku procesu, więc nie zostawiaj jej w skryptach.
- `-w` sprawia, że `psql` nigdy nie pyta o hasło; w skrypcie zamiast zawiesić się czeka na błąd.

## Odtwarzanie zrzutu SQL

```bash
psql -X -q -v ON_ERROR_STOP=1 -1 -d nowa_baza -f zrzut.sql
```

Zrzuty PostgreSQL 18 zawierają `\restrict <token>` i `\unrestrict`: blokują wykonanie poleceń z ukośnikiem
wstrzykniętych w dane. Nie usuwaj tych wierszy. Zrzuty w formacie własnym (`-Fc`, `-Fd`) odtwarza `pg_restore`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `psql` · danaco-id-0194 · plik `references/skrypty.md`

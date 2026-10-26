---
skill: duckdb
danaco-id: danaco-id-0130
program: duckdb
plik: references/srodowisko-i-rozszerzenia.md
temat: "DuckDB na danaco-nexus: nakładka, katalog rozszerzeń, dostępne rozszerzenia, tryby uruchamiania, bazy zewnętrzne"
---

# Środowisko i rozszerzenia DuckDB

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `duckdb` zgłasza błąd zapisu do katalogu domowego, gdy potrzebujesz
rozszerzenia (Excel, spatial, PostgreSQL), gdy wybierasz tryb uruchamiania albo łączysz DuckDB z
bazą SQLite lub PostgreSQL.

## Spis treści

1. Nakładka i wersja
2. Rozszerzenia
3. Instalacja rozszerzeń
4. Tryby uruchamiania
5. Bazy zewnętrzne
6. DuckDB a inne programy
7. Zasady zapisu

## 1. Nakładka i wersja

Polecenie `duckdb` to nakładka `/danaco-nexus/danaco-programs/bin/duckdb`. Ustawia `extension_directory` na
`$XDG_CACHE_HOME/duckdb/extensions`, bo katalog domowy konta jest zamknięty do zapisu. Wersja:
DuckDB 1.5.5 (`duckdb -version` wypisuje `v1.5.5`).

## 2. Rozszerzenia

| Rozszerzenie | Stan na serwerze |
|---|---|
| `parquet` | wbudowane i załadowane |
| `json` | wbudowane i załadowane |
| `icu` | wbudowane i załadowane |
| `httpfs` | zainstalowane, ładuje się samo przy użyciu |
| `sqlite_scanner` | zainstalowane, ładuje się samo przy użyciu |
| `excel` | zainstalowane; wymaga `LOAD excel;` (`read_xlsx`, zapis `FORMAT xlsx`) |
| `encodings` | zainstalowane, ładuje się przy `encoding=` (CP1250 i inne) |
| `spatial` | niezainstalowane |
| `postgres` | niezainstalowane |

## 3. Instalacja rozszerzeń

```sql
INSTALL spatial;
LOAD spatial;
```

`INSTALL` pobiera rozszerzenie z sieci do katalogu z nakładki (`XDG_CACHE_HOME/duckdb/extensions`).
Rozszerzenia oznaczone wyżej jako zainstalowane leżą we wspólnym katalogu tylko do odczytu
`/danaco-nexus/danaco-programs/code/duckdb/rozszerzenia`; nakładka dokopiowuje brakujące do katalogu
konta przy każdym uruchomieniu, więc działają bez sieci na każdym koncie.
Bez dostępu do sieci instalacja się nie uda. Instalację wykonaj raz; potem rozszerzenie ładuje się z
pamięci podręcznej. Nie instaluj rozszerzeń bez potrzeby zlecenia.

## 4. Tryby uruchamiania

| Wywołanie | Zastosowanie |
|---|---|
| `duckdb -c "SQL"` | baza w pamięci, nic nie zapisuje |
| `duckdb baza.duckdb -c "SQL"` | trwała baza w pliku |
| `duckdb -readonly baza.duckdb` | odczyt bazy otwartej przez inny proces |
| `duckdb -f skrypt.sql` | wykonanie pliku z zapytaniami |
| `duckdb -csv`, `-json`, `-markdown` | format wyjścia |

W trybie w pamięci dane zniknęły po zakończeniu procesu; wynik zapisuj poleceniem `COPY` w tym samym
wywołaniu.

## 5. Bazy zewnętrzne

```sql
ATTACH 'aplikacja.sqlite' AS s (TYPE sqlite, READ_ONLY);
```

SQLite jest odczytywany przez `sqlite_scanner`. Pułapkę kolumn bez typu opisuje
`references/wczytywanie-danych.md`. Połączenie z PostgreSQL wymaga rozszerzenia `postgres`, które nie
jest zainstalowane, oraz dostępu do serwera bazy; zgłoś potrzebę przed instalacją.

## 6. DuckDB a inne programy

| Zadanie | Program |
|---|---|
| szybki podgląd i czyszczenie CSV w potoku | `qsv`, `mlr` |
| baza aplikacji z wieloma zapisami równocześnie | PostgreSQL (`initdb`, `psql`) |
| plik bazy jednej aplikacji | `sqlite3` |
| analiza w Pythonie | `python-dane` (ten sam silnik: `import duckdb`) |
| testy statystyczne | `rscript` na wyniku z DuckDB |
| raporty WWW na zapytaniach | narzędzie Evidence (skill o raportach statycznych) |
| porównanie czasów zapytań | `hyperfine` |

## 7. Zasady zapisu

- Wyniki i pliki baz zapisuj w katalogu projektu albo w `$TMPDIR`.
- Nie zapisuj w `~` ani w `/danaco-nexus/danaco-programs`.
- Nie używaj wyjścia terminala jako formatu danych; stosuj `COPY` albo `-csv` / `-json`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `duckdb` · danaco-id-0130 · plik `references/srodowisko-i-rozszerzenia.md`

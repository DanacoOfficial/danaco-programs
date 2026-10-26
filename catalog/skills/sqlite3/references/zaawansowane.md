---
skill: sqlite3
danaco-id: danaco-id-0219
program: sqlite3
plik: references/zaawansowane.md
temat: "Indeksy i plan zapytania, UPSERT, funkcje okienkowe, CTE rekurencyjne, WAL i kopie, ATTACH, FTS5 po polsku"
---

# sqlite3 — tematy zaawansowane

Kiedy czytać ten plik: gdy zapytanie jest wolne (plan, indeksy), gdy dane trzeba scalać lub aktualizować
wsadowo (UPSERT, ATTACH), przy raportach rankingowych i sekwencjach (funkcje okienkowe, CTE), przy kopiach bazy
używanej przez aplikację (WAL) i przy wyszukiwaniu pełnotekstowym w polskich tekstach (FTS5). Wyniki
sprawdzone na SQLite 3.53.4 10.10.2026.

## 1. Plan zapytania i indeksy

```bash
sqlite3 baza.db "EXPLAIN QUERY PLAN SELECT * FROM k WHERE kraj = 'PL'"      # `--SCAN k
sqlite3 baza.db "CREATE INDEX ik ON k(kraj)"
sqlite3 baza.db "EXPLAIN QUERY PLAN SELECT * FROM k WHERE kraj = 'PL'"      # `--SEARCH k USING INDEX ik (kraj=?)
```

`SCAN` to przejście całej tabeli, `SEARCH … USING INDEX` — dostęp przez indeks. Indeksuj kolumny z `WHERE`,
`JOIN … ON` i `ORDER BY` w tabelach od kilku tysięcy wierszy; indeks częściowy (`CREATE INDEX … WHERE
status = 'aktywny'`) wystarcza, gdy zapytania zawsze filtrują tym samym warunkiem. Po dużych zmianach danych
`ANALYZE` odświeża statystyki planisty.

## 2. UPSERT, funkcje okienkowe, CTE rekurencyjne

```sql
INSERT INTO k VALUES (1, 'Acme SA', 'PL') ON CONFLICT(id) DO UPDATE SET nazwa = excluded.nazwa;
SELECT nazwa, row_number() OVER (PARTITION BY kraj ORDER BY nazwa) FROM k;   -- pozycja w grupie
WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM c WHERE x < 3) SELECT group_concat(x) FROM c;  -- 1,2,3
```

`excluded.kolumna` to wartość z odrzuconego wstawienia; konflikt wymaga ograniczenia `PRIMARY KEY` albo
`UNIQUE` na podanych kolumnach. Funkcje okienkowe (`row_number`, `rank`, `lag`, `lead`, `sum() OVER`) dają
rankingi i sumy narastające bez kodu po stronie klienta. W CTE rekurencyjnym warunek stopu jest obowiązkowy.

## 3. Wsad w transakcji

Każde polecenie poza jawną transakcją to osobna transakcja z synchronizacją dysku. Wsad tysięcy wstawień
owiń w `BEGIN; … COMMIT;` (heredoc albo `.read plik.sql`) — różnica sięga rzędów wielkości. Do skryptów
dodawaj `-bail`, żeby błąd przerywał wykonanie.

## 4. WAL, kopie i współbieżność

- `PRAGMA journal_mode=WAL` (trwałe dla pliku): czytający nie blokują piszącego, ale nadal pisze jeden
  proces naraz. Przy otwartym połączeniu obok bazy są pliki `-wal` i `-shm`; po zamknięciu ostatniego
  połączenia zawartość wraca do pliku głównego.
- Kopia bazy używanej przez aplikację: `.backup kopia.db` (spójna kopia binarna) albo `.dump > kopia.sql`
  (tekstowy SQL, przenośny). Zwykłe `cp` w trakcie zapisu może dać kopię niespójną.
- `database is locked` oznacza, że inny proces trzyma blokadę zapisu: do odczytu użyj `-readonly`, w
  aplikacji ustaw `PRAGMA busy_timeout = 5000`.
- `PRAGMA integrity_check` (wynik `ok`) sprawdza plik po awarii albo kopiowaniu.

## 5. Kilka baz w jednej sesji (ATTACH)

```sql
ATTACH 'archiwum.db' AS arch;
INSERT INTO k SELECT * FROM arch.k;
DETACH arch;
```

Złączenia i kopiowanie między plikami bez eksportu. Atomowość transakcji obejmującej kilka baz w trybie
WAL dotyczy każdej bazy osobno.

## 6. FTS5 w polskich tekstach

```sql
CREATE VIRTUAL TABLE dok USING fts5(tresc, tokenize = 'unicode61 remove_diacritics 2');
SELECT tresc FROM dok WHERE dok MATCH 'debow*';          -- znajduje „dębowego”
SELECT tresc FROM dok WHERE dok MATCH 'faktura AND host*';
```

`remove_diacritics 2` sprowadza znaki z ogonkami i kreskami (ą, ę, ó, ś, ź, ż) do liter podstawowych, ale
**nie zmienia ł ani Ł** (to osobne litery, bez rozkładu Unicode): zapytanie `uslug*` nie znajdzie
„usługę”, a `usług*` znajdzie; `lodz` nie znajdzie „Łódź”, a `łodz` tak. Zamieniaj ł na l w treści
i w zapytaniu po stronie aplikacji albo dodaj kolumnę znormalizowaną. FTS5 nie odmienia słów — używaj
prefiksów (`faktur*`). Ranking: `ORDER BY bm25(dok)`.

## 7. Sortowanie po polsku

SQLite ma tylko kolacje `BINARY`, `NOCASE` (ASCII) i `RTRIM`: `ORDER BY miasto` daje
`Gdańsk, Kraków, Warszawa, Łódź`. Gdy kolejność alfabetyczna po polsku ma znaczenie w raporcie, sortuj
w PostgreSQL z kolacją ICU `pl-PL` albo po stronie aplikacji (np. Python z `locale.strxfrm` pod `pl_PL.UTF-8`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sqlite3` · danaco-id-0219 · plik `references/zaawansowane.md`

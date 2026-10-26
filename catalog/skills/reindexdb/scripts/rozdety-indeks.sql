-- skill: reindexdb
-- danaco-id: danaco-id-0209
-- program: reindexdb
-- plik: scripts/rozdety-indeks.sql
-- Użycie: psql -X -v ON_ERROR_STOP=1 -d sklep -f rozdety-indeks.sql (bez -1: VACUUM nie działa w transakcji)
-- Tabela t z indeksem t_v; dwie aktualizacje całej kolumny i VACUUM zostawiają indeks kilka razy większy.
CREATE TABLE t (id int PRIMARY KEY, v int NOT NULL);
INSERT INTO t SELECT g, g FROM generate_series(1, 100000) AS g;
CREATE INDEX t_v ON t (v);
UPDATE t SET v = v + 1;
UPDATE t SET v = v + 1;
VACUUM t;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `reindexdb` · danaco-id-0209 · plik `scripts/rozdety-indeks.sql`

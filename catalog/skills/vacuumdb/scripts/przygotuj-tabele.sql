-- skill: vacuumdb
-- danaco-id: danaco-id-0232
-- program: vacuumdb
-- plik: scripts/przygotuj-tabele.sql
-- Użycie: psql -X -q -d sklep -f przygotuj-tabele.sql (klaster z autovacuum=off)
-- Tabela t: 100 000 wierszy, z których 90% usunięto w całej tabeli; statystyki aktywności zapisane od razu.
CREATE TABLE t (id int PRIMARY KEY, v text NOT NULL);
INSERT INTO t SELECT g, md5(g::text) FROM generate_series(1, 100000) AS g;
DELETE FROM t WHERE id % 10 <> 0;
\o /dev/null
SELECT pg_stat_force_next_flush();
\o

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `vacuumdb` · danaco-id-0232 · plik `scripts/przygotuj-tabele.sql`

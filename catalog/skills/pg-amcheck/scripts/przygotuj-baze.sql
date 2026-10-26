-- skill: pg-amcheck
-- danaco-id: danaco-id-0162
-- program: pg_amcheck
-- plik: scripts/przygotuj-baze.sql
-- Użycie: psql -X -q -d sklep -f przygotuj-baze.sql
-- Tabela t: 10 000 wierszy, klucz główny t_pkey i indeks t_v na kolumnie tekstowej (kilka stron).
CREATE TABLE t (id int PRIMARY KEY, v text NOT NULL);
INSERT INTO t SELECT g, md5(g::text) FROM generate_series(1, 10000) AS g;
CREATE INDEX t_v ON t (v);
ANALYZE t;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `pg-amcheck` · danaco-id-0162 · plik `scripts/przygotuj-baze.sql`

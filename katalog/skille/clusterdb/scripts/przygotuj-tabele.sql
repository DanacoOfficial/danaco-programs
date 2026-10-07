-- skill: clusterdb
-- danaco-id: danaco-id-0112
-- program: clusterdb
-- plik: scripts/przygotuj-tabele.sql
-- Użycie: psql -d sklep -f przygotuj-tabele.sql
-- Tworzy tabelę t (klastrowaną po kluczu głównym) i tabelę u (bez klastrowania),
-- obie wypełnione w kolejności malejącej, a potem dopisuje do t kolejne wiersze
-- poza kolejnością indeksu. Dzięki temu clusterdb ma co uporządkować.
CREATE TABLE t (id int PRIMARY KEY, v text);
INSERT INTO t SELECT g, 'x' FROM generate_series(1000, 1, -1) AS g;
CLUSTER t USING t_pkey;
INSERT INTO t SELECT g, 'y' FROM generate_series(2000, 1001, -1) AS g;

CREATE TABLE u (id int PRIMARY KEY, v text);
INSERT INTO u SELECT g, 'x' FROM generate_series(1000, 1, -1) AS g;
ANALYZE;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `clusterdb` · danaco-id-0112 · plik `scripts/przygotuj-tabele.sql`

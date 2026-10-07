-- skill: clusterdb
-- danaco-id: danaco-id-0112
-- program: clusterdb
-- plik: scripts/zlicz-nieuporzadkowane.sql
-- Użycie: psql -d sklep -Atf zlicz-nieuporzadkowane.sql
-- Wypisuje, ile razy w fizycznej kolejności wierszy (ctid) wartość id maleje.
-- Zero oznacza, że tabela jest fizycznie uporządkowana rosnąco po id.
SELECT 't=' || count(*) FROM (SELECT id, lag(id) OVER (ORDER BY ctid) AS poprzedni FROM t) s
WHERE poprzedni > id;
SELECT 'u=' || count(*) FROM (SELECT id, lag(id) OVER (ORDER BY ctid) AS poprzedni FROM u) s
WHERE poprzedni > id;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `clusterdb` · danaco-id-0112 · plik `scripts/zlicz-nieuporzadkowane.sql`

-- skill: oid2name
-- danaco-id: danaco-id-0158
-- program: oid2name
-- plik: scripts/przygotuj-tabele.sql
-- Użycie: psql -X -q -d sklep -f przygotuj-tabele.sql
-- Tabela zamowienia: 20 000 wierszy po około 130 bajtów, czyli plik większy od wszystkich plików katalogu systemowego.
CREATE TABLE zamowienia (id int PRIMARY KEY, opis text NOT NULL);
INSERT INTO zamowienia SELECT g, repeat(md5(g::text), 4) FROM generate_series(1, 20000) AS g;
ANALYZE zamowienia;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `oid2name` · danaco-id-0158 · plik `scripts/przygotuj-tabele.sql`

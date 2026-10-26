-- skill: psql
-- danaco-id: danaco-id-0194
-- program: psql
-- plik: scripts/wektory.sql
-- Użycie: psql -X -v ON_ERROR_STOP=1 -f wektory.sql (klaster z --rozszerzenia)
-- Tabela dok z trzywymiarowymi wektorami i indeksem HNSW pod odległość kosinusową.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE dok (id int PRIMARY KEY, tytul text NOT NULL, e vector(3) NOT NULL);
INSERT INTO dok VALUES
  (1, 'Faktury i płatności', '[1,0,0]'),
  (2, 'Reklamacje towaru', '[0,1,0]'),
  (3, 'Dostawa i kurierzy', '[0,0,1]');
CREATE INDEX dok_e_hnsw ON dok USING hnsw (e vector_cosine_ops);
ANALYZE dok;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `psql` · danaco-id-0194 · plik `scripts/wektory.sql`

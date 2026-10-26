-- skill: vacuumlo
-- danaco-id: danaco-id-0233
-- program: vacuumlo
-- plik: scripts/przygotuj-obiekty.sql
-- Użycie: psql -X -q -d sklep -f przygotuj-obiekty.sql
-- Dwa duże obiekty: umowa wskazana kolumną typu oid w tabeli pliki i jeden osierocony, bez odwołania.
CREATE TABLE pliki (nazwa text PRIMARY KEY, dane oid NOT NULL);
INSERT INTO pliki VALUES ('umowa.pdf', lo_from_bytea(0, convert_to('treść umowy', 'UTF8')));
\o /dev/null
SELECT lo_from_bytea(0, convert_to('sierota', 'UTF8'));
\o

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `vacuumlo` · danaco-id-0233 · plik `scripts/przygotuj-obiekty.sql`

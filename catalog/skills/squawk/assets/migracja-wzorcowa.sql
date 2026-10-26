-- skill: squawk
-- danaco-id: danaco-id-0889
-- program: squawk
-- plik: assets/migracja-wzorcowa.sql
-- Migracja bez zgłoszeń squawk 2.66.0: limity czasu, kolumna dopuszczająca NULL, indeks CONCURRENTLY,
-- polecenia odporne na ponowne uruchomienie. CREATE INDEX CONCURRENTLY nie może działać w transakcji.
SET lock_timeout = '1s';
SET statement_timeout = '5s';
ALTER TABLE users ADD COLUMN IF NOT EXISTS wiek BIGINT;
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_email ON users (email);
-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `squawk` · danaco-id-0889 · plik `assets/migracja-wzorcowa.sql`

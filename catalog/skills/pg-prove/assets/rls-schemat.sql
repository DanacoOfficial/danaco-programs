-- skill: pg-prove · danaco-id-1044 · program: pg_prove · plik: assets/rls-schemat.sql
-- Tabela z polityką RLS po kolumnie klient i rola aplikacji bez prawa własności.
CREATE TABLE zamowienia (klient text NOT NULL, kwota numeric(12,2) NOT NULL);
INSERT INTO zamowienia VALUES ('acme', 100), ('acme', 50), ('beta', 70);
ALTER TABLE zamowienia ENABLE ROW LEVEL SECURITY;
CREATE POLICY wlasne ON zamowienia USING (klient = current_setting('app.klient', true));
CREATE ROLE aplikacja;
GRANT SELECT, UPDATE ON zamowienia TO aplikacja;
GRANT USAGE ON SCHEMA public TO aplikacja;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO aplikacja;
-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `pg-prove` · danaco-id-1044 · plik `assets/rls-schemat.sql`

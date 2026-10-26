-- skill: postgrest
-- danaco-id: danaco-id-0192
-- program: postgrest
-- plik: assets/schemat-probny.sql
-- Schemat próbny API: faktury do odczytu anonimowego, zgłoszenia z Row Level Security dla roli klient (JWT).
CREATE SCHEMA api;

CREATE TABLE api.faktury (id serial PRIMARY KEY, numer text NOT NULL, kwota numeric NOT NULL);
INSERT INTO api.faktury (numer, kwota) VALUES ('FV/1/2026', 50), ('FV/2/2026', 250), ('FV/3/2026', 900);

CREATE TABLE api.zgloszenia (
  id serial PRIMARY KEY,
  wlasciciel text NOT NULL DEFAULT current_setting('request.jwt.claims', true)::json->>'sub',
  tresc text NOT NULL
);
INSERT INTO api.zgloszenia (wlasciciel, tresc) VALUES ('anna', 'Brak faktury za wrzesień'), ('jan', 'Zmiana adresu');
ALTER TABLE api.zgloszenia ENABLE ROW LEVEL SECURITY;
CREATE POLICY wlasne ON api.zgloszenia
  USING (wlasciciel = current_setting('request.jwt.claims', true)::json->>'sub')
  WITH CHECK (wlasciciel = current_setting('request.jwt.claims', true)::json->>'sub');

CREATE ROLE web_anon NOLOGIN;
GRANT USAGE ON SCHEMA api TO web_anon;
GRANT SELECT ON api.faktury TO web_anon;

CREATE ROLE klient NOLOGIN;
GRANT USAGE ON SCHEMA api TO klient;
GRANT SELECT ON api.faktury, api.zgloszenia TO klient;
GRANT INSERT (tresc) ON api.zgloszenia TO klient;
GRANT USAGE ON SEQUENCE api.zgloszenia_id_seq TO klient;

CREATE ROLE authenticator NOINHERIT LOGIN;
GRANT web_anon, klient TO authenticator;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `postgrest` · danaco-id-0192 · plik `assets/schemat-probny.sql`

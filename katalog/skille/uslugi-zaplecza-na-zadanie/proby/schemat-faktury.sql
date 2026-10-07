-- Minimalny schemat testowy dla PostgREST, uruchamiany na WLASNYM, tymczasowym
-- klastrze PostgreSQL (initdb + pg_ctl na porcie niestandardowym, np. 5588) -
-- NIGDY na klastrze produkcyjnym Danaco.
CREATE SCHEMA api;
CREATE TABLE api.faktury (id serial PRIMARY KEY, numer text, kwota numeric);
INSERT INTO api.faktury (numer, kwota) VALUES ('FV/1/2026', 50), ('FV/2/2026', 250);

-- Rola anonimowa: tylko odczyt, uzywana przez PostgREST dla zadan bez tokenu.
CREATE ROLE web_anon NOLOGIN;
GRANT USAGE ON SCHEMA api TO web_anon;
GRANT SELECT ON api.faktury TO web_anon;

-- Rola "authenticator": ta, ktora PostgREST uzywa do polaczenia, przelacza
-- sie na web_anon dla zadan bez naglowka Authorization.
CREATE ROLE authenticator NOINHERIT LOGIN;
GRANT web_anon TO authenticator;

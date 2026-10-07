CREATE TABLE autorzy (
    id BIGSERIAL PRIMARY KEY,
    imie_nazwisko text NOT NULL,
    email text NOT NULL UNIQUE,
    utworzono timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE artykuly (
    id BIGSERIAL PRIMARY KEY,
    autor_id bigint NOT NULL REFERENCES autorzy(id),
    tytul text NOT NULL,
    tresc text NOT NULL,
    opublikowano boolean NOT NULL DEFAULT false
);

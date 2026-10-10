-- skill: quicktype
-- danaco-id: danaco-id-0843
-- program: quicktype
-- plik: assets/kontrakt-faktur/schema.sql
CREATE TABLE podmioty (
  id INTEGER PRIMARY KEY,
  nazwa TEXT NOT NULL,
  nip TEXT,
  email TEXT,
  ulica TEXT NOT NULL,
  kod TEXT NOT NULL,
  miasto TEXT NOT NULL,
  kraj TEXT
);

CREATE TABLE faktury (
  id INTEGER PRIMARY KEY,
  numer TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL CHECK (status IN ('nowa', 'wyslana', 'oplacona', 'anulowana', 'korekta')),
  data_wystawienia TEXT NOT NULL,
  termin_platnosci TEXT,
  sprzedawca_id INTEGER NOT NULL REFERENCES podmioty (id),
  nabywca_id INTEGER NOT NULL REFERENCES podmioty (id),
  uwagi TEXT,
  rabat_procent REAL,
  kwota_brutto REAL NOT NULL
);

CREATE TABLE pozycje (
  faktura_id INTEGER NOT NULL REFERENCES faktury (id),
  lp INTEGER NOT NULL,
  nazwa TEXT NOT NULL,
  ilosc REAL NOT NULL,
  cena_netto REAL NOT NULL,
  vat TEXT NOT NULL,
  PRIMARY KEY (faktura_id, lp)
);

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `quicktype` · danaco-id-0843 · plik `assets/kontrakt-faktur/schema.sql`

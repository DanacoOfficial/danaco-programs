ALTER TABLE users ADD COLUMN wiek INT NOT NULL;
ALTER TABLE users DROP COLUMN stare_pole;
CREATE INDEX idx_users_email ON users (email);

-- skill: duckdb
-- danaco-id: danaco-id-0130
-- program: duckdb
-- plik: scripts/czysc-polskie-faktury.sql
-- Czyszczenie polskiego eksportu (faktury.csv z polski-eksport.sh): wszystko wczytane jako tekst,
-- konwersja funkcjami try_*, a na końcu rozliczenie: ile wierszy weszło, ile wyszło i ile wartości
-- nie dało się odczytać (czyli zostało po cichu zamienione na NULL).
CREATE OR REPLACE TABLE surowe AS
SELECT * FROM read_csv('faktury.csv', encoding='CP1250', delim=';', all_varchar=true);

CREATE OR REPLACE TABLE faktury AS
SELECT
    try_strptime("Data faktury", '%d.%m.%Y')::DATE AS data,
    "NIP nabywcy" AS nip,
    Nabywca AS nabywca,
    try_cast(replace(regexp_replace("Kwota brutto", '[^0-9,]', '', 'g'), ',', '.') AS DECIMAL(12,2)) AS brutto,
    Status AS status
FROM surowe;

SELECT
    (SELECT count(*) FROM surowe) AS wejscie,
    (SELECT count(*) FROM faktury) AS wynik,
    (SELECT count(*) FROM surowe
      WHERE "Data faktury" IS NOT NULL AND try_strptime("Data faktury", '%d.%m.%Y') IS NULL) AS daty_do_poprawy,
    (SELECT count(*) FROM surowe
      WHERE "Kwota brutto" IS NOT NULL AND "Kwota brutto" NOT SIMILAR TO '[0-9 ]+,[0-9]{2} zł') AS kwoty_do_poprawy,
    (SELECT sum(brutto) FROM faktury) AS suma_brutto;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `duckdb` · danaco-id-0130 · plik `scripts/czysc-polskie-faktury.sql`

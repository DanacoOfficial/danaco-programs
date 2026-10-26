-- skill: duckdb
-- danaco-id: danaco-id-0130
-- program: duckdb
-- plik: scripts/szereg-czasowy.sql
-- Sprzedaż miesięczna bez luk i zmiana miesiąc do miesiąca; miesiące bez sprzedaży mają sumę 0.
WITH miesieczne AS (
    SELECT date_trunc('month', data) AS miesiac, sum(kwota) AS suma
    FROM 'sprzedaz.csv'
    GROUP BY 1
), kalendarz AS (
    SELECT unnest(generate_series(DATE '2026-01-01', DATE '2026-03-01', INTERVAL 1 MONTH))::DATE AS miesiac
)
SELECT
    kalendarz.miesiac,
    coalesce(miesieczne.suma, 0) AS suma,
    round(100 * (miesieczne.suma / lag(miesieczne.suma) OVER (ORDER BY kalendarz.miesiac) - 1), 1) AS zmiana_proc
FROM kalendarz
LEFT JOIN miesieczne USING (miesiac)
ORDER BY 1;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `duckdb` · danaco-id-0130 · plik `scripts/szereg-czasowy.sql`

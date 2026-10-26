-- skill: duckdb
-- danaco-id: danaco-id-0130
-- program: duckdb
-- plik: scripts/kontrola-joinu.sql
-- Kontrola złączenia ze słownikiem: powtórzony klucz, suma przed i po JOIN, liczba wierszy.
SELECT miasto, count(*) AS powtorzenia
FROM 'opiekunowie.csv'
GROUP BY miasto
HAVING count(*) > 1;

SELECT
    (SELECT sum(kwota) FROM 'sprzedaz.csv' WHERE miasto IN (SELECT miasto FROM 'opiekunowie.csv')) AS suma_przed,
    sum(s.kwota) AS suma_po_join,
    count(*) AS wiersze_po_join
FROM 'sprzedaz.csv' s
JOIN 'opiekunowie.csv' o USING (miasto);

SELECT count(*) AS wiersze, count(DISTINCT (data, produkt, miasto)) AS unikalne
FROM 'sprzedaz.csv';

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `duckdb` · danaco-id-0130 · plik `scripts/kontrola-joinu.sql`

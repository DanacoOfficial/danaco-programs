-- skill: quicktype
-- danaco-id: danaco-id-0843
-- program: quicktype
-- plik: assets/kontrakt-faktur/queries.sql
-- name: DodajPodmiot :one
INSERT INTO podmioty (nazwa, nip, email, ulica, kod, miasto, kraj)
VALUES (?, ?, ?, ?, ?, ?, ?)
RETURNING *;

-- name: DodajFakture :one
INSERT INTO faktury (numer, status, data_wystawienia, termin_platnosci, sprzedawca_id, nabywca_id, uwagi, rabat_procent, kwota_brutto)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
RETURNING *;

-- name: DodajPozycje :exec
INSERT INTO pozycje (faktura_id, lp, nazwa, ilosc, cena_netto, vat)
VALUES (?, ?, ?, ?, ?, ?);

-- name: PobierzFakture :one
SELECT * FROM faktury WHERE id = ?;

-- name: ListaFakturPoStatusie :many
SELECT * FROM faktury WHERE status = ? ORDER BY data_wystawienia DESC LIMIT ?;

-- name: PozycjeFaktury :many
SELECT * FROM pozycje WHERE faktura_id = ? ORDER BY lp;

-- name: SumaNettoFaktury :one
SELECT CAST(COALESCE(SUM(ilosc * cena_netto), 0) AS REAL) AS suma_netto
FROM pozycje WHERE faktura_id = ?;

-- name: ZmienStatus :exec
UPDATE faktury SET status = ? WHERE id = ?;

-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
-- Skill `quicktype` · danaco-id-0843 · plik `assets/kontrakt-faktur/queries.sql`

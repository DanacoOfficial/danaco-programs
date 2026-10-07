-- name: PobierzAutora :one
SELECT * FROM autorzy WHERE id = $1;

-- name: ListujAutorow :many
SELECT * FROM autorzy ORDER BY imie_nazwisko;

-- name: UtworzAutora :one
INSERT INTO autorzy (imie_nazwisko, email) VALUES ($1, $2) RETURNING *;

-- name: ListujOpublikowaneArtykulyAutora :many
SELECT a.* FROM artykuly a WHERE a.autor_id = $1 AND a.opublikowano = true ORDER BY a.id;

-- name: UsunAutora :exec
DELETE FROM autorzy WHERE id = $1;

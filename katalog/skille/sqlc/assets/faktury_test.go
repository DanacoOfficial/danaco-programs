// skill: sqlc
// danaco-id: danaco-id-0887
// program: sqlc
// plik: assets/faktury_test.go

package main

import (
	"context"
	"database/sql"
	_ "embed"
	"testing"

	"przyklad.pl/faktury/db"
	_ "modernc.org/sqlite"
)

//go:embed schema.sql
var schemat string

func TestFaktury(t *testing.T) {
	ctx := context.Background()
	b, _ := sql.Open("sqlite", ":memory:")
	if _, err := b.Exec(schemat); err != nil {
		t.Fatal(err)
	}
	q := db.New(b)
	f, err := q.DodajFakture(ctx, db.DodajFaktureParams{Numer: "FV/1", KwotaGr: 12300})
	if err != nil || f.ID != 1 {
		t.Fatal(err)
	}
	if _, err := q.DodajFakture(ctx, db.DodajFaktureParams{Numer: "FV/1", KwotaGr: 1}); err == nil {
		t.Fatal("brak błędu UNIQUE")
	}
	s, _ := q.SumaOd(ctx, 1)
	if s != 12300 {
		t.Fatalf("suma %d", s)
	}
	t.Logf("suma %d", s)
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `sqlc` · danaco-id-0887 · plik `assets/faktury_test.go`

// skill: staticcheck · danaco-id-0890 · program: staticcheck · plik: assets/usterki.go
// Pakiet z celowymi usterkami: SA4017, ST1005, SA1019, SA1012, U1000, SA6005.
package sc

import (
	"context"
	"errors"
	"strings"
	"time"
)

func Termin(d time.Time) time.Time {
	d.Add(14 * 24 * time.Hour)
	return d
}

func Blad() error { return errors.New("Zły numer.") }

func Tytul(s string) string { return strings.Title(s) }

func Ctx() { _ = context.Cause(nil) }

func zapomniana() {}

func Rowne(a, b string) bool { return strings.ToLower(a) == strings.ToLower(b) }

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

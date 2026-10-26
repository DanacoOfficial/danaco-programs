// skill: fyne · danaco-id-0706 · program: fyne · plik: assets/ui_test.go
package main

import (
	"testing"

	"fyne.io/fyne/v2/test"
)

func TestPrzycisk(t *testing.T) {
	test.NewApp()
	l, b := zbuduj()
	test.Tap(b)
	if l.Text != "1" {
		t.Fatalf("etykieta: %q", l.Text)
	}
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

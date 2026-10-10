// skill: go · danaco-id-0718 · program: go · plik: assets/main_test.go
package main

import "testing"

func TestSuma(t *testing.T) {
	if Suma(2, 3) != 5 {
		t.Fatal("zła suma")
	}
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

// skill: benchstat | danaco-id: danaco-id-0641 | program: benchstat | plik: assets/modul-probny/domena/suma_test.go
package domena

import "testing"

func BenchmarkSuma(b *testing.B) {
	wartosci := make([]int, 1000)
	for i := range wartosci {
		wartosci[i] = i
	}
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		Suma(wartosci)
	}
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. Skill benchstat · danaco-id-0641 · plik assets/modul-probny/domena/suma_test.go

// skill: pprof · danaco-id-0820 · program: pprof · plik: assets/sklejanie_test.go
// Dwa sposoby sklejania napisów do porównania w profilu CPU i pamięci.
package pp

import (
	"strings"
	"testing"
)

func Skladaj(n int) string {
	s := ""
	for i := 0; i < n; i++ {
		s += "x"
	}
	return s
}

func Buduj(n int) string {
	var b strings.Builder
	for i := 0; i < n; i++ {
		b.WriteString("x")
	}
	return b.String()
}

func BenchmarkSkladaj(b *testing.B) { for i := 0; i < b.N; i++ { Skladaj(2000) } }
func BenchmarkBuduj(b *testing.B)   { for i := 0; i < b.N; i++ { Buduj(2000) } }

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

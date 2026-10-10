// skill: go · danaco-id-0718 · program: go · plik: assets/wyscig_test.go
package wyscig

import (
	"sync"
	"testing"
)

// Celowy wyścig: licznik zwiększany bez synchronizacji z 50 gorutyn.
func TestWyscig(t *testing.T) {
	licznik := 0
	var wg sync.WaitGroup
	for i := 0; i < 50; i++ {
		wg.Add(1)
		go func() { defer wg.Done(); licznik++ }()
	}
	wg.Wait()
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

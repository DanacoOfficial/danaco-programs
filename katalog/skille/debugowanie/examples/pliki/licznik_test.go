package gorace

import "testing"

func TestZlicz(t *testing.T) {
	w := make([]string, 1000)
	for i := range w {
		w[i] = "abc"
	}
	if got := Zlicz(w); got != 3000 {
		t.Fatalf("Zlicz = %d, oczekiwano 3000", got)
	}
}

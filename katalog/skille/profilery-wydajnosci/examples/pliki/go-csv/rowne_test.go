package raport

import (
	"fmt"
	"testing"
)

// Ten sam wynik co wersja 1 (fmt.Sprintf("%.2f")) – optymalizacja nie może zmienić wyjścia.
func TestCSVJakSprintf(t *testing.T) {
	d := dane()
	var oczek string
	for _, w := range d {
		for j, v := range w {
			if j > 0 {
				oczek += ";"
			}
			oczek += fmt.Sprintf("%.2f", v)
		}
		oczek += "\n"
	}
	if CSV(d) != oczek {
		t.Fatal("wynik różni się od wersji 1")
	}
}

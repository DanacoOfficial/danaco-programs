// skill: kontrola
// danaco-id: danaco-id-0643
// program: kontrola
// plik: assets/wzorce-testow/tabela_test.go
package faktury

import "testing"

// Wzór testu tabelarycznego (Go). Wartości oczekiwane pochodzą z wymagania:
// odsetki 8% rocznie do 30 dni zwłoki włącznie, 12% od 31 dnia, wynik do groszy.
func TestOdsetkiTabela(t *testing.T) {
	przypadki := []struct {
		nazwa      string
		kwota      float64
		dni        int
		oczekiwane float64
	}{
		{"zero dni", 1000, 0, 0},
		{"ujemne dni", 1000, -3, 0},
		{"jeden dzien", 36500, 1, 8},
		{"stawka podstawowa", 1000, 10, 2.19},
		{"granica 30 dni", 1000, 30, 6.58},
		{"stawka podwyzszona", 1000, 31, 10.19},
		{"pelny rok", 36500, 365, 4380},
	}
	for _, p := range przypadki {
		t.Run(p.nazwa, func(t *testing.T) {
			if got := Odsetki(p.kwota, p.dni); got != p.oczekiwane {
				t.Fatalf("Odsetki(%v, %d) = %v, oczekiwano %v", p.kwota, p.dni, got, p.oczekiwane)
			}
		})
	}
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `danaco-quality-check` · danaco-id-0643 · plik `assets/wzorce-testow/tabela_test.go`

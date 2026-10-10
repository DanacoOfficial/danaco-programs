#!/bin/bash
# skill: dlv · danaco-id-0692 · program: dlv · plik: scripts/program-probny.sh
# Tworzy w bieżącym katalogu moduł danaco.pl/probadlv: pakiet rabat z nieudanym testem i program main.
set -euo pipefail
go mod init danaco.pl/probadlv >/dev/null 2>&1
mkdir -p rabat
cat > rabat/rabat.go <<'GO'
package rabat

// PoRabacie zwraca cenę po rabacie; rabat jest ograniczony do 50%.
func PoRabacie(cena, rabat int) int {
	if rabat > 50 {
		rabat = 50
	}
	return cena - cena*rabat/100
}
GO
cat > rabat/rabat_test.go <<'GO'
package rabat

import "testing"

func TestPoRabacie(t *testing.T) {
	for _, p := range []struct{ cena, rabat, chce int }{{1000, 10, 900}, {10000, 70, 3000}} {
		if w := PoRabacie(p.cena, p.rabat); w != p.chce {
			t.Errorf("PoRabacie(%d, %d) = %d, chcę %d", p.cena, p.rabat, w, p.chce)
		}
	}
}
GO
cat > main.go <<'GO'
package main

import (
	"fmt"

	"danaco.pl/probadlv/rabat"
)

type Pozycja struct {
	Nazwa       string
	Cena, Rabat int
}

func suma(p []Pozycja) int {
	s := 0
	for _, x := range p {
		s += rabat.PoRabacie(x.Cena, x.Rabat)
	}
	return s
}

func main() {
	p := []Pozycja{{"Logo", 150000, 10}, {"Strona", 800000, 20}, {"Hosting", 36000, 0}}
	fmt.Println("Suma:", suma(p))
}
GO

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

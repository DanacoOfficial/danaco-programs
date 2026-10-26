#!/bin/sh
# skill: go-mutesting
# danaco-id: danaco-id-1259
# program: go-mutesting
# plik: scripts/modul-probny.sh
# Zakłada w KATALOG moduł Go „porownanie” z czterema funkcjami (Dodatni, Brutto, Rabat, Max)
# i celowo słabymi testami: brak wartości granicznych, brak testu Max. Służy do prób testów
# mutacyjnych i do porównań go-mutesting z innymi narzędziami na tym samym wejściu.
# Użycie: modul-probny.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K"
cat > "$K/go.mod" <<'GO'
module porownanie
go 1.21
GO
cat > "$K/kalk.go" <<'GO'
package porownanie

func Dodatni(x int) bool {
	if x > 0 {
		return true
	}
	return false
}

func Brutto(netto, stawka int) int {
	return netto + netto*stawka/100
}

func Rabat(kwota int) int {
	if kwota >= 1000 {
		return kwota - kwota/10
	}
	return kwota
}

func Max(a, b int) int {
	if a > b {
		return a
	}
	return b
}
GO
cat > "$K/kalk_test.go" <<'GO'
package porownanie

import "testing"

func TestDodatni(t *testing.T) {
	if !Dodatni(5) {
		t.Fatal("5")
	}
}

func TestBrutto(t *testing.T) {
	if Brutto(100, 23) != 123 {
		t.Fatal("brutto")
	}
}

func TestRabat(t *testing.T) {
	if Rabat(2000) != 1800 {
		t.Fatal("rabat")
	}
}
GO
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `go-mutesting` · danaco-id-1259 · plik `scripts/modul-probny.sh`

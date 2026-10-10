#!/usr/bin/env bash
# skill: scip
# danaco-id: danaco-id-0869
# program: scip
# plik: scripts/modul-go-probny.sh
#
# Tworzy w bieżącym katalogu mały moduł Go (interfejs Ksztalt, typ Kwadrat, funkcja Dodaj)
# i buduje jego indeks index.scip przez scip-go — materiał do prób poleceń scip.
# Użycie: modul-go-probny.sh
set -euo pipefail

cat > go.mod <<'GO'
module przyklad

go 1.22
GO
cat > main.go <<'GO'
package main

import "fmt"

type Ksztalt interface{ Pole() float64 }

type Kwadrat struct{ Bok float64 }

func (k Kwadrat) Pole() float64 { return k.Bok * k.Bok }

func Dodaj(a, b int) int { return a + b }

func main() {
	fmt.Println(Dodaj(1, 2), Kwadrat{2}.Pole())
}
GO
scip-go index --quiet
echo "indeks: $PWD/index.scip"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scip` · danaco-id-0869 · plik `scripts/modul-go-probny.sh`

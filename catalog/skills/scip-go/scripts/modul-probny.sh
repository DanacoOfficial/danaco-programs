#!/usr/bin/env bash
# skill: scip-go
# danaco-id: danaco-id-0871
# program: scip-go
# plik: scripts/modul-probny.sh
#
# Tworzy w bieżącym katalogu mały moduł Go bez zależności zewnętrznych: interfejs Ksztalt,
# typ Kwadrat implementujący go, funkcję Dodaj i main — materiał do prób indeksowania.
# Użycie: modul-probny.sh
set -euo pipefail

printf 'module przyklad\n\ngo 1.22\n' > go.mod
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
echo "moduł próbny: $PWD"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scip-go` · danaco-id-0871 · plik `scripts/modul-probny.sh`

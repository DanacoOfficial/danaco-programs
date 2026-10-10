#!/bin/bash
# skill: go-callvis · danaco-id-0719 · program: go-callvis · plik: scripts/modul-probny.sh
# Tworzy w bieżącym katalogu moduł przyklad.pl/cv z łańcuchem wywołań main → raport.Wypisz → liczenie.Brutto → liczenie.Netto.
set -euo pipefail
go mod init przyklad.pl/cv >/dev/null 2>&1
mkdir -p liczenie raport
printf 'package liczenie\n\nfunc Netto(b float64) float64 { return b / 1.23 }\n\nfunc Brutto(n float64) float64 { return Netto(n*1.23) * 1.23 }\n' > liczenie/liczenie.go
printf 'package raport\n\nimport (\n\t"fmt"\n\n\t"przyklad.pl/cv/liczenie"\n)\n\nfunc Wypisz(n float64) string { return fmt.Sprintf("%%.2f", liczenie.Brutto(n)) }\n' > raport/raport.go
printf 'package main\n\nimport (\n\t"fmt"\n\n\t"przyklad.pl/cv/raport"\n)\n\nfunc main() { fmt.Println(raport.Wypisz(100)) }\n' > main.go
go build ./...

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

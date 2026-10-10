#!/bin/bash
# skill: gopls · danaco-id-0724 · program: gopls · plik: scripts/modul-probny.sh
# Tworzy w bieżącym katalogu moduł przyklad.pl/powitanie: funkcja z testem i interfejs z dwiema implementacjami.
set -euo pipefail
go mod init przyklad.pl/powitanie >/dev/null 2>&1
cat > main.go <<'GO'
package main

import "fmt"

var Wersja = "dev"

// Powitanie zwraca powitanie po polsku.
func Powitanie(imie string) string {
	return fmt.Sprintf("Cześć, %s", imie)
}

func main() {
	fmt.Println(Powitanie("Ala"))
}
GO
printf 'package main\n\nimport "testing"\n\nfunc TestPowitanie(t *testing.T) {\n\tif Powitanie("Ola") == "" {\n\t\tt.Fatal("puste")\n\t}\n}\n' > main_test.go
cat > interfejs.go <<'GO'
package main

type Powitajacy interface {
	Powiedz() string
}

type Polski struct{}

func (Polski) Powiedz() string { return "Dzień dobry" }

type Angielski struct{}

func (Angielski) Powiedz() string { return "Hello" }
GO

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

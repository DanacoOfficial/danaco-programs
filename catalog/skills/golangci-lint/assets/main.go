// skill: golangci-lint · danaco-id-0723 · program: golangci-lint · plik: assets/main.go
// Plik z dwiema celowymi usterkami: niesprawdzony błąd Close i nieefektywne przypisanie.
package main

import "os"

func main() {
	f, _ := os.Open("/etc/hostname")
	f.Close()
	x := 1
	x = 2
	_ = x
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

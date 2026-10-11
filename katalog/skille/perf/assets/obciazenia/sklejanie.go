// skill: perf
// danaco-id: danaco-id-0812
// program: perf
// plik: assets/obciazenia/sklejanie.go
package main

import (
	"fmt"
	"os"
	"strings"
)

func raportWolny(n int) string {
	raport := ""
	for i := 0; i < n; i++ {
		raport += fmt.Sprintf("pozycja %d;", i)
	}
	return raport
}

func raportSzybki(n int) string {
	var b strings.Builder
	for i := 0; i < n; i++ {
		fmt.Fprintf(&b, "pozycja %d;", i)
	}
	return b.String()
}

func main() {
	n := 30000
	if len(os.Args) > 1 && os.Args[1] == "wolny" {
		fmt.Println("wolny", len(raportWolny(n)))
		return
	}
	fmt.Println("szybki", len(raportSzybki(n)))
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `perf` · danaco-id-0812 · plik `assets/obciazenia/sklejanie.go`

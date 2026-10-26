// skill: go · danaco-id-0718 · program: go · plik: assets/main.go
package main

import "fmt"

var Wersja = "dev"

func Suma(l ...int) int {
	s := 0
	for _, x := range l {
		s += x
	}
	return s
}

func main() { fmt.Println("Suma:", Suma(1, 2, 3), "wersja", Wersja) }

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

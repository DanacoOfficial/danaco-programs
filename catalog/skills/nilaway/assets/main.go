// skill: nilaway · danaco-id-0795 · program: nilaway · plik: assets/main.go
// Program z dwoma przepływami nil: wynik funkcji bez sprawdzenia i odczyt z mapy wskaźników.
package main

import (
	"fmt"
	"os"
)

type Konfig struct{ Nazwa string }

func wczytaj(sciezka string) *Konfig {
	if _, err := os.Stat(sciezka); err != nil {
		return nil
	}
	return &Konfig{Nazwa: sciezka}
}

func main() {
	k := wczytaj("brak.toml")
	fmt.Println(k.Nazwa)
	m := map[string]*Konfig{}
	fmt.Println(m["x"].Nazwa)
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

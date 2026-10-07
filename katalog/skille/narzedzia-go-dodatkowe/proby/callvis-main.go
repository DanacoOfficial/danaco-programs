package main

import "fmt"

func main() {
	wynik := raport(123.0, 0.23)
	fmt.Println(wynik)
}

func raport(brutto, stawkaVat float64) string {
	n := netto(brutto, stawkaVat)
	return fmt.Sprintf("Netto: %.2f", n)
}

func netto(brutto, stawkaVat float64) float64 {
	return brutto / (1 + stawkaVat)
}

package main

import "fmt"

// ObsluzZadanie przetwarza pojedyncze zadanie i zwraca jego opis.
func ObsluzZadanie(identyfikator int) string {
	return fmt.Sprintf("zadanie-%d", identyfikator)
}

func main() {
	fmt.Println(ObsluzZadanie(1))
}

package main

import "fmt"

var Wersja = "dev"

// Powitanie zwraca powitanie po polsku.
func Powitanie(imie string) string {
	return fmt.Sprintf("Witaj, %s! Łączymy się z serwerem Danaco.", imie)
}

func main() {
	fmt.Println(Powitanie("Nexus"), "wersja:", Wersja)
}

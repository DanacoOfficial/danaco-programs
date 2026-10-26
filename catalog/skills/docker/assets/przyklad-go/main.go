// skill: docker
// danaco-id: danaco-id-1211
// program: docker
// plik: assets/przyklad-go/main.go
// Mała usługa HTTP do pomiarów obrazu: /zdrowie, sekret z pliku HASLO_PLIK, podkomenda zdrowie.

package main

import (
	"fmt"
	"net/http"
	"os"
	"time"
)

func main() {
	if len(os.Args) > 1 && os.Args[1] == "zdrowie" {
		klient := http.Client{Timeout: 2 * time.Second}
		odpowiedz, err := klient.Get("http://127.0.0.1:8080/zdrowie")
		if err != nil || odpowiedz.StatusCode != http.StatusOK {
			os.Exit(1)
		}
		return
	}

	haslo := ""
	if sciezka := os.Getenv("HASLO_PLIK"); sciezka != "" {
		zawartosc, err := os.ReadFile(sciezka)
		if err != nil {
			fmt.Fprintln(os.Stderr, "brak pliku sekretu:", err)
			os.Exit(1)
		}
		haslo = string(zawartosc)
	}

	http.HandleFunc("/zdrowie", func(w http.ResponseWriter, _ *http.Request) {
		fmt.Fprintln(w, "ok")
	})
	http.HandleFunc("/", func(w http.ResponseWriter, _ *http.Request) {
		fmt.Fprintf(w, "sekret wczytany: %t\n", haslo != "")
	})
	if err := http.ListenAndServe(":8080", nil); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `docker` · danaco-id-1211 · plik `assets/przyklad-go/main.go`

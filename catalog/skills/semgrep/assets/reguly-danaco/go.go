// skill: semgrep · danaco-id: danaco-id-0086 · program: semgrep · plik: assets/reguly-danaco/go.go
package main

import (
	"net/http"
	"os"
	"path/filepath"
)

// ruleid: danaco-go-sekret-w-kodzie
const hasloBazy = "haslo-produkcyjne-2026"

// ok: danaco-go-sekret-w-kodzie
const hasloKrotkie = "abc"

func pobierz(w http.ResponseWriter, r *http.Request) {
	adres := r.URL.Query().Get("url")
	// ruleid: danaco-go-ssrf
	http.Get(adres)
	// ok: danaco-go-ssrf
	http.Get("https://api.example.pl/kursy")
}

func plik(w http.ResponseWriter, r *http.Request) {
	nazwa := r.URL.Query().Get("nazwa")
	// ruleid: danaco-go-sciezka-z-danych-zadania
	os.Open("/srv/pliki/" + nazwa)
	// ok: danaco-go-sciezka-z-danych-zadania
	os.Open("/srv/pliki/" + filepath.Base(nazwa))
	// ok: danaco-go-sciezka-z-danych-zadania
	os.Open("/srv/pliki/regulamin.txt")
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `semgrep` · danaco-id-0086 · plik `assets/reguly-danaco/go.go`

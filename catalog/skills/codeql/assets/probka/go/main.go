// skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: assets/probka/go/main.go
package main

import (
	"database/sql"
	"fmt"
	"html"
	"net/http"
	"os"
	"path/filepath"
	"strings"
)

const katalogPlikow = "/srv/sklep/pliki"

var baza *sql.DB

func produkt(w http.ResponseWriter, r *http.Request) {
	nazwa := r.URL.Query().Get("nazwa")
	wiersze, _ := baza.Query("SELECT * FROM produkty WHERE nazwa = '" + nazwa + "'") // [V:sqli]
	defer wiersze.Close()
}

func produktBezpieczny(w http.ResponseWriter, r *http.Request) {
	nazwa := r.URL.Query().Get("nazwa")
	wiersze, _ := baza.Query("SELECT * FROM produkty WHERE nazwa = ?", nazwa) // [S:sqli]
	defer wiersze.Close()
}

func plik(w http.ResponseWriter, r *http.Request) {
	nazwa := r.URL.Query().Get("nazwa")
	dane, _ := os.ReadFile(filepath.Join(katalogPlikow, nazwa)) // [V:sciezka]
	w.Write(dane)
}

func plikBezpieczny(w http.ResponseWriter, r *http.Request) {
	nazwa := filepath.Base(r.URL.Query().Get("nazwa"))
	if strings.Contains(nazwa, "..") {
		http.Error(w, "nieprawidlowa nazwa", http.StatusBadRequest)
		return
	}
	dane, _ := os.ReadFile(filepath.Join(katalogPlikow, nazwa)) // [S:sciezka]
	w.Write(dane)
}

func witaj(w http.ResponseWriter, r *http.Request) {
	imie := r.URL.Query().Get("imie")
	fmt.Fprintf(w, "<h1>Witaj, %s</h1>", imie) // [V:xss]
}

func witajBezpieczny(w http.ResponseWriter, r *http.Request) {
	imie := r.URL.Query().Get("imie")
	fmt.Fprintf(w, "<h1>Witaj, %s</h1>", html.EscapeString(imie)) // [S:xss]
}

func main() {
	http.HandleFunc("/produkt", produkt)
	http.HandleFunc("/produkt-bezpieczny", produktBezpieczny)
	http.HandleFunc("/plik", plik)
	http.HandleFunc("/plik-bezpieczny", plikBezpieczny)
	http.HandleFunc("/witaj", witaj)
	http.HandleFunc("/witaj-bezpieczny", witajBezpieczny)
	http.ListenAndServe(":8080", nil)
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `codeql` · danaco-id-0059 · plik `assets/probka/go/main.go`

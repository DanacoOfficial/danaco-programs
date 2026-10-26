// skill: semgrep · danaco-id-0086 · program: semgrep · plik: assets/probka/go/main.go
package main

import (
	"crypto/md5"
	"crypto/tls"
	"database/sql"
	"fmt"
	"html/template"
	"net/http"
	"os"
	"os/exec"
)

const hasloBazy = "haslo-produkcyjne-2026" // [V:sekret]

var baza *sql.DB

func zamowienie(w http.ResponseWriter, r *http.Request) {
	numer := r.URL.Query().Get("numer")
	baza.Query(fmt.Sprintf("SELECT * FROM zamowienia WHERE numer = '%s'", numer)) // [V:sqli]
	baza.Query("SELECT * FROM zamowienia WHERE numer = $1", numer)                // [S:sqli]
}

func ping(w http.ResponseWriter, r *http.Request) {
	host := r.URL.Query().Get("host")
	exec.Command("sh", "-c", "ping -c1 "+host).Run() // [V:polecenie]
	exec.Command("ping", "-c1", host).Run()          // [S:polecenie]
}

func pobierz(w http.ResponseWriter, r *http.Request) {
	adres := r.URL.Query().Get("url")
	http.Get(adres)                          // [V:ssrf]
	http.Get("https://api.example.pl/kursy") // [S:ssrf]
}

func powitanie(w http.ResponseWriter, r *http.Request) {
	imie := r.URL.Query().Get("imie")
	fmt.Fprint(w, template.HTML("<h1>Witaj "+imie+"</h1>")) // [V:xss]
	fmt.Fprint(w, template.HTML("<h1>Witaj</h1>"))          // [S:xss]
}

func plik(w http.ResponseWriter, r *http.Request) {
	os.Open("/srv/pliki/" + r.URL.Query().Get("nazwa")) // [V:sciezka]
	os.Open("/srv/pliki/regulamin.txt")                 // [S:sciezka]
}

func skrot(haslo string) []byte {
	suma := md5.Sum([]byte(haslo)) // [V:kryptografia]
	return suma[:]
}

func klient() *http.Client {
	return &http.Client{Transport: &http.Transport{TLSClientConfig: &tls.Config{InsecureSkipVerify: true}}} // [V:tls]
}

func main() {
	http.HandleFunc("/zamowienie", zamowienie)
	http.HandleFunc("/ping", ping)
	http.HandleFunc("/pobierz", pobierz)
	http.HandleFunc("/powitanie", powitanie)
	http.HandleFunc("/plik", plik)
	http.ListenAndServe(":8080", nil)
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `semgrep` · danaco-id-0086 · plik `assets/probka/go/main.go`

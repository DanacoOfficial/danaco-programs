#!/bin/bash
# skill: goreleaser · danaco-id-0725 · program: goreleaser · plik: scripts/projekt-probny.sh
# Tworzy w bieżącym katalogu repozytorium git z programem Go "licz" (flaga --version, zmienna version),
# konfiguracją z goreleaser init, tagiem v0.1.0 i zdalnym origin (bez sieci). Argument "bez-remote" pomija origin.
set -euo pipefail
go mod init przyklad.pl/licz >/dev/null 2>&1
cat > main.go <<'GO'
package main

import (
	"flag"
	"fmt"
)

var version = "dev"

func main() {
	v := flag.Bool("version", false, "wypisz wersję")
	flag.Parse()
	if *v {
		fmt.Println(version)
		return
	}
	fmt.Println("licz")
}
GO
git init -q . && git config user.email proba@example.com && git config user.name proba
goreleaser init >/dev/null 2>&1
git add -A && git commit -qm "pierwsze wydanie" && git tag v0.1.0
if [ "${1:-}" != "bez-remote" ]; then
	git remote add origin https://github.com/firma/licz.git
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

#!/usr/bin/env bash
# skill: govulncheck
# danaco-id: danaco-id-0063
# program: govulncheck
# plik: scripts/przyklad-modul.sh
# Tworzy w katalogu bieżącym mały moduł Go zależny od golang.org/x/text w wersji
# podanej jako argument i wywołujący language.Parse (podatność GO-2021-0113 w v0.3.0,
# naprawiona w v0.3.7). Ustawia zapisywalny GOMODCACHE w katalogu bieżącym.
set -eu
wersja="${1:?podaj wersję x/text, np. v0.3.0}"
export GOMODCACHE="$PWD/gomod" GOFLAGS=-mod=mod GOTOOLCHAIN=local
cat > go.mod <<MOD
module przyklad
go 1.21
require golang.org/x/text $wersja
MOD
cat > main.go <<'GO'
package main

import "golang.org/x/text/language"

func main() { _, _ = language.Parse("en-US-u-va-posix") }
GO
# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `govulncheck` · danaco-id-0063 · plik `scripts/przyklad-modul.sh`

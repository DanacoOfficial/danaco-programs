#!/usr/bin/env bash
# skill: gremlins
# danaco-id: danaco-id-1252
# program: gremlins
# plik: scripts/modul-go.sh
# Tworzy w katalogu bieżącym mały moduł Go z funkcją Dodatni i słabym testem,
# który nie wykrywa mutacji granicy warunku — dobre wejście do próby gremlins.
set -eu
cat > go.mod <<'MOD'
module przyklad
go 1.21
MOD
cat > kalk.go <<'GO'
package przyklad

func Dodatni(x int) bool {
	if x > 0 {
		return true
	}
	return false
}
GO
cat > kalk_test.go <<'GO'
package przyklad

import "testing"

func TestDodatni(t *testing.T) {
	if !Dodatni(5) {
		t.Fatal("5 ma byc dodatnie")
	}
}
GO
# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gremlins` · danaco-id-1252 · plik `scripts/modul-go.sh`

#!/bin/sh
# skill: gotestsum
# danaco-id: danaco-id-1017
# program: gotestsum
# plik: scripts/modul-probny.sh
# Zakłada w KATALOG moduł Go „danaco.pl/probagts” do prób gotestsum:
#   kalk   testy tabelaryczne z podtestami (vat23, vat8, zwolniony) i wolny test 300 ms (pomijany z -short)
#   siec   TestZly (pada zawsze) i TestNiestabilny (pada przy pierwszym uruchomieniu, potem przechodzi;
#          stan w pliku KATALOG/.niestabilny)
#   pusty  pakiet bez testów
# Użycie: modul-probny.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K/kalk" "$K/siec" "$K/pusty"
D=$(cd "$K" && pwd)
printf 'module danaco.pl/probagts\n\ngo 1.21\n' > "$K/go.mod"
cat > "$K/kalk/kalk.go" <<'GO'
package kalk

func Brutto(netto, stawka int) int { return netto + netto*stawka/100 }
GO
cat > "$K/kalk/kalk_test.go" <<'GO'
package kalk

import (
	"testing"
	"time"
)

func TestBrutto(t *testing.T) {
	przypadki := []struct {
		nazwa         string
		netto, stawka int
		oczekiwane    int
	}{
		{"vat23", 10000, 23, 12300},
		{"vat8", 10000, 8, 10800},
		{"zwolniony", 10000, 0, 10000},
	}
	for _, p := range przypadki {
		t.Run(p.nazwa, func(t *testing.T) {
			if w := Brutto(p.netto, p.stawka); w != p.oczekiwane {
				t.Errorf("Brutto(%d,%d)=%d, chce %d", p.netto, p.stawka, w, p.oczekiwane)
			}
		})
	}
}

func TestWolny(t *testing.T) {
	if testing.Short() {
		t.Skip("wolny test pomijany z -short")
	}
	time.Sleep(300 * time.Millisecond)
}
GO
cat > "$K/siec/siec_test.go" <<GO
package siec

import (
	"os"
	"testing"
)

func TestZly(t *testing.T) {
	if 2+2 != 5 {
		t.Errorf("oczekiwano 5, jest %d", 2+2)
	}
}

func TestNiestabilny(t *testing.T) {
	znacznik := "$D/.niestabilny"
	if _, err := os.Stat(znacznik); err != nil {
		_ = os.WriteFile(znacznik, []byte("1"), 0o600)
		t.Fatal("pierwsze uruchomienie pada")
	}
}
GO
printf 'package pusty\n\nfunc Nic() {}\n' > "$K/pusty/pusty.go"
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gotestsum` · danaco-id-1017 · plik `scripts/modul-probny.sh`

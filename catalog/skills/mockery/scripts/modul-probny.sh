#!/bin/bash
# skill: mockery · danaco-id-0787 · program: mockery · plik: scripts/modul-probny.sh
# Tworzy w bieżącym katalogu moduł przyklad.pl/sklep z interfejsem Kontrola, konfiguracją .mockery.yaml
# i testem korzystającym z atrapy; zależności testify bierze ze wspólnej pamięci modułów bez sieci.
set -euo pipefail
skill_dir="$(cd "$(dirname "$0")/.." && pwd)"
go mod init przyklad.pl/sklep >/dev/null 2>&1
mkdir -p platnosci
cat > platnosci/platnosci.go <<'GO'
package platnosci

import "context"

type Kontrola interface {
	Obciaz(ctx context.Context, kwota int) (string, error)
}

func Zaplac(ctx context.Context, b Kontrola, kwota int) (string, error) {
	return b.Obciaz(ctx, kwota)
}
GO
cp "$skill_dir/assets/mockery.yaml" .mockery.yaml
cp "$skill_dir/assets/platnosci_test.go" platnosci/platnosci_test.go
GOPROXY=off GOFLAGS=-mod=mod go get github.com/stretchr/testify@v1.11.1 >/dev/null 2>&1
GOPROXY=off go mod tidy >/dev/null 2>&1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

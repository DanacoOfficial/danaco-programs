// skill: mockery · danaco-id-0787 · program: mockery · plik: assets/platnosci_test.go
package platnosci

import (
	"context"
	"errors"
	"testing"

	"github.com/stretchr/testify/mock"
)

func TestZaplac(t *testing.T) {
	b := NewMockKontrola(t)
	b.EXPECT().Obciaz(mock.Anything, 500).Return("T-1", nil).Once()
	b.EXPECT().Obciaz(mock.Anything, 0).Return("", errors.New("odmowa")).Once()
	if id, err := Zaplac(context.Background(), b, 500); err != nil || id != "T-1" {
		t.Fatal(id, err)
	}
	if _, err := Zaplac(context.Background(), b, 0); err == nil {
		t.Fatal("brak błędu")
	}
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

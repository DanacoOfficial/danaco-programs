---
name: mockgen
description: "Generuje atrapy interfejsów Go dla testów jednostkowych z biblioteką gomock (go.uber.org/mock 0.6): tryb source z pliku .go i tryb package z importu, oczekiwania EXPECT().Metoda(...).Return(...), kolejność wywołań, liczba wywołań. Używaj zawsze, gdy w teście Go trzeba podstawić zależność (baza, klient HTTP, kolejka) i sprawdzić, jak była wywołana, przy „mock w go”, „atrapa interfejsu”, „gomock”. Testy tabelaryczne bez atrap robi go test, uruchamianie przyrostowe danaco-quality-check."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1292
  program: mockgen
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.6.0"
---

# mockgen: atrapy interfejsów Go dla testów

mockgen czyta interfejs Go (z pliku `-source=plik.go` albo z pakietu: `mockgen . NazwaInterfejsu`) i zapisuje plik z typem `MockNazwa`, konstruktorem `NewMockNazwa(ctrl)` i rejestratorem oczekiwań `EXPECT()`. Test tworzy kontroler `gomock.NewController(t)`, deklaruje oczekiwania i wywołuje kod; niespełnione oczekiwanie kończy test błędem. Moduł potrzebuje zależności `go.uber.org/mock`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| atrapy interfejsów z kontrolą wywołań | **mockgen** |
| testy z prawdziwą bazą w kontenerze | `docker`, `testcontainers` |
| uruchamianie testów i pokrycie | `go test`, `gotestsum` |
| testy mutacyjne Go | `gremlins` |
| kod z OpenAPI do testów integracyjnych | `ogen` |

## Przepisy

### Atrapa z pliku interfejsu

Tryb `-source` generuje typ `MockMagazyn` z metodami i rejestratorem `EXPECT()`.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > magazyn.go <<'E'
package fakturowanie

import "context"

type Magazyn interface {
	Zapisz(ctx context.Context, numer string, kwota float64) error
	Pobierz(ctx context.Context, numer string) (float64, error)
}
E
mockgen -source=magazyn.go -destination=mock_magazyn_test.go -package=fakturowanie 2>/dev/null
grep -E 'func NewMockMagazyn|func \(m \*MockMagazyn\) Zapisz' mock_magazyn_test.go
# oczekiwane: func NewMockMagazyn
# oczekiwane: func (m *MockMagazyn) Zapisz
```

### Test z oczekiwaniem

Oczekiwanie ma argumenty (`gomock.Any()` dla dowolnych) i wartość zwracaną.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > magazyn.go <<'E'
package fakturowanie

import "context"

type Magazyn interface {
	Zapisz(ctx context.Context, numer string, kwota float64) error
	Pobierz(ctx context.Context, numer string) (float64, error)
}
E
mockgen -source=magazyn.go -destination=mock_magazyn_test.go -package=fakturowanie 2>/dev/null
cat > f_test.go <<'E'
package fakturowanie

import (
	"context"
	"testing"

	"go.uber.org/mock/gomock"
)

func TestZapisz(t *testing.T) {
	m := NewMockMagazyn(gomock.NewController(t))
	m.EXPECT().Zapisz(gomock.Any(), "FV/1", 10.0).Return(nil)
	if err := m.Zapisz(context.Background(), "FV/1", 10.0); err != nil {
		t.Fatal(err)
	}
}
E
go get go.uber.org/mock@v0.6.0 > /dev/null 2>&1
go mod tidy > /dev/null 2>&1
go test ./... 2>&1 | tail -n 1
# limit: 300
# oczekiwane: ok
```

### Niespełnione oczekiwanie kończy test błędem

Gdy kod nie wywoła zadeklarowanej metody, kontroler zgłasza brakujące wywołanie przy zamknięciu testu.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > magazyn.go <<'E'
package fakturowanie

import "context"

type Magazyn interface {
	Zapisz(ctx context.Context, numer string, kwota float64) error
	Pobierz(ctx context.Context, numer string) (float64, error)
}
E
mockgen -source=magazyn.go -destination=mock_magazyn_test.go -package=fakturowanie 2>/dev/null
cat > f_test.go <<'E'
package fakturowanie

import (
	"testing"

	"go.uber.org/mock/gomock"
)

func TestBrakWywolania(t *testing.T) {
	m := NewMockMagazyn(gomock.NewController(t))
	m.EXPECT().Zapisz(gomock.Any(), "FV/1", 10.0).Return(nil)
}
E
go get go.uber.org/mock@v0.6.0 > /dev/null 2>&1
go mod tidy > /dev/null 2>&1
go test ./... > wynik.txt 2>&1 || echo "kod=$?"
grep -c 'missing call' wynik.txt
# limit: 300
# oczekiwane: kod=1
# oczekiwane: 1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| import `github.com/golang/mock` w starych przykładach | projekt przeniesiono do `go.uber.org/mock` | używaj `go.uber.org/mock/gomock` i mockgen 0.6 |
| `missing go.sum entry` w teście | zależność gomock nie jest w go.mod | `go get go.uber.org/mock@v0.6.0`, potem `go mod tidy` |
| atrapa nie zawiera nowej metody interfejsu | plik atrapy jest generowany | regeneruj po każdej zmianie interfejsu (dyrektywa `//go:generate mockgen ...`) |
| pakiet atrapy inny niż pakiet testu | nazwa pakietu z `-package` | ustaw `-package` zgodnie z plikiem testu |
| atrapa dla interfejsu z innego pakietu | tryb source obsługuje tylko lokalny plik | tryb package: `mockgen import/path Interfejs` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mockgen` · danaco-id-1292 · plik `SKILL.md`

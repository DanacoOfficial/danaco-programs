// skill: oapi-codegen · danaco-id-0805 · program: oapi-codegen · plik: assets/serwer_test.go
// Test klient–serwer na kodzie wygenerowanym z assets/api.yaml.
package faktury

import (
	"context"
	"net/http"
	"net/http/httptest"
	"testing"
)

type impl struct{}

func (impl) PobierzFakture(ctx context.Context, r PobierzFaktureRequestObject) (PobierzFaktureResponseObject, error) {
	if r.Id != 7 {
		return PobierzFakture404Response{}, nil
	}
	return PobierzFakture200JSONResponse{Numer: "FV/7/2026", Kwota: 123}, nil
}

func TestKlientSerwer(t *testing.T) {
	srv := httptest.NewServer(Handler(NewStrictHandler(impl{}, nil)))
	defer srv.Close()
	k, err := NewClientWithResponses(srv.URL)
	if err != nil {
		t.Fatal(err)
	}
	r, err := k.PobierzFaktureWithResponse(context.Background(), 7)
	if err != nil || r.JSON200 == nil || r.JSON200.Numer != "FV/7/2026" {
		t.Fatalf("200: %v %+v", err, r)
	}
	r, _ = k.PobierzFaktureWithResponse(context.Background(), 8)
	if r.StatusCode() != http.StatusNotFound {
		t.Fatalf("kod %d", r.StatusCode())
	}
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.

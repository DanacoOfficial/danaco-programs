---
name: narzedzia-go-dodatkowe
description: "Trzy narzędzia ekosystemu Go: oapi-codegen 2.8 (kod Go z OpenAPI 3 — modele, klient, serwer net/http w trybie strict, konfiguracja YAML, test klient↔serwer), go-callvis 0.7 (graf wywołań SVG/PNG przez Graphviz, -focus, -nostd, grupowanie) i fyne 1.7 (aplikacje desktop Go: budowa cgo, testy widżetów bez ekranu, fyne package). Sięgaj przy „wygeneruj klienta/serwer Go z OpenAPI”, „narysuj graf wywołań pakietu Go”, „aplikacja okienkowa w Go”, „spakuj aplikację Fyne”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# oapi-codegen, go-callvis, fyne

## 1. Kiedy które

| Zadanie | Narzędzie | Alternatywa |
|---|---|---|
| Typy i klient/serwer Go z kontraktu OpenAPI 3 | `oapi-codegen` | `openapi-generator` (wiele języków, cięższy), `kiota` (skill `generatory-kodu`) |
| Zrozumieć przepływ wywołań nieznanego kodu Go, ilustracja do dokumentacji | `go-callvis` | `gopls call_hierarchy` (tekst, jedna funkcja), `depcruise` (JS) |
| Prosta aplikacja okienkowa w czystym Go (Linux/Windows/macOS/Android) | `fyne` | Wails (UI w HTML), skill `aplikacje-desktop-wails-dioxus-avalonia` |

Wersje (02.10.2026): `oapi-codegen v2.8.0`, `go-callvis v0.7.1`, `fyne cli v1.7.2` (biblioteka
`fyne.io/fyne/v2 v2.7.0` w pamięci modułów), `go1.26.0`. Moduły Go trafiają do wspólnej
`/danaco-nexus/danaco-cache/go-mod` (zapisywalnej dla grupy `programy-zapis` — prywatny `GOMODCACHE` nie jest
potrzebny). W sesji bez zmiennych: `. /etc/profile.d/51-danaco-cache.sh`.

## 2. oapi-codegen — kontrakt jako źródło prawdy

### 2.1 Przepis: modele + klient + serwer strict (sprawdzone 02.10.2026)

`api.yaml` (fragment): `GET /faktury/{id}` (`operationId: pobierzFakture`) → `200` z
`Faktura {numer*, kwota*, uwagi}` albo `404`.

```yaml
# cfg.yaml
package: faktury
output: faktury/gen.go
generate:
  models: true
  client: true
  std-http-server: true     # net/http z Go 1.22+ (bez zewnętrznego routera)
  strict-server: true       # typowane żądania/odpowiedzi zamiast http.ResponseWriter
```

```bash
oapi-codegen -config cfg.yaml api.yaml     # 0,03 s → faktury/gen.go, 551 linii
go mod tidy                               # dociąga github.com/oapi-codegen/runtime i zależności
go vet ./...
```

Jak wygenerowany kod odwzorowuje kontrakt:

```go
type Faktura struct {
	Kwota float64 `json:"kwota"`             // required → wartość
	Numer string  `json:"numer"`
	Uwagi *string `json:"uwagi,omitempty"`   // opcjonalne → wskaźnik + omitempty
}
```

Implementacja serwera to jedna metoda interfejsu `StrictServerInterface`; odpowiedzi to typy
(`PobierzFakture200JSONResponse`, `PobierzFakture404Response`), więc kompilator pilnuje zgodności z
kontraktem:

```go
func (impl) PobierzFakture(ctx context.Context, r PobierzFaktureRequestObject) (PobierzFaktureResponseObject, error) {
	if r.Id != 7 { return PobierzFakture404Response{}, nil }
	return PobierzFakture200JSONResponse{Numer: "FV/7/2026", Kwota: 123}, nil
}
// test: httptest.NewServer(Handler(NewStrictHandler(impl{}, nil))) + NewClientWithResponses(srv.URL)
```

Test klient↔serwer na wygenerowanym kodzie (200 z danymi, 404 dla innego id): `go test` → `ok`.

### 2.2 Zasady pracy

- **Najpierw kontrakt, potem kod.** Zmiana API = zmiana `api.yaml` → ponowne generowanie → kompilator
  wskazuje miejsca do poprawy. Nie edytuj `gen.go` ręcznie.
- Generowanie w repozytorium: `//go:generate oapi-codegen -config cfg.yaml api.yaml` i w CI
  `go generate ./... && git diff --exit-code` (wygenerowany kod zgodny z kontraktem).
- Jakość kontraktu przed generowaniem: `spectral lint api.yaml` (skill `spectral`) — `operationId`
  w każdej operacji (inaczej nazwy metod są z adresów), `required` świadomie, opisy błędów.
- Tylko modele (`generate: models: true`) nie dodają zależności zewnętrznych; klient i serwer
  potrzebują `github.com/oapi-codegen/runtime`.
- Wybór serwera: `std-http-server` (bez zależności), `chi-server`, `echo-server`, `gin-server` —
  dopasuj do frameworka projektu; `strict-server` warto zawsze.

## 3. go-callvis — graf wywołań

```bash
go-callvis -file graf -format svg -skipbrowser .                         # pakiet main, 0,42 s, 5 węzłów
go-callvis -file graf2 -format svg -skipbrowser -nostd -group pkg .      # bez biblioteki standardowej, 3 węzły
go-callvis -file graf3 -format svg -skipbrowser -nostd -focus przyklad.pl/cv/liczenie .
```

Sprawdzone na module `main → raport → liczenie.Brutto → liczenie.Netto`: domyślnie (fokus na
`main`) widać krawędzie wychodzące z pakietu `main` (`main→raport`, `raport→Brutto`), ale **nie**
`Brutto→Netto` wewnątrz innego pakietu. `-focus przyklad.pl/cv/liczenie` pokazuje wywołania w tym
pakiecie (`Brutto→Netto`) i kto go woła. Jeden graf = jeden pakiet w fokusie.

Jak robić czytelne grafy:

- `-nostd` zawsze do dokumentacji (biblioteka standardowa zaśmieca); `-group pkg,type` grupuje;
  `-include`/`-ignore` ograniczają prefiksy pakietów; `-algo static` (domyślnie) albo `cha`/`rta`
  dla interfejsów.
- Liczba węzłów jako kontrola: `grep -c '<g id="node' graf.svg` — 0–2 oznacza zły fokus lub wzorzec.
- Duże moduły: graf jednego pakietu; całość jest nieczytelna.
- Wymaga `dot` (Graphviz, jest w PATH); `-skipbrowser` konieczne na serwerze (inaczej uruchamia serwer HTTP).

## 4. fyne — aplikacje desktop w Go

### 4.1 Budowa i koszty (sprawdzone 02.10.2026)

```bash
go mod init przyklad.pl/okno
go get fyne.io/fyne/v2@v2.7.0 && go mod tidy
nice -n 19 ionice -c3 timeout 900 go build -o okno .   # pierwsza budowa 89 s (cgo: GLFW, OpenGL), 31,5 MB
go build -o okno .                                      # kolejna 0,9 s (GOCACHE)
timeout 8 xvfb-run -a ./okno                            # okno działa do zamknięcia (kod 124 od timeout)
```

Pierwsza budowa to ciężki proces (kompilacja C) — `nice`, `ionice`, jeden naraz.

### 4.2 Testy interfejsu bez ekranu

```go
func TestPrzycisk(t *testing.T) {
	test.NewApp()                                     // fyne.io/fyne/v2/test — sterownik bez okna
	l := widget.NewLabel("0")
	b := widget.NewButton("+1", func() { l.SetText("1") })
	test.Tap(b)
	if l.Text != "1" { t.Fatalf("etykieta: %q", l.Text) }
}
```

`go test` → `ok` w 1,1 s, bez Xvfb. Logikę i reakcje widżetów testuj tak (`test.Type`, `test.Tap`),
wygląd — zrzutami pod Xvfb tylko wtedy, gdy naprawdę potrzebne.

### 4.3 Pakowanie

```bash
fyne package -os linux -icon Icon.png -name Okno --app-id pl.danaco.okno    # 99 s, Okno.tar.xz 14,6 MB
tar -tJf Okno.tar.xz     # okno/Makefile, usr/local/share/applications/pl.danaco.okno.desktop, pixmaps, bin
```

`fyne package` buduje binarkę od nowa i usuwa tę z katalogu projektu (po pakowaniu `./okno` znika —
sprawdzone). Ikona PNG kwadratowa (≥ 256 px). Windows/macOS/Android wymagają odpowiednich
kompilatorów krzyżowych C (fyne-cross z kontenerami) — na serwerze tylko Linux; glibc wyniku jak
hosta (skill `appimage-budowanie`).

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| metody klienta o dziwnych nazwach (`GetFakturyId`) | brak `operationId` w kontrakcie | `operationId` w każdej operacji |
| pola `*string` wszędzie | brak `required` w schemacie | oznacz wymagane pola |
| `undefined: runtime.…` po generowaniu klienta | brak modułu `oapi-codegen/runtime` | `go mod tidy` |
| `gen.go` niezgodny z `api.yaml` w PR | ktoś nie wygenerował ponownie | `go generate` + `git diff --exit-code` w CI |
| graf go-callvis prawie pusty | fokus na innym pakiecie, `-nostd` na kodzie tylko ze stdlib | `-focus`, sprawdź liczbę węzłów |
| go-callvis „wisi” | otwiera serwer HTTP podglądu | `-skipbrowser -file …` |
| pierwsza budowa Fyne trwa minuty | kompilacja C przez cgo | to normalne; `nice`, pamięć `GOCACHE` |
| `./okno: not found` po `fyne package` | pakowanie usuwa binarkę roboczą | `go build` ponownie albo rozpakuj archiwum |
| `fyne version`: „library version: (not found)” | uruchomione poza modułem z fyne | uruchom w katalogu projektu |

## 6. Łączenie z innymi programami

- `spectral`, `openapi-generator`, `generatory-kodu` (kiota, sqlc) — kontrakt i inne generatory.
- `gopls`, `go`, `golangci-lint` — praca z wygenerowanym kodem (`golangci-lint` z wykluczeniem `gen.go`).
- `d2`/Graphviz — własne diagramy architektury obok grafu wywołań.
- `aplikacje-desktop-wails-dioxus-avalonia` — inne frameworki desktop.


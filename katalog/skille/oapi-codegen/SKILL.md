---
name: oapi-codegen
description: "Generuje kod Go z kontraktu OpenAPI 3.0 (oapi-codegen 2.8.0): modele, klient HTTP z odpowiedziami typowanymi, szkielet serwera net/http, chi, echo, gin, fiber, gorilla albo iris, tryb strict z typowanymi żądaniami i odpowiedziami, osadzona specyfikacja; konfiguracja w pliku YAML (-config). Używaj zawsze, gdy trzeba wygenerować klienta albo serwer Go z openapi.yaml, zsynchronizować typy Go z kontraktem API, sprawdzić w CI, że wygenerowany kod jest aktualny, albo gdy generator daje pusty plik lub dziwne nazwy metod. Klienci w innych językach to openapi-generator i kiota, walidacja kontraktu spectral."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0805
  program: oapi-codegen
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.8.0"
---

# oapi-codegen — kod Go z OpenAPI

Kontrakt jest źródłem prawdy: zmiana API to zmiana `api.yaml`, ponowne generowanie i poprawki tam, gdzie
kompilator wskaże niezgodność. Wygenerowanego pliku nie edytuje się ręcznie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `oapi-codegen` → `/danaco-nexus/danaco-programs/bin/oapi-codegen`; `--version` → `v2.8.0` |
| runtime | klient i serwer wymagają `github.com/oapi-codegen/runtime` (v1.7.0 jest we wspólnej pamięci modułów); same modele — nie |
| wejście | plik specyfikacji (stdin `-` nie działa) w wersji OpenAPI 3.0 |
| czas | kontrakt z jedną operacją: 551 wierszy kodu w ułamku sekundy |

## Kiedy oapi-codegen, a kiedy inny program

| Zadanie | Program |
|---|---|
| typy, klient, serwer Go z OpenAPI 3.0 | **oapi-codegen** |
| klienci w innych językach, OpenAPI 3.1 | `openapi-generator`, `kiota` |
| jakość kontraktu przed generowaniem | `spectral lint api.yaml` |
| różnice między wersjami kontraktu, łamanie zgodności | `oasdiff` |
| atrapy interfejsów do testów | `mockery` |

## Konfiguracja

```yaml
package: faktury
output: faktury/gen.go          # bez output wynik idzie na stdout
generate:
  models: true
  client: true
  std-http-server: true         # net/http z Go 1.22+; inne: chi-server, echo-server, gin-server, fiber-server, gorilla-server, iris-server
  strict-server: true           # typowane żądania i odpowiedzi zamiast http.ResponseWriter
  embedded-spec: false
output-options:
  skip-prune: false             # true: generuj też schematy, do których nie odwołuje się żadna ścieżka
```

Odwzorowanie kontraktu: pole z `required` → wartość, opcjonalne → wskaźnik z `omitempty`;
`type: number` bez `format` → `float32` (dla `float64` dodaj `format: double`); `operationId: pobierzFakture`
→ metoda `PobierzFakture` w kliencie i interfejsie serwera.

## Przepisy

Skrypt `scripts/projekt-probny.sh` zakłada moduł z kontraktem (`assets/api.yaml`), konfiguracją
(`assets/cfg.yaml`), testem klient–serwer (`assets/serwer_test.go`) i gotowymi `go.mod`/`go.sum` (bez sieci).

### Generowanie modeli, klienta i serwera strict

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
oapi-codegen -config cfg.yaml api.yaml
grep -A4 '^type Faktura struct' faktury/gen.go | sed 's/^\t//'
grep -oE 'PobierzFaktureWithResponse|PobierzFakture404Response|StrictServerInterface' faktury/gen.go | sort -u
# oczekiwane: Kwota float32 `json:"kwota"`
# oczekiwane: Uwagi *string `json:"uwagi,omitempty"`
# oczekiwane: PobierzFakture404Response
# oczekiwane: StrictServerInterface
```

Implementacja serwera to jedna metoda interfejsu `StrictServerInterface`, a każda odpowiedź ma własny typ
(`PobierzFakture200JSONResponse`, `PobierzFakture404Response`) — kompilator pilnuje zgodności z kontraktem.

### Test klient–serwer na wygenerowanym kodzie

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh"
oapi-codegen -config cfg.yaml api.yaml
GOPROXY=off go vet ./... && GOPROXY=off go test -count=1 ./... | cut -c1-2
# oczekiwane: ok
```

Test stawia `httptest.NewServer(Handler(NewStrictHandler(impl{}, nil)))` i woła go klientem
`NewClientWithResponses`: 200 z danymi dla id 7, 404 dla innego.

### Pusty wynik przy samych components

```bash przepis
printf 'openapi: 3.0.3\ninfo: {title: T, version: "1"}\npaths: {}\ncomponents:\n  schemas:\n    Pet:\n      type: object\n      properties:\n        name: {type: string}\n' > tylko.yaml
oapi-codegen -generate types -package api tylko.yaml | grep -c 'type Pet' || true
printf 'package: api\ngenerate:\n  models: true\noutput-options:\n  skip-prune: true\n' > c.yaml
oapi-codegen -config c.yaml tylko.yaml | grep -A1 'type Pet struct' | tail -1 | sed 's/^\t//'
# oczekiwane: 0
# oczekiwane: Name *string `json:"name,omitempty"`
```

Domyślnie generator przycina schematy nieużywane przez żadną ścieżkę — biblioteka samych typów wymaga
`skip-prune: true`.

### Kontrola aktualności w CI

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh"
oapi-codegen -config cfg.yaml api.yaml && cp faktury/gen.go przed.go
sed -i 's/^        uwagi:$/        waluta:\n          type: string\n        uwagi:/' api.yaml
oapi-codegen -config cfg.yaml api.yaml
cmp -s przed.go faktury/gen.go && echo bez-zmian || echo "kod nieaktualny względem kontraktu"
# oczekiwane: kod nieaktualny względem kontraktu
```

W repozytorium: `//go:generate oapi-codegen -config cfg.yaml api.yaml` i w CI
`go generate ./... && git diff --exit-code` — PR z kontraktem bez ponownego generowania nie przejdzie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty plik wynikowy | przycinanie schematów bez ścieżek | `output-options: skip-prune: true` |
| metody `GetFakturyId` zamiast czytelnych nazw | brak `operationId` | `operationId` w każdej operacji |
| wskaźniki wszędzie | brak `required` w schemacie | oznacz pola wymagane |
| `float32` zamiast `float64` | `type: number` bez `format` | `format: double` |
| `no required module provides package github.com/oapi-codegen/runtime` | klient lub serwer bez zależności | `go mod tidy` |
| błędy albo pominięte pola przy OpenAPI 3.1 | generator obsługuje 3.0 | specyfikacja 3.0 albo `openapi-generator` |
| `open -: no such file` | stdin nie jest obsługiwany | podaj plik |

## Pliki paczki

- `scripts/projekt-probny.sh` — zakłada moduł z kontraktem, konfiguracją, testem i `go.mod`/`go.sum`.
- `assets/api.yaml` — kontrakt próbny OpenAPI 3.0 z jedną operacją.
- `assets/cfg.yaml` — konfiguracja: modele, klient, serwer net/http strict.
- `assets/serwer_test.go` — test klient–serwer na wygenerowanym kodzie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oapi-codegen` · danaco-id-0805 · plik `SKILL.md`

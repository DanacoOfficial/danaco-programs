---
name: ogen
description: "Generuje z OpenAPI 3 typowanego klienta i serwer w Go bez refleksji: modele z własnym kodowaniem JSON, walidację, router, interfejs Handler i metryki OpenTelemetry (ogen 1.24). Używaj zawsze, gdy w Go trzeba zbudować klienta lub serwer HTTP z kontraktu OpenAPI, przy „klient go z openapi”, „serwer go ze swaggera”, „ogen generate”, także gdy liczy się szybkość kodowania JSON i brak refleksji. Starszy odpowiednik z szablonami to oapi-codegen, typy TypeScript robi openapi-typescript."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1289
  program: ogen
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.24.0"
---

# ogen: klient i serwer Go z OpenAPI 3

ogen zapisuje pakiet Go z plikami `oas_*_gen.go`: schematy z kodowaniem JSON bez refleksji, klienta, serwer z routerem i interfejsem `Handler`, walidatory oraz atrapę `UnimplementedHandler`. Serwer implementujesz, pisząc metody interfejsu; kontrakt zmienia się tylko przez specyfikację. Wymaga modułu Go; zależności (go-faster, OpenTelemetry) pobiera `go mod tidy`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| klient i serwer Go z OpenAPI, szybkie JSON | **ogen** |
| klient, serwer i modele Go z szablonami i wieloma routerami | `oapi-codegen` |
| typy TypeScript z OpenAPI | `openapi-typescript` |
| klient TypeScript z OpenAPI | `orval` |
| dowolny język z OpenAPI | `openapi-generator` |

## Przepisy

### Generowanie pakietu z OpenAPI

`-target` wskazuje katalog, `-package` nazwę pakietu, `-clean` usuwa stare pliki generowane.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > spec.yaml <<'E'
openapi: 3.0.3
info: {title: Faktury, version: '1.0.0'}
paths:
  /faktury/{id}:
    get:
      operationId: pobierzFakture
      parameters:
        - {name: id, in: path, required: true, schema: {type: string}}
      responses:
        '200':
          description: Faktura
          content:
            application/json:
              schema: {$ref: '#/components/schemas/Faktura'}
components:
  schemas:
    Status: {type: string, enum: [szkic, wystawiona, oplacona]}
    Faktura:
      type: object
      required: [id, kwota]
      properties:
        id: {type: string}
        kwota: {type: number}
        status: {$ref: '#/components/schemas/Status'}
E
ogen -target api -package api -clean spec.yaml > /dev/null 2>&1
ls api | grep -E 'oas_(client|server|schemas)_gen.go'
grep -E 'type Faktura struct' api/oas_schemas_gen.go
# oczekiwane: oas_client_gen.go
# oczekiwane: oas_server_gen.go
# oczekiwane: type Faktura struct
```

### Kompilacja wygenerowanego kodu

Po `go mod tidy` pakiet musi się zbudować; budowa trwa kilka sekund.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > spec.yaml <<'E'
openapi: 3.0.3
info: {title: Faktury, version: '1.0.0'}
paths:
  /faktury/{id}:
    get:
      operationId: pobierzFakture
      parameters:
        - {name: id, in: path, required: true, schema: {type: string}}
      responses:
        '200':
          description: Faktura
          content:
            application/json:
              schema: {$ref: '#/components/schemas/Faktura'}
components:
  schemas:
    Status: {type: string, enum: [szkic, wystawiona, oplacona]}
    Faktura:
      type: object
      required: [id, kwota]
      properties:
        id: {type: string}
        kwota: {type: number}
        status: {$ref: '#/components/schemas/Status'}
E
ogen -target api -package api -clean spec.yaml > /dev/null 2>&1
go mod tidy > /dev/null 2>&1
go build ./... && echo zbudowano
# limit: 300
# oczekiwane: zbudowano
```

### Interfejs serwera do zaimplementowania

Każda operacja z `operationId` to metoda interfejsu `Handler`.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
cat > spec.yaml <<'E'
openapi: 3.0.3
info: {title: Faktury, version: '1.0.0'}
paths:
  /faktury/{id}:
    get:
      operationId: pobierzFakture
      parameters:
        - {name: id, in: path, required: true, schema: {type: string}}
      responses:
        '200':
          description: Faktura
          content:
            application/json:
              schema: {$ref: '#/components/schemas/Faktura'}
components:
  schemas:
    Status: {type: string, enum: [szkic, wystawiona, oplacona]}
    Faktura:
      type: object
      required: [id, kwota]
      properties:
        id: {type: string}
        kwota: {type: number}
        status: {$ref: '#/components/schemas/Status'}
E
ogen -target api -package api -clean spec.yaml > /dev/null 2>&1
grep -E 'PobierzFakture\(ctx context.Context' api/oas_server_gen.go | head -n 1
grep -E 'type UnimplementedHandler' api/oas_unimplemented_gen.go
# oczekiwane: PobierzFakture(ctx context.Context
# oczekiwane: type UnimplementedHandler
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| operacje bez `operationId` dostają nazwy z ścieżki | nazwy metod wynikają z identyfikatorów | nadaj `operationId` każdej operacji |
| `unsupported schema` dla niestandardowych konstrukcji | ogen odrzuca część rzadkich zapisów OpenAPI | uprość schemat albo ustaw `generator.ignore_not_implemented` w pliku konfiguracji `-config` |
| brak ostrzeżenia o błędach domyślnych | komunikat INFO o braku odpowiedzi `default` | dopisz odpowiedź `default` ze schematem błędu, jeśli chcesz wygodne błędy |
| błąd importu po generowaniu | moduł nie ma jeszcze zależności | `go mod tidy` w katalogu modułu |
| stare pliki po zmianie nazwy operacji | bez `-clean` stare pliki zostają | zawsze `-clean` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ogen` · danaco-id-1289 · plik `SKILL.md`

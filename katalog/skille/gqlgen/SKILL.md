---
name: gqlgen
description: "Generuje serwer GraphQL w Go ze schematu SDL (.graphqls): modele, wykonawcę zapytań i szkielety resolverów z sygnaturami sprawdzanymi przez kompilator (gqlgen 0.17.95), z konfiguracją gqlgen.yml i układem plików według schematu. Używaj zawsze, gdy w Go trzeba zbudować lub rozszerzyć API GraphQL, dodać pole albo typ do schematu i odświeżyć kod, przy „graphql w go”, „resolver nie pasuje do schematu”, „gqlgen generate”. Klienta GraphQL i typy TypeScript robi quicktype, API REST z OpenAPI ogen."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1288
  program: gqlgen
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.17.95"
---

# gqlgen: serwer GraphQL w Go ze schematu

gqlgen jest podejściem schema-first: zmieniasz schemat `.graphqls`, uruchamiasz `gqlgen generate` i dostajesz modele, kod wykonawczy (`generated.go`) oraz szkielety resolverów, w które wpisujesz logikę. Ręcznie piszesz tylko resolvery; wygenerowane pliki (`generated.go`, `models_gen.go`) są nadpisywane. Program wymaga modułu Go z zależnością gqlgen.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| serwer GraphQL w Go ze schematu | **gqlgen** |
| API REST w Go z OpenAPI | `ogen`, `oapi-codegen` |
| typy z zapytań GraphQL w TypeScript lub innych językach | `quicktype` |
| zapytania SQL w Go | `sqlc` |
| atrapy interfejsów w testach | `mockgen` |

## Przepisy

### Generowanie z minimalnego schematu

Moduł z zależnością gqlgen, schemat i konfiguracja; wynik to wykonawca, model i szkielet resolvera.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
mkdir -p graph
printf 'type Faktura {\n  id: ID!\n  numer: String!\n  kwota: Float!\n}\n\ntype Query {\n  faktury: [Faktura!]!\n}\n' > graph/schema.graphqls
printf 'schema:\n  - graph/*.graphqls\nexec:\n  filename: graph/generated.go\n  package: graph\nmodel:\n  filename: graph/model/models_gen.go\n  package: model\nresolver:\n  layout: follow-schema\n  dir: graph\n  package: graph\n' > gqlgen.yml
go get github.com/99designs/gqlgen@v0.17.95 > /dev/null 2>&1
gqlgen generate > /dev/null 2>&1
ls graph/generated.go graph/model/models_gen.go graph/schema.resolvers.go
grep -E 'type Faktura struct' graph/model/models_gen.go
# limit: 300
# oczekiwane: graph/generated.go
# oczekiwane: type Faktura struct
```

### Kompilacja wygenerowanego kodu

Po `go mod tidy` pakiet musi się zbudować; szkielet resolvera zwraca `panic(fmt.Errorf("not implemented"))`.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
mkdir -p graph
printf 'type Faktura {\n  id: ID!\n  numer: String!\n  kwota: Float!\n}\n\ntype Query {\n  faktury: [Faktura!]!\n}\n' > graph/schema.graphqls
printf 'schema:\n  - graph/*.graphqls\nexec:\n  filename: graph/generated.go\n  package: graph\nmodel:\n  filename: graph/model/models_gen.go\n  package: model\nresolver:\n  layout: follow-schema\n  dir: graph\n  package: graph\n' > gqlgen.yml
go get github.com/99designs/gqlgen@v0.17.95 > /dev/null 2>&1
gqlgen generate > /dev/null 2>&1
go mod tidy > /dev/null 2>&1
go build ./... && echo zbudowano
grep -c 'not implemented' graph/schema.resolvers.go
# limit: 300
# oczekiwane: zbudowano
# oczekiwane: 1
```

### Zmiana schematu i regeneracja

Nowe pole w schemacie pojawia się w modelu, a stary kod resolverów zostaje.

```bash przepis
printf 'module probny\n\ngo 1.26\n' > go.mod
mkdir -p graph
printf 'type Faktura {\n  id: ID!\n  numer: String!\n  kwota: Float!\n}\n\ntype Query {\n  faktury: [Faktura!]!\n}\n' > graph/schema.graphqls
printf 'schema:\n  - graph/*.graphqls\nexec:\n  filename: graph/generated.go\n  package: graph\nmodel:\n  filename: graph/model/models_gen.go\n  package: model\nresolver:\n  layout: follow-schema\n  dir: graph\n  package: graph\n' > gqlgen.yml
go get github.com/99designs/gqlgen@v0.17.95 > /dev/null 2>&1
gqlgen generate > /dev/null 2>&1
printf 'type Faktura {\n  id: ID!\n  numer: String!\n  kwota: Float!\n  nip: String\n}\n\ntype Query {\n  faktury: [Faktura!]!\n}\n' > graph/schema.graphqls
gqlgen generate > /dev/null 2>&1
grep -oE 'Nip +\*string' graph/model/models_gen.go | tr -s ' '
# limit: 300
# oczekiwane: Nip *string
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `gqlgen: command not found` albo brak pakietu przy generowaniu | moduł nie ma zależności gqlgen w go.mod | `go get github.com/99designs/gqlgen@v0.17.95`, potem `gqlgen generate` |
| zmiany w `generated.go` znikają | plik jest nadpisywany | logika tylko w resolverach i własnych plikach |
| pobieranie toolchaina z sieci | go.mod wymaga nowszego Go | `GOTOOLCHAIN=local` (nakładka ustawia domyślnie) |
| resolver ma starą sygnaturę po zmianie schematu | gqlgen nie nadpisuje istniejących resolverów | popraw sygnaturę ręcznie według błędu kompilatora |
| typ pola w modelu inny niż oczekiwany | mapowanie skalarów w `models:` w gqlgen.yml | wskaż własny typ Go w sekcji `models` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gqlgen` · danaco-id-1288 · plik `SKILL.md`

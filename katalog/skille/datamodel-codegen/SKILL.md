---
name: datamodel-codegen
description: "Generuje modele Pythona ze specyfikacji OpenAPI, JSON Schema, JSON, YAML, CSV i GraphQL: klasy pydantic v2, dataclasses, TypedDict i msgspec, z wyliczeniami, polami opcjonalnymi i odwołaniami (datamodel-code-generator 0.83). Używaj zawsze, gdy w projekcie Python trzeba modeli danych zgodnych z kontraktem API lub schematem, przy „pydantic z openapi”, „modele z json schema”, „dataclasses ze schematu”, w FastAPI i klientach HTTP. Typy dla TypeScript generują openapi-typescript i json2ts."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1287
  program: datamodel-codegen
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.83.0"
---

# datamodel-codegen: modele Pythona z OpenAPI i JSON Schema

datamodel-codegen czyta schemat (`--input`, `--input-file-type openapi|jsonschema|json|yaml|csv|graphql`) i zapisuje moduł Pythona z klasami wybranego rodzaju (`--output-model-type`). Dostępne rodzaje: `pydantic_v2.BaseModel`, `pydantic.BaseModel`, `dataclasses.dataclass`, `typing.TypedDict`, `msgspec.Struct`. Program działa w odizolowanym środowisku Pythona 3.13 razem z black i isort. Wynik jest zwykłym modułem, który importujesz w kodzie; generator nie zmienia schematu i nie waliduje danych, więc kształt kontraktu ustalasz w pliku wejściowym, a modele odświeżasz po każdej jego zmianie.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| modele Pythona z OpenAPI lub JSON Schema | **datamodel-codegen** |
| typy TypeScript z OpenAPI | `openapi-typescript` |
| typy TypeScript z JSON Schema | `json2ts` |
| typy w wielu językach z próbek JSON | `quicktype` |
| klient lub serwer Go z OpenAPI | `ogen`, `oapi-codegen` |

## Przepisy

### Modele pydantic v2 z OpenAPI

Każdy schemat komponentu staje się klasą; wyliczenie `Status` klasą `Enum`.

```bash przepis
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
datamodel-codegen --input spec.yaml --input-file-type openapi --output-model-type pydantic_v2.BaseModel --output modele.py 2>/dev/null
grep -E '^class (Faktura|Status)' modele.py
# oczekiwane: class Status(Enum)
# oczekiwane: class Faktura(BaseModel)
```

### TypedDict i dataclasses ze schematu JSON

Ten sam schemat w lekkich rodzajach modeli, bez zależności od pydantic.

```bash przepis
cat > faktura.schema.json <<'E'
{"title": "Faktura", "type": "object", "required": ["id", "kwota"],
 "properties": {"id": {"type": "string"}, "kwota": {"type": "number", "minimum": 0},
   "status": {"enum": ["szkic", "wystawiona", "oplacona"]},
   "pozycje": {"type": "array", "items": {"$ref": "#/definitions/Pozycja"}}},
 "definitions": {"Pozycja": {"title": "Pozycja", "type": "object",
   "properties": {"nazwa": {"type": "string"}, "ilosc": {"type": "integer"}},
   "additionalProperties": false}}}
E
datamodel-codegen --input faktura.schema.json --input-file-type jsonschema --output-model-type typing.TypedDict --output td.py 2>/dev/null
datamodel-codegen --input faktura.schema.json --input-file-type jsonschema --output-model-type dataclasses.dataclass --output dc.py 2>/dev/null
grep -E '^class Faktura' td.py dc.py
# oczekiwane: td.py:class Faktura(TypedDict)
# oczekiwane: dc.py:class Faktura
```

### Modele z przykładowego JSON

`--input-file-type json` wnioskuje schemat z jednej próbki — tylko do szkicu, bo jedna próbka nie pokazuje pól opcjonalnych.

```bash przepis
printf '{"id": "FV/1", "kwota": 12.5, "tagi": ["a"]}\n' > probka.json
datamodel-codegen --input probka.json --input-file-type json --output-model-type pydantic_v2.BaseModel --class-name Faktura --output probka.py 2>/dev/null
grep -E 'kwota: float|tagi: list' probka.py
# oczekiwane: kwota: float
# oczekiwane: tagi: list
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FutureWarning: Default formatters will change` | domyślne formatery zmienią się w przyszłej wersji | ostrzeżenie na stderr nie zmienia wyniku; `--formatters black isort` je usuwa |
| model z jednej próbki JSON nie ma pól opcjonalnych | kształt wnioskowany z jednego dokumentu | używaj schematu albo wielu próbek przez quicktype |
| pydantic v1 w starszym kodzie | domyślny rodzaj to pydantic v2 w tej wersji generatora | `--output-model-type pydantic.BaseModel` dla v1 |
| znacznik czasu w nagłówku zmienia plik w każdym przebiegu | generator dopisuje datę | `--disable-timestamp`, jeśli wynik trafia do repozytorium |
| nazwy pól w camelCase | pola ze schematu zachowują nazwy | `--snake-case-field` zamienia na snake_case z aliasem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `datamodel-codegen` · danaco-id-1287 · plik `SKILL.md`

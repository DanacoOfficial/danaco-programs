---
name: openapi-typescript
description: "Generuje typy TypeScript (plik .d.ts) ze specyfikacji OpenAPI 3.0 i 3.1 w YAML lub JSON: ścieżki, parametry, treści żądań i odpowiedzi, schematy komponentów, w kilka sekund, bez kodu wykonywalnego (openapi-typescript 7.13). Używaj zawsze, gdy klient TypeScript ma dostać typy zgodne z kontraktem API, przy „typy z openapi”, „swagger do typescript”, kontroli rozjazdu kontraktu w CI (--check) albo gdy trzeba typów dla własnego klienta fetch; gotowy klient z funkcjami generuje orval."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1284
  program: openapi-typescript
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "7.13.0"
---

# openapi-typescript: typy TypeScript z OpenAPI

openapi-typescript czyta specyfikację OpenAPI i zapisuje jeden plik `.d.ts` z interfejsami `paths`, `components` i `operations`. Nie tworzy klienta ani walidatora — typy opisują kształt danych, a wywołania pisze się własnym fetch albo biblioteką (`openapi-fetch`). Wynik jest deterministyczny, więc nadaje się do kontroli w CI.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| typy z OpenAPI bez klienta | **openapi-typescript** |
| klient fetch, axios, react-query lub zod z OpenAPI | `orval` |
| klient i serwer w Go z OpenAPI | `ogen`, `oapi-codegen` |
| dowolny język i szkielety serwerów | `openapi-generator` |
| typy z przykładowych odpowiedzi JSON bez specyfikacji | `quicktype` |
| typy z JSON Schema | `json2ts` |

## Przepisy

### Typy ze specyfikacji

Plik wynikowy ma interfejs `paths` z operacjami i `components` ze schematami.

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
openapi-typescript spec.yaml -o api.d.ts > /dev/null
grep -E 'export interface (paths|components)' api.d.ts
grep -E 'kwota: number' api.d.ts
# oczekiwane: export interface paths
# oczekiwane: export interface components
# oczekiwane: kwota: number
```

### Prawdziwe wyliczenia i alias `type`

`--enum` zamienia unie napisów na wyliczenia TypeScript, `-t` generuje aliasy `type` zamiast interfejsów.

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
openapi-typescript spec.yaml --enum -o api.ts > /dev/null
grep -E 'export enum Status' api.ts
openapi-typescript spec.yaml -t -o alias.d.ts > /dev/null
grep -E 'export type paths' alias.d.ts
# oczekiwane: export enum Status
# oczekiwane: export type paths
```

### Kontrola aktualności w CI

`--check` kończy się kodem 1, gdy zapisany plik różni się od świeżo wygenerowanego — kontrola na rozjazd kontraktu.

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
openapi-typescript spec.yaml -o api.d.ts > /dev/null
openapi-typescript spec.yaml -o api.d.ts --check > /dev/null && echo zgodny
sed -i 's/kwota: {type: number}/kwota: {type: string}/' spec.yaml
openapi-typescript spec.yaml -o api.d.ts --check > /dev/null 2>&1 || echo "rozjazd kod=$?"
# oczekiwane: zgodny
# oczekiwane: rozjazd kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wyliczenia jako unie napisów | domyślnie enum staje się `"a" | "b"` | `--enum` (wartości w czasie działania) albo `--enum-values` |
| pola opcjonalne bez `undefined` | typy odpowiadają specyfikacji, nie danym | dopisz `required` w schemacie; `--properties-required-by-default` odwraca założenie |
| brak klienta w wyniku | program generuje tylko typy | klient: `openapi-fetch` z typami albo `orval` |
| błąd odwołania `$ref` do pliku | ścieżki względne liczone od pliku wejściowego | uruchamiaj z katalogu specyfikacji albo podaj ścieżkę bezwzględną |
| zmiana wyniku po aktualizacji programu | nowa wersja zmienia format typów | przypnij wersję i regeneruj z `--check` w CI |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openapi-typescript` · danaco-id-1284 · plik `SKILL.md`

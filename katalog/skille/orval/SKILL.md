---
name: orval
description: "Generuje z OpenAPI gotowego klienta TypeScript: funkcje wywołań (fetch, axios), hooki react-query, vue-query, svelte-query, swr, schematy zod, atrapy msw z danymi faker i serwer MCP (orval 8.41), z podziałem na pliki według tagów. Używaj zawsze, gdy z kontraktu OpenAPI ma powstać kod wywołujący API w aplikacji TypeScript, przy „klient z openapi”, „hooki react-query z swaggera”, „zod z openapi”, „atrapy msw”, także gdy użytkownik nie zna nazwy narzędzia. Same typy bez klienta daje openapi-typescript."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1285
  program: orval
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "8.41.0"
---

# orval: klient TypeScript z OpenAPI

orval czyta specyfikację OpenAPI i zapisuje funkcje wywołań wraz z typami; konfiguracja w `orval.config.mjs` wybiera klienta (`client`), układ plików (`mode`) i generowanie atrap (`mock`). W jednej konfiguracji można mieć kilka projektów (kilka specyfikacji). Program działa w Node, bez dodatkowych zależności w projekcie.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| gotowy klient, hooki, zod, atrapy z OpenAPI | **orval** |
| same typy TypeScript z OpenAPI | `openapi-typescript` |
| klient Go z OpenAPI | `ogen`, `oapi-codegen` |
| dowolny język z OpenAPI | `openapi-generator`, `kiota` |
| typy z JSON Schema | `json2ts` |

## Przepisy

### Klient fetch w jednym pliku

Konfiguracja wskazuje wejście, wyjście i klienta; wynik zawiera typy i funkcję na każdą operację.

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
printf 'export default {\n  faktury: {\n    input: "./spec.yaml",\n    output: { target: "./klient/faktury.ts", client: "fetch", mode: "single" },\n  },\n};\n' > orval.config.mjs
orval --config orval.config.mjs > /dev/null 2>&1
grep -E 'export const pobierzFakture' klient/faktury.ts
grep -E 'export interface Faktura' klient/faktury.ts
# oczekiwane: export const pobierzFakture
# oczekiwane: export interface Faktura
```

### Hooki react-query i podział według tagów

`client: "react-query"` generuje hooki, a `mode: "tags-split"` rozdziela pliki według tagów operacji.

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
printf 'export default {\n  faktury: {\n    input: "./spec.yaml",\n    output: { target: "./klient", client: "react-query", mode: "tags-split" },\n  },\n};\n' > orval.config.mjs
orval --config orval.config.mjs > /dev/null 2>&1
grep -rl 'useQuery' klient | head -n 1
grep -rh 'export function usePobierzFakture' klient | head -n 1
# oczekiwane: klient
# oczekiwane: export function usePobierzFakture
```

### Schematy zod

`client: "zod"` zapisuje walidatory odpowiedzi i żądań zamiast klienta.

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
printf 'export default {\n  faktury: {\n    input: "./spec.yaml",\n    output: { target: "./zod/faktury.ts", client: "zod", mode: "single" },\n  },\n};\n' > orval.config.mjs
orval --config orval.config.mjs > /dev/null 2>&1
grep -E 'zod' zod/faktury.ts | head -n 1
grep -E '"kwota": zod' zod/faktury.ts | head -n 1
# oczekiwane: from 'zod
# oczekiwane: "kwota": zod.number()
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot find module` przy imporcie w wyniku | wynik importuje bibliotekę klienta (zod, react-query, axios), której projekt nie ma | doinstaluj bibliotekę wybraną w `client` |
| pliki nadpisywane przy każdym uruchomieniu | generator nie scala zmian ręcznych | nie edytuj wyniku; własne funkcje w osobnym pliku (`override.mutator`) |
| ostrzeżenie o wersji react-query i hooki dla v4 | orval nie widzi `package.json` z zależnością @tanstack/react-query | ustaw `override.query.version: 5` albo wskaż `output.packageJson` |
| jeden wielki plik | domyślnie `mode: single` | `tags-split` rozdziela pliki według tagów |
| konfiguracja nie jest czytana | plik musi nazywać się `orval.config.*` albo być podany `--config` | podawaj `--config orval.config.mjs` |
| postinstall esbuild pominięty przy instalacji | instalacja odbyła się bez skryptów | na tym serwerze orval działa bez niego; dla TypeScript w konfiguracji użyj `.mjs` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `orval` · danaco-id-1285 · plik `SKILL.md`

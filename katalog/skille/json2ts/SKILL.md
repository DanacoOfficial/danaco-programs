---
name: json2ts
description: "Zamienia schemat JSON Schema (draft 4–2020-12) na interfejsy i aliasy TypeScript: wymagane i opcjonalne pola, wyliczenia, odwołania $ref, allOf, oneOf, tablice z ograniczeniami, komentarze z opisów (json-schema-to-typescript 16, polecenie json2ts). Używaj zawsze, gdy z pliku schematu trzeba wygenerować typy, przy „typy z json schema”, „schema do typescript”, synchronizacji modeli z kontraktem danych albo gdy backend publikuje schemat. Typy z OpenAPI daje openapi-typescript, z próbek JSON quicktype."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1286
  program: json2ts
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "16.0.0"
---

# json2ts: typy TypeScript z JSON Schema

json2ts (pakiet json-schema-to-typescript) czyta JSON Schema i zapisuje plik `.d.ts` z interfejsami. Obsługuje odwołania `$ref` do plików, `definitions` i `$defs`, `enum`, `oneOf`, `allOf`. Domyślnie dopisuje do każdego obiektu indeks `[k: string]: unknown`, gdy schemat nie zabrania pól dodatkowych — dlatego `additionalProperties: false` jest istotne dla czytelnych typów.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| typy z pliku JSON Schema | **json2ts** |
| typy z OpenAPI | `openapi-typescript` |
| typy z przykładowych odpowiedzi JSON | `quicktype` |
| modele Pythona z JSON Schema lub OpenAPI | `datamodel-codegen` |
| walidacja danych względem schematu | `jsonschema` |

## Przepisy

### Interfejsy ze schematu

Wynik na stdout; `title` nazywa interfejs, `$ref` do `definitions` tworzy osobny interfejs.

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
json2ts -i faktura.schema.json --bannerComment '' > faktura.d.ts
grep -E 'export interface (Faktura|Pozycja)' faktura.d.ts
grep -E 'status\?: "szkic"' faktura.d.ts
# oczekiwane: export interface Faktura
# oczekiwane: export interface Pozycja
# oczekiwane: status?: "szkic"
```

### Bez indeksu pól dodatkowych

`--no-additionalProperties` usuwa `[k: string]: unknown` z obiektów, których schemat nie określa pól dodatkowych.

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
json2ts -i faktura.schema.json --bannerComment '' --no-additionalProperties > ciasne.d.ts
grep -c 'k: string' ciasne.d.ts || true
# oczekiwane: 0
```

### Wejście ze stdin i wyliczenie jako enum

Bez `-i` program czyta stdin; pole `tsEnumNames` w schemacie daje prawdziwe `enum` TypeScript (domyślnie `const enum`, `--no-enableConstEnums` zwykły).

```bash przepis
printf '{"title": "Status", "enum": ["szkic", "wystawiona"], "tsEnumNames": ["Szkic", "Wystawiona"]}\n' | json2ts --bannerComment '' > enum.d.ts
grep -E 'enum Status|Szkic = ' enum.d.ts
# oczekiwane: enum Status
# oczekiwane: Szkic = "szkic"
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error parsing JSON in file "null"` | polecenie `--version` i inne nieznane argumenty są traktowane jako plik wejściowy | używaj `-i plik`, pomoc przez `--help` |
| każdy obiekt ma `[k: string]: unknown` | schemat nie zabrania pól dodatkowych | `additionalProperties: false` w schemacie albo `--no-additionalProperties` |
| baner „DO NOT MODIFY” w pliku | domyślny komentarz nagłówkowy | `--bannerComment ''` |
| wyliczenie jako unia napisów, nie `enum` | bez nazw wartości generator tworzy unię literałów | dodaj `tsEnumNames` obok `enum` w schemacie |
| brak typu dla definicji, do której nic się nie odwołuje | generowane są tylko osiągalne definicje | `--unreachableDefinitions` |
| błąd odczytu `$ref` do pliku | ścieżki względem bieżącego katalogu | `--cwd=KATALOG` ze schematami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `json2ts` · danaco-id-1286 · plik `SKILL.md`

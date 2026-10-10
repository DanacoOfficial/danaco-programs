---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/inne-zrodla-wejscia.md
temat: "Wejście inne niż próbki JSON: JSON Schema, typy TypeScript i zapytania GraphQL"
---

# Inne źródła wejścia: schemat, typy TypeScript, GraphQL

Kiedy czytać ten plik: gdy kontrakt jest już zapisany jako JSON Schema albo typy TypeScript, gdy ma
powstać kod z zapytania GraphQL, albo gdy chcesz przenieść typy między językami bez zbierania próbek.

## JSON Schema → kod

```bash
quicktype -s schema kontrakt/schemat.json -l go --top-level Faktura --package model -o model/faktura_gen.go
```

- Schemat może mieć `definitions`, `$ref`, `anyOf`, `enum`, `format` (`date-time`, `uuid`).
- `additionalProperties: false` w obiekcie usuwa z interfejsu TypeScript indeks
  `[property: string]: unknown`.
- Pola `pattern`, `minimum`, `maxLength` quicktype czyta i ignoruje; egzekwuje je `jsonschema`.
- Wiele plików schematu odwołujących się do siebie: `-S plik.json` (`--additional-schema`) rejestruje
  `$id` dodatkowych plików.
- To jest droga zalecana do kontraktu, który ma działać w kilku językach: jeden schemat, kilka
  przebiegów `-l`.

## Typy TypeScript → schemat i kod w innych językach

Gdy kontraktem są interfejsy w repozytorium TypeScript, quicktype czyta je jako źródło:

```bash
quicktype -s typescript modele.ts -l go --package model --top-level Faktura -o faktura_gen.go
quicktype -s typescript modele.ts -l schema --top-level Faktura -o schemat.json
```

Zmierzone na czterech interfejsach (`Adres`, `Podmiot`, `Status`, `Faktura`): powstał kod Go z funkcją
`Unmarshal` dla każdego typu oraz schemat z `additionalProperties: false` i listą `required`. Granica:
system typów TypeScript nie wyraża wzorców ani zakresów, więc dla nich dopisz poprawki do schematu.

## GraphQL → typy wyniku zapytania

```bash
# opcja-spoza-pomocy: --just-types — opcja języków docelowych, `quicktype --help` wypisuje ją w sekcjach „Options for …”
quicktype -s graphql --graphql-schema schemat-introspekcji.json pobierz-fakture.graphql -l ts --just-types
```

Wzór w `assets/graphql/` (schemat introspekcji z typem `Faktura` i zapytaniem `PobierzFakture`).
Wynik zawiera kopertę odpowiedzi GraphQL:

```ts
export interface Faktura { data: Data | null; errors?: Error[]; }
export interface Data { faktura: FakturaClass | null; }
export interface FakturaClass { id: number; numer: string; uwagi: null | string; status: Status; }
export type Status = "NOWA" | "OPLACONA";
```

Uwagi:

- Nazwa typu głównego wynika z nazwy pliku zapytania (`faktura.graphql` daje `Faktura`), a typ pola
  `faktura` dostaje wtedy nazwę `FakturaClass`. Z `--top-level PobierzFaktureOdpowiedz` kolizji nie ma:
  koperta nazywa się `PobierzFaktureOdpowiedz`, a typ pola zostaje `Faktura`.
- Wyliczenia GraphQL są prawdziwe (z schematu), więc nie wymagają `--no-enums`.
- Schemat introspekcji pobiera `--graphql-introspect URL` (wymaga sieci i zwykle `--http-header`);
  zapisz plik w repozytorium, żeby generowanie było powtarzalne.

## Kiedy zamiast tego inny program

| Zadanie | Narzędzie |
|---|---|
| klient HTTP i operacje z OpenAPI | `openapi-generator`, `kiota`, `oapi-codegen` |
| warstwa SQL | `sqlc` |
| Protobuf | `buf` |
| walidacja dokumentów względem schematu | `jsonschema` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/inne-zrodla-wejscia.md`

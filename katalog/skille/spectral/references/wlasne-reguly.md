---
skill: spectral
danaco-id: danaco-id-0885
program: spectral
plik: references/wlasne-reguly.md
temat: "Własne reguły Spectral: funkcje wbudowane, JSONPath w given, poziomy ważności, funkcje JS, overrides"
---

# Własne reguły Spectral

Kiedy czytać ten plik: gdy piszesz reguły firmowe dla API (nazewnictwo, wersjonowanie, opisy
błędów), funkcję własną w JS albo wyjątek dla jednej ścieżki, i gdy reguła „nic nie zgłasza”.

## Budowa reguły

```yaml
rules:
  wersjonowanie-w-sciezce:
    description: ścieżki z numerem wersji
    message: "Ścieżka {{property}} nie ma wersji (/v1/…)"
    given: "$.paths[*]~"
    severity: warn
    then: {function: pattern, functionOptions: {match: "^/v[0-9]+/"}}
  rzeczowniki-nie-czasowniki:
    given: "$.paths[*]~"
    severity: hint
    then: {function: pattern, functionOptions: {notMatch: "(pobierz|utworz|usun|aktualizuj)"}}
  blad-musi-miec-opis:
    given: "$.paths[*][*].responses[?(@property >= 400)]"
    severity: error
    then: {field: description, function: truthy}
```

Sprawdzone 10.10.2026 na ścieżce `/pobierzKlientow` z odpowiedzią `404` bez opisu: trzy zgłoszenia
(hint, warning, error), kod 1. Bez `message` reguła na kluczach wypisuje mało czytelne
`Object{} must match the pattern …` — podawaj `message` z `{{property}}`, `{{value}}` albo `{{error}}`.

## Funkcje wbudowane (`then.function`)

| Funkcja | Działanie | `functionOptions` |
|---|---|---|
| `truthy`, `falsy` | pole istnieje i nie jest puste / jest puste lub nieobecne | — |
| `defined`, `undefined` | pole istnieje / nie może istnieć | — |
| `pattern` | wyrażenie regularne | `match`, `notMatch` |
| `length` | długość napisu lub tablicy | `min`, `max` |
| `casing` | konwencja nazw | `type: camel`, `kebab`, `snake`, `pascal`, `macro`, `cobol`, `flat` |
| `enumeration` | wartość z listy | `values: [...]` |
| `schema` | fragment zgodny z JSON Schema | `schema: {...}` |
| `alphabetical` | kolejność alfabetyczna | `keyedBy` |
| `xor`, `or` | dokładnie jedno / co najmniej jedno z pól | `properties: [a, b]` |
| `unreferencedReusableObject` | nieużywane komponenty | `reusableObjectsLocation` |

## JSONPath w `given`

- `$.paths[*]~` — klucze (adresy ścieżek), nie ich zawartość;
- `$.paths[*][*]` albo `$.paths.*[get,put,post,delete,patch]` — operacje;
- `$.paths[*][*].responses[?(@property >= 400)]` — odpowiedzi błędów;
- `$..parameters[?(@.in == "query")]` — parametry zapytania na każdym poziomie;
- `$.servers[*].url` — adresy serwerów.

JSONPath, który nie trafia w żaden węzeł, nie daje błędu — reguła po prostu milczy. Sprawdzaj nową
regułę na dokumencie, który powinien ją złamać.

## Poziomy ważności

| `severity` | w `-f json` | kod wyjścia 1 przy |
|---|---|---|
| `error` | 0 | domyślnie |
| `warn` | 1 | `-F warn` |
| `info` | 2 | `-F info` |
| `hint` | 3 | `-F hint` |
| `off` | — | reguła wyłączona |

## Funkcje własne w JS

Plik `functions/<nazwa>.js` obok rulesetu (moduł ES z `export default function (input, options, context)`),
w rulesecie `functions: [<nazwa>]`, w regule `message: "{{error}}"` — bez tego wypisze się
`description`, nie komunikat funkcji. Inną nazwę katalogu podaje `functionsDir:`. Przykład:
`assets/functions/bezPolskichZnakowWSciezkach.js`.

## Wyjątki dla jednej ścieżki

```yaml
overrides:
  - files: ["api.yaml#/paths/~1produkty~1%7Bid%7D"]
    rules: {opis-po-polsku: "off"}
```

Wskaźnik JSON koduje `/` jako `~1`, a nawiasy parametrów jako `%7B` i `%7D`; z dosłownym `{id}`
wyjątek po cichu nie działa. Nazwa pliku musi odpowiadać lintowanemu plikowi.

## Łączenie rulesetów

`extends` przyjmuje listę: `[spectral:oas, ./reguly-bezpieczenstwa.yaml]`. Późniejszy plik może
wyłączyć regułę wcześniejszego (`nazwa: off`). Wbudowane zestawy: `spectral:oas`, `spectral:asyncapi`,
`spectral:arazzo`; kwalifikator `[[spectral:oas, all]]` włącza wszystkie reguły, `recommended` — zalecane.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spectral` · danaco-id-0885 · plik `references/wlasne-reguly.md`

---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/api-openapi-graphql.md
temat: "Skan API: import OpenAPI i GraphQL, token w nagłówku, pokrycie endpointów"
---

# API: OpenAPI i GraphQL

Kiedy czytać ten plik: gdy celem jest API (JSON), a nie strony HTML.

## Dlaczego pająk nie wystarcza

Pająk idzie za odnośnikami w HTML. API nie ma odnośników: bez opisu ZAP nie wie, że istnieje `/api/zamowienia?id=`
ani jakie ma parametry. Import opisu wprowadza do drzewa **każdą** operację z przykładowymi wartościami; dopiero
wtedy skan pasywny i aktywny mają co badać.

## OpenAPI (`assets/plan-api.yaml`)

```yaml
- type: openapi
  parameters: {apiUrl: "ADRES_OPENAPI", context: cel, targetUrl: "ADRES_CELU"}
```

- `apiUrl` (adres) albo `apiFile` (plik lokalny, bezwzględny). `targetUrl` nadpisuje serwer z opisu — potrzebne,
  gdy opis wskazuje adres produkcyjny, a skanujesz środowisko testowe. Skan nigdy nie może po cichu pójść na adres z opisu.
- Parametry bierze z `example`, `default` i typów schematu. Opis bez przykładów daje puste lub losowe wartości
  i płytkie trafienia: dopisz `example` do parametrów, które sterują logiką (identyfikatory, kategorie).
- Operacje chronione: token dokładany zadaniem `replacer` (`Authorization: Bearer ${TOKEN_API}`).
- Dowód pokrycia: porównaj liczbę operacji w opisie z liczbą adresów w raporcie albo, na celu próbnym, z licznikami `/_trafienia`.

## GraphQL (`assets/plan-graphql.yaml`)

```yaml
- type: graphql
  parameters: {endpoint: "ADRES_CELU/graphql", schemaFile: "SCHEMAT_GRAPHQL", maxQueryDepth: 3, requestMethod: post_json}
```

Schemat z introspekcji (`schemaUrl` albo samo `endpoint`) albo z pliku (`schemaFile`, `assets/schemat.graphql`).
Produkcyjne API często wyłącza introspekcję — wtedy plik schematu z repozytorium aplikacji jest jedyną drogą.
ZAP generuje zapytania (`queryGenEnabled`), a `argsType`, `maxArgsDepth` i `maxQueryDepth` sterują ich rozmiarem.
Nadmierna głębokość daje tysiące żądań: zaczynaj od 3. Skan aktywny wstrzykuje do argumentów, tak jak do parametrów URL.

## Inne wejścia

`soap` (WSDL), `postman` (kolekcja), `import` typu `har` (nagranie ruchu aplikacji lub testów end-to-end — świetne
dla aplikacji jednostronicowych, gdy pająk nie wie, jak klikać). Nagranie HAR z testów `playwright` wprowadza
dokładnie te żądania, które aplikacja wysyła naprawdę.

## Typowe luki w API, których skan aktywny nie znajdzie

Autoryzacja na poziomie obiektu (czy użytkownik A pobierze zamówienie użytkownika B), nadmierne pola w odpowiedzi,
brak limitów żądań, logika biznesowa. To testy ręczne z dwoma kontami; skan ich nie zastąpi, a raport ma to
wymienić w sekcji „czego nie testowano”. Testy kontraktowe i losowe dla API: `schemathesis`, `hurl`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/api-openapi-graphql.md`

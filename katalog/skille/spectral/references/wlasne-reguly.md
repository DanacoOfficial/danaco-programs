# spectral — katalog funkcji do własnych reguł i wzorce JSONPath

## Wbudowane funkcje dostępne w `then.function` (bez pisania własnego kodu JS)

| Funkcja | Zastosowanie | Przykład `functionOptions` |
|---|---|---|
| `truthy` | pole musi istnieć i nie być puste/false/null | (brak opcji) |
| `falsy` | pole musi być puste/false/null/nieobecne | (brak opcji) |
| `pattern` | dopasowanie do wyrażenia regularnego | `{match: "^https://"}` albo `{notMatch: "^http://"}` |
| `length` | długość stringa/tablicy w zadanym zakresie | `{min: 1, max: 100}` |
| `casing` | konwencja nazewnictwa (camelCase, kebab-case, itd.) | `{type: "kebab-case"}` |
| `enumeration` | wartość musi być jedną z listy | `{values: ["json","yaml"]}` |
| `schema` | walidacja fragmentu względem podschematu JSON Schema | `{schema: {type: "object", required: ["id"]}}` |
| `alphabetical` | klucze/elementy w porządku alfabetycznym | `{keyedBy: "name"}` |
| `unreferencedReusableObject` | wykrywa zdefiniowane, ale nieużywane komponenty (`components/schemas` itp.) | (brak opcji) |
| `xor` | dokładnie jedno z dwóch pól musi istnieć | `{properties: ["oneOf", "anotherOf"]}` |
| `undefined` | pole NIE może istnieć | (brak opcji) |

Reguła z przepisu 5.4 głównego pliku (`zakaz-http-w-servers`) użyła `pattern`; poniżej dodatkowe,
praktyczne przykłady dla typowych potrzeb API klienta Danaco (wzorce, nie wszystkie przetestowane
osobno w tej sesji — bazują na już potwierdzonym działaniu `pattern`/`truthy` z przepisów 5.4–5.5):

```yaml
rules:
  # wymagaj wersjonowania w sciezce (np. /v1/klienci)
  wersjonowanie-w-sciezce:
    given: "$.paths[*]~"
    severity: warn
    then:
      function: pattern
      functionOptions: { match: "^/v[0-9]+/" }

  # zakaz czasownikow w nazwach zasobow REST (np. /pobierzKlientow zamiast /klienci)
  rzeczowniki-nie-czasowniki:
    given: "$.paths[*]~"
    severity: hint
    then:
      function: pattern
      functionOptions: { notMatch: "(pobierz|utworz|usun|aktualizuj)" }

  # kazda odpowiedz bledu (4xx/5xx) musi miec opisane pole "code" w tresci
  blad-musi-miec-kod:
    given: "$.paths[*][*].responses[?(@property >= 400)]"
    severity: error
    then:
      field: description
      function: truthy
```

## Składnia `given` (JSONPath) — najczęstsze wzorce

- `$.info` — pojedynczy węzeł na stałej ścieżce.
- `$.paths[*]` — wszystkie ścieżki (obiekty metod HTTP pod każdym adresem URL).
- `$.paths[*][*]` — wszystkie operacje (metoda HTTP) pod wszystkimi ścieżkami.
- `$.paths[*][*].responses[*]` — wszystkie zdefiniowane odpowiedzi wszystkich operacji.
- `$.paths[*]~` — **klucze** (nazwy ścieżek URL), nie ich wartości — użyte w przykładzie
  "wersjonowanie w ścieżce" wyżej, bo interesuje nas sam string adresu, nie jego zawartość.
- `$.servers[*].url` — pole `url` w każdym elemencie tablicy `servers` (użyte w przepisie 5.4
  głównego pliku, potwierdzone testem).
- `$..parameters[?(@.in=="query")]` — filtr warunkowy: tylko parametry typu `query`, na dowolnym
  poziomie zagnieżdżenia (`..` = rekurencyjne zejście).

## Poziomy ważności — pełna tabela (potwierdzone numerycznie w formacie JSON)

| `severity` w regule | Liczba w wyniku `-f json` | Wpływ na `--fail-severity` |
|---|---|---|
| `error` | 0 | zawsze liczy się jako niepowodzenie (próg domyślny) |
| `warn` | 1 | niepowodzenie dopiero przy `--fail-severity warn` (albo niższym progu) |
| `info` | 2 | niepowodzenie dopiero przy `--fail-severity info` |
| `hint` | 3 | niepowodzenie dopiero przy `--fail-severity hint` (najniższy próg) |
| `off` | (reguła wyłączona, nie pojawia się w wyniku) | brak wpływu |

Wartości liczbowe pola `severity` w formacie JSON są odwrócone względem intuicji (0 = najpoważniejszy
`error`, nie najniższy priorytet) — potwierdzone bezpośrednio w przechwyconym wyniku `-f json`
(przepis 5.6 głównego pliku: `info-contact` z `severity: 1` odpowiada poziomowi `warn` widocznemu w
formacie `stylish` jako "warning").

## Łączenie wielu rulesetów w jednym pliku

```yaml
extends:
  - spectral:oas
  - ./reguly-bezpieczenstwa-danaco.yaml
  - ./reguly-nazewnictwa-danaco.yaml
rules:
  regula-tylko-dla-tego-projektu:
    given: "$.info.title"
    severity: error
    then:
      function: truthy
```

`extends` przyjmuje listę — można łączyć wbudowany ruleset OAS/AsyncAPI z kilkoma własnymi plikami
reguł współdzielonymi między projektami klienta (np. jeden plik reguł bezpieczeństwa, jeden reguł
nazewnictwa, dołączane tą samą listą do `.spectral.yaml` każdego projektu) zamiast duplikować
definicje reguł w każdym repozytorium osobno.

## Diagnostyka: reguła nie działa mimo poprawnej składni YAML

Najczęstsze przyczyny (wyprowadzone z zasady działania potwierdzonej w testach głównego pliku):
1. **Literówka w `given`** — JSONPath, który nie trafia w żaden węzeł, nie generuje błędu składni,
   tylko cicho nic nie sprawdza (zero dopasowań = zero problemów zgłoszonych, wygląda jak "reguła
   przeszła", a w rzeczywistości nigdy się nie uruchomiła na żadnym węźle).
2. **Reguła w pliku, który nie jest ładowany** — sprawdź, czy `.spectral.yaml` faktycznie jest w
   katalogu, z którego uruchamiasz `spectral lint` (auto-discovery działa względem bieżącego
   katalogu roboczego, nie względem lokalizacji pliku wejściowego, patrz przepis 5.13 głównego pliku).
3. **Nadpisanie przez `off` w innym miejscu `extends`** — gdy łączysz kilka plików rulesetu (patrz
   wyżej), późniejszy plik w liście `extends` może wyłączyć regułę zdefiniowaną we wcześniejszym.

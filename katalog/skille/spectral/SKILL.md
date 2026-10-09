---
name: spectral
description: "Stoplight Spectral — linter opisów OpenAPI i AsyncAPI oraz dowolnych plików JSON/YAML według konfigurowalnych zestawów reguł (wbudowane \"spectral:oas\"/\"spectral:asyncapi\" plus własne reguły biznesowe). Sięgaj po ten skill przy każdej pracy nad specyfikacją API klienta — przed publikacją, w bramce CI, przy audycie zgodności z konwencją nazewnictwa/bezpieczeństwa API. To jest odpowiednik ESLint-a, ale dla dokumentów OpenAPI/AsyncAPI zamiast kodu. Krytyczne: Spectral NIE MA wbudowanego domyślnego rulesetu — bez pliku `.spectral.yaml` (albo jawnego `--ruleset`) każde wywołanie kończy się błędem \"No ruleset has been found\", niezależnie od poprawności samego dokumentu."
license: Apache License 2.0 (`@stoplight/spectral-cli`) — bez ograniczeń użycia komercyjnego.
---

# spectral — lint specyfikacji OpenAPI i AsyncAPI

## 1. Do czego służy i kiedy sięgać

`spectral` sprawdza pliki OpenAPI/AsyncAPI (i ogólnie dowolny JSON/YAML) względem zestawu reguł —
zarówno wbudowanych ("czy operacja ma opis", "czy jest `operationId`", "czy adresy `servers` są
https") jak i własnych, biznesowych ("czy każdy endpoint zwraca nagłówek `X-Request-Id`", "czy nazwy
ścieżek są w kebab-case"). Działa dokładnie w tej samej roli dla dokumentów API, w jakiej `eslint`
działa dla kodu JavaScript — silnik reguł + własna konfiguracja + integracja z CI.

**Mocne strony:**
- Jeden linter dla **OpenAPI i AsyncAPI** naraz (dwa różne, osobne wbudowane zestawy reguł).
- Własne reguły w prostym YAML (`given`/`then`/funkcja) bez pisania kodu — dostępne od razu
  wbudowane funkcje (`truthy`, `pattern`, `length`, `casing` i inne).
- Wiele formatów wyjścia naraz (`stylish`, `json`, `html`, `junit`, `sarif`, `teamcity`,
  `github-actions`, `code-climate`, `gitlab`, `markdown`) — łatwa integracja z dowolnym CI/raportem.
- Rozwiązuje `$ref` między plikami — specyfikację można sensownie rozbić na części.

**Kiedy NIE używać i czym zastąpić:**
- Walidacja czysto składniowa JSON/YAML bez wiedzy o OpenAPI (np. sam plik konfiguracyjny aplikacji)
  — `yaml-language-server`/`jsonschema`, lżejsze i bez narzutu ładowania reguł API.
- Testowanie, czy DZIAŁAJĄCE API faktycznie zachowuje się zgodnie z opisem (kody odpowiedzi,
  kształt danych w runtime) — `schemathesis` (generuje żądania z tej samej specyfikacji i odpytuje
  prawdziwy serwer), `spectral` sprawdza tylko sam DOKUMENT, nigdy nie wysyła żądań HTTP.
- Generowanie kodu klienta/serwera z opisu API — `openapi-generator`, inna kategoria narzędzia.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
spectral --version
# 6.16.3
```

Polecenie `spectral` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/spectral`, pakiet npm
`@stoplight/spectral-cli` (licencja Apache-2.0) zainstalowany globalnie w
`/danaco-nexus/danaco-programs/kod/node/lib/node_modules/`. Agent Nexusa uruchamia go przez `run_program` w
piaskownicy zadania — plik specyfikacji API klienta leży w katalogu roboczym zadania, `spectral`
pracuje na nim lokalnie. Sieć przez pośrednika `127.0.0.1:3128` na portach 80/443 ma znaczenie
wyłącznie, gdy dokument ma `$ref` do PRAWDZIWEGO zewnętrznego URL-a (rzadkie) — typowa praca na
lokalnym pliku z wbudowanym rulesetem `spectral:oas`/`spectral:asyncapi` (który jest częścią
zainstalowanego pakietu, nie pobierany z sieci przy każdym uruchomieniu) nie dotyka sieci w ogóle.
Program pracuje bez okna, wyłącznie na CPU, kończy się natychmiast po analizie (czasy prób poniżej
0,3 s nawet z rozwiązywaniem `$ref` między plikami).

## 3. Krytyczna pułapka potwierdzona testem — Spectral NIE MA domyślnego rulesetu

**To jest najważniejsza informacja w tym skillu.** Uruchomienie `spectral lint plik.yaml` na
kompletnie poprawnym dokumencie OpenAPI, w katalogu bez żadnej konfiguracji, kończy się BŁĘDEM, nie
sukcesem:
```
No ruleset has been found. Please provide a ruleset using the --ruleset CLI argument,
or make sure your ruleset file matches .?spectral.(js|ya?ml|json)
```
Potwierdzone na WIELU niezależnych próbach w tej sesji (poprawny plik, błędny plik, format JSON,
AsyncAPI z nazwą wbudowanego rulesetu podaną wprost jako `--ruleset spectral:asyncapi` — wszystkie
kończą się identycznym błędem bez pliku konfiguracyjnego). **Zanim uznasz dokument klienta za
"czysty" z braku błędów spectral — sprawdź, czy to nie jest właśnie ten błąd** (kod wyjścia 2, nie
0) — pusty/brak wynik BEZ tego komunikatu oznacza sukces, ale sam brak listy problemów NIE wystarcza
do potwierdzenia, że lint się w ogóle wykonał.

**Rozwiązanie — zawsze miej plik rulesetu:**
```yaml
# .spectral.yaml w katalogu roboczym — automatycznie wykrywany
extends: spectral:oas
```
Nazwa wbudowanego rulesetu (`spectral:oas`, `spectral:asyncapi`) działa WYŁĄCZNIE jako wartość
`extends:` WEWNĄTRZ pliku rulesetu — podanie jej bezpośrednio jako `--ruleset spectral:asyncapi` w
wierszu poleceń **nie działa** (Spectral próbuje odczytać ją jako ścieżkę pliku i zgłasza
`Could not read ruleset at .../spectral:asyncapi`, przepis 5.11).

## 4. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `lint [pliki...]` | podkomenda właściwej kontroli (jedyna używana w praktyce) |
| `-r`/`--ruleset PLIK` | jawne wskazanie pliku rulesetu (zamiast auto-discovery `.spectral.yaml`) |
| `-f`/`--format NAZWA` | format wyjścia: `stylish` (domyślny), `json`, `html`, `junit`, `sarif`, `teamcity`, `github-actions`, `code-climate`, `gitlab`, `markdown`, `text`, `pretty` — można podać wiele flag `-f` naraz |
| `-o`/`--output PLIK` | zapis wyniku do pliku zamiast stdout |
| `-F`/`--fail-severity POZIOM` | próg niepowodzenia: `error` (domyślny), `warn`, `info`, `hint` — patrz przepis 5.7 |
| `-D`/`--display-only-failures` | pokaż tylko wyniki na poziomie `--fail-severity` lub wyższym |
| `--ignore-unknown-format` | nie ostrzegaj o niedopasowanych formatach plików |
| `-q`/`--quiet` | tylko wynik, bez dodatkowych komunikatów |

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/spectral/`, `spectral 6.16.3`.

### 5.1 Potwierdzenie krytycznej pułapki (brak rulesetu)
```
spectral lint dobry.yaml
```
**Wynik próby:** 0,49 s, kod wyjścia **2**, `No ruleset has been found...` — na kompletnie poprawnym
dokumencie OpenAPI, bez `.spectral.yaml` w katalogu. Patrz sekcja 3.

### 5.2 `.spectral.yaml` z `extends: spectral:oas` — ruleset "recommended"
```yaml
extends: spectral:oas
```
```
spectral lint dobry.yaml
spectral lint zly.yaml
```
**Wynik próby:** `dobry.yaml` (minimalny, ale poprawny dokument) → 3 ostrzeżenia (`oas3-api-servers`,
`info-contact`, `operation-tags`), 0,29 s; `zly.yaml` (bez `operationId`/opisów) → **7 ostrzeżeń**
(`info-contact`, `info-description`, `operation-description`×2, `operation-operationId`,
`operation-tags`×2), 0,25 s, kod 0 (same warnings, próg domyślny to `error`).

### 5.3 `extends: spectral:oas` kontra `extends: [[spectral:oas, all]]` — realna różnica pokrycia
```yaml
extends: [[spectral:oas, all]]
```
**Wynik próby na TYM SAMYM `zly.yaml`:** **13 problemów** (12 ostrzeżeń + 1 błąd), w tym reguły
NIEOBECNE przy zwykłym `extends: spectral:oas` z przepisu 5.2 — `openapi-tags`, `info-license`,
`license-url`. **Potwierdzona, konkretna różnica:** goły `extends: spectral:oas` włącza tylko
podzbiór reguł oznaczonych jako „recommended”; kwalifikator `all` włącza WSZYSTKIE wbudowane reguły
OAS, także te uznane za opcjonalne/rygorystyczne. **Dla audytu przed publikacją zewnętrzną używaj
`all`** (surowsza kontrola), dla codziennej pracy deweloperskiej `spectral:oas` bez kwalifikatora
(mniej szumu).

### 5.4 Własna reguła biznesowa obok wbudowanego rulesetu
```yaml
extends: [[spectral:oas, all]]
rules:
  zakaz-http-w-servers:
    description: "Adresy servers musza byc https, nie http"
    given: "$.servers[*].url"
    severity: error
    then:
      function: pattern
      functionOptions: { match: "^https://" }
```
**Wynik próby:** własna reguła `zakaz-http-w-servers` poprawnie wykryła `http://` w `servers[0].url`
jako **błąd** (nie ostrzeżenie — zgodnie z `severity: error`) obok wszystkich wbudowanych reguł OAS —
potwierdza, że własne i wbudowane reguły współistnieją bezproblemowo w jednym pliku `extends`+`rules`.

### 5.5 Wyłączenie konkretnej wbudowanej reguły
```yaml
extends: [[spectral:oas, all]]
rules:
  operation-operationId: off
```
**Wynik próby:** liczba problemów spadła z 13 do 9 — dokładnie o te, które dotyczyły brakującego
`operationId` — reszta reguł nadal aktywna. Składnia `nazwa-reguly: off` (albo `severity: off`) to
właściwy sposób punktowego wyciszenia jednej reguły bez rezygnacji z całego rulesetu.

### 5.6 Format JSON — pełny schemat wyniku
```
spectral lint zly.yaml -f json
```
**Wynik próby:** 0,25 s, poprawny JSON — tablica obiektów z polami `code` (nazwa reguły), `path`
(tablica segmentów JSONPath do miejsca problemu), `message`, `severity` (liczba: 0=error, 1=warn,
2=info, 3=hint), `range.start`/`range.end` (linia/kolumna), `source` (ścieżka pliku). Gotowe do
`jq '.[] | select(.severity == 0)'` — filtrowanie tylko błędów krytycznych w skrypcie agenta.

### 5.7 `--fail-severity` jako bramka jakości z realną różnicą kodu wyjścia
```bash
spectral lint zly.yaml --fail-severity error   # RC=0 (tylko warningi, brak errorow)
spectral lint zly.yaml --fail-severity warn    # RC=1 (warningi TEZ licza sie jako niepowodzenie)
```
**Wynik próby:** dokładnie jak wyżej — `zly.yaml` z zestawem `spectral:oas` (bez `all`) generuje
same ostrzeżenia, więc próg `error` (domyślny) daje kod sukcesu 0, a obniżenie progu do `warn` daje
kod niepowodzenia 1. **W bramce CI/agenta zawsze świadomie dobieraj `--fail-severity`** — domyślny
próg `error` przepuści dokument pełen ostrzeżeń bez sygnalizowania problemu.

### 5.8 Formaty HTML i JUnit do integracji z raportami
```
spectral lint zly.yaml -f html -o raport.html
spectral lint zly.yaml -f junit -o raport.xml
```
**Wynik próby:** `raport.html` 4789 B (czytelny raport wizualny), `raport.xml` 224 B (format JUnit do
wyświetlenia w systemach CI z natywnym wsparciem raportów testowych, np. GitLab/Jenkins).

### 5.9 Rozwiązywanie `$ref` do lokalnego pliku
```yaml
# glowny.yaml
paths:
  /klienci:
    $ref: 'czesc.yaml#/klienci'
```
**Wynik próby:** 0,23 s, `spectral lint glowny.yaml` poprawnie rozwiązał referencję i zgłosił
problemy z OBU plików osobno (`czesc.yaml` — brak tagów operacji; `glowny.yaml` — brak `servers`,
`contact`, `description`) — specyfikację można bezpiecznie rozbijać na części bez utraty pokrycia
lintem.

### 5.10 Ruleset AsyncAPI — osobny zestaw reguł, osobne nazwy
```yaml
extends: spectral:asyncapi
```
```
spectral lint asyncapi.yaml --ruleset ruleset-asyncapi.yaml
```
**Wynik próby:** 0,29 s, kod **1** (jest błąd, nie tylko ostrzeżenia), 8 problemów: brak `servers`/
`tags`, informacja `asyncapi-latest-version: The latest version is not used. You should update to
the "3.1.0" version` (poziom `information`, nie ostrzeżenie — czwarty poziom ważności obok error/
warn/info/hint), i realny **błąd** `asyncapi-operation-operationId: Operation must have
"operationId"`. Nazwy reguł AsyncAPI mają prefiks `asyncapi-` i są całkowicie odrębne od reguł OAS —
dokument AsyncAPI wymaga OSOBNEGO pliku rulesetu z `extends: spectral:asyncapi`, nie da się go
skontrolować rulesetem OAS.

### 5.11 Potwierdzona pułapka — nazwa wbudowanego rulesetu wprost w `--ruleset` nie działa
```
spectral lint asyncapi.yaml --ruleset "spectral:asyncapi"
```
**Wynik próby:** `Could not read ruleset at /.../spectral:asyncapi.` — Spectral próbuje potraktować
wartość jako ścieżkę pliku na dysku. Nazwa wbudowanego rulesetu działa WYŁĄCZNIE jako wartość klucza
`extends:` wewnątrz pliku rulesetu (przepis 5.10), nigdy jako bezpośrednia wartość flagi
`--ruleset` w wierszu poleceń.

### 5.12 Brak pliku wejściowego — czytelny błąd
```
spectral lint nieistniejacy.yaml
```
**Wynik próby:** kod 2, `No files found to lint. Please check your file path and extension and try
again` — jednoznaczny komunikat, dobry do bramki jakości bez dodatkowego sprawdzania istnienia pliku
z wyprzedzeniem.

### 5.13 Jawny `--ruleset` kontra auto-discovery `.spectral.yaml` — ten sam wynik
```
spectral lint zly.yaml --ruleset .spectral.yaml
```
**Wynik próby:** identyczny wynik (7 problemów, kod 0) jak w przepisie 5.2 bez jawnej flagi —
potwierdza, że auto-discovery i jawne wskazanie tego samego pliku są równoważne; jawna flaga jest
przydatna głównie, gdy plik rulesetu NIE nazywa się `.spectral.yaml`/`.spectral.json` (np. osobne
rulesety dla różnych typów dokumentów w tym samym repozytorium).

### 5.14 Reguły firmowe: camelCase `operationId`, opis operacji, funkcja JS, wyjątki per ścieżka (sprawdzone 01.10.2026 na danaco-nexus)

```yaml
extends: [[spectral:oas, recommended]]
functions: [bezPolskichZnakowWSciezkach]
rules:
  operation-id-camel:
    description: operationId w camelCase (nazwy metod klientów)
    message: "operationId „{{value}}” nie jest camelCase"
    severity: error
    given: "$.paths.*[get,put,post,delete,patch].operationId"
    then: {function: casing, functionOptions: {type: camel}}
  opis-po-polsku:
    description: każda operacja ma opis (summary)
    severity: warn
    given: "$.paths.*[get,put,post,delete,patch]"
    then: {field: summary, function: truthy}
  sciezki-ascii:
    description: ścieżki URL bez polskich znaków
    message: "{{error}}"
    severity: error
    given: "$.paths"
    then: {field: "@key", function: bezPolskichZnakowWSciezkach}
overrides:
  - files: ["api.yaml#/paths/~1produkty~1%7Bid%7D"]
    rules: {opis-po-polsku: "off"}
```
```js
// functions/bezPolskichZnakowWSciezkach.js – funkcja własna (ESM)
export default function (input) {
  if (/[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]/.test(input)) {
    return [{ message: `Ścieżka „${input}” zawiera polskie znaki – użyj ASCII (np. „zamowienia”)` }];
  }
}
```
Pliki gotowe w skillu: `references/spectral-danaco.yaml` i `references/functions/`. Wynik na specyfikacji
z dodaną ścieżką `/zamówienia` (`operationId: Lista_Zamowien`, bez opisu):
```
 5:15  error    sciezki-ascii       Ścieżka „/zamówienia” zawiera polskie znaki – użyj ASCII (np. „zamowienia”)
 6:9   warning  opis-po-polsku      każda operacja ma opis (summary)          paths./zamówienia.get
 7:20  error    operation-id-camel  operationId „Lista_Zamowien” nie jest camelCase
✖ 9 problems (2 errors, 7 warnings, 0 infos, 0 hints)      (0,27 s; z --fail-severity=error kod 1)
```
Pułapki z prób:
- Funkcje własne muszą leżeć w katalogu **`functions/`** obok rulesetu (domyślne `functionsDir`) –
  katalog `funkcje/` dał `Cannot find module './functions/bezPolskichZnakowWSciezkach.js'`; inną nazwę
  trzeba wskazać kluczem `functionsDir: funkcje`.
- Bez `message: "{{error}}"` w regule Spectral wypisuje `description` reguły, a **nie** komunikat
  zwrócony przez funkcję.
- W `overrides` wskaźnik JSON do ścieżki z parametrem wymaga zakodowania nawiasów:
  `api.yaml#/paths/~1produkty~1%7Bid%7D` (`/` → `~1`, `{` → `%7B`, `}` → `%7D`); z dosłownym `{id}`
  wyjątek po cichu nie działał. Nazwa pliku w `files` musi odpowiadać lintowanemu plikowi.

### 5.15 Ponowne potwierdzenie pułapki na danaco-nexus

```bash
spectral lint api.yaml        # w katalogu bez .spectral.yaml
# No ruleset has been found. Please provide a ruleset using the --ruleset CLI argument,
# or make sure your ruleset file matches .?spectral.(js|ya?ml|json)
```
Stan 01.10.2026 (Spectral 6.16.3) – bez zmian względem przepisu 5.1. W repozytorium zawsze trzymaj
`.spectral.yaml`; agent przed lintem sprawdza jego obecność (`ls .spectral.*`).

### 5.16 Formaty wyjścia do CI i skryptów (sprawdzone)

```bash
spectral lint api.yaml --fail-severity=error --format junit --output wynik.xml; echo $?   # 1, plik <testsuites>…
spectral lint api.yaml --format github-actions      # ::warning title=info-contact,file=api.yaml,col=6,…,line=2,…::Info object must have "contact" object.
spectral lint api.yaml -q --format text             # …/api.yaml:2:6 warning info-contact "Info object must have "contact" object."
```
`github-actions` – adnotacje w zmianach PR (Forgejo Actions rozumie ten sam format), `text` – jedna linia
na problem (łatwe `grep`/`wc -l` w skrypcie agenta), `junit` – raport testów w CI, `json` – pełne dane
(przepis 5.6), `html` – raport dla ludzi (zapis do pliku przez `--output raport.html`). `-q` wycisza podsumowanie; kod wyjścia zależy tylko od `--fail-severity`.

## 6. Jakość, wydajność, limity, pułapki

- **Brak rulesetu = zawsze błąd, niezależnie od jakości dokumentu** (sekcja 3) — pierwszy krok w
  KAŻDYM zadaniu ze spectral to upewnienie się, że `.spectral.yaml` (z `extends: spectral:oas` co
  najmniej) istnieje w katalogu roboczym.
- **`spectral:oas` (recommended) ≠ `[[spectral:oas, all]]` (wszystkie reguły)** — realna, zmierzona
  różnica pokrycia (przepis 5.3); dobieraj świadomie do kontekstu (audyt zewnętrzny → `all`, praca
  bieżąca → recommended).
- **Nazwa wbudowanego rulesetu działa tylko w `extends:`, nigdy bezpośrednio w `--ruleset`**
  (przepis 5.11) — częsty błąd przy pierwszym kontakcie z narzędziem.
- **AsyncAPI wymaga osobnego pliku rulesetu** (przepis 5.10) — reguły OAS i AsyncAPI się nie mieszają.
- **`--fail-severity` domyślnie `error`** — dokument pełen ostrzeżeń przejdzie bramkę CI bez zmiany
  tego progu (przepis 5.7); ustaw świadomie dla każdego projektu.
- **Wydajność:** wszystkie testy (pojedyncze pliki, z `$ref` między plikami, AsyncAPI) zamknęły się
  w 0,2–0,6 s — nadaje się bez zastrzeżeń jako krok pre-commit.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`schemathesis`** — po przejściu lintu dokumentu, generowanie i wysyłanie prawdziwych żądań HTTP
  do zaimplementowanego API na podstawie tej samej specyfikacji (kontrola RUNTIME, nie tylko
  dokumentu).
- **`openapi-generator`** — generowanie klientów/serwerów z dokumentu, który już przeszedł kontrolę
  jakości przez `spectral`.
- **`yaml-language-server`** — szybsza, ogólna walidacja składni YAML jako krok przed pełnym
  (wolniejszym semantycznie, choć w praktyce nadal szybkim) lintem spectral.
- **Weryfikacja wyniku w skrypcie agenta:** kod wyjścia (0 = brak problemów na poziomie
  `--fail-severity` lub wyższym) + parsowanie `-f json` przez `jq` do zliczenia problemów wg
  `severity` (przepis 5.6) — nie polegaj wyłącznie na kodzie wyjścia 2 versus 0/1, bo kod 2 oznacza
  BŁĄD KONFIGURACJI (brak rulesetu/pliku), nie znalezione problemy w dokumencie — rozróżniaj te dwa
  przypadki w automatycznej bramce.

## Checklista

- [ ] `.spectral.yaml` w repozytorium: `extends: [[spectral:oas, recommended]]` (albo `all`) + reguły firmowe.
- [ ] Reguły firmowe z poziomem `error` tylko dla rzeczy łamiących klientów (nazwy `operationId`, ścieżki
      ASCII, brak wersjonowania), reszta `warn`; komunikaty po polsku z podpowiedzią naprawy.
- [ ] Funkcje własne w `functions/`, w regule `message: "{{error}}"`.
- [ ] Wyjątki przez `overrides` z zakodowanymi wskaźnikami JSON – nie przez wyłączanie reguły globalnie.
- [ ] W CI: `spectral lint … --fail-severity=error --format junit --output wynik.xml` (raport + bramka).
- [ ] Po lincie: `openapi-generator validate` i wygenerowanie klienta próbnego (skill `openapi-generator`) –
      Spectral ocenia styl i spójność, generator – czy z opisu powstanie działający kod.

## Ścieżka nauki

1. Przepisy 5.1–5.3, 5.15 – brak domyślnego rulesetu, `recommended` kontra `all`.
2. Przepisy 5.4–5.7, 5.14 – reguły własne, wyłączenia, JSON, bramka, reguły firmowe z funkcjami JS.
3. Przepisy 5.8–5.10, 5.16 – raporty HTML/JUnit/GitHub Actions/tekst, `$ref`, AsyncAPI.
4. Przepisy 5.11–5.13 – pułapki wywołania i wykrywanie rulesetu.

Zasada: ruleset to umowa zespołu (i klientów integrujących się z API) o wyglądzie API – trzymaj go w repozytorium, zmieniaj przez PR i
egzekwuj w CI, wtedy każdy nowy endpoint wygląda tak samo.

## 8. Licencja

`@stoplight/spectral-cli` jest na licencji **Apache License 2.0** (potwierdzone polem `"license"` w
`package.json` instalacji na serwerze) — pełna swoboda użycia komercyjnego, bez ograniczeń.

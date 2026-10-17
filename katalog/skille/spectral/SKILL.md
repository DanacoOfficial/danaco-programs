---
name: spectral
description: "Sprawdza opisy API OpenAPI, AsyncAPI i Arazzo oraz dowolne pliki JSON i YAML według zestawów reguł (Stoplight Spectral 6.17): wbudowane spectral:oas i spectral:asyncapi, własne reguły firmowe w YAML i JS (nazewnictwo operationId, wersjonowanie ścieżek, opisy błędów), raporty stylish, text, json, junit, sarif, github-actions, html, kontrola --fail-severity. Używaj zawsze, gdy pada „spectral”, „lint OpenAPI”, „sprawdź specyfikację API”, „reguły stylu API”, „opis API przed publikacją”, „OpenAPI w CI”, „AsyncAPI lint”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/spectral); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0885
  program: spectral
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.17.0"
---

# spectral — lint opisów API

Spectral ocenia sam dokument (OpenAPI, AsyncAPI, dowolny JSON lub YAML) regułami: czy operacje mają
opisy i `operationId`, czy serwery są poprawne, czy nazwy trzymają konwencję. Nie wysyła żądań HTTP —
zachowanie działającego API sprawdza `schemathesis`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `spectral` → nakładka `bin/spectral` → `kod/node/bin/spectral` (`@stoplight/spectral-cli`) |
| wersja | 6.17.0 |
| czas | ok. 0,3–0,6 s na dokument, także z `$ref` między plikami |
| pomoc | po polsku (`spectral lint --help`) |

## Najpierw ruleset — bez niego nie ma lintu

Spectral nie ma domyślnego zestawu reguł. Bez pliku `.spectral.yaml` (albo `.spectral.json`,
`.spectral.js`) w bieżącym katalogu i bez `-r PLIK` każde wywołanie kończy się kodem **2** i
komunikatem `No ruleset has been found` — także dla poprawnego dokumentu. Nazwa wbudowanego zestawu
działa tylko jako `extends:` w pliku; `-r spectral:oas` szuka pliku o tej nazwie.

Kody wyjścia: **0** — brak zgłoszeń na poziomie `--fail-severity` (domyślnie `error`) i wyżej,
**1** — są takie zgłoszenia, **2** — błąd konfiguracji (brak rulesetu, brak pliku).

## Przepisy

### Brak rulesetu, potem zestaw zalecany

```bash przepis
cat > api.yaml <<'E'
openapi: 3.0.3
info: {title: Sklep, version: 1.0.0}
paths:
  /zamowienia:
    get:
      operationId: listaZamowien
      responses: {'200': {description: OK}}
E
spectral lint api.yaml || echo "kod=$?"
echo 'extends: spectral:oas' > .spectral.yaml
spectral lint -q -f text api.yaml && echo "kod=0"
# oczekiwane: No ruleset has been found
# oczekiwane: kod=2
# oczekiwane: warning operation-tags
# oczekiwane: kod=0
```

Same ostrzeżenia nie zmieniają kodu wyjścia przy domyślnym `--fail-severity error`.

### Wszystkie reguły i kontrola na ostrzeżeniach

```bash przepis
printf 'openapi: 3.0.3\ninfo: {title: A, version: "1"}\npaths:\n  /a:\n    get:\n      responses: {"200": {description: OK}}\n' > api.yaml
echo 'extends: spectral:oas' > zalecane.yaml
echo 'extends: [[spectral:oas, all]]' > wszystkie.yaml
echo "zalecane $(spectral lint -q -f text -r zalecane.yaml api.yaml | wc -l)"
echo "wszystkie $(spectral lint -q -f text -r wszystkie.yaml api.yaml | wc -l)"
spectral lint -q -r wszystkie.yaml -F warn api.yaml > /dev/null || echo "warn kod=$?"
# oczekiwane: zalecane 5
# oczekiwane: wszystkie 8
# oczekiwane: warn kod=1
```

`all` dokłada reguły opcjonalne (`openapi-tags`, `info-license`, `license-url`) — używaj go w audycie
przed publikacją, `recommended` w codziennej pracy. `-F warn` robi z ostrzeżeń kontrolę.

### Reguły firmowe z funkcją JS

```bash przepis
cat > api.yaml <<'E'
openapi: 3.0.3
info: {title: Sklep, version: 1.0.0}
paths:
  /zamówienia:
    get:
      operationId: Lista_Zamowien
      responses: {'200': {description: OK}}
E
cp "$SKILL_DIR/assets/spectral-danaco.yaml" .spectral.yaml
cp -r "$SKILL_DIR/assets/functions" .
spectral lint -q -f text api.yaml | grep -o 'error [a-z-]* .*' || true
# oczekiwane: error sciezki-ascii "Ścieżka „/zamówienia” zawiera polskie znaki
# oczekiwane: error operation-id-camel "operationId „Lista_Zamowien” nie jest camelCase"
```

Funkcje własne leżą w `functions/` obok rulesetu; reguła z funkcją potrzebuje `message: "{{error}}"`.
Składnia reguł, JSONPath i wyjątki dla jednej ścieżki — `references/wlasne-reguly.md`.

### Raport JSON i JUnit

```bash przepis
printf 'openapi: 3.0.3\ninfo: {title: A, version: "1"}\npaths: {}\n' > api.yaml
echo 'extends: spectral:oas' > .spectral.yaml
spectral lint -q -f json -o wynik.json api.yaml || true
python3 -c "import json; print(sorted({r['code'] for r in json.load(open('wynik.json'))}))"
spectral lint -q -f junit -o wynik.xml api.yaml || true
grep -o '<testsuites' wynik.xml
# oczekiwane: info-contact
# oczekiwane: <testsuites
```

W JSON pole `severity` to liczba: 0 error, 1 warn, 2 info, 3 hint. Kilka raportów z jednego przebiegu:
`-f json -f junit --output.json wynik.json --output.junit wynik.xml`. Formaty: `stylish`, `text`, `json`,
`junit`, `sarif`, `github-actions`, `gitlab`, `code-climate`, `teamcity`, `html`, `markdown`, `pretty`.

## Pułapki

- **Kod 2 to nie „czysto”** — to brak rulesetu albo pliku; w kontroli odróżniaj go od 0 i 1.
- **`.spectral.yaml` wyszukiwany jest w bieżącym katalogu**, nie obok lintowanego pliku.
- **AsyncAPI** wymaga osobnego rulesetu `extends: spectral:asyncapi`; reguły OAS go nie sprawdzą.
- **`$ref` do zewnętrznych URL** wymaga sieci; lokalne pliki rozwiązuje bez niej i zgłasza błędy z obu.
- **JSONPath, który niczego nie trafia, milczy** — sprawdzaj nową regułę na dokumencie, który ją łamie.

## Kiedy nie spectral

- działające API (kody odpowiedzi, kształt danych) — `schemathesis`;
- generowanie klientów i serwerów — `openapi-generator`, `kiota`; różnice wersji OpenAPI — `oasdiff`;
- sama składnia YAML — `yamllint`; dokument względem JSON Schema — `jsonschema`.

## Pliki paczki

- `assets/spectral-danaco.yaml` — ruleset firmowy (zalecane reguły OAS, camelCase `operationId`, opis
  operacji, ścieżki ASCII); kopiuj jako `.spectral.yaml` projektu.
- `assets/functions/bezPolskichZnakowWSciezkach.js` — funkcja własna do rulesetu; kopiuj do `functions/`.
- `references/wlasne-reguly.md` — budowa reguł, funkcje wbudowane, JSONPath, poziomy, `overrides`,
  łączenie rulesetów; czytaj przy pisaniu reguł firmowych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spectral` · danaco-id-0885 · plik `SKILL.md`

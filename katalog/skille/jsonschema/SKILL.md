---
name: jsonschema
description: "Sprawdza dokumenty JSON względem schematu JSON Schema (2020-12, 2019-09, draft-07 i starsze) poleceniem jsonschema 4.25 i biblioteką jsonschema 4.26: ścieżka błędu ($.pozycje[0].ilosc), złamana reguła, kod wyjścia 0/1, stdin, wiele plików, $ref do plików lokalnych, a skryptem paczki także formaty (email, date-time, uri) i pliki JSON Lines. Używaj zawsze, gdy pada „sprawdź JSON względem schematu”, „JSON Schema”, „walidacja konfiguracji albo odpowiedzi API”, „który element łamie schemat”, „waliduj plik JSONL”, „schemat JSON w CI”, także dla YAML po konwersji yq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jsonschema), skrypt paczki przez python-notatniki; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0758
  program: jsonschema
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.25.1"
---

# jsonschema — walidacja JSON względem schematu

Polecenie `jsonschema` to wiersz poleceń biblioteki Pythona `jsonschema`. Sprawdza najpierw sam
schemat (metaschematem), potem dokumenty, i wypisuje każde naruszenie. Autorzy oznaczyli CLI jako
wycofywane (ostrzeżenie `DeprecationWarning` przy każdym starcie), ale działa; następca
`check-jsonschema` nie jest zainstalowany.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `bin/jsonschema` → dowiązanie do `bezpieczenstwo/semgrep/srodowisko/bin/jsonschema` |
| wersja | jsonschema 4.25.1 (CLI); biblioteka 4.26.0 w `python-notatniki` i `python-analiza` |
| formaty | CLI ich **nie sprawdza**; biblioteka w `python-notatniki` zna 19 formatów, w `python-analiza` 8 |
| strumienie | błędy walidacji, parsowania i ostrzeżenie idą na stderr; kod 1 przy każdym problemie |

Ostrzeżenie o wycofaniu wycisza `PYTHONWARNINGS=ignore::DeprecationWarning` — wtedy stderr zawiera
tylko błędy. Ustaw je w przepisach i skryptach.

## Przepisy

### Czytelne błędy: ścieżka, reguła, komunikat

```bash przepis
export PYTHONWARNINGS=ignore::DeprecationWarning
cat > zamowienie.schema.json <<'E'
{"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object",
 "required": ["numer", "nip"], "additionalProperties": false,
 "properties": {"numer": {"type": "string", "pattern": "^ZAM/[0-9]{4}$"},
                "nip": {"type": "string", "pattern": "^[0-9]{10}$"},
                "ilosc": {"type": "integer", "minimum": 1}}}
E
echo '{"numer": "ZAM-1", "nip": "12", "ilosc": 0, "uwagi": 1}' > zle.json
jsonschema -i zle.json -F $'{error.json_path}\t{error.validator}\t{error.message}\n' zamowienie.schema.json 2>&1 || echo "kod=$?"
# oczekiwane: $.nip	pattern	'12' does not match '^[0-9]{10}$'
# oczekiwane: $.ilosc	minimum	0 is less than the minimum of 1
# oczekiwane: additionalProperties
# oczekiwane: kod=1
```

Domyślny format wypisuje wartość zamiast ścieżki (`12: '12' does not match …`), więc zawsze używaj
`-F`. Pola: `{error.json_path}`, `{error.validator}`, `{error.message}`, `{error.instance}`. Wzór
w `$'…\n'` — bez tego `\n` trafi dosłownie i błędy skleją się w jeden wiersz.

### Stdin, wiele plików i rodzaj problemu

```bash przepis
export PYTHONWARNINGS=ignore::DeprecationWarning
echo '{"type": "object", "required": ["id"]}' > s.json
echo '{"id": 1}' | jsonschema s.json && echo "stdin zgodny"
echo '{"id": 1}' > a.json; echo '{}' > b.json; echo '{"id":' > c.json
for f in a.json b.json c.json nie-ma.json; do
  jsonschema -i "$f" -F "$f"$'\t{error.json_path}\t{error.message}\n' s.json 2>&1 || true
done
# oczekiwane: stdin zgodny
# oczekiwane: b.json	$	'id' is a required property
# oczekiwane: Failed to parse 'c.json'
# oczekiwane: 'nie-ma.json' does not exist.
```

Uszkodzony JSON, brak pliku i błąd danych mają ten sam kod 1 — w skrypcie rozróżniaj po treści
(`Failed to parse`, `does not exist`). `-i` można powtarzać; `-o pretty` dopisuje nazwę pliku w
nagłówku `===[ValidationError]===(plik)===`, ale przy błędzie na poziomie głównym cytuje cały schemat.

### $ref do plików w katalogu schematów

```bash przepis
export PYTHONWARNINGS=ignore::DeprecationWarning
mkdir schematy
echo '{"type": "object", "properties": {"kod": {"type": "string", "pattern": "^[0-9]{2}-[0-9]{3}$"}}}' > schematy/adres.schema.json
echo '{"type": "object", "properties": {"adres": {"$ref": "adres.schema.json"}}}' > schematy/klient.schema.json
echo '{"adres": {"kod": "90001"}}' > klient.json
jsonschema --base-uri "file://$PWD/schematy/" -i klient.json -F $'{error.json_path}\t{error.message}\n' schematy/klient.schema.json 2>&1 || true
# oczekiwane: $.adres.kod	'90001' does not match '^[0-9]{2}-[0-9]{3}$'
```

Bez `--base-uri` — ślad stosu z `Unresolvable: adres.schema.json`. Bez ukośnika na końcu adres liczy
się od katalogu nadrzędnego. Schemat z `$id` w domenie `https://` sprawia, że CLI pobiera odwołania
z sieci — wtedy użyj skryptu paczki, który rejestruje pliki lokalnie.

### Formaty i JSON Lines skryptem paczki

```bash przepis
echo '{"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "properties": {"email": {"type": "string", "format": "email"}, "kiedy": {"type": "string", "format": "date-time"}}}' > s.json
printf '{"email": "a@b.pl", "kiedy": "2026-10-10T12:00:00Z"}\n{"email": "zly", "kiedy": "wczoraj"}\n{"email":\n' > dane.jsonl
python-notatniki "$SKILL_DIR/scripts/waliduj-jsonl.py" s.json dane.jsonl 2>&1 || echo "kod=$?"
# oczekiwane: dane.jsonl:2: $.email: 'zly' is not a 'email'
# oczekiwane: dane.jsonl:2: $.kiedy: 'wczoraj' is not a 'date-time'
# oczekiwane: dane.jsonl:3: niepoprawny JSON
# oczekiwane: błędów: 3
```

Ten sam dokument przez CLI przechodzi z kodem 0 — CLI nie sprawdza `format`. Skrypt tworzy walidator
raz (tysiące rekordów w ułamku sekundy zamiast startu Pythona na rekord), rejestruje wszystkie pliki
`*.json` z katalogu schematu pod `$id` albo nazwą pliku (bez sieci) i przyjmuje też zwykły plik `.json`.

## Typowe zadania

| Zadanie | Wywołanie |
|---|---|
| YAML względem schematu | `yq -o=json usluga.yaml \| jsonschema -F … schemat.json` |
| tylko składnia JSON | `jq empty plik.json` |
| wymuszenie wersji schematu bez `$schema` | `-V Draft7Validator` (pełna nazwa klasy; `draft7` daje `AttributeError`) |
| odpowiedź API | `curl -s URL \| jsonschema schemat.json` |
| szkic schematu z przykładu, typy TS | `quicktype` |

## Pułapki

- **Brak `$schema`** = 2020-12; schemat pisany pod draft-07 (`items` jako krotka, brak `prefixItems`)
  daje wtedy inne wyniki — wpisuj `$schema` jawnie.
- **Schemat sprawdzany jest pojedynczo** — po poprawieniu błędu schematu może wyjść następny.
- **Wzorce**: `\d` obejmuje cyfry Unicode, wzorzec bez `^…$` szuka fragmentu; pisz `^[0-9]{10}$`.
- **Bez `additionalProperties: false`** literówka w nazwie pola przechodzi jako dodatkowe pole.
- **CLI pochodzi ze środowiska semgrep** — aktualizacja semgrep może zmienić jego wersję; w skryptach
  długowiecznych używaj biblioteki z `python-notatniki`.
- **Systemowy `python3`** nie ma biblioteki (`ModuleNotFoundError`).

## Kiedy nie jsonschema

- przekształcenia i wyciąganie danych z JSON — `jq`; YAML i TOML — `yq` (sam nie waliduje);
- testy API z OpenAPI (błędy 500, niezgodne odpowiedzi) — `schemathesis`; lint OpenAPI — `spectral`;
- klienci i serwery z OpenAPI — `openapi-generator`, `kiota`; schemat i typy z przykładu — `quicktype`.

## Pliki paczki

- `scripts/waliduj-jsonl.py` — walidacja JSON Lines albo pliku JSON biblioteką z formatami i lokalnym
  `$ref`; uruchamiaj `python-notatniki …/waliduj-jsonl.py SCHEMAT DANE [--bez-formatow]`.
- `references/biblioteka-i-specyfikacja.md` — formaty w środowiskach, `oneOf` i `best_match`, różnice
  wersji `$schema`, reguły przepuszczające złe dane, testy pytest; czytaj przy pracy z biblioteką.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jsonschema` · danaco-id-0758 · plik `SKILL.md`

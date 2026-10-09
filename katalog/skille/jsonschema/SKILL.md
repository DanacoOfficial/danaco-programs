---
name: jsonschema
description: "Wiersz poleceń i biblioteka Pythona `jsonschema` 4.25/4.26 na serwerze Danaco — sprawdzanie dokumentów JSON (pliki, stdin, JSONL, YAML po konwersji yq) względem schematu JSON Schema (2020-12, 2019-09, draft-07 i starsze) z dokładną ścieżką błędu ($.pozycje[0].ilosc) i regułą, która zawiodła. CLI jest oznaczone przez autorów jako wycofywane (DeprecationWarning, następca check-jsonschema nie jest zainstalowany), ale działa; do masowej walidacji, formatów (email, date, date-time, uri) i $ref bez sieci służy biblioteka w środowiskach python-analiza, python-notatniki i semgrep. Sięgaj po ten skill przy „sprawdź JSON względem schematu”, „walidacja konfiguracji albo odpowiedzi API”, „który element łamie schemat”, „napisz schemat JSON”, „testy przykładów JSON w CI”."
---

# jsonschema — walidacja JSON względem schematu

Polecenie `jsonschema` to wiersz poleceń biblioteki Pythona `jsonschema` 4.25.1, zainstalowany przy okazji
środowiska `semgrep`. Na serwerze jest też biblioteka w wersji 4.26.0 w środowiskach ogólnego przeznaczenia
(`python-analiza`, `python-notatniki`) — to ona obsługuje zadania, których CLI nie potrafi: formaty, masową
walidację, odwołania `$ref` bez sieci i najtrafniejszy błąd przy `oneOf`.

## 1. Do czego służy i kiedy go używać

- **Bramka przed przetwarzaniem**: konfiguracja, dane wejściowe, odpowiedź API albo plik wygenerowany przez
  skrypt są sprawdzane, zanim trafią dalej — kod wyjścia 0/1 i lista naruszeń ze ścieżką.
- **Diagnoza**: który element dokumentu i która reguła (`required`, `pattern`, `minimum`, `enum`,
  `additionalProperties`…) zawiodły (przepis 2).
- **Kontrakt danych w projekcie**: schemat w repozytorium, przykłady w testach pytest uruchamianych przez `bramka`
  (przepis 17), typy TypeScript generowane z tego samego schematu (`quicktype`, przepis 15).
- **Rejestry i katalogi w JSON**: np. rejestr programów serwera — 15 plików, 1199 wpisów w 0,32 s (przepis 12).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Narzędzie |
|---|---|
| Tylko poprawność składni JSON, bez schematu | `jq empty plik.json` albo `python3 -m json.tool plik.json >/dev/null` |
| Wyciągnięcie i przekształcenie danych | `jq` (skill `jq`) |
| Dokument w YAML/TOML | `yq -o=json` → `jsonschema` (przepis 11); samo `yq` nie waliduje |
| Schemat z przykładowego JSON, typy TS/Python/Go ze schematu | `quicktype` (przepisy 14–15) |
| Schemat z modelu w kodzie Pythona | `pydantic` w `python-analiza` (przepis 16) |
| Testy API wygenerowane z OpenAPI (błędy 500, niezgodność odpowiedzi) | `schemathesis` 4.28.0 (skill `python-jakosc`) |
| Klient/serwer z OpenAPI | skill `openapi-generator` |
| Raporty JUnit/SARIF z walidacji, schematy z SchemaStore | `check-jsonschema` — **nie jest zainstalowany** |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `jsonschema` → `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/jsonschema` (skrypt Pythona 3.13) |
| Wersja | `jsonschema --version` → `4.25.1`; obok `referencing` 0.37.0, `jsonschema-specifications` 2025.9.1 |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, wpis `jsonschema` (dział `kod`) |
| Biblioteka 4.26.0 + `pydantic` 2.13.5 | `python-analiza` → `/danaco-nexus/danaco-programs/kod/python-analiza/srodowisko/bin/python` |
| Biblioteka 4.26.0 + pakiety formatów + `fastjsonschema` 2.22.2 | `python-notatniki` → `/danaco-nexus/danaco-programs/kod/python-notatniki/srodowisko/bin/python` |
| Biblioteka 4.25.1 | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python` |
| Systemowy `python3` | **nie ma** `jsonschema` (`ModuleNotFoundError`) |
| Próbki skilla | `/danaco-nexus/danaco-programs/katalog/skille/jsonschema/proby/`: `schemat.json` (draft-07: `nazwa`, `wiek`), `dobry.json`, `zly.json`, `uszkodzony.json` |

Formaty sprawdzane z `FORMAT_CHECKER` (zależą od pakietów w środowisku):

| Środowisko | Formaty |
|---|---|
| semgrep, python-analiza (8) | `date`, `email`, `idn-email`, `idn-hostname`, `ipv4`, `ipv6`, `regex`, `uuid` |
| python-notatniki (19) | powyższe oraz `date-time`, `time`, `duration`, `hostname`, `uri`, `uri-reference`, `iri`, `iri-reference`, `uri-template`, `json-pointer`, `relative-json-pointer` |

Format spoza listy środowiska przechodzi bez sprawdzenia — nie ma żadnego ostrzeżenia.

## 3. Pliki tymczasowe i pamięć podręczna

- CLI i biblioteka niczego nie zapisują i nie mają pamięci podręcznej. Pliki prób, schematy robocze i dane
  testowe trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), docelowe schematy — w repozytorium projektu.
- Wyjątek sieciowy: schemat z `$id` w domenie `https://…` i względnym `$ref` sprawia, że CLI pobiera odwołany
  plik z internetu (przepis 8) — bez pamięci podręcznej, przy każdym uruchomieniu.
- Środowisko testów projektu (`.venv` przez `uv`) powstaje w katalogu projektu; pakiety `uv` bierze
  z `UV_CACHE_DIR=/danaco-nexus/danaco-cache/uv`, więc `--offline` działa dla pakietów już pobranych (przepis 17).

## 4. Opcje, strumienie i kody wyjścia

| Opcja | Działanie |
|---|---|
| `SCHEMAT` (pozycyjny) | plik schematu; najpierw sprawdzany względem metaschematu |
| `-i, --instance PLIK` | dokument do sprawdzenia, można powtarzać; bez `-i` — jeden dokument ze stdin |
| `-o, --output plain\|pretty` | `plain` (domyślny): linia na błąd; `pretty`: blok z nagłówkiem `===[ValidationError]===(plik)===` |
| `-F, --error-format WZÓR` | wzór `str.format` z obiektem `error`, tylko dla `plain`; znaki sterujące przez `$'…\n'` |
| `-V, --validator KLASA` | wymusza wersję: `Draft7Validator` albo `jsonschema.Draft7Validator`; `draft7` → `AttributeError` |
| `--base-uri URI` | podstawa dla względnych `$ref` w schemacie bez `$id`; **z ukośnikiem na końcu** |

Pola do `-F`: `{error.json_path}` (`$.pozycje[0].ilosc`), `{error.validator}` (nazwa reguły), `{error.message}`,
`{error.instance}`; `{error.schema_path}` i `{error.path}` wypisują się jako `deque([...])` — mało czytelne.

- **Strumienie**: błędy walidacji, błędy parsowania i ostrzeżenie `DeprecationWarning` idą na **stderr**; stdout
  jest pusty w `plain`, a w `pretty` dostaje `===[SUCCESS]===(plik)===` dla poprawnych plików.
- **Kody wyjścia**: 0 — wszystko zgodne; 1 — błąd walidacji, uszkodzony JSON, brak pliku albo błędny schemat.
  Rodzaj problemu rozpoznasz tylko po treści (`Failed to parse`, `does not exist`, `===[SchemaError]===`).
- **Ostrzeżenie o wycofaniu** wyłącza `PYTHONWARNINGS=ignore::DeprecationWarning` — wtedy stderr zawiera
  wyłącznie błędy.

## 5. Przepisy krok po kroku

Próby z 29.09.2026 w `$TMPDIR/skille-B/jsonschema`; schemat `schematy/zamowienie.schema.json` (2020-12):
`numer` z wzorcem `^ZAM/[0-9]{4}/[0-9]{5}$`, `klient` (`nazwa`, `nip` — 10 cyfr, `email`, `kod_pocztowy`),
`pozycje` (co najmniej jedna; `ilosc` ≥ 1, `cena` > 0, `vat` z `[0, 5, 8, 23]`), `data` (`format: date`),
`additionalProperties: false`. W przepisach zakładam `export PYTHONWARNINGS=ignore::DeprecationWarning`.

### Przepis 1. Sprawdzenie pliku i kod wyjścia

```bash
jsonschema -i dane/dobre.json schematy/zamowienie.schema.json; echo "exit=$?"      # exit=0, brak wyjścia
jsonschema -i dane/zle.json schematy/zamowienie.schema.json 2>&1 >/dev/null | head -3
```

Dla błędnego dokumentu (8 naruszeń) domyślny format `plain` wypisuje **wartość**, a nie ścieżkę:
`ZAM-2026-42: 'ZAM-2026-42' does not match '^ZAM/[0-9]{4}/[0-9]{5}$'`, a przy obiekcie — cały słownik w zapisie
Pythona. Dla `'' should be non-empty` nie wiadomo, którego pola dotyczy. Dlatego w praktyce zawsze `-F` (przepis 2).

### Przepis 2. Czytelne błędy: ścieżka, reguła, komunikat

```bash
jsonschema -i dane/zle.json -F $'{error.json_path}\t{error.validator}\t{error.message}\n' schematy/zamowienie.schema.json
```

```
$	additionalProperties	Additional properties are not allowed ('uwagi' was unexpected)
$.numer	pattern	'ZAM-2026-42' does not match '^ZAM/[0-9]{4}/[0-9]{5}$'
$.klient.nazwa	minLength	'' should be non-empty
$.klient.nip	pattern	'526-025-02-74' does not match '^[0-9]{10}$'
$.pozycje[0].ilosc	minimum	0 is less than the minimum of 1
$.pozycje[0].vat	enum	22 is not one of [0, 5, 8, 23]
$.pozycje[1]	required	'ilosc' is a required property
$.pozycje[1].cena	exclusiveMinimum	-5 is less than or equal to the minimum of 0
```

Wynik jest rozdzielony tabulatorami — nadaje się do `sort`, `cut`, `awk` albo do raportu. Bez `$'…'` powłoka
przekaże dosłowne `\n` i wszystkie błędy skleją się w jedną linię.

### Przepis 3. Wiele plików naraz

```bash
jsonschema -i dane/dobre.json -i dane/zle.json -o pretty schematy/zamowienie.schema.json   # nagłówek z nazwą pliku
for f in dane/*.json; do
  jsonschema -i "$f" -F "$f"$'\t{error.json_path}\t{error.message}\n' schematy/zamowienie.schema.json 2>&1
done
```

`pretty` podaje nazwę pliku w nagłówku każdego błędu, ale przy błędzie na poziomie głównym cytuje cały schemat
(dziesiątki linii). Pętla z nazwą pliku w `-F` daje zwarte linie `dane/zle.json	$.numer	…`. Nazwa pliku z nawiasami
klamrowymi zepsułaby wzór `str.format` — takie pliki przemianuj albo użyj biblioteki (przepis 9). Każde
wywołanie to osobny start Pythona (~0,15 s), więc pętla nadaje się do dziesiątek plików, nie tysięcy.

### Przepis 4. Stdin i potoki

```bash
jq -c '.pozycje[0].ilosc = 5' dane/dobre.json | jsonschema schematy/zamowienie.schema.json && echo zgodne
curl -s https://api.przyklad/zamowienie/42 | jsonschema schematy/zamowienie.schema.json   # ten sam wzorzec dla API
```

Bez `-i` narzędzie czyta dokładnie jeden dokument ze stdin. Ucięty JSON daje
`Failed to parse <stdin>: Expecting property name enclosed in double quotes: line 1 column 28 (char 27)`,
plik — `Failed to parse 'dane/uciety.json': …`, brak pliku — `'dane/nie-ma.json' does not exist.`; wszystkie z kodem 1.
W skrypcie odróżnij je po początku komunikatu, bo naprawa jest inna (składnia albo ścieżka zamiast danych).

### Przepis 5. Wersja specyfikacji: `$schema` zmienia znaczenie słów kluczowych

Schemat z `prefixItems` (krotka dwóch liczb), `items: false` i `dependentRequired: {"faktura": ["nip"]}`,
dokument `{"punkt": ["52.2", 21.0, 7], "faktura": true}`:

| `$schema` | Wynik |
|---|---|
| `https://json-schema.org/draft/2020-12/schema` | `$.punkt[0]` type, `$.punkt` items (`found 1 extra: 7`), `$` dependentRequired (`'nip' is a dependency of 'faktura'`) |
| `http://json-schema.org/draft-07/schema#` | `prefixItems` i `dependentRequired` ignorowane; `items: false` odrzuca **każdy** element: `False schema does not allow '52.2'`, `21.0`, `7` |
| brak | jak 2020-12 (domyślny walidator to `Draft202012Validator`) |

Zawsze wpisuj `$schema` jawnie. `-V Draft7Validator` wymusza wersję niezależnie od `$schema` — przydatne przy
schematach pisanych pod draft-07 bez nagłówka.

### Przepis 6. Formaty (`email`, `date`, `date-time`, `uri`)

```bash
jq '.klient.email = "to-nie-email" | .data = "2026-13-45"' dane/dobre.json > dane/zly-format.json
jsonschema -i dane/zly-format.json schematy/zamowienie.schema.json; echo "exit=$?"     # exit=0 — CLI nie sprawdza formatów
```

```python
# formaty.py — python-notatniki formaty.py
from jsonschema import Draft202012Validator
schema = {"type": "object", "properties": {"email": {"format": "email"}, "data": {"format": "date"},
          "kiedy": {"format": "date-time"}, "ip": {"format": "ipv4"}, "strona": {"format": "uri"}}}
doc = {"email": "to-nie-email", "data": "2026-13-45", "kiedy": "wczoraj", "ip": "300.1.1.1", "strona": "nie uri"}
v = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
for e in v.iter_errors(doc):
    print(e.json_path, "-", e.message)
```

Bez `format_checker` — 0 błędów. Z nim w `python-notatniki` wykryte są wszystkie pięć (`'wczoraj' is not a 'date-time'`,
`'nie uri' is not a 'uri'`…), a w środowisku semgrep i `python-analiza` tylko `email`, `date` i `ipv4` —
`date-time` i `uri` przechodzą, bo brakuje pakietów `rfc3339-validator` i `rfc3986-validator` (w `python-notatniki`
są oba). Sprawdzenie `email` jest
powierzchowne — `is_email` w bibliotece sprawdza tylko obecność `@`; prawdziwą weryfikację adresu robi się wysyłką.

### Przepis 7. Błędny schemat

```bash
echo '{"ilosc": 5}' | jsonschema -F $'{error.json_path}\t{error.message}\n' schematy/zly-schemat.json
# $.properties.ilosc.type	'integr' is not valid under any of the given schemas
```

Przed walidacją dokumentu CLI sprawdza schemat metaschematem; w `pretty` nagłówek to `===[SchemaError]===`.
Zgłaszany jest **jeden** błąd schematu naraz — po poprawieniu `integr` wyszedł następny:
`$.properties.ilosc.minimum	'1' is not of type 'number'`. W bibliotece: `Draft202012Validator.check_schema(schemat)`
(rzuca `SchemaError`) — w testach projektu jako osobny test (przepis 17).

### Przepis 8. `$ref` do innych plików

Schemat `klient.schema.json` odwołuje się do `{"$ref": "adres.schema.json"}` w tym samym katalogu.

```bash
jsonschema -i dane/klient.json schematy/klient.schema.json                                  # Unresolvable: adres.schema.json
jsonschema --base-uri "file://$PWD/schematy/" -F $'{error.json_path}\t{error.message}\n' \
  -i dane/klient.json schematy/klient.schema.json          # $.adres.kod	'90001' does not match '^[0-9]{2}-[0-9]{3}$'
```

Bez `--base-uri` — ślad stosu Pythona z `Unresolvable`. Bez końcowego ukośnika (`…/schematy`) adres liczy się od
katalogu nadrzędnego: `No such file or directory: …/jsonschema/adres.schema.json`. Gdy schemat ma `$id`
w domenie `https://`, opcja jest pomijana i CLI próbuje pobrać `https://…/adres.schema.json` z sieci
(`NameResolutionError` dla nieistniejącej domeny). Rozwiązanie bez sieci — rejestr zasobów w bibliotece (przepis 9).

### Przepis 9. Skrypt dla JSONL i dużych zbiorów

```python
"""waliduj_jsonl.py SCHEMAT.json DANE.jsonl — każda linia to dokument; $ref po $id albo po nazwie pliku (bez sieci)."""
import json
import sys
from pathlib import Path

from jsonschema.validators import validator_for
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

schemat_plik, dane = Path(sys.argv[1]), Path(sys.argv[2])
schemat = json.loads(schemat_plik.read_text(encoding="utf-8"))
zasoby = []
for p in schemat_plik.parent.glob("*.json"):
    tresc = json.loads(p.read_text(encoding="utf-8"))
    zasob = Resource.from_contents(tresc, default_specification=DRAFT202012)
    zasoby.append((tresc.get("$id", p.name), zasob))
Walidator = validator_for(schemat)
Walidator.check_schema(schemat)
w = Walidator(schemat, registry=Registry().with_resources(zasoby), format_checker=Walidator.FORMAT_CHECKER)
bledy = 0
with dane.open(encoding="utf-8") as f:
    for nr, linia in enumerate(f, 1):
        if not linia.strip():
            continue
        try:
            doc = json.loads(linia.rstrip("\n"))
        except json.JSONDecodeError as e:
            print(f"{dane}:{nr}: niepoprawny JSON: {e.msg} (kolumna {e.colno})")
            bledy += 1
            continue
        for e in w.iter_errors(doc):
            print(f"{dane}:{nr}: {e.json_path}: {e.message}")
            bledy += 1
print(f"błędów: {bledy}", file=sys.stderr)
sys.exit(1 if bledy else 0)
```

Wynik na 10 000 linii (4 błędne kody pocztowe, 1 ucięta linia): `dane/klienci.jsonl:2501: $.adres.kod: '00000' does not
match …`, `dane/klienci.jsonl:4243: niepoprawny JSON: Expecting ',' delimiter (kolumna 19)`, `błędów: 5`, kod 1,
**0,38 s** i 30 MB RAM. Ta sama praca przez CLI w pętli: 200 linii w 40,9 s. Działa też ze schematami z `$id`
(rejestracja pod `$id`) — bez sieci. Dwie pułapki z prób: `Resource.from_contents` na schemacie bez `$schema`
rzuca `CannotDetermineSpecification` (stąd `default_specification`); bez `rstrip` numer kolumny w błędzie JSON
wskazuje początek następnej linii.

### Przepis 10. `oneOf`/`anyOf`: który wariant i dlaczego

Schemat płatności: `oneOf` z wariantem `przelew` (`iban` `^PL[0-9]{26}$`) i `karta` (`token` ≥ 16 znaków);
dokument `{"rodzaj": "przelew", "iban": "PL123"}`. CLI mówi tylko
`$	{...} is not valid under any of the given schemas`. Biblioteka:

```python
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match
v = Draft202012Validator(schema)
e = best_match(v.iter_errors(doc))
print(e.json_path, e.message)                     # $.iban 'PL123' does not match '^PL[0-9]{26}$'
for top in v.iter_errors(doc):
    for sub in top.context:                       # błędy każdego wariantu
        print(sub.schema_path[0], sub.json_path, sub.message)
```

Warianty: 0 (przelew) — `$.iban` pattern; 1 (karta) — `$.rodzaj 'karta' was expected` i `'token' is a required property`.
Stały wyróżnik (`"rodzaj": {"const": …}`) w każdym wariancie sprawia, że `best_match` trafia w dobry wariant.

### Przepis 11. Konfiguracja YAML

```bash
yq -o=json dane/usluga.yaml | jsonschema -F $'{error.json_path}\t{error.message}\n' schematy/usluga.schema.json
```

Plik `wersja: 1.10`, `wlaczony: yes`, `data_startu: 2026-09-29`, `kod_pocztowy: 00-001` przez `yq` v4.53.6 dał
`{"wersja":1.10,"wlaczony":"yes","data_startu":"2026-09-29","kod_pocztowy":"00-001"}` i dwa błędy:
`$.wersja	1.1 is not of type 'string'` oraz `$.wlaczony	'yes' is not of type 'boolean'`. `yq` stosuje YAML 1.2:
`yes` zostaje tekstem, a `1.10` staje się liczbą 1.1. Schemat wyłapuje oba przypadki, zanim usługa wczyta błędną
wersję — w YAML wersje pisz w cudzysłowie, a logiczne jako `true`/`false`.

### Przepis 12. Walidacja rejestru programów serwera

Schemat `rejestr.schema.json` (2020-12): obiekt `{dzial, narzedzia}`, każdy wpis w `$defs/wpis` z wymaganymi
`polecenie`, `sciezka` (`^/`), `dzial`, `do_czego`, `kiedy_uzywac` (tablica ≥ 1), `wywolanie`, `proba`,
`status` (`enum: ["dziala", "nie-dziala"]`), `zweryfikowano` (`^[0-9]{4}-[0-9]{2}-[0-9]{2}$`), polami opcjonalnymi
(`skill`, `wersja`, `kiedy_NIE_uzywac`, `zaleznosci`, `obowiazkowy_dla`, `w_bramce`, `w_audycie`, `wejscie`,
`wyjscie`) i `additionalProperties: false`.

```bash
R=/danaco-nexus/danaco-programs/katalog/rejestr
jsonschema $(for f in $R/*.json; do printf -- '-i %s ' "$f"; done) \
  -F $'{error.json_path}\t{error.message}\n' rejestr.schema.json; echo "exit=$?"           # exit=0, 0,32 s
jq '.narzedzia[3].status = "działa" | del(.narzedzia[7].proba)' $R/web.json | \
  jsonschema -F $'{error.json_path}\t{error.message}\n' rejestr.schema.json
# $.narzedzia[3].status	'działa' is not one of ['dziala', 'nie-dziala']
# $.narzedzia[7]	'proba' is a required property
```

Wszystkie 15 plików (1199 wpisów) jest zgodnych; kopia z wprowadzonymi błędami (także data `29.09.2026`
i `kiedy_uzywac` jako tekst) dała cztery trafne komunikaty. Rejestr tylko czytaj — zmiany w nim należą do
właściciela katalogu.

### Przepis 13. Subtelności reguł, które przepuszczają złe dane

Sprawdzone przez CLI na schemacie z `integer`, `pattern` i `maxLength`:

| Dane | Reguła | Wynik |
|---|---|---|
| `1.0` | `"type": "integer"` | przechodzi (liczba z zerową częścią ułamkową to liczba całkowita); `1.5` — błąd |
| `"٠٠-١٢٣"` (cyfry arabskie) | `"pattern": "^\\d{2}-\\d{3}$"` | przechodzi — `\d` w Pythonie obejmuje cyfry Unicode; pisz `[0-9]` |
| `"abc123def"` | `"pattern": "[0-9]+"` | przechodzi — wzorzec nie jest zakotwiczony; pisz `^…$` |
| `"łóż"` | `"maxLength": 3` | przechodzi — długość liczona w znakach Unicode, nie w bajtach |

Brak `additionalProperties: false` przepuszcza literówki w nazwach pól (`"ilośc"` zamiast `"ilosc"` jest po prostu
dodatkowym polem, a brak `ilosc` zgłosi dopiero `required`).

### Przepis 14. Szkic schematu z przykładu (`quicktype`)

```bash
quicktype -l schema --top-level Zamowienie dane/dobre.json -o schematy/z-przykladu.json
jq -c '.definitions.Zamowienie | {required, additionalProperties}' schematy/z-przykladu.json
```

Wynik (0,3 s): schemat draft-06 z `definitions` `Klient`, `Pozycje`, `Zamowienie`, wszystkie pola z przykładu
wymagane (także opcjonalne `data`, `email`, `kod_pocztowy`, `vat`), `additionalProperties: false`, rozpoznany
`format: date`, ale `nip` jako zwykły `string` bez wzorca. Po walidacji `zle.json` padło m.in. `$.klient 'email' is a
required property` — to skutek zbyt ścisłego szkicu. Traktuj wynik jako punkt wyjścia: popraw `required`, dopisz
wzorce, zakresy i `$schema` 2020-12.

### Przepis 15. Typy TypeScript ze schematu

```bash
quicktype -s schema schematy/zamowienie.schema.json -l ts --just-types --top-level Zamowienie
```

Wynik: `interface Zamowienie { data?: Date; klient: Klient; numer: string; pozycje: [Pozycje, ...Pozycje[]]; }` —
`minItems: 1` stało się krotką niepustą, pola spoza `required` są opcjonalne, obiekty bez `additionalProperties: false`
dostają `[property: string]: unknown`, a `enum` liczb zamienił się w `number | number`. Jeden schemat jest wtedy
źródłem walidacji na serwerze i typów w przeglądarce.

### Przepis 16. Schemat z modelu pydantic

```python
# model_pydantic.py — python-analiza model_pydantic.py
import json
from typing import Literal
from pydantic import BaseModel, Field

class Pozycja(BaseModel):
    nazwa: str
    ilosc: int = Field(ge=1)
    cena: float = Field(gt=0)
    vat: Literal[0, 5, 8, 23] = 23

class Zamowienie(BaseModel):
    numer: str = Field(pattern=r"^ZAM/[0-9]{4}/[0-9]{5}$")
    pozycje: list[Pozycja] = Field(min_length=1)

json.dump(Zamowienie.model_json_schema(), open("schematy/z-pydantic.json", "w", encoding="utf-8"), ensure_ascii=False)
```

Pydantic 2.13.5 tworzy schemat z `$defs` bez klucza `$schema` (walidator przyjmuje wtedy 2020-12); `vat` dostaje
`{"enum": [0, 5, 8, 23], "type": "integer", "default": 23}`. Dokument z `ilosc: 0` i `vat: 7` dał
`$.pozycje[0].ilosc	0 is less than the minimum of 1` i `$.pozycje[0].vat	7 is not one of [0, 5, 8, 23]`.
Schemat opublikowany z modelu pozwala sprawdzać dane u klienta API bez kodu Pythona.

### Przepis 17. Testy schematów w projekcie i `bramka`

```bash
cd projekt && uv venv -q .venv && uv pip install -q --offline --python .venv/bin/python jsonschema pytest
```

```python
# tests/test_schematy.py
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

KATALOG = Path(__file__).parent
SCHEMAT = json.loads((KATALOG.parent / "schematy" / "zamowienie.schema.json").read_text(encoding="utf-8"))

def test_schemat_jest_poprawny():
    Draft202012Validator.check_schema(SCHEMAT)

@pytest.mark.parametrize("plik", sorted(KATALOG.glob("zamowienie-*.json")), ids=lambda p: p.name)
def test_przyklady_zgodne_ze_schematem(plik):
    doc = json.loads(plik.read_text(encoding="utf-8"))
    v = Draft202012Validator(SCHEMAT, format_checker=Draft202012Validator.FORMAT_CHECKER)
    assert [f"{e.json_path}: {e.message}" for e in v.iter_errors(doc)] == []
```

`uv` zainstalował `jsonschema` 4.26.0 i `pytest` 9.1.1 z pamięci podręcznej w 0,7 s. `bramka` sama wybrała
`.venv/bin/python` projektu (jej własne środowisko ma `pytest`, ale nie ma `jsonschema`): `pytest: 3 testów,
0 nieudanych`, `ruff: cały projekt`, `WYNIK: OK`, 1,3 s. Pułapka: dodanie błędnego pliku `zamowienie-zly-format.json`
w trybie domyślnym dało nadal `OK` z `z cache 3` — bramka śledzi importy Pythona, nie pliki danych. Po zmianie
schematów albo przykładów uruchamiaj `bramka --pelna`: wtedy `NIEUDANY …[zamowienie-zly-format.json]` z listą
`$.klient.email: 'to-nie-email' is not a 'email'` i kod 1.

## 6. Integracja z innymi programami serwera

- **`jq`**: przygotowanie wariantów dokumentu do prób (`jq '.pole = …'`), wycięcie fragmentu do walidacji
  (`jq '.narzedzia[0]'`), sprawdzenie samej składni przed walidacją.
- **`yq`**: YAML/TOML → JSON w potoku (przepis 11).
- **`quicktype`**: szkic schematu z przykładu i typy TS/Python/Go ze schematu (przepisy 14–15).
- **`python-analiza`** (pydantic) i **`python-notatniki`** (formaty, `fastjsonschema`): walidacja w skryptach
  i notatnikach; wrappery w `/danaco-nexus/danaco-programs/bin` uruchamiają Pythona danego środowiska.
- **`bramka`**: testy przykładów i schematów jak zwykłe testy pytest projektu (przepis 17); `ruff` sprawdza skrypty.
- **`schemathesis`**: gdy schematy są częścią OpenAPI, testy właściwościowe API zamiast ręcznej walidacji odpowiedzi.
- **`semgrep`**: CLI mieszka w jego środowisku tylko jako zależność — aktualizacja semgrep może zmienić wersję
  albo usunąć polecenie; w skryptach długowiecznych wołaj bibliotekę z `python-analiza`.

## 7. Wydajność

| Pomiar (29.09.2026, load average ok. 65) | Wynik |
|---|---|
| start CLI, mały dokument (`hyperfine`, 15 przebiegów) | 153 ms ± 19 ms |
| CLI: 15 plików rejestru, 1199 wpisów | 0,32 s |
| CLI w pętli: 200 dokumentów JSONL | 40,9 s |
| biblioteka: 10 000 dokumentów JSONL z `$ref` i formatami | 0,38 s, 30 MB RAM |
| `quicktype` schemat z przykładu / typy TS | ok. 0,3 s |
| `bramka` na projekcie z trzema testami | 1,3 s |

Koszt CLI to start interpretera — przy więcej niż kilkudziesięciu dokumentach przejdź na skrypt (przepis 9),
który tworzy walidator raz i używa go dla wszystkich rekordów.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `DeprecationWarning: The jsonschema CLI is deprecated` | CLI wycofywane | `PYTHONWARNINGS=ignore::DeprecationWarning` |
| Nic na stdout mimo błędów | błędy idą na stderr | `2>&1` albo `2>bledy.txt` |
| `: '' should be non-empty` bez nazwy pola | domyślny format pokazuje wartość | `-F $'{error.json_path}\t{error.message}\n'` |
| `\n` wypisane dosłownie | brak `$'…'` w bashu | `-F $'…\n'` |
| Zły e-mail/data przechodzą | CLI nie sprawdza `format` | biblioteka z `FORMAT_CHECKER` (przepis 6) |
| `date-time`/`uri` przechodzą mimo `FORMAT_CHECKER` | brak pakietów formatów w środowisku | `python-notatniki` |
| `AttributeError: module jsonschema has no attribute draft7` | skrót w `-V` | `-V Draft7Validator` |
| `prefixItems` ignorowane, `items: false` odrzuca wszystko | `$schema` draft-07 | `$schema` 2020-12 (przepis 5) |
| `Unresolvable: adres.schema.json` | względny `$ref` bez podstawy | `--base-uri file://…/schematy/` |
| `No such file or directory: …/adres.schema.json` piętro wyżej | `--base-uri` bez ukośnika na końcu | dopisz `/` |
| `NameResolutionError` przy `$ref` | `$id` https w schemacie, CLI sięga do sieci | rejestr zasobów (przepis 9) |
| `CannotDetermineSpecification` | `Resource.from_contents` bez `$schema` | `default_specification=DRAFT202012` |
| `ModuleNotFoundError: jsonschema` w `python3` | systemowy Python nie ma biblioteki | `python-analiza` / `python-notatniki` / `.venv` |
| `module 'jsonschema' has no attribute 'validate'` w `python3` | Python bez biblioteki importuje katalog `jsonschema/` z bieżącego katalogu jako pusty pakiet | środowisko z biblioteką; w nim zainstalowany pakiet ma pierwszeństwo |
| Walidacja przechodzi dla cyfr arabskich/niezakotwiczonych wzorców | `\d` Unicode, brak `^…$` | `[0-9]`, kotwice |
| `bramka` OK mimo złego przykładu | zmiana w pliku danych nie unieważnia cache | `bramka --pelna` |

## 9. Checklista

- [ ] Schemat ma `$schema` (2020-12), `additionalProperties: false` tam, gdzie literówki są groźne, wzorce z `^…$` i `[0-9]`.
- [ ] Schemat przechodzi metaschemat (`check_schema` albo pusty dokument przez CLI).
- [ ] Błędy wypisywane z `json_path`; w skryptach `2>&1` i rozróżnienie `Failed to parse` / `does not exist` / błędy danych.
- [ ] Formaty sprawdzane biblioteką z `FORMAT_CHECKER` w środowisku, które je obsługuje.
- [ ] `$ref` rozwiązywane lokalnie (`--base-uri …/` albo rejestr), bez zależności od sieci.
- [ ] Dużo dokumentów → skrypt biblioteczny, nie pętla CLI.
- [ ] Przykłady i schematy w testach pytest projektu; po ich zmianie `bramka --pelna`.

## 10. Ścieżka nauki

1. **CLI** — przepisy 1–4 na próbkach z `proby/` skilla i własnym schemacie: kody wyjścia, `-F`, stdin, wiele plików.
2. **Specyfikacja** — przepisy 5, 7 i 13: wersje `$schema`, błędy schematu, reguły przepuszczające złe dane.
3. **Biblioteka** — przepisy 6, 9 i 10: formaty, JSONL z rejestrem zasobów, `best_match` i `context`.
4. **Źródła schematów** — przepisy 14–16: szkic z przykładu, typy TS, schemat z modelu pydantic.
5. **Projekt** — przepisy 11, 12 i 17: YAML w potoku, walidacja rzeczywistego katalogu JSON, testy w `bramka`.

## 11. Licencja

Biblioteka `jsonschema` i jej CLI — licencja MIT (`License-Expression: MIT` w metadanych pakietu); status
„wycofywane” dotyczy wyłącznie planów rozwoju CLI, nie warunków użycia.

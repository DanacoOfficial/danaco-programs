---
skill: jsonschema
danaco-id: danaco-id-0758
program: jsonschema
plik: references/biblioteka-i-specyfikacja.md
temat: "Biblioteka jsonschema w Pythonie: formaty, oneOf i best_match, wersje $schema, reguły przepuszczające złe dane, testy pytest"
---

# Biblioteka jsonschema i pułapki specyfikacji

Kiedy czytać ten plik: gdy CLI nie wystarcza — trzeba sprawdzać `format` (email, date-time, uri),
wskazać właściwy wariant `oneOf`, walidować tysiące rekordów albo dopisać testy schematów do
projektu — oraz gdy schemat „przepuszcza” dane, które powinien odrzucić.

## Gdzie jest biblioteka

| Interpreter | Wersja | Formaty z `FORMAT_CHECKER` |
|---|---|---|
| `python-notatniki` | 4.26.0 | 19: `date`, `date-time`, `time`, `duration`, `email`, `idn-email`, `hostname`, `idn-hostname`, `ipv4`, `ipv6`, `uri`, `uri-reference`, `iri`, `iri-reference`, `uri-template`, `json-pointer`, `relative-json-pointer`, `regex`, `uuid` |
| `python-analiza` | 4.26.0 | 8: `date`, `email`, `idn-email`, `idn-hostname`, `ipv4`, `ipv6`, `regex`, `uuid` |
| środowisko semgrep (CLI `jsonschema`) | 4.25.1 | 8, jak wyżej |
| `python3` (środowisko narzedzia) | brak | `ModuleNotFoundError` |

Sprawdzone 10.10.2026. Format spoza listy przechodzi bez ostrzeżenia, a CLI nie sprawdza formatów
wcale — stąd `scripts/waliduj-jsonl.py` uruchamiany przez `python-notatniki`. Sprawdzenie `email`
jest powierzchowne (obecność `@`).

## Walidator w kodzie

```python
from jsonschema import Draft202012Validator
schemat = {...}
Draft202012Validator.check_schema(schemat)
w = Draft202012Validator(schemat, format_checker=Draft202012Validator.FORMAT_CHECKER)
for e in w.iter_errors(dokument):
    print(e.json_path, e.validator, e.message)
```

Twórz walidator raz i używaj dla wszystkich rekordów — koszt CLI to start interpretera przy każdym
pliku (ok. 0,15 s), skrypt biblioteczny sprawdza tysiące rekordów w ułamku sekundy.

## oneOf i anyOf: który wariant zawiódł

CLI przy `oneOf` mówi tylko `… is not valid under any of the given schemas`. Biblioteka:

```python
from jsonschema.exceptions import best_match
e = best_match(w.iter_errors(dokument))
print(e.json_path, e.message)            # $.iban 'PL123' does not match '^PL[0-9]{26}$'
for blad in w.iter_errors(dokument):
    for pod in blad.context:             # błędy każdego wariantu osobno
        print(pod.schema_path[0], pod.json_path, pod.message)
```

Stały wyróżnik w każdym wariancie (`"rodzaj": {"const": "przelew"}`) sprawia, że `best_match`
trafia w zamierzony wariant.

## Wersja specyfikacji zmienia znaczenie słów kluczowych

Dla `{"prefixItems": [{"type": "number"}, {"type": "number"}], "items": false}` i tablicy `[1, 2, 3]`:

| `$schema` | Wynik |
|---|---|
| 2020-12 (także brak `$schema`) | `Expected at most 2 items but found 1 extra: 3` |
| draft-07 | `prefixItems` ignorowane, `items: false` odrzuca każdy element: `False schema does not allow 1`, `2`, `3` |

Zawsze wpisuj `$schema` jawnie. Podobnie `dependentRequired` istnieje dopiero od 2019-09.
`-V Draft7Validator` w CLI wymusza wersję (pełna nazwa klasy; skrót `draft7` daje `AttributeError`).

## Reguły, które przepuszczają złe dane

| Dane | Reguła | Wynik |
|---|---|---|
| `1.0` | `"type": "integer"` | przechodzi — liczba z zerową częścią ułamkową jest całkowita |
| `"٠١"` (cyfry arabskie) | `"pattern": "^\\d{2}$"` | przechodzi — `\d` obejmuje cyfry Unicode; pisz `[0-9]` |
| `"ab1c"` | `"pattern": "[0-9]+"` | przechodzi — wzorzec bez `^…$` szuka fragmentu |
| `"łóż"` | `"maxLength": 3` | przechodzi — długość w znakach, nie bajtach |
| `{"ilośc": 5}` | brak `additionalProperties: false` | literówka staje się dodatkowym polem |

## Skąd wziąć schemat

- z przykładowego JSON: `quicktype -l schema --top-level Zamowienie przyklad.json` — szkic draft-06
  ze wszystkimi polami wymaganymi; popraw `required`, dopisz wzorce i `$schema`;
- z modelu pydantic: `Model.model_json_schema()` (pydantic jest w `python-analiza`) — schemat bez
  `$schema`, walidator przyjmie wtedy 2020-12;
- typy TypeScript ze schematu: `quicktype -s schema schemat.json -l ts --just-types`.

## Testy schematów w projekcie

```python
import json
from pathlib import Path
import pytest
from jsonschema import Draft202012Validator

SCHEMAT = json.loads(Path("schematy/zamowienie.schema.json").read_text(encoding="utf-8"))

def test_schemat_jest_poprawny():
    Draft202012Validator.check_schema(SCHEMAT)

@pytest.mark.parametrize("plik", sorted(Path("tests").glob("zamowienie-*.json")), ids=lambda p: p.name)
def test_przyklady(plik):
    w = Draft202012Validator(SCHEMAT, format_checker=Draft202012Validator.FORMAT_CHECKER)
    assert [f"{e.json_path}: {e.message}" for e in w.iter_errors(json.loads(plik.read_text()))] == []
```

Środowisko testów projektu: `uv venv .venv && uv pip install --python .venv/bin/python jsonschema pytest`.
Narzędzia śledzące importy Pythona (np. pamięć podręczna testów) nie widzą zmian w plikach JSON —
po zmianie schematu albo przykładów uruchamiaj pełny zestaw testów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jsonschema` · danaco-id-0758 · plik `references/biblioteka-i-specyfikacja.md`

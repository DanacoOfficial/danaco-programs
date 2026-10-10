---
name: frictionless
description: "Opisuje, waliduje, wyciąga i konwertuje dane tabelaryczne według standardu Frictionless Data (Data Package, Table Schema) programem frictionless 5.19.1: describe zgaduje schemat, validate sprawdza typy i reguły (required, unique, minimum, pattern, klucz główny) z raportem JSON i kodem wyjścia 1, extract oddaje wiersze, convert zapisuje CSV i JSON. Używaj zawsze, gdy trzeba sprawdzić plik CSV od klienta według reguł, opisać zbiór danych schematem, wykazać błędy z numerami wierszy i pól albo obsłużyć polskie formaty (średnik, data dd.mm.rrrr, przecinek dziesiętny). Szybkie zapytania i duże pliki to duckdb, qsv, mlr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0135
  program: frictionless
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "5.19.1"
---

# frictionless

Walidacja danych tabelarycznych schematem z regułami. Wartość dla klienta daje dopiero schemat
z `constraints`: bez niego `validate` sprawdza tylko strukturę i zgadnięte typy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `frictionless` → `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/frictionless` |
| wersja | `frictionless --version` → `5.19.1` |
| Python z biblioteką | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` (`from frictionless import validate`) |
| polecenia | `describe`, `validate`, `extract`, `convert`, `list`, `query`, `index`, `script`, `publish`, `explore` |
| kody wyjścia | `validate`: 0 poprawne, 1 błędy danych albo programu |
| brakujące dodatki | `openpyxl`, `pyarrow`, `frictionless[json]` — XLSX, Parquet i NDJSON kończą się błędem |

Program pochodzi z zależności środowiska `dzwiek/glos`; przy jego przebudowie sprawdź, czy nadal jest.

Kiedy co innego: SQL, agregaty i pliki liczone w setkach MB — `duckdb`; szybkie statystyki i wycinki
w potoku — `qsv`, `mlr`; kodowanie pliku — `chardetect` i `iconv`; metadane W3C CSVW — `csvwvalidate`;
zgodność dokumentu JSON ze schematem JSON — `jsonschema`.

## Przepisy

### Bez schematu plik ze złymi wartościami jest VALID

```bash przepis
printf 'id,imie,wiek,email\n1,Anna,31,anna@x.pl\n2,Jan,-5,jan@x\n2,Ola,,ola@y.pl\n' > ludzie.csv
frictionless validate ludzie.csv --json | python3 -c 'import json,sys; print("bez schematu:", json.load(sys.stdin)["valid"])'
# oczekiwane: bez schematu: True
```

### Schemat z regułami i lista błędów

```bash przepis
printf 'id,imie,wiek,email\n1,Anna,31,anna@x.pl\n2,Jan,-5,jan@x\n2,Ola,,ola@y.pl\n' > ludzie.csv
cp "$SKILL_DIR/assets/ludzie.yaml" .
frictionless validate ludzie.yaml --json > raport.json || echo "kod=$?"
python3 "$SKILL_DIR/scripts/bledy.py" raport.json || true
# oczekiwane: kod=1
# oczekiwane: constraint-error	wiersz 3	pole wiek
# oczekiwane: unique-error	wiersz 4	pole id
# oczekiwane: primary-key	wiersz 4
```

Zasób `assets/ludzie.yaml` łączy ścieżkę pliku, schemat i klucz główny. Numery wierszy liczą
nagłówek jako wiersz 1 — tak samo, jak widzi je klient w arkuszu.

### Polskie formaty: średnik, data dd.mm.rrrr, przecinek dziesiętny, NIP

```bash przepis
printf 'nip;data;kwota;miasto\n0123456789;31.12.2026;1 234,50;Łódź\n5260001246;01.13.2026;12,5;Kraków\n7770003344;15.01.2026;abc;Gdańsk\n' > faktury.csv
cp "$SKILL_DIR/assets/faktury.yaml" .
frictionless validate faktury.yaml --json > raport.json || true
python3 "$SKILL_DIR/scripts/bledy.py" raport.json || true
frictionless describe faktury.csv --json | python3 -c 'import json,sys; print([f["type"] for f in json.load(sys.stdin)["schema"]["fields"]])'
# oczekiwane: type-error	wiersz 3	pole data
# oczekiwane: type-error	wiersz 4	pole kwota
# oczekiwane: ['integer', 'string', 'string', 'string']
```

`describe` zgaduje NIP jako `integer` (zero wiodące ginie) i datę oraz kwotę jako tekst. Schemat
zgadnięty to szkic: identyfikatory zmień na `string`, dodaj `format`, `decimalChar`, `groupChar`.

### Szkic schematu i walidacja osobnym plikiem schematu

```bash przepis
printf 'id,miasto\n1,Opole\n2,Łódź\n' > m.csv
frictionless describe m.csv --type schema --yaml > schemat.yaml
head -3 schemat.yaml
frictionless validate m.csv --schema schemat.yaml --json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["valid"], d["tasks"][0]["stats"]["rows"])'
# oczekiwane: - name: id
# oczekiwane: True 2
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `VALID` mimo złych wartości | brak `constraints` w schemacie | schemat z regułami |
| NIP `0123456789` staje się liczbą | typ zgadnięty z próbki | `type: string` |
| wzorzec w tabeli bez fragmentu `[a-z]` | biblioteka rich ukrywa `[…]` w terminalu | czytaj `--json` |
| `extract --json` oddaje `"1 234,50"` | extract zwraca komórki źródłowe, błędne jako `null` | normalizuj w `duckdb` albo Pythonie, potem waliduj ponownie ze schematem ISO |
| `Please install "frictionless[excel]"` | brak `openpyxl` | XLSX do CSV przez `python-dane` albo `soffice` |
| `Please install "frictionless[json]"`, `No module named 'pyarrow'` | brak dodatków dla NDJSON i Parquet | `convert` tylko do CSV i JSON; Parquet — `duckdb` |
| komunikat `Succesefully converted` | literówka w programie | to sukces |

Więcej: `references/schemat-i-raport.md` — typy pól, ograniczenia, dialekt, wybór błędów
(`--pick-errors`, `--skip-errors`), walidacja w Pythonie, wydajność na dużych plikach.

## Pliki paczki

- `assets/ludzie.yaml`, `assets/faktury.yaml` — wzorcowe zasoby ze schematem; kopiuj jako punkt wyjścia.
- `scripts/bledy.py` — wypisuje błędy z raportu `validate --json` (typ, wiersz, pole); używaj w raportach dla klienta.
- `references/schemat-i-raport.md` — czytaj przy pisaniu schematu albo przetwarzaniu raportu w skrypcie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `frictionless` · danaco-id-0135 · plik `SKILL.md`

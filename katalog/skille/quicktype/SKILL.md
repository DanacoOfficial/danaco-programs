---
name: quicktype
description: "Generuje typy i kod parsujący z przykładowego JSON, JSON Schema albo zapytania GraphQL (quicktype 26): interfejsy TypeScript, schematy Zod, dataclasses Pythona, struktury Go i Rust z serde, klasy Kotlin, C#, Java, Swift, C++, a także JSON Schema z próbek danych. Łączy kilka próbek w jeden trafniejszy typ i ostrzega o polach zawsze null. Używaj zawsze, gdy pada „quicktype”, „wygeneruj typy z JSON”, „typy TypeScript z odpowiedzi API”, „model danych z przykładu”, „schemat Zod z JSON”, „JSON Schema z przykładowych danych”, „zamień JSON Schema na klasy”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/quicktype); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0843
  program: quicktype
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "26.0.0"
---

# quicktype — typy i parsery z przykładowych danych

quicktype wnioskuje kształt danych z próbek JSON (albo czyta JSON Schema) i generuje typy w języku
docelowym — domyślnie razem z kodem konwersji, który sprawdza dane w czasie działania. Wynik to
punkt startu: przykład nie zna reguł biznesowych (wyliczeń, zakresów, formatów).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `quicktype` → nakładka `bin/quicktype` (Node z `kod/node`) → `kod/quicktype/srodowisko/bin/quicktype` |
| wersja | quicktype 26.0.0 |
| czas | ok. 0,5 s na małe próbki |
| sieć | niepotrzebna; tylko `--graphql-introspect` i źródła URL sięgają do sieci |

Najważniejsze opcje: `-l JĘZYK` (albo rozszerzenie pliku `-o`), `--top-level NAZWA` (inaczej nazwa
z pliku wejściowego), `-s json|schema|graphql`, `--just-types`, `--no-date-times`, `--no-enums`,
`--all-properties-optional`, `--quiet` (bez ostrzeżeń).

## Przepisy

### Interfejsy TypeScript z dwóch próbek

```bash przepis
printf '{"id": 1, "nazwa": "A", "kontakt": {"email": "a@b.pl", "telefon": null}, "tagi": ["x"]}' > p1.json
printf '{"id": 2, "nazwa": "B", "kontakt": {"email": "c@d.pl", "telefon": "+48"}, "tagi": []}' > p2.json
# opcja-spoza-pomocy: --just-types — opcja języków docelowych, `quicktype --help` wypisuje ją w sekcjach „Options for …” (18 języków)
quicktype p1.json p2.json -l ts --just-types --top-level Klient
# oczekiwane: export interface Klient {
# oczekiwane: kontakt: Kontakt;
# oczekiwane: telefon: null | string;
```

Druga próbka z prawdziwą wartością zamieniła typ `telefon` na unię. Bez `--just-types` powstaje też
klasa `Convert` z `toKlient(json)` i `klientToJson(value)`, które rzucają błąd przy niezgodnych danych.

### Ostrzeżenie o zbyt ubogiej próbce

```bash przepis
printf '{"id": 1, "telefon": null}' > jedna.json
quicktype jedna.json -l go --top-level Klient -o klient.go 2> ostrzezenia.txt
cat ostrzezenia.txt; grep Telefon klient.go
# oczekiwane: The only value for this in the input is null
# oczekiwane: interface{}
```

Ostrzeżenie `Issue in line N` nie zmienia kodu wyjścia — czytaj stderr, a nie sam kod. Go daje
`func UnmarshalKlient(data []byte) (Klient, error)` i tagi `json:"…"`.

### Schemat Zod i JSON Schema z próbek

```bash przepis
printf '{"numer": "Z/1", "data": "2026-10-01T12:00:00Z", "rabat": null}' > z1.json
printf '{"numer": "Z/2", "data": "2026-10-02T08:30:00Z", "rabat": 5.5, "telefon": "+48"}' > z2.json
quicktype -l typescript-zod z1.json z2.json --top-level Zamowienie | grep -E '"(data|rabat|telefon)"'
quicktype -l schema z1.json z2.json --top-level Zamowienie -o zamowienie.schema.json
python3 -c "import json; print(json.load(open('zamowienie.schema.json'))['definitions']['Zamowienie']['required'])"
# oczekiwane: "data": z.coerce.date(),
# oczekiwane: "telefon": z.string().optional(),
# oczekiwane: ['data', 'numer', 'rabat']
```

Zod daje walidację danych z zewnątrz i typ TS z jednego źródła (`z.infer`). W schemacie `required`
zawiera pola obecne we wszystkich próbkach; daty dostają `format: date-time`. Schemat popraw ręcznie
(wyliczenia, wzorce, `$schema`) i dopiero z niego generuj kod.

### Typy z JSON Schema i Python bez zależności

```bash przepis
cat > s.json <<'E'
{"type": "object", "additionalProperties": false, "required": ["identyfikator"],
 "properties": {"identyfikator": {"type": "integer"}, "etykieta": {"type": "string"}}}
E
# opcja-spoza-pomocy: --just-types — opcja języków docelowych, `quicktype --help` wypisuje ją w sekcjach „Options for …” (18 języków)
quicktype -s schema s.json -l ts --just-types --top-level Pozycja
printf '{"numer": "Z/1", "data": "2026-10-01T12:00:00Z"}' > z.json
quicktype -l python --no-date-times z.json --top-level Zamowienie -o zamowienie.py
python3 -c "import zamowienie, json; z = zamowienie.zamowienie_from_dict(json.load(open('z.json'))); print(type(z).__name__, z.data)"
# oczekiwane: identyfikator: number;
# oczekiwane: etykieta?:
# oczekiwane: Zamowienie 2026-10-01T12:00:00Z
```

Bez `additionalProperties: false` interfejs dostaje `[property: string]: unknown`. Kod Pythona z
datami importuje `dateutil` (brak w `python3` serwera) — `--no-date-times` zostawia daty jako napisy.

## Pułapki

- **Jedna próbka to za mało**: pola zawsze `null` dostają najogólniejszy typ, opcjonalne wyglądają
  na wymagane. Zbieraj kilka prawdziwych odpowiedzi.
- **Nazwy typów elementów tablic** biorą się z nazwy pola (`pozycje` → `Pozycje`) — popraw je albo
  opisz dane JSON Schema z `title`.
- **Python sprawdza typy przez `assert`**, które znikają przy `python -O`; w produkcji waliduj
  biblioteką (pydantic, jsonschema).
- **Zależności wygenerowanego kodu** zależą od języka (Rust — serde, Kotlin — Jackson, Ruby — gemy
  dry, C++ — nlohmann/json); sprawdź nagłówek pliku.
- **`-o plik.java`** tworzy kilka plików (klasa na plik i `Converter.java`) w katalogu pliku.

## Kiedy nie quicktype

- specyfikacja OpenAPI — `openapi-generator` (klienci i serwery) albo `kiota` (klienci);
- Protocol Buffers — `buf`, `protoc`; zapytania SQL do typów Go — `sqlc`;
- walidacja danych względem gotowego schematu — `jsonschema`.

## Pliki paczki

- `references/jezyki-i-zaleznosci.md` — zależności kodu dla każdego języka, strategia próbek,
  wykrywanie zmian kontraktu różnicą schematów, GraphQL; czytaj przy generowaniu kodu innego niż TS.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `SKILL.md`

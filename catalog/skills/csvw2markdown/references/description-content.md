---
skill: csvw2markdown
danaco-id: danaco-id-0121
program: csvw2markdown
plik: references/description-content.md
temat: "Co csvw2markdown wypisuje i pomija, jak uzupełnić metadane, aby słownik danych był kompletny, oraz zachowanie przy błędach"
---

# Zawartość opisu z csvw2markdown

## Kiedy czytać ten plik

Czytaj go, gdy słownik danych ma trafić do klienta lub do repozytorium danych, gdy w wyniku brakuje
informacji, którą metadane zawierają (wymagalność kolumny, format daty, tytuł kolumny), albo gdy
polecenie kończy się błędem. Zapisy sprawdzono na serwerze (csvw 4.1.0) na grupie dwóch tabel z kluczem
głównym i obcym.

## Struktura wyniku

1. Nagłówek `# <dc:title grupy>` (bez tytułu: `# Dataset`).
2. Wiersz informacyjny `> [!NOTE]` z tekstem `Described by` i odnośnikiem do pliku metadanych.
3. Opis grupy (`dc:description`).
4. Dla każdej tabeli sekcja `## Table` z odnośnikiem do pliku CSV tabeli i kotwicą
   `table-<nazwa bez kropki>`.
   Opis tabeli (`dc:description`) jest akapitem; pozostałe właściwości, np. `dc:title` tabeli, tworzą
   tabelę `property | value` z odnośnikiem do słownika Dublin Core.
5. Podsekcja `### Columns` z tabelą `Name/Property | Datatype | Description`: nazwa kolumny, typ
   (`integer`, `decimal`, `date`) i opis.

## Kolumna „Description”

| Źródło | Zapis |
|---|---|
| `dc:description` kolumny | tekst opisu (`Kwota brutto w PLN`) |
| klucz główny | `Primary key` |
| klucz obcy | `References` z odnośnikiem `klienci.csv::id` do kotwicy `#table-kliencicsv` |
| opis i klucz razem | opis, `<br>`, adnotacja klucza (`Identyfikator klienta<br>Primary key`) |
| brak opisu i kluczy | pusta komórka |

## Czego opis nie zawiera

W sprawdzonym wyniku nie ma: informacji o `required`, ograniczeń typu (`minimum`, `format`, `minLength`),
tytułów kolumn z pola `titles` (w tabeli stoi `name`, nie tytuł), wartości `null` ani separatora.
Takie informacje trzeba dopisać do `dc:description` kolumn, jeżeli słownik ma je pokazywać
(np. „Kwota brutto w PLN, wymagana, 0–1000”).

## Uzupełnianie metadanych

```bash
jq '. + {"dc:title": "Sklep", "dc:description": "Klienci i zamówienia"}
    | .tables[1]["dc:title"] = "Zamówienia"
    | .tables[1].tableSchema.columns[2]["dc:description"] = "Kwota brutto w PLN"' zbior-metadata.json > opisany.json
```

Polecenie czyta tylko metadane i nie otwiera danych: dla `url` wskazującego nieistniejący plik CSV opis
powstaje, ale nagłówek tabeli ma postać `Table nieistnieje.csv` bez odnośnika (z istniejącym plikiem
nazwa w nagłówku jest odnośnikiem do pliku, np. `klienci.csv`).

## Błędy

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `AttributeError: 'NoneType' object has no attribute 'asdict'` | tabela bez sekcji `dialect` | `scripts/slownik-danych.sh` albo dopisanie `dialect` |
| `FileNotFoundError: … 'nie-ma.json'` | brak pliku metadanych | popraw ścieżkę |
| `json.decoder.JSONDecodeError: Expecting value` | argumentem jest plik CSV albo uszkodzony JSON | podaj plik metadanych |

## Skrypt

`bash "$SKILL_DIR/scripts/slownik-danych.sh" zbior-metadata.json > SLOWNIK.md` dopisuje tymczasowo
`dialect` tabelom, które go nie mają, uruchamia `csvw2markdown`, podmienia nazwę pliku tymczasowego w
wierszu `Described by` na nazwę oryginału i usuwa plik tymczasowy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2markdown` · danaco-id-0121 · plik `references/description-content.md`

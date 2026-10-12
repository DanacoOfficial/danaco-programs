---
name: csvw2markdown
description: "Tworzy opis zbioru danych w Markdown z metadanych CSVW (W3C, csvw 4.1): tytuł i opis grupy, sekcja na każdą tabelę z odnośnikiem do pliku, tabela kolumn z typem i opisem (dc:description), oznaczenie klucza głównego i odnośniki kluczy obcych do tabel docelowych. Sięgaj po ten skill, gdy trzeba napisać README albo słownik danych do publikowanego zbioru CSV, oddać klientowi dokumentację kolumn albo sprawdzić, czy metadane CSVW są kompletne. Metadane muszą mieć sekcję dialect. Podgląd samych danych jako tabeli Markdown robi duckdb -markdown, mlr --omd albo tabulate."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0121
  program: csvw2markdown
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "csvw 4.1.0"
---

# csvw2markdown

Polecenie pakietu `csvw` 4.1.0 (środowisko `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`,
pakiet jest tam zależnością). Składnia: `csvw2markdown METADANE.json > README.md`. Opisuje strukturę
z metadanych; nie liczy statystyk danych (do tego `mlr summary`, `duckdb` z `SUMMARIZE`).

## Kiedy csvw2markdown, a kiedy inny program

- Słownik danych zbioru CSVW (kolumny, typy, klucze, opisy): `csvw2markdown`.
- Tabela z danymi w Markdown: `tabulate -s , -1 -f pipe`, `duckdb -markdown`, `mlr --icsv --omd cat`.
- Opis zbioru w formacie Data Package: `frictionless describe`.

## Przepisy

### Słownik danych z kluczami

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2markdown sklep-metadata.json > README.md
grep -E '^## |Primary key|References' README.md
# oczekiwane: Table [ludzie.csv](ludzie.csv)
# oczekiwane: `id` | `integer` | Primary key
# oczekiwane: `klient` | `integer` | References [ludzie.csv::id](#table-ludziecsv)
```

### Tytuł, opis zbioru i opisy kolumn

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
jq '. + {"dc:title": "Klienci", "dc:description": "Lista klientów 2026"} | .tables[0].tableSchema.columns[2]["dc:description"] = "Wiek w latach"' ludzie-metadata.json > opisany.json
csvw2markdown opisany.json | grep -E '^# |Lista|Wiek w'
# oczekiwane: # Klienci
# oczekiwane: Lista klientów 2026
# oczekiwane: `wiek` | `integer` | Wiek w latach
```

### Metadane bez sekcji dialect

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
jq 'del(.tables[0].dialect)' ludzie-metadata.json > bez.json
csvw2markdown bez.json > /dev/null 2> blad.txt || echo "kod=$?"
tail -1 blad.txt
jq '.tables[].dialect = {"delimiter": ",", "header": true}' bez.json > z.json && csvw2markdown z.json | grep -c '^`'
# oczekiwane: kod=1
# oczekiwane: 'NoneType' object has no attribute 'asdict'
# oczekiwane: 4
```

`csvwdescribe` dla separatora przecinek nie zapisuje `dialect` — dopisz ją jak wyżej.

### Słownik danych z metadanych bez sekcji dialect

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
jq 'del(.tables[].dialect)' sklep-metadata.json > bez.json
bash "$SKILL_DIR/scripts/slownik-danych.sh" bez.json | grep -E 'Described by|References'
# oczekiwane: Described by [bez.json](bez.json)
# oczekiwane: References [ludzie.csv::id]
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `AttributeError … 'asdict'` | brak `dialect` w tabeli | `jq '.tables[].dialect = {…}'` |
| nagłówek `# Dataset` | grupa bez `dc:title` | dopisz `dc:title` i `dc:description` |
| pusta kolumna opisu | kolumny bez `dc:description` | uzupełnij opisy w metadanych |
| nagłówek pomocy „Convert CSVW to JSON” | błąd opisu w samym programie | polecenie robi Markdown, opis pomocy jest mylący |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/dane-wzorcowe.sh` | gdy potrzebny wzór: tworzy w bieżącym katalogu `ludzie.csv`, `zamowienia.csv`, `ludzie-metadata.json` (jedna tabela z `minimum` i `primaryKey`) i `sklep-metadata.json` (grupa z kluczem obcym `klient` → `ludzie.id`) |
| `references/zawartosc-opisu.md` | gdy słownik ma trafić do klienta: struktura wyniku, kolumna opisu, czego opis nie pokazuje, uzupełnianie metadanych, błędy |
| `scripts/slownik-danych.sh` | gdy tabelom brakuje `dialect`: tymczasowo go dopisuje i tworzy słownik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2markdown` · danaco-id-0121 · plik `SKILL.md`

---
name: csvw2json
description: "Zamienia CSV opisany metadanymi CSVW na JSON według rekomendacji W3C csv2json (csvw 4.1): każdy wiersz jako obiekt w tables[].row[].describes[] z typami z metadanych (liczby jako liczby, napisy z zerami wiodącymi zachowane), z numerem wiersza i adresem źródła. Przyjmuje plik metadanych albo sam CSV, do którego sam znajduje plik.csv-metadata.json. Sięgaj po ten skill, gdy zbiór otwartych danych ma metadane CSVW i trzeba go oddać jako JSON z poprawnymi typami albo dalej przetworzyć w jq. Prostą zamianę CSV na JSON bez metadanych zrobi mlr albo duckdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0120
  program: csvw2json
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "csvw 4.1.0"
---

# csvw2json

Polecenie pakietu `csvw` 4.1.0 (środowisko `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`,
pakiet jest tam zależnością). Wynik na stdout ma kształt z rekomendacji csv2json: `tables[]` →
`row[]` (`url`, `rownum`, `describes[]`). Polskie litery wychodzą jako `Ł` — przepuść przez `jq`.

## Kiedy csvw2json, a kiedy inny program

- CSV z metadanymi CSVW, typy mają być takie jak w opisie zbioru: `csvw2json`.
- Zwykła zamiana CSV na JSON: `mlr --icsv --ojson cat`, `duckdb -json`.
- Walidacja przed konwersją: `csvwvalidate` (konwersja nie zatrzymuje się na wartościach spoza reguł).

## Przepisy

### Wiersze jako obiekty z typami

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2json ludzie-metadata.json | jq -c '[.tables[0].row[].describes[0]] | .[0]'
csvw2json ludzie-metadata.json | jq '[.tables[0].row[].describes[0].wiek] | add'
# oczekiwane: {"id":1,"imie":"Anna","wiek":31,"miasto":"Łódź"}
# oczekiwane: 96
```

### Sam CSV: metadane obok albo kolumny bez nazw

```bash przepis
printf 'id,imie\n1,Anna\n' > a.csv
csvw2json a.csv | jq -c '.tables[0].row[0].describes[0]'
csvwdescribe a.csv > a.csv-metadata.json
csvw2json a.csv | jq -c '.tables[0].row[0].describes[0]'
# oczekiwane: {"_col.1":"1","_col.2":"Anna"}
# oczekiwane: {"id":1,"imie":"Anna"}
```

Podany sam plik CSV program szuka metadanych pod nazwą `<plik>.csv-metadata.json` (reguła W3C).
Bez nich kolumny dostają nazwy `_col.N`, a wszystkie wartości są napisami — najpierw `csvwdescribe`.

### Kilka tabel i identyfikator jako napis

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2json sklep-metadata.json | jq -r '.tables[].url'
csvw2json sklep-metadata.json | jq -c '.tables[1].row[0].describes[0]'
# oczekiwane: ludzie.csv
# oczekiwane: zamowienia.csv
# oczekiwane: {"id":10,"klient":1,"kwota":120.5}
```

Typ `decimal` wychodzi jako liczba JSON (`120.50` → `120.5`). Kwoty, w których liczą się zera po
przecinku, albo numery z zerem wiodącym opisz w metadanych jako `string`.

### Płaskie rekordy z nazwą tabeli

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
bash "$SKILL_DIR/scripts/rekordy-jsonl.sh" sklep-metadata.json | tail -n 1
bash "$SKILL_DIR/scripts/rekordy-jsonl.sh" sklep-metadata.json | wc -l
# oczekiwane: {"tabela":"zamowienia.csv","id":11,"klient":2,"kwota":99.9}
# oczekiwane: 5
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Ł` w wyniku | JSON w ASCII | `\| jq .` |
| liczba jako napis | kolumna opisana jako `string` | popraw `datatype` w metadanych |
| `FileNotFoundError` | `url` względny wobec metadanych | metadane obok CSV |
| wynik przechodzi mimo złych danych | konwersja nie waliduje | najpierw `csvwvalidate` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/dane-wzorcowe.sh` | gdy potrzebny wzór: tworzy w bieżącym katalogu `ludzie.csv`, `zamowienia.csv`, `ludzie-metadata.json` (jedna tabela z `minimum` i `primaryKey`) i `sklep-metadata.json` (grupa z kluczem obcym `klient` → `ludzie.id`) |
| `references/ksztalt-wyniku.md` | gdy wynik zasila inny program: struktura dokumentu, mapowanie typów i wartości pustych, zachowanie przy błędach, wzorce `jq` |
| `scripts/rekordy-jsonl.sh` | gdy potrzebne płaskie rekordy JSON Lines z nazwą tabeli zamiast struktury CSVW |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2json` · danaco-id-0120 · plik `SKILL.md`

---
name: sqlite-utils
description: "Scyzoryk do baz SQLite z wiersza poleceń (sqlite-utils 4.2.1): import CSV, TSV i JSON do tabeli z rozpoznaniem typów (insert, upsert z kluczem, --alter), zapytania z parametrami do JSON i CSV, SQL na pliku CSV w pamięci (memory), zmiana struktury wypełnionej tabeli (transform: typ, nazwa, usunięcie kolumny), przekształcanie wartości kodem Pythona (convert), wydzielanie słownika z kluczem obcym (extract), indeks pełnotekstowy FTS5 i wyszukiwanie (enable-fts, search). Używaj zawsze, gdy trzeba wczytać CSV lub JSON do SQLite, zaktualizować rekordy po kluczu, poprawić typ kolumny, znormalizować tabelę albo dodać wyszukiwanie w bazie SQLite, także gdy użytkownik nie wymienia sqlite-utils. Publikację bazy jako API robi datasette, analitykę na dużych plikach duckdb, surowe polecenia SQLite sqlite3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie sqlite-utils; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0218
  program: sqlite-utils
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "4.2.1"
---

# sqlite-utils

sqlite-utils 4.2.1 (środowisko Pythona datasette) zamienia operacje na SQLite w pojedyncze polecenia:
import pliku tworzy tabelę z typami, `transform` przebudowuje tabelę bez ręcznego `ALTER TABLE`,
`query` zwraca JSON gotowy dla `jq`.

## Kiedy sqlite-utils, a kiedy inny program

| Zadanie | Program |
|---|---|
| CSV lub JSON do SQLite, upsert, zmiana struktury, FTS | `sqlite-utils` |
| przeglądarka danych i JSON API z bazy | `datasette` |
| analityka na dużych CSV i Parquet bez importu | `duckdb` |
| polecenia kropkowe SQLite (`.backup`, `.recover`), zrzut SQL | `sqlite3` |
| jednorazowe filtrowanie CSV w potoku | `qsv`, `mlr` |

## Polecenia

| Polecenie | Działanie |
|---|---|
| `insert BAZA TABELA PLIK --csv\|--tsv\|--nl` (JSON domyślnie, `-` = wejście) | import; `--pk kol`, `--alter`, `--ignore`, `--replace`, `--no-detect-types` |
| `upsert BAZA TABELA PLIK --pk kol` | wstaw albo zaktualizuj po kluczu |
| `query BAZA "SQL" -p nazwa wartość` | zapytanie z parametrem `:nazwa`; `--csv`, `--nl`, `-t` |
| `memory PLIK.csv "SQL"` | SQL na pliku w bazie w pamięci (tabela = nazwa pliku) |
| `rows BAZA TABELA` | wiersze; `-c kol`, `--limit`, `--nl`, `--csv` (opcji `--json` nie ma) |
| `schema`, `tables --counts`, `indexes` | struktura bazy |
| `transform BAZA TABELA --type kol text --rename a b --drop kol` | przebudowa wypełnionej tabeli |
| `convert BAZA TABELA kol 'value.strip()'` | przekształcenie wartości kodem Pythona |
| `extract BAZA TABELA kol --table słownik --fk-column kol_id` | słownik z kluczem obcym |
| `create-index`, `enable-fts … --fts5 --create-triggers`, `search` | indeksy i wyszukiwanie |

## Zasady i pułapki

1. **Rozpoznawanie typów gubi zera wiodące.** NIP `0123456789` i kod `01234` stają się liczbami
   `123456789` i `1234` (przepis 1). Identyfikatory, kody i telefony importuj z `--no-detect-types`
   (wszystko jako TEXT), a liczby popraw potem `transform --type kol integer`. Opcji
   `--detect-types` w wersji 4 nie ma — rozpoznawanie jest domyślne.
2. **`upsert` wsadu wyrównuje rekordy do sumy kolumn.** Rekord `{"id":1,"b":"Z"}` w jednym wsadzie
   z rekordem mającym kolumnę `a` nadpisze `a` wartością NULL (przepis 3). Aktualizacje częściowe
   wysyłaj jednym zestawem kolumn na wsad.
3. **Nowa kolumna w danych to błąd** `table t has no column named c` (kod 1); `--alter` dodaje
   kolumnę. Powtórny import do tabeli z kluczem kończy się `UNIQUE constraint failed`; wybierz
   `--ignore` (zostaw stare) albo `--replace` (nadpisz).
4. **FTS bez fleksji i bez Ł.** Tokenizer `unicode61` zdejmuje znaki diakrytyczne rozkładalne
   (`krakow` znajduje „Kraków”), ale nie `Ł` (`lodz` nie znajduje „Łódź”) ani odmian; `księgow*`
   łapie formy. Wyniki `search` są posortowane trafnością (bm25); stałą kolejność daje `-o kolumna`.
   Bez `--create-triggers` nowe wiersze nie trafiają do indeksu (`rebuild-fts`).
5. **`extract` kolumny objętej FTS psuje bazę** (tabela FTS odwołuje się do usuniętej kolumny,
   `dump` kończy się błędem `no such column`). Najpierw `disable-fts`, potem `extract`, potem
   `enable-fts` na nowym układzie.
6. **Wyjście `--csv` kończy wiersze `\r\n`** (moduł csv Pythona); w porównaniach w powłoce usuń `\r`
   (`tr -d '\r'`) albo użyj `--nl` i `jq`.
7. `transform` i `extract` przepisują tabelę do nowej i zamieniają nazwy; na dużej bazie potrzebują
   miejsca na drugą kopię tabeli.

## Przepisy

### Przepis 1: import CSV, typy i zera wiodące

```bash przepis
printf 'nip,kod,miasto,ludnosc\n0123456789,01234,Łódź,650000\n' > m.csv
sqlite-utils insert a.db m m.csv --csv
sqlite-utils rows a.db m
sqlite-utils insert b.db m m.csv --csv --no-detect-types
sqlite-utils transform b.db m --type ludnosc integer
sqlite-utils rows b.db m
# oczekiwane: [{"nip": 123456789, "kod": 1234, "miasto": "Łódź", "ludnosc": 650000}]
# oczekiwane: [{"nip": "0123456789", "kod": "01234", "miasto": "Łódź", "ludnosc": 650000}]
```

### Przepis 2: zapytanie z parametrem, SQL w pamięci i CSV

```bash przepis
printf 'miasto,ludnosc\nWarszawa,1860000\nKraków,800000\nŁódź,650000\n' > m.csv
sqlite-utils insert m.db miasta m.csv --csv
sqlite-utils query m.db "select miasto from miasta where ludnosc > :p order by ludnosc desc" -p p 700000 --csv
sqlite-utils memory m.csv "select count(*) as n, sum(ludnosc) as razem from m"
# oczekiwane: Kraków
# oczekiwane: [{"n": 3, "razem": 3310000}]
```

### Przepis 3: upsert po kluczu i pułapka wsadu

```bash przepis
echo '[{"id":1,"a":"x","b":"y"},{"id":2,"a":"p","b":"q"}]' | sqlite-utils insert u.db t - --pk id
echo '{"id":2,"b":"Q"}' | sqlite-utils upsert u.db t - --pk id
echo '[{"id":1,"b":"Z"},{"id":3,"a":"n","b":"m"}]' | sqlite-utils upsert u.db t - --pk id
sqlite-utils rows u.db t --csv
echo '{"id":4,"c":1}' | sqlite-utils insert u.db t - --pk id --alter
sqlite-utils schema u.db t | grep -o '"c" INTEGER'
# oczekiwane: 1,,Z
# oczekiwane: 2,p,Q
# oczekiwane: "c" INTEGER
```

Pojedynczy rekord zachował `a=p`, a rekord 1 we wsadzie z innym zestawem kolumn stracił `a=x`.

### Przepis 4: transform, convert i extract

```bash przepis
printf 'nr,miasto,kwota\nZ/1, Warszawa ,120\nZ/2,Kraków,95\nZ/3, Warszawa,300\n' > z.csv
sqlite-utils insert z.db zam z.csv --csv --pk nr
sqlite-utils convert z.db zam miasto 'value.strip()'
sqlite-utils transform z.db zam --rename kwota kwota_zl
sqlite-utils extract z.db zam miasto --table miasta --fk-column miasto_id
sqlite-utils query z.db "select m.miasto, sum(kwota_zl) as s from zam join miasta m on m.id = zam.miasto_id group by 1 order by s desc" --csv
sqlite-utils schema z.db zam | grep -o 'REFERENCES "miasta"("id")'
# oczekiwane: Warszawa,420
# oczekiwane: REFERENCES "miasta"("id")
```

### Przepis 5: wyszukiwanie pełnotekstowe po polsku

```bash przepis
printf 'id,opis\n1,Faktura za usługi księgowe\n2,Konsultacja księgowa w Łodzi\n3,Przegląd w Krakowie\n' > o.csv
sqlite-utils insert f.db opisy o.csv --csv --pk id
sqlite-utils enable-fts f.db opisy opis --fts5 --create-triggers
echo "dokladnie: $(sqlite-utils search f.db opisy 'księgowe' -c id -o id --csv --no-headers | tr -s '\r\n' ' ')"
echo "gwiazdka: $(sqlite-utils search f.db opisy 'księgow*' -c id -o id --csv --no-headers | tr -s '\r\n' ' ')"
echo "bez ogonkow: $(sqlite-utils search f.db opisy 'krakowie' -c id -o id --csv --no-headers | tr -s '\r\n' ' ')"
echo '{"id":4,"opis":"Faktura korygująca"}' | sqlite-utils insert f.db opisy - --pk id
echo "po insert: $(sqlite-utils search f.db opisy 'faktura' -c id -o id --csv --no-headers | tr -s '\r\n' ' ')"
# oczekiwane: dokladnie: 1
# oczekiwane: gwiazdka: 1 2
# oczekiwane: bez ogonkow: 3
# oczekiwane: po insert: 1 4
```

### Przepis 6: powtórny import do tabeli z kluczem

```bash przepis
printf 'kod,nazwa\nA,pierwsza\nB,druga\n' > k.csv
sqlite-utils insert k.db t k.csv --csv --pk kod
{ sqlite-utils insert k.db t k.csv --csv --pk kod 2>&1 || true; } | grep -o 'UNIQUE constraint failed'
printf 'kod,nazwa\nA,nowa\nC,trzecia\n' > k2.csv
sqlite-utils insert k.db t k2.csv --csv --pk kod --ignore
sqlite-utils insert k.db t k2.csv --csv --pk kod --replace
sqlite-utils query k.db "select group_concat(x, ' ') as stan from (select kod || '=' || nazwa as x from t order by kod)" --csv
# oczekiwane: UNIQUE constraint failed
# oczekiwane: A=nowa B=druga C=trzecia
```

`--replace` usuwa stary wiersz i wstawia nowy (`INSERT OR REPLACE`), więc zmienia się `rowid`
i kolejność wierszy bez `ORDER BY`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sqlite-utils` · danaco-id-0218 · plik `SKILL.md`

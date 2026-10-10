---
name: sqlite3
description: "Obsługuje bazy SQLite 3.53.4 w jednym pliku, bez serwera, z wiersza poleceń: zapytania i zmiany SQL, import CSV (.import --csv), wynik JSON, CSV, Markdown albo tabela (-json, -csv, -markdown, -box), schemat (.tables, .schema), kopia spójna (.backup) i zrzut SQL (.dump), tryb tylko do odczytu (-readonly), przerwanie skryptu na błędzie (-bail), funkcje JSON, wyszukiwanie pełnotekstowe FTS5, plan zapytania. Używaj zawsze, gdy zlecenie dotyczy pliku .db, .sqlite lub .sqlite3, bazy aplikacji mobilnej albo przeglądarki, wczytania CSV do zapytań SQL, eksportu tabeli do JSON lub CSV, kopii bazy SQLite, albo gdy pojawia się database is locked, attempt to write a readonly database lub liczby sortują się jak tekst. SQL na CSV i Parquet bez importu: duckdb; import z typami: sqlite-utils; baza wielu piszących: PostgreSQL."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0219
  program: sqlite3
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "3.53.4"
---

# sqlite3

`sqlite3` (SQLite 3.53.4, z FTS5, R-Tree i funkcjami matematycznymi) to klient bazy zapisanej w jednym pliku.
Wywołany z bazą i poleceniami wykonuje je po kolei i kończy pracę: każdy argument po nazwie bazy to osobne
polecenie SQL albo polecenie kropkowe klienta (`.import`, `.mode`, `.backup`). `:memory:` to baza w pamięci.

## Kiedy sqlite3, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zapytanie, zmiana lub schemat pliku `.db`/`.sqlite` | `sqlite3` |
| CSV do zapytań SQL, wynik JSON/CSV/Markdown | `sqlite3` (`.import --csv`, `-json`) |
| SQL wprost na CSV i Parquet, agregacje milionów wierszy | `duckdb` |
| import CSV/JSON z rozpoznaniem typów, wyszukiwanie, transformacje | `sqlite-utils` |
| przeglądanie bazy SQLite w przeglądarce, API JSON | `datasette` |
| baza wielu klientów zapisujących równocześnie | PostgreSQL (`psql`) |
| jeden klient do wielu silników | `usql` |

## Składnia

```bash
sqlite3 [OPCJE] BAZA ["SQL albo .polecenie" ...]
sqlite3 BAZA < skrypt.sql
```

| Opcja / polecenie | Znaczenie |
|---|---|
| `-json`, `-csv`, `-markdown`, `-box`, `-line`, `-header` | format wyniku (zamiast `.mode`) |
| `-readonly` | otwórz bez prawa zapisu — do cudzych baz i inspekcji |
| `-bail` | przerwij skrypt na pierwszym błędzie |
| `-cmd '.polecenie'` | wykonaj polecenie klienta przed SQL z argumentów lub wejścia |
| `.import --csv [--skip 1] PLIK TABELA` | import CSV; nowa tabela z nagłówka, wszystkie kolumny jako tekst |
| `.tables`, `.schema [TABELA]` | lista tabel, definicje |
| `.backup PLIK`, `.dump [TABELA]` | kopia binarna spójna / zrzut SQL |
| `.output PLIK`, `.once PLIK` | wynik do pliku (stale / jednorazowo) |
| `.read PLIK` | wykonaj skrypt SQL |

Kod wyjścia 1 przy błędzie SQL; bez `-bail` skrypt mimo to wykonuje kolejne polecenia.

## Zasady i pułapki

- `.import --csv` do nowej tabeli zapisuje wszystkie kolumny jako `TEXT`: `ORDER BY ludnosc` sortuje tekstowo
  (`Kraków 800000` przed `Warszawa 1860000`). Załóż tabelę z typami i importuj z `--skip 1` albo rzutuj
  `CAST(… AS INTEGER)`.
- Import do istniejącej tabeli bez `--skip 1` wczytuje nagłówek jako wiersz; każde ponowne uruchomienie
  dopisuje duplikaty — czyść tabelę albo importuj do tymczasowej i scalaj (UPSERT).
- Kolumny CSV trafiają do kolumn tabeli pozycyjnie; liczba i kolejność muszą się zgadzać.
- Skrypt bez `-bail` po błędzie wykonuje dalsze polecenia: w migracjach i wsadach zawsze `-bail` i transakcja.
- `PRAGMA foreign_keys` jest domyślnie wyłączone w każdym połączeniu — klucze obce nie są pilnowane, dopóki
  nie włączysz ich w tej samej sesji.
- Sortowanie tekstu jest binarne: `Łódź` trafia za `Warszawa`. Polska kolejność — PostgreSQL z ICU albo
  aplikacja (`references/zaawansowane.md`).
- Bazy używanej przez aplikację nie kopiuj `cp` w trakcie zapisu: `.backup` albo `.dump`.
- Pliki baz i eksportów zapisuj w katalogu projektu albo `$TMPDIR`, nie w `~`.

## Przepisy

Import CSV: tabela automatyczna (tekst) kontra tabela z typami; wynik JSON i Markdown:

```bash przepis
printf 'miasto,ludnosc\nWarszawa,1860000\nKraków,800000\nŁódź,655000\nGdańsk,486000\n' > miasta.csv
sqlite3 baza.db ".import --csv miasta.csv auto" "SELECT 'auto: ' || miasto || ' ' || typeof(ludnosc) FROM auto ORDER BY ludnosc DESC LIMIT 1"
sqlite3 baza.db "CREATE TABLE miasta (miasto TEXT, ludnosc INTEGER)" ".import --csv --skip 1 miasta.csv miasta" \
  "SELECT 'typy: ' || miasto || ' ' || typeof(ludnosc) FROM miasta ORDER BY ludnosc DESC LIMIT 1"
sqlite3 -json baza.db "SELECT * FROM miasta ORDER BY ludnosc DESC LIMIT 1"
sqlite3 -markdown -header baza.db "SELECT miasto, ludnosc FROM miasta WHERE ludnosc < 500000"
# oczekiwane: auto: Kraków text
# oczekiwane: typy: Warszawa integer
# oczekiwane: [{"miasto":"Warszawa","ludnosc":1860000}]
# oczekiwane: | Gdańsk |  486000 |
```

Tryb tylko do odczytu, przerwanie skryptu na błędzie i duplikaty po ponownym imporcie:

```bash przepis
printf 'a,b\n1,2\n' > d.csv
sqlite3 baza.db ".import --csv d.csv t"
sqlite3 baza.db ".import --csv d.csv t" "SELECT 'wiersze=' || count(*) FROM t"
sqlite3 -readonly baza.db "DELETE FROM t" 2>&1 || true
printf 'SELECT 1;\nSELECT x FROM nie_ma;\nSELECT 2;\n' > skrypt.sql
echo "bez -bail: $(sqlite3 baza.db < skrypt.sql 2> /dev/null | tr '\n' ' ')"
echo "z -bail: $(sqlite3 -bail baza.db < skrypt.sql 2> /dev/null | tr '\n' ' ')"
# oczekiwane: wiersze=3
# oczekiwane: attempt to write a readonly database
# oczekiwane: bez -bail: 1 2
# oczekiwane: z -bail: 1
```

Kopia spójna, zrzut SQL z odtworzeniem, klucze obce i wyszukiwanie FTS5 w polskim tekście:

```bash przepis
sqlite3 baza.db "CREATE TABLE k (id INTEGER PRIMARY KEY, nazwa TEXT)" "INSERT INTO k VALUES (1, 'Acme'), (2, 'Foo')"
sqlite3 baza.db ".backup kopia.db" && sqlite3 kopia.db "PRAGMA integrity_check"
sqlite3 baza.db ".dump" > zrzut.sql && sqlite3 odtworzona.db < zrzut.sql
sqlite3 odtworzona.db "SELECT 'odtworzone=' || count(*) FROM k"
sqlite3 :memory: "PRAGMA foreign_keys = ON" "CREATE TABLE z (k INT REFERENCES k(id))" "CREATE TABLE k (id INTEGER PRIMARY KEY)" \
  "INSERT INTO z VALUES (99)" 2>&1 || true
sqlite3 :memory: "CREATE VIRTUAL TABLE dok USING fts5(t, tokenize = 'unicode61 remove_diacritics 2')" \
  "INSERT INTO dok VALUES ('Zamówienie krzesła dębowego'), ('Faktura za usługę')" \
  "SELECT 'debow*: ' || t FROM dok WHERE dok MATCH 'debow*'" "SELECT 'uslug*: ' || count(*) FROM dok WHERE dok MATCH 'uslug*'"
# oczekiwane: ok
# oczekiwane: odtworzone=2
# oczekiwane: FOREIGN KEY constraint failed
# oczekiwane: debow*: Zamówienie krzesła dębowego
# oczekiwane: uslug*: 0
```

Ostatni wynik to pułapka FTS5: usuwanie znaków diakrytycznych nie zmienia litery ł — szczegóły
i obejście w `references/zaawansowane.md`.

Raport z bazy projektu bez ryzyka zmian (ilustracja, wartości ze zlecenia):

```bash
sqlite3 -readonly -csv -header /danaco-nexus/danaco-projects/sklep/dane/sklep.db \
  "SELECT miasto, count(*) AS klienci FROM klienci GROUP BY 1 ORDER BY 2 DESC" > /danaco-nexus/danaco-projects/sklep/raporty/klienci.csv
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zaawansowane.md` | gdy zapytanie jest wolne (plan, indeksy), przy UPSERT, funkcjach okienkowych i CTE, kopiach bazy w trybie WAL, `database is locked`, `ATTACH` oraz wyszukiwaniu i sortowaniu polskich tekstów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sqlite3` · danaco-id-0219 · plik `SKILL.md`

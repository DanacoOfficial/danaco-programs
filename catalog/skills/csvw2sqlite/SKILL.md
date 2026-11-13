---
name: csvw2sqlite
description: "Ładuje tabele CSV opisane metadanymi CSVW (W3C, csvw 4.1) do bazy SQLite z typami kolumn (INTEGER, REAL, TEXT), kluczem głównym i kluczami obcymi REFERENCES … ON DELETE CASCADE; każda tabela dostaje nazwę pliku z kropką (\"ludzie.csv\"), istniejący plik bazy jest zastępowany. Sięgaj po ten skill, gdy zbiór kilku powiązanych plików CSV z metadanymi CSVW ma trafić do relacyjnej bazy z więzami, do zapytań SQL albo do Datasette. CSV bez metadanych szybciej wczytasz przez sqlite-utils insert --csv albo czytasz wprost w duckdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0122
  program: csvw2sqlite
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "csvw 4.1.0"
---

# csvw2sqlite

Polecenie pakietu `csvw` 4.1.0 (środowisko `/danaco-nexus/danaco-programs/audio/glos/srodowisko`,
pakiet jest tam zależnością). Składnia: `csvw2sqlite METADANE.json BAZA.sqlite`.

## Kiedy csvw2sqlite, a kiedy inny program

- Zbiór CSVW z kluczami obcymi do SQLite z więzami: `csvw2sqlite`.
- CSV bez metadanych: `sqlite-utils insert baza.db tabela plik.csv --csv --detect-types`.
- Zapytania na plikach bez ładowania: `duckdb`.
- Gotowa baza z plikiem metadanych do przeglądania: `csvw2datasette`.

## Przepisy

### Grupa tabel z kluczem obcym

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2sqlite sklep-metadata.json sklep.sqlite
python3 -c "
import sqlite3; c = sqlite3.connect('sklep.sqlite')
print(c.execute('select sql from sqlite_master where name=\"zamowienia.csv\"').fetchone()[0])
print(c.execute('select l.miasto, z.kwota from \"zamowienia.csv\" z join \"ludzie.csv\" l on l.id = z.klient').fetchall())"
# oczekiwane: FOREIGN KEY(`klient`) REFERENCES `ludzie.csv`(`id`) ON DELETE CASCADE
# oczekiwane: [('Łódź', 120.5), ('Kraków', 99.9)]
```

### Typy kolumn z metadanych

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2sqlite ludzie-metadata.json l.sqlite
python3 -c "
import sqlite3; c = sqlite3.connect('l.sqlite')
print([(r[1], r[2]) for r in c.execute('pragma table_info(\"ludzie.csv\")')])
print(c.execute('select sum(wiek) from \"ludzie.csv\"').fetchone()[0])"
# oczekiwane: [('id', 'INTEGER'), ('imie', 'TEXT'), ('wiek', 'INTEGER'), ('miasto', 'TEXT')]
# oczekiwane: 96
```

### Ponowne uruchomienie zastępuje bazę

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2sqlite ludzie-metadata.json l.sqlite
csvw2sqlite ludzie-metadata.json l.sqlite
python3 -c "import sqlite3; print(sqlite3.connect('l.sqlite').execute('select count(*) from \"ludzie.csv\"').fetchone()[0])"
# oczekiwane: 3
```

Plik docelowy jest tworzony od nowa — tabel dopisanych ręcznie do tej bazy nie będzie. Do istniejącej
bazy dokładaj dane przez `sqlite-utils`.

### Podsumowanie bazy po konwersji

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2sqlite sklep-metadata.json sklep.sqlite
python3 -I "$SKILL_DIR/scripts/podsumowanie-bazy.py" sklep.sqlite
# oczekiwane: "ludzie.csv": liczba wierszy 3; id INTEGER PK
# oczekiwane: "zamowienia.csv": liczba wierszy 2
# oczekiwane: klucz obcy klient -> "ludzie.csv".id (usuwanie: CASCADE)
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no such table: ludzie` | tabela nazywa się jak plik | `"ludzie.csv"` w cudzysłowie |
| błąd przy kluczu obcym | tabela wskazywana nie ma `primaryKey` | dopisz `primaryKey` w metadanych |
| złe dane w bazie | konwersja nie waliduje | najpierw `csvwvalidate` |
| `ON DELETE CASCADE` usuwa zamówienia | więzy z metadanych | przy `PRAGMA foreign_keys=ON` usuwanie klienta kasuje jego wiersze |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/dane-wzorcowe.sh` | gdy potrzebny wzór: tworzy w bieżącym katalogu `ludzie.csv`, `zamowienia.csv`, `ludzie-metadata.json` (jedna tabela z `minimum` i `primaryKey`) i `sklep-metadata.json` (grupa z kluczem obcym `klient` → `ludzie.id`) |
| `references/types-and-constraints.md` | gdy typy w bazie nie zgadzają się z oczekiwaniem, ładowanie kończy się błędem albo planujesz zapytania: mapowanie typów, więzy, komunikaty, praca na tabelach z kropką |
| `scripts/podsumowanie-bazy.py` | po konwersji: tabele, kolumny z typami, klucze, liczby wierszy; kod 1 przy pustej bazie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2sqlite` · danaco-id-0122 · plik `SKILL.md`

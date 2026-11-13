---
name: pwiz
description: "Generuje kod modeli ORM Peewee z istniejącej bazy (pwiz z peewee 4.5.1): klasy tabel z typami pól, kluczami obcymi jako ForeignKeyField, opcjonalnie widoki (-v), wybrane tabele (-t) i kolejność kolumn jak w bazie (-o). Sięgaj po ten skill, gdy trzeba przejąć gotową bazę SQLite klienta w kodzie Pythona, zobaczyć schemat bazy jako modele, przygotować punkt startowy do migracji pwmigrate albo gdy pwiz kończy się błędem psycopg2 postgres driver not found. Sam podgląd schematu daje sqlite-utils lub sqlite3 .schema, modele SQLAlchemy to inny ekosystem."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0195
  program: pwiz
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "peewee 4.5.1"
---

# pwiz

`pwiz` czyta schemat bazy i wypisuje na stdout moduł Pythona z modelami Peewee. Działa ze środowiska
`/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia` (peewee 4.5.1); tym samym Pythonem
importuj wygenerowane modele — systemowy `python3` nie ma peewee.

## Kiedy pwiz, a kiedy inny program

| Zadanie | Program |
|---|---|
| modele Peewee z gotowej bazy, punkt startowy do migracji | `pwiz`, potem `pwmigrate` |
| sam podgląd schematu | `sqlite-utils schema baza.db` albo `sqlite3 baza.db .schema` |
| PostgreSQL | `psql -c '\d'` — w środowisku nie ma sterownika psycopg2, więc pwiz nie połączy się z PostgreSQL ani MySQL |
| projekt na SQLAlchemy lub Django | ich własne narzędzia (Alembic, `inspectdb`) |

## Opcje

| Opcja | Działanie |
|---|---|
| `-e sqlite` | silnik; domyślny jest `postgresql` |
| `-t a,b` | tylko wymienione tabele (tabele z kluczy obcych dochodzą same) |
| `-v` | także widoki jako modele |
| `-o` | kolejność pól jak w tabeli |
| `-I` | pomija kolumny o nieznanym typie zamiast `UnknownField` |
| `-i` | nagłówek z informacją o bazie |
| `-H -p -u -P -s` | host, port, użytkownik, pytanie o hasło, schemat — dla baz sieciowych |

## Przepisy

### Modele z bazy SQLite z kluczem obcym

```bash przepis
python3 -c "
import sqlite3; c = sqlite3.connect('sklep.db')
c.executescript('''create table klienci(id integer primary key, nazwa text not null, miasto text);
create table zamowienia(id integer primary key, klient_id integer references klienci(id),
kwota numeric(10,2), utworzono datetime);''')"
pwiz -e sqlite -o sklep.db > modele.py
grep -E '^class|ForeignKeyField|DecimalField' modele.py
# oczekiwane: class Klienci(BaseModel):
# oczekiwane: klient = ForeignKeyField(column_name='klient_id', field='id', model=Klienci, null=True)
# oczekiwane: kwota = DecimalField(decimal_places=2, max_digits=10, null=True)
```

### Wybrane tabele i widoki

```bash przepis
python3 -c "
import sqlite3; c = sqlite3.connect('b.db')
c.executescript('create table a(id integer primary key); create table b(id integer primary key, a_id integer references a(id)); create table c(x text); create view v as select * from c;')"
pwiz -e sqlite -t b b.db | grep -c '^class [ABC](BaseModel)'
pwiz -e sqlite -v b.db | grep '^class V'
# oczekiwane: 2
# oczekiwane: class V(BaseModel):
```

`-t b` dał modele `A` i `B` (tabela z klucza obcego dochodzi sama), bez `C`.

### Brak pliku i baza sieciowa

```bash przepis
pwiz brak.db 2> blad.txt || echo "kod=$?"
tail -1 blad.txt
# oczekiwane: kod=1
# oczekiwane: psycopg2 postgres driver not found
```

Istniejący plik SQLite pwiz rozpoznaje bez `-e`; literówka w nazwie pliku przełącza go na domyślny
PostgreSQL i kończy się błędem sterownika, który myli trop. Pisz zawsze `-e sqlite`.

### Modele bez zaszytej ścieżki bazy

```bash przepis
python3 -c "
import sqlite3; c = sqlite3.connect('sklep.db')
c.executescript('create table klienci(id integer primary key, nazwa text); create table zam(id integer primary key, klient_id integer references klienci(id)); insert into klienci(nazwa) values (\'Łódzka\');')"
bash "$SKILL_DIR/scripts/generuj-modele.sh" sklep.db modele.py
grep -c 'SqliteDatabase(None)' modele.py
/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python -c "
import modele
modele.database.init('sklep.db', pragmas={'foreign_keys': 1})
print(modele.Klienci.select().count())"
# oczekiwane: zapisano modele.py
# oczekiwane: 1
```

### Kontrola modeli przed użyciem

```bash przepis
python3 -c "
import sqlite3; c = sqlite3.connect('k.db')
c.executescript('create table a(id integer primary key autoincrement, x double); create table b(x text);')"
bash "$SKILL_DIR/scripts/kontrola-modeli.sh" k.db
# oczekiwane: modele: 3
# oczekiwane: A x = UnknownField(null=True)  # double
# oczekiwane: sqlite_sequence
```

## Pliki paczki

- `references/working-with-models.md` — ścieżka bazy w modelach, mapowanie typów i kluczy, zapytania, ponowne generowanie; sięgnij, gdy modele trafiają do kodu projektu.
- `scripts/generuj-modele.sh` — generuje modele i podmienia zaszytą ścieżkę bazy na odroczoną (`SqliteDatabase(None)`).
- `references/type-and-name-mapping.md` — mapowanie typów SQLite na pola Peewee, nazwy klas i pól, tabele bez klucza, `sqlite_sequence`, wartości domyślne; sięgnij, gdy baza ma nietypowe typy lub nazwy.
- `scripts/kontrola-modeli.sh` — wypisuje pola o nieznanym typie, tabele bez klucza głównego i ostrzeżenie o `sqlite_sequence`.

## Weryfikacja wyniku

Zaimportuj modele Pythonem środowiska i policz wiersze:

```bash
/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python -c \
  "import modele; print(modele.Klienci.select().count())"
```

Przejrzyj `UnknownField` (typy spoza Peewee) i nazwy pól kluczy obcych: pwiz obcina `_id`
(`klient_id` → `klient`), a kolumnę zapisuje w `column_name`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwiz` · danaco-id-0195 · plik `SKILL.md`

---
name: pwmigrate
description: "Prowadzi migracje schematu bazy dla Peewee (pwmigrate z peewee 4.5.1, moduł playhouse.migrations): generate z różnicy modele–baza z funkcjami up i down, diff pokazujący rozjazd, initial dla pustej bazy, create z pustym szkieletem, up, down cofające ostatnią migrację, status i fake; historia w tabeli schema_migration, migracja z błędem wycofana w całości. Sięgaj po ten skill, gdy projekt na Peewee potrzebuje zmiany schematu z historią, gdy trzeba sprawdzić, czy modele zgadzają się z bazą, albo cofnąć ostatnią zmianę. Projekty SQLAlchemy mają Alembic, Django manage.py migrate, jednorazowy ALTER robi sqlite3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0196
  program: pwmigrate
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "peewee 4.5.1"
---

# pwmigrate

`pwmigrate` to wbudowany w peewee 4.x moduł migracji (nie osobny pakiet `peewee-migrate`), uruchamiany
ze środowiska `/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia`. Pliki migracji
zapisuje w `./migrations` (zmienia to `-d`), historię trzyma w tabeli `schema_migration` w samej bazie.

## Kiedy pwmigrate, a kiedy inny program

- Projekt na Peewee, zmiana schematu z historią i cofaniem: `pwmigrate`.
- Modele z istniejącej bazy (punkt startowy): `pwiz -e sqlite baza.db > modele.py`.
- SQLAlchemy — Alembic; Django — `manage.py migrate`; nie mieszaj dwóch systemów migracji na jednej bazie.
- Jednorazowa zmiana bez historii: SQL w `sqlite3` albo `psql`.
- PostgreSQL i MySQL: środowisko nie ma `psycopg2` ani `pymysql`, więc działa tylko SQLite.

## Polecenia

```bash
pwmigrate [-c .pwmigrate] BAZA POLECENIE [argumenty]
```

| Polecenie | Działanie |
|---|---|
| `diff MODUL` | rozjazd modeli i bazy; zgodność: `schema matches models.` |
| `generate NAZWA MODUL` | migracja z różnicy, z `up` i `down` |
| `initial MODUL` | pierwsza migracja dla pustej bazy |
| `create NAZWA` | pusty szkielet (`down` zakomentowany — napisz go sam) |
| `up` / `down` | zastosuj oczekujące / cofnij **ostatnią** |
| `status` | `[x]` zastosowane z datą, `[ ]` oczekujące; kod 1, gdy coś czeka (kontrola w CI) |
| `fake` | oznacz oczekujące jako zastosowane bez wykonania |

`BAZA` to istniejący plik SQLite, URL (`sqlite:///nowa.db`, `postgres:///app`) albo kropkowana ścieżka
do obiektu `Database`. Nieistniejący plik `nowa.db` jest brany za moduł Pythona (`cannot import "nowa"`)
— nową bazę podawaj jako `sqlite:///nowa.db`. `MODUL` musi być importowalny: `PYTHONPATH=.`.

## Przepisy

### Zmiana modelu → generate → up → diff → down

```bash przepis
cp "$SKILL_DIR/assets/modele-klienci.py" modele.py
python3 -c "import sqlite3; c=sqlite3.connect('sklep.db'); c.execute('create table klienci(id integer primary key, nazwa text not null)'); c.execute(\"insert into klienci(nazwa) values ('Łódzka')\"); c.commit()"
export PYTHONPATH=.
pwmigrate sklep.db diff modele
pwmigrate sklep.db generate dodaj_email modele > /dev/null
grep -E 'add_column|drop_column' migrations/0001_dodaj_email.py
pwmigrate sklep.db up
pwmigrate sklep.db diff modele
pwmigrate sklep.db down
# oczekiwane: add column klienci.email
# oczekiwane: drop_column('klienci', 'email')
# oczekiwane: applied: 0001_dodaj_email
# oczekiwane: schema matches models.
# oczekiwane: reverted: 0001_dodaj_email
```

### Migracja z błędem jest wycofana w całości

```bash przepis
python3 -c "import sqlite3; sqlite3.connect('b.db').execute('create table klienci(id integer primary key)')"
mkdir migrations && cp "$SKILL_DIR/assets/migracja-z-bledem.py" migrations/0001_nip.py
pwmigrate b.db up || echo "kod=$?"
pwmigrate b.db status || echo "oczekujące, kod=$?"
python3 -c "import sqlite3; print([r[1] for r in sqlite3.connect('b.db').execute('pragma table_info(klienci)')])"
# oczekiwane: error: no such table: brak_tabeli
# oczekiwane: kod=2
# oczekiwane: [ ] 0001_nip
# oczekiwane: oczekujące, kod=1
# oczekiwane: ['id']
```

Pierwsza zmiana (`nip`) też nie została — na SQLite i PostgreSQL DDL jest transakcyjny. Na MySQL
częściowa migracja zostaje, więc tam dziel zmiany na małe pliki.

### Nowa baza z modeli i kolumna NOT NULL bez wartości domyślnej

```bash przepis
cp "$SKILL_DIR/assets/modele-klienci.py" modele.py
PYTHONPATH=. pwmigrate sqlite:///nowa.db initial modele > /dev/null
pwmigrate sqlite:///nowa.db up
cat > migrations/0002_kraj.py <<'PY'
from peewee import *
def up(migrator, db):
    migrator.migrate(migrator.add_column('klienci', 'kraj', CharField(max_length=2)))
PY
pwmigrate sqlite:///nowa.db up 2>&1 || echo "kod=$?"
# oczekiwane: applied: 0001_initial
# oczekiwane: kod=2
# oczekiwane: error: kraj is not null but has no default
```

Kolumna obowiązkowa w tabeli z danymi: `default='PL'` albo trzy kroki — dodaj z `null=True`,
uzupełnij dane, `migrator.add_not_null('klienci', 'kraj')`.

### Próba cyklu up-down-up na kopii

```bash przepis
python3 -c "import sqlite3; c=sqlite3.connect('s.db'); c.execute('create table klienci(id integer primary key, nazwa text)'); c.execute(\"insert into klienci(nazwa) values ('Łódzka')\"); c.commit()"
mkdir migrations
cat > migrations/0001_kraj.py <<'PY'
from peewee import *
def up(migrator, db):
    migrator.migrate(migrator.add_column('klienci', 'kraj', CharField(max_length=2, default='PL')))
def down(migrator, db):
    migrator.migrate(migrator.drop_column('klienci', 'kraj'))
PY
bash "$SKILL_DIR/scripts/proba-migracji.sh" s.db
pwmigrate s.db status || echo "oryginał bez zmian, kod=$?"
# oczekiwane: cykl up-down-up zgodny
# oczekiwane: oryginał bez zmian, kod=1
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/modele-klienci.py` | wzór modułu modeli z `SqliteDatabase(None)` do `diff` i `generate` |
| `assets/migracja-z-bledem.py` | wzór ręcznej migracji z `up` i `down`; pokazuje wycofanie całości przy błędzie |
| `references/migrator-operations.md` | wszystkie operacje migratora, migracje danych, ograniczenia `down` i `alter_column_type` na SQLite |
| `scripts/proba-migracji.sh` | cykl up-down-up na tymczasowej kopii bazy z porównaniem liczby wierszy |
| `references/existing-database.md` | gdy projekt przejmuje bazę z danymi: migracja początkowa i `fake`, skutki `up` i `down`, indeks na kluczu obcym, kontrola w CI |
| `scripts/punkt-startowy.sh` | gdy trzeba jednym poleceniem wprowadzić pwmigrate do istniejącej bazy SQLite (modele, `initial`, `fake`, status, `diff`) |

### Punkt startowy w istniejącej bazie

```bash przepis
python3 -c "import sqlite3; c=sqlite3.connect('stara.db'); c.executescript('create table klienci(id integer primary key, nazwa text not null); insert into klienci(nazwa) values (\'A\');')"
bash "$SKILL_DIR/scripts/punkt-startowy.sh" stara.db
bash "$SKILL_DIR/scripts/punkt-startowy.sh" stara.db || echo "kod=$?"
# oczekiwane: faked: 0001_initial
# oczekiwane: [x] 0001_initial
# oczekiwane: modele.py już istnieje
# oczekiwane: kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cannot import "nowa"` | nieistniejący plik bazy brany za moduł | `sqlite:///nowa.db` |
| `requires a models module` | `generate`/`initial`/`diff` bez modułu modeli | `PYTHONPATH=. pwmigrate baza.db diff modele` |
| `down` nic nie cofa | szkielet z `create` ma `down` zakomentowany | napisz `down` przed `up` |
| `diff` chce dodać indeks na kluczu obcym | SQLite nie zakłada indeksu na `REFERENCES`, Peewee go oczekuje | zostaw w migracji albo usuń z pliku świadomie |
| `psycopg2 … not found` | baza sieciowa, brak sterownika | tylko SQLite na tym serwerze |
| migracje w złym miejscu | `./migrations` względem bieżącego katalogu | uruchamiaj z katalogu projektu albo `-d` |

Dobra migracja: jedna zmiana logiczna na plik, opisowa nazwa, przetestowane `up` → `down` → `up` na
kopii bazy, po wszystkim `diff` = `schema matches models.` i ta sama liczba wierszy przed i po.
Poświadczenia baz sieciowych trzymaj w pliku `.pwmigrate` (`-c`), nie w wierszu poleceń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwmigrate` · danaco-id-0196 · plik `SKILL.md`

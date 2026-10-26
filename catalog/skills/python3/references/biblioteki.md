---
skill: python3
danaco-id: danaco-id-0841
program: python3
plik: references/biblioteki.md
temat: "Biblioteki środowiska narzedzia: peewee z migracjami, cbor2, python-dotenv, click, hypothesis, sortedcontainers, cffi"
---

# Biblioteki środowiska narzedzia

## Kiedy czytać ten plik

Czytaj, gdy skrypt ma korzystać z biblioteki środowiska `narzedzia` innej niż PyYAML, packaging
i pathspec (te opisuje `SKILL.md`), albo gdy trzeba zmienić schemat istniejącej bazy peewee.
Wszystkie wyniki poniżej sprawdzono na danaco-nexus 10.10.2026.

## peewee: model z istniejącej bazy i nowa kolumna

```bash
pwiz -e sqlite stan.db > modele.py      # klasy Model z tabel istniejącej bazy
```

```python
from playhouse.migrate import SqliteMigrator, migrate
import peewee as pw
db = pw.SqliteDatabase("stan.db")
migrate(SqliteMigrator(db).add_column("plik", "rozmiar", pw.IntegerField(null=True)))
```

Nowa kolumna w istniejącej tabeli musi mieć `null=True` albo `default`. `pwiz -e postgresql baza`
działa też dla PostgreSQL. Rekord na słownik (np. do JSON): `playhouse.shortcuts.model_to_dict`.

## cbor2: zwarty zapis wyników pośrednich

```python
import cbor2, datetime
dane = cbor2.dumps(rekordy)                     # 1000 rekordów: 28 613 B zamiast 48 780 B JSON
cbor2.dumps(datetime.datetime(2026, 9, 29, 12, 0))                                  # CBOREncodeError: naive datetime
cbor2.dumps(datetime.datetime(2026, 9, 29, 12, 0), timezone=datetime.timezone.utc)   # działa
```

CBOR zachowuje `bytes`, `set` i `datetime` ze strefą. Podgląd pliku w powłoce: `cbor2 wynik.cbor`
(opcje `-k` sortuje klucze, `-p` ładny wydruk).

## python-dotenv: plik .env bez zmiany środowiska

```python
from dotenv import dotenv_values, load_dotenv
konf = dotenv_values(".env")        # słownik, os.environ bez zmian
load_dotenv(".env")                 # nie nadpisuje zmiennych już ustawionych w powłoce
load_dotenv(".env", override=True)  # nadpisuje
```

Przy `TRYB=z_powloki` w powłoce i `TRYB=z_pliku` w pliku `load_dotenv` zostawia `z_powloki`.
Z powłoki: `dotenv -f .env run -- polecenie`. Nie używaj `dotenv list` ani `get` na plikach
z sekretami — wypisują wartości, a straż sekretów serwera odrzuca takie polecenia. Obecność klucza
sprawdzaj `grep -o '^NAZWA=' .env`.

## click: małe CLI z walidacją

```python
import click
@click.command()
@click.argument("plik", type=click.Path(exists=True))
@click.option("--limit", "-n", default=10, show_default=True, help="Ile wierszy")
def pokaz(plik, limit):
    """Pokazuje początek pliku."""
```

Nieistniejący plik kończy się kodem 2 i komunikatem `Invalid value for 'PLIK'` bez własnego kodu
walidacji; docstringi stają się pomocą `--help`.

## hypothesis: testy własności

```python
from hypothesis import given, strategies as st
import yaml
@given(st.text())
def test_yaml(s):
    assert yaml.safe_load(yaml.safe_dump(s, allow_unicode=True)) == s
```

Uruchamiaj `HYPOTHESIS_STORAGE_DIRECTORY="$TMPDIR/hypothesis" pytest -q -p no:cacheprovider`, żeby
katalog `.hypothesis/` nie powstał w projekcie. Ten test nie przechodzi: znak `\x85` (NEL) wraca
z YAML jako spacja — do dowolnego tekstu i danych binarnych używaj JSON albo CBOR.

## sortedcontainers i cffi

```python
from sortedcontainers import SortedList
sl = SortedList([5, 1, 3]); sl.add(2); list(sl.irange(2, 4))   # [2, 3]
from cffi import FFI
ffi = FFI(); ffi.cdef("size_t strlen(const char*);")
ffi.dlopen(None).strlen(b"Danaco")                               # 6
```

`SortedList` utrzymuje porządek przy wstawianiu (kolejka priorytetów, przedziały czasu); `cffi`
w trybie ABI wywołuje funkcje bibliotek `.so` bez kompilacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python3` · danaco-id-0841 · plik `references/biblioteki.md`

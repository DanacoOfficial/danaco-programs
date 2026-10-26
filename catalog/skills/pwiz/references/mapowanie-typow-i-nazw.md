---
skill: pwiz
danaco-id: danaco-id-0195
program: pwiz
plik: references/mapowanie-typow-i-nazw.md
temat: "Mapowanie typów SQLite na pola Peewee, nazwy klas i pól, tabele bez klucza, sqlite_sequence, wartości domyślne oraz kontrola modeli skryptem"
---

# Mapowanie typów i nazw w pwiz

## Kiedy czytać ten plik

Czytaj go, gdy wygenerowane modele mają zastąpić ręcznie pisany kod, gdy baza klienta ma nietypowe typy
kolumn, nazwy tabel ze spacjami lub polskimi literami, tabele bez klucza głównego albo gdy trzeba szybko
ocenić, ile pracy ręcznej wymaga import schematu. Zapisy sprawdzono na serwerze (peewee 4.5.1) na bazie
SQLite z 18 typami kolumn, tabelą o nazwie ze spacją, nazwą zarezerwowaną i indeksem wielokolumnowym.

## Typy kolumn

| Typ w SQLite | Pole Peewee | Uwagi |
|---|---|---|
| `integer`, `smallint` | `IntegerField` | `smallint` nie ma własnego pola |
| `bigint` | `BigIntegerField` | |
| `real`, `float` | `FloatField` | |
| `text` | `TextField` | |
| `varchar(50)`, `char(3)` | `CharField(max_length=50)`, `CharField(max_length=3)` | długość zostaje |
| `blob` | `BlobField` | |
| `boolean` | `BooleanField` | |
| `date`, `datetime`, `time` | `DateField`, `DateTimeField`, `TimeField` | |
| `numeric` | `DecimalField` bez precyzji | |
| `decimal(8,3)` | `DecimalField(decimal_places=3, max_digits=8)` | |
| `double`, `json`, `timestamp` | `UnknownField(null=True)  # double` | typ zostaje w komentarzu |

`UnknownField` to klasa zastępcza zdefiniowana w wygenerowanym pliku; model z takim polem nie zapisze
tej kolumny poprawnie. Opcja `-I` pomija takie kolumny (i klasę zastępczą) w wyniku, więc kolumn `double`,
`json` i `timestamp` w modelu nie będzie. Decyzja: pole zastąp ręcznie (`FloatField`, `TextField`,
`DateTimeField`) albo użyj `-I` tylko do odczytu.

## Nazwy

| W bazie | W modelu |
|---|---|
| tabela `Dane Różne` | klasa `Daneróżne`, `table_name = 'Dane Różne'` |
| tabela `bez_klucza` | klasa `BezKlucza`, `table_name = 'bez_klucza'` |
| tabela `z_nulem` | klasa `ZNulem` |
| kolumna `group` (słowo zastrzeżone w SQL) | pole `group = TextField(null=True)` |
| klucz główny `id integer primary key` | pole pominięte (Peewee dodaje `id` samo) |

Nazwy klas z polskimi literami i spacjami zamienione na nazwę klasy są poprawne w Pythonie 3, ale
mylące; w kodzie projektu rozważ ręczną zmianę nazwy klasy, zachowując `table_name`.

## Klucze, indeksy, wartości domyślne

- Tabela bez klucza głównego dostaje w `Meta` zapis `primary_key = False`; modele takich tabel nie
  mają pola `id`.
- `unique` w definicji kolumny daje `unique=True`; indeks wielokolumnowy trafia do
  `Meta.indexes = ((('group', 'nazwa_pelna'), False),)`, gdzie `False` oznacza indeks bez `UNIQUE`.
- `not null default 5` daje `IntegerField(constraints=[SQL("DEFAULT 5")])` bez `null=True`; tekstowa
  wartość domyślna `"x"` jest zapisana jako `SQL("DEFAULT '\"x\"'")`, czyli razem z cudzysłowami.
  Wartość domyślna działa w bazie, a nie w `Model.create()`.

## Tabela systemowa sqlite_sequence

Baza z kolumną `AUTOINCREMENT` ma tabelę `sqlite_sequence`; `pwiz` generuje dla niej model
`SqliteSequence` z polami `BareField` i `primary_key = False`. Pomiń go: wybierz tabele przez `-t`
(`pwiz -e sqlite -t order,z_nulem baza.db` zwraca tylko te dwa modele) albo usuń klasę z pliku.

## Kontrola modeli

`bash "$SKILL_DIR/scripts/kontrola-modeli.sh" baza.db` generuje modele w pamięci i wypisuje: liczbę modeli,
pola o nieznanym typie (z nazwą klasy i typem z komentarza), tabele bez klucza głównego oraz ostrzeżenie
o `sqlite_sequence`. Kod wyjścia to 0, gdy skrypt dobiegł końca, 1 przy braku pliku bazy, 2 przy błędnym
wywołaniu. Wynik służy do decyzji, czy modele wystarczą bez ręcznych poprawek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwiz` · danaco-id-0195 · plik `references/mapowanie-typow-i-nazw.md`

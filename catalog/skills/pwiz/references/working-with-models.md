---
skill: pwiz
danaco-id: danaco-id-0195
program: pwiz
plik: references/working-with-models.md
temat: "Modele wygenerowane przez pwiz w praktyce: ścieżka bazy, klucze obce, widoki, złożone klucze, zapytania, ponowne generowanie"
---

# Praca z modelami wygenerowanymi przez pwiz

## Kiedy czytać ten plik

Gdy wygenerowany `modele.py` ma trafić do kodu projektu, zachowuje się inaczej niż schemat bazy
(brak tabeli, klucz złożony, widok) albo trzeba go odświeżyć po zmianie bazy.

Wszystkie przykłady uruchamiano Pythonem środowiska
`/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python` na bazie `sklep.db`
z tabelami `klienci`, `zamowienia` (klucz obcy do klientów, `numeric(10,2)`), `pozycje` (klucz złożony)
i widokiem `v_sumy`.

## Zaszyta ścieżka bazy to pułapka

`pwiz` zapisuje w modelach `database = SqliteDatabase('sklep.db')` — ścieżkę względną. Import modułu
z innego katalogu **tworzy pusty plik `sklep.db`** i kończy się `OperationalError: no such table: klienci`,
a w katalogu zostaje śmieć. Zamień wiersz na odroczoną bazę i zainicjuj ją w kodzie aplikacji:

```python
import modele
modele.database.init("/pełna/ścieżka/sklep.db", pragmas={"foreign_keys": 1})
```

`scripts/generuj-modele.sh` robi podmianę przy generowaniu. Pragma `foreign_keys` jest potrzebna, bo SQLite
domyślnie nie pilnuje kluczy obcych: z nią `Zamowienia.create(klient=99, …)` kończy się
`IntegrityError: FOREIGN KEY constraint failed`, bez niej wstawia wiersz-sierotę.

## Co pwiz robi z typami i kluczami

| W bazie | W modelu |
|---|---|
| `klient_id integer references klienci(id)` | `klient = ForeignKeyField(column_name='klient_id', …)` — w kodzie `z.klient.nazwa`, w SQL kolumna `klient_id` |
| `numeric(10,2)` | `DecimalField(decimal_places=2, max_digits=10)` — wartości to `decimal.Decimal` |
| `datetime` | `DateTimeField` — wartości to `datetime.datetime` (tekst `2026-01-02 10:00:00` w bazie) |
| `boolean default 1` | `BooleanField(constraints=[SQL("DEFAULT 1")])` — domyślna działa tylko w bazie, nie w `create()` |
| klucz główny złożony | `primary_key = CompositeKey('sku', 'zamowienie')` w `Meta` |
| indeks z `unique` | `unique=True`, indeks zwykły `index=True`, wielokolumnowy w `Meta.indexes` |
| widok (`-v`) | model z `primary_key = False`, kolumny wyliczane jako `BareField` |

`BareField` nie ma typu — suma z widoku wraca jako liczba SQLite, a nie `Decimal`. Przelicz ją sam.

## Zapytania na wygenerowanych modelach

```python
from modele import *
from peewee import fn

q = (Klienci.select(Klienci.nazwa, fn.SUM(Zamowienia.kwota).alias("suma"))
     .join(Zamowienia).group_by(Klienci.nazwa).order_by(Klienci.nazwa))
[(r.nazwa, r.suma) for r in q]          # [('Krakowska', 5), ('Łódzka', 30.5)]
Zamowienia.get(Zamowienia.id == 1).klient.nazwa    # 'Łódzka' (drugie zapytanie)
VSumy.select().count()                  # 2
```

Dostęp `z.klient` w pętli robi zapytanie na każdy wiersz; przy wielu wierszach dołącz tabelę:
`Zamowienia.select(Zamowienia, Klienci).join(Klienci)`.

## Typy nieznane i ponowne generowanie

- Kolumna o typie spoza Peewee (np. `jsonb`, `geometry`) dostaje `UnknownField`; `-I` pomija takie
  kolumny — dobre do podglądu, zła do modeli używanych do zapisu (utrata kolumny).
- Nie edytuj `modele.py` ręcznie, jeśli baza będzie się zmieniać: kolejne uruchomienie `pwiz` nadpisze
  zmiany. Własne metody dziedzicz w osobnym module (`class Zamowienie(modele.Zamowienia)`), a model
  trzymaj jako generowany pochodny plik.
- Po zmianie schematu migracją (`pwmigrate`) wygeneruj modele ponownie i porównaj
  (`diff stary.py nowy.py`); rozjazd między modelami a bazą pokazuje `pwmigrate BAZA diff modele`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwiz` · danaco-id-0195 · plik `references/working-with-models.md`

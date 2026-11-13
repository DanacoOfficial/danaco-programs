---
skill: pwmigrate
danaco-id: danaco-id-0196
program: pwmigrate
plik: references/existing-database.md
temat: "Wprowadzenie pwmigrate do istniejącej bazy z danymi: migracja początkowa, fake, skutki up i down, indeks na kluczu obcym, kontrola w CI"
---

# pwmigrate w istniejącej bazie

## Kiedy czytać ten plik

Czytaj go, gdy projekt przejmuje bazę SQLite z danymi, w której nie było dotąd migracji, gdy trzeba
ocenić ryzyko `down` na migracji początkowej albo gdy `diff` zgłasza zmiany, których nikt nie wprowadzał.
Zapisy sprawdzono na serwerze (peewee 4.5.1) na bazie z dwiema tabelami i danymi.

## Punkt startowy: modele, initial, fake

1. `pwiz -e sqlite -o baza.db` daje modele; zaszytą ścieżkę bazy zastąp `SqliteDatabase(None)`
   (robi to `scripts/generuj-modele.sh` z paczki `pwiz`, a `punkt-startowy.sh` robi to samo `sed`-em).
2. `PYTHONPATH=. pwmigrate baza.db initial modele` zapisuje `migrations/0001_initial.py` z
   `create_tables` dla każdej tabeli i `down` kasującym tabele.
3. `pwmigrate baza.db fake` oznacza migrację jako zastosowaną bez wykonania (`faked: 0001_initial`);
   `pwmigrate baza.db status` pokazuje wtedy `[x] 0001_initial` z datą.

`bash "$SKILL_DIR/scripts/punkt-startowy.sh" baza.db` wykonuje te kroki, a na końcu wypisuje status i
`diff`. Skrypt odmawia pracy (kod 1), gdy w bieżącym katalogu jest już `modele.py` albo `migrations`.

Na bazie bez żadnych migracji `status` nic nie wypisuje i zwraca kod 0; po `initial` bez `fake` zwraca
`[ ] 0001_initial` i kod 1.

## Co się stanie bez fake

`up` migracji początkowej na bazie, w której tabele już istnieją, kończy się `applied: 0001_initial`:
istniejące tabele i dane zostają (po `up` w tabeli `klienci` nadal są 2 wiersze). Mimo to używaj `fake`,
aby w historii nie było migracji, która zakłada, że tworzy tabele.

## Ryzyko down na migracji początkowej

`down` migracji `0001_initial` wykonuje `drop_table` dla wszystkich tabel. Po dwóch kolejnych `down`
(cofnięciu `0002_dodaj_email`, potem `0001_initial`) w bazie zostaje tylko tabela `schema_migration`, a dane
klientów są utracone. Nie cofaj migracji początkowej na bazie z danymi; przed każdym `down` zrób kopię
pliku bazy albo użyj `scripts/proba-migracji.sh` na kopii.

## Indeks na kluczu obcym w diff i generate

`diff` na bazie z modelami z `pwiz` zgłasza `add index zam (klient_id)`, ponieważ Peewee oczekuje
indeksu na kluczu obcym, a SQLite go nie zakłada. Pierwsza migracja z `generate` po zmianie modelu
zawiera więc także `add_index('zam', ('klient_id',))` i odpowiadające mu `drop_index('zam', 'zam_klient_id')`
w `down`. Pozostaw to świadomie albo usuń z pliku migracji przed `up`. Komunikat `skipped: BaseModel (no fields)`
dotyczy klasy bazowej i jest normalny.

## Kolejne zmiany

Po punkcie startowym zmieniaj modele i wykonuj `generate NAZWA modele`, `up`, `diff modele`
(oczekiwane: `schema matches models.` lub tylko indeks z poprzedniej sekcji). Wynik pliku
`0002_dodaj_email.py`: `add_column('klienci', 'email', CharField(null=True, max_length=100))` w `up`
i `drop_column` w `down`.

## Kontrola w CI

`pwmigrate baza.db status` zwraca kod 1, gdy jakaś migracja czeka na zastosowanie, i 0, gdy wszystkie są
zastosowane lub nie ma żadnych. Zastosuj ją po `up` na kopii bazy testowej, aby wykryć zapomniane pliki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwmigrate` · danaco-id-0196 · plik `references/existing-database.md`

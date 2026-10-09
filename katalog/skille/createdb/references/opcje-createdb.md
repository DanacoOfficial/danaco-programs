---
skill: createdb
danaco-id: danaco-id-0114
program: createdb
plik: references/opcje-createdb.md
temat: "Opcje createdb: właściciel, szablon, kodowanie, kolacja ICU, połączenie z klastrem; typowe błędy"
---

# Opcje `createdb`

## Kiedy czytać ten plik

Czytaj go, gdy zakładasz bazę z określonym właścicielem, kodowaniem albo polskim sortowaniem, gdy kopiujesz
bazę z szablonu, gdy `createdb` kończy się błędem niezgodności kolacji albo gdy trzeba połączyć się z
klastrem projektu zamiast z domyślnym.

## Składnia

```bash
createdb [opcje] NAZWA_BAZY
createdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -O sklep_app -E UTF8 --locale-provider=icu --icu-locale=pl-PL -T template0 sklep
```

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-h KATALOG` | katalog gniazda (lub nazwa komputera) serwera |
| `-p PORT` | port serwera |
| `-U ROLA` | rola, jako która `createdb` się łączy |
| `-O ROLA` | właściciel nowej bazy; rola musi już istnieć |
| `-T SZABLON` | szablon bazy (`template0`, `template1` albo własna baza wzorcowa) |
| `-E KODOWANIE` | kodowanie znaków, na przykład `UTF8` |
| `--locale-provider=icu` | dostawca kolacji ICU |
| `--icu-locale=pl-PL` | język ICU dla sortowania; z `-T template0` |
| `--version` | wersja programu |

Wywołanie bez `-h` i `-p` łączy się z domyślnym gniazdem w `/var/run/postgresql`. Klastry projektów na tym
serwerze mają własne gniazdo, więc `-h` i `-p` (albo zmienne `PGHOST` i `PGPORT`) są obowiązkowe.

## Właściciel bazy

Rola podana w `-O` musi istnieć. Najpierw załóż ją programem `createuser`, potem bazę:

```bash
createuser --login sklep_app
createdb -O sklep_app sklep
```

Kolejność odwrotna kończy się błędem `role "sklep_app" does not exist`.

## Kolacja ICU i szablon

Kolacja ICU inna niż w szablonie (na przykład `--icu-locale=pl-PL` przy szablonie z innym językiem) wymaga
`-T template0`. Bez tego `createdb` kończy się błędem niezgodności z `template1`.

Przykład potwierdzony na klastrze próbnym: `createdb -O sklep_app -E UTF8 --locale-provider=icu
--icu-locale=pl-PL -T template0 sklep` utworzył bazę, w której „Ala, Łódź, Zenon, Żaba” sortują się po
polsku.

## Kopia bazy z szablonu

`-T baza_wzorcowa` kopiuje istniejącą bazę wraz z tabelami i danymi. Baza wzorcowa nie może mieć w tym czasie
aktywnych połączeń. Szablon `template1` bywa zmieniany przez administratora; do czystej bazy używaj
`template0`.

## Kiedy nie `createdb`

| Sytuacja | Wybór |
|---|---|
| baza bez serwera dla prostego narzędzia lub testu | `sqlite3` albo `duckdb` |
| baza dla MySQL lub MariaDB | `mariadb -e 'CREATE DATABASE ...'` |
| usunięcie bazy | `dropdb` |
| bardziej złożone ustawienia bazy (rozszerzenia, schematy) | `psql` |

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd niezgodności kolacji z `template1` | ICU inne niż w szablonie | `-T template0` |
| brak serwera pod `/var/run/postgresql` | bez `-h` i `-p` | `-h KATALOG_GNIAZDA -p PORT` albo `PGHOST` i `PGPORT` |
| `role "..." does not exist` | rola z `-O` nie istnieje | najpierw `createuser` |
| `database "..." already exists` | baza o tej nazwie istnieje | inna nazwa albo `dropdb` |
| błąd kopiowania szablonu | aktywne połączenia do szablonu | zakończ sesje |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `createdb` · danaco-id-0114 · plik `references/opcje-createdb.md`

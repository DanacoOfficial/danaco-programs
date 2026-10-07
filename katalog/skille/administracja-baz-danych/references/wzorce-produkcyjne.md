# administracja-baz-danych — wzorce produkcyjne, format DSN, migracje wielosilnikowe

## Format `DATABASE_URL` per silnik bazy dla `dbmate`

Potwierdzony w SKILL.md schemat `postgres://` — `dbmate` wspiera też inne silniki przez ten sam
mechanizm zmiennej `DATABASE_URL`, tylko z innym schematem URI:

| Silnik | Schemat DSN | Przykład |
|---|---|---|
| PostgreSQL | `postgres://` / `postgresql://` | `postgres://user@host:5432/baza?sslmode=disable` |
| MySQL/MariaDB | `mysql://` | `mysql://user:haslo@host:3306/baza` |
| SQLite | `sqlite:` | `sqlite:sciezka/do/pliku.db` |
| ClickHouse | `clickhouse://` | `clickhouse://user@host:9000/baza` |

`--driver` (SKILL.md sekcja 3) pozwala wymusić sterownik niezależnie od schematu URL, gdy oba nie
zgadzają się automatycznie — rzadki przypadek, ale udokumentowana furtka na niejednoznaczne DSN.

## Migracje `dbmate` w pipeline CI/CD — wzorzec bezpiecznego wdrożenia

```bash
dbmate wait               # czekaj az baza produkcyjna klienta odpowie (przepis 4.5)
dbmate status             # zaloguj stan PRZED zmiana - dowod na wypadek problemu
dbmate up                 # zastosuj nowe migracje
dbmate status             # potwierdz stan PO zmianie
```
Ten czteroetapowy wzorzec (czekaj → zaloguj stan przed → zastosuj → zaloguj stan po) daje PEŁNY
ślad audytowy każdego wdrożenia schematu na środowisku klienta — przy problemie po wdrożeniu jasne
jest DOKŁADNIE, które migracje zostały zastosowane i w jakiej kolejności, bez zgadywania z samych
logów aplikacji.

## `usql` — polecenia wewnętrzne wspólne dla wielu silników (`\d`, `\dt`, `\l`)

`usql` naśladuje polecenia wewnętrzne `psql` (odwrotny ukośnik) NIEZALEŻNIE od silnika bazy pod
spodem — `\dt` (lista tabel), `\d NAZWA` (opis tabeli), `\l` (lista baz), `\c BAZA` (przełączenie
połączenia) działają zarówno na PostgreSQL, jak i (w zakresie wspieranym przez dany silnik) na
MySQL/SQLite — dokładnie ta jednolitość poleceń wewnętrznych, obok wspólnej składni `-c`
potwierdzonej w SKILL.md (przepisy 4.7/4.8), jest głównym powodem wyboru `usql` zamiast osobnego
klienta per silnik przy pracy z KLIENTAMI mającymi różne bazy danych w różnych projektach.

## pgBadger — praca przyrostowa na rosnącym dzienniku produkcyjnym

```bash
pgbadger --last-parsed stan.tmp --incremental -O katalog_wyjsciowy/ dziennik.log
```
Dla dziennika PRODUKCYJNEGO klienta (rosnącego ciągle, nie jednorazowego zrzutu jak w przepisach
głównego pliku), tryb `--incremental` z `--last-parsed` (plik znacznika pozycji) pozwala uruchamiać
`pgbadger` CYKLICZNIE (np. co godzinę z crona) i przetwarzać TYLKO nowe wpisy od ostatniego
przebiegu, zamiast za każdym razem parsować cały, coraz większy plik od początku — nietestowane
osobno w tej krótkiej sesji (dziennik testowy był jednorazowy i mały), ale udokumentowana,
standardowa flaga narzędzia dla zastosowania ciągłego monitoringu zamiast jednorazowego audytu.

## Kiedy własny prywatny klaster PostgreSQL, a kiedy SQLite do samych testów narzędzia

Dla przepisów SKILL.md wymagających REALNEGO dziennika zapytań (`pgbadger`, sekcja 4.10-4.12) albo
mechanizmów specyficznych dla PostgreSQL (`pg_dump` pod `dbmate dump`), prywatny klaster `initdb`
jest KONIECZNY — SQLite nie generuje dziennika zapytań w formacie zrozumiałym dla `pgbadger` (to
narzędzie WYŁĄCZNIE dla PostgreSQL, nazwa mówi wprost). Dla samego potwierdzenia, że `usql`/`dbmate`
w ogóle DZIAŁAJĄ (bez potrzeby testowania funkcji specyficznych dla PostgreSQL), plik SQLite
(przepis 4.8 głównego pliku) jest szybszym, tańszym wyborem — zero procesu serwerowego do
uruchomienia i zatrzymania, tylko pojedynczy plik na dysku.

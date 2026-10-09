---
skill: dropdb
danaco-id: danaco-id-0128
program: dropdb
plik: references/bezpieczne-usuwanie-bazy.md
temat: "Bezpieczne usuwanie bazy: sprawdzenie celu, sesje i opcja -f, kopia przed usunięciem, alternatywy, usuwanie całego klastra"
---

# Bezpieczne usuwanie bazy PostgreSQL

## Kiedy czytać ten plik

Czytaj go przed każdym usunięciem bazy innej niż świeżo założona baza próbna, gdy `dropdb` odmawia z powodu
sesji, gdy trzeba rozstrzygnąć, czy w ogóle usuwać bazę, i gdy usuwany ma być cały klaster. Kopie i odtwarzanie
opisuje `references/kopia-i-odtworzenie.md`, a przepisy `SKILL.md`.

## Nieodwracalność

`dropdb` wykonuje `DROP DATABASE`. Nie ma kosza ani cofnięcia. Pliki bazy znikają z katalogu danych, więc
odzyskanie jest możliwe tylko z kopii zapasowej. Dlatego przed usunięciem bazy, która zawiera cokolwiek
cennego, wykonaj `pg_dump -Fc -d baza -f baza.dump` i sprawdź, że plik nie jest pusty.

Jeżeli dla zasobu nie istnieje zatwierdzona automatyzacja kopii ani punkt cofnięcia w planie zadania, nie
zastępuj ich własną, trwałą kopią tylko dla porządku: ustal ze zleceniodawcą, czy kopia jest wymagana. Kopia
robocza w `$TMPDIR` na czas operacji jest dopuszczalna i ginie razem z katalogiem tymczasowym.

## Sprawdzenie celu

Bez `-h KATALOG_GNIAZDA -p PORT` `dropdb` łączy się z domyślnym gniazdem, a nie z klastrem projektu.
Zanim usuniesz bazę, potwierdź cel tymi samymi parametrami:

```bash
psql -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -l
dropdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --if-exists sklep_test
```

Zasady:

1. Podawaj `-h` i `-p` jawnie albo ustaw `PGHOST` i `PGPORT` i sprawdź je poleceniem `echo`.
2. Wypisz listę baz (`psql -l`) i upewnij się, że usuwana nazwa jest tą, o którą chodzi.
3. Nigdy nie usuwaj bazy, której nazwy nie podał zleceniodawca ani która nie jest oczywistą bazą próbną.
4. Nazwy baz tymczasowych nadawaj z przedrostkiem testowym (na przykład `sklep_test`), żeby uniknąć pomyłki.

## Sesje i opcja -f

`dropdb` odmawia usunięcia bazy, do której są podłączone sesje, komunikatem, że baza jest używana przez innych
użytkowników. Opcja `-f` (`--force`) najpierw rozłącza aktywne sesje i dopiero potem usuwa bazę.

Przed `-f` ustal, kto jest podłączony:

```sql
SELECT pid, usename, state, left(query, 50)
FROM pg_stat_activity
WHERE datname = 'sklep_test' AND pid <> pg_backend_pid();
```

Procedura:

1. Jeśli sesje należą do aplikacji, zatrzymaj aplikację lub poproś właściciela o rozłączenie.
2. Sesje `idle in transaction` zostawione przez skrypty zamykaj `pg_cancel_backend(pid)` (przerwanie
   zapytania), a `pg_terminate_backend(pid)` dopiero po uzgodnieniu z właścicielem aplikacji.
3. `-f` użyj, gdy rozłączenie sesji jest zamierzone, na przykład przy bazie próbnej. Upewnij się, że to nie
   baza produkcyjna projektu.

## IF EXISTS w skryptach

`--if-exists` sprawia, że brak bazy nie jest błędem (serwer wypisuje tylko informację, że baza nie istnieje, i
pomija usuwanie; kod wyjścia 0). To właściwy tryb dla skryptów sprzątających bazy tymczasowe, które mogły już
zostać usunięte. W skryptach, które mają zgłosić błąd, gdy baza nie istnieje, nie używaj tej opcji.

## Alternatywy dla usunięcia bazy

| Potrzeba | Rozwiązanie |
|---|---|
| wyczyścić dane, zachować bazę i jej ustawienia | `TRUNCATE` tabel w `psql` |
| wyczyścić schemat | `DROP SCHEMA nazwa CASCADE` w `psql` |
| odtworzyć bazę od zera z kopii | `dropdb`, `createdb`, `pg_restore` |
| usunąć cały testowy klaster | `pg_ctl stop`, a katalog danych poleceniem `rm` (do kosza) |

## Usuwanie całego klastra próbnego

Cały klaster próbny usuwa się, zatrzymując serwer i usuwając katalog danych:

1. `pg_ctl -D dane stop -m fast`.
2. Usuń katalog danych poleceniem `rm`, które przenosi go do kosza serwera. Nie używaj `sudo rm`, bo kasuje od
   razu.
3. Zaktualizuj `README.md` katalogu, jeśli klaster był w nim opisany.

## Po usunięciu

Potwierdź wynik zapytaniem do katalogu systemowego:

```sql
SELECT count(*) FROM pg_database WHERE datname = 'sklep_test';
```

Wynik 0 oznacza, że bazy nie ma. Jeśli aplikacja nadal próbuje się łączyć, zaktualizuj jej konfigurację lub
zatrzymaj ją. Odnotuj w raporcie, co usunięto, z którego klastra i czy przed usunięciem powstała kopia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropdb` · danaco-id-0128 · plik `references/bezpieczne-usuwanie-bazy.md`

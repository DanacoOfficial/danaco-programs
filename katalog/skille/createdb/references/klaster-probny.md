---
skill: createdb
danaco-id: danaco-id-0114
program: createdb
plik: references/klaster-probny.md
temat: "Klaster próbny PostgreSQL 18: initdb, pg_ctl, gniazdo w katalogu zadania, zmienne PGHOST i PGPORT, zatrzymanie"
---

# Klaster próbny PostgreSQL

## Kiedy czytać ten plik

Czytaj go, gdy potrzebujesz własnego serwera PostgreSQL do próby (`createdb` łączy się z działającym
klastrem), gdy `createdb` zgłasza brak serwera, gdy trzeba wybrać port i gniazdo albo gdy trzeba zatrzymać
klaster po pracy.

## Programy i wersja

Programy (`initdb`, `pg_ctl`, `psql`, `createdb`, `createuser`, `pg_dump` i inne) są w `PATH` przez
`/danaco-nexus/danaco-programs/bin`. Wersja: `postgres --version` zwraca `PostgreSQL 18.6`.

Porty 5432 i 5433 należą do usług serwera. Do prób używaj portu z własnego zakresu, a gniazdo trzymaj w
katalogu zadania.

## Założenie klastra

Skrypt `scripts/klaster-probny.sh start KATALOG [PORT]` wykonuje to, co poniżej:

```bash
initdb -D dane --locale-provider=icu --icu-locale=pl-PL --encoding=UTF8 -U admin
mkdir -p sock
pg_ctl -D dane -l log.txt -o "-p 17110 -k $PWD/sock -h ''" -w start
export PGHOST=$PWD/sock PGPORT=17110 PGUSER=admin
```

Znaczenie elementów:

| Element | Znaczenie |
|---|---|
| `initdb -D dane` | tworzy katalog danych klastra (około 0,25 s) |
| `--locale-provider=icu --icu-locale=pl-PL` | polskie sortowanie z dostawcą ICU |
| `--encoding=UTF8` | kodowanie znaków |
| `-U admin` | nazwa superużytkownika klastra |
| `-p PORT` | port serwera |
| `-k KATALOG` | katalog gniazda uniksowego |
| `-h ''` | wyłącza nasłuch TCP; tylko gniazdo |
| `-w` | czeka, aż serwer będzie gotowy |
| `PGHOST`, `PGPORT`, `PGUSER` | pozwalają wołać `psql`, `createdb`, `createuser`, `pg_dump` bez dalszych flag |

`PGHOST` wskazujący katalog (nie nazwę komputera) oznacza połączenie przez gniazdo uniksowe.

## Zatrzymanie

```bash
pg_ctl -D dane stop -m fast
```

Tryb `fast` przerywa sesje i robi czysty checkpoint. Tryb `immediate` zostawia bazę do odzyskiwania przy
następnym starcie. Zawsze zatrzymuj klaster na końcu pracy i usuń katalog danych, jeśli był tylko próbny.

## Polskie sortowanie: dlaczego ICU

Dostawca ICU daje kolejność sortowania niezależną od wersji biblioteki glibc. Zmiana glibc przy aktualizacji
systemu potrafi po cichu uszkodzić indeksy tekstowe, a ICU tego ryzyka nie ma. Nazwa kolacji w SQL:
`COLLATE "pl-PL-x-icu"`. Sprawdzenie dostępnych: `SELECT collname FROM pg_collation WHERE collname LIKE 'pl%'`.

Sortowanie `C` daje `Gdańsk, Wrocław, Łódź, Żagań`, a polskie `Gdańsk, Łódź, Wrocław, Żagań`. Locale
`pl_PL.UTF-8` jest dostępne w systemie, ale zalecany jest dostawca ICU.

## Uwierzytelnianie w klastrze próbnym

`initdb` bez opcji `--auth` ustawia `trust` dla połączeń lokalnych. To dopuszczalne wyłącznie dla klastra
próbnego z gniazdem w prywatnym katalogu zadania. Klastry produkcyjne mają własne reguły w `pg_hba.conf`.

## Klastry projektów

Klastry projektów na serwerze działają na gnieździe w katalogu projektu, na przykład
`/danaco-nexus/danaco-projects/sklep/pg` z portem `55432`. Narzędzia klienckie (`createdb`, `createuser`, `clusterdb`)
bez `-h KATALOG_GNIAZDA -p PORT` łączą się z domyślnym gniazdem w `/var/run/postgresql` i zgłaszają brak
serwera.

## Najczęstsze problemy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `could not bind ... Address already in use` | port zajęty | inny port z własnego zakresu |
| klient zgłasza brak serwera w `/var/run/postgresql` | nie ustawiono `PGHOST` i `PGPORT` | `export PGHOST=... PGPORT=...` albo flagi `-h`, `-p` |
| `initdb` odmawia | katalog danych niepusty | nowy katalog |
| serwer nie startuje | zajęte gniazdo lub zły katalog | sprawdź `log.txt` |
| za długa ścieżka gniazda | ograniczenie długości ścieżki gniazda | krótszy katalog zadania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `createdb` · danaco-id-0114 · plik `references/klaster-probny.md`

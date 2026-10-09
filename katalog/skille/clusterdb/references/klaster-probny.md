---
skill: clusterdb
danaco-id: danaco-id-0112
program: clusterdb
plik: references/klaster-probny.md
temat: "Klaster próbny PostgreSQL 18: initdb, pg_ctl, gniazdo w katalogu zadania, zmienne PGHOST i PGPORT, zatrzymanie"
---

# Klaster próbny PostgreSQL

## Kiedy czytać ten plik

Czytaj go, gdy potrzebujesz własnego serwera PostgreSQL do próby (`clusterdb` łączy się z działającym
klastrem), gdy `clusterdb` zgłasza brak serwera, gdy trzeba wybrać port i gniazdo albo gdy trzeba zatrzymać
klaster po pracy.

## Programy i wersja

Programy (`initdb`, `pg_ctl`, `psql`, `clusterdb`, `vacuumdb`, `reindexdb`, `pg_dump` i inne) są w `PATH`
przez `/danaco-nexus/danaco-programs/bin`. Wersja: `postgres --version` zwraca `PostgreSQL 18.6`.

Porty 5432 i 5433 należą do usług serwera. Do prób używaj portu z własnego zakresu, a gniazdo trzymaj w
katalogu zadania.

## Założenie klastra

Skrypt `scripts/klaster-probny.sh start KATALOG [PORT]` wykonuje to, co poniżej:

```bash
initdb -D dane --locale-provider=icu --icu-locale=pl-PL --encoding=UTF8 -U admin
mkdir -p sock
pg_ctl -D dane -l log.txt -o "-p 17130 -k $PWD/sock -h ''" -w start
export PGHOST=$PWD/sock PGPORT=17130 PGUSER=admin
```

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
| `PGHOST`, `PGPORT`, `PGUSER` | pozwalają wołać `psql`, `createdb`, `clusterdb`, `pg_dump` bez dalszych flag |

`PGHOST` wskazujący katalog (nie nazwę komputera) oznacza połączenie przez gniazdo uniksowe.

## Zatrzymanie

```bash
pg_ctl -D dane stop -m fast
```

Tryb `fast` przerywa sesje i robi czysty checkpoint. Tryb `immediate` zostawia bazę do odzyskiwania przy
następnym starcie. Zawsze zatrzymuj klaster na końcu pracy i usuń katalog danych, jeśli był tylko próbny.

## Uwierzytelnianie w klastrze próbnym

`initdb` bez opcji `--auth` ustawia `trust` dla połączeń lokalnych. To dopuszczalne wyłącznie dla klastra
próbnego z gniazdem w prywatnym katalogu zadania. Klastry produkcyjne mają własne reguły w `pg_hba.conf`.

## Klastry projektów

Klastry projektów na serwerze działają na gnieździe w katalogu projektu, na przykład
`/danaco-nexus/danaco-projects/sklep/pg` z portem `55432`. Narzędzia klienckie (`clusterdb`, `createdb`, `createuser`)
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
Skill `clusterdb` · danaco-id-0112 · plik `references/klaster-probny.md`

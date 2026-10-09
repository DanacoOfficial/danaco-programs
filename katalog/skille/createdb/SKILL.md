---
name: createdb
description: "createdb (PostgreSQL 18.6) zakłada nową bazę w działającym klastrze bez wchodzenia w psql: właściciel (-O), szablon (-T), kodowanie (-E) i polskie sortowanie ICU (--locale-provider=icu --icu-locale=pl-PL z -T template0), połączenie z klastrem projektu przez -h katalog gniazda i -p port. Sięgaj po ten skill przy zleceniach: załóż nową bazę w klastrze projektu, baza z polskim sortowaniem, skopiuj bazę z szablonu, przypisz właściciela bazy, napraw błąd niezgodności kolacji z template1 lub brak serwera w /var/run. Bazę bez serwera zakłada sqlite3 lub duckdb, bazę MariaDB mariadb, rolę dla właściciela createuser."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program createdb (PostgreSQL): PostgreSQL License"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0114
  program: createdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# createdb

Skill programu `createdb`: zakładanie baz PostgreSQL z wiersza poleceń. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `createdb`

`createdb` (PostgreSQL 18.6) łączy się z działającym klastrem i wykonuje `CREATE DATABASE`. Zastępuje wejście
w `psql` dla prostego zadania „załóż bazę”.

Co robi `createdb`:

- zakłada nową bazę o podanej nazwie,
- ustawia właściciela (`-O`),
- kopiuje bazę z szablonu (`-T`),
- ustawia kodowanie (`-E`),
- ustawia kolację ICU, w tym polskie sortowanie (`--locale-provider=icu --icu-locale=pl-PL`),
- łączy się z klastrem wskazanym przez `-h` (katalog gniazda) i `-p` (port).

Czego `createdb` nie robi:

- nie uruchamia serwera (klaster musi działać; `initdb` i `pg_ctl` opisuje `references/klaster-probny.md`),
- nie zakłada ról (to `createuser`),
- nie nadaje szczegółowych uprawnień do schematów i tabel (to `GRANT` w `psql`),
- nie usuwa baz (to `dropdb`).

## 2. Kiedy użyć `createdb`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| nowa baza w istniejącym klastrze projektu | `createdb` |
| baza z polskim sortowaniem ICU | `createdb` z `--locale-provider=icu --icu-locale=pl-PL -T template0` |
| kopia bazy z szablonu | `createdb -T baza_wzorcowa` |
| rola dla właściciela bazy | `createuser` |
| usunięcie bazy | `dropdb` |
| baza bez serwera dla prostego narzędzia lub testu | `sqlite3`, `duckdb` |
| baza dla MySQL lub MariaDB | `mariadb -e 'CREATE DATABASE ...'` |
| nowy klaster | `initdb`, `pg_ctl` |
| szczegółowe ustawienia, rozszerzenia, schematy | `psql` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `createdb` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/createdb` |
| wersja | PostgreSQL 18.6 |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `createdb --version` |
| powiązane programy | `createuser`, `initdb`, `pg_ctl`, `psql`, `dropdb` |

Gdzie działa:

- na `danaco-nexus` polecenie `createdb` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Klastry projektów na serwerze działają na gnieździe w katalogu projektu, na przykład
`/danaco-nexus/danaco-projects/sklep/pg` z portem `55432`. Porty 5432 i 5433 należą do usług serwera.

## 4. Składnia

```bash
createdb [opcje] NAZWA_BAZY
createdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -O sklep_app -E UTF8 \
  --locale-provider=icu --icu-locale=pl-PL -T template0 sklep
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-h KATALOG` | katalog gniazda (lub nazwa komputera) serwera |
| `-p PORT` | port serwera |
| `-U ROLA` | rola, jako która `createdb` się łączy |
| `-O ROLA` | właściciel nowej bazy; rola musi już istnieć |
| `-T SZABLON` | szablon (`template0`, `template1` albo własna baza wzorcowa) |
| `-E KODOWANIE` | kodowanie znaków, na przykład `UTF8` |
| `--locale-provider=icu` | dostawca kolacji ICU |
| `--icu-locale=pl-PL` | język ICU dla sortowania |
| `--version` | wersja programu |

Zamiast `-h` i `-p` możesz ustawić zmienne `PGHOST` i `PGPORT` (a `PGUSER` zastępuje `-U`). Wszystkie opcje i
błędy: `references/opcje-createdb.md`.

## 5. Zasady działania

1. Bez `-h KATALOG_GNIAZDA -p PORT` `createdb` szuka serwera pod `/var/run/postgresql`. Klastry projektów mają
   własne gniazdo, więc bez tych opcji (albo `PGHOST` i `PGPORT`) pojawia się komunikat o braku serwera.
2. Kolacja ICU inna niż w szablonie wymaga `-T template0`, inaczej błąd niezgodności z `template1`.
3. Rola z `-O` musi istnieć. Najpierw `createuser`, potem `createdb`.
4. `-T baza_wzorcowa` wymaga, żeby baza wzorcowa nie miała aktywnych połączeń.
5. Zalecany jest dostawca ICU zamiast glibc: kolejność sortowania nie zależy od wersji biblioteki systemowej.
6. Po założeniu bazy sprawdź ją w `psql`: `psql -d sklep -c '\l'`.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Skrypt
`klaster-probny.sh start KATALOG PORT` zakłada klaster próbny z gniazdem w `KATALOG/sock` (ICU `pl-PL`,
superużytkownik `admin`), a `klaster-probny.sh stop KATALOG` zatrzymuje go.

### Przepis 1: wersja programu

```bash przepis
createdb --version
# oczekiwane: createdb (PostgreSQL) 18.6
```

### Przepis 2: nowa baza w klastrze próbnym

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17110
export PGHOST=$PWD/k/sock PGPORT=17110 PGUSER=admin
createdb sklep
psql -d postgres -Atc "select datname from pg_database where datname = 'sklep'"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: sklep
```

### Przepis 3: polskie sortowanie ICU

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17111
export PGHOST=$PWD/k/sock PGPORT=17111 PGUSER=admin
createdb -E UTF8 --locale-provider=icu --icu-locale=pl-PL -T template0 sklep
psql -d sklep -Atc "select string_agg(x, ',' order by x) from unnest(array['Zenon','Łódź','Ala','Żaba']) x"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: Ala,Łódź,Zenon,Żaba
```

### Przepis 4: właściciel bazy

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17112
export PGHOST=$PWD/k/sock PGPORT=17112 PGUSER=admin
createuser --login sklep_app
createdb -O sklep_app sklep
psql -d postgres -Atc "select pg_get_userbyid(datdba) from pg_database where datname = 'sklep'"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: sklep_app
```

### Przepis 5: kopia bazy z szablonu

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17113
export PGHOST=$PWD/k/sock PGPORT=17113 PGUSER=admin
createdb wzorzec
psql -d wzorzec -c "create table t (a int); insert into t values (1), (2), (3)"
createdb -T wzorzec kopia
psql -d kopia -Atc "select count(*) from t"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: 3
```

### Przepis 6: błąd przy nieistniejącym właścicielu

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17114
export PGHOST=$PWD/k/sock PGPORT=17114 PGUSER=admin
createdb -O nieistniejaca sklep 2>&1 | grep -o 'does not exist'
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: does not exist
```

### Przepis 7: baza w klastrze projektu

```bash przepis-bez-uruchomienia
# powód: wymaga działającego klastra projektu z gniazdem /danaco-nexus/danaco-projects/sklep/pg i rolą sklep_app
createdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -O sklep_app -E UTF8 --locale-provider=icu --icu-locale=pl-PL -T template0 sklep
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak serwera pod `/var/run/postgresql` | bez `-h` i `-p` | `-h KATALOG_GNIAZDA -p PORT` albo `PGHOST` i `PGPORT` |
| błąd niezgodności kolacji z `template1` | ICU inne niż w szablonie | `-T template0` |
| `role "..." does not exist` | rola z `-O` nie istnieje | `createuser` przed `createdb` |
| `database "..." already exists` | baza istnieje | inna nazwa albo `dropdb` |
| błąd kopiowania szablonu | aktywne połączenia do bazy wzorcowej | zakończ sesje |
| sortowanie `C` zamiast polskiego | baza bez ICU | `--locale-provider=icu --icu-locale=pl-PL -T template0` |
| `could not bind ... Address already in use` | port klastra próbnego zajęty | inny port z własnego zakresu |
| klaster próbny został po pracy | brak zatrzymania | `pg_ctl -D dane stop -m fast` |

## 8. Weryfikacja wyniku

1. `createdb --version` wypisuje PostgreSQL 18.6.
2. Baza istnieje: `psql -d postgres -Atc "select datname from pg_database"` zawiera nazwę.
3. Właściciel zgodny: `select pg_get_userbyid(datdba) from pg_database where datname = 'sklep'`.
4. Sortowanie polskie: tablica `Ala, Łódź, Zenon, Żaba` sortuje się w tej kolejności.
5. Po pracy próbnej: klaster zatrzymany, katalogi usunięte.

## 9. Scenariusze zleceń

### Scenariusz A: baza dla aplikacji projektu

1. `createuser -h KATALOG -p PORT --login -P rola_aplikacji` (hasło: patrz skill `createuser`).
2. `createdb -h KATALOG -p PORT -O rola_aplikacji -E UTF8 --locale-provider=icu --icu-locale=pl-PL -T template0 nazwa`.
3. Sprawdź: `psql -h KATALOG -p PORT -d nazwa -c '\conninfo'`.

### Scenariusz B: baza z polskim sortowaniem

1. Dodaj `--locale-provider=icu --icu-locale=pl-PL -T template0`.
2. Sprawdź kolejność polskich liter zapytaniem z przepisu 3.

### Scenariusz C: kopia bazy do testów

1. Upewnij się, że baza wzorcowa nie ma aktywnych połączeń.
2. `createdb -T baza_wzorcowa kopia_testowa`.
3. Po testach `dropdb kopia_testowa`.

### Scenariusz D: klaster próbny

1. `sh scripts/klaster-probny.sh start KATALOG PORT`.
2. Ustaw `PGHOST`, `PGPORT`, `PGUSER`.
3. Zakładaj bazy, testuj, na końcu `klaster-probny.sh stop KATALOG`.

## 10. Lista kontrolna

Przed uruchomieniem:

- [ ] klaster działa i znany jest katalog gniazda oraz port,
- [ ] rola właściciela istnieje,
- [ ] dla ICU użyto `-T template0`,
- [ ] baza wzorcowa (przy `-T`) nie ma aktywnych połączeń.

Po uruchomieniu:

- [ ] baza istnieje i ma właściwego właściciela,
- [ ] sortowanie sprawdzone,
- [ ] klaster próbny zatrzymany, a katalog danych usunięty.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| klaster | instancja serwera PostgreSQL z katalogiem danych |
| gniazdo | gniazdo uniksowe w katalogu, przez które łączy się klient |
| szablon | baza, z której kopiowana jest nowa (`template0`, `template1`) |
| kolacja | reguła sortowania i porównywania tekstu |
| ICU | biblioteka kolacji niezależna od wersji glibc |
| rola | użytkownik lub grupa w PostgreSQL |
| `PGHOST`, `PGPORT`, `PGUSER` | zmienne domyślnego połączenia klientów |

## 12. Mapa: cel i opcja

| Cel | Opcja |
|---|---|
| klaster projektu | `-h KATALOG_GNIAZDA -p PORT` |
| właściciel | `-O ROLA` |
| szablon | `-T template0` |
| kodowanie | `-E UTF8` |
| polskie sortowanie | `--locale-provider=icu --icu-locale=pl-PL` |
| połączenie jako inna rola | `-U ROLA` |
| kopia bazy | `-T baza_wzorcowa` |

## 13. Pomiary

Sprawdzone 02.10.2026 na klastrze próbnym:

| Element | Wynik |
|---|---|
| `initdb` z ICU `pl-PL` | około 0,25 s |
| `createdb -O sklep_app -E UTF8 --locale-provider=icu --icu-locale=pl-PL -T template0 sklep` | baza utworzona; „Ala, Łódź, Zenon, Żaba” sortują się po polsku |
| kolacja `C` | `Gdańsk, Wrocław, Łódź, Żagań` zamiast `Gdańsk, Łódź, Wrocław, Żagań` |

## 14. Czego nie robić

- Nie używaj portów 5432 i 5433 do prób: należą do usług.
- Nie zostawiaj klastra próbnego uruchomionego po pracy.
- Nie ustawiaj `trust` poza klastrem próbnym z prywatnym gniazdem.
- Nie zakładaj bazy w cudzym klastrze bez wskazania przez zlecenie.
- Nie podawaj haseł w poleceniach zapisanych w repozytorium.

## 15. Łączenie z innymi programami

- `createuser`: rola właściciela bazy.
- `psql`: sprawdzenie bazy, uprawnienia, rozszerzenia.
- `dropdb`: usunięcie bazy.
- `initdb`, `pg_ctl`: zakładanie i zatrzymywanie klastra.
- `pg_dump`, `pg_restore`: kopie i odtwarzanie baz.
- `sqlite3`, `duckdb`: bazy bez serwera.

## 16. Wzorce wywołań

Prosta baza w klastrze wskazanym zmiennymi:

```bash
export PGHOST=/danaco-nexus/danaco-projects/sklep/pg PGPORT=55432 PGUSER=admin
createdb sklep
```

Baza z właścicielem i polskim sortowaniem:

```bash
createdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -O sklep_app -E UTF8 \
  --locale-provider=icu --icu-locale=pl-PL -T template0 sklep
```

Kopia bazy wzorcowej:

```bash
createdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -T baza_wzorcowa sklep_test
```

Baza założona innym użytkownikiem:

```bash
createdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -U sklep_admin sklep
```

Sprawdzenie listy baz klastra:

```bash
psql -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d postgres -Atc "select datname from pg_database order by 1"
```

Sprawdzenie właściciela i kolacji bazy:

```bash
psql -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -d postgres -Atc \
  "select datname, pg_get_userbyid(datdba), datlocprovider from pg_database where datname = 'sklep'"
```

Ścieżki, porty i nazwy zastąp wartościami klastra ze zlecenia. Wartość `datlocprovider` równa `i` oznacza ICU.

## 17. Diagnoza problemów w kolejności kontroli

1. **Brak połączenia.** Sprawdź, że klaster działa i że podano `-h KATALOG_GNIAZDA -p PORT` (albo
   `PGHOST` i `PGPORT`). Komunikat o gnieździe w `/var/run/postgresql` oznacza domyślne połączenie.
2. **Błąd roli.** `role "..." does not exist` przy `-O`: załóż rolę `createuser`.
3. **Błąd kolacji.** Dodaj `-T template0` do opcji ICU.
4. **Błąd szablonu.** Zakończ aktywne połączenia do bazy wzorcowej.
5. **Baza istnieje.** Sprawdź listę baz, wybierz inną nazwę albo `dropdb`.
6. **Brak uprawnień.** Rola łącząca się musi mieć prawo tworzenia baz (`createuser -d`) albo być
   superużytkownikiem.
7. **Port zajęty (klaster próbny).** Wybierz inny port z własnego zakresu.

## 18. Szablon notatki z założenia bazy

Dla każdej założonej bazy zapisz w tej samej kolejności:

1. Klaster: katalog gniazda i port.
2. Nazwa bazy i właściciel.
3. Szablon, kodowanie i kolacja (dostawca i język).
4. Pełne wywołanie `createdb`.
5. Wynik kontroli: właściciel i sortowanie.
6. Kolejny krok (migracje, nadanie uprawnień, kopia).

Zasady notatki:

- nie zapisuj haseł ani tokenów,
- wywołanie zapisz dosłownie, żeby dało się je powtórzyć,
- dane połączenia opisz katalogiem gniazda i portem, nie adresem internetowym.

## 19. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| baza ma sortować po polsku | ICU `pl-PL` z `-T template0` |
| nie wiadomo, jaka kolacja w szablonie | `-T template0` |
| właściciel jeszcze nie istnieje | najpierw `createuser` |
| potrzebna kopia bazy z danymi | `-T baza_wzorcowa` |
| tylko lokalny plik danych aplikacji | `sqlite3` zamiast PostgreSQL |
| analiza plików CSV i Parquet | `duckdb` |
| baza do jednorazowej próby | klaster próbny, usunięty po pracy |

## 20. Uprawnienia po założeniu bazy

`createdb` nie nadaje uprawnień do schematów i tabel. Po założeniu bazy z właścicielem:

- właściciel bazy ma pełne prawa w niej,
- dla kont tylko do odczytu utwórz rolę grupową i nadaj `GRANT` w `psql`,
- uprawnienia domyślne ustaw `ALTER DEFAULT PRIVILEGES` przed utworzeniem tabel,
- konta aplikacji nie mogą być superużytkownikami.

## 20a. Parametry połączenia

| Cel | Flaga | Zmienna |
|---|---|---|
| katalog gniazda lub komputer | `-h` | `PGHOST` |
| port | `-p` | `PGPORT` |
| rola łącząca się | `-U` | `PGUSER` |
| baza, z którą się łączysz | `-d` w `psql` | `PGDATABASE` |

Flagi mają pierwszeństwo przed zmiennymi środowiskowymi. W skryptach ustaw zmienne raz na początku, żeby
wszystkie polecenia (`createdb`, `createuser`, `psql`) łączyły się z tym samym klastrem.

## 20b. Kolejność przygotowania bazy dla aplikacji

1. Klaster działa i znane są katalog gniazda oraz port.
2. Rola aplikacji istnieje (`createuser --login -P`).
3. `createdb` z właścicielem, kodowaniem i kolacją.
4. Weryfikacja właściciela i sortowania.
5. Migracje schematu wykonuje aplikacja lub narzędzie migracji, nie `createdb`.
6. Kopia sprawdzona odtworzeniem, zanim baza dostanie dane produkcyjne.

## 20c. Sprzątanie po pracy próbnej

1. Zatrzymaj klaster próbny: `sh scripts/klaster-probny.sh stop KATALOG`.
2. Sprawdź, że port jest wolny: `ss -ltn | grep ":PORT "` nie zwraca nic.
3. Usuń katalog danych i gniazdo z katalogu zadania.
4. Nie zostawiaj plików `initdb.log`, `pg_ctl.log` i `log.txt` poza katalogiem zadania.

## 20d. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Załóż bazę sklep w klastrze projektu” | `createdb -h KATALOG -p PORT sklep`, kontrola listy baz |
| „Baza ma sortować po polsku” | opcje ICU `pl-PL` z `-T template0`, kontrola przepisem 3 |
| „Baza należy do konta aplikacji” | `createuser`, potem `createdb -O` |
| „Zrób kopię bazy do testów” | `createdb -T baza_wzorcowa kopia` po zakończeniu sesji do wzorca |
| „Sprawdź, czy baza istnieje” | zapytanie do `pg_database` w `psql` |
| „Zrób bazę do jednej próby” | klaster próbny, na końcu zatrzymanie i sprzątanie |

Po każdym zleceniu zapisz w raporcie: klaster (gniazdo i port), nazwę bazy, właściciela, kolację i wynik
kontroli. Hasła i tokeny do raportu nie trafiają.

## 21. Licencja programu

PostgreSQL (w tym `createdb`): PostgreSQL License, permisywna, podobna do BSD i MIT.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/klaster-probny.md` | gdy potrzebujesz własnego serwera do próby, `createdb` zgłasza brak serwera albo trzeba zatrzymać klaster |
| `references/opcje-createdb.md` | gdy dobierasz właściciela, szablon, kodowanie lub kolację albo diagnozujesz błąd `createdb` |
| `scripts/klaster-probny.sh` | gdy trzeba założyć albo zatrzymać klaster próbny (przepisy 2 do 6) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `createdb` · danaco-id-0114 · plik `SKILL.md`

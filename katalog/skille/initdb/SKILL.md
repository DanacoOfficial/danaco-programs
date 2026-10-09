---
name: initdb
description: "initdb (PostgreSQL 18.6): zakłada nowy klaster, czyli katalog danych bazy PostgreSQL dla projektu, z kodowaniem, polskim sortowaniem ICU i wybranym uwierzytelnianiem; sumy kontrolne stron są domyślnie włączone. OBOWIĄZKOWO użyj jako pierwszego kroku, gdy projekt potrzebuje własnej bazy PostgreSQL, gdy klaster ma sortować po polsku (opcje locale-provider icu i icu-locale pl-PL), albo gdy trzeba przygotować katalog danych do testów w katalogu projektu. Katalog danych musi być pusty i należeć do konta uruchamiającego serwer, a klastra nie zakłada się przez sudo jako root. Kopię istniejącego klastra robi pg_basebackup, a bazę w pliku sqlite3 lub duckdb."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program initdb (PostgreSQL): PostgreSQL License"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0143
  program: initdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# initdb

Skill opisuje polecenie `initdb` w wersji PostgreSQL 18.6, zainstalowane na serwerze danaco-nexus. Program zakłada
klaster bazy danych, czyli katalog danych, z którego później uruchamia się serwer poleceniem `pg_ctl`.

## Do czego służy

`initdb` tworzy w podanym katalogu strukturę klastra PostgreSQL: bazy `template0`, `template1` i `postgres`,
pliki konfiguracyjne (`postgresql.conf`, `pg_hba.conf`) oraz konto superużytkownika. Bez tego kroku nie da się
uruchomić serwera.

Najważniejsze cechy:

- wybór kodowania (`-E UTF8`) i dostawcy sortowania (`--locale-provider=icu --icu-locale=pl-PL`),
- wybór nazwy superużytkownika (`-U`) i metod uwierzytelniania (`--auth-local`, `--auth-host`),
- sumy kontrolne stron domyślnie włączone, co pozwala wykrywać uszkodzenia danych,
- działa na CPU, bez sieci, w sekundach (klaster założony w około 0,25 s),
- nic nie zapisuje poza wskazanym katalogiem danych.

Pomiar: `initdb --locale-provider=icu --icu-locale=pl-PL -E UTF8 -U admin --auth-local=peer` założył klaster
z sumami kontrolnymi (wersja 1), w którym wartości „Ala, Łódź, Zenon, Żaba” sortują się po polsku.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| nowa baza PostgreSQL dla projektu (pierwszy krok) | `initdb` | potem `pg_ctl start`, `createdb` |
| klaster z polskim sortowaniem ICU | `initdb` | `--locale-provider=icu --icu-locale=pl-PL` |
| katalog danych do testów w katalogu projektu | `initdb` | klaster próbny na własnym gnieździe |
| uruchomienie i zatrzymanie serwera | `pg_ctl` | po `initdb` |
| nowa baza w istniejącym klastrze | `createdb` | nie zakładaj nowego klastra |
| nowa rola w istniejącym klastrze | `createuser` | |
| kopia istniejącego klastra | `pg_basebackup` | kopia fizyczna |
| lekka baza w jednym pliku bez serwera | `sqlite3`, `duckdb` | gdy serwer nie jest potrzebny |
| usunięcie bazy lub roli | `dropdb`, `dropuser` | |

Zasada rozstrzygania: jeśli potrzebny jest zupełnie nowy, osobny serwer bazy z własnym katalogiem danych,
użyj `initdb`. Jeśli wystarczy nowa baza w działającym klastrze, użyj `createdb`.

### Czego initdb nie robi

- Nie uruchamia serwera. Do tego służy `pg_ctl`.
- Nie tworzy baz aplikacji ani ról poza superużytkownikiem. Robią to `createdb` i `createuser`.
- Nie zmienia istniejącego klastra. Katalog danych musi być pusty lub nie istnieć.
- Nie kopiuje klastra.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `initdb` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/initdb` |
| Wersja | PostgreSQL 18.6 |
| Pozostałe polecenia | `pg_ctl`, `psql`, `createdb`, `createuser`, `pg_dump`, `pg_basebackup` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `initdb --version` |

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Klaster projektu zakładaj w katalogu projektu (na przykład
`/danaco-nexus/danaco-projects/sklep/pg/dane`), a klaster próbny w `$TMPDIR` lub w katalogu sesji. Nie zakładaj klastrów na
dysku systemowym ani w katalogu domowym.

## Zasady uruchamiania

1. **Pusty katalog danych.** `-D` musi wskazywać katalog pusty lub nieistniejący; niepusty kończy się odmową.
2. **Konto uruchamiające serwer.** Katalog musi należeć do konta, które uruchomi serwer. Nie zakładaj klastra
   przez `sudo` jako root.
3. **Polskie sortowanie z ICU.** Dodaj `--locale-provider=icu --icu-locale=pl-PL`; bez tego sortowanie zależy od
   glibc systemu.
4. **Świadoma nazwa superużytkownika.** Bez `-U` nazywa się jak konto (`admin` lub `agent`).
5. **Uwierzytelnianie.** Klaster projektu: `--auth-local=peer --auth-host=scram-sha-256`; klaster próbny z
   gniazdem w prywatnym katalogu: `--auth=trust`.
6. **Port z własnego zakresu.** Porty 5432 i 5433 należą do usług serwera.
7. **Opis katalogu.** Po założeniu klastra dopisz go do `README.md` katalogu (cel, port, gniazdo, konto).

## Wywołanie wzorcowe

```bash
initdb -D /danaco-nexus/danaco-projects/sklep/pg/dane --locale-provider=icu --icu-locale=pl-PL -E UTF8 -U admin \
  --auth-local=peer --auth-host=scram-sha-256
```

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-D KATALOG` | katalog danych klastra |
| `--locale-provider=icu` | sortowanie przez ICU |
| `--icu-locale=pl-PL` | polskie reguły sortowania |
| `-E UTF8` | kodowanie baz |
| `-U NAZWA` | nazwa superużytkownika |
| `--auth-local=METODA` | uwierzytelnianie połączeń przez gniazdo |
| `--auth-host=METODA` | uwierzytelnianie połączeń TCP |
| `--auth=METODA` | jedna metoda dla obu rodzajów połączeń |
| `--locale=pl_PL.UTF-8` | sortowanie wg locale systemu |

Pełny opis opcji, ICU i uwierzytelniania: `references/opcje-initdb.md`. Uruchamianie klastra, porty i
zatrzymywanie: `references/klaster-probny.md`.

## Przepisy

Przepisy uruchamiane zakładają klaster w katalogu bieżącym. Przepisy z serwerem wołają `scripts/klaster-probny.sh`,
który zakłada klaster z superużytkownikiem `test`, uruchamia go na gnieździe w katalogu `klaster/sock` bez TCP,
na losowym porcie zapisanym w `klaster/port`, i zatrzymuje na końcu.

### Przepis 1: wersja programu

```bash przepis
initdb --version
# oczekiwane: initdb (PostgreSQL) 18.6
```

### Przepis 2: klaster z polskim sortowaniem ICU

```bash przepis
initdb -D dane --locale-provider=icu --icu-locale=pl-PL -E UTF8 -U admin --auth-local=trust > initdb.log 2>&1
cat dane/PG_VERSION
# oczekiwane: 18
```

### Przepis 3: odmowa dla niepustego katalogu

```bash przepis
mkdir dane
touch dane/plik.txt
initdb -D dane > initdb.log 2>&1 || echo odmowa-niepusty-katalog
# oczekiwane: odmowa-niepusty-katalog
```

### Przepis 4: metoda uwierzytelniania w pg_hba.conf

```bash przepis
initdb -D dane -U admin --auth-local=peer --auth-host=scram-sha-256 > initdb.log 2>&1
grep -o 'scram-sha-256' dane/pg_hba.conf | sort -u
# oczekiwane: scram-sha-256
```

### Przepis 5: sumy kontrolne stron

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
psql -d postgres -Atc "SHOW data_checksums"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: on
```

### Przepis 6: polskie sortowanie ICU

Wartości „Ala, Łódź, Zenon, Żaba” ustawiają się po polsku przy sortowaniu `pl-PL-x-icu`.

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster" --locale-provider=icu --icu-locale=pl-PL -E UTF8
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
psql -d postgres -Atc "SELECT string_agg(x, ',' ORDER BY x COLLATE \"pl-PL-x-icu\") FROM unnest(ARRAY['Żaba','Ala','Łódź','Zenon']) AS x"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: Ala,Łódź,Zenon,Żaba
```

### Przepis 7: sortowanie bajtowe C daje inną kolejność

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster" --locale-provider=icu --icu-locale=pl-PL -E UTF8
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
psql -d postgres -Atc "SELECT string_agg(x, ',' ORDER BY x COLLATE \"C\") FROM unnest(ARRAY['Żaba','Ala','Łódź','Zenon']) AS x"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: Ala,Zenon,Łódź,Żaba
```

### Przepis 8: klaster projektu w katalogu projektu

```bash przepis-bez-uruchomienia
# powód: zakłada trwały klaster w katalogu projektu wskazanym zmienną PROJEKT; katalog danych musi być pusty i należeć do konta serwera
initdb -D "$PROJEKT/pg/dane" --locale-provider=icu --icu-locale=pl-PL -E UTF8 -U admin --auth-local=peer --auth-host=scram-sha-256
```

### Przepis 9: uruchomienie klastra projektu na własnym gnieździe

```bash przepis-bez-uruchomienia
# powód: uruchamia trwały serwer bazy projektu na porcie z własnego zakresu, który ma być zatrzymany osobnym poleceniem
mkdir -p "$PROJEKT/pg/sock"
pg_ctl -D "$PROJEKT/pg/dane" -l "$PROJEKT/pg/log.txt" -o "-p 17060 -k $PROJEKT/pg/sock -h ''" -w start
```

## Scenariusze zleceń

### A. Nowa baza dla projektu

1. Ustal nazwę superużytkownika, port i katalog gniazda dla projektu.
2. Załóż klaster `initdb` z ICU pl-PL, `-E UTF8` i uwierzytelnianiem `peer` oraz `scram-sha-256`.
3. Uruchom serwer `pg_ctl start` na własnym gnieździe i porcie.
4. Załóż bazę aplikacji `createdb` i rolę `createuser`.
5. Opisz klaster w `README.md` katalogu.

### B. Klaster do testów

1. Załóż klaster poleceniem `scripts/klaster-probny.sh start` w `$TMPDIR`.
2. Użyj `PGHOST`, `PGPORT` i `PGUSER`, żeby `psql` i `createdb` nie wymagały flag.
3. Zatrzymaj klaster na końcu (`stop`) i usuń katalog poleceniem `rm` (do kosza).

### C. Poprawne polskie sortowanie

1. Załóż klaster z `--locale-provider=icu --icu-locale=pl-PL`.
2. W SQL użyj `COLLATE "pl-PL-x-icu"` tam, gdzie kolejność ma znaczenie.
3. Sprawdź kolejność zapytaniem z polskimi nazwami (przepis 6).

### D. Klaster nie chce się założyć

1. Sprawdź, czy katalog `-D` jest pusty lub nie istnieje.
2. Sprawdź, czy konto jest właścicielem katalogu nadrzędnego i nie używasz `sudo` jako root.
3. Przeczytaj komunikat z `initdb.log`.

## Najczęstsze pułapki

1. **Niepusty katalog.** `initdb` odmawia pracy. Użyj pustego katalogu albo nowej ścieżki.
2. **Zakładanie przez sudo jako root.** Katalog ma należeć do konta uruchamiającego serwer.
3. **Sortowanie zależne od glibc.** Bez ICU kolejność zależy od systemu; aktualizacja glibc potrafi po cichu
   uszkodzić indeksy tekstowe.
4. **Brak `-U`.** Superużytkownik nazywa się jak konto; przy `peer` zalogujesz się tylko z tego konta.
5. **Uwierzytelnianie `trust` w klastrze projektu.** Dopuszczalne tylko w prywatnym klastrze próbnym.
6. **Port usług.** Porty 5432 i 5433 należą do usług serwera.
7. **Długa ścieżka gniazda.** Limit około 107 znaków uniemożliwia start serwera.
8. **Pozostawiony serwer próbny.** Zawsze zatrzymaj klaster na końcu pracy.
9. **Klaster na dysku systemowym.** Zakładaj w katalogu projektu lub `$TMPDIR`.
10. **Brak opisu w README.** Dopisz klaster do wykazu katalogu.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `directory ... exists but is not empty` | niepusty katalog danych | pusty lub nowy katalog |
| `cannot be run as root` | uruchomienie jako root | uruchom jako zwykłe konto |
| `could not bind ... Address already in use` | port zajęty | inny port z własnego zakresu |
| błąd długości ścieżki gniazda | zbyt długi katalog `-k` | krótszy katalog roboczy |
| `data directory has invalid permissions` | prawa dostępne dla innych | prawa 0700 |
| `FATAL: role ... does not exist` przy `psql` | inna nazwa superużytkownika | podaj `-U` zgodnie z `initdb -U` |
| `peer authentication failed` | konto systemowe inne niż rola | uruchom `psql` z właściwego konta lub zmień metodę |
| polskie litery sortują się na końcu | sortowanie `C` | `COLLATE "pl-PL-x-icu"` lub klaster z ICU |

## Weryfikacja wyniku

1. Plik `PG_VERSION` w katalogu danych zawiera `18`.
2. Serwer startuje (`pg_ctl status`) i odpowiada `psql -Atc "SELECT version()"`.
3. `SHOW data_checksums` zwraca `on`.
4. `SHOW server_encoding` zwraca `UTF8`.
5. Zapytanie z polskimi nazwami i `COLLATE "pl-PL-x-icu"` daje kolejność polską.
6. W `pg_hba.conf` są oczekiwane metody uwierzytelniania.
7. Klaster opisano w `README.md` katalogu.

## Łączenie z innymi programami

1. `initdb` zakłada klaster, `pg_ctl` go uruchamia i zatrzymuje.
2. `createdb` i `createuser` zakładają bazy i role, `dropdb` i `dropuser` je usuwają.
3. `psql` łączy się przez `PGHOST`, `PGPORT`, `PGUSER`.
4. `pg_dump` i `pg_restore` robią kopie logiczne, `pg_basebackup` fizyczną.
5. `pgbench` mierzy wydajność klastra próbnego.

## Listy kontrolne

### Przed założeniem klastra

- [ ] Katalog `-D` jest pusty lub nie istnieje.
- [ ] Konto jest właścicielem katalogu i nie jest to `sudo` jako root.
- [ ] Wybrano ICU pl-PL, kodowanie UTF8 i nazwę superużytkownika.
- [ ] Wybrano metody uwierzytelniania odpowiednie do celu.
- [ ] Ustalono port i katalog gniazda.

### Po założeniu klastra

- [ ] `PG_VERSION` zawiera `18`.
- [ ] Serwer startuje i odpowiada.
- [ ] Sumy kontrolne włączone.
- [ ] Sortowanie polskie działa.
- [ ] Klaster opisany w `README.md`.
- [ ] Klaster próbny zatrzymany i usunięty po pracy.

## Co powstaje w katalogu danych

Po `initdb` katalog danych zawiera między innymi:

| Element | Znaczenie |
|---|---|
| `PG_VERSION` | główna wersja PostgreSQL klastra (tu `18`) |
| `postgresql.conf` | główny plik konfiguracji serwera |
| `pg_hba.conf` | reguły uwierzytelniania połączeń |
| `pg_ident.conf` | mapowanie nazw kont systemowych na role |
| `base/` | pliki baz danych |
| `global/` | dane wspólne dla całego klastra |
| `pg_wal/` | dziennik WAL |

Katalog jest zarządzany przez PostgreSQL. Nie edytuj plików w `base/`, `global/` ani `pg_wal/` ręcznie; zmiany
konfiguracji wprowadzaj w `postgresql.conf` i `pg_hba.conf`, a po zmianie przeładuj serwer.

## Wybór uwierzytelniania

| Sytuacja | `--auth-local` | `--auth-host` | Uwaga |
|---|---|---|---|
| klaster projektu, aplikacja przez gniazdo | `peer` | `scram-sha-256` | zalecane domyślnie |
| klaster projektu z dostępem po TCP | `peer` | `scram-sha-256` | porty i adresy nasłuchu ustaw w `postgresql.conf` |
| klaster próbny w prywatnym katalogu | `trust` | `trust` | wygodne, bez haseł; tylko do prób |
| usługa wymagająca hasła także na gnieździe | `scram-sha-256` | `scram-sha-256` | hasło dla każdej roli |

Zasady:

1. Dla `peer` nazwa konta systemowego musi odpowiadać nazwie roli. Dlatego `-U` ustaw zgodnie z kontem, z
   którego aplikacja będzie się łączyć, albo skonfiguruj mapowanie w `pg_ident.conf`.
2. Hasła ról ustawiaj po założeniu klastra poleceniem w `psql`, nie w historii powłoki.
3. Metodę `trust` w klastrze projektu uznaj za błąd konfiguracji.

## Karta klastra projektu

Przed założeniem klastra wypełnij kartę i zapisz ją w `README.md` katalogu klastra:

| Pole | Treść |
|---|---|
| Cel | po co klaster, jaka aplikacja |
| Katalog danych | ścieżka `-D` |
| Katalog gniazda | ścieżka `-k` |
| Port | numer z własnego zakresu |
| Superużytkownik | nazwa z `-U` |
| Kodowanie i sortowanie | UTF8, ICU pl-PL |
| Uwierzytelnianie | wartości `--auth-local` i `--auth-host` |
| Kopie | harmonogram `pg_dump` albo `pg_basebackup` (z zatwierdzonej automatyzacji) |
| Właściciel | osoba lub usługa odpowiedzialna |

## Kolejność działań w skrócie

1. Wybierz katalog projektu i port, sprawdź, że katalog danych jest pusty lub nowy.
2. Uruchom `initdb` z ICU pl-PL, `-E UTF8`, `-U` i metodami uwierzytelniania.
3. Sprawdź `PG_VERSION` i zawartość `pg_hba.conf`.
4. Uruchom serwer `pg_ctl start` na gnieździe i porcie z własnego zakresu.
5. Załóż bazę i rolę aplikacji (`createdb`, `createuser`).
6. Sprawdź `SHOW data_checksums`, `SHOW server_encoding` i sortowanie polskie.
7. Opisz klaster w `README.md` katalogu.

## Zmiany konfiguracji po założeniu klastra

Opcje `initdb` ustawiają stan początkowy, a późniejsze zmiany robi się w plikach konfiguracyjnych:

1. **Port i nasłuch.** Ustawiane przy starcie serwera (`pg_ctl -o "-p PORT -k KATALOG -h ''"`) albo w
   `postgresql.conf`. Dla klastra bez TCP zostaw `-h ''`.
2. **Pamięć.** `shared_buffers` (128 MB domyślnie) i `work_mem` (4 MB) zmieniaj dla konkretnego obciążenia, a
   `work_mem` raczej dla sesji niż globalnie, bo limit dotyczy każdego węzła sortowania w każdym połączeniu.
3. **Rozszerzenia ładowane przy starcie.** `shared_preload_libraries` (na przykład `pg_stat_statements`)
   wymaga restartu serwera.
4. **Dziennik wolnych zapytań.** `log_min_duration_statement` w milisekundach.
5. **Reguły dostępu.** Zmiany w `pg_hba.conf` przeładowujesz poleceniem `pg_ctl reload`.

Po każdej zmianie zapisz ją w `README.md` katalogu klastra.

## Bezpieczeństwo klastra

- Gniazdo w prywatnym katalogu projektu zamiast nasłuchu TCP, jeśli aplikacja działa na tym samym serwerze.
- Hasła ról ustawiaj w `psql` i przechowuj w zmiennych środowiskowych lub menedżerze sekretów, nie w
  repozytorium i nie w historii powłoki.
- Konto superużytkownika nie służy aplikacji; załóż dla niej osobną rolę z minimalnymi uprawnieniami.
- Katalog danych ma prawa 0700 dla konta serwera, nie dla innych użytkowników.
- Kopie zapasowe wykonuje zatwierdzona automatyzacja; `initdb` nie tworzy kopii.

## Rozstrzyganie niejasności w zleceniu

- „Załóż bazę”: ustal, czy chodzi o nowy klaster (`initdb`), czy o nową bazę w istniejącym klastrze
  (`createdb`). Domyślnie, jeśli klaster projektu już istnieje, użyj `createdb`.
- „Baza ma sortować po polsku”: ICU pl-PL przy zakładaniu klastra albo `COLLATE "pl-PL-x-icu"` w SQL.
- „Baza do testów”: klaster próbny w `$TMPDIR`, uruchamiany i zatrzymywany w obrębie zadania.
- „Baza produkcyjna”: klaster w katalogu projektu z `peer` i `scram-sha-256` oraz opisem w `README.md`.
- „Przenieś bazę”: `pg_dump` i `pg_restore` albo `pg_basebackup`, a nie ponowne `initdb`.
- „Szybka baza bez serwera”: `sqlite3` lub `duckdb`.

## Raport z założenia klastra

| Pole | Treść |
|---|---|
| Polecenie | pełne wywołanie `initdb` z opcjami |
| Wynik | katalog danych, wersja z `PG_VERSION` |
| Uruchomienie | port, katalog gniazda, polecenie `pg_ctl` |
| Weryfikacja | sumy kontrolne, kodowanie, sortowanie, wersja serwera |
| Uwierzytelnianie | metody w `pg_hba.conf` |
| Uwagi | decyzje (nazwa superużytkownika, port), ograniczenia |

Raport nie zawiera wyników, których nie potwierdziło polecenie sprawdzające.

## Granice zastosowania

`initdb` zakłada klaster, ale nie dba o jego eksploatację. Kopie zapasowe, monitoring, aktualizacje wersji i
strojenie wydajności to osobne zadania, które wymagają osobnych decyzji i zatwierdzonej automatyzacji. Klaster
założony na potrzeby zlecenia bez opisu w `README.md` i bez właściciela staje się narośl w katalogu. Zgłoś w
raporcie, kto odpowiada za klaster po zakończeniu zlecenia.

## Najczęstsze pytania

**Czy mogę zmienić sortowanie po założeniu klastra?**
Nie zmieniasz domyślnego sortowania klastra; w SQL możesz użyć `COLLATE "pl-PL-x-icu"` dla kolumn i zapytań.

**Czy mogę założyć dwa klastry na jednym serwerze?**
Tak, jeśli mają osobne katalogi danych i osobne porty i gniazda.

**Czy initdb potrzebuje sieci?**
Nie. Pracuje lokalnie na plikach.

**Jak szybko zakłada klaster?**
W pomiarze około 0,25 s.

**Dlaczego nie trust?**
Metoda `trust` nie wymaga hasła ani tożsamości; dopuszczalna tylko dla klastra próbnego w prywatnym katalogu.

## Słownik pojęć

- **Klaster:** katalog danych obsługiwany przez jeden serwer PostgreSQL, zawierający wiele baz.
- **ICU:** biblioteka międzynarodowego sortowania, niezależna od wersji glibc.
- **Kolacja (collation):** reguła porównywania i sortowania napisów.
- **Gniazdo uniksowe:** plik, przez który klient łączy się z serwerem na tym samym komputerze.
- **peer:** uwierzytelnianie według konta systemowego.
- **scram-sha-256:** uwierzytelnianie hasłem z bezpiecznym skrótem.
- **trust:** brak uwierzytelniania, tylko dla klastra próbnego.
- **Sumy kontrolne stron:** mechanizm wykrywania uszkodzeń danych.

## Pliki paczki

- `references/opcje-initdb.md`: sięgnij po nią, gdy zakładasz klaster na stałe, wybierasz sortowanie, kodowanie
  lub uwierzytelnianie albo `initdb` odmawia pracy.
- `references/klaster-probny.md`: sięgnij po nią, gdy po `initdb` trzeba uruchomić serwer, wybrać port i
  gniazdo, połączyć się z `psql`, zatrzymać klaster albo posprzątać.
- `scripts/klaster-probny.sh`: uruchom go, żeby jednym poleceniem założyć, uruchomić (start) i zatrzymać (stop)
  klaster próbny na gnieździe i losowym porcie.

## Licencja programu

PostgreSQL jest wydawany na licencji PostgreSQL License (permisywnej, podobnej do BSD i MIT). Użycie komercyjne
jest dozwolone bez ograniczeń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `initdb` · danaco-id-0143 · plik `SKILL.md`

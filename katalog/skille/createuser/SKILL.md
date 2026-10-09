---
name: createuser
description: "createuser (PostgreSQL 18.6) zakłada rolę (użytkownika) bazy bez pisania SQL: prawo logowania (--login), hasło (-P), prawo tworzenia baz (-d), członkostwo w roli (-g); domyślnie bez uprawnień superużytkownika. Sięgaj po ten skill przy zleceniach: konto aplikacji dla bazy projektu, nowy użytkownik PostgreSQL z hasłem, rola do raportów jako członek roli tylko do odczytu, napraw rolę założoną bez hasła, napraw brak serwera w /var/run przy łączeniu z klastrem projektu. Szczegółowe uprawnienia GRANT nadaje psql, bazę zakłada createdb, użytkownika MariaDB mariadb."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program createuser (PostgreSQL): PostgreSQL License"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0115
  program: createuser
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# createuser

Skill programu `createuser`: zakładanie ról PostgreSQL z wiersza poleceń. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `createuser`

`createuser` (PostgreSQL 18.6) łączy się z działającym klastrem i wykonuje `CREATE ROLE`. W PostgreSQL
użytkownik i grupa to ta sama rzecz, rola. Rola z prawem logowania jest kontem, a rola bez niego służy jako
grupa uprawnień.

Co robi `createuser`:

- zakłada rolę o podanej nazwie,
- nadaje prawo logowania (`--login`),
- pyta o hasło nowej roli (`-P`),
- pozwala roli tworzyć bazy (`-d`),
- dodaje rolę do grupy (`-g`),
- łączy się z klastrem wskazanym przez `-h` (katalog gniazda) i `-p` (port).

Czego `createuser` nie robi:

- nie uruchamia serwera (klaster musi działać),
- nie nadaje uprawnień do schematów i tabel (to `GRANT` w `psql`),
- nie zakłada baz (to `createdb`),
- domyślnie nie nadaje uprawnień superużytkownika.

## 2. Kiedy użyć `createuser`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| konto aplikacji dla bazy projektu | `createuser --login -P` |
| nowy użytkownik PostgreSQL z hasłem | `createuser -P`, w skrypcie `ALTER ROLE ... PASSWORD` |
| rola do raportów jako członek roli tylko do odczytu | `createuser -g rola_grupowa` |
| baza dla roli | `createdb -O rola` |
| uprawnienia do schematów i tabel | `psql` z `GRANT` |
| użytkownik MySQL lub MariaDB | `mariadb -e 'CREATE USER ...'` |
| usunięcie roli | `dropuser` |
| zmiana istniejącej roli | `psql` z `ALTER ROLE` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `createuser` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/createuser` |
| wersja | PostgreSQL 18.6 |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `createuser --version` |
| powiązane programy | `createdb`, `dropuser`, `psql`, `initdb` |

Gdzie działa:

- na `danaco-nexus` polecenie `createuser` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Klastry projektów na serwerze działają na gnieździe w katalogu projektu, na przykład
`/danaco-nexus/danaco-projects/sklep/pg` z portem `55432`. Porty 5432 i 5433 należą do usług serwera.

## 4. Składnia

```bash
createuser [opcje] NAZWA_ROLI
createuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --login -P sklep_app
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-h KATALOG` | katalog gniazda (lub nazwa komputera) serwera |
| `-p PORT` | port serwera |
| `-U ROLA` | rola, jako która `createuser` się łączy |
| `--login` | rola ma prawo logowania |
| `-P` | zapytaj o hasło nowej roli |
| `-d` | rola może tworzyć bazy |
| `-g ROLA` | nowa rola zostaje członkiem wskazanej roli |
| `--version` | wersja programu |

Zamiast `-h` i `-p` możesz ustawić `PGHOST` i `PGPORT` (a `PGUSER` zastępuje `-U`). Pełny opis ról, haseł i
uwierzytelniania: `references/role-i-uwierzytelnianie.md`.

## 5. Zasady działania

1. Bez `-h KATALOG_GNIAZDA -p PORT` `createuser` łączy się z domyślnym gniazdem, a nie z klastrem projektu.
   Pojawia się komunikat o braku serwera w `/var/run/postgresql`.
2. Bez `-P` rola nie ma hasła. Przez TCP z `scram-sha-256` się nie zaloguje; lokalnie przez gniazdo działa
   `peer`.
3. `-P` bez terminala czyta puste hasło ze standardowego wejścia i zakłada rolę bez hasła: pojawia się tylko
   `NOTICE`, kod wyjścia to 0. W skrypcie ustaw hasło poleceniem `psql -c "ALTER ROLE ... PASSWORD ..."`.
4. Rola nie jest domyślnie superużytkownikiem. Konto aplikacji też nie powinno nim być.
5. Rola, która ma być właścicielem bazy, musi istnieć przed `createdb -O`.
6. Hasła nie zapisuj w poleceniach w repozytorium; pobieraj je ze zmiennej środowiskowej lub menedżera
   sekretów.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Skrypt
`klaster-probny.sh start KATALOG PORT` zakłada klaster próbny z gniazdem w `KATALOG/sock` (superużytkownik
`admin`), a `klaster-probny.sh stop KATALOG` zatrzymuje go.

### Przepis 1: wersja programu

```bash przepis
createuser --version
# oczekiwane: createuser (PostgreSQL) 18.6
```

### Przepis 2: konto z prawem logowania

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17120
export PGHOST=$PWD/k/sock PGPORT=17120 PGUSER=admin
createuser --login sklep_app
psql -d postgres -Atc "select rolname, rolcanlogin, rolsuper from pg_roles where rolname = 'sklep_app'"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: sklep_app|t|f
```

Rola ma prawo logowania (`t`) i nie jest superużytkownikiem (`f`).

### Przepis 3: prawo tworzenia baz

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17121
export PGHOST=$PWD/k/sock PGPORT=17121 PGUSER=admin
createuser -d --login tworca
psql -d postgres -Atc "select rolname, rolcreatedb from pg_roles where rolname = 'tworca'"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: tworca|t
```

### Przepis 4: członkostwo w roli grupowej

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17122
export PGHOST=$PWD/k/sock PGPORT=17122 PGUSER=admin
psql -d postgres -c "create role raporty"
createuser -g raporty --login raport_jan
psql -d postgres -Atc "select r.rolname from pg_auth_members m join pg_roles r on r.oid = m.roleid join pg_roles u on u.oid = m.member where u.rolname = 'raport_jan'"
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: raporty
```

### Przepis 5: hasło ustawione poleceniem SQL

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17123
export PGHOST=$PWD/k/sock PGPORT=17123 PGUSER=admin
createuser --login sklep_app
psql -d postgres -c "alter role sklep_app password 'haslo-probne-klastra'"
echo haslo-ustawione=$(psql -d postgres -Atc "select rolpassword is not null from pg_authid where rolname = 'sklep_app'")
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: haslo-ustawione=t
```

Hasło w przepisie jest wartością próbną klastra, który znika po przepisie.

### Przepis 6: -P bez terminala zakłada rolę bez hasła

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17124
export PGHOST=$PWD/k/sock PGPORT=17124 PGUSER=admin
createuser -P --login bez_hasla < /dev/null > /dev/null 2>&1
echo bez-hasla=$(psql -d postgres -Atc "select rolpassword is null from pg_authid where rolname = 'bez_hasla'")
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: bez-hasla=t
```

### Przepis 7: błąd przy istniejącej roli

```bash przepis
sh $SKILL_DIR/scripts/klaster-probny.sh start $PWD/k 17125
export PGHOST=$PWD/k/sock PGPORT=17125 PGUSER=admin
createuser --login sklep_app
createuser --login sklep_app 2>&1 | grep -o 'already exists'
sh $SKILL_DIR/scripts/klaster-probny.sh stop $PWD/k
# limit: 300
# oczekiwane: already exists
```

### Przepis 8: konto w klastrze projektu z hasłem

```bash przepis-bez-uruchomienia
# powód: -P wymaga terminala interaktywnego, a klaster projektu /danaco-nexus/danaco-projects/sklep/pg jest przykładowy
createuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --login -P sklep_app
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak serwera pod `/var/run/postgresql` | bez `-h` i `-p` | `-h KATALOG_GNIAZDA -p PORT` albo `PGHOST` i `PGPORT` |
| konto nie loguje się przez TCP | brak hasła | `ALTER ROLE ... PASSWORD` |
| rola bez hasła mimo `-P` | brak terminala, puste hasło | hasło osobnym poleceniem |
| `role "..." already exists` | rola istnieje | inna nazwa albo `ALTER ROLE` |
| `permission denied to create role` | łączący się nie ma prawa tworzenia ról | połącz jako superużytkownik klastra |
| `createdb -O` kończy się błędem | roli nie ma | `createuser` przed `createdb` |
| konto aplikacji z nadmiarem uprawnień | superużytkownik lub `-d` bez potrzeby | role bez uprawnień specjalnych |
| hasło w historii poleceń | hasło w wierszu poleceń | zmienna środowiskowa lub menedżer sekretów |

## 8. Weryfikacja wyniku

1. `createuser --version` wypisuje PostgreSQL 18.6.
2. Rola istnieje: `psql -d postgres -Atc "select rolname from pg_roles where rolname = 'nazwa'"`.
3. Prawo logowania: `rolcanlogin` równe `t` dla konta.
4. Brak uprawnień superużytkownika: `rolsuper` równe `f`.
5. Hasło jest ustawione, jeśli konto loguje się przez TCP: `rolpassword is not null` równe `t`; wartości hasła
   nie wypisuj.
6. Członkostwo zgodne z zamiarem (zapytanie z przepisu 4).
7. Po pracy próbnej: klaster zatrzymany, katalogi usunięte.

## 9. Scenariusze zleceń

### Scenariusz A: konto aplikacji

1. `createuser -h KATALOG -p PORT --login sklep_app`.
2. Hasło: `psql -h KATALOG -p PORT -d postgres -c "ALTER ROLE sklep_app PASSWORD '...'"`, wartość ze
   zmiennej środowiskowej.
3. Baza: `createdb -O sklep_app ...`.
4. Uprawnienia do schematów: `GRANT` w `psql`.

### Scenariusz B: konta do raportów tylko do odczytu

1. Rola grupowa: `psql -c "CREATE ROLE raporty"`, potem `GRANT SELECT` na tabelach.
2. Konta ludzi: `createuser -g raporty --login imie_nazwisko`.
3. Hasła ustaw osobno i przekaż bezpiecznym kanałem.

### Scenariusz C: rola założona bez hasła

1. Sprawdź: `select rolpassword is null from pg_authid where rolname = '...'`.
2. Ustaw hasło poleceniem `ALTER ROLE ... PASSWORD ...`.
3. Zweryfikuj: `rolpassword is not null` równe `t`.

### Scenariusz D: klaster próbny

1. `sh scripts/klaster-probny.sh start KATALOG PORT`.
2. Ustaw `PGHOST`, `PGPORT`, `PGUSER`.
3. Zakładaj role, testuj, na końcu `klaster-probny.sh stop KATALOG`.

## 10. Lista kontrolna

Przed uruchomieniem:

- [ ] klaster działa i znane są katalog gniazda oraz port,
- [ ] nazwa roli bez konfliktu z istniejącymi,
- [ ] zdecydowano o logowaniu, haśle, `-d` i członkostwie,
- [ ] hasło w zmiennej lub menedżerze sekretów, nie w pliku repozytorium.

Po uruchomieniu:

- [ ] rola istnieje, `rolcanlogin` i `rolsuper` zgodne z zamiarem,
- [ ] hasło ustawione, jeśli konto loguje się przez TCP,
- [ ] klaster próbny zatrzymany, a katalog danych usunięty.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| rola | użytkownik lub grupa w PostgreSQL |
| `LOGIN` | prawo logowania roli |
| superużytkownik | rola z pełnymi uprawnieniami klastra |
| `peer` | uwierzytelnianie lokalne po nazwie konta systemowego |
| `scram-sha-256` | uwierzytelnianie hasłem przez TCP |
| `trust` | brak weryfikacji; tylko klaster próbny |
| rola grupowa | rola bez logowania, której członkowie dziedziczą uprawnienia |
| `GRANT` | polecenie SQL nadające uprawnienia |
| gniazdo | gniazdo uniksowe w katalogu, przez które łączy się klient |

## 12. Mapa: cel i opcja

| Cel | Opcja |
|---|---|
| klaster projektu | `-h KATALOG_GNIAZDA -p PORT` |
| konto z logowaniem | `--login` |
| pytanie o hasło | `-P` (tylko z terminalem) |
| prawo tworzenia baz | `-d` |
| członkostwo w roli | `-g ROLA` |
| połączenie jako inna rola | `-U ROLA` |
| hasło w skrypcie | `psql -c "ALTER ROLE ... PASSWORD ..."` |

## 13. Wzorce wywołań

Konto aplikacji w klastrze projektu:

```bash
createuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --login sklep_app
```

Konto z pytaniem o hasło (terminal interaktywny):

```bash
createuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --login -P sklep_app
```

Konto raportowe w roli grupowej:

```bash
createuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 -g raporty --login raport_jan
```

Zmienne połączenia zamiast flag:

```bash
export PGHOST=/danaco-nexus/danaco-projects/sklep/pg PGPORT=55432 PGUSER=admin
createuser --login sklep_app
```

Kontrola roli:

```bash
psql -d postgres -Atc "select rolname, rolcanlogin, rolsuper, rolcreatedb from pg_roles where rolname = 'sklep_app'"
```

Ścieżki, porty i nazwy zastąp wartościami klastra ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Brak połączenia.** Sprawdź, że klaster działa i że podano `-h KATALOG_GNIAZDA -p PORT` albo
   `PGHOST` i `PGPORT`.
2. **Brak uprawnień.** Połącz jako rola z prawem tworzenia ról (superużytkownik klastra).
3. **Rola istnieje.** Sprawdź `pg_roles`; użyj innej nazwy albo `ALTER ROLE`.
4. **Konto się nie loguje.** Sprawdź `rolcanlogin`, hasło i metodę uwierzytelniania (`peer` lokalnie,
   `scram-sha-256` przez TCP).
5. **Brak hasła mimo `-P`.** Polecenie nie miało terminala; ustaw hasło poleceniem SQL.
6. **Nieoczekiwane uprawnienia.** Sprawdź `rolsuper`, `rolcreatedb` i członkostwa.

## 15. Szablon notatki z założenia roli

Dla każdej roli zapisz w tej samej kolejności:

1. Klaster: katalog gniazda i port.
2. Nazwa roli i jej przeznaczenie.
3. Opcje: logowanie, prawo tworzenia baz, członkostwa.
4. Sposób ustawienia hasła (bez wartości hasła).
5. Wynik kontroli: `rolcanlogin`, `rolsuper`, obecność hasła.
6. Kolejny krok: baza z `createdb -O`, `GRANT`.

Zasady notatki: nie zapisuj haseł ani tokenów, wywołanie zapisz dosłownie.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| konto ma logować się przez TCP | hasło obowiązkowe, `scram-sha-256` |
| konto ma logować się lokalnie przez gniazdo | `peer`, nazwa roli zgodna z kontem systemowym |
| wielu użytkowników o tych samych prawach | rola grupowa i `-g` |
| skrypt bez terminala | `ALTER ROLE ... PASSWORD`, nie `-P` |
| konto tworzy bazy | `-d`, tylko jeśli to potrzebne |
| konto aplikacji | bez superużytkownika |
| klaster próbny | `trust` dopuszczalne wyłącznie z prywatnym gniazdem |

## 17. Czego nie robić

- Nie nadawaj kontom aplikacji uprawnień superużytkownika.
- Nie zapisuj haseł w repozytorium ani w historii poleceń.
- Nie polegaj na `-P` w skrypcie bez terminala.
- Nie używaj portów 5432 i 5433 do prób.
- Nie zostawiaj klastra próbnego uruchomionego po pracy.

## 18. Pomiary

Sprawdzone 02.10.2026 na klastrze próbnym:

| Element | Wynik |
|---|---|
| `createuser --login sklep_app` | rola założona, następnie użyta jako właściciel bazy w `createdb -O` |
| `-P` bez terminala | rola założona bez hasła, `NOTICE`, kod wyjścia 0 |
| `initdb` z ICU `pl-PL` | około 0,25 s |

## 19. Łączenie z innymi programami

- `createdb`: baza z właścicielem założoną po roli.
- `psql`: hasła (`ALTER ROLE`), `GRANT`, kontrola ról.
- `dropuser`: usunięcie roli.
- `initdb`, `pg_ctl`: klaster.
- `pg_dump`, `pg_restore`: kopie baz.

## 19a. Parametry połączenia

| Cel | Flaga | Zmienna |
|---|---|---|
| katalog gniazda lub komputer | `-h` | `PGHOST` |
| port | `-p` | `PGPORT` |
| rola łącząca się | `-U` | `PGUSER` |
| baza, z którą się łączysz | `-d` w `psql` | `PGDATABASE` |

Flagi mają pierwszeństwo przed zmiennymi środowiskowymi. W skryptach ustaw zmienne raz na początku, żeby
`createuser`, `createdb` i `psql` łączyły się z tym samym klastrem.

## 19b. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Załóż konto dla aplikacji sklepu” | `createuser --login sklep_app`, hasło przez `ALTER ROLE`, kontrola roli |
| „Konto ma tworzyć bazy” | dodaj `-d` |
| „Konta do raportów tylko do odczytu” | rola grupowa i `-g` |
| „Rola nie ma hasła” | `ALTER ROLE ... PASSWORD ...`, kontrola `rolpassword is not null` |
| „Sprawdź, jakie role istnieją” | zapytanie do `pg_roles` w `psql` |
| „Rola do jednej próby” | klaster próbny, zatrzymany po pracy |

Po każdym zleceniu zapisz w raporcie: klaster (gniazdo i port), nazwę roli, ustawione opcje i wynik kontroli.
Hasła do raportu nie trafiają.

## 19c. Sprzątanie po pracy próbnej

1. Zatrzymaj klaster próbny: `sh scripts/klaster-probny.sh stop KATALOG`.
2. Sprawdź, że port jest wolny: `ss -ltn | grep ":PORT "` nie zwraca nic.
3. Usuń katalog danych i gniazdo z katalogu zadania.
4. Nie zostawiaj plików `initdb.log`, `pg_ctl.log` i `log.txt` poza katalogiem zadania.
5. Hasła użyte w próbie nie mogą trafić do historii poleceń ani do plików poza katalogiem zadania.

## 19d. Zasady nazewnictwa ról

- Nazwa opisuje przeznaczenie: konto aplikacji `sklep_app`, grupa tylko do odczytu `raporty`.
- Jedna rola na aplikację i na środowisko.
- Konta ludzi nazywaj według osoby, nie według stanowiska.
- Role grupowe bez prawa logowania, żeby nie dało się zalogować do grupy.
- Nie używaj nazw zastrzeżonych przez PostgreSQL (nazw z przedrostkiem `pg_`).

## 20. Licencja programu

PostgreSQL (w tym `createuser`): PostgreSQL License, permisywna, podobna do BSD i MIT.

## 21. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/role-i-uwierzytelnianie.md` | gdy dobierasz opcje roli, ustawiasz hasło w skrypcie, konto nie loguje się albo nadajesz członkostwo |
| `references/klaster-probny.md` | gdy potrzebujesz własnego serwera do próby, `createuser` zgłasza brak serwera albo trzeba zatrzymać klaster |
| `scripts/klaster-probny.sh` | gdy trzeba założyć albo zatrzymać klaster próbny (przepisy 2 do 7) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `createuser` · danaco-id-0115 · plik `SKILL.md`

---
name: dropuser
description: "dropuser (PostgreSQL 18.6): usuwa rolę, czyli użytkownika, z klastra PostgreSQL; odmawia, dopóki rola jest właścicielem obiektów albo ma uprawnienia, więc najpierw trzeba wykonać REASSIGN OWNED i DROP OWNED w psql. OBOWIĄZKOWO użyj do usunięcia użytkownika PostgreSQL, konta aplikacji po wycofaniu usługi albo ról testowych w skrypcie sprzątającym; opcja if-exists nie zgłasza błędu, gdy roli nie ma. Cel potwierdź parametrami h i p, bo inaczej polecenie trafi do domyślnego gniazda. Do odebrania dostępu bez usuwania roli służy ALTER ROLE NOLOGIN w psql, a użytkownika MariaDB usuwa DROP USER w mariadb."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dropuser (PostgreSQL): PostgreSQL License"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0129
  program: dropuser
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# dropuser

Skill opisuje polecenie `dropuser` w wersji PostgreSQL 18.6, zainstalowane na serwerze danaco-nexus. Program usuwa
rolę (użytkownika) z klastra PostgreSQL.

## Do czego służy

`dropuser` wykonuje polecenie `DROP ROLE`: usuwa wskazaną rolę z klastra. Jest odpowiednikiem `createuser` i jest
przeznaczony do pracy w skryptach i w wierszu poleceń.

Najważniejsze cechy:

- usuwa rolę nieodwracalnie, razem z jej hasłem, ustawieniami i przynależnością do grup,
- odmawia, dopóki rola jest właścicielem obiektów albo ma uprawnienia w jakiejkolwiek bazie klastra,
- opcja `--if-exists` sprawia, że brak roli nie jest błędem,
- łączy się z klastrem przez gniazdo (`-h KATALOG`) i port (`-p PORT`),
- działa w milisekundach i nie wymaga sieci.

Pomiar: `dropuser --if-exists tester` usunął rolę testową, a `dropuser sklep_app` odmówił z komunikatem „owner of
database sklep”.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| usunięcie użytkownika PostgreSQL | `dropuser` | po przekazaniu lub usunięciu jego obiektów |
| usunięcie konta aplikacji po wycofaniu usługi | `dropuser` | po `dropdb` albo `REASSIGN OWNED` |
| sprzątanie ról testowych | `dropuser --if-exists` | w skrypcie |
| odebranie dostępu bez usuwania roli | `psql` z `ALTER ROLE ... NOLOGIN` | odwracalne |
| przekazanie własności obiektów | `psql` z `REASSIGN OWNED` | przed usunięciem roli |
| usunięcie baz roli | `dropdb` | gdy bazy mają zniknąć |
| założenie roli | `createuser` | |
| użytkownik MariaDB | `mariadb -e 'DROP USER ...'` | `dropuser` dotyczy PostgreSQL |

Zasada rozstrzygania: jeśli rola ma zniknąć na zawsze, użyj `dropuser` po przygotowaniu jej obiektów. Jeśli
chodzi tylko o zablokowanie logowania, użyj `ALTER ROLE ... NOLOGIN`.

### Czego dropuser nie robi

- Nie przekazuje i nie usuwa obiektów roli. Robią to `REASSIGN OWNED` i `DROP OWNED` w `psql`.
- Nie usuwa baz. Służy do tego `dropdb`.
- Nie tworzy kopii zapasowej.
- Nie rozłącza sesji roli.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `dropuser` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/dropuser` |
| Wersja | PostgreSQL 18.6 |
| Pozostałe polecenia | `createuser`, `psql`, `dropdb`, `pg_dump`, `pg_ctl`, `initdb` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `dropuser --version` |

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Klastry projektów leżą w katalogach projektów (na przykład
`/danaco-nexus/danaco-projects/sklep/pg`), a klaster próbny w `$TMPDIR` lub w katalogu sesji.

## Zasady uruchamiania

1. **Cel zawsze jawnie.** Podawaj `-h KATALOG_GNIAZDA -p PORT` albo ustaw `PGHOST` i `PGPORT`. Bez tego
   `dropuser` łączy się z domyślnym gniazdem zamiast klastra projektu.
2. **Najpierw obiekty.** Rolę będącą właścicielem baz lub obiektów przygotuj: `REASSIGN OWNED BY` i
   `DROP OWNED BY` w każdej bazie klastra.
3. **`--if-exists` w skryptach sprzątających.** Brak roli nie jest wtedy błędem.
4. **Sesje roli.** Sprawdź `pg_stat_activity` i zatrzymaj aplikację używającą roli.
5. **NOLOGIN, gdy nie ma pewności.** Zablokowanie logowania jest odwracalne, usunięcie nie.
6. **Nazwa potwierdzona.** Usuwaj tylko rolę wskazaną przez zleceniodawcę albo oczywistą rolę próbną.
7. **Weryfikacja po usunięciu.** Zapytanie do `pg_roles` potwierdza brak roli.

## Wywołanie wzorcowe

```bash
dropuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --if-exists sklep_test
```

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `--if-exists` | brak roli nie jest błędem |
| `-h KATALOG` | katalog gniazda lub nazwa hosta |
| `-p PORT` | port serwera |
| `-U ROLA` | rola, z której się łączysz |
| `--version` | wersja programu |

Opcji spoza tej tabeli nie dopisuj z pamięci. Sprawdź je w pomocy programu (`dropuser --help`).

Procedura usuwania roli z obiektami: `references/usuwanie-roli.md`. Audyt roli przed usunięciem:
`references/audyt-roli.md`.

## Przepisy

Przepisy uruchamiane zakładają klaster próbny w katalogu bieżącym skryptem `scripts/klaster-probny.sh`
(superużytkownik `test`, gniazdo w `klaster/sock`, bez TCP, losowy port w `klaster/port`) i zatrzymują go na końcu.
Połączenie ustawiają zmienne `PGHOST`, `PGPORT` i `PGUSER`.

### Przepis 1: wersja programu

```bash przepis
dropuser --version
# oczekiwane: dropuser (PostgreSQL) 18.6
```

### Przepis 2: usunięcie roli testowej

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createuser tester
przed=$(psql -d postgres -Atc "SELECT count(*) FROM pg_roles WHERE rolname='tester'")
dropuser tester
po=$(psql -d postgres -Atc "SELECT count(*) FROM pg_roles WHERE rolname='tester'")
echo "przed=$przed po=$po"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: przed=1 po=0
```

### Przepis 3: opcja if-exists dla roli, której nie ma

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
dropuser --if-exists nie_ma_takiej_roli > /dev/null 2>&1
echo "kod=$?"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: kod=0
```

### Przepis 4: błąd dla roli, której nie ma, bez if-exists

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
dropuser nie_ma_takiej_roli 2>&1 | grep -o 'does not exist' | sort -u
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: does not exist
```

### Przepis 5: odmowa dla roli będącej właścicielem bazy

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createuser sklep_app
createdb -O sklep_app sklep
dropuser sklep_app 2>&1 | grep -o 'owner of database' | sort -u
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: owner of database
```

### Przepis 6: przekazanie obiektów, odebranie uprawnień i usunięcie roli

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createuser sklep_app
createdb -O sklep_app sklep
psql -d postgres -qc "REASSIGN OWNED BY sklep_app TO test"
psql -d postgres -qc "DROP OWNED BY sklep_app"
psql -d sklep -qc "DROP OWNED BY sklep_app"
dropuser sklep_app
echo "po=$(psql -d postgres -Atc "SELECT count(*) FROM pg_roles WHERE rolname='sklep_app'")"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: po=0
```

### Przepis 7: odebranie logowania zamiast usunięcia roli

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createuser sklep_app
psql -d postgres -qc "ALTER ROLE sklep_app NOLOGIN"
psql -d postgres -Atc "SELECT rolcanlogin FROM pg_roles WHERE rolname='sklep_app'"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: f
```

### Przepis 8: usunięcie roli w klastrze projektu

```bash przepis-bez-uruchomienia
# powód: usuwa rolę w klastrze projektu wskazanym katalogiem gniazda w zmiennej KATALOG_GNIAZDA i portem w PORT; operacja nieodwracalna
psql -h "$KATALOG_GNIAZDA" -p "$PORT" -d postgres -Atc "SELECT datname FROM pg_database WHERE datdba = (SELECT oid FROM pg_roles WHERE rolname = 'sklep_app')"
dropuser -h "$KATALOG_GNIAZDA" -p "$PORT" --if-exists sklep_app
```

### Przepis 9: porządkowanie obiektów roli w każdej bazie klastra

```bash przepis-bez-uruchomienia
# powód: wykonuje REASSIGN OWNED i DROP OWNED w bazach klastra projektu, co zmienia właściciela i usuwa obiekty
for baza in $(psql -h "$KATALOG_GNIAZDA" -p "$PORT" -d postgres -Atc "SELECT datname FROM pg_database WHERE datallowconn"); do
  psql -h "$KATALOG_GNIAZDA" -p "$PORT" -d "$baza" -qc "REASSIGN OWNED BY sklep_app TO administrator"
  psql -h "$KATALOG_GNIAZDA" -p "$PORT" -d "$baza" -qc "DROP OWNED BY sklep_app"
done
```

## Scenariusze zleceń

### A. Usuń użytkownika aplikacji po wycofaniu usługi

1. Ustal klaster (`-h`, `-p`), nazwę roli i rolę docelową, która przejmie obiekty.
2. Sprawdź audyt roli (`references/audyt-roli.md`): bazy należące do roli, sesje, obiekty.
3. Zatrzymaj aplikację korzystającą z roli.
4. Wykonaj `REASSIGN OWNED` i `DROP OWNED` w każdej bazie, gdzie rola ma obiekty.
5. Uruchom `dropuser` i potwierdź brak roli w `pg_roles`.

### B. Wycofanie całej usługi (baza i rola)

1. Wykonaj kopię `pg_dump -Fc` bazy usługi.
2. Usuń bazę `dropdb`.
3. Usuń rolę `dropuser`.
4. Zaktualizuj `README.md` katalogu klastra.

### C. Sprzątanie ról testowych

1. Nadawaj rolom testowym wspólny przedrostek (`test_`, `tmp_`).
2. Wypisz nazwy z `pg_roles` filtrem po przedrostku.
3. W pętli użyj `dropuser --if-exists`.
4. Sprawdź, że lista jest pusta.

### D. Odebranie dostępu bez usuwania

1. Wykonaj `ALTER ROLE nazwa NOLOGIN`.
2. Zamknij aktywne sesje roli po uzgodnieniu (`pg_terminate_backend`).
3. Zapisz w raporcie, że rola pozostaje w klastrze i może być przywrócona `ALTER ROLE nazwa LOGIN`.

### E. Odmowa usunięcia

1. Przeczytaj komunikat; „owner of database ...” oznacza, że rola jest właścicielem bazy.
2. Wykonaj procedurę z `references/usuwanie-roli.md`.
3. Powtórz `dropuser`.

## Najczęstsze pułapki

1. **Brak `-h` i `-p`.** Polecenie trafia do domyślnego gniazda, a nie do klastra projektu.
2. **Rola jest właścicielem bazy lub obiektów.** `dropuser` odmawia; najpierw `REASSIGN OWNED` i `DROP OWNED`.
3. **`DROP OWNED` tylko w jednej bazie.** Trzeba je wykonać w każdej bazie klastra, w której rola ma obiekty.
4. **Kolejność poleceń.** `DROP OWNED` przed `REASSIGN OWNED` usuwa obiekty, które miały zostać.
5. **Brak `--if-exists` w skrypcie sprzątającym.** Kończy się błędem, gdy roli już nie ma.
6. **Usunięcie roli, która jest jeszcze potrzebna.** Operacja jest nieodwracalna; wybierz `NOLOGIN`, gdy nie ma pewności.
7. **Aktywne sesje roli.** Aplikacja nadal działa na tym koncie; zatrzymaj ją przed usunięciem.
8. **Usuwanie roli administracyjnej.** Nie usuwaj superużytkownika klastra ani ról infrastruktury.
9. **Hasła w raporcie.** Dane dostępowe nie trafiają do raportu.
10. **Użytkownik MariaDB.** `dropuser` dotyczy PostgreSQL; w MariaDB użyj `DROP USER`.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `role ... cannot be dropped because some objects depend on it` | rola ma obiekty lub uprawnienia | `REASSIGN OWNED` i `DROP OWNED` w każdej bazie |
| `owner of database ...` | rola jest właścicielem bazy | `REASSIGN OWNED` albo `dropdb` |
| `role ... does not exist` | brak roli lub zły klaster | sprawdź `-h`, `-p` i nazwę |
| `could not connect to server` | zły katalog gniazda lub port | popraw `-h` i `-p` |
| `permission denied to drop role` | brak uprawnień | użyj superużytkownika lub roli z `CREATEROLE` |
| `current user cannot be dropped` | próba usunięcia własnej roli | połącz się inną rolą |
| rola wraca po usunięciu | inny klaster lub automatyzacja | sprawdź, czy skrypt jej nie odtwarza |
| aplikacja zgłasza błąd logowania | usunięto rolę aplikacji | zaktualizuj konfigurację albo przywróć rolę |

## Weryfikacja wyniku

1. `SELECT count(*) FROM pg_roles WHERE rolname = 'nazwa'` zwraca 0.
2. Kod wyjścia `dropuser` równy 0.
3. Obiekty roli przekazane lub usunięte zgodnie z planem (sprawdzone w każdej bazie).
4. Aplikacje nie próbują logować się usuniętą rolą.
5. W raporcie zapisano klaster, nazwę roli, rolę docelową i wynik weryfikacji.

## Łączenie z innymi programami

1. `psql` wykonuje `REASSIGN OWNED`, `DROP OWNED`, `ALTER ROLE` i zapytania audytu.
2. `dropdb` usuwa bazy roli, `createuser` zakłada rolę, `createdb` zakłada bazę.
3. `pg_dump` robi kopię przed usunięciem obiektów.
4. `pg_ctl` zatrzymuje klaster próbny po pracy.
5. `initdb` zakłada klaster, w którym rola miałaby działać.

## Listy kontrolne

### Przed usunięciem

- [ ] Nazwa roli potwierdzona przez zleceniodawcę lub rola próbna.
- [ ] Cel (`-h`, `-p`) potwierdzony.
- [ ] Audyt roli wykonany (bazy, obiekty, sesje).
- [ ] Rola docelowa dla obiektów wybrana.
- [ ] Aplikacja używająca roli zatrzymana.
- [ ] Kopia wykonana, jeśli rola posiada cenne obiekty.

### Po usunięciu

- [ ] Roli nie ma w `pg_roles`.
- [ ] Obiekty przekazane lub usunięte zgodnie z planem.
- [ ] Aplikacje skonfigurowane bez usuniętej roli.
- [ ] Klaster próbny zatrzymany, katalog usunięty poleceniem `rm`.
- [ ] Raport zawiera klaster, rolę i wynik weryfikacji.

## Wzór raportu

| Pole | Treść |
|---|---|
| Klaster | katalog gniazda i port |
| Rola | nazwa usuniętej roli |
| Obiekty | co przekazano, co usunięto, w których bazach |
| Polecenia | `REASSIGN OWNED`, `DROP OWNED`, `dropuser` z opcjami |
| Weryfikacja | wynik zapytania do `pg_roles` |
| Uwagi | zatrzymana aplikacja, rola docelowa, alternatywa `NOLOGIN` |

## Odczyt komunikatów o odmowie

Odmowa `dropuser` zawiera wskazówkę, co blokuje usunięcie. Typowe formy:

| Fragment komunikatu | Co znaczy | Następny krok |
|---|---|---|
| `owner of database nazwa` | rola jest właścicielem bazy | `REASSIGN OWNED` albo `dropdb` tej bazy |
| `owner of table`, `owner of schema` | rola jest właścicielem obiektów w bazie | `REASSIGN OWNED` w tej bazie |
| `privileges for ...` | rola ma nadane uprawnienia | `DROP OWNED BY` w tej bazie |
| `N objects in database nazwa` | liczba obiektów w innej bazie | wykonaj porządkowanie w tej bazie |
| `cannot be dropped because some objects depend on it` | ogólna odmowa | audyt roli, potem procedura |

Szczegóły zależności wypisuje serwer po komunikacie głównym. Przeczytaj je w całości, zanim zaczniesz
porządkować obiekty, bo wskazują dokładnie, w której bazie i jaki obiekt trzyma rolę.

## Ilustracja skryptu sprzątającego

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Pokazuje usuwanie ról o wspólnym
przedrostku z listą do sprawdzenia przed pętlą:

```bash
export PGHOST="$KATALOG_GNIAZDA" PGPORT="$PORT"
psql -d postgres -Atc "SELECT rolname FROM pg_roles WHERE rolname LIKE 'tmp\_%' ORDER BY 1"
for rola in $(psql -d postgres -Atc "SELECT rolname FROM pg_roles WHERE rolname LIKE 'tmp\_%'"); do
  dropuser --if-exists "$rola"
done
```

Zmienne `KATALOG_GNIAZDA` i `PORT` ustaw na klaster, którego dotyczy zlecenie. Pętla zadziała tylko dla ról
bez obiektów; dla pozostałych wykonaj najpierw procedurę przekazania obiektów.

## Wskazówki dla skryptów

- `dropuser` bez `--if-exists` kończy skrypt błędem, gdy roli nie ma.
- Nazwy ról przekazuj w cudzysłowach.
- Wynik sprawdzaj kodem wyjścia, a skutek zapytaniem do `pg_roles`.
- Połączenie ustawiaj zmiennymi `PGHOST`, `PGPORT`, `PGUSER`, a nie powtarzaj parametrów w wielu miejscach.
- Hasła przekazuj przez zmienną `PGPASSWORD` ustawianą w środowisku zadania lub plik haseł o prawach 0600, nie
  w wierszu poleceń.

## Różnice między usunięciem a zablokowaniem

| Cecha | `dropuser` | `ALTER ROLE ... NOLOGIN` |
|---|---|---|
| odwracalność | nieodwracalne | odwracalne (`LOGIN`) |
| obiekty roli | muszą zostać wcześniej przekazane | zostają bez zmian |
| hasło i ustawienia | znikają | zostają |
| przynależność do grup | znika | zostaje |
| sesje | nie rozłącza | nie rozłącza istniejących sesji |
| zastosowanie | trwałe wycofanie roli | czasowa blokada, brak pewności co do potrzeby roli |

Przy wątpliwości wybierz zablokowanie, a usunięcie wykonaj później, po potwierdzeniu, że rola nie jest już
potrzebna.

## Bezpieczeństwo operacji

1. Rola będąca właścicielem cennych obiektów: najpierw `REASSIGN OWNED`, a nie `DROP OWNED`.
2. Nigdy nie usuwaj roli superużytkownika klastra ani roli, której używa usługa infrastruktury.
3. Przed usunięciem roli aplikacji sprawdź, kto z niej korzysta (`pg_stat_activity`, konfiguracje aplikacji).
4. Zmiany roli w klastrze projektu zapisz w `README.md` katalogu klastra.
5. Hasło usuwanej roli nie powinno nigdzie zostać w plikach roboczych; usuń je ze zmiennych środowiskowych
   zadania.

## Kolejność działań w skrócie

1. Ustal klaster (`-h`, `-p`) i dokładną nazwę roli.
2. Wykonaj audyt: bazy należące do roli, obiekty, grupy, sesje.
3. Wybierz rolę docelową dla obiektów albo zdecyduj o ich usunięciu.
4. Zatrzymaj aplikację używającą roli.
5. Wykonaj `REASSIGN OWNED` i `DROP OWNED` w każdej bazie, gdzie rola ma obiekty.
6. Uruchom `dropuser` (z `--if-exists` w skrypcie).
7. Potwierdź brak roli w `pg_roles` i opisz wynik w raporcie.

## Rozstrzyganie niejasności w zleceniu

- „Usuń użytkownika”: ustal nazwę roli i klaster. Bez jednoznacznej nazwy nie usuwaj niczego.
- „Zablokuj użytkownika”: zwykle wystarczy `ALTER ROLE ... NOLOGIN`, a nie usunięcie.
- „Wycofaj usługę”: ustal, czy bazy mają zostać usunięte czy zachowane, i wybierz kolejność z
  `references/usuwanie-roli.md`.
- „Usuń wszystkich użytkowników testowych”: ustal przedrostek nazw i przejrzyj listę przed usunięciem.
- „Rola nie daje się usunąć”: wykonaj audyt, nie wymuszaj przez usuwanie obiektów bez decyzji.

## Najczęstsze pytania

**Czy można cofnąć dropuser?**
Nie. Rolę można założyć ponownie, ale jej hasło, ustawienia i przynależności trzeba odtworzyć.

**Dlaczego dropuser odmawia?**
Rola jest właścicielem bazy lub obiektów albo ma uprawnienia. Wykonaj procedurę z `references/usuwanie-roli.md`.

**Czy `DROP OWNED` wystarczy w jednej bazie?**
Nie. Wykonaj je w każdej bazie klastra, w której rola ma obiekty lub uprawnienia.

**Czy mogę usunąć własną rolę?**
Nie; połącz się inną rolą.

**Czy dropuser usuwa użytkownika MariaDB?**
Nie. W MariaDB użyj `DROP USER` w `mariadb`.

## Słownik pojęć

- **Rola:** konto lub grupa w PostgreSQL; użytkownik to rola z prawem logowania.
- **REASSIGN OWNED:** przekazanie własności obiektów roli innej roli.
- **DROP OWNED:** usunięcie obiektów roli i jej uprawnień w bieżącej bazie.
- **NOLOGIN:** atrybut roli uniemożliwiający logowanie.
- **Klaster:** katalog danych obsługiwany przez jeden serwer, zawierający wiele baz.
- **Gniazdo:** plik uniksowy, przez który klient łączy się z serwerem na tym samym komputerze.

## Granice zastosowania

`dropuser` wykonuje jedną operację i nie rozstrzyga, co ma się stać z obiektami roli ani czy rola jest jeszcze
potrzebna. Decyzje o własności obiektów podejmuje zleceniodawca; wykonawca je realizuje i opisuje w raporcie.
Jeżeli zlecenie wskazuje rolę wyglądającą na infrastrukturalną (superużytkownik, rola usługi systemowej),
zgłoś zamawiającemu, że potrzebne jest jednoznaczne potwierdzenie, i nie wykonuj operacji do czasu jego uzyskania.

## Pliki paczki

- `references/usuwanie-roli.md`: sięgnij po nią, gdy `dropuser` odmawia z powodu obiektów, usuwasz konto aplikacji,
  planujesz kolejność z `dropdb` albo wybierasz `NOLOGIN` zamiast usunięcia.
- `references/audyt-roli.md`: sięgnij po nią przed usunięciem roli, żeby sprawdzić bazy, obiekty, grupy i sesje,
  albo gdy ćwiczysz operację na klastrze próbnym.
- `scripts/klaster-probny.sh`: uruchom go, żeby założyć klaster próbny (start) i zatrzymać go (stop) na gnieździe
  i losowym porcie.

## Licencja programu

PostgreSQL jest wydawany na licencji PostgreSQL License (permisywnej, podobnej do BSD i MIT). Użycie komercyjne
jest dozwolone bez ograniczeń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropuser` · danaco-id-0129 · plik `SKILL.md`

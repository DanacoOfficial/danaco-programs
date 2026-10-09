---
name: dropdb
description: "dropdb (PostgreSQL 18.6): nieodwracalnie usuwa bazę z klastra (DROP DATABASE); opcja if-exists nie zgłasza błędu, gdy bazy nie ma, a opcja f najpierw rozłącza aktywne sesje. OBOWIĄZKOWO użyj do usunięcia zbędnej bazy testowej, do odtworzenia bazy od zera przed pg_restore i do sprzątania baz tymczasowych w skrypcie. Przed usunięciem cennej bazy zrób kopię pg_dump, bo nie ma kosza ani cofnięcia, a cel potwierdź parametrami h i p, inaczej polecenie trafi do domyślnego gniazda zamiast klastra projektu. Do wyczyszczenia danych z zachowaniem bazy służy TRUNCATE albo DROP SCHEMA CASCADE w psql."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dropdb (PostgreSQL): PostgreSQL License"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0128
  program: dropdb
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "18.6"
---

# dropdb

Skill opisuje polecenie `dropdb` w wersji PostgreSQL 18.6, zainstalowane na serwerze danaco-nexus. Program usuwa
bazę danych z klastra PostgreSQL.

## Do czego służy

`dropdb` wykonuje polecenie `DROP DATABASE`: usuwa wskazaną bazę z klastra razem z całą jej zawartością. Jest
odpowiednikiem `createdb` i jest przeznaczony do pracy w skryptach i w wierszu poleceń.

Najważniejsze cechy:

- usuwa bazę nieodwracalnie, bez kosza i bez możliwości cofnięcia,
- opcja `--if-exists` sprawia, że brak bazy nie jest błędem,
- opcja `-f` (`--force`) najpierw rozłącza aktywne sesje,
- łączy się z klastrem przez gniazdo (`-h KATALOG`) i port (`-p PORT`),
- działa w milisekundach i nie wymaga sieci.

Pomiar: `dropdb --if-exists sklep_test` na testowym klastrze usunął świeżo założoną bazę z kodem 0.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| usunięcie zbędnej bazy testowej | `dropdb` | `--if-exists` w skryptach |
| odtworzenie bazy od zera przed `pg_restore` | `dropdb`, `createdb`, `pg_restore` | kopia najpierw |
| sprzątanie baz tymczasowych w skrypcie | `dropdb --if-exists` | nazwy z przedrostkiem testowym |
| wyczyszczenie danych z zachowaniem bazy | `psql` z `TRUNCATE` | baza i jej ustawienia zostają |
| wyczyszczenie schematu | `psql` z `DROP SCHEMA ... CASCADE` | |
| usunięcie całego klastra testowego | `pg_ctl stop`, katalog poleceniem `rm` | do kosza |
| usunięcie roli | `dropuser` | rola nie może być właścicielem bazy |
| zrobienie kopii | `pg_dump` | przed usunięciem |
| założenie bazy | `createdb` | |

Zasada rozstrzygania: jeśli trzeba pozbyć się całej bazy, użyj `dropdb`. Jeśli ma zniknąć tylko zawartość, użyj
`TRUNCATE` albo `DROP SCHEMA` w `psql`.

### Czego dropdb nie robi

- Nie tworzy kopii zapasowej.
- Nie zapyta o potwierdzenie (poza trybem interaktywnym, jeśli go włączono) i nie cofnie operacji.
- Nie usuwa roli właściciela bazy. Służy do tego `dropuser`.
- Nie usunie bazy, do której są podłączone sesje, bez opcji `-f`.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `dropdb` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/dropdb` |
| Wersja | PostgreSQL 18.6 |
| Pozostałe polecenia | `createdb`, `psql`, `pg_dump`, `pg_restore`, `pg_ctl`, `initdb` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `dropdb --version` |

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Klastry projektów leżą w katalogach projektów (na przykład
`/danaco-nexus/danaco-projects/sklep/pg`), a klaster próbny w `$TMPDIR` lub w katalogu sesji.

## Zasady uruchamiania

1. **Cel zawsze jawnie.** Podawaj `-h KATALOG_GNIAZDA -p PORT` albo ustaw `PGHOST` i `PGPORT`. Bez tego `dropdb`
   trafia do domyślnego gniazda, a nie do klastra projektu. Cel potwierdź poleceniem `psql -l` z tymi samymi
   parametrami.
2. **Kopia przed usunięciem.** `pg_dump -Fc -d baza -f baza.dump` i sprawdzenie rozmiaru, jeśli baza zawiera
   cokolwiek cennego.
3. **`--if-exists` w skryptach sprzątających.** Brak bazy nie jest wtedy błędem.
4. **`-f` świadomie.** Rozłącza aktywne sesje; użyj tylko dla bazy próbnej lub po uzgodnieniu z właścicielem
   aplikacji.
5. **Nazwa potwierdzona.** Usuwaj tylko bazę wskazaną przez zleceniodawcę albo oczywistą bazę próbną.
6. **Weryfikacja po usunięciu.** Zapytanie do `pg_database` potwierdza brak bazy.
7. **Opis katalogu.** Jeśli klaster był opisany w `README.md`, zaktualizuj wpis.

## Wywołanie wzorcowe

```bash
dropdb -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --if-exists sklep_test
```

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `--if-exists` | brak bazy nie jest błędem |
| `-f`, `--force` | rozłącza aktywne sesje przed usunięciem |
| `-h KATALOG` | katalog gniazda lub nazwa hosta |
| `-p PORT` | port serwera |
| `-U ROLA` | rola, z której się łączysz |
| `--version` | wersja programu |

Opcji spoza tej tabeli nie dopisuj z pamięci. Sprawdź je w pomocy programu (`dropdb --help`).

Bezpieczne usuwanie, sprawdzenie celu i sesje: `references/bezpieczne-usuwanie-bazy.md`. Kopia i odtworzenie:
`references/kopia-i-odtworzenie.md`.

## Przepisy

Przepisy uruchamiane zakładają klaster próbny w katalogu bieżącym skryptem `scripts/klaster-probny.sh` (superużytkownik
`test`, gniazdo w `klaster/sock`, bez TCP, losowy port w `klaster/port`) i zatrzymują go na końcu. Połączenie
ustawiają zmienne `PGHOST`, `PGPORT` i `PGUSER`.

### Przepis 1: wersja programu

```bash przepis
dropdb --version
# oczekiwane: dropdb (PostgreSQL) 18.6
```

### Przepis 2: usunięcie świeżo założonej bazy

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createdb sklep_test
przed=$(psql -d postgres -Atc "SELECT count(*) FROM pg_database WHERE datname='sklep_test'")
dropdb sklep_test
po=$(psql -d postgres -Atc "SELECT count(*) FROM pg_database WHERE datname='sklep_test'")
echo "przed=$przed po=$po"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: przed=1 po=0
```

### Przepis 3: opcja if-exists dla bazy, której nie ma

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
dropdb --if-exists nie_ma_takiej_bazy > /dev/null 2>&1
echo "kod=$?"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: kod=0
```

### Przepis 4: błąd dla bazy, której nie ma, bez if-exists

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
dropdb nie_ma_takiej_bazy 2>&1 | grep -o 'does not exist' | sort -u
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: does not exist
```

### Przepis 5: odmowa przy aktywnej sesji i usunięcie z opcją f

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createdb sklep_test
psql -d sklep_test -Atc "SELECT pg_sleep(60)" > /dev/null 2>&1 &
sesja=$!
sleep 1
dropdb sklep_test 2>&1 | grep -o 'being accessed by other users' | sort -u
dropdb -f sklep_test
psql -d postgres -Atc "SELECT count(*) FROM pg_database WHERE datname='sklep_test'"
kill "$sesja" 2>/dev/null
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: being accessed by other users
# oczekiwane: 0
```

### Przepis 6: kopia, usunięcie i odtworzenie bazy

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createdb sklep_test
psql -d sklep_test -qc "CREATE TABLE klienci (id int PRIMARY KEY, nazwa text); INSERT INTO klienci SELECT g, 'klient ' || g FROM generate_series(1,3) g"
pg_dump -Fc -d sklep_test -f sklep_test.dump
dropdb sklep_test
createdb sklep_test
pg_restore -d sklep_test sklep_test.dump
echo "wiersze=$(psql -d sklep_test -Atc 'SELECT count(*) FROM klienci')"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: wiersze=3
```

### Przepis 7: sprzątanie baz tymczasowych po przedrostku

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/klaster-probny.sh" start "$PWD/klaster"
export PGHOST="$PWD/klaster/sock" PGPORT=$(cat klaster/port) PGUSER=test
createdb tmp_a
createdb tmp_b
for baza in $(psql -d postgres -Atc "SELECT datname FROM pg_database WHERE datname LIKE 'tmp\_%'"); do
  dropdb --if-exists "$baza"
done
echo "pozostalo=$(psql -d postgres -Atc "SELECT count(*) FROM pg_database WHERE datname LIKE 'tmp\_%'")"
sh "$SKILL_DIR/scripts/klaster-probny.sh" stop "$PWD/klaster"
# oczekiwane: pozostalo=0
```

### Przepis 8: usunięcie bazy w klastrze projektu

```bash przepis-bez-uruchomienia
# powód: usuwa bazę w klastrze projektu wskazanym katalogiem gniazda w zmiennej KATALOG_GNIAZDA i portem w PORT; operacja nieodwracalna
psql -h "$KATALOG_GNIAZDA" -p "$PORT" -l
pg_dump -h "$KATALOG_GNIAZDA" -p "$PORT" -Fc -d sklep_test -f sklep_test.dump
dropdb -h "$KATALOG_GNIAZDA" -p "$PORT" --if-exists sklep_test
```

### Przepis 9: wyczyszczenie danych bez usuwania bazy

```bash przepis-bez-uruchomienia
# powód: zmienia dane w bazie projektu wskazanej zmiennymi połączenia; operacja nieodwracalna
psql -h "$KATALOG_GNIAZDA" -p "$PORT" -d sklep_test -c "TRUNCATE klienci, zamowienia"
```

## Scenariusze zleceń

### A. Usuń bazę testową

1. Ustal klaster (katalog gniazda i port) i dokładną nazwę bazy.
2. Wypisz listę baz: `psql -h ... -p ... -l`.
3. Jeśli baza jest cenna, wykonaj `pg_dump -Fc` i sprawdź rozmiar pliku.
4. Uruchom `dropdb -h ... -p ... --if-exists nazwa`.
5. Potwierdź brak bazy zapytaniem do `pg_database`.

### B. Odtwórz bazę od zera z kopii

1. Wykonaj i sprawdź kopię `pg_dump -Fc`.
2. `dropdb`, `createdb`, `pg_restore -d baza -j 4 kopia.dump`.
3. Porównaj liczby wierszy i sumy kontrolne z danymi sprzed usunięcia.

### C. Sprzątanie baz tymczasowych

1. Nadawaj bazom tymczasowym wspólny przedrostek (`tmp_`, `test_`).
2. Wypisz nazwy z `pg_database` filtrem po przedrostku.
3. W pętli użyj `dropdb --if-exists`.
4. Sprawdź, że lista jest pusta.

### D. Baza jest używana przez sesje

1. Wypisz sesje z `pg_stat_activity` dla tej bazy.
2. Dla bazy próbnej użyj `dropdb -f`.
3. Dla bazy aplikacji zatrzymaj aplikację albo uzgodnij rozłączenie sesji z właścicielem.
4. Nie zakończysz sesji `pg_terminate_backend` bez uzgodnienia.

### E. Usunięcie klastra próbnego

1. Zatrzymaj serwer `pg_ctl -D dane stop -m fast`.
2. Usuń katalog danych poleceniem `rm` (do kosza).
3. Zaktualizuj `README.md` katalogu, jeśli klaster był w nim opisany.

## Najczęstsze pułapki

1. **Brak `-h` i `-p`.** Polecenie trafia do domyślnego gniazda, a nie do klastra projektu.
2. **Brak kopii.** Operacja jest nieodwracalna; baza znika z dysku.
3. **`-f` na bazie produkcyjnej.** Rozłącza użytkowników bez uprzedzenia.
4. **Brak `--if-exists` w skrypcie sprzątającym.** Kończy się błędem, gdy bazy już nie ma.
5. **Zbyt ogólna nazwa.** Pomyłka w nazwie usuwa inną bazę niż zamierzona.
6. **Usuwanie bazy, której właścicielem jest rola do usunięcia.** `dropuser` odmówi, dopóki baza istnieje.
7. **Aplikacja łączy się z nieistniejącą bazą.** Po usunięciu zaktualizuj konfigurację lub ją zatrzymaj.
8. **`sudo rm` przy usuwaniu klastra.** Kasuje od razu; używaj zwykłego `rm` (do kosza).
9. **Brak weryfikacji po usunięciu.** Sprawdź `pg_database`.
10. **Kopie w katalogu domowym.** Kopie robocze trzymaj w `$TMPDIR` lub katalogu projektu z opisem.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `database ... is being accessed by other users` | aktywne sesje | `-f` dla bazy próbnej albo rozłącz aplikację |
| `database ... does not exist` | brak bazy lub zły klaster | sprawdź `psql -l` z tymi samymi `-h` i `-p` |
| `could not connect to server` | zły katalog gniazda lub port | popraw `-h` i `-p` |
| `permission denied to drop database` | rola bez uprawnień | użyj właściciela bazy lub superużytkownika |
| `cannot drop the currently open database` | połączenie z usuwaną bazą | połącz się z `postgres` |
| baza wciąż na liście po `dropdb` | inny klaster | porównaj `-h` i `-p` |
| `pg_restore` zgłasza błąd po odtworzeniu | zrzut z innej wersji lub brak roli | sprawdź komunikat, utwórz brakujące role |
| pętla sprzątająca usuwa zbyt wiele | zbyt ogólny filtr nazwy | zawęź filtr do przedrostka |

## Weryfikacja wyniku

1. `psql -l` lub `SELECT count(*) FROM pg_database WHERE datname='nazwa'` zwraca brak bazy.
2. Dla odtworzenia: liczba wierszy i suma kontrolna zgodne z danymi sprzed usunięcia.
3. Kod wyjścia `dropdb` równy 0.
4. Brak sesji, które nadal próbują łączyć się z usuniętą bazą.
5. W raporcie zapisano klaster, nazwę bazy, kopię i wynik weryfikacji.

## Łączenie z innymi programami

1. `psql -l` wypisuje bazy i potwierdza cel przed usunięciem.
2. `pg_dump` robi kopię przed usunięciem, `pg_restore` odtwarza.
3. `createdb` zakłada bazę po usunięciu.
4. `dropuser` usuwa rolę po usunięciu jej baz.
5. `pg_ctl` zatrzymuje klaster przed usunięciem katalogu danych.
6. `initdb` zakłada nowy klaster, gdy stary został usunięty.

## Listy kontrolne

### Przed usunięciem

- [ ] Nazwa bazy potwierdzona przez zleceniodawcę lub oczywista (baza próbna).
- [ ] Cel (`-h`, `-p`) potwierdzony poleceniem `psql -l`.
- [ ] Kopia `pg_dump` wykonana i sprawdzona, jeśli baza jest cenna.
- [ ] Sesje sprawdzone w `pg_stat_activity`.
- [ ] Wybrano `--if-exists` lub jego brak zgodnie z potrzebą skryptu.
- [ ] Opcja `-f` tylko świadomie.

### Po usunięciu

- [ ] Baza nie występuje w `pg_database`.
- [ ] Aplikacje nie próbują łączyć się z usuniętą bazą.
- [ ] Dla odtworzenia: dane zgodne z danymi sprzed usunięcia.
- [ ] Klaster próbny zatrzymany, katalog usunięty poleceniem `rm`.
- [ ] Raport zawiera klaster, nazwę bazy i informację o kopii.

## Wzór raportu

| Pole | Treść |
|---|---|
| Klaster | katalog gniazda i port |
| Baza | nazwa usuniętej bazy |
| Kopia | plik i rozmiar albo informacja o braku kopii i powód |
| Polecenie | pełne wywołanie `dropdb` z opcjami |
| Weryfikacja | wynik zapytania do `pg_database` |
| Uwagi | sesje rozłączone opcją `-f`, aplikacje wymagające konfiguracji |

## Diagnoza sesji przed usunięciem

Jeżeli `dropdb` odmawia z powodu sesji, zapytaj serwer, kto jest podłączony:

```sql
SELECT pid, usename, application_name, state, left(query, 50) AS zapytanie
FROM pg_stat_activity
WHERE datname = 'sklep_test' AND pid <> pg_backend_pid();
```

Jak czytać wynik:

| Stan sesji | Znaczenie | Postępowanie |
|---|---|---|
| `active` | wykonuje zapytanie | poczekaj albo uzgodnij rozłączenie |
| `idle` | połączona, bezczynna | zwykle bezpiecznie rozłączyć, jeśli to baza próbna |
| `idle in transaction` | trzyma otwartą transakcję | najczęściej pozostałość po skrypcie; `pg_cancel_backend(pid)` |

Kolejność eskalacji: najpierw zatrzymaj aplikację lub skrypt, potem `pg_cancel_backend(pid)` (przerywa
zapytanie), na końcu `-f` albo `pg_terminate_backend(pid)` po uzgodnieniu z właścicielem. Sesje pozostawione przez
skrypty (`idle in transaction`) zgłoś w raporcie jako obserwację.

## Ilustracja skryptu sprzątającego

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Pokazuje usuwanie baz o wspólnym
przedrostku z potwierdzeniem celu:

```bash
export PGHOST="$KATALOG_GNIAZDA" PGPORT="$PORT"
psql -d postgres -Atc "SELECT datname FROM pg_database WHERE datname LIKE 'tmp\_%' ORDER BY 1"
for baza in $(psql -d postgres -Atc "SELECT datname FROM pg_database WHERE datname LIKE 'tmp\_%'"); do
  dropdb --if-exists "$baza"
done
```

Pierwsze polecenie wypisuje bazy do usunięcia, żeby można było sprawdzić listę przed pętlą. Zmienne
`KATALOG_GNIAZDA` i `PORT` ustaw na klaster, którego dotyczy zlecenie.

## Granice zastosowania

`dropdb` wykonuje jedną operację: usuwa bazę. Nie decyduje, czy bazę wolno usunąć, nie sprawdza zależności
aplikacji od tej bazy i nie informuje użytkowników. Odpowiedzialność za nazwę, klaster i kopię leży po stronie
wykonawcy zlecenia. Jeżeli zlecenie nie wskazuje jednoznacznie bazy, albo wskazuje bazę o nazwie sugerującej
środowisko produkcyjne, zgłoś zamawiającemu, że potrzebne jest jednoznaczne potwierdzenie, i nie wykonuj
operacji do czasu jego uzyskania.

## Wskazówki dla skryptów

- Stosuj `set -e` ostrożnie: `dropdb` bez `--if-exists` zakończy skrypt błędem, gdy bazy nie ma.
- Nazwy baz przekazuj w cudzysłowach, bo nazwy mogą zawierać znaki specjalne.
- Wynik `dropdb` sprawdzaj kodem wyjścia, a skutek zapytaniem do `pg_database`.
- Połączenie ustawiaj zmiennymi `PGHOST`, `PGPORT`, `PGUSER`, a nie wpisuj parametrów w wielu miejscach.
- Hasła przekazuj przez zmienną `PGPASSWORD` ustawianą w środowisku zadania lub plik haseł o prawach 0600, nie
  w wierszu poleceń.

## Kolejność działań w skrócie

1. Ustal klaster (`-h`, `-p`) i dokładną nazwę bazy.
2. Wypisz bazy (`psql -l`) i sprawdź sesje (`pg_stat_activity`).
3. Jeśli baza jest cenna, wykonaj i sprawdź kopię `pg_dump -Fc`.
4. Uruchom `dropdb` z `--if-exists` (w skrypcie) i, gdy trzeba, z `-f`.
5. Potwierdź brak bazy w `pg_database`.
6. Jeśli odtwarzasz bazę, wykonaj `createdb` i `pg_restore`, a potem porównaj liczby wierszy.
7. Zapisz w raporcie klaster, bazę, kopię i wynik weryfikacji.

## Rozstrzyganie niejasności w zleceniu

- „Usuń bazę”: ustal nazwę i klaster. Bez jednoznacznej nazwy nie usuwaj niczego, bo operacja jest
  nieodwracalna.
- „Wyczyść bazę”: zwykle chodzi o dane, więc `TRUNCATE` albo `DROP SCHEMA`, a nie `dropdb`.
- „Zacznij od zera”: kopia, `dropdb`, `createdb`, `pg_restore` albo migracje.
- „Usuń wszystkie bazy testowe”: ustal przedrostek nazw i przejrzyj listę przed usunięciem.
- „Baza jest zajęta”: sprawdź sesje; `-f` tylko dla bazy próbnej.

## Najczęstsze pytania

**Czy można cofnąć dropdb?**
Nie. Odzyskanie jest możliwe tylko z kopii zapasowej.

**Czy dropdb zapyta o potwierdzenie?**
W trybie nieinteraktywnym nie zapyta. Dlatego cel i nazwę potwierdzaj samodzielnie przed wywołaniem.

**Czy mogę usunąć bazę, z którą jestem połączony?**
Nie; połącz się z inną bazą, na przykład `postgres`.

**Czy dropdb usunie rolę właściciela?**
Nie. Rolę usuwa `dropuser`, ale dopiero po usunięciu lub przekazaniu jej obiektów.

**Czy `-f` jest bezpieczne?**
Rozłącza sesje bez uprzedzenia, więc nie stosuj go dla bazy produkcyjnej.

## Słownik pojęć

- **Baza danych:** osobny zbiór danych w klastrze PostgreSQL.
- **Klaster:** katalog danych obsługiwany przez jeden serwer, zawierający wiele baz.
- **Sesja:** połączenie klienta z bazą.
- **Gniazdo:** plik uniksowy, przez który klient łączy się z serwerem na tym samym komputerze.
- **Kopia logiczna:** zrzut `pg_dump`, przenośny między wersjami.
- **Kopia fizyczna:** kopia całego klastra przez `pg_basebackup`.

## Pliki paczki

- `references/bezpieczne-usuwanie-bazy.md`: sięgnij po nią przed usunięciem cennej bazy, gdy `dropdb` odmawia
  z powodu sesji, gdy trzeba wybrać alternatywę dla usuwania albo usunąć cały klaster próbny.
- `references/kopia-i-odtworzenie.md`: sięgnij po nią, gdy usuwasz bazę po to, by odtworzyć ją z kopii,
  weryfikujesz kopię albo ćwiczysz operację na klastrze próbnym.
- `scripts/klaster-probny.sh`: uruchom go, żeby założyć klaster próbny (start) i zatrzymać go (stop) na gnieździe
  i losowym porcie.

## Licencja programu

PostgreSQL jest wydawany na licencji PostgreSQL License (permisywnej, podobnej do BSD i MIT). Użycie komercyjne
jest dozwolone bez ograniczeń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropdb` · danaco-id-0128 · plik `SKILL.md`

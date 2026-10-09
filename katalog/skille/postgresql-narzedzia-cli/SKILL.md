---
name: postgresql-narzedzia-cli
description: Dwa uzupełniające się narzędzia wiersza poleceń wokół PostgreSQL — pgcli (interaktywna konsola SQL z podpowiedziami nazw tabel/kolumn i kolorowaniem składni) i pg_prove (uruchamia testy jednostkowe schematu bazy napisane w pgTAP, format TAP, raport zbiorczy). Sięgaj po pg_prove, gdy trzeba sprawdzić, że funkcje/ograniczenia/wyzwalacze bazy danych robią to, co mają robić, przed wdrożeniem migracji. Sięgaj po pgcli do eksploracyjnej pracy z bazą (przegląd schematu, pojedyncze zapytania z wygodnym podglądem) — NIE do zapytań generowanych automatycznie bez nadzoru człowieka, bo zawiera pułapkę bezpieczeństwa opisaną w sekcji 6. Do zapytań ze skryptu/agenta bez nadzoru użyj zwykłego `psql`.
---

# postgresql-narzedzia-cli — pgcli, pg_prove

## 1. Do czego to służy i kiedy sięgać

Dwa narzędzia z zupełnie różnych końców pracy z PostgreSQL, połączone tylko tym, że żadne z nich nie
jest podstawowym `psql`:

- **`pgcli`** — konsola SQL zbudowana na tej samej idei co nowoczesne edytory kodu: podpowiada nazwy
  tabel/kolumn/funkcji w trakcie pisania, koloruje składnię, formatuje wynik w czytelną tabelę ASCII.
  To narzędzie **dla człowieka** eksplorującego bazę — pełnia możliwości ujawnia się w trybie
  interaktywnym (autouzupełnianie po Tab, historia zapytań, wielolinowe edytowanie).
- **`pg_prove`** — uruchamia pliki testów napisanych w **pgTAP** (rozszerzenie PostgreSQL do pisania
  testów jednostkowych **wewnątrz** bazy — asercje jak `is()`, `has_table()`, `throws_ok()`,
  `results_eq()`) i interpretuje ich wyjście w formacie TAP (Test Anything Protocol) — ten sam format
  co narzędzia testowe Perla/Node, z czytelnym podsumowaniem zbiorczym i kodem wyjścia gotowym do CI.
  To narzędzie **dla automatyzacji** — testowanie logiki, która żyje w samej bazie (funkcje SQL/
  PL/pgSQL, ograniczenia CHECK, wyzwalacze, widoki), a nie tylko w kodzie aplikacji.

**Mocne strony grupy**: `pg_prove` daje bazie danych to, co `pytest`/`phpunit` dają kodowi aplikacji —
sprawdzalną, powtarzalną gwarancję, że logika w samej bazie (często pomijana w testach, bo "to tylko
SQL") faktycznie działa. `pgcli` przyspiesza ręczną pracę eksploracyjną na tyle, że warto go
preferować nad gołym `psql` **wszędzie tam, gdzie przy klawiaturze siedzi człowiek**.

## 2. Kiedy NIE używać i czym zastąpić

- **Zapytanie generowane i wysyłane automatycznie przez agenta, bez przeglądu człowieka** → `psql -c`/
  `-f` — `pgcli` w trybie nieinteraktywnym **nie chroni** przed operacjami niszczącymi (sekcja 6,
  pułapka bezpieczeństwa potwierdzona testem) i zaśmieca stdout fragmentami interfejsu, utrudniając
  parsowanie wyniku.
- **Testowanie logiki aplikacji (nie logiki w samej bazie)** → zwykłe testy jednostkowe języka
  aplikacji (`pytest`, `phpunit` przez `infection` w skillu `testy-mutacyjne-i-pokrycie`, itd.) —
  `pg_prove`/pgTAP testują to, co żyje **w** PostgreSQL (funkcje SQL, ograniczenia, wyzwalacze), nie
  logikę Python/PHP/Go łączącą się z bazą.
- **Administracja klastra** (kopie zapasowe, replikacja, upgrade) → dedykowane narzędzia z rodziny
  PostgreSQL (`pg_dump`, `pg_basebackup`, `pg_upgrade` — poza zakresem tej paczki, osobne polecenia w
  rejestrze Nexusa).
- **Baza inna niż PostgreSQL** (MySQL/MariaDB, SQLite) → `pgcli` ma siostrzane projekty (`mycli`) nie
  zainstalowane w tej partii; do SQLite `sqlite3` (już osobne polecenie w rejestrze).

**Zestaw asercji pgTAP wykracza daleko poza to, co pokazują przepisy tego skilla** — oprócz użytych tu
`has_table`/`has_column`/`is`/`throws_ok`/`results_eq` biblioteka ma m.in. `has_index`, `has_fk`,
`col_is_unique`, `col_type_is`, `function_returns`, `is_empty`, `bag_eq` (porównanie zestawu wierszy
bez znaczenia kolejności, w przeciwieństwie do `results_eq`), `lives_ok`/`dies_ok` (odpowiedniki
`throws_ok` dla przypadków "ma się udać"/"ma się nie udać" bez sprawdzania konkretnego kodu błędu).
Pełna lista w komentarzach samego pliku `pgtap.sql` (sekcja 3) — każda funkcja ma nagłówek
dokumentujący sygnaturę i przeznaczenie, czytelny bez dodatkowej dokumentacji online.

## 3. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `pgcli` | `/danaco-nexus/danaco-programs/bin/pgcli` | 4.4.0 |
| `pg_prove` | `/usr/bin/pg_prove` | 3.37 |

Oba łączą się do **dowolnego** serwera PostgreSQL osiągalnego z serwera (host/port/gniazdo unix) —
nie są przypisane do jednej konkretnej instalacji. **Instancja produkcyjna Nexusa** nasłuchuje na
porcie **5433** (proces widoczny w `ps aux` jako `postgres -D /danaco/nexus/.../dane/postgres`) —
**nigdy** nie łącz się z nią testowymi zapytaniami/danymi tej partii. Do prób używaj **własnego,
tymczasowego klastra** w katalogu roboczym zadania:

```bash
initdb -D pgdata -U demo --auth=trust
mkdir -p run
pg_ctl -D pgdata -o "-p 5599 -k $(pwd)/run -c listen_addresses=''" -l serwer.log start
# ... praca ...
pg_ctl -D pgdata stop -m fast
```

`listen_addresses=''` + gniazdo Unix we własnym katalogu (`-k`) trzyma cały tymczasowy klaster
całkowicie lokalnie, bez nasłuchiwania na żadnym interfejsie sieciowym — bezpieczne i nie koliduje z
niczym innym na współdzielonym serwerze. Port `5599` w tej partii wybrany dowolnie jako wolny — przed
uruchomieniem warto sprawdzić `pg_isready -p PORT` na wybranym porcie, żeby uniknąć kolizji z innym
autorem robiącym to samo równolegle.

**pgTAP nie jest zainstalowany jako rozszerzenie** (`pg_config --sharedir`/`--pkglibdir` nie zawierają
`pgtap.control`/`pgtap.so`) — `CREATE EXTENSION pgtap;` zawiedzie. Obejście potwierdzone testem:
załaduj surowy plik SQL bezpośrednio do docelowej bazy, **raz**, zaraz po jej utworzeniu:
```bash
psql -h "$SOCK" -p 5599 -U demo -d TWOJA_BAZA -f /danaco-nexus/danaco-programs/kod/pgtap/program/sql/pgtap.sql
```
To definiuje wszystkie funkcje pgTAP (`plan`, `ok`, `is`, `has_table`, `throws_ok`, `results_eq`...)
bezpośrednio w schemacie `public` docelowej bazy — działa identycznie jak prawdziwe rozszerzenie z
punktu widzenia testów, tylko bez mechanizmu `CREATE EXTENSION`/`DROP EXTENSION` (usuwanie oznacza
ręczne `DROP FUNCTION` albo po prostu porzucenie całej testowej bazy).

## 4. Przegląd opcji istotnych w praktyce

### 4.1 pgcli

`-h`/`-p`/`-U`/`-d` (host/port/użytkownik/baza — jak `psql`); `--ping` (sprawdź połączenie i zakończ,
bez otwierania sesji — przepis 5, dobre jako healthcheck w skrypcie); `-l`/`--list` (lista baz i
zakończ); `--less-chatty` (pomiń baner powitalny/pożegnalny — **nadal nie usuwa** elementów
interfejsu interaktywnego między zapytaniami, patrz pułapka w sekcji 6); `--log-file PLIK` (zapisz
**czystą** transkrypcję sesji do pliku — jedyny niezawodny sposób dostania parsowalnego wyniku z
pgcli bez przechodzenia na `psql`, przepis 4); `--warn TEKST` (`always`/`moderate`/`never` — ostrzeże
przed operacją niszczącą **tylko w trybie interaktywnym**, patrz krytyczna pułapka bezpieczeństwa w
sekcji 6); `--auto-vertical-output` (przełącz na format pionowy, gdy wynik szerszy niż terminal —
czytelniejsze dla tabel z wieloma kolumnami niż zawijana tabela ASCII); `--row-limit N` (próg
ostrzeżenia przed wypisaniem bardzo dużego wyniku, `0` wyłącza); `--init-command SQL` (wykonaj
zapytanie zaraz po połączeniu — np. `SET search_path=...`); `-D`/`--dsn`/`--list-dsn` (aliasy połączeń
zapisane w `~/.config/pgcli/config`, wygodne przy wielu środowiskach).

### 4.2 pg_prove

`-h`/`-p`/`-U`/`-d` (parametry połączenia przekazywane do `psql` pod spodem); `-v`/`--verbose`
(pokaż każdą linię TAP, nie tylko podsumowanie — przepis 2); `-f`/`--failures` (pokaż tylko nieudane
testy, nawet bez `-v`); `-Q`/`--QUIET` (tylko końcowe podsumowanie zbiorcze, żadnych linii per-plik —
najlepsze do logów CI, gdzie liczy się tylko werdykt); `-D`/`--dry` (pokaż, co **by** się uruchomiło —
pliki i parametry połączenia — bez faktycznego wykonania, przepis 3, dobre do weryfikacji konfiguracji
przed prawdziwym przebiegiem); `-j`/`--jobs N` (równoległe uruchamianie plików testowych — każdy plik
dostaje **własne** połączenie, więc testy w osobnych plikach nie mogą zakładać współdzielonego stanu
transakcji); `-r`/`--recurse` (szukaj plików testowych rekurencyjnie w podkatalogach); `--ext` (inne
rozszerzenie plików niż domyślne `.pg`); `-s`/`--schema` i `-R`/`--runtests` (alternatywny tryb xUnit —
testy jako funkcje w schemacie bazy uruchamiane przez `runtests()`, zamiast osobnych plików `.pg` —
poza zakresem testowanym w tej partii, ale udokumentowany w `pg_prove --help` jako opcja dla większych
projektów z setkami testów).

## 5. Przepisy krok po kroku (przetestowane 28.09.2026, pgTAP ponownie 02.10.2026)

Własny klaster na porcie 5599, baza `sklep_test`, tabela `produkty` (kolumny `nazwa`, `cena`,
ograniczenie `CHECK (cena >= 0)`) i funkcja `cena_z_rabatem(cena, procent)`. Pliki testowe w `proby/`,
pełny log w `proby/log-przebieg.txt`.

### pg_prove (7 przepisów)

**1. Pojedynczy plik testowy, wszystkie asercje przechodzą**
```bash
pg_prove -h "$SOCK" -p 5599 -U demo -d sklep_test testy/produkty.pg
```
Plik `proby/produkty.pg`: 4 asercje (`has_table`, `has_column`, `is()` na wyniku funkcji,
`throws_ok()` sprawdzające, że naruszenie `CHECK` faktycznie rzuca błąd `23514`). Wynik: `ok`, `All
tests successful`, `Files=1, Tests=4`, **`Result: PASS`**, kod wyjścia `0`.

**2. Wiele plików naraz, jeden celowo błędny**
```bash
pg_prove -h "$SOCK" -p 5599 -U demo -d sklep_test -v testy/celowo-zepsuty.pg testy/produkty.pg
```
Plik `proby/celowo-zepsuty.pg` oczekuje **złej** wartości (`999.00` zamiast prawdziwych `90.00`).
Wynik: `not ok 1`, z czytelnym `# have: 90.00` / `# want: 999.00`, **Test Summary Report** wskazujący
dokładnie który plik i który numer testu padł, kod wyjścia `1`. Diagnostyka `have`/`want` z pgTAP jest
czytelniejsza niż standardowy komunikat błędu asercji wielu innych frameworków — od razu widać
oczekiwaną i rzeczywistą wartość bez dodatkowego `RAISE NOTICE`.

**3. Tryb `--dry` — podgląd bez wykonania**
```bash
pg_prove -h "$SOCK" -p 5599 -U demo -d sklep_test --dry testy/*.pg
```
Wynik: lista plików + sekcja `--pgtap-option` z faktycznymi parametrami połączenia (`dbname`,
`username`, `host`, `port`), które zostałyby użyte — szybki sposób sprawdzenia, że parametry
połączenia i dobór plików są poprawne, zanim uruchomisz coś, co modyfikuje dane (nawet w transakcji z
`ROLLBACK`, jak tutaj, dobra dyscyplina przed nieznanym zestawem testów).

**4. Równoległe wykonanie**
```bash
pg_prove -h "$SOCK" -p 5599 -U demo -d sklep_test -j 2 testy/*.pg
```
Wynik: identyczny werdykt co bez `-j`, ale `1 wallclock secs` zamiast `0` na tak małym zestawie —
narzut nawiązania **dwóch niezależnych połączeń** widoczny nawet przy dwóch trywialnych plikach.
Dla większych zestawów (dziesiątki plików) korzyść z równoległości przewyższa ten narzut; dla
garstki małych testów `-j` może być wolniejsze niż szeregowe wykonanie.

**5. Tylko podsumowanie zbiorcze**
```bash
pg_prove -h "$SOCK" -p 5599 -U demo -d sklep_test -Q testy/*.pg
```
Wynik: sama sekcja `Test Summary Report` + linia `Result: FAIL`/`PASS`, bez pojedynczych linii per
plik — najlepszy format do logów CI, gdzie interesuje tylko końcowy werdykt i lista nieudanych plików.

**6. Tylko nieudane testy**
```bash
pg_prove -h "$SOCK" -p 5599 -U demo -d sklep_test -f testy/*.pg
```
Wynik: pełne detale (`not ok`, `have`/`want`) tylko dla testu, który padł; plik, który przeszedł,
skwitowany samym `ok` bez rozwijania każdej asercji — dobry środek między pełnym `-v` a milczącym
`-Q`.

**7. `results_eq` — porównanie całego wyniku zapytania jedną asercją**
```bash
pg_prove -h "$SOCK" -p 5599 -U demo -d sklep_test -v testy-wyniki.pg
```
Plik `proby/testy-wyniki.pg` porównuje **cały** wynik `SELECT nazwa FROM produkty ORDER BY cena ASC`
z tablicą oczekiwanych wartości jedną funkcją `results_eq()`. Wynik: `ok 1 - produkty posortowane
rosnaco wg ceny`, `All tests successful`. Znacznie wygodniejsze niż pisanie osobnej asercji `is()` na
każdym wierszu przy testowaniu sortowania/filtrowania/agregacji — jedna asercja, czytelny diff przy
niepowodzeniu (pgTAP pokazuje różnicę między oczekiwanym a rzeczywistym zestawem wierszy).

### pgcli (5 przepisów)

**8. Healthcheck połączenia**
```bash
pgcli -h "$SOCK" -p 5599 -U demo -d sklep_test --ping
```
Wynik: `PONG`, kod wyjścia `0` — tani sposób sprawdzenia "czy baza w ogóle odpowiada" bez otwierania
pełnej sesji, dobre jako krok wstępny przed serią właściwych poleceń.

**9. Lista baz danych**
```bash
pgcli -h "$SOCK" -p 5599 -U demo --list
```
Wynik: tabela ASCII z kolumnami `Name`/`Owner`/`Encoding`/`Collate`/`Ctype`/`Access privileges` —
`postgres`, `sklep_test`, `template0`, `template1`; kodowanie/lokalizacja (`pl_PL.UTF-8`) dziedziczona
z ustawień `initdb` środowiska serwera bez jawnego `--locale`.

**10. Pojedyncze zapytanie przez stdin**
```bash
echo "SELECT nazwa, cena, cena_z_rabatem(cena,15) AS z_rabatem FROM produkty;" | \
  pgcli -h "$SOCK" -p 5599 -U demo -d sklep_test --less-chatty
```
Wynik: poprawna tabela wyniku (3 produkty z przeliczonym rabatem) — **ale** zaraz po niej pgcli
rysuje pusty prompt `sklep_test>` i pasek statusu interfejsu interaktywnego (`[F2] Smart Completion:
ON...`) mimo `--less-chatty`. Proces kończy się sam po `EOF` na stdin (nie zawiesza się), ale wyjście
zawiera "śmieci" utrudniające automatyczne parsowanie — do zapytań, których wynik agent ma dalej
przetwarzać programowo, użyj `psql -c`/`-t`/`-A` zamiast `pgcli`.

**11. Czysty log sesji**
```bash
echo "SELECT count(*) FROM produkty;" | \
  pgcli -h "$SOCK" -p 5599 -U demo -d sklep_test --less-chatty --log-file sesja.log
```
Wynik: `stdout` nadal zaśmiecone jak w przepisie 10, ale plik `sesja.log` zawiera **czystą**
transkrypcję (znacznik czasu ISO, treść zapytania, tabela wyniku, podsumowanie `SELECT 1`) bez
żadnych elementów interfejsu. Jeśli koniecznie trzeba użyć `pgcli` (np. do skorzystania z konkretnej
funkcji formatowania) w kontekście, gdzie wynik ma być dalej przetworzony, czytaj `--log-file`, nie
`stdout`.

**12. Krytyczna pułapka bezpieczeństwa — `--warn` nie chroni w potoku**
```bash
echo "DELETE FROM produkty WHERE nazwa='Naklejka Nexus';" | \
  pgcli -h "$SOCK" -p 5599 -U demo -d sklep_test --less-chatty --warn moderate
```
Wynik: `DELETE 1` — operacja **wykonana natychmiast, bez żadnego pytania o potwierdzenie**, mimo
jawnie ustawionego `--warn moderate`. Kontrolne `psql -c "SELECT count(*) FROM produkty"` potwierdza:
liczba wierszy spadła z 3 do 2. **`--warn` działa wyłącznie w sesji interaktywnej** (gdy `pgcli`
wykrywa, że stdin to terminal) — w trybie potokowym/skryptowym mechanizm potwierdzenia jest całkowicie
pomijany, cicho, bez ostrzeżenia o pominięciu.

## 5a. Co i jak testować w bazie (sprawdzone 02.10.2026)

pgTAP 1.3 (`SELECT pgtap_version()`), klaster próbny na porcie 17062, testy w transakcji
(`BEGIN … ROLLBACK` — baza po teście bez zmian), uruchomienie `pg_prove -d sklep t/*.pg`
→ `Files=2, Tests=11 … Result: PASS`, kod 0 (0,04 s; z `-j 2` też PASS).

**Czego dotyczą testy bazy** (to, czego testy aplikacji nie sprawdzą albo sprawdzą za późno):

| Obszar | Funkcje pgTAP |
|---|---|
| kontrakt schematu po migracji (typy, NOT NULL, domyślne, indeksy, klucze) | `has_table`, `col_type_is`, `col_not_null`, `col_default_is`, `has_index`, `fk_ok`, `has_pk` |
| reguły w bazie (CHECK, UNIQUE, wyzwalacze) | `throws_ok(…, '23514')`, `lives_ok`, `has_trigger` + efekt wyzwalacza |
| bezpieczeństwo: RLS, uprawnienia ról | `SET LOCAL ROLE`, `set_config(…, true)`, `results_eq`, `table_privs_are` |
| logika funkcji SQL/PL/pgSQL | `is`, `results_eq`, `bag_eq` (bez kolejności) |
| wydajność krytycznego zapytania (strażnik) | `performs_ok(sql, ms)` |

**Plik 1 — kontrakt schematu** (`t/01_schemat.pg`, 7 testów):

```sql
BEGIN;
SELECT plan(7);
SELECT has_table('zamowienia');
SELECT col_type_is('zamowienia', 'kwota', 'numeric(12,2)');
SELECT col_not_null('zamowienia', 'klient');
SELECT col_default_is('zamowienia', 'status', 'nowe');
SELECT has_index('zamowienia', 'zamowienia_klient_idx', 'indeks pod filtr po kliencie');
SELECT has_trigger('zamowienia', 'zam_zmiana');
SELECT throws_ok($$INSERT INTO zamowienia (klient, kwota) VALUES ('x', -1)$$, '23514', NULL, 'ujemna kwota odrzucona');
SELECT * FROM finish();
ROLLBACK;
```

**Plik 2 — izolacja klientów przez RLS i wyzwalacz** (`t/02_rls.pg`; polityka
`USING (klient = current_setting('app.klient', true))`, rola `aplikacja` z SELECT/INSERT/UPDATE):

```sql
BEGIN;
SELECT plan(4);
SET LOCAL ROLE aplikacja;                               -- testuj jako rola aplikacji, nie właściciel!
SELECT set_config('app.klient', 'acme', true);
SELECT results_eq($$SELECT kwota FROM zamowienia ORDER BY kwota$$,
                  $$VALUES (50.00::numeric(12,2)), (100.00)$$, 'acme widzi tylko swoje 2 zamówienia');
SELECT is((SELECT count(*) FROM zamowienia WHERE klient = 'beta'), 0::bigint, 'acme nie widzi zamówień beta');
SELECT lives_ok($$UPDATE zamowienia SET status = 'oplacone' WHERE kwota = 100$$, 'aktualizacja własnego');
SELECT isnt((SELECT zmieniono FROM zamowienia WHERE kwota = 100), NULL, 'wyzwalacz ustawił znacznik czasu');
SELECT * FROM finish();
ROLLBACK;
```

Pułapki sprawdzone:
- **Bez `SET LOCAL ROLE` test RLS kłamie**: właściciel tabeli omija polityki (bez `FORCE ROW LEVEL
  SECURITY`; tu `relforcerowsecurity = f`) — ten sam plik bez zmiany roli: `not ok 1 … have: (70.00)
  want: (100.00)` i `not ok 2 … have: 1`. Testuj zawsze rolą, której używa aplikacja; dla
  pewności także `ALTER TABLE … FORCE ROW LEVEL SECURITY`.
- **Zły `plan()`**: `plan(5)` przy 4 testach → `Looks like you planned 5 tests but ran 4`,
  `Parse errors: Bad plan`, `Result: FAIL` — plan pilnuje, że żaden test nie zniknął po cichu
  (np. przez błąd w środku pliku). Gdy liczba testów jest zmienna: `SELECT * FROM no_plan();`.
- `results_eq` porównuje kolejno wiersze — zawsze `ORDER BY` w zapytaniu; zestaw bez kolejności:
  `bag_eq`/`set_eq`.
- Testy RLS i uprawnień uzupełnij przypadkiem negatywnym (zapis cudzego wiersza:
  sprawdzone: jako `aplikacja` z `app.klient = acme` polecenie `UPDATE zamowienia SET kwota = 0
  WHERE klient = 'beta'` daje `UPDATE 0` — w pgTAP np. `is((WITH u AS (UPDATE … RETURNING 1)
  SELECT count(*) FROM u), 0::bigint, …)`).

## 6. Jakość, wydajność, limity, typowe pułapki

- **Wydajność potwierdzona**: `pg_prove` na garstce trywialnych testów — poniżej 0,02 s CPU; `pgcli`
  na pojedynczym zapytaniu — czas zdominowany przez narzut startu interpretera Pythona (ułamki
  sekundy), nie przez samo zapytanie. Dla dużych zestawów testów pgTAP (setki plików) `-j` z liczbą
  workerów zbliżoną do liczby rdzeni realnie skraca czas — testuj na reprezentatywnej próbce przed
  ustaleniem wartości w CI.
- **KRYTYCZNA PUŁAPKA BEZPIECZEŃSTWA (przepis 12)**: **nigdy nie zakładaj**, że `pgcli --warn` ochroni
  przed przypadkowym/błędnym `DELETE`/`DROP`/`TRUNCATE` wysłanym programowo (przez potok, ze skryptu,
  przez agenta) — to zabezpieczenie działa tylko dla człowieka przy interaktywnym terminalu. Do
  zapytań generowanych automatycznie zawsze `psql` z jawną transakcją (`BEGIN`, sprawdzenie, dopiero
  potem `COMMIT`) albo wcześniejsza walidacja zapytania przed wysłaniem, nigdy poleganie na fladze
  narzędzia klienckiego.
- **Pułapka zaśmieconego stdout `pgcli`** (przepisy 10–11): nawet z `--less-chatty`, wynik zawiera
  fragmenty interfejsu interaktywnego (pusty prompt, pasek klawiszy) — do przetwarzania programowego
  zawsze `--log-file` (czysty plik) albo, lepiej, `psql -t -A -c` (format bez nagłówków/obramowania,
  od razu gotowy do parsowania).
- **Pułapka `-j` na małym zestawie** (przepis 4): równoległość dodaje narzut nawiązania wielu połączeń
  — na garstce testów może być **wolniejsza** niż wykonanie szeregowe. Mierz na reprezentatywnym
  zestawie, nie zakładaj z góry.
- **Pułapka braku pgTAP jako rozszerzenia** (sekcja 3): próba `CREATE EXTENSION pgtap` na tym
  serwerze zawiedzie — zawsze ładuj surowy `pgtap.sql` bezpośrednio po utworzeniu bazy testowej,
  **raz na bazę** (powtórne załadowanie na tej samej bazie zwróci błędy "already exists" dla
  wcześniej zdefiniowanych funkcji — nieszkodliwe, ale niepotrzebnie hałaśliwe w logu).
- **Jakość na poziomie studia/produkcji**: testy pgTAP dla migracji trafiającej do bazy klienta
  powinny zawsze zawierać **przynajmniej** jeden `throws_ok()` na każde nowe ograniczenie `CHECK`/
  `UNIQUE`/klucz obcy (dowód, że ograniczenie faktycznie blokuje złe dane, nie tylko że istnieje) —
  sam `has_table`/`has_column` potwierdza strukturę, nie zachowanie.
- **Limit `pg_prove`**: testuje przez **realne** połączenie do **realnej** bazy — nie ma trybu
  "in-memory"/mockowania jak niektóre frameworki testowe aplikacji; każdy przebieg testów potrzebuje
  żyjącego serwera PostgreSQL (tu: tymczasowego, sekcja 3).
- **Limit `pgcli`**: brak trybu w pełni "cichego" wykonania pojedynczego zapytania z czystym wyjściem
  bez `--log-file` — jeśli cel to wyłącznie zapytanie ad hoc do przetworzenia wyniku, `psql` jest
  prostszym i bezpieczniejszym wyborem; `pgcli` wygrywa tylko tam, gdzie faktycznie korzysta się z
  jego interaktywnych funkcji (podpowiedzi, kolorowanie) przy pracy człowieka.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`pg_prove` → CI/`lefthook`**: kod wyjścia `0`/`1` jako gotowa bramka `pre-push`/pipeline przed
  wdrożeniem migracji schematu — analogicznie do `reuse lint`/`taplo lint` w innych skillach tej
  partii (`zgodnosc-licencyjna-kodu`, `struktura-rust-i-toml`).
  Format TAP na wyjściu `pg_prove` jest tym samym standardem co niejeden inny test runner — jeśli
  agregujesz wyniki testów wielu języków w jednym raporcie, TAP bywa wspólnym mianownikiem (obok
  JUnit XML używanego przez `backstop`/`reg-cli`/`pitest`/`infection` w innych skillach tej partii).
- **Migracje schematu → `pg_prove`**: naturalny łańcuch to najpierw zastosowanie migracji (własne
  narzędzie migracji projektu albo ręczny `psql -f migracja.sql`) na tymczasowej kopii bazy, **potem**
  `pg_prove` na zestawie testów pgTAP dla tego schematu — złap regresję **przed** wdrożeniem na
  danych produkcyjnych, nigdy po.
- **`pgcli` → dokumentacja eksploracji**: `--log-file` (przepis 11) jako sposób udokumentowania
  sesji eksploracyjnej bazy klienta (np. audyt przed przejęciem utrzymania) w czytelnym, tekstowym
  formacie do dołączenia w notatce/raporcie.
- **Weryfikacja wyniku dla agenta**: `pg_prove` — kod wyjścia procesu plus parsowanie `Test Summary
  Report`/linii `not ok N - OPIS` dla listy konkretnych niepowodzeń; `pgcli` — **nie** polegaj na
  kodzie wyjścia dla pojedynczych zapytań przetwarzanych programowo, czytaj `--log-file` albo
  przełącz się na `psql`.

- **Sprzątanie po testach**: własny tymczasowy klaster (sekcja 3) zostawia katalog `pgdata` rzędu
  kilkudziesięciu MB nawet dla pustej bazy (metadane systemowe PostgreSQL, WAL, bazy `template0`/
  `template1`) — po zakończeniu zadania zawsze `pg_ctl -D pgdata stop -m fast` (zamknięcie czyste,
  szybsze niż `-m smart` przy braku aktywnych połączeń) i `rm -rf pgdata` po zakończeniu pracy —
  w testach do tego skilla pełny katalog projektu po
  sprzątnięciu `pgdata` skurczył się z 48 MB do 56 KB.

## 8. Licencja

Brak modeli AI, brak zależności od sieci poza samym połączeniem do bazy danych.

`pgcli` — BSD-3-Clause — bez ograniczeń użycia komercyjnego. `pg_prove` (część dystrybucji `pgTAP`/
`TAP::Parser::SourceHandler::pgTAP`) — PostgreSQL License (permisywna, zbliżona do MIT/BSD) — bez
ograniczeń. Sam plik `pgtap.sql` załadowany ręcznie (sekcja 3) — ta sama licencja PostgreSQL co
`pg_prove`, mimo że w tej instalacji nie jest opakowany jako formalne rozszerzenie.

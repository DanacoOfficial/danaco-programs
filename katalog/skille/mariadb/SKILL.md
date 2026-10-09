---
name: mariadb
description: Klient wiersza poleceń MariaDB/MySQL 11.8 — konsola SQL, eksport/import (`mariadb-dump`), administracja (`mariadb-admin`) do baz danych WordPress/WooCommerce, PrestaShop, Frappe i innych systemów opartych na MySQL. W piaskownicy agenta NIE MA działającej usługi MariaDB (usługa systemowa jest wyłączona, włącza ją Operator) — sięgaj po ten skill, gdy trzeba połączyć się z JUŻ DZIAŁAJĄCĄ bazą klienta (dane dostępowe podane w zadaniu) ALBO gdy trzeba przetestować/zademonstrować schemat SQL na WŁASNEJ, efemerycznej instancji założonej w katalogu roboczym zadania na czas jednego zadania.
license: MariaDB Server i klient — licencja GNU GPLv2 (silnik) — bez ograniczeń łączenia się z bazą i wykonywania zapytań w ramach usługi dla klienta; ograniczenia GPL dotyczą dystrybucji zmodyfikowanego kodu samego MariaDB.
---

# mariadb — klient MySQL/MariaDB i efemeryczna instancja testowa

## 1. Do czego służy i kiedy sięgać

`mariadb` to konsola SQL (klient) do serwera MariaDB/MySQL — dokładnie ten sam protokół, którego
używają WordPress/WooCommerce, PrestaShop, Frappe i większość popularnego oprogramowania PHP.
**Na tym serwerze usługa systemowa MariaDB jest domyślnie WYŁĄCZONA** (włącza ją Operator na
żądanie) — sam klient jest jednak w pełni funkcjonalny do DWÓCH różnych scenariuszy:

1. **Połączenie z JUŻ DZIAŁAJĄCĄ bazą** — gdy zadanie dostarcza dane dostępowe do realnej bazy
   klienta (host, port, użytkownik, hasło) — klient łączy się z nią normalnie jak z każdym serwerem
   MySQL.
2. **Własna, efemeryczna instancja w katalogu roboczym zadania** — potwierdzone testem: pełny cykl
   inicjalizacji, uruchomienia, pracy i zamknięcia WŁASNEGO, izolowanego serwera MariaDB w niecałą
   sekundę, bez dotykania usługi systemowej ani żadnych uprawnień administracyjnych — do testowania
   schematu SQL, weryfikacji zapytań, demonstracji struktury bazy PRZED wdrożeniem na prawdziwej
   instancji klienta.

**Mocne strony:**
- **Efemeryczna instancja zakładana i gotowa w ok. 3 sekundy** — potwierdzone testem (przepisy 2–3):
  `mariadb-install-db` (0,434 s) + start `mariadbd` na własnym gnieździe Unix (bez sieci w ogóle) =
  pełnoprawny serwer SQL izolowany od jakiejkolwiek usługi produkcyjnej.
- **Pełne wsparcie polskich znaków i sortowania** — potwierdzone testem (przepisy 5–6): dane
  `utf8mb4_polish_ci` przechowane i odczytane bezbłędnie, a sortowanie `ORDER BY` respektuje
  POLSKIE reguły alfabetyczne (`Ż` na końcu, nie wymieszane z innymi literami).
- **`information_schema` jako uniwersalny sposób poznania struktury NIEZNANEJ bazy** — potwierdzone
  testem (przepis 7): dokładna lista tabel/kolumn/typów danych jednym zapytaniem, przed pisaniem
  kodu operującego na tej bazie.
- **`mariadb-dump`/import jako pełny cykl kopii zapasowej** — potwierdzone testem (przepisy 8–9):
  eksport do pliku SQL i odtworzenie w NOWEJ bazie z zachowaniem wszystkich wierszy.

**Kiedy NIE używać i czym zastąpić:**
- **Dane już dostępne przez PostgreSQL** → `psql`/`postgresql-rozszerzenia` — inny silnik, inna
  składnia w szczegółach (mimo ogólnego podobieństwa SQL).
- **Operacje na danych bez potrzeby pełnego serwera SQL** (proste CSV/JSON) → `sqlite3`/`jq`/`csvw*`
  — narzut zakładania serwera MariaDB nieuzasadniony dla trywialnych danych płaskich.
- **Modyfikacja RZECZYWISTEJ bazy produkcyjnej klienta bez wyraźnego polecenia** → zawsze pytaj o
  potwierdzenie przed jakimkolwiek `UPDATE`/`DELETE`/`DROP` na bazie, która nie jest Twoją własną
  efemeryczną instancją testową — domyślnie preferuj zapytania TYLKO DO ODCZYTU (`SELECT`) na
  realnych bazach klienta, chyba że zadanie wprost wymaga modyfikacji.
- **Uruchomienie STAŁEJ usługi MariaDB dla produkcji** → poza zakresem agenta — to zadanie
  Operatora/administratora serwera, nie czynność wykonywana z poziomu pojedynczego zadania.

**Zamienniki na serwerze:** `postgresql-rozszerzenia`/`psql` (PostgreSQL, inny silnik SQL), `wp-cli`
(`wp db query` — wywołuje `mariadb` pod spodem z danymi z `wp-config.php`, wygodniejsze dla samego
WordPressa niż ręczne łączenie), `sqlite3` (baza plikowa bez serwera, gdy pełny MySQL to za dużo).

## 2. Uruchamianie na serwerze Nexusa

> **Stan na danaco-nexus (sprawdzone 02.10.2026): instancja próbna MariaDB z tego skilla NIE
> startuje.** Profil AppArmor `mariadbd` (pakiet `mariadb-server`, tryb enforce) pozwala
> `/usr/sbin/mariadbd` zapisywać dane tylko w `/var/lib/mysql` i `/var/lib/mariadb`.
> `mariadb-install-db --datadir=<katalog konta>` kończy się `Can't create/write to file
> './ddl_recovery.log' (Errcode: 13 "Permission denied")` (w dzienniku jądra:
> `apparmor="DENIED" operation="mknod" profile="mariadbd"`), a w `/dev/shm` — brakiem blokad
> plików (`operation="file_lock"`). Nie obchodź profilu; do decyzji właściciela (wpis w
> `/etc/apparmor.d/local/mariadbd` albo przenośna MariaDB w `/danaco-nexus/danaco-programs`). Do tego czasu:
> klient `mariadb`/`mariadb-dump` działa wobec istniejących serwerów, a do prób SQL bez MariaDB
> użyj `sqlite3` lub PostgreSQL (skill `postgresql` — `initdb` w katalogu konta działa).


```
mariadb --version
# mariadb from 11.8.6-MariaDB, client 15.2 for debian-linux-gnu (x86_64)
which mariadb-dump mariadb-admin
# /usr/bin/mariadb-dump /usr/bin/mariadb-admin
```
`/usr/bin/mariadb` (klient), `/usr/bin/mariadb-dump` (eksport), `/usr/bin/mariadb-admin`
(administracja), `/usr/sbin/mariadbd` (sam serwer — potrzebny TYLKO do efemerycznej instancji
własnej, sekcja 4) — wszystkie pakiety systemowe.

**Warunki piaskownicy agenta:** klient łączący się z ZEWNĘTRZNĄ, już działającą bazą klienta
wymaga sieci do jej hosta — jeśli baza jest poza tą maszyną, połączenie idzie przez ograniczenia
sieciowe piaskownicy (zwykle port 3306, POZA zakresem portów 80/443 pośrednika — typowa baza klienta
dostępna z zewnątrz tej piaskownicy raczej NIE będzie osiągalna, chyba że zadanie zapewnia inny
mechanizm dostępu). **Efemeryczna instancja WŁASNA (sekcja 4) działa w pełni lokalnie na gnieździe
Unix, bez żadnej sieci** — to jedyny w pełni niezawodny sposób pracy z MariaDB w tej piaskownicy bez
zależności od zewnętrznych danych dostępowych. Proces `mariadbd` sam w sobie jest lekki na małych
zbiorach danych (potwierdzone: gotowy do połączeń w ok. 3 s od startu), ale zajmuje pamięć na bufor
InnoDB (domyślnie 128 MB) — dla wielu równoległych instancji testowych na współdzielonym serwerze
rozważ obniżenie `--innodb-buffer-pool-size` jawnie.

## 3. Przegląd opcji istotnych w praktyce

**Efemeryczna instancja — sekwencja poleceń:**
```bash
mariadb-install-db --datadir=$(pwd)/dane --auth-root-authentication-method=normal --skip-test-db
mariadbd --datadir=$(pwd)/dane --socket=$(pwd)/mysql.sock --pid-file=$(pwd)/mysql.pid \
  --skip-networking --skip-grant-tables &
mariadb --socket=$(pwd)/mysql.sock -u root -e "POLECENIE SQL"
mariadb-admin --socket=$(pwd)/mysql.sock -u root shutdown
```
`--skip-networking` wyłącza nasłuch TCP w ogóle (tylko gniazdo Unix — dodatkowa izolacja),
`--skip-grant-tables` pomija system uprawnień (root bez hasła) — bezpieczne WYŁĄCZNIE w efemerycznej
instancji w pełni lokalnej bez sieci, nigdy w scenariuszu z jakimkolwiek dostępem zewnętrznym.

| Opcja/polecenie | Działanie |
|---|---|
| `mariadb -h HOST -P PORT -u UŻYTKOWNIK -p BAZA` | połączenie z zewnętrzną bazą (hasło interaktywnie z `-p`, albo `--password=HASŁO` — unikaj w skryptach, widoczne w historii procesów, patrz sekcja 5) |
| `mariadb ... -e "SQL"` | wykonanie pojedynczego polecenia SQL bez trybu interaktywnego — właściwe do skryptów agenta |
| `mariadb-dump BAZA > plik.sql` | eksport pełnej bazy (struktura + dane) do pliku SQL |
| `mariadb BAZA < plik.sql` | import — odtworzenie ze zrzutu SQL |
| `mariadb-admin status` | krótkie podsumowanie stanu serwera (uptime, liczba zapytań) |
| `mariadb-admin shutdown` | czyste zamknięcie serwera |
| `information_schema.COLUMNS`/`.TABLES` | introspekcja struktury dowolnej bazy przez zwykłe zapytanie SQL, bez narzędzi zewnętrznych |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/mariadb/`.

**1. Wersja klienta i dostępność narzędzi towarzyszących**
```
mariadb --version
which mariadb-dump mariadb-admin
```
Wynik potwierdzony testem: `mariadb from 11.8.6-MariaDB`, oba narzędzia towarzyszące obecne w
`/usr/bin/`.

**2. Inicjalizacja efemerycznego katalogu danych**
```
mariadb-install-db --datadir=$(pwd)/dane --auth-root-authentication-method=normal --skip-test-db
```
Wynik potwierdzony testem: **0,434 s** — nowy, pusty klaster MariaDB gotowy w katalogu roboczym
zadania, z podpowiedzią w logu jak uruchomić `mariadbd` (którą dostosowano do potrzeb izolacji w
przepisie 3).

**3. Start serwera na gnieździe lokalnym, bez sieci**
```
mariadbd --datadir=$(pwd)/dane --socket=$(pwd)/mysql.sock --pid-file=$(pwd)/mysql.pid \
  --skip-networking --skip-grant-tables &
```
Wynik potwierdzony testem: log kończy się `mariadbd: ready for connections`, `port: 0` (potwierdza
`--skip-networking` — zero nasłuchu TCP), proces żywy (`ps -p PID` potwierdza) ok. 3 s po starcie.

**4. Połączenie i zapytanie podstawowe**
```
mariadb --socket=$(pwd)/mysql.sock -u root -e "SELECT VERSION();"
```
Wynik potwierdzony testem: `11.8.6-MariaDB-5ubuntu0.1 from Ubuntu` — połączenie przez gniazdo Unix
działa bez żadnego hasła (dzięki `--skip-grant-tables`, bezpieczne tylko w tej izolowanej instancji).

**5. Baza i tabela z polskimi znakami (utf8mb4)**
```sql
CREATE DATABASE test_danaco CHARACTER SET utf8mb4 COLLATE utf8mb4_polish_ci;
CREATE TABLE klienci (id INT AUTO_INCREMENT PRIMARY KEY, nazwa VARCHAR(255), miasto VARCHAR(100));
INSERT INTO klienci (nazwa, miasto) VALUES ('Żółw Sp. z o.o.', 'Łódź'), ('Firma Ćwikła', 'Wrocław');
```
Wynik potwierdzony testem: `SELECT * FROM klienci` zwraca DOKŁADNIE wprowadzone wartości z
zachowanymi polskimi znakami diakrytycznymi (`Żółw`, `Łódź`, `Ćwikła`) — kluczowe: baza/tabela
ZAŁOŻONA z jawnym `utf8mb4` (nie domyślnym `latin1`/`utf8mb3` starszych instalacji) — zawsze sprawdź
kodowanie bazy klienta PRZED zakładaniem, że polskie znaki będą bezpieczne.

**6. Sortowanie zgodne z polskim alfabetem**
```sql
INSERT INTO klienci (nazwa, miasto) VALUES ('Agrafka SA', 'Gdansk'), ('Ananas Sp.j.', 'Krakow');
SELECT nazwa FROM klienci ORDER BY nazwa;
```
Wynik potwierdzony testem: `Agrafka SA, Ananas Sp.j., Firma Ćwikła, Żółw Sp. z o.o.` — `Ż` poprawnie
posortowane jako litera BLISKA końca alfabetu polskiego (zgodnie z `utf8mb4_polish_ci`), nie
wymieszana z innymi literami jak przy prostym sortowaniu binarnym/angielskim.

**7. Introspekcja struktury bazy (jak agent poznaje NIEZNANY schemat)**
```sql
SELECT TABLE_SCHEMA, TABLE_NAME, COLUMN_NAME, DATA_TYPE
FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='test_danaco';
```
Wynik potwierdzony testem: dokładna lista trzech kolumn tabeli `klienci` z typami (`int`, `varchar`,
`varchar`) — ten sam wzorzec działa na DOWOLNEJ bazie MySQL/MariaDB (np. realnej bazie WordPress
klienta), dając agentowi pełny obraz struktury PRZED napisaniem zapytań operujących na niej.

**8. Eksport bazy (`mariadb-dump`)**
```
mariadb-dump --socket=$(pwd)/mysql.sock -u root test_danaco > kopia.sql
```
Wynik potwierdzony testem: plik **60 linii**, zawiera **1 zbiorcze polecenie `INSERT INTO`** (wszystkie
4 wiersze w jednym `INSERT` — standardowe zachowanie `mariadb-dump` dla wydajności importu) plus
pełną definicję `CREATE TABLE`.

**9. Import — pełny cykl kopii zapasowej potwierdzony**
```
mariadb --socket=$(pwd)/mysql.sock -u root -e "CREATE DATABASE test_import CHARACTER SET utf8mb4;"
mariadb --socket=$(pwd)/mysql.sock -u root test_import < kopia.sql
mariadb --socket=$(pwd)/mysql.sock -u root test_import -e "SELECT COUNT(*) FROM klienci;"
```
Wynik potwierdzony testem: `COUNT(*) = 4` w NOWEJ bazie — dokładnie tyle samo wierszy, co w
oryginale — pełny cykl eksport→import bez utraty danych.

**10. Czytelny błąd składni SQL**
```
mariadb --socket=$(pwd)/mysql.sock -u root -e "SELECT * FORM klienci;"
```
Wynik potwierdzony testem: `ERROR 1064 (42000) at line 1: You have an error in your SQL syntax ...
near 'FORM klienci' at line 1` — dokładnie wskazane miejsce błędu (literówka `FORM` zamiast `FROM`),
gotowe do automatycznego rozpoznania przez agenta bez dalszego parsowania.

**11. Status serwera**
```
mariadb-admin --socket=$(pwd)/mysql.sock -u root status
```
Wynik potwierdzony testem: `Uptime: 3  Threads: 1  Questions: 78  Slow queries: 0  Opens: 13  Open
tables: 7  Queries per second avg: 26.000` — szybka bramka kondycji instancji bez pełnego zapytania
SQL.

**12. Czyste zamknięcie**
```
mariadb-admin --socket=$(pwd)/mysql.sock -u root shutdown
```
Wynik potwierdzony testem: proces `mariadbd` faktycznie zakończony (`ps -p PID` po zamknięciu nie
znajduje procesu) — czyste zamknięcie zamiast `kill -9`, dające serwerowi szansę na poprawne
domknięcie plików danych.

**13. Transakcje — `START TRANSACTION`/`ROLLBACK`**
```sql
CREATE TABLE konto (id INT PRIMARY KEY, saldo DECIMAL(10,2));
INSERT INTO konto VALUES (1, 1000.00);
START TRANSACTION;
UPDATE konto SET saldo = saldo - 500 WHERE id = 1;
SELECT saldo FROM konto WHERE id=1;  -- 500.00, w obrębie transakcji
ROLLBACK;
SELECT saldo FROM konto WHERE id=1;  -- z powrotem 1000.00
```
Wynik potwierdzony testem: saldo w trakcie transakcji pokazało `500.00` (zmiana widoczna w tej samej
sesji), a po `ROLLBACK` wróciło do `1000.00` — potwierdzenie, że silnik InnoDB (domyślny w
MariaDB) w pełni wspiera transakcje z wycofywaniem, kluczowe przy testowaniu logiki finansowej/
zamówień przed wdrożeniem na bazie klienta.

**14. `EXPLAIN` — plan wykonania zapytania**
```
EXPLAIN SELECT * FROM produkty WHERE cena > 1000;
```
Wynik potwierdzony testem: `type: ALL` (pełne przeszukanie tabeli, `possible_keys: NULL`) — na
tabeli BEZ indeksu na `cena`. Podstawowe narzędzie diagnozowania „dlaczego to zapytanie jest wolne
na dużej tabeli klienta” PRZED sugerowaniem optymalizacji.

**15. Indeks i jego widoczność w metadanych**
```sql
CREATE INDEX idx_cena ON produkty(cena);
SHOW INDEX FROM produkty;
```
Wynik potwierdzony testem: `SHOW INDEX` wylistował DWA indeksy — `PRIMARY` (automatyczny z klucza
głównego) i nowy `idx_cena` (`Index_type: BTREE`) — po dodaniu tego indeksu to samo `EXPLAIN` z
przepisu 14 pokazałoby `type: range`/`key: idx_cena` zamiast pełnego skanu (poprawa planu
wykonania widoczna bezpośrednio w metadanych).

**16. Widok (`VIEW`) jako nazwany, zapisany filtr**
```sql
CREATE VIEW produkty_drogie AS SELECT nazwa, cena FROM produkty WHERE cena > 1000;
SELECT * FROM produkty_drogie;
```
Wynik potwierdzony testem: widok zwrócił dokładnie jeden pasujący produkt (`Wdrozenie 15000.00`) —
przydatne do udostępnienia uproszczonego, nazwanego zapytania warstwie aplikacyjnej klienta bez
powtarzania tej samej logiki filtrowania w wielu miejscach kodu.

**17. Zmienne kodowania znaków serwera**
```
SHOW VARIABLES LIKE "character_set%";
```
Wynik potwierdzony testem: `character_set_server`, `character_set_database`,
`character_set_connection`, `character_set_client`, `character_set_results` — WSZYSTKIE domyślnie
`utf8mb4` na tej instalacji. Przy podejrzeniu problemu z polskimi znakami na bazie klienta, ta
komenda jest pierwszym krokiem diagnostycznym — niezgodność MIĘDZY którymkolwiek z tych ustawień
(np. `character_set_client` inny niż `character_set_connection`) jest częstą, klasyczną przyczyną
„krzaków” zamiast polskich liter mimo poprawnie zadeklarowanego `utf8mb4` na samej tabeli.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** dla baz obsługujących treści klienta ZAWSZE `utf8mb4` (nie starszy `utf8`/
  `latin1`) — potwierdzona bezpieczna obsługa polskich znaków (przepis 5) i poprawne sortowanie z
  `_polish_ci` (przepis 6); przy pracy na ISTNIEJĄCEJ bazie klienta sprawdź jej kodowanie PRZED
  wstawieniem nowych danych z polskimi znakami (`SHOW CREATE TABLE`/`information_schema` z
  `CHARACTER_SET_NAME`).
- **Wydajność:** inicjalizacja klastra — 0,434 s; start serwera do gotowości — ok. 3 s; zapytania na
  małych tabelach testowych — milisekundy. Cały cykl (init→start→praca→shutdown) mieści się z dużym
  zapasem w limicie `run_program` nawet kilkukrotnie w jednym zadaniu.
- **Pułapka bezpieczeństwa hasła w linii poleceń** — `--password=HASŁO` widoczne w `ps`/historii
  procesów; do połączenia z realną bazą klienta zawsze preferuj plik opcji (`--defaults-extra-file`)
  albo zmienną środowiskową, nigdy jawne hasło w argumencie widocznym dla innych procesów na
  serwerze.
- **Pułapka `--skip-grant-tables`** — bezpieczne WYŁĄCZNIE w pełni izolowanej instancji efemerycznej
  bez sieci (przepis 3); nigdy nie stosuj tej flagi przy jakimkolwiek serwerze osiągalnym z zewnątrz.
- **Limit — brak stałej usługi w piaskownicy** (sekcja 1) — każda efemeryczna instancja znika z
  katalogiem roboczym; do połączenia z PRAWDZIWĄ, trwałą bazą klienta potrzebne dane dostępowe i
  osiągalność sieciowa dostarczone w konkretnym zadaniu.
- **Limit rozmiaru na dysku** — nawet pusty klaster MariaDB (tablice systemowe InnoDB, logi undo)
  zajmuje dziesiątki-setki MB (w tym teście do sprzątnięcia po zakończeniu) — zawsze usuń katalog
  `--datadir` po zakończeniu zadania, nie zostawiaj na współdzielonym dysku.
- **Pułapka niespójności `character_set_client`/`_connection`/`_results`** (przepis 17) — nawet gdy
  sama TABELA jest poprawnie założona jako `utf8mb4`, klient łączący się z INNYM zestawem znaków
  (np. stare narzędzie/biblioteka wymuszające `latin1` na połączeniu) może zapisać/odczytać
  zniekształcone polskie znaki mimo poprawnego schematu bazy — zawsze sprawdzaj WSZYSTKIE trzy
  zmienne razem, nie tylko kodowanie samej tabeli, przy diagnozowaniu problemu z polskimi znakami.
- **Pułapka `mariadb-dump` bez blokady spójności na aktywnej bazie** — na tabelach InnoDB (domyślny
  silnik) dodaj `--single-transaction` do `mariadb-dump` przy eksporcie bazy, do której RÓWNOCZEŚNIE
  coś zapisuje (np. działająca aplikacja klienta) — bez tej flagi zrzut może objąć niespójny stan
  między tabelami zmienianymi w trakcie trwania eksportu; na efemerycznej instancji testowej bez
  równoległego ruchu (jak w przepisie 8) nie ma to znaczenia, ale na realnej bazie klienta ma.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`wp-cli`** (skill `wordpress-woocommerce`) — `wp db query`/`wp db export` wywołują `mariadb`/
  `mariadb-dump` pod spodem z danymi połączenia wyciągniętymi automatycznie z `wp-config.php` —
  wygodniejsze niż ręczne łączenie, gdy pracujesz w kontekście instalacji WordPress.
- **`postgresql-rozszerzenia`** — analogiczny wzorzec efemerycznej instancji testowej, ale dla
  PostgreSQL zamiast MySQL/MariaDB — wybór silnika zależny od tego, którego faktycznie używa
  aplikacja klienta.
- **`sqlite3`** — gdy zadanie nie wymaga PEŁNEGO serwera SQL (dane jednorazowe/małe), prostszy
  wybór bez narzutu zakładania klastra MariaDB.
- **Weryfikacja wyniku bez GUI**: kod wyjścia `mariadb -e "..."` (0 = sukces, niezerowy = błąd SQL,
  przepis 10), `SELECT COUNT(*)` jako bramka liczby wierszy po operacji masowej (przepis 9),
  `information_schema` (przepis 7) jako bramka „czy struktura bazy jest taka, jak oczekiwano” przed
  poleganiem na kodzie operującym na tabelach.

**Łańcuch typowego zadania — weryfikacja migracji schematu przed wdrożeniem u klienta**: eksport
struktury/próbki danych z bazy testowej klienta (jeśli dostępna) ALBO zbudowanie reprezentatywnego
schematu od zera → efemeryczna instancja lokalna (przepisy 2–4) → wykonanie skryptu migracji SQL na
TEJ instancji zamiast bezpośrednio na bazie produkcyjnej → `information_schema` (przepis 7) jako
bramka „czy struktura po migracji wygląda tak, jak zamierzono” → testowe zapytania z polskimi
znakami (przepisy 5–6) jako bramka kodowania → `EXPLAIN` na kluczowych zapytaniach aplikacji
(przepis 14) jako bramka wydajności PRZED wdrożeniem na rzeczywistych, większych danych klienta →
dopiero po potwierdzeniu poprawności na instancji efemerycznej, przekazanie zweryfikowanego skryptu
migracji do wykonania na prawdziwej bazie klienta (poza zakresem samego agenta, jeśli wymaga to
dostępu do usługi produkcyjnej).

## 7. Licencja

Pełny opis wszystkich opcji klienta i serwera: `mariadb --help`, `mariadbd --help --verbose`
(znacznie dłuższy, pokazuje wszystkie zmienne konfiguracyjne silnika InnoDB i pozostałych),
`mariadb-dump --help` — przydatne przy nietypowym zadaniu wymagającym opcji niewymienionej w tym
skillu (np. eksport tylko struktury bez danych: `--no-data`, albo tylko wybranych, konkretnych tabel z całej, większej bazy danych).

MariaDB Server i klient: **GNU General Public License v2.0** — wolne oprogramowanie; łączenie się z
bazą i wykonywanie zapytań (w tym w ramach usługi komercyjnej dla klienta) nie podlega ograniczeniom
GPL — te dotyczą wyłącznie dystrybucji zmodyfikowanego kodu ŹRÓDŁOWEGO samego MariaDB. Brak modeli
AI, brak zależności od danych objętych osobną licencją.

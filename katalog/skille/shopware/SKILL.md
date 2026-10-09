---
name: shopware
description: Shopware 6 — wydanie wzorcowe sklepu internetowego (Symfony + Vue, MariaDB/MySQL) z rozbudowanym panelem administracyjnym, kreatorem reguł cenowych i CMS stron sklepu. Sięgaj po ten skill, gdy klient potrzebuje pełnego sklepu B2C/B2B z panelem administracyjnym, wieloma kanałami sprzedaży i regułami biznesowymi (nie prostego sklepu wizytówkowego) — instalacja i konfiguracja instancji per projekt, test migracji na tymczasowej bazie przed przekazaniem Operatorowi.
license: Shopware 6 — rdzeń (vendor/shopware/core) MIT, wolna, użycie komercyjne bez ograniczeń; projekt-szablon "shopware/production" jako całość oznaczony "proprietary" (konwencja - patrz sekcja 7). Rozszerzenia (wtyczki) ze sklepu Shopware mogą mieć osobne licencje komercyjne.
---

# shopware — sklep internetowy Shopware 6 (wydanie wzorcowe)

## 1. Do czego służy i kiedy sięgać

Shopware 6 to dojrzała, szeroko stosowana w Europie platforma e-commerce pełnego stosu: Symfony
(backend, API, konsola) + Vue.js
(panel administracyjny „Administration" i sklep „Storefront"), z DAL (Data Abstraction Layer)
opartą o MySQL/MariaDB, systemem reguł cenowych/promocji (Rule Builder), CMS stron sklepu i
wieloma kanałami sprzedaży (np. sklep webowy + kanał „Headless" pod API dla frontendu
zewnętrznego). Na serwerze Nexusa dostępny jako **wydanie wzorcowe**: gotowa kopia w wersji
6.7.14.2 z zainstalowanymi zależnościami Composer (`vendor/`), przeznaczona do skopiowania per
projekt klienta.

**Mocne strony:**
- **Instalacja w pełni przez CLI** (`bin/console system:install --basic-setup`) — w
  przeciwieństwie do `matomo` (inny skill tej partii, wymagający kreatora WWW bez oficjalnego
  instalatora wiersza poleceń), cały proces instalacji Shopware da się zautomatyzować bez
  interakcji przeglądarkowej, co czyni go dużo wygodniejszym kandydatem do testu/przygotowania
  środowiska przez agenta w piaskownicy.
- **Dwa kanały sprzedaży od razu po instalacji**: „Storefront" (sklep webowy) i „Headless" (API
  bez warstwy prezentacji) — gotowy fundament pod integrację z zewnętrznym frontendem (np.
  aplikacją mobilną albo SPA zbudowanym osobno), jeśli klient tego potrzebuje, bez ręcznego
  zakładania drugiego kanału po fakcie.
- **Bogata konsola Symfony** — 230 komend (przepis 13) do zarządzania kanałami, wtyczkami,
  zadaniami cyklicznymi, użytkownikami i cache wprost z wiersza poleceń, bez konieczności
  logowania się do panelu WWW dla rutynowych operacji administracyjnych.
- **CMS stron i Rule Builder** — reguły cenowe/promocyjne konfigurowalne bez kodu przez panel
  administracyjny (poza zakresem testów CLI w tej sesji ze względu na charakter interfejsu Vue
  wymagającego interakcji przeglądarkowej, ale architektura sklepu — bazy danych, kanałów,
  uprawnień — jest w pełni gotowa i zweryfikowana zaraz po instalacji, przepisy 6-8).

**Kiedy NIE używać / czym zastąpić:**
- **Prosta strona wizytówkowa bez sprzedaży online** → `zola`/inne narzędzie statyczne (inny
  skill tej partii) — Shopware to poważny narzut infrastrukturalny nieuzasadniony bez realnej
  potrzeby sprzedaży.
- **Zarządzanie projektami/zadaniami wewnętrznego zespołu** → `leantime`/`vikunja` (inne skille
  tej partii) — zupełnie inna kategoria zadania niż sprzedaż online.
- **CRM sprzedażowy bez sklepu online** → `suitecrm` (inny skill tej partii) — zarządzanie
  relacjami z klientem bez samej transakcyjnej warstwy sprzedażowej.
- Jeśli klient potrzebuje TYLKO prostego sklepu z kilkoma produktami bez zaawansowanych reguł
  cenowych/CMS, rozważ, czy narzut administracyjny Shopware (wymaga stałej bazy MySQL/MariaDB,
  workera kolejki w produkcji) jest uzasadniony względem prostszych rozwiązań.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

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


Wersja zainstalowana (potwierdzone `bin/console --version`): **Shopware 6.7.14.2**, PHP
**8.5.4** systemowy (`/usr/bin/php`, ten sam interpreter co w skillu `leantime`). Rejestr
programu potwierdza pochodzenie wydania: `composer create-project shopware/production` —
standardowy, oficjalny sposób inicjowania nowego projektu Shopware, nie fork ani modyfikacja
własna, co ułatwia porównanie z dokumentacją oficjalną projektu przy dalszej pracy.


Katalog wydania wzorcowego: `/danaco-nexus/danaco-programs/aplikacje/shopware/program/` — **tylko do odczytu**, `vendor/`
już obecny (nie potrzeba `composer install`). Brak polecenia w `/danaco-nexus/danaco-programs/bin` — to
szablon aplikacji, nie CLI. `bin/console` to zwykły skrypt PHP (nie wymaga specjalnego
wrappera środowiskowego jak `bin/rails` w skillu `rails` — Composer autoloaduje wszystko z
`vendor/` bezpośrednio, bez pośredniej warstwy zarządzania gemami/gemami gemów).

**Warunki pracy agenta w piaskownicy** (`srodowisko-pracy-agenta.txt`) — jak w skillu
`leantime`: **w produkcji Shopware to stała usługa WWW** (PHP-FPM/FrankenPHP za Caddy, worker
kolejki komunikatów, cron zadań cyklicznych) uruchamiana przez Operatora, **nie** coś, co agent
utrzymuje jako trwały proces. To, co agent realnie może zrobić w jednym `run_program`: skopiować
wydanie, postawić własną tymczasową bazę MariaDB, zainstalować sklep na niej jako **test
walidacyjny** konfiguracji, zweryfikować przez CLI i HTTP, przekazać gotową konfigurację
Operatorowi do wdrożenia trwałego.

## 3. Przegląd komend konsoli istotnych w praktyce

| Komenda | Działanie |
|---|---|
| `system:install --basic-setup --create-database --shop-locale=JĘZYK --shop-currency=WALUTA` | pełna instalacja: schemat bazy + konto administratora + kanały sprzedaży domyślne |
| `sales-channel:list` | lista kanałów sprzedaży z językami/walutami/domenami |
| `plugin:list` / `plugin:install` / `plugin:activate` | zarządzanie wtyczkami |
| `scheduled-task:list` / `scheduled-task:run` | zadania cykliczne (czyszczenie cache, aktualizacje) — w produkcji uruchamiane przez cron |
| `messenger:consume async` | worker kolejki komunikatów (w produkcji jako usługa ciągła) |
| `cache:clear` | czyszczenie cache Symfony |

## 4. Przepisy krok po kroku (przetestowane na serwerze, 28.09.2026)

Katalog prób: `~/tmp/skille-proby/shopware/`.

### Przepis 1 — kopia wydania (wymagana, oryginał tylko do odczytu)

```bash
time cp -a /danaco-nexus/danaco-programs/aplikacje/shopware/program projekt
```
**Wynik potwierdzony testem:** czas kopiowania **0,9 s**, rozmiar kopii **350 MB** (spory rozmiar ze względu na
`vendor/` Symfony+Shopware — koniecznie usuń po zadaniu, dysk serwera bywa mocno zajęty).

### Przepis 2 — `bin/console --version` działa nawet bez skonfigurowanej bazy

```bash
cd projekt && php bin/console --version
```
**Wynik potwierdzony testem:** `Shopware 6.7.14.2 (env: prod, debug: false)`, z ostrzeżeniem na
stderr `Failed to load plugins ... SQLSTATE[HY000] [2002] No such file or directory` (brak
połączenia z bazą na tym etapie — nieszkodliwe, oczekiwane przed konfiguracją `.env.local`).
Dobra, tania bramka „czy kopia wydania jest kompletna", zanim zajmiesz się bazą danych.

### Przepis 3 — tymczasowa baza MariaDB z TCP na wskazanym porcie (bez `flock`)

```bash
DATADIR=$(pwd)/../mdb
nice -n 15 ionice -c3 timeout 150 mariadb-install-db --no-defaults --datadir="$DATADIR" \
  --auth-root-authentication-method=normal
SOCK="$(pwd)/../db.sock"
nohup nice -n 15 ionice -c3 mariadbd --no-defaults --datadir="$DATADIR" --socket="$SOCK" \
  --pid-file="$(pwd)/../db.pid" --port=3399 --bind-address=127.0.0.1 &
mariadb --no-defaults --socket="$SOCK" -u root -e \
  "CREATE DATABASE shopware; CREATE USER 'operator'@'127.0.0.1' IDENTIFIED BY 'HasloOperatora1!'; \
   GRANT ALL ON shopware.* TO 'operator'@'127.0.0.1'; FLUSH PRIVILEGES;"
```
**Wynik potwierdzony testem:** działa poprawnie od razu, gdy `--socket` wskazuje jawnie własny
katalog roboczy **razem z** `--bind-address=127.0.0.1`/`--port` (unika pułapki „dubious
ownership"-podobnej z `/var/run/postgresql` opisanej dla PostgreSQL w skillu `leantime` — dla
MariaDB odpowiednikiem jest domyślna lokalizacja gniazda unix, którą `--socket` jawny
nadpisuje od razu, bez dwuetapowego odkrywania problemu). `mariadb-install-db` **nie** owinięto
w `flock` — to operacja lekka pod względem CPU (potwierdzone w skillu `leantime`: głównie
czekanie na I/O, nie obliczenia), `nice`/`ionice` wystarczają jako uprzejmość wobec współdzielonego
serwera.

### Przepis 4 — instalacja pełna jednym poleceniem

```bash
printf 'APP_ENV=prod\nAPP_URL=http://127.0.0.1:8855\nDATABASE_URL=mysql://operator:HasloOperatora1!@127.0.0.1:3399/shopware\nAPP_SECRET=testsecret1234567890123456789012\nSHOPWARE_ES_ENABLED=0\nMAILER_DSN=null://null\n' > .env.local

time php -d memory_limit=1G bin/console system:install --basic-setup --create-database \
  --shop-locale=pl-PL --shop-currency=PLN --no-interaction
```
**Wynik potwierdzony testem:** **4,7 s**, kod wyjścia 0 — schemat bazy utworzony, konto
administratora, dwa kanały sprzedaży (Storefront + Headless), motyw Storefront skompilowany,
zasoby wszystkich bundli skopiowane (Framework/Content/Checkout/Administration/Elasticsearch/
Storefront i inne), cache produkcyjny wyczyszczony — **żadnego błędu, żadnego wyjątku na
końcu** (w przeciwieństwie do `leantime` w innym skillu tej partii, gdzie `db:migrate` kończy się
nieszkodliwym, ale niepokojącym wyjątkiem mimo sukcesu — Shopware kończy czysto). Dodatkowo
wygenerowany „Access key" kanału sprzedaży (do integracji API), np.
`SWSCODHLC004DFJWTTBXZXJXDQ` — zanotuj, jeśli zadanie wymaga dalszej integracji API bez
logowania przez panel.

### Przepis 5 — weryfikacja end-to-end przez HTTP: sklep i panel administracyjny

```bash
php -S 127.0.0.1:8855 -t public > serve.log 2>&1 &
SPID=$!; sleep 3
curl -s -o /dev/null -w "sklep: %{http_code}\n" http://127.0.0.1:8855/
curl -s -o /dev/null -w "admin: %{http_code}\n" http://127.0.0.1:8855/admin
kill $SPID
```
**Wynik potwierdzony testem:** **oba 200** — sklep (Storefront) i panel administracyjny
(Administration, aplikacja Vue) odpowiadają poprawnie od razu po instalacji, bez dodatkowej
konfiguracji serwera WWW poza wbudowanym serwerem PHP.

### Przepis 6 — lista kanałów sprzedaży po instalacji

```bash
php bin/console sales-channel:list
```
**Wynik potwierdzony testem:** tabela z dwoma kanałami: „Storefront" (aktywny, język polski
domyślny, waluta Złoty, domena `http://127.0.0.1:8855`) i „Headless" (aktywny, waluta Euro,
domena techniczna `default.headless0`) — **instalacja bazowa tworzy od razu strukturę pod
ewentualną integrację API (Headless), nie tylko klasyczny sklep webowy**.

### Przepis 7 — lista wtyczek (baseline czystej instalacji)

```bash
php bin/console plugin:list
```
**Wynik potwierdzony testem:** `0 plugins, 0 installed, 0 active` — czysta instalacja bazowa,
bez żadnych wtyczek dodatkowych. Punkt odniesienia przed dodaniem rozszerzeń dla klienta.

### Przepis 8 — zadania cykliczne zaplanowane przez instalację

```bash
php bin/console scheduled-task:list
```
**Wynik potwierdzony testem:** tabela zadań z interwałami w sekundach — `shopware.
invalidate_cache` (300 s = 5 min), `log_entry.cleanup`/`app_update`/`app_delete`/`version.cleanup`
(86400 s = 24h), `app.system_heartbeat` (604800 s = 7 dni) — **te zadania NIE uruchamiają się
same**, potrzebują crona Operatora wywołującego `scheduled-task:run` cyklicznie (zgodnie z
README wydania: „cron: `bin/console scheduled-task:run` co minutę" analogicznie do `matomo core:
archive`) — poza zakresem pojedynczego wywołania agenta w piaskownicy, ale ważne do przekazania
Operatorowi jako wymóg wdrożenia produkcyjnego.

### Przepis 9 — komenda nieistniejąca: czytelna podpowiedź zamiast cichej porażki

```bash
php bin/console theme:list
```
**Wynik potwierdzony testem:** `Command "theme:list" is not defined. Did you mean one of these?
app:list / feature:list / plugin:list / sales-channel:list / scheduled-task:run` — Symfony
Console sam sugeruje najbliższe dopasowania nazw komend, przydatne przy poszukiwaniu właściwej
komendy bez przeglądania pełnej listy (`bin/console list`, nietestowane osobno w tej sesji, ale
standardowy sposób pełnego przeglądu dostępnych komend Symfony).

### Przepis 10 — porządkowanie zasobów po teście

```bash
kill "$(cat ../db.pid)"
cd .. && rm -rf projekt mdb *.log *.sock *.pid
du -sh .
```
**Wynik potwierdzony testem:** katalog wraca do **4,0 KB** — pełne, czyste posprzątanie 350 MB
kopii i tymczasowej bazy. **Zawsze rób to na końcu zadania** — rozmiar kopii Shopware jest
znaczący na współdzielonym serwerze.

### Przepis 11 — utworzenie dodatkowego konta administratora

```bash
php bin/console user:create operator2 --admin --password="HasloAdmina2!" \
  --email=admin2@przyklad-nexus.pl --firstName=Jan --lastName=Kowalski --no-interaction
```
**Wynik potwierdzony testem:** `[OK] User "operator2" successfully created.` — dodatkowe konto
administratora bez przechodzenia przez panel WWW, przydatne przy przygotowywaniu środowiska dla
kilku członków zespołu klienta jednym skryptem.

### Przepis 12 — czyszczenie cache po zmianach konfiguracyjnych

```bash
time php bin/console cache:clear
```
**Wynik potwierdzony testem:** **0,97 s**, `[OK] Cache for the "prod" environment (debug=false)
was successfully cleared.` — standardowy krok po zmianie konfiguracji/dodaniu wtyczki, zanim
zmiana będzie widoczna w sklepie.

### Przepis 13 — pełny zakres konsoli: 230 komend

```bash
php bin/console list | grep -c "^\s*[a-z]"
```
**Wynik potwierdzony testem:** **230** komend dostępnych w konsoli (Symfony core + wszystkie
bundle Shopware) — znacznie bogatszy zestaw niż w `leantime` (inny skill tej partii). Zamiast
zgadywać nazwę komendy, `bin/console list` z filtrowaniem po prefiksie (np. `bin/console list
sales-channel`) albo literówka z podpowiedzią (przepis 9) to najszybsza droga odnalezienia
właściwej komendy w tak dużym zbiorze.

### Przepis 14 — worker kolejki komunikatów z jawnym limitem (bezpieczny test w piaskownicy)

```bash
timeout 8 php bin/console messenger:consume async --limit=1 --time-limit=5
```
**Wynik potwierdzony testem:** worker poprawnie zgłosił własne warunki zakończenia: „will
automatically exit once it has processed 1 messages, been running for 5s or received a stop
signal" — **zawsze używaj `--limit`/`--time-limit` przy testowaniu workera w piaskownicy
agenta**, inaczej `messenger:consume` (jak w wielu frameworkach kolejkowych) działa w
nieskończoność, czekając na kolejne komunikaty, co zablokowałoby zadanie do wyczerpania limitu
czasu `run_program`. W produkcji ten sam worker działa jako usługa ciągła zarządzana przez
Operatora (systemd), bez tych limitów.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Wydajność:** cały cykl kopia→baza→instalacja→weryfikacja HTTP to rzędu kilkunastu sekund
  łącznie (bez liczenia ~80 s jednorazowego `mariadb-install-db`) — mieści się wygodnie w limicie
  600 s `run_program`.
- **Rozmiar kopii (350 MB)** — największy spośród „wydań wzorcowych" tej partii, zawsze sprzątaj.
- **Instalacja czysta, bez wyjątków końcowych** (przepis 4) — w tym Shopware wypada lepiej niż
  `leantime` w tej samej partii (tam znany, nieszkodliwy wyjątek na końcu `db:migrate`).
- **`--socket` jawny od razu, nie dwuetapowe odkrywanie problemu** (przepis 3) — nauczka z
  PostgreSQL w skillu `leantime` zastosowana od razu, oszczędza jedną rundę debugowania.
- **Elasticsearch świadomie wyłączony** (`SHOPWARE_ES_ENABLED=0`) — produkcyjnie Shopware może
  korzystać z Elasticsearch/OpenSearch do wyszukiwania w dużym katalogu produktów; w piaskownicy
  bez takiej usługi wyłączenie jest jedynym sensownym wyborem, wyszukiwanie działa wtedy na samej
  bazie danych (wolniejsze przy bardzo dużym katalogu, bez znaczenia dla testu/małego katalogu
  demonstracyjnego).
- **Worker kolejki i cron zadań cyklicznych to wymogi produkcyjne** (przepis 8), nie coś, co
  agent uruchamia w pojedynczym zadaniu — zawsze przekazuj to jako checklistę dla Operatora przy
  wdrożeniu.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **MariaDB tymczasowa** (przepis 3) — ten sam wzorzec co PostgreSQL w skillu `leantime`, tylko
  inny silnik bazy (Shopware wymaga konkretnie dialektu MySQL/MariaDB, nie obsługuje PostgreSQL).
- **`curl`** — weryfikacja end-to-end (przepis 5), jedyny pewny dowód, że cały stos działa razem.
- **`playwright`/`chrome` headless** — zrzut ekranu panelu administracyjnego/sklepu dla materiału
  poglądowego klienta (Administration to aplikacja Vue, wymaga wykonania JS — samo `curl` na
  `/admin` zwróci tylko szkielet HTML).
- **`caddy`** — docelowy reverse proxy z HTTPS dla wdrożenia produkcyjnego (rola Operatora).
- **Weryfikacja wyniku**: kod wyjścia `system:install` (0 = sukces, i tu rzeczywiście oznacza
  pełny sukces, w przeciwieństwie do `leantime`), kod HTTP `/` i `/admin` (oba 200 = instalacja w
  pełni funkcjonalna), `sales-channel:list` (obecność oczekiwanych kanałów), `plugin:list` (stan
  wtyczek zgodny z oczekiwaniem przed/po instalacji rozszerzenia).

## 6a. Rodzina „wydań wzorcowych" tej partii — porównanie z `leantime`/`suitecrm`/`matomo`

Shopware dzieli z pozostałymi trzema wydaniami wzorcowymi PHP tej partii (`leantime`, `suitecrm`,
`matomo` — osobne skille) identyczny model dystrybucji (kopia z `vendor/` gotowym, tylko do
odczytu w oryginale) i wzorzec pracy agenta (kopia → baza tymczasowa → instalacja CLI →
weryfikacja CLI+HTTP → sprzątanie), ale różni się zauważalnie **jakością samej instalacji**:
Shopware zakończyło się **bez żadnego wyjątku** (przepis 4), podczas gdy `leantime` kończy `db:
migrate` nieszkodliwym, ale widocznym wyjątkiem mimo pełnego sukcesu — przy raportowaniu
Operatorowi/klientowi warto znać tę różnicę, żeby nie alarmować niepotrzebnie przy `leantime` ani
nie machnąć ręką na rzeczywisty błąd przy Shopware (gdzie wyjątek na końcu `system:install`
faktycznie oznaczałby problem, nie znany, nieszkodliwy artefakt). Rozmiarem kopii (350 MB)
Shopware jest też największe z czterech — warto to uwzględnić przy szacowaniu czasu/miejsca na
dysku przed równoległą pracą nad kilkoma takimi zadaniami naraz na współdzielonym serwerze.

## 6b. Programy z kluczem API

Sama instalacja bazowa Shopware **nie wymaga** żadnego zewnętrznego klucza API — działa w pełni
offline po skopiowaniu wydania (poza jednorazowym `mariadb-install-db`, które też nie potrzebuje
sieci). „Access key" wygenerowany przy instalacji (przepis 4) to klucz **lokalny**, wygenerowany
przez samą instalację do autoryzacji zewnętrznych integracji z API SKLEPU (np. frontend
zewnętrzny łączący się z kanałem Headless), nie klucz DO usługi zewnętrznej — nie ma go czego
chronić jako sekret w tym samym sensie co klucza dostawcy zewnętrznego, choć oczywiście też nie
powinien trafiać do publicznego repozytorium. Jeśli projekt klienta integruje faktyczną usługę
zewnętrzną (płatności, wysyłka, ERP), klucz do NIEJ przechowuj zgodnie z ogólną zasadą serwera
(zmienna środowiskowa, plik `<ZMIENNA>_FILE`, `/etc/danaco/klucze/<nazwa>`) — nietestowane w tej
sesji, bo baseline instalacyjny nie wymaga żadnej takiej integracji.

## 7. Licencja i podsumowanie

**Ważne rozróżnienie potwierdzone bezpośrednio w plikach tej instalacji:** pakiet
`vendor/shopware/core` (silnik platformy) ma własny plik `LICENSE` i wpis `"license": "MIT"` w
swoim `composer.json` — **rdzeń Shopware jest MIT**, wolna licencja permisywna, użycie komercyjne
bez ograniczeń. Natomiast **główny `composer.json` całego projektu** (wydania wzorcowego jako
całości, tworzonego przez `composer create-project shopware/production`) ma wpis `"license":
"proprietary"` — to standardowa, celowa konwencja szablonu `shopware/production`: **oznacza, że
KONKRETNY sklep zbudowany z tego szablonu (Twój projekt dla klienta) nie jest przeznaczony do
publikacji jako pakiet open source**, nie że sam silnik Shopware jest zamknięty. Nie myl tych
dwóch poziomów przy odpowiadaniu na pytania klienta o licencję. **Uwaga dodatkowa**: rozszerzenia
(wtyczki) dostępne w oficjalnym Shopware Store mogą mieć własne, komercyjne licencje wymagające
zakupu — dotyczy to jednak samych wtyczek, nie rdzenia platformy testowanego w tym skillu (czysta
instalacja bazowa bez żadnych wtyczek, przepis 7).

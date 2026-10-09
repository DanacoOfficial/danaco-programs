---
name: suitecrm
description: SuiteCRM 8 — wydanie wzorcowe CRM-a (Angular „Suite 8" + warstwa legacy PHP z rodowodem SugarCRM, MariaDB/MySQL) do sprzedaży, kontaktów, kampanii i zgłoszeń. Sięgaj po ten skill, gdy klient potrzebuje pełnego CRM-a sprzedażowego (leady, szanse sprzedaży, kampanie e-mail, zgłoszenia serwisowe) albo migruje z istniejącego SugarCRM/SuiteCRM 7 — instalacja CLI, test na tymczasowej bazie, weryfikacja przed przekazaniem Operatorowi.
license: SuiteCRM — AGPL-3.0 (potwierdzone bezpośrednio z pliku LICENSE.txt instalacji); wolna, użycie komercyjne dozwolone z obowiązkiem udostępnienia kodu źródłowego zmodyfikowanej wersji, także przy udostępnieniu jako usługa sieciowa.
---

# suitecrm — CRM SuiteCRM 8 (wydanie wzorcowe)

## 1. Do czego służy i kiedy sięgać

SuiteCRM to dojrzały, szeroko wdrażany na rynku open-source'owy CRM z rodowodem SugarCRM:
zarządzanie kontaktami, szansami sprzedaży (leadami), kampaniami marketingowymi, zgłoszeniami
serwisowymi (helpdesk) i procesami sprzedażowymi. Wersja 8 to hybryda: nowoczesny interfejs Angular („Suite 8") osadzony na
Symfony 6, korzystający pod spodem z warstwy **legacy** (klasyczny PHP z rodowodem SugarCRM,
dostępny pod `/legacy/`) — obie warstwy współdzielą tę samą bazę danych. Na serwerze Nexusa
dostępny jako **wydanie wzorcowe**: gotowa kopia w wersji 8.10.2 z zależnościami Composer
zainstalowanymi, przeznaczona do skopiowania per projekt klienta.

**Mocne strony:**
- **Instalacja w pełni przez CLI** (`suitecrm:app:install`), z czytelnym, wieloetapowym logiem
  postępu (check-route-access → check-db-connection → create-config → run-legacy-install →
  save-installed-version) — łatwa do zautomatyzowania i zdiagnozowania w razie awarii
  konkretnego etapu.
- **Dwie warstwy interfejsu jednocześnie dostępne**: nowoczesna Angular („Suite 8", trasa główna)
  i klasyczna legacy (`/legacy/`) — przydatne przy migracji stopniowej albo gdy klient ma
  przyzwyczajenia/integracje związane ze starszym interfejsem, np. istniejące raporty czy
  moduły niestandardowe pisane pod klasyczny silnik SugarCRM, które nie mają jeszcze odpowiednika
  w nowszym interfejsie Angular.
- **Migracja z istniejącego SugarCRM/SuiteCRM 7** wspierana natywnie (`suitecrm:app:setup-legacy-
  migration`, `pre-upgrade-migrations:*`) — istotne przy przejmowaniu istniejącego wdrożenia
  klienta, nie tylko przy budowie od zera.
- **231 tabel bazy danych od razu po instalacji** (potwierdzone testem) — kompletny, dojrzały
  model danych CRM (kontakty, konta, szanse sprzedaży, kampanie, zgłoszenia, historia aktywności i
  dziesiątki tabel pomocniczych) gotowy do użycia bez dodatkowego modelowania od zera.

**Kiedy NIE używać / czym zastąpić:**
- **Sklep internetowy** → `shopware` (inny skill tej partii) — SuiteCRM zarządza relacjami z
  klientem, nie transakcjami sprzedaży detalicznej online.
- **Zarządzanie projektami wewnętrznego zespołu** → `leantime`/`vikunja` (inne skille tej
  partii) — inna kategoria zadania niż sprzedaż/obsługa klienta.
- **Analityka odwiedzin strony** → `matomo` (inny skill tej partii).
- Jeśli klient potrzebuje TYLKO prostej listy kontaktów bez procesów sprzedażowych/kampanii,
  narzut wdrożeniowy i wizualny SuiteCRM (interfejs w stylu klasycznego, korporacyjnego
  oprogramowania biznesowego, nie nowoczesny minimalizm) może być nieproporcjonalny do potrzeby —
  odnotuj to przy doradzaniu klientowi, ostateczny wybór narzędzia to decyzja biznesowa, nie
  czysto techniczna.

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


Wersja zainstalowana (potwierdzone `VERSION`/`suitecrm:version`, przepisy 8 i 11): **8.10.2**.
Źródło wydania wzorcowego: `SuiteCRM-Core` (repozytorium oficjalne, wersja 8, następczyni
klasycznego `SuiteCRM` 7.x) — architektura „Suite 8" to świadoma reorganizacja projektu w kierunku
nowoczesnego stosu (Angular + Symfony) przy zachowaniu pełnej zgodności danych z warstwą legacy,
nie fork zewnętrzny ani projekt pochodny.


Katalog wydania wzorcowego: `/danaco-nexus/danaco-programs/aplikacje/suitecrm/program/` — **tylko do odczytu**,
`vendor/` już zainstalowany, bez potrzeby `composer install`. Brak polecenia w `/danaco-nexus/danaco-programs/bin`. Silnik: Symfony **6.4.33** (env: prod),
PHP **8.5.4** systemowy. Jak w `leantime`/`shopware` (inne skille tej partii): próba
uruchomienia `bin/console` bezpośrednio z oryginalnego katalogu kończy się błędem `Unable to
write in the "cache" directory` — **zawsze pracuj na kopii** (przepis 1).

**Warunki pracy agenta w piaskownicy** (`srodowisko-pracy-agenta.txt`): identyczne zastrzeżenie
jak w `leantime`/`shopware` — w produkcji SuiteCRM to stała usługa WWW (PHP-FPM/FrankenPHP za
Caddy) uruchamiana przez Operatora z trwałą bazą MariaDB/MySQL, nie coś, co agent utrzymuje jako
trwały proces. Realny zakres pracy agenta: kopia → tymczasowa baza → instalacja jako test
walidacyjny → weryfikacja CLI+HTTP → przekazanie konfiguracji Operatorowi.

## 3. Przegląd komend konsoli istotnych w praktyce

| Komenda | Działanie |
|---|---|
| `suitecrm:app:install -U user -P haslo -H host -Z port -N baza -u admin -p haslo_admina -S url -d demoData -W sys_check --no-interaction` | pełna instalacja cicha (silent install) |
| `suitecrm:app:setup-legacy-migration` | przygotowanie migracji z istniejącego SugarCRM/SuiteCRM 7.15.x+ |
| `suitecrm:app:upgrade` / `upgrade-finalize` | aktualizacja do nowszej wersji |
| `suitecrm:pre-upgrade-migrations:list` / `run-all` / `run-single` | migracje wykonywane przed aktualizacją wersji (przepis 12) |
| `suitecrm:version` | wypisuje zainstalowaną wersję aplikacji (przepis 11) |
| `cache:clear` | czyszczenie cache Symfony (identyczna komenda i zachowanie jak w `shopware`) |

Opcja `-d`/`--demoData` przyjmuje `yes`/`no` — instalacja z przykładowymi danymi demonstracyjnymi
(przydatne do materiału poglądowego klienta, przepis 10) albo bez nich (czysta baza produkcyjna,
przepis 4). Opcja `-W`/`--sys_check_option` (`true`/`false`) pozwala zignorować ostrzeżenia
kontroli systemowej (np. brakujące, opcjonalne rozszerzenia PHP) zamiast przerywać instalację —
w tej sesji zawsze ustawiana na `true`, żeby instalacja przechodziła mimo drobnych ostrzeżeń
nieistotnych w środowisku testowym piaskownicy.

## 4. Przepisy krok po kroku (przetestowane bezpośrednio na serwerze, 28.09.2026)

Katalog prób na serwerze testowym ns341156: `~/tmp/skille-proby/suitecrm/` (małe pliki).

### Przepis 1 — kopia wydania (wymagana, oryginał tylko do odczytu)

```bash
time cp -a /danaco-nexus/danaco-programs/aplikacje/suitecrm/program projekt
```
**Wynik potwierdzony testem:** **1,7 s**, kopia **471 MB** — największa spośród czterech wydań
wzorcowych PHP tej partii (`leantime` 285 MB, `shopware` 350 MB, `suitecrm` 471 MB) — sprzątaj
szczególnie starannie po zakończeniu zadania.

### Przepis 2 — próba bezpośrednio z oryginału: ten sam błąd zapisu co w innych wydaniach PHP

```bash
php /danaco-nexus/danaco-programs/aplikacje/suitecrm/program/bin/console --version
```
**Wynik potwierdzony testem:** `Unable to write in the "cache" directory (.../program/cache/
prod).` — identyczna przyczyna i identyczna naprawa (kopia do katalogu zapisywalnego) jak w
`leantime`/`shopware`, ten sam wzorzec pułapki występujący konsekwentnie we wszystkich czterech
wydaniach wzorcowych PHP tej partii.

### Przepis 3 — tymczasowa baza MariaDB (ten sam wzorzec co w `shopware`)

```bash
DATADIR=$(pwd)/../mdb
nice -n 15 ionice -c3 timeout 150 mariadb-install-db --no-defaults --datadir="$DATADIR" \
  --auth-root-authentication-method=normal
SOCK="$(pwd)/../db.sock"
nohup nice -n 15 ionice -c3 mariadbd --no-defaults --datadir="$DATADIR" --socket="$SOCK" \
  --pid-file="$(pwd)/../db.pid" --port=3398 --bind-address=127.0.0.1 &
mariadb --no-defaults --socket="$SOCK" -u root -e \
  "CREATE DATABASE crm; CREATE USER 'operator'@'127.0.0.1' IDENTIFIED BY 'HasloOperatora1!'; \
   GRANT ALL ON crm.* TO 'operator'@'127.0.0.1'; FLUSH PRIVILEGES;"
```
**Wynik potwierdzony testem:** identyczny, niezawodny wzorzec jak w `shopware` (`--socket` jawny
od razu + `--bind-address`/`--port` dla TCP) — działa bez żadnej dodatkowej naprawy, w
przeciwieństwie do pierwszej próby z PostgreSQL w skillu `leantime`.

### Przepis 4 — instalacja pełna z jawnym logiem etapów

```bash
php bin/console suitecrm:app:install \
  -U operator -P 'HasloOperatora1!' -H 127.0.0.1 -Z 3398 -N crm \
  -u admin -p 'HasloAdmina123!' -S http://127.0.0.1:8844 -d no -W true --no-interaction
```
**Wynik potwierdzony testem:** **5,1 s**, kod wyjścia 0, log jawnie numerujący etapy:
`check-route-access` (z ostrzeżeniem „One or More Failed Checks: Please refer to the logs/
install.log" — **status mimo to „done", instalacja kontynuowana i zakończona sukcesem** —
podobny, nieszkodliwy wzorzec ostrzeżenia jak w `leantime`, tu w formie łagodniejszej: samo
ostrzeżenie, nie wyjątek na końcu), `check-install-lock`, `check-db-connection` („DB credentials
ok"), `install-system-checks`, `create-config`, `create-env` (z automatycznie wygenerowanym
`APP_SECRET`), `run-legacy-install` («SuiteCRM Installation Completed»), `save-installed-version`,
`check-cron-user`. **231 tabel** utworzonych w bazie (potwierdzone zapytaniem
`information_schema.tables`) — dokładnie zgodne z wcześniejszą, niezależną weryfikacją opisaną w
`README.md` wydania.

### Przepis 5 — weryfikacja HTTP: interfejs Angular (Suite 8) i legacy

```bash
php -S 127.0.0.1:8844 -t public &
sleep 3
curl -s -o /dev/null -w "Suite 8: %{http_code}\n" http://127.0.0.1:8844/
curl -sL -o /dev/null -w "legacy: %{http_code}\n" http://127.0.0.1:8844/legacy/index.php
curl -sL http://127.0.0.1:8844/legacy/index.php | grep -o "<title>[^<]*</title>"
```
**Wynik potwierdzony testem:** Suite 8 (`/`) → **200** bezpośrednio; legacy (`/legacy/index.php`)
→ **301** przy pierwszym żądaniu (przekierowanie, np. do strony logowania), **200** po podążeniu
za przekierowaniem (`curl -L`), z `<title>SuiteCRM</title>` — **obie warstwy interfejsu działają
poprawnie od razu po jednej komendzie instalacyjnej**, nie trzeba nic dodatkowo konfigurować, żeby
uruchomić warstwę legacy.

### Przepis 6 — pełna lista komend przestrzeni nazw `suitecrm`

```bash
php bin/console list suitecrm
```
**Wynik potwierdzony testem:** osiem komend: `app:install`, `app:setup-legacy-migration`,
`app:upgrade`, `app:upgrade-finalize`, `pre-upgrade-migrations:list`/`run-all`/`run-single`,
`version` — kompletny zestaw pod cykl życia instalacji: od pierwszej instalacji przez migrację z
istniejącego SugarCRM/SuiteCRM 7, po aktualizacje kolejnych wersji.

### Przepis 7 — czyszczenie cache po zmianach

```bash
php bin/console cache:clear
```
**Wynik potwierdzony testem:** `[OK] Cache for the "prod" environment (debug=false) was
successfully cleared.` — identyczne zachowanie i identyczna komenda jak w `shopware` (obie
aplikacje na Symfony pod spodem, wspólna konwencja Symfony Console).

### Przepis 8 — wersja zainstalowana i treść licencji wprost z plików

```bash
cat VERSION
head -5 LICENSE.txt
```
**Wynik potwierdzony testem:** `8.10.2` (zgodne z nazwą katalogu wydania i wcześniejszą
weryfikacją w README), `LICENSE.txt` zawiera pełny tekst **GNU AFFERO GENERAL PUBLIC LICENSE
Version 3** — jednoznaczne, źródłowe potwierdzenie licencji AGPL-3.0 bez polegania wyłącznie na
zewnętrznej dokumentacji projektu.

### Przepis 9 — porządkowanie zasobów po teście

```bash
kill "$(cat ../db.pid)"
cd .. && rm -rf projekt mdb *.log *.sock *.pid
du -sh .
```
**Wynik potwierdzony testem:** powrót do **4,0 KB** — pełne posprzątanie 471 MB kopii i
tymczasowej bazy. Przy największej kopii spośród czterech wydań wzorcowych tej partii, ten krok
jest szczególnie istotny na współdzielonym serwerze.

### Przepis 10 — instalacja z danymi demonstracyjnymi (`-d yes`)

```bash
php bin/console suitecrm:app:install -U operator -P 'HasloOperatora1!' -H 127.0.0.1 -Z 3398 \
  -N crm -u admin -p 'HasloAdmina123!' -S http://127.0.0.1:8844 -d yes -W true --no-interaction
mariadb --socket="$SOCK" -u root -e "SELECT count(*) FROM crm.leads;"
mariadb --socket="$SOCK" -u root -e "SELECT count(*) FROM crm.accounts;"
```
**Wynik potwierdzony testem:** **200 leadów** i **50 kont (accounts)** wypełnionych danymi
przykładowymi — `-d yes` zamiast `-d no` (przepis 4) daje od razu przykładowe dane gotowe do
prezentacji klientowi (rozmowy sprzedażowe, wizualizacja pulpitu z realnymi liczbami) zamiast
pustej bazy. Do materiału demonstracyjnego preferuj `-d yes`; do docelowej instancji produkcyjnej
klienta — `-d no` (czysta baza, zgodnie z przepisem 4), żeby dane przykładowe nie mieszały się z
prawdziwymi rekordami klienta.

### Przepis 11 — `suitecrm:version` jako niezależne potwierdzenie wersji

```bash
php bin/console suitecrm:version
```
**Wynik potwierdzony testem:** `8.10.2` — krótsza, bezpośrednia alternatywa dla `cat VERSION`
(przepis 8), działająca przez API aplikacji zamiast odczytu pliku, przydatna jako bramka
sprawdzająca, że sama aplikacja (nie tylko plik na dysku) zgadza się co do własnej wersji.

### Przepis 12 — stan migracji przed aktualizacją (świeża instalacja)

```bash
php bin/console suitecrm:pre-upgrade-migrations:list
```
**Wynik potwierdzony testem:** `No pre-upgrade migrations found.` — na świeżej instalacji nie ma
żadnych zaległych migracji, zgodnie z oczekiwaniem. Ta sama komenda na instancji **migrowanej** z
istniejącego SugarCRM/SuiteCRM 7 (`suitecrm:app:setup-legacy-migration`, nietestowane w tej sesji
z braku takiej instancji źródłowej) pokazałaby listę migracji do wykonania przed pełną aktualizacją
— pierwszy krok diagnostyczny przy przejmowaniu istniejącego wdrożenia klienta.

## 4a. Rodzina „wydań wzorcowych" tej partii — porównanie rozmiarów i zachowania instalacji

Cztery wydania wzorcowe PHP tej partii (`leantime`, `matomo`, `shopware`, `suitecrm`) dzielą
identyczny wzorzec pracy agenta (kopia → baza tymczasowa → instalacja CLI → weryfikacja →
sprzątanie), ale różnią się zauważalnie w szczegółach:

| Wydanie | Rozmiar kopii | Baza | Instalacja CLI | Zachowanie na końcu |
|---|---|---|---|---|
| `leantime` | 285 MB | PostgreSQL/MariaDB | tak (`db:migrate`) | wyjątek mimo sukcesu (nieszkodliwy) |
| `shopware` | 350 MB | MariaDB | tak (`system:install`) | czysto, bez wyjątków |
| `suitecrm` | 471 MB | MariaDB | tak (`suitecrm:app:install`) | ostrzeżenie w jednym etapie, potem czysto |
| `matomo` | — | MySQL/MariaDB | **brak** (kreator WWW) | — (inny skill tej partii) |

Przy raportowaniu Operatorowi/klientowi warto znać tę różnicę — nie każdy komunikat na
stderr/w logu oznacza faktyczny problem, ale też nie każdy powinien być zignorowany bez
weryfikacji efektu końcowego (liczba tabel, kod HTTP) — zasada uniwersalna dla całej tej rodziny.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Wydajność:** cały cykl kopia→baza→instalacja→weryfikacja HTTP to rzędu kilkunastu sekund
  (bez liczenia jednorazowego ~80 s `mariadb-install-db`) — mieści się wygodnie w limicie 600 s
  `run_program`, mimo największego rozmiaru kopii w tej partii.
- **Ostrzeżenie „Failed Checks" w `check-route-access` jest nieszkodliwe** (przepis 4) —
  potwierdzone: instalacja kończy się pełnym sukcesem mimo tego komunikatu; **zawsze weryfikuj
  efekt końcowy** (liczba tabel, kod HTTP), analogicznie do zasady z `leantime`.
- **Rozmiar kopii (471 MB) jest największy w tej partii** — zawsze `rm -rf` po zakończeniu
  zadania.
- **Dwie warstwy interfejsu (Suite 8 + legacy) współdzielą jedną bazę** — zmiana danych przez
  jedną warstwę jest natychmiast widoczna w drugiej; przy diagnozowaniu problemu sprawdź, w
  której warstwie faktycznie występuje, zanim założysz, że to błąd całej aplikacji.
- **Jakość studyjna**: interfejs legacy ma wygląd klasycznego, korporacyjnego oprogramowania
  biznesowego (styl SugarCRM) — do materiału prezentowalnego klientowi końcowemu z wysokimi
  wymaganiami wizualnymi rozważ, czy warstwa Suite 8 (nowocześniejsza) wystarcza, czy potrzebne
  jest dodatkowe dostosowanie wizualne poza zakresem samej instalacji.
- **Dane demonstracyjne a produkcja** (przepis 10): 200 leadów i 50 kont z `-d yes` to generyczne
  dane przykładowe (angielskie nazwy firm/osób) — nie licz na to, że nadają się wprost do
  prezentacji polskiemu klientowi bez wcześniejszego przeglądu; do materiału promocyjnego rozważ
  ręczne dograniczenie/podmianę na kilka rekordów z polskimi nazwami, zamiast pokazywać cały
  zestaw demonstracyjny wprost.
- **Migracja z SugarCRM/SuiteCRM 7** (`suitecrm:app:setup-legacy-migration`) to osobny, bardziej
  złożony przepływ niż świeża instalacja — wymaga dostępu do instancji źródłowej (baza danych i
  pliki starszej wersji), poza zakresem testów tej sesji (brak takiej instancji źródłowej w
  piaskownicy); przy realnym zadaniu migracji zaplanuj dodatkowy czas na przygotowanie środowiska
  źródłowego przed uruchomieniem samej migracji.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **MariaDB tymczasowa** — identyczny wzorzec jak w `shopware` (ten sam silnik bazy, ten sam
  sposób postawienia instancji w piaskownicy).
- **`curl`** — weryfikacja end-to-end obu warstw interfejsu (przepis 5).
- **`playwright`/`chrome` headless** — zrzut ekranu panelu Suite 8 (aplikacja Angular, wymaga
  wykonania JS) albo strony logowania legacy dla materiału poglądowego klienta.
- **`caddy`** — docelowy reverse proxy z HTTPS dla wdrożenia produkcyjnego (rola Operatora).
- **`sqlite3`/klient `mariadb`** — bezpośrednia inspekcja tabel bazy poza CLI aplikacji, np. przy
  audycie danych po migracji z SugarCRM/SuiteCRM 7 (`SELECT count(*) FROM crm.accounts`, jak w
  przepisie 10) — szybsza droga do liczb niż przechodzenie przez interfejs webowy rekord po
  rekordzie.
- **`exiftool`/`magick`** — jeśli projekt wymaga masowego importu zdjęć kontaktów/kont do CRM,
  przygotowanie (skalowanie, usunięcie zbędnych metadanych) tymi narzędziami przed importem przez
  API/interfejs SuiteCRM.
- **Weryfikacja wyniku**: kod wyjścia `suitecrm:app:install` (0 = sukces — ale zawsze dodatkowo
  sprawdź liczbę tabel i kod HTTP, ze względu na ostrzeżenie z przepisu 4), `suitecrm:version`
  (potwierdzenie wersji), kod HTTP obu warstw interfejsu (`/` i `/legacy/index.php`).

## 7. Programy z kluczem API

Sama instalacja bazowa SuiteCRM nie wymaga żadnego zewnętrznego klucza API — działa w pełni
offline po skopiowaniu wydania (poza jednorazowym `mariadb-install-db`, też bez sieci zewnętrznej).
SuiteCRM samo w sobie **udostępnia** REST API dla integracji zewnętrznych (poza zakresem testów
tej sesji) — klucze/tokeny do tego API generuje sama aplikacja po instalacji (analogicznie do
„Access key" kanału sprzedaży w skillu `shopware`), to nie jest sekret dostarczany z zewnątrz.
Jeśli projekt klienta integruje usługę zewnętrzną (poczta transakcyjna, bramka SMS, integracja z
zewnętrznym systemem ERP/księgowym), klucz do NIEJ przechowuj zgodnie z ogólną zasadą serwera
(zmienna środowiskowa, plik `<ZMIENNA>_FILE`, `/etc/danaco/klucze/<nazwa>`) — nietestowane w tej
sesji, baseline instalacyjny nie wymaga żadnej takiej integracji.

## 8. Licencja

**SuiteCRM: AGPL-3.0** (GNU Affero General Public License v3), potwierdzone bezpośrednio z
pliku `LICENSE.txt` instalacji (przepis 8) — wolna licencja, użycie komercyjne dozwolone, ale z
klauzulą sieciową: udostępnienie zmodyfikowanej wersji użytkownikom jako usługa (nawet bez
dystrybucji plików) rodzi obowiązek udostępnienia im kodu źródłowego tej modyfikacji. Dla
typowego scenariusza tej partii (kopia wydania wzorcowego bez modyfikacji kodu aplikacji, tylko
konfiguracja i dane) nie powstają dodatkowe obowiązki poza standardowym poszanowaniem licencji
przy dystrybucji. Rozszerzenia/wtyczki z rynku SuiteCRM (jeśli używane) mogą mieć własne,
niezależne licencje — sprawdź je osobno przy instalacji konkretnego rozszerzenia. AGPL-3.0 to
ta sama rodzina licencyjna co `leantime`/`vikunja` w tej samej partii (Vikunja — osobny skill) —
konsekwentnie najczęstsza licencja wśród samodzielnych aplikacji biznesowych open source
spotykanych w tej partii, w przeciwieństwie do bardziej permisywnego MIT rdzenia `shopware`.

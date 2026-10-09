---
name: matomo
description: "Matomo — wydanie wzorcowe analityki odwiedzin stron (odpowiednik Google Analytics, dane u siebie, zgodność z RODO). Sięgaj po ten skill, gdy klient potrzebuje własnej, niezależnej analityki bez przekazywania danych odwiedzających do zewnętrznych usług. Instalację prowadzi kreator WWW oparty na zwykłych formularzach POST (da się go przejść `curl`-em, bez przeglądarki); ten skill pokazuje kolejne kroki, ustawienia prywatności zgodne z RODO, archiwizację raportów, kod śledzenia i API raportowe."
license: Matomo — GPL-3.0 (rdzeń/Core, potwierdzone w repozytorium projektu); wolna, użycie komercyjne bez ograniczeń. Niektóre wtyczki premium z Matomo Marketplace mają osobne, komercyjne licencje.
---

# matomo — analityka odwiedzin u siebie (wydanie wzorcowe 5.14.0)

## 1. Co to jest i kiedy sięgać

Matomo 5.14.0 (PHP 8.5.4): statystyki odwiedzin, źródła ruchu, cele i konwersje, e-commerce,
raporty niestandardowe — dane w bazie klienta, nie u zewnętrznego dostawcy. Wydanie wzorcowe w
`/danaco-nexus/danaco-programs/aplikacje/matomo/program/` (110 MB) — tylko do odczytu, kopiujesz per projekt
(`cp -a`); z oryginału nic nie uruchomisz (Matomo zapisuje do własnego katalogu).

**Kiedy nie:** jedna strona statyczna i wystarczy liczba wejść → analiza logów serwera WWW
(`goaccess`, jeśli w katalogu) bez skryptu śledzącego; produkt wymaga analityki zdarzeń
w aplikacji z kohortami → narzędzie produktowe; klient chce SaaS bez utrzymania → Matomo Cloud lub
inny dostawca „privacy-first” (rozmowa biznesowa).

## 2. Stan na tym serwerze (sprawdzone 02.10.2026)

- Kopia, `php console …` bez bazy: działa (`core:version` → `5.14.0`, `config:set`,
  `core:create-security-files`, `core:archive --help`).
- **Baza**: Matomo wymaga MySQL/MariaDB (`adapter = PDO\MYSQL`; PostgreSQL nieobsługiwany).
  Instancja próbna MariaDB w katalogu konta **nie startuje** — profil AppArmor `mariadbd` pozwala
  zapisywać tylko w `/var/lib/mysql`: `mariadb-install-db --datadir=$TMPDIR/…` →
  `Can't create/write to file './ddl_recovery.log' (Errcode: 13 "Permission denied")`. Wcześniejsza
  wersja skilla opisywała ten krok jako działający — to już nieaktualne. Pełna instalacja próbna
  czeka na decyzję właściciela (wpis w `/etc/apparmor.d/local/mariadbd` albo przenośna MariaDB;
  szczegóły w skillu `mariadb`). Do tego czasu: przygotowujesz konfigurację, skrypt instalacji i
  kod śledzenia, a uruchamia je Operator na serwerze z bazą.
- **Instalator NIE wymaga przeglądarki.** Wcześniejsza wersja skilla twierdziła, że to aplikacja
  Angular bez formularzy (patrzyła tylko na stronę powitalną). Sprawdzone: `?action=databaseSetup`
  zwraca zwykły `<form … method="post">` z polami `host`, `username`, `password`, `dbname`,
  `tables_prefix`, `adapter`, `schema`, a `POST` jest obsługiwany po stronie serwera (odpowiedź z
  błędem `Could not connect to the database server: SQLSTATE[HY000] [2002] Connection refused`
  przy wyłączonej bazie).

## 3. Instalacja bez przeglądarki — sekwencja kroków

Kontroler `plugins/Installation/Controller.php`, kroki (akcje) i pola formularzy z
`plugins/Installation/Form*.php`:

| Krok (`index.php?action=`) | Metoda | Pola |
|---|---|---|
| `systemCheck` | GET | — (raport wymagań PHP) |
| `databaseSetup` | POST | `host` (`127.0.0.1:PORT`), `username`, `password`, `dbname`, `tables_prefix` (`matomo_`), `adapter` (`PDO\MYSQL`), `schema` (`Mysql`) |
| `tablesCreation` | GET | — (tworzy schemat) |
| `setupSuperUser` | POST | `login`, `password`, `password_bis`, `email` (newslettery — nie zaznaczaj) |
| `firstWebsiteSetup` | POST | `siteName`, `url`, `timezone` (`Europe/Warsaw`), `ecommerce` (0/1) |
| `trackingCode` | GET | — |
| `finished` | POST | ustawienia domyślne (m.in. anonimizacja IP) |
Wzorzec (jedna sesja ciasteczek przez cały przebieg; hasła z plików 0600, `--data-urlencode`):
```bash
B=http://127.0.0.1:PORT/index.php; J=cookies.txt
curl -s -c $J -b $J "$B?action=systemCheck" -o krok1.html
curl -s -c $J -b $J -X POST "$B?action=databaseSetup" --data-urlencode host=127.0.0.1:PORT_DB \
  --data-urlencode username=matomo --data-urlencode "password=$(< db_haslo)" --data-urlencode dbname=matomo \
  --data-urlencode tables_prefix=matomo_ --data-urlencode 'adapter=PDO\MYSQL' --data-urlencode schema=Mysql -o krok2.html
curl -s -c $J -b $J "$B?action=tablesCreation" -o krok3.html
# … setupSuperUser, firstWebsiteSetup analogicznie; po każdym kroku sprawdź błędy:
python3 -c "import re,html,sys;t=open(sys.argv[1]).read();print([html.unescape(m) for m in re.findall(r'class=\"[^\"]*(?:alert|error)[^\"]*\"[^>]*>(.*?)</',t,re.S)][:3])" krok2.html
```
Sprawdzone na tym serwerze: kroki 1–2 i sposób odczytu błędu (bez bazy). Kroki 3–7 — wg kodu
kontrolera, do sprawdzenia przy pierwszym uruchomieniu z bazą. Bramka końcowa: `php console
diagnostics:run` bez błędów i `GET index.php` → strona logowania zamiast „Installation”.

Diagnoza stanu bazy przed instalacją (`diagnostics:run`): `SQLSTATE[HY000] [2002] Connection
refused` = nie ma połączenia; `Table 'matomo.matomo_option' doesn't exist` = baza osiągalna, schemat
jeszcze nie utworzony (czeka na `tablesCreation`).

## 4. RODO — ustawienia, które decydują, czy analityka jest legalna bez zgody

Wiedza dziedzinowa (do omówienia z klientem; decyzja prawna należy do niego):
- **Bez zgody (bez banera)** można mierzyć tylko w trybie ograniczonym: bez ciasteczek
  (`_paq.push(['disableCookies'])`), z anonimizacją IP (maska 2 bajty), bez łączenia z innymi
  danymi, z krótką retencją surowych logów. Taki tryb opisują wytyczne CNIL dla Matomo; polski UODO
  nie wydał osobnych — ryzyko ocenia klient.
- **Ze zgodą**: `_paq.push(['requireConsent'])` przed `trackPageView`, a po akceptacji w banerze
  `_paq.push(['setConsentGiven'])` (funkcje obecne w `js/piwik.js`, sprawdzone).
- Anonimizacja IP i retencja **nie są** w pliku konfiguracyjnym — to ustawienia w bazie, przez API
  `PrivacyManager.setAnonymizeIpSettings` (`anonymizeIPEnable`, `ipAddressMaskLength`,
  `useAnonymizedIpForVisitEnrichment`, `forceCookielessTracking`, wymaga `passwordConfirmation`)
  i `PrivacyManager.setDeleteLogsSettings` (`enableDeleteLogs`, `deleteLogsOlderThan` w dniach).
  Pułapka sprawdzona: `php console config:set 'Tracker.ip_address_mask_length=2'` zapisuje się bez
  błędu, ale klucza nie ma w `global.ini.php` — `config:set` **nie waliduje nazw** i takie
  ustawienie nic nie robi. Każdy klucz sprawdź najpierw w `config/global.ini.php`.
- Respektuj „Do Not Track” (domyślnie włączone; nie wyłączaj `PrivacyManager.deactivateDoNotTrack`
  bez uzasadnienia), opisz analitykę w polityce prywatności, daj link do rezygnacji (opt-out iframe
  z panelu).

Zalecany zestaw domyślny dla klientów Danaco: maska IP 2 bajty + użycie zanonimizowanego IP do
geolokalizacji, usuwanie surowych logów po 180 dniach (raporty zostają), tryb bez ciasteczek gdy
strona nie ma banera zgody, cookies + `requireConsent` gdy ma.

## 5. Archiwizacja raportów — wydajność

Matomo liczy raporty z surowych logów. Domyślnie robi to „w przeglądarce” przy otwarciu panelu
(`enable_browser_archiving_triggering = 1`) — przy większym ruchu panel staje się wolny. Na
produkcji:
```bash
php console config:set 'General.enable_browser_archiving_triggering=0' 'General.browser_archiving_disabled_enforce=1'
# cron co godzinę (Operator):
5 * * * * www-data php /srv/matomo/console core:archive --url=https://statystyki.klient.pl/ > /var/log/matomo-archive.log 2>&1
```
`config:set` sprawdzone (zapis do `config/config.ini.php`, oba klucze istnieją w `global.ini.php`).
Opcje `core:archive`: `--concurrent-archivers` (domyślnie 3), `--max-websites-to-process`,
`--max-archives-to-process`, `--stop-processing-after` (domyślnie 86 400 s),
`--disable-scheduled-tasks`. Dane historyczne przeliczysz `core:invalidate-report-data` + archiwizacją.
Czas „dzisiaj” odświeża się co `time_before_today_archive_considered_outdated` = 900 s.

## 6. Śledzenie i weryfikacja danych

- Kod JS z kroku `trackingCode` (lub panelu) w `<head>` każdej strony; adres `matomo.php`, nie stary
  `piwik.php`. Cele/e-commerce: `trackGoal`, `addEcommerceItem`, `trackEcommerceOrder`.
- Za odwrotnym proxy (Caddy) ustaw `proxy_client_headers[] = HTTP_X_FORWARDED_FOR` i
  `assume_secure_protocol = 1` w `[General]`, inaczej wszystkie wizyty mają IP proxy (a po masce —
  jedną „lokalizację”). Także `trusted_hosts[]` z domeną panelu.
- Test bez przeglądarki (HTTP Tracking API) po instalacji:
  `curl "https://…/matomo.php?idsite=1&rec=1&url=https://klient.pl/test&action_name=Test&apiv=1"`
  → 204/200; potem `php console core:archive` i API raportowe:
  `curl "https://…/index.php?module=API&method=VisitsSummary.get&idSite=1&period=day&date=today&format=JSON&token_auth=…"`
  (token tylko w nagłówku/POST na produkcji, nie w logowanych URL-ach) — `nb_visits` ≥ 1.
- Kontrola jakości danych po tygodniu: udział ruchu „direct” (> 60 % = gubione źródła/UTM),
  wizyty z IP serwera (brak `proxy_client_headers`), boty (domyślnie filtrowane), duplikaty
  odsłon (kod wklejony dwa razy).

## 7. Pułapki

| Objaw | Przyczyna | Działanie |
|---|---|---|
| `Permission denied` przy `console` | praca na oryginale | kopia `cp -a` |
| MariaDB próbna nie startuje | AppArmor `mariadbd` | sekcja 2; do decyzji właściciela |
| ustawienie z `config:set` nie działa | literówka/nieistniejący klucz | sprawdź w `global.ini.php` |
| `--format json` nie parsuje się | ostrzeżenie o braku configu przed JSON-em | utwórz config albo `sed -n '/^[{\[]/,$p'` |
| panel wolny | archiwizacja w przeglądarce | sekcja 5 |
| wszystkie wizyty z jednego IP | proxy bez `proxy_client_headers` | sekcja 6 |

## 8. Licencja

Rdzeń Matomo — GPL-3.0: hostowanie dla klientów bez ograniczeń; rozpowszechnianie zmienionego kodu
na GPL-3.0. Wtyczki z Marketplace mają własne (czasem komercyjne) licencje — sprawdzaj każdą.

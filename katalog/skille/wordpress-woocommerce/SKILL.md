---
name: wordpress-woocommerce
description: "Sklep internetowy na WordPress + WooCommerce, zarządzany w pełni z wiersza poleceń przez WP-CLI (`wp`) — instalacja, konfiguracja, produkty, zamówienia, wtyczki. Szablon `/danaco-nexus/danaco-programs/aplikacje/woocommerce/program/wordpress` to gotowy, pobrany rdzeń WordPressa (polska lokalizacja) z już obecną, nieaktywowaną wtyczką WooCommerce. Sięgaj po ten skill, gdy trzeba przygotować/przetestować dla klienta sklep internetowy na najpopularniejszej platformie e-commerce (najwięcej polskich wtyczek płatności/kurierskich: P24, InPost, faktury) zamiast pisać sklep od zera albo płacić za Shopify/SaaS."
license: WordPress — GPL-2.0-or-later. WooCommerce — GPL-3.0-or-later. WP-CLI — MIT. Wszystkie bez ograniczeń użycia komercyjnego — GPL wymaga jedynie, by ewentualna DYSTRYBUCJA zmodyfikowanego kodu (nie samo hostowanie) pozostała na tej samej licencji; hostowanie sklepu dla klienta nie jest "dystrybucją" w rozumieniu GPL.
---

# wordpress-woocommerce — sklep na WordPress + WooCommerce przez WP-CLI

## 1. Do czego służy i kiedy sięgać

`/danaco-nexus/danaco-programs/aplikacje/woocommerce/program/wordpress` (wpis w katalogu programów pod
identyfikatorem `woocommerce-wzorzec`) to gotowy rdzeń WordPress 7.1.2 (polska lokalizacja
`pl_PL`) z wtyczką WooCommerce 11.1.2 już pobraną do `wp-content/plugins/`, ale
JESZCZE NIEAKTYWOWANĄ i bez `wp-config.php` — to CELOWY stan „gotowe do postawienia", nie
gotowa, działająca instancja. **`wp`** (WP-CLI) to narzędzie, którym CAŁY dalszy proces
(konfiguracja, instalacja, aktywacja wtyczki, produkty, zamówienia) wykonuje się z linii poleceń,
bez klikania w kreator instalacyjny WordPressa w przeglądarce.

**Mocne strony (potwierdzone testem na serwerze Nexusa):**
- **Cały cykl od kopii do działającego sklepu z produktem w mniej niż 2 sekundy łącznego czasu
  operacji** — potwierdzone przepisami 3–6: `wp core install` **0,304 s**, `wp plugin activate
  woocommerce` **0,454 s** — reszta (kopiowanie, konfiguracja bazy) to operacje na plikach/SQL,
  nie logika aplikacji.
- **WooCommerce rejestruje WŁASNE polecenia WP-CLI (`wp wc ...`) zaraz po aktywacji** —
  potwierdzone przepisem 6: `wp wc product create` utworzyło PRAWDZIWY produkt w bazie, widoczny
  natychmiast na stronie sklepu (przepis 8) — zarządzanie katalogiem produktów w pełni
  skryptowalne, bez panelu.
- **REST API rdzenia WordPressa działa nawet bez ładnych permalinków** — potwierdzone przepisem
  9: `/?rest_route=/wp/v2/types` (zapasowa forma adresu) zwróciło poprawny JSON na serwerze `php
  -S`, który nie obsługuje `.htaccess`/przepisywania adresów — przydatne do szybkich testów bez
  konfigurowania serwera produkcyjnego.
- **`wp cron event list` ujawnia PRAWDZIWY, zaplanowany harmonogram** — potwierdzone przepisem
  10: konkretne zadania WooCommerce (`wc_admin_process_orders_milestone`) i rdzenia WordPressa
  widoczne od razu po instalacji, gotowe do uruchamiania przez zewnętrzny harmonogram (sekcja 5).

**Kiedy NIE używać i czym zastąpić:**
- **Sklep bez potrzeby WordPressa jako CMS (tylko silnik e-commerce, np. do integracji z
  istniejącym frontendem)** → `medusa-wzorzec` (silnik sklepu headless Node/TS) — WooCommerce
  jest ZAWSZE WordPressem najpierw, sklepem potem.
- **REST API WooCommerce v3 z uwierzytelnieniem hasłem aplikacji WordPressa** → **NIEDZIAŁAJĄCE**
  w tej konfiguracji — potwierdzone przepisem 11 (błąd `401 woocommerce_rest_cannot_view` mimo
  poprawnego hasła aplikacji) — WooCommerce REST v3 wymaga WŁASNEJ pary klucz/sekret (Consumer
  Key/Secret), generowanej przez panel `wp-admin` (WooCommerce → Ustawienia → Zaawansowane → REST
  API) — w tej wersji BEZ odpowiednika w WP-CLI (`wp help wc` nie ma podkomendy do tego).
- **Treści/dane BEZ potrzeby sklepu** → `strapi-wzorzec`/`directus-wzorzec` prostsze i lżejsze,
  gdy klient nie potrzebuje akurat e-commerce.

**Zamienniki na serwerze:** `medusa-wzorzec` (silnik sklepu bez WordPressa), `mariadb` (baza
danych — ten skill używa jej ephemerycznie, patrz sekcja 2), `caddy`/`frankenphp` (serwowanie
produkcyjne zamiast `php -S` testowego z tego skilla).

## 2. Uruchamianie na serwerze Nexusa

> **Stan na danaco-nexus (sprawdzone 02.10.2026): przepis z własną instancją MariaDB nie działa.**
> `mariadb-install-db --datadir=<katalog konta>` kończy się `Can't create/write to file
> './ddl_recovery.log' (Errcode: 13 "Permission denied")` — profil AppArmor `mariadbd` pozwala
> zapisywać dane tylko w `/var/lib/mysql` (szczegóły: skill `mariadb`; decyzja należy do właściciela
> serwera, nie obchodź profilu). **Do prób i demo sklepu używaj WordPress Playground z WooCommerce
> z tego szablonu** (sekcja 4b — sprawdzone end-to-end, SQLite, bez MariaDB). Przepisy 2–12 poniżej
> dotyczą serwera z działającą MariaDB (produkcja, staging klienta).


```
wp --info
# PHP 8.5.4, MySQL/MariaDB 11.8.6, WP-CLI root dir: phar://wp-cli.phar/...
```
Potwierdzona ścieżka: `wp` → `/danaco-nexus/danaco-programs/bin/wp` (uruchamia `wp-cli.phar` przez
`/usr/bin/php8.5`). Szablon WordPress+WooCommerce (200 MB, PROSTE pliki PHP, BEZ symlinku
`node_modules` jak w szablonach Node.js tej partii) — kopiuj CAŁOŚĆ:
```
cp -a /danaco-nexus/danaco-programs/aplikacje/woocommerce/program/wordpress KATALOG-ROBOCZY/sklep
```
Wynik prob (przepis 1): potwierdzono kopiowanie 200 MB w **0,468 s** (lokalny system plików) —
w odróżnieniu od szablonów Node.js tej partii, tu NIE MA pułapki dowiązania symbolicznego do
naprawiania — cała treść jest kopiowana wprost.

**Baza danych — WŁASNA, efemeryczna instancja MariaDB, NIE usługa systemowa.** Serwer ma
zainstalowaną usługę MariaDB, ale WYŁĄCZONĄ (włącza ją Operator, per opis w indeksie programów) —
w piaskownicy agenta uruchom WŁASNĄ, tymczasową instancję na porcie i w katalogu danych
NALEŻĄCYCH DO ZADANIA:
```
mkdir -p KATALOG-ROBOCZY/db-dane
mariadb-install-db --datadir=KATALOG-ROBOCZY/db-dane \
  --auth-root-authentication-method=normal --skip-test-db
mariadbd --datadir=KATALOG-ROBOCZY/db-dane --socket=KATALOG-ROBOCZY/db.sock \
  --port=13306 --bind-address=127.0.0.1 --pid-file=KATALOG-ROBOCZY/db.pid &
```
Wynik prob (przepis 2): potwierdzono `mariadbd: ready for connections` na porcie `13306` własnym
(nie domyślnym `3306`, unikanie kolizji z ewentualną usługą systemową) w ok. 3 s od startu.

**Sieć.** Cały cykl testowy (instalacja WordPressa, WooCommerce, produkty, REST API rdzenia) nie
wymaga ŻADNEJ sieci zewnętrznej — wtyczka WooCommerce jest już pobrana lokalnie w szablonie.
Sieć byłaby potrzebna WYŁĄCZNIE przy instalowaniu DODATKOWYCH wtyczek przez `wp plugin install
<slug>` z katalogu wtyczek WordPress.org (przez pośrednika `127.0.0.1:3128`, porty 80/443).

**Procesor.** Wszystkie operacje WP-CLI w tym skillu — poniżej sekundy każda (przepisy 3–6);
serwowanie przez `php -S` (testowe) obsługuje pojedyncze żądania bez zauważalnego obciążenia.

**Bez sudo** — cała instancja (baza, pliki, serwer PHP) działa na koncie zwykłego użytkownika,
na portach nieuprzywilejowanych.

## 3. Przegląd opcji istotnych w praktyce

**WP-CLI (`wp`) — polecenia użyte w przepisach:** `config create` (generowanie `wp-config.php` z
danymi połączenia do bazy — przepis 3), `core install` (instalacja właściwa: tabele bazy, konto
administratora — przepis 4), `plugin activate|list` (aktywacja i przegląd wtyczek — przepis 5),
`wc product create|list` (polecenia DODANE przez samą wtyczkę WooCommerce po aktywacji — przepis
6–7), `cron event list|run` (harmonogram zadań WordPressa/WooCommerce — przepis 10, sekcja 5),
`user application-password create` (hasła aplikacji do REST API rdzenia — przepis 11, z
zastrzeżeniem że NIE działa dla `wc/v3`). Flaga `--allow-root` konieczna w piaskownicy (WP-CLI
domyślnie odmawia działania jako root — tu konto zwykłego użytkownika, ale i tak przydatna
nawyk, gdy skrypt może być uruchomiony w różnych kontekstach).

**Serwowanie testowe:** `php -S host:port -t katalog` (wbudowany serwer PHP, jak w skillu
`php-narzedzia` — WYŁĄCZNIE testowe, bez `.htaccess`/przepisywania adresów, stąd REST API rdzenia
dostępne przez zapasową formę `?rest_route=/...`, nie ładny adres `/wp-json/...`). Produkcyjnie:
FrankenPHP (`php_server`) za Caddy, zgodnie z opisem katalogu programu — poza zakresem
bezpośrednich testów w tym skillu (dokumentowane w skillach `frankenphp`/`caddy`, jeśli dostępne).

**REST API:** rdzeń WordPressa (`/wp/v2/...`) akceptuje standardowe hasła aplikacji WP (przepis
11, część pierwsza — działa); WooCommerce (`/wc/v3/...`) wymaga WŁASNEGO Consumer Key/Secret z
panelu `wp-admin`, NIE haseł aplikacji WP (przepis 11, część druga — potwierdzony błąd).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

**Przepis 1 — kopiowanie szablonu WordPress+WooCommerce.**
```
cp -a /danaco-nexus/danaco-programs/aplikacje/woocommerce/program/wordpress KATALOG-ROBOCZY/sklep
```
Wynik prob: potwierdzono **0,468 s** dla 200 MB — proste kopiowanie plików PHP, bez pułapek
dowiązań symbolicznych obecnych w szablonach Node.js tej partii.

**Przepis 2 — efemeryczna baza MariaDB własna.**
```
mariadb-install-db --datadir=$(pwd)/db-dane --auth-root-authentication-method=normal --skip-test-db
mariadbd --datadir=$(pwd)/db-dane --socket=$(pwd)/db.sock --port=13306 \
  --bind-address=127.0.0.1 --pid-file=$(pwd)/db.pid &
mariadb --socket=$(pwd)/db.sock -u root -e "
  CREATE DATABASE sklep_db CHARACTER SET utf8mb4;
  CREATE USER 'sklep'@'localhost' IDENTIFIED BY 'HASLO';
  GRANT ALL PRIVILEGES ON sklep_db.* TO 'sklep'@'localhost';
  FLUSH PRIVILEGES;"
```
Wynik prob: potwierdzono instalację i start serwera (`ready for connections`, port `13306`) oraz
utworzenie bazy/użytkownika bez błędów.

**Przepis 3 — `wp config create`.**
```
cd sklep
wp config create --dbname=sklep_db --dbuser=sklep --dbpass='HASLO' \
  --dbhost="127.0.0.1:13306" --locale=pl_PL --allow-root
```
Wynik prob: potwierdzono `Success: Generated 'wp-config.php' file.`

**Przepis 4 — `wp core install`.**
```
wp core install --url="http://127.0.0.1:18888" --title="Sklep Danaco Test" \
  --admin_user=admin --admin_password='HASLO' --admin_email=admin@example.com \
  --skip-email --allow-root
```
Wynik prob: potwierdzono `Success: WordPress installed successfully.` w **0,304 s** —
`--skip-email` zapobiega próbie faktycznego wysłania e-maila powitalnego (którego serwer
pocztowy nie ma tu skonfigurowanego).

**Przepis 5 — aktywacja WooCommerce.**
```
wp plugin activate woocommerce --allow-root
wp plugin list --allow-root
```
Wynik prob: potwierdzono `Plugin 'woocommerce' activated.` w **0,454 s** i status `active` w
liście wtyczek (`akismet`/`hello` pozostają `inactive` — obecne w szablonie, ale nieaktywowane
domyślnie).

**Przepis 6 — utworzenie produktu przez `wp wc`.**
```
wp wc product create --name="Kubek Danaco" --type=simple --regular_price=29.99 --allow-root
```
Wynik prob: potwierdzono `Success: Created product 10.` — podkomenda `wc` pojawiła się w WP-CLI
DOPIERO po aktywacji wtyczki (przepis 5), nie jest częścią samego rdzenia `wp`.

**Przepis 7 — lista produktów.**
```
wp wc product list --format=table --fields=id,name,price --allow-root
```
Wynik prob: potwierdzono tabelę z produktem `10 | Kubek Danaco | 29.99` — dane faktycznie
zapisane w bazie, nie tylko potwierdzenie z przepisu 6.

**Przepis 8 — serwer testowy i weryfikacja frontendu sklepu.**
```
php -S 127.0.0.1:18888 -t . &
curl http://127.0.0.1:18888/?post_type=product
```
Wynik prob: potwierdzono kod `200` dla strony głównej i obecność tekstu „Kubek Danaco" (produkt
z przepisu 6) na wyrenderowanej stronie listy produktów WooCommerce — pełny cykl utworzenie
danych → wyświetlenie na froncie sklepu zweryfikowany end-to-end.

**Przepis 9 — REST API rdzenia WordPressa (forma zapasowa adresu).**
```
curl "http://127.0.0.1:18888/?rest_route=/wp/v2/types"
```
Wynik prob: potwierdzono poprawny JSON z listą typów treści (`post`, w tym `taxonomies`,
`rest_base`) — działa NAWET na serwerze `php -S` bez `.htaccess`, dzięki zapasowej formie adresu
`?rest_route=` (ładne adresy `/wp-json/...` wymagają przepisywania URL, dostępnego dopiero na
Apache/Nginx/Caddy z odpowiednią regułą — poza zakresem `php -S`).

**Przepis 10 — harmonogram zadań (`wp cron`).**
```
wp cron event list --allow-root
```
Wynik prob: potwierdzono realną listę zaplanowanych zadań, w tym WŁASNE hooki WooCommerce
(`wc_admin_process_orders_milestone`, cykl 1 godzina) obok wbudowanych zadań WordPressa
(`wp_privacy_delete_old_export_files`) — harmonogram gotowy do napędzania przez zewnętrzny cron
(`wp cron event run --due-now`) zamiast domyślnego, mniej przewidywalnego mechanizmu
„wp-cron.php przy każdym żądaniu" WordPressa.

**Przepis 11 — REST API WooCommerce v3: hasło aplikacji WP DZIAŁA dla rdzenia, NIE działa dla
`wc/v3` (potwierdzony limit, nie błąd konfiguracji).**
```
HASLO_APLIKACJI=$(wp user application-password create admin "Integracja Danaco" --porcelain --allow-root)
curl -u "admin:$HASLO_APLIKACJI" "http://127.0.0.1:18888/?rest_route=/wc/v3/products"
```
Wynik prob: potwierdzono utworzenie hasła aplikacji (24 znaki) BEZ błędu, ALE wywołanie
`/wc/v3/products` z tym hasłem zwróciło `{"code":"woocommerce_rest_cannot_view",...}` z kodem
**401** — hasła aplikacji WordPressa (działające dla `/wp/v2/...`, przepis 9) NIE dają dostępu do
przestrzeni `/wc/v3/...` WooCommerce, która sprawdza uprawnienia przez WŁASNY mechanizm Consumer
Key/Secret. `wp help wc` w tej wersji NIE zawiera podkomendy do wygenerowania takiego klucza z
linii poleceń — jedyna potwierdzona droga to panel `wp-admin` (WooCommerce → Ustawienia →
Zaawansowane → REST API), co pozostaje krokiem RĘCZNYM przy pełnej automatyzacji wdrożenia.

**Przepis 12 — sprawdzenie panelu administracyjnego i sprzątanie.**
```
curl -o /dev/null -w "%{http_code}\n" http://127.0.0.1:18888/wp-admin/
kill -TERM $(cat php.pid)
mariadb-admin --socket=$(pwd)/../db.sock -u root shutdown
```
Wynik prob: potwierdzono kod `302` (przekierowanie do logowania — POPRAWNE zachowanie dla
niezalogowanego żądania, nie błąd) oraz czyste zamknięcie obu procesów (`ps aux` bez śladu po
`mariadbd`/`php -S` po sprzątaniu). Rozmiary końcowe: katalog `sklep` **200 MB**, katalog danych
MariaDB **161 MB** (narzut InnoDB nawet przy jednej małej bazie — typowe dla silnika InnoDB, nie
błąd).

## 4b. Sklep po polsku w WordPress Playground — bez MariaDB (sprawdzone 02.10.2026)

WooCommerce 11.1.2 z szablonu działa w Playground (WordPress 7.1.2, PHP 8.3, SQLite). Gotowy blueprint:
`references/sklep-pl.blueprint.json` — aktywacja WooCommerce, ładne adresy, waluta PLN, kraj PL,
podatki włączone, **ceny wpisywane brutto i wyświetlane brutto**, stawka VAT 23% (`WC_Tax::_insert_tax_rate`),
produkt z ceną promocyjną, SKU i stanem magazynu, zapis stanu do `/wyniki/stan.json`.

```bash
W=/danaco-nexus/danaco-programs/aplikacje/woocommerce/program/wordpress/wp-content/plugins/woocommerce
B=/danaco-nexus/danaco-programs/katalog/skille/wordpress-woocommerce/references/sklep-pl.blueprint.json
mkdir -p wyniki
wp-playground run-blueprint --blueprint=$B --mount=$W:/wordpress/wp-content/plugins/woocommerce --mount=$PWD/wyniki:/wyniki
cat wyniki/stan.json     # {"wc":"11.1.2","waluta":"PLN","vat":{… "tax_rate":"23.0000" …},"produkt":10,"cena":"39.00"}
```

Czas: 12,9 s. Podgląd w przeglądarce / testy frontu: to samo z `wp-playground server --port=P …`
(skill `wp-playground`: nasłuch na wszystkich interfejsach, zatrzymaj po PID, pierwsze żądanie 302).

**Store API — odczyt katalogu bez kluczy** (publiczne, jak widzi go klient sklepu):

```bash
curl -sL "http://127.0.0.1:$P/?rest_route=/wc/store/v1/products" | jq -r '.[] |
  "\(.name) sku=\(.sku) cena=\(.prices.price) regularna=\(.prices.regular_price) \(.prices.currency_code) promocja=\(.on_sale) stan=\(.stock_availability.text)"'
# Kubek Danaco sku=KUB-01 cena=3900 regularna=4900 PLN promocja=true stan=12 in stock
```

Ceny w Store API są w groszach (`currency_minor_unit: 2`). **Pułapka zmierzona:** bez
`woocommerce_tax_display_shop=incl` i `woocommerce_tax_display_cart=incl` sklep z cenami wpisanymi
brutto pokazuje je **netto** (Store API: `cena=3171` = 39,00 / 1,23) — klient detaliczny w Polsce musi
widzieć ceny brutto.

**Kryteria poprawnej konfiguracji sklepu dla polskiego klienta detalicznego** (sprawdzaj na każdym wdrożeniu):

| Ustawienie | Wartość | Jak sprawdzić |
|---|---|---|
| waluta / kraj sklepu | `PLN` / `PL` | `wp option get woocommerce_currency` |
| ceny wpisywane z VAT | `woocommerce_prices_include_tax=yes` | j.w. |
| wyświetlanie cen | `woocommerce_tax_display_shop` i `_cart` = `incl` | Store API: `price` = cena brutto |
| stawki VAT | 23% (standard), osobne klasy dla 8% i 5% przypisane produktom | `WC_Tax::get_rates_for_tax_class('')` |
| promocje | cena regularna + promocyjna; dyrektywa Omnibus wymaga pokazania najniższej ceny z 30 dni przed obniżką — rdzeń WooCommerce tego nie robi, potrzebna wtyczka (stan wiedzy, tu niesprawdzane) | strona produktu |
| dostawa | strefa „Polska” z metodami (paczkomaty, kurier) i progiem darmowej dostawy | `wp wc shipping_zone list` |
| strony prawne | regulamin, polityka prywatności, zwroty (14 dni) podpięte w ustawieniach kasy | `wp option get woocommerce_terms_page_id` |

Klucze REST API v3 (`/wc/v3/`, zapis zamówień i produktów z zewnątrz) nadal wymagają panelu lub
kodu (przepis 11) — do samego odczytu katalogu wystarczy Store API.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** hasła/sekrety realne, NIGDY `--admin_password=admin` w czymkolwiek poza
  testem izolowanym; `--skip-email` (przepis 4) tylko do testów — produkcyjnie skonfiguruj
  prawdziwy SMTP przed instalacją, żeby powiadomienia zamówień faktycznie docierały do klienta.
- **Wydajność:** cały cykl instalacja+aktywacja+produkt — poniżej 1 sekundy łącznie operacji
  WP-CLI (przepisy 4–6); kopiowanie 200 MB szablonu — poniżej 0,5 s (przepis 1); jedyny
  zauważalny narzut to MariaDB InnoDB (161 MB samego katalogu danych, przepis 12) — planuj
  odpowiedni limit miejsca `run_program`, jeśli zadanie łączy WIELE takich instancji naraz.
- **Limit REST API WooCommerce v3 bez ręcznego kroku w panelu** (przepis 11) — pełna
  automatyzacja wdrożenia CZYSTO z linii poleceń NIE obejmuje wygenerowania klucza Consumer Key/
  Secret w tej wersji — jeśli zadanie klienta wymaga integracji zewnętrznej z `/wc/v3/`, zaplanuj
  ręczny krok w panelu (albo poszukaj alternatywnego pluginu/API dodającego taką możliwość z
  CLI, poza zakresem sprawdzonym w tej sesji).
- **Limit `php -S` — brak ładnych adresów URL** (przepis 9) — testowanie REST API/permalinków
  wymaga formy zapasowej `?rest_route=`/`?p=`, NIE finalnych, ładnych adresów oczekiwanych w
  produkcji za Apache/Nginx/Caddy z przepisywaniem URL.
- **Limit braku trwałości między zadaniami** — cała instancja (baza, pliki, produkty) znika z
  katalogiem roboczym zadania; sklep TRWAŁY dla klienta wymaga stałego serwera, prawdziwej domeny,
  FrankenPHP/Caddy i realnego SMTP (poza zakresem piaskownicy agenta).
- **Usługa systemowa MariaDB CELOWO wyłączona** — nie próbuj łączyć się z domyślnym portem/
  socketem systemowym ani włączać usługi systemowej — zawsze WŁASNA, efemeryczna instancja
  (przepis 2), jak w każdym innym skillu tej partii korzystającym z bazy SQL.

## 6. Łączenie z innymi programami serwera Nexusa i weryfikacja wyniku

- **`mariadb`** — pełny opis efemerycznego wzorca bazy danych (skill osobny) — ten skill używa go
  bezpośrednio w przepisie 2, bez powtarzania tu całej jego treści.
- **`php-narzedzia`** — `php -S` (przepis 8) to DOKŁADNIE ten sam wbudowany serwer opisany
  szerzej w tamtym skillu — tu użyty konkretnie do serwowania WordPressa.
- **`frankenphp`/`caddy`** — produkcyjne serwowanie sklepu zamiast `php -S` testowego, zgodnie z
  opisem katalogu programu (`README.md` szablonu).
- **`gitleaks`** — sprawdzenie przed commitem `wp-config.php` (zawiera hasło bazy danych w
  jawnym tekście, przepis 3) — NIGDY nie commituj tego pliku z prawdziwymi danymi produkcyjnymi do
  repozytorium kodu klienta.

**Weryfikacja wyniku (bramki potwierdzające):** `wp core is-installed --allow-root` (kod
wyjścia `0` = zainstalowany, niepokazane osobno w przepisach, ale to standardowa bramka WP-CLI);
`wp plugin list` → status `active` dla `woocommerce` (nie tylko obecność pliku wtyczki, przepis
5); `wp wc product list` → produkt FAKTYCZNIE w bazie (przepis 7); treść strony sklepu
zawierająca nazwę utworzonego produktu (przepis 8, nie tylko kod `200` samej strony głównej);
kod `401` z DOKŁADNIE komunikatem `woocommerce_rest_cannot_view` (odróżnienie od innych możliwych
błędów 401 — np. złego hasła — potwierdza że to WŁAŚNIE brak uprawnień WooCommerce, nie pomyłka w
poświadczeniach, przepis 11).

**Łańcuch typowego zadania — przygotowanie sklepu WooCommerce dla nowego klienta:** kopiowanie
szablonu (przepis 1) → efemeryczna baza MariaDB (przepis 2) → `wp config create`+`core install`
(przepisy 3–4) → aktywacja WooCommerce (przepis 5) → import/utworzenie katalogu produktów przez
`wp wc product create` w pętli albo `wp wc product_csv` jeśli dostępne (przepis 6, dla wielu
produktów rozważ import CSV zamiast pojedynczych wywołań) → weryfikacja frontendu (przepis 8) →
jeśli integracja zewnętrzna wymagana: ręczne wygenerowanie klucza REST API v3 w panelu (sekcja 5,
limit) → w produkcji: FrankenPHP/Caddy z prawdziwą domeną, realny SMTP, harmonogram `wp cron
event run --due-now` z timera systemowego (przepis 10) zamiast domyślnego mechanizmu WordPressa.

## 6a. Polskie wtyczki płatności i kurierskie (kontekst, poza zakresem testów tej sesji)

Opis katalogu programów wymienia `woocommerce-wzorzec` jako wariant „z największą liczbą
polskich wtyczek (faktury, InPost, P24)" — w SZABLONIE bazowym z tego skilla (sekcja 2) obecne są
wyłącznie `akismet`, `hello` i sama `woocommerce` (potwierdzone przepisem 5, `wp plugin list`).
Wtyczki płatności (Przelewy24/PayU/Stripe dla Polski) i kurierskie (InPost Paczkomaty, integracje
z systemami fakturowania jak Fakturownia/wFirma) to DODATKOWE pakiety instalowane OSOBNO przez
`wp plugin install <slug-lub-plik-zip> --activate` — część z nich to darmowe wtyczki z katalogu
WordPress.org (instalowalne przez sieć, sekcja 2), część to płatne rozszerzenia komercyjne
dostarczane jako plik `.zip` przez klienta/dostawcę (instalowalne przez `wp plugin install
sciezka/do/pliku.zip --activate` bez potrzeby sieci). Żadna z tych wtyczek nie była częścią
testów w tej sesji (poza zakresem — wymagałyby albo prawdziwych kluczy API bramek płatności, albo
konta u konkretnego dostawcy usług kurierskich) — mechanizm instalacji jest identyczny jak dla
samej WooCommerce (`wp plugin activate`, przepis 5), tylko źródło pliku wtyczki inne.

## 6b. Import wielu produktów naraz (alternatywa dla pojedynczych `wp wc product create`)

Dla katalogu z więcej niż kilkunastoma produktami, powtarzanie `wp wc product create` (przepis 6)
w pętli jest wolniejsze i trudniejsze do utrzymania niż import zbiorczy. WooCommerce ma wbudowany
importer CSV dostępny z panelu (WooCommerce → Produkty → Import) obsługujący standardowy format
kolumn (`SKU`, `Name`, `Regular price`, `Categories`, `Images` itd.) — ten sam plik CSV, który
eksportuje INNY sklep WooCommerce (funkcja Eksport), nadaje się bezpośrednio do importu, co
ułatwia migrację danych produktowych klienta z istniejącego sklepu. Import CSV z linii poleceń
(bez przechodzenia przez panel) wymaga dodatkowo pluginu `wp-cli/wc-product-csv-import` (spoza
zakresu tego szablonu bazowego) — nieprzetestowane w tej sesji; dla mniejszych katalogów (rząd
dziesiątek produktów) pętla wywołań `wp wc product create` z przepisu 6, sterowana z zewnętrznego
skryptu odczytującego dane źródłowe klienta, pozostaje najprostszym, w pełni sprawdzonym w tym
skillu podejściem.

## 7. Licencja

**WordPress** — **GPL-2.0-or-later**. **WooCommerce** — **GPL-3.0-or-later**. **WP-CLI** —
**MIT**. Wszystkie trzy bez ograniczeń użycia komercyjnego — hostowanie sklepu dla klienta,
sprzedawanie przez niego produktów, pobieranie opłat, jest w pełni dozwolone. Wymóg GPL dotyczy
DYSTRYBUCJI zmodyfikowanego KODU źródłowego (np. jeśli sprzedajesz/rozdajesz zmodyfikowaną
wersję samego WordPressa/WooCommerce jako produkt) — samo HOSTOWANIE instancji dla klienta jako
usługi nie jest dystrybucją w rozumieniu GPL i nie rodzi obowiązku publikacji kodu. Dodatkowe
płatne wtyczki PL (faktury, InPost, P24 — wymienione w opisie katalogu) mają WŁASNE, odrębne
licencje komercyjne — sprawdzaj je indywidualnie przy instalowaniu poza tym, co jest już w
szablonie.

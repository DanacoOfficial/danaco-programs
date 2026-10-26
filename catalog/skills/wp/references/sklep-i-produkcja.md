---
skill: wp
danaco-id: danaco-id-1118
program: wp
plik: references/sklep-i-produkcja.md
temat: "Konfiguracja WooCommerce dla polskiego klienta, REST API i Store API, wdrożenie produkcyjne na MariaDB i FrankenPHP, wtyczki płatności i dostaw, import produktów"
---

# Sklep WooCommerce: konfiguracja i produkcja

Kiedy czytać ten plik: przy konfiguracji sklepu dla polskiego klienta, przy integracji z systemem
zewnętrznym przez REST, przy wdrożeniu produkcyjnym na MariaDB i przy instalacji wtyczek płatności,
dostaw i faktur.

## Kryteria poprawnej konfiguracji sklepu detalicznego w Polsce

| Ustawienie | Wartość | Jak sprawdzić |
|---|---|---|
| waluta, kraj sklepu | `PLN`, `PL` | `wp option get woocommerce_currency` |
| ceny wpisywane z VAT | `woocommerce_prices_include_tax=yes` | jw. |
| wyświetlanie cen | `woocommerce_tax_display_shop` i `_cart` = `incl` | Store API: `price` = cena brutto |
| stawki VAT | 23% standardowa, osobne klasy dla 8% i 5% przypisane produktom | `wp eval 'print_r(WC_Tax::get_rates_for_tax_class(""));'` |
| promocje | cena regularna i promocyjna; dyrektywa Omnibus wymaga pokazania najniższej ceny z 30 dni przed obniżką — rdzeń WooCommerce tego nie robi, potrzebna wtyczka | strona produktu |
| dostawa | strefa „Polska” z metodami (paczkomaty, kurier) i progiem darmowej dostawy | `wp wc shipping_zone list --user=admin` |
| strony prawne | regulamin, polityka prywatności, zwroty (14 dni) podpięte w ustawieniach kasy | `wp option get woocommerce_terms_page_id` |

Klasy podatkowe 8% i 5%: `wp eval 'WC_Tax::create_tax_class("Obniżona 8%");'`, potem
`WC_Tax::_insert_tax_rate([... "tax_rate" => "8.0000", "tax_rate_class" => "obnizona-8" ...])`
i `tax_class` w produkcie (`wp wc product update ID --tax_class=obnizona-8 --user=admin`).

## REST API

- **Store API** (`/?rest_route=/wc/store/v1/products`, `/cart`) — publiczne, bez kluczy, jak widzi sklep
  klient; ceny w groszach (`currency_minor_unit: 2`).
- **REST v3** (`/wc/v3/…`, zapis produktów i zamówień z zewnątrz) — wymaga Consumer Key i Secret
  z panelu (WooCommerce → Ustawienia → Zaawansowane → REST API) albo kodu; hasło aplikacji
  WordPressa (`wp user application-password create admin "Integracja" --porcelain`) działa dla
  `/wp/v2/…`, a dla `/wc/v3/…` daje 401 `woocommerce_rest_cannot_view`.
- Bez reguł przepisywania adresów (serwer testowy) używaj formy `?rest_route=/…` zamiast `/wp-json/…`.

## Produkcja

1. Baza MariaDB klienta: `wp config create --dbname=… --dbuser=… --dbpass=… --dbhost=… --locale=pl_PL`;
   hasło bazy z pliku sekretów, `wp-config.php` nigdy w repozytorium (kontrola `gitleaks`).
2. Serwowanie: FrankenPHP w trybie klasycznym (WordPress nie jest gotowy na tryb worker) za głównym
   Caddy; ładne adresy (`wp rewrite structure '/%postname%/'`) działają z `php_server` FrankenPHP.
3. Poczta: prawdziwy SMTP przed uruchomieniem sprzedaży — inaczej powiadomienia o zamówieniach nie
   dochodzą (`--skip-email` tylko w próbach).
4. Harmonogram: `define('DISABLE_WP_CRON', true)` i timer systemowy z `wp cron event run --due-now`
   zamiast wp-cron przy żądaniach odwiedzających.
5. Przed zmianą adresu domeny: `wp search-replace 'http://stary' 'https://nowy' --dry-run`, potem bez
   `--dry-run`.

## Wtyczki płatności, dostaw i faktur

Szablon ma tylko `akismet`, `hello` i `woocommerce`. Wtyczki płatności (Przelewy24, PayU, Stripe),
dostaw (InPost Paczkomaty) i faktur (Fakturownia, wFirma) instaluje się osobno:
`wp plugin install SLUG --activate` (z wordpress.org, sieć) albo `wp plugin install plik.zip --activate`
(pakiet od dostawcy). Ich konfiguracja wymaga kluczy u dostawcy usługi — klucze w pliku sekretów,
w WordPressie przez `wp option update` albo panel.

## Import wielu produktów

Kilkadziesiąt produktów: pętla `wp wc product create … --porcelain` sterowana skryptem czytającym
dane klienta. Większy katalog: importer CSV WooCommerce w panelu (Produkty → Import, kolumny `SKU`,
`Name`, `Regular price`, `Categories`, `Images`) — ten sam format eksportuje inny sklep WooCommerce,
więc migracja produktów między sklepami nie wymaga przeróbek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wp` · danaco-id-1118 · plik `references/sklep-i-produkcja.md`

---
name: wp
description: "Instaluje i obsługuje WordPress oraz WooCommerce z wiersza poleceń (WP-CLI 2.12 na PHP 8.5): instalacja z szablonu serwera z polskim rdzeniem i WooCommerce, wtyczki, opcje, użytkownicy, treści, produkty i zamówienia (wp wc), harmonogram cron, eval kodu WordPressa. Na tym serwerze WordPress działa na SQLite bez MariaDB (skrypt paczki), serwowany przez FrankenPHP. Używaj zawsze, gdy zadanie brzmi: postaw WordPress albo sklep WooCommerce, dodaj produkty, skonfiguruj sklep dla Polski (PLN, VAT, ceny brutto), masowe zmiany w WordPressie, WP-CLI, także gdy użytkownik nie wymienia wp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run; pierwsze użycie skryptu SQLite pobiera wtyczkę z wordpress.org"
metadata:
  danaco-id: danaco-id-1118
  program: wp
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "2.12.0"
---

# wp — WordPress i WooCommerce przez WP-CLI

`wp` to WP-CLI 2.12.0 (`wp-cli.phar` na `/usr/bin/php8.5`, pamięć podręczna w
`/danaco-nexus/danaco-cache/packages/wp-cli`). Szablon `aplikacje/woocommerce/program/wordpress` to gotowy
rdzeń WordPress 7.1.2 po polsku z pobraną, nieaktywną wtyczką WooCommerce i bez `wp-config.php` —
stan „gotowe do postawienia”. Całą resztę (konfiguracja, instalacja, wtyczki, produkty) robi WP-CLI,
bez kreatora w przeglądarce.

**Baza danych na tym serwerze:** usługa MariaDB jest wyłączona, a własna instancja w katalogu
konta nie wystartuje (AppArmor `mariadbd` dopuszcza dane tylko w `/var/lib/mysql`). Do pracy, prób
i demo używaj WordPressa na SQLite: `scripts/sklep-sqlite.sh` dokłada wtyczkę
`sqlite-database-integration` z plikiem `wp-content/db.php` i wtedy działa całe WP-CLI, także
`wp wc`. Produkcja klienta na MariaDB: te same polecenia z prawdziwym `wp config create`.

Typowa kolejność pracy: kopia szablonu i instalacja (skrypt), aktywacja WooCommerce, ustawienia
sklepu dla Polski, produkty i strony prawne, sprawdzenie strony i Store API przez serwer FrankenPHP,
dopiero potem przeniesienie na serwer klienta. Każdą zmianę opcji można cofnąć tym samym poleceniem
`wp option update`, więc przed zmianą zapisz poprzednią wartość (`wp option get`).

## Kiedy wp, a kiedy inny program

- **wp** — instalacja i obsługa WordPressa i WooCommerce na plikach strony: wtyczki, opcje, treści,
  produkty, migracje adresów, cron, kopia opcji przed zmianą.
- **wp-playground** — jednorazowy podgląd w PHP-WASM z blueprintu, test zgodności wersji PHP.
- **frankenphp** — serwowanie zainstalowanego WordPressa (tryb klasyczny, nie worker).
- Sklep bez WordPressa — silnik headless, nie WooCommerce.

## Zasady pracy

1. **Uruchamiaj z katalogu strony albo z `--path=KATALOG`.** Bez instalacji WordPressa w katalogu
   większość poleceń kończy się błędem `This does not seem to be a WordPress installation`.
2. **Nie dodawaj `--allow-root` pod koncie `danaco-official`** — potrzebne tylko przy pracy jako root.
3. **Hasło administratora generuj i trzymaj w pliku 600** (skrypt zapisuje `<katalog>.haslo`), nigdy
   `--admin_password=admin` ani hasło na ekranie; `--skip-email` tylko w próbach.
4. **Polecenia `wp wc …` istnieją dopiero po aktywacji WooCommerce** i wymagają `--user=admin`
   (uprawnienia REST).
5. **Sklep dla polskiego klienta detalicznego:** PLN, kraj PL, ceny wpisywane brutto i pokazywane
   brutto, VAT 23% (`scripts/sklep-pl.sh`). Bez `woocommerce_tax_display_shop=incl` sklep pokazuje
   ceny netto (Store API: 2032 zamiast 2499 groszy przy cenie 24,99 zł).
6. **REST API WooCommerce v3 (`/wc/v3/`) wymaga kluczy Consumer Key i Secret z panelu** — hasło
   aplikacji WordPressa daje 401 `woocommerce_rest_cannot_view`. Do odczytu katalogu wystarczy
   publiczne Store API (`/?rest_route=/wc/store/v1/products`, ceny w groszach).
7. **Adres strony w `home` i `siteurl`** musi odpowiadać adresowi serwera, inaczej strona
   przekierowuje na stary adres (`wp option update home …`, przy migracji `wp search-replace`).

## Przepisy

Szablon serwera: wersja rdzenia, WP-CLI i informacja o środowisku bez instalacji:

```bash przepis
wp --version
wp core version --path=/danaco-nexus/danaco-programs/applications/woocommerce/program/wordpress
wp --info | grep -o 'PHP version:.*8\.5' | tr -s '\t ' ' '
wp plugin list > /dev/null 2>&1 || echo "poza instalacją: kod $?"
# oczekiwane: WP-CLI 2.12.0
# oczekiwane: 7.1.2
# oczekiwane: PHP version: 8.5
# oczekiwane: poza instalacją: kod 1
```

WordPress na SQLite z szablonu, WooCommerce, produkt i ustawienia dla Polski:

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/sklep-sqlite.sh" sklep > /dev/null && cd sklep
stat -c '%a' ../sklep.haslo
wp plugin activate woocommerce --quiet && wp plugin list --name=woocommerce --field=status
bash "$SKILL_DIR/scripts/sklep-pl.sh"
wp wc product create --name="Kubek Danaco" --type=simple --regular_price=29.99 --sale_price=24.99 --user=admin --porcelain > /dev/null
wp wc product list --fields=name,price,regular_price --format=csv --user=admin | tail -1
# oczekiwane: 600
# oczekiwane: active
# oczekiwane: sklep PL: waluta PLN, VAT 23%
# oczekiwane: "Kubek Danaco",24.99,29.99
```

Sklep serwowany przez FrankenPHP: strona produktów, Store API z ceną brutto w groszach:

```bash przepis
# limit: 300
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
bash "$SKILL_DIR/scripts/sklep-sqlite.sh" sklep "http://127.0.0.1:$P" > /dev/null && cd sklep
wp plugin activate woocommerce --quiet && bash "$SKILL_DIR/scripts/sklep-pl.sh" > /dev/null
wp wc product create --name="Kubek Danaco" --regular_price=29.99 --sale_price=24.99 --user=admin --porcelain > /dev/null
frankenphp php-server --listen "127.0.0.1:$P" --root . > ../serwer.log 2>&1 & SRV=$!
trap 'kill $SRV' EXIT; sleep 2
curl -sL "http://127.0.0.1:$P/?post_type=product" > produkty.html && grep -m1 -o 'Kubek Danaco' produkty.html
curl -s "http://127.0.0.1:$P/?rest_route=/wc/store/v1/products" | python3 -c "import json, sys; p=json.load(sys.stdin)[0]['prices']; print(p['price'], p['regular_price'], p['currency_code'])"
# oczekiwane: Kubek Danaco
# oczekiwane: 2499 2999 PLN
```

## Polecenia na co dzień

| Polecenie | Działanie |
|---|---|
| `wp core version\|is-installed\|update`, `wp core download --locale=pl_PL` | rdzeń |
| `wp config create … [--skip-check]`, `wp config get` | `wp-config.php` |
| `wp plugin install\|activate\|deactivate\|list`, `wp theme …` | wtyczki i motywy (instalacja z sieci albo pliku `.zip`) |
| `wp option get\|update`, `wp search-replace stary nowy --dry-run` | opcje, migracja adresów |
| `wp post\|user\|term …` | treści i użytkownicy |
| `wp wc product\|order\|customer\|shipping_zone … --user=admin` | WooCommerce |
| `wp cron event list`, `wp cron event run --due-now` | harmonogram (z zewnętrznego timera zamiast wp-cron przy żądaniach) |
| `wp eval 'kod PHP'` | kod w załadowanym WordPressie |

Konfiguracja sklepu, produkcja, REST API i wtyczki polskich płatności i dostaw:
`references/sklep-i-produkcja.md`.

## Weryfikacja wyniku

`wp core is-installed` z kodem 0, `wp plugin list` ze statusem `active`, produkty w `wp wc product
list`, strona sklepu z nazwą produktu, Store API z ceną brutto w PLN, `home` i `siteurl` zgodne
z adresem, serwer zatrzymany po próbie, hasło tylko w pliku 600.

## Pliki paczki

- `scripts/sklep-sqlite.sh <katalog> [adres]` — WordPress z szablonu na SQLite z losowym hasłem
  administratora w pliku 600; użyj do każdej instalacji na tym serwerze bez MariaDB.
- `scripts/sklep-pl.sh` — ustawienia WooCommerce dla polskiego sklepu (PLN, brutto, VAT 23%);
  uruchamiaj w katalogu strony po aktywacji WooCommerce.
- `references/sklep-i-produkcja.md` — czytaj przy konfiguracji sklepu dla klienta (VAT, dostawy,
  strony prawne), integracji REST, wdrożeniu produkcyjnym na MariaDB i instalacji wtyczek płatności.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wp` · danaco-id-1118 · plik `SKILL.md`

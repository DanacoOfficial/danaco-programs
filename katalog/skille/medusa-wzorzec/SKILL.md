---
name: medusa-wzorzec
description: "Szablon gotowej instancji Medusa 2 — silnik sklepu internetowego (Node/TypeScript): produkty, warianty i ceny wielowalutowe, koszyk, zamówienia, promocje, regiony, podatki, zwroty, panel administracyjny React, pełne REST Admin/Store API. Sięgaj po ten skill, gdy klient potrzebuje silnika e-commerce HEADLESS (bez narzuconego frontendu, np. pod własny sklep Next.js/Astro) zamiast WordPress+WooCommerce albo płatnego SaaS (Shopify). Katalog `/danaco-nexus/danaco-programs/aplikacje/medusa/program` to READ-ONLY szablon `medusa-starter-default` — wdrożenie wymaga skopiowania, własnej bazy PostgreSQL (Redis OPCJONALNY — bez niego Medusa używa zastępczego mechanizmu w pamięci) i budowy przez własne narzędzie `medusa build`."
license: Medusa — licencja MIT, bez ograniczeń użycia komercyjnego.
---

# medusa-wzorzec — silnik sklepu headless Medusa 2.18

## 1. Co to jest i kiedy sięgać

`/danaco-nexus/danaco-programs/aplikacje/medusa/program` — szablon `medusa-starter-default` (Medusa 2.18.0):
backend Node/TypeScript + panel administracyjny React + Admin API i Store API. **Witryny sklepu nie
ma** — frontend (Next.js, Astro) to osobny projekt, który rozmawia ze Store API.

**Kiedy nie:** gotowy sklep z motywem bez programowania → `wordpress-woocommerce`; CMS treści →
`strapi-wzorzec`/`directus-wzorzec`; kilka produktów i przycisk „kup” → link płatności operatora,
nie silnik sklepu.

## 2. Uruchomienie instancji próbnej (sprawdzone 02.10.2026)

```bash
W=$TMPDIR/medusa; mkdir -p $W && cd $W
cp -r /danaco-nexus/danaco-programs/aplikacje/medusa/program projekt && cd projekt          # 4,2 MB
rm -f node_modules && ln -s /danaco-nexus/danaco-programs/aplikacje/medusa/srodowisko/node_modules node_modules
initdb -D $W/pg -U postgres --auth=trust
pg_ctl -D $W/pg -o "-p PORT_PG -k $W -h 127.0.0.1" -l $W/pg.log start
umask 077; python3 -c "import secrets;print(secrets.token_urlsafe(14))" > ../adminhaslo
cat > .env <<EOF
STORE_CORS=http://localhost:8000
ADMIN_CORS=http://127.0.0.1:PORT
AUTH_CORS=http://127.0.0.1:PORT
JWT_SECRET=$(node -e "console.log(require('crypto').randomBytes(24).toString('hex'))")
COOKIE_SECRET=$(node -e "console.log(require('crypto').randomBytes(24).toString('hex'))")
DATABASE_URL=postgres://postgres@127.0.0.1:PORT_PG/medusa_db
DB_NAME=medusa_db
PORT=PORT
EOF
export PATH=/danaco-nexus/danaco-programs/kod/node/bin:$PATH
npx medusa db:setup --db medusa_db                    # 4,2 s: baza + migracje
npx medusa user -e admin@example.com -p "$(< ../adminhaslo)"
nice -n 15 timeout 500 npm run build                  # backend 5,9 s + panel 23,3 s
cp .env .medusa/server/.env
ln -s /danaco-nexus/danaco-programs/aplikacje/medusa/srodowisko/node_modules .medusa/server/node_modules
cd .medusa/server
NODE_ENV=production nohup node /danaco-nexus/danaco-programs/aplikacje/medusa/srodowisko/node_modules/@medusajs/cli/cli.js start > ../../../start.log 2>&1 &
echo $! > ../../../medusa.pid
curl -s http://127.0.0.1:PORT/health                  # OK (zwykły tekst)
```
Decyzje i pułapki:
- `.medusa/server/` to samodzielne wyjście builda — potrzebuje **własnego** `node_modules`
  (dowiązanie) i `.env`.
- Start przez `node …/cli.js start`, nie `npx medusa start`: `npx` uruchamia dziecko i `kill $!`
  zostawia żywy serwer. Z `node` jeden PID (sprawdzone: brak procesów potomnych), `kill
  $(cat medusa.pid)` zamyka port.
- `JWT_SECRET`/`COOKIE_SECRET` w szablonie to `supersecret` — zawsze nowe.
- Bez `REDIS_URL` Medusa działa (`fake redis`, `in-memory` locking, `Local Event Bus … not
  recommended for production`) — na produkcji Valkey/Redis (`valkey`), inaczej zdarzenia i blokady
  nie działają między procesami.

## 3. Konfiguracja sklepu dla Polski — wiedza, która decyduje o poprawnych cenach

Świeża instalacja: 0 regionów, kanał `Default Sales Channel`, klucz `Default Publishable API Key`.
Zależności obiektów: **region** (waluta, kraje, podatki) ← ceny liczone w kontekście regionu;
**kanał sprzedaży** ← produkty do niego przypisane; **klucz publikowalny** (`pk_…`) ← kanały, które
widzi frontend; **tax region** (kraj + stawka); **preferencja ceny** (czy kwota zawiera VAT).

### Pułapka cen brutto/netto (sprawdzone 02.10.2026)
Region `{"currency_code":"pln","is_tax_inclusive":true}` i produkt z ceną 499,99 PLN. Wynik Store API
(z `country_code=pl`): `calculated_amount_with_tax: 614.9877`, koszyk 2 szt.: `total 1229.9754`,
`tax_total 229.9954` — cena została potraktowana jako **netto** i doliczono 23 %, mimo
`is_tax_inclusive` regionu. Powód: cena była zapisana dla waluty (bez reguły regionu), a dla
`currency_code=pln` nie było preferencji (istniała tylko `eur: false`). Naprawa:
```
POST /admin/price-preferences {"attribute":"currency_code","value":"pln","is_tax_inclusive":true}
```
Po niej: `calculated_amount_with_tax: 499.99`, `without_tax: 406.4959…`, koszyk `total 999.98`,
`subtotal 812.9918…`, `tax_total 186.9881…`. **W sklepie B2C w Polsce ceny są brutto — preferencję
dla PLN ustaw zawsze, zanim dodasz pierwszy produkt**, i sprawdź koszyk testowy.

### Inne fakty (sprawdzone)
- Kwoty to liczby dziesiętne w walucie (`499.99`), **nie grosze**; sumy nie są zaokrąglane
  (`186.98813008130082`) — frontend i faktury zaokrąglają do 2 miejsc (`Intl.NumberFormat('pl-PL',
  {style:'currency',currency:'PLN'})`).
- Store API bez klucza → 400 `Publishable API key required in the request header:
  x-publishable-api-key`; bez `region_id` → 400 `Missing required pricing context … region_id`.
- Klucz publikowalny widzi tylko produkty z kanałów, do których go przypięto (domyślny klucz nie
  widział produktów kanału „Sklep internetowy PL” — pusta lista, bez błędu). Produkt utworzony bez
  `sales_channels` nie pojawia się w żadnym sklepie.
- `handle` generowany z tytułu zachowuje polskie znaki: „Krzesło dębowe” → `krzesło-dębowe` (adres
  URL z diakrytykami, kodowany procentowo). Podawaj `handle` jawnie w ASCII (`krzeslo-debowe`).

### Przepis A — konfiguracja PL przez Admin API (sprawdzona kolejność)
| Krok | Wywołanie | Wynik |
|---|---|---|
| token | `POST /auth/user/emailpass {email,password}` | `token` (JWT) |
| region | `POST /admin/regions {"name":"Polska","currency_code":"pln","countries":["pl"],"automatic_taxes":true,"is_tax_inclusive":true}` | 200 |
| VAT | `POST /admin/tax-regions {"country_code":"pl","provider_id":"tp_system","default_tax_rate":{"name":"VAT 23%","rate":23,"code":"VAT23"}}` | 200 |
| ceny brutto | `POST /admin/price-preferences {"attribute":"currency_code","value":"pln","is_tax_inclusive":true}` | 200 |
| kanał | `POST /admin/sales-channels {"name":"Sklep internetowy PL"}` | 200 |
| klucz frontu | `POST /admin/api-keys {"title":"Frontend sklepu","type":"publishable"}` → `POST /admin/api-keys/{id}/sales-channels {"add":[KANAŁ]}` | `token` `pk_…` |
| produkt | `POST /admin/products {"title":…,"handle":"krzeslo-debowe","status":"published","sales_channels":[{"id":KANAŁ}],"options":[{"title":"Rozmiar","values":["Standard"]}],"variants":[{"title":"Standard","sku":"KRZ-DAB-01","options":{"Rozmiar":"Standard"},"manage_inventory":false,"prices":[{"currency_code":"pln","amount":499.99}]}]}` | 200 |
| test sklepu | `GET /store/products?region_id=…&country_code=pl&fields=title,*variants.calculated_price` z `x-publishable-api-key` | ceny |
| test koszyka | `POST /store/carts {region_id, sales_channel_id}` → `POST /store/carts/{id}/line-items {variant_id, quantity}` | `total`, `tax_total` |
Ze stanami magazynowymi (`manage_inventory: true`) potrzebne są jeszcze lokalizacja magazynu
(`/admin/stock-locations`) połączona z kanałem i poziomy zapasów; z wysyłką — profil, strefa i opcje
wysyłki (fulfillment). Szablon ma skrypt `npm run seed` (`src/scripts/seed.ts`) tworzący przykładowy
komplet (region europejski, EUR) — to dobra ściąga struktury, ale nie konfiguracja dla Polski.

## 4. Kontrola jakości przed oddaniem

1. Koszyk testowy: cena brutto produktu × ilość = `total` (do grosza po zaokrągleniu), `tax_total`
   = brutto × 23/123.
2. Każdy opublikowany produkt widoczny przez klucz frontu (lista Store API = lista w panelu).
3. `handle` wszystkich produktów w ASCII, SKU unikalne.
4. Store API bez klucza → 400; Admin API bez tokenu → 401.
5. `.env` produkcyjny: własne sekrety, `STORE_CORS`/`ADMIN_CORS` = prawdziwe domeny, `REDIS_URL`.
6. Sprzątanie: `kill $(cat medusa.pid)`, `pg_ctl … stop -m fast`, porty wolne (`ss -ltn`), `rm -r $W`.

## 5. Produkcja (rola Operatora)

PostgreSQL trwały (`postgresql-rozszerzenia`), Valkey, `npm run build` w CI, start z
`.medusa/server`, `caddy` z HTTPS przed panelem (`/app`) i API, osobna domena frontendu w
`STORE_CORS`. Płatności (moduł dostawcy, np. Stripe/PayU) i wysyłka — moduły Medusy wymagające
kluczy klienta; klucze w zmiennych środowiskowych, nigdy w repozytorium.

## 6. Licencja

Medusa — MIT, bez ograniczeń komercyjnych.

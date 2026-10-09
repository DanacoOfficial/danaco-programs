---
name: directus-wzorzec
description: Szablon gotowej instancji Directus 12 — panel danych na dowolną bazę SQL (PostgreSQL w produkcji, SQLite do testów), z automatycznym REST/GraphQL API dla każdej tabeli, przepływami (automatyzacje bez kodu) i zarządzaniem plikami. Sięgaj po ten skill, gdy trzeba przygotować/przetestować dla klienta panel administracyjny NAD ISTNIEJĄCĄ LUB nową bazą danych, z gotowym API bez pisania backendu. Katalog `/danaco-nexus/danaco-programs/aplikacje/directus/program` to READ-ONLY szablon — wdrożenie zaczyna się od skopiowania go do własnego katalogu, PLUS (krytyczne, patrz sekcja 2) od użycia Node.js w wersji zgodnej z natywnym modułem `isolated-vm`, inaczej Directus w ogóle się nie uruchomi.
license: Directus 12 — MSCL-1.0-GPL (Monospace Sustainable Core License) — wolno używać wewnętrznie i wdrażać/hostować dla klienta w ramach usług; zakaz „Competing Use” (odsprzedaż Directusa jako konkurencyjnej usługi) i obchodzenia funkcji za kluczem licencyjnym; po 4 latach od wydania danej wersji dodatkowo GPL-3.0 — patrz sekcja 9.
---

# directus-wzorzec — szablon instancji Directus 12.4.1

## 1. Co to jest i kiedy sięgać

Directus to warstwa nad bazą SQL: każda tabela dostaje REST i GraphQL API, panel do edycji,
uprawnienia, przepływy (Flows) i pliki. Jest **zorientowany na bazę** — tabele są prawdziwymi
tabelami SQL, które da się czytać bez Directusa, a istniejącą bazę klienta można „podpiąć” bez
przebudowy schematu (przepis E).

**Kiedy Directus, a kiedy nie:**
- Panel nad **istniejącą bazą** klienta, back-office, katalog produktów, CRM „na już” → Directus.
- Redakcja treści z gotowym workflow wpisów i SEO → `strapi-wzorzec`.
- Złożona logika domenowa (rozliczenia, reguły biznesowe) → własny backend (skill `kodowanie`),
  Directus najwyżej jako panel podglądu.
- Potrzebne uprawnienia do **pojedynczych pól lub wierszy** (np. handlowiec widzi tylko swoich
  klientów) → w wersji bez klucza licencyjnego **niedostępne** (sekcja 5) — rozważ inne narzędzie
  albo osobne kolekcje.

## 2. Uruchomienie (sprawdzone 01.10.2026)

Systemowy `node` to v26 (`NODE_MODULE_VERSION 147`), a `isolated-vm` w `srodowisko/node_modules`
jest skompilowany dla Node 22 (`127`) — systemowym node Directus pada od razu. Node 22 z `mise`:
```bash
W=$TMPDIR/directus; mkdir -p $W; cd $W
export MISE_DATA_DIR=$W/mise-dane MISE_CONFIG_DIR=$W/mise-config MISE_CACHE_DIR=$W/mise-cache MISE_STATE_DIR=$W/mise-stan
mise install node@22                     # 1,3 s, v22.23.3
NODE22=$(mise where node@22)/bin/node
cp -r /danaco-nexus/danaco-programs/aplikacje/directus/program projekt && cd projekt
rm -f node_modules && ln -s /danaco-nexus/danaco-programs/aplikacje/directus/srodowisko/node_modules node_modules
mkdir -p uploads extensions              # bez nich ostrzeżenia „not read/writeable”
umask 077
$NODE22 -e "console.log(require('crypto').randomBytes(12).toString('base64url'))" > ../haslo.txt
cat > .env <<EOF
KEY=$($NODE22 -e "console.log(require('crypto').randomUUID())")
SECRET=$($NODE22 -e "console.log(require('crypto').randomBytes(32).toString('hex'))")
DB_CLIENT=sqlite3
DB_FILENAME=$(pwd)/dane.db
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=$(cat ../haslo.txt)
HOST=127.0.0.1
PORT=PORT_Z_PULI
PUBLIC_URL=http://127.0.0.1:PORT_Z_PULI
TELEMETRY=false
EOF
$NODE22 ./node_modules/.bin/directus bootstrap          # 2,6 s: migracje + rola i konto admina
nohup $NODE22 ./node_modules/.bin/directus start > directus.log 2>&1 & echo $! > directus.pid
curl -s http://127.0.0.1:PORT_Z_PULI/server/ping       # pong
```
- `HOST=127.0.0.1` — bez tego serwer słucha na `0.0.0.0`.
- Hasło admina tylko w pliku `0600`, nigdy na ekranie ani w skrypcie.
- `ADMIN_EMAIL` z domeną `.invalid` jest odrzucany (`Value has to be a valid email address`);
  `example.com` przechodzi.
- Nieszkodliwe w logu: `EACCES … node_modules/.directus/app-extensions/_virtual_entry.js`
  (współdzielone `node_modules` tylko do odczytu; dotyczy tylko rozszerzeń panelu — własne
  rozszerzenia wymagałyby własnej kopii `node_modules`, 683 MB), `Spatialite isn't installed`.
- Zatrzymanie: `kill $(cat directus.pid)`; sprawdź `ss -ltn | /usr/bin/grep PORT`.
- Zdrowie: `GET /server/ping` (publiczne, `pong`). `GET /server/health` zwraca 403 nawet
  administratorowi w domyślnej konfiguracji — nie używaj go jako bramki.

## 3. Modelowanie danych — wiedza, która decyduje o jakości

### Zasady
1. **Zawsze podawaj `meta`** (choćby `{}`) przy `POST /collections` i przy każdym polu. Sprawdzone:
   kolekcja `zamowienia` i pola utworzone bez `meta` **nie trafiły do `schema snapshot`**
   (20 zamiast 25 wpisów kolekcji/pól), a `schema apply` na czystej bazie skończył się
   `ERROR: Failed to create field "zamowienia.status" … reading 'fields'`. Po dopisaniu `meta`
   (`PATCH /collections/…`, `PATCH /fields/…`) snapshot przeniósł wszystko: `Snapshot applied
   successfully`.
2. **Ograniczenia w bazie, nie tylko w panelu**: `schema.is_nullable: false` + `meta.required: true`,
   `schema.is_unique: true`, `max_length`. Directus odpowiada wtedy czytelnym błędem:
   `RECORD_NOT_UNIQUE` (`Value "1234567890" for field "nip" … has to be unique.`) i
   `FAILED_VALIDATION` (`Value is required.`) — sprawdzone.
3. **Pieniądze**: typ `decimal` na **SQLite** zamienia się w `float` (sprawdzone: kolumna `kwota
   float`, API zwraca `120.5`). Na produkcji PostgreSQL (`numeric(10,2)`), a jeśli SQLite — kwoty
   w groszach jako `integer`.
4. **Relacje** budujesz w dwóch krokach: pole (`type: integer`, `meta.special: ["m2o"]`) + `POST
   /relations`; strona odwrotna (O2M) to pole `alias` z `special: ["o2m"]`. Ustal `on_delete`
   (`SET NULL` / `CASCADE` / `NO ACTION`) świadomie — domyślnie usunięcie klienta może zostawić
   zamówienia-sieroty albo je skasować.
5. **Nazwy**: kolekcje i pola małymi literami, `snake_case`, bez polskich znaków (to nazwy tabel
   i kolumn SQL); polskie etykiety w `meta.translations`/`meta.note`.
6. Listy wartości (`status`) jako `select-dropdown` z `choices` **i** `default_value` w schemacie.

### Przepis A — kolekcje z relacją (sprawdzone)
```python
req('POST','/collections',{'collection':'klienci','schema':{},'meta':{'icon':'person'},'fields':[
  {'field':'id','type':'integer','schema':{'is_primary_key':True,'has_auto_increment':True},'meta':{'hidden':True}},
  {'field':'nazwa','type':'string','schema':{'is_nullable':False},'meta':{'required':True}},
  {'field':'nip','type':'string','schema':{'max_length':10,'is_unique':True},'meta':{}}]})
req('POST','/collections',{'collection':'zamowienia','schema':{},'meta':{'icon':'shopping_cart'},'fields':[
  {'field':'id','type':'integer','schema':{'is_primary_key':True,'has_auto_increment':True},'meta':{}},
  {'field':'kwota','type':'integer','meta':{'note':'w groszach'}},
  {'field':'status','type':'string','schema':{'default_value':'nowe'},
   'meta':{'interface':'select-dropdown','options':{'choices':[{'text':'Nowe','value':'nowe'},{'text':'Opłacone','value':'oplacone'}]}}},
  {'field':'klient','type':'integer','meta':{'interface':'select-dropdown-m2o','special':['m2o']}}]})
req('POST','/relations',{'collection':'zamowienia','field':'klient','related_collection':'klienci',
  'schema':{'on_delete':'SET NULL'},'meta':{'one_field':'zamowienia'}})
req('POST','/fields/klienci',{'field':'zamowienia','type':'alias','meta':{'special':['o2m'],'interface':'list-o2m'}})
```
(`req(metoda, ścieżka, ciało)` — cienka funkcja `urllib` z nagłówkiem `Authorization: Bearer`.)
`POST /collections` zwraca dosłowny `CREATE TABLE …` — dowód, że tabela powstała w bazie.

## 4. Zapytania — jak klient/front ma czytać dane

Sprawdzone na danych z przepisu A:
```
GET /items/zamowienia?filter[kwota][_gt]=50&fields=id,kwota,klient.nazwa&sort=-kwota
  → [{"id":1,"kwota":120.5,"klient":{"nazwa":"Alfa"}}, {"id":2,"kwota":80,…}]
GET /items/zamowienia?aggregate[sum]=kwota&groupBy[]=status
  → [{"status":"nowe","sum":{"kwota":90.1}}, {"status":"oplacone","sum":{"kwota":120.5}}]
GET /items/klienci?fields=nazwa,zamowienia.kwota&filter[miasto][_eq]=Łódź   (URL-encoded)
  → [{"nazwa":"Alfa","zamowienia":[{"kwota":120.5},{"kwota":80}]}]
POST /graphql  {"query":"{ zamowienia(sort:[\"-kwota\"], limit:2){ kwota klient{ nazwa } } }"}
```
Kryteria dobrego zapytania:
- **Zawsze `fields=`** — domyślnie przychodzą wszystkie pola (także te, których front nie
  potrzebuje, np. NIP).
- **Paginacja**: `queryLimit.default` = **100** (z `/server/info`) — bez `limit`/`page` dostajesz
  pierwsze 100 rekordów bez ostrzeżenia. Do eksportu `limit=-1` tylko po stronie serwera.
- Filtry przez API (`_eq`, `_in`, `_contains`, `_between`, `_null`), nie po pobraniu wszystkiego.
- Login daje token JWT ważny **900 000 ms (15 min)** + `refresh_token` — skrypt działający dłużej
  musi odświeżać (`POST /auth/refresh`) albo użyć tokenu statycznego (sekcja 5).

## 5. Uprawnienia (Directus 11+: polityki) i ograniczenie licencyjne

Model: **polityka** (`/policies`) zawiera **uprawnienia** (`/permissions`: kolekcja + akcja
`create/read/update/delete` + pola + filtr wierszy), politykę przypisuje się roli, użytkownikowi
albo dostępowi publicznemu (`POST /access {"role": null, "policy": ID}`).

**Ograniczenie zmierzone 01.10.2026 (instancja bez klucza licencyjnego):**
- uprawnienie z `fields: ["*"]` i bez filtra — **działa** (200);
- `fields: ["nazwa","miasto"]` albo dowolny filtr `permissions` → **403
  `custom_permission_rules_enabled is a restricted resource.`** (`RESOURCE_RESTRICTED`).

Konsekwencja: bez licencji uprawnienie obejmuje **całą kolekcję, wszystkie pola, wszystkie
wiersze**. Sprawdzone: publiczny odczyt `klienci` ujawnił też `nip`. Projektuj kolekcje pod ten
podział: dane publiczne w osobnej kolekcji (np. `oferta_publiczna`), dane wrażliwe w osobnej,
której publicznie nie udostępniasz. Nie obchodź ograniczenia — licencja zakazuje obchodzenia klucza.

### Przepis B — publiczny odczyt i token integracji (sprawdzone)
```python
pol = req('POST','/policies',{'name':'Odczyt oferty','app_access':False,'admin_access':False})['data']['id']
req('POST','/permissions',{'policy':pol,'collection':'oferta_publiczna','action':'read','fields':['*']})
req('POST','/access',{'role':None,'policy':pol})                       # dostęp publiczny
uid = req('POST','/users',{'email':'integracja@example.com',
          'policies':{'create':[{'policy':pol}]}})['data']['id']
req('PATCH','/users/'+uid,{'token': secrets.token_urlsafe(24)})        # token statyczny
```
Wynik: anonimowy `GET /items/<kolekcja>` 403 → 200 po przypisaniu polityki; token statyczny
użytkownika integracji czyta tylko kolekcje z jego polityki (inne → 403). Token statyczny nie
wygasa — przechowuj go jak hasło, jeden na integrację, rotuj przy odejściu dostawcy.

Lista kontrolna uprawnień: (1) anonimowy `curl` na każdą kolekcję — tylko zamierzone 200;
(2) token integracji na kolekcjach spoza jego zakresu — 403; (3) żadnego tokenu administratora we
froncie/aplikacji mobilnej.

## 6. Przepis E — istniejąca baza klienta

```python
# tabela utworzona poza Directusem (np. stary system)
req('GET','/collections/stara_tabela')      # 200, "meta": null  — widoczna, ale niezarządzana
req('GET','/items/stara_tabela')            # 403 nawet dla admina
req('POST','/collections',{'collection':'stara_tabela','meta':{'note':'z dawnego systemu'}})
req('GET','/items/stara_tabela')            # 200, rekordy, pola wykryte z bazy
```
Sprawdzone 01.10.2026. Rejestracja nie zmienia struktury tabeli — dopisuje tylko metadane w
`directus_*`. Przed podpięciem bazy produkcyjnej klienta: kopia bazy, użytkownik bazy z
minimalnymi prawami, test na kopii. Po zmianach DDL wykonanych poza Directusem —
`POST /utils/cache/clear` (schemat jest buforowany).

## 7. Przenoszenie schematu między środowiskami

```bash
$NODE22 ./node_modules/.bin/directus schema snapshot --yes schemat.yaml      # 7,3 kB w próbie
$NODE22 ./node_modules/.bin/directus schema apply --dry-run schemat.yaml     # lista zmian
$NODE22 ./node_modules/.bin/directus schema apply --yes schemat.yaml
```
- Snapshot zawiera **kolekcje, pola, relacje** — **nie** zawiera polityk, uprawnień, użytkowników,
  Flows ani danych (sprawdzone: 0 wystąpień `policy`/`permission`). Uprawnienia odtwarzaj skryptem
  (przepis B) wersjonowanym obok `schemat.yaml`.
- Zawsze `--dry-run` przed `apply` na produkcji; czytaj listę „Create/Update/Delete”.
- Snapshot z SQLite na PostgreSQL przenosi typy Directusa (`float`, `integer`) — dlatego typy
  pieniężne ustal od początku tak, jak mają być na produkcji.

## 8. Produkcja i weryfikacja

- `DB_CLIENT=pg` + `DB_HOST/DB_PORT/DB_DATABASE/DB_USER/DB_PASSWORD` (skill
  `postgresql-rozszerzenia`); `KEY`/`SECRET` osobne na każde wdrożenie; `caddy` z HTTPS przed
  panelem; jednostka systemd per projekt (README szablonu); kopie bazy + katalogu `uploads/`.
- `PUBLIC_URL` musi być adresem, pod którym panel widzi przeglądarka (linki do plików, reset hasła).
- Bramki przed oddaniem: `ping` → `pong`; `schema apply --dry-run` na pustej bazie bez błędów;
  testy uprawnień z sekcji 5; zapytanie z `fields` i `limit` zwraca oczekiwane dane; konto admina
  klienta z prawdziwym adresem, hasło przekazane bezpiecznym kanałem (`keepassxc-cli`).

## 9. Licencja

Plik `node_modules/directus/license`: **MSCL-1.0-GPL** (wcześniejsza wersja skilla błędnie podawała
BUSL). Dozwolone: użytek wewnętrzny, edukacja, badania oraz **usługi profesjonalne dla licencjobiorcy**
— wdrożenie i hosting Directusa dla klienta. Zakazane: „Competing Use” (udostępnianie oprogramowania
jako konkurencji dla płatnej oferty Monospace) i obchodzenie funkcji za kluczem licencyjnym
(dotyczy m.in. reguł uprawnień z sekcji 5). Po 4 latach od wydania danej wersji — dodatkowo GPL-3.0.
Model wielu niezależnych klientów na jednej platformie — przed wdrożeniem do oceny prawnej.

---
name: strapi-wzorzec
description: "Wzorzec wdrożenia Strapi 5.55 (headless CMS w Node.js) z szablonu /danaco-nexus/danaco-programs/aplikacje/strapi: kopia z naprawą dowiązania node_modules, sekrety .env, model treści w kodzie (schema.json, kontroler, trasy), uprawnienia roli Public nadawane w bootstrap, tokeny API o minimalnych uprawnieniach, REST z filtrami, sortowaniem i stronicowaniem, szkice i publikacja (z luką: rola publiczna czyta szkice przez ?status=draft — i poprawką), walidacja, eksport i import danych, przejście na PostgreSQL. Sięgaj, gdy pada: Strapi, headless CMS, panel treści dla klienta, API treści dla frontendu, typ treści, Content-Type Builder, token API Strapi, kopia zapasowa Strapi."
license: "Strapi Community Edition — MIT (funkcje Enterprise/Cloud poza zakresem)."
---

# strapi-wzorzec — instancja Strapi 5 z szablonu

## 1. Do czego służy i kiedy sięgać

Strapi to headless CMS: klient edytuje treść w panelu `/admin`, frontend (Next.js, Astro,
aplikacja mobilna) pobiera ją przez REST (`/api/<liczba-mnoga>`). Każdy typ treści dostaje
tabelę w bazie i komplet operacji CRUD; uprawnienia nadaje się per rola i per akcja.

| Potrzeba | Wybór |
|---|---|
| klient sam edytuje artykuły, strony, produkty katalogowe; osobny frontend | **Strapi** |
| CMS w tym samym repozytorium co Next.js, konfiguracja w kodzie TypeScript | `payload-wzorzec` |
| panel na istniejącą bazę SQL bez narzucania modelu | `directus-wzorzec` |
| sklep z koszykiem, zamówieniami, płatnościami | `shopware`, `medusa-wzorzec` |
| treść zmieniana rzadko przez programistę | Markdown + generator statyczny |

## 2. Na serwerze (sprawdzone 02.10.2026)

| Element | Stan |
|---|---|
| Szablon | `/danaco-nexus/danaco-programs/aplikacje/strapi/program` — Strapi **5.55.1**, TypeScript, SQLite (`better-sqlite3`), tylko do odczytu |
| Zależności | `/danaco-nexus/danaco-programs/aplikacje/strapi/srodowisko/node_modules`, w szablonie dowiązanie **względne** `node_modules -> ../srodowisko/node_modules` |
| Node | `/danaco-nexus/danaco-programs/kod/node/bin` (silnik deklaruje Node 20–26) |
| Czasy | kopia 0,03 s; `strapi build` (panel + kod) **16,7–18,5 s**; start do `/_health` 204 — **3 s** |

**Kopia i naprawa dowiązania** (po zwykłym `cp -r` względne dowiązanie wskazuje w pustkę:
`./node_modules/.bin/strapi: No such file or directory`):

```bash
cp -r /danaco-nexus/danaco-programs/aplikacje/strapi/program projekt && cd projekt && chmod -R u+w .
rm -f node_modules && ln -s /danaco-nexus/danaco-programs/aplikacje/strapi/srodowisko/node_modules node_modules
export PATH=/danaco-nexus/danaco-programs/kod/node/bin:$PATH
```

**Sekrety** — zawsze nowe dla każdego wdrożenia (`.env.example` ma `tobemodified`):

```bash
R(){ node -e "console.log(require('crypto').randomBytes(16).toString('base64'))"; }
cat > .env <<EOF
HOST=127.0.0.1
PORT=17030
APP_KEYS=$(R),$(R)
API_TOKEN_SALT=$(R)
ADMIN_JWT_SECRET=$(R)
TRANSFER_TOKEN_SALT=$(R)
JWT_SECRET=$(R)
ENCRYPTION_KEY=$(R)
DATABASE_CLIENT=sqlite
DATABASE_FILENAME=.tmp/data.db
STRAPI_TELEMETRY_DISABLED=true
EOF
```

`.env` nigdy do repozytorium ani do raportu. Zmiana `ENCRYPTION_KEY` po utworzeniu tokenów
uniemożliwia ich ponowne odczytanie w panelu.

## 3. Co odróżnia dobre wdrożenie od przeciętnego

1. **Model treści w kodzie** (`src/api/*/content-types/*/schema.json`), nie tylko klikany
   w panelu produkcyjnym — da się go przejrzeć, wersjonować i odtworzyć na innym środowisku.
2. **Uprawnienia odtwarzalne**: rola `Public` dostaje tylko `find`/`findOne` potrzebnych typów,
   nadawane w `bootstrap` (§4.2); zapis — wyłącznie tokenem lub zalogowanym użytkownikiem.
3. **Tokeny API typu `custom`** z listą akcji, osobny token na integrację (import, frontend
   SSR, webhook), z czasem życia; nigdy `full-access` dla frontendu.
4. **Szkice nie wyciekają** (§4.5) — sprawdzone zapytaniem bez tokena.
5. **Walidacja w schemacie** (`required`, `min`, `maxLength`, `enumeration`) — błędne dane
   odrzucane po stronie API, nie tylko w formularzu frontendu.
6. **Kopia zapasowa przetestowana odtworzeniem** (`strapi export`/`import`, §4.7), produkcja
   na PostgreSQL, HTTPS przed panelem, skonfigurowany SMTP (reset haseł).

## 4. Przepisy (sprawdzone 02.10.2026, port 17030)

### 4.1 Typ treści w kodzie

```bash
mkdir -p src/api/produkt/{content-types/produkt,controllers,routes,services}
cat > src/api/produkt/content-types/produkt/schema.json <<'EOF'
{ "kind": "collectionType", "collectionName": "produkty",
  "info": { "singularName": "produkt", "pluralName": "produkty", "displayName": "Produkt" },
  "options": { "draftAndPublish": true },
  "attributes": {
    "nazwa":     { "type": "string", "required": true, "maxLength": 120 },
    "slug":      { "type": "uid", "targetField": "nazwa" },
    "cena":      { "type": "decimal", "required": true, "min": 0 },
    "kategoria": { "type": "enumeration", "enum": ["kubki", "koszulki", "plakaty"] },
    "opis":      { "type": "blocks" },
    "dostepny":  { "type": "boolean", "default": true } } }
EOF
for r in controllers routes services; do
  f=$(echo $r | sed 's/s$//'); F=$(echo ${f^}); [ $r = routes ] && F=Router
  printf "import { factories } from '@strapi/strapi';\nexport default factories.createCore%s('api::produkt.produkt');\n" "$F" > src/api/produkt/$r/produkt.ts
done
node_modules/.bin/strapi build        # 16,7 s; bez tego `strapi start` nie widzi nowego typu
```

Pliki fabryk: `createCoreController`, `createCoreRouter`, `createCoreService`. `singularName`
i `pluralName` wyznaczają adresy (`/api/produkty`, `/api/produkty/:documentId`) i identyfikator
`api::produkt.produkt` — nie zmieniaj ich po wdrożeniu (to zmiana API dla frontendu).
Introspekcja istniejącego projektu: `strapi content-types:list`, `strapi routes:list`.

### 4.2 Uprawnienia roli Public w `bootstrap`

```ts
// src/index.ts
import type { Core } from '@strapi/strapi';
export default {
  register() {},
  async bootstrap({ strapi }: { strapi: Core.Strapi }) {
    const rola = await strapi.db.query('plugin::users-permissions.role').findOne({ where: { type: 'public' } });
    for (const akcja of ['api::produkt.produkt.find', 'api::produkt.produkt.findOne']) {
      const jest = await strapi.db.query('plugin::users-permissions.permission').findOne({ where: { action: akcja, role: rola.id } });
      if (!jest) await strapi.db.query('plugin::users-permissions.permission').create({ data: { action: akcja, role: rola.id } });
    }
  },
};
```

Sprawdzone po starcie: `GET /api/produkty` bez tokena → **200** (`{"data":[],"meta":{"pagination":
{"page":1,"pageSize":25,…}}}`), `POST` bez tokena → **403 ForbiddenError**. Bez uprawnienia
także GET daje 403 (nie 404) — 404 oznacza brak typu treści lub złą liczbę mnogą w adresie.

### 4.3 Administrator i token API o minimalnych uprawnieniach

```bash
H=http://127.0.0.1:17030
curl -s -X POST $H/admin/register-admin -H 'Content-Type: application/json' \
  -d "{\"email\":\"admin@przyklad.invalid\",\"password\":\"$HASLO\",\"firstname\":\"A\",\"lastname\":\"T\"}" \
  | jq -r '.data.token' > .jwt                       # tylko pierwszy administrator; potem 400
curl -s -X POST $H/admin/api-tokens -H "Authorization: Bearer $(cat .jwt)" -H 'Content-Type: application/json' \
  -d '{"name":"import","type":"custom","lifespan":null,
       "permissions":["api::produkt.produkt.create","api::produkt.produkt.find","api::produkt.produkt.findOne",
                      "api::produkt.produkt.update","api::produkt.produkt.delete"]}' \
  | jq -r '.data.accessKey' > .tok                   # klucz widoczny tylko w tej odpowiedzi
```

Kolejni administratorzy: `strapi admin:create-user -e … -p … -f … -l …`, lista
`strapi admin:list-users`. Typy tokenów: `read-only`, `full-access`, `custom` (lista akcji);
`lifespan` w ms (np. 30 dni) dla tokenów integracji tymczasowych. Tokeny i JWT trzymaj w
plikach z prawami 600, nie w historii powłoki.

### 4.4 Zapis i odczyt przez REST

```bash
T=$(cat .tok)
curl -s -X POST $H/api/produkty -H "Authorization: Bearer $T" -H 'Content-Type: application/json' \
  -d '{"data":{"nazwa":"Kubek Danaco","cena":39.99,"kategoria":"kubki"}}' | jq -c '.data|{documentId,slug,publishedAt}'
# {"documentId":"fy92w3fe…","slug":null,"publishedAt":"2026-10-02T00:25:12.731Z"}
curl -s -g "$H/api/produkty?filters[kategoria][\$eq]=koszulki&filters[cena][\$lt]=100&sort=cena:desc&fields[0]=nazwa&fields[1]=cena"
# [{"nazwa":"Koszulka logo","cena":79.5}]
curl -s -g "$H/api/produkty?filters[nazwa][\$containsi]=KUBEK&sort[0]=cena:asc&pagination[page]=1&pagination[pageSize]=1"
# {"n":["Kubek Danaco"],"p":{"page":1,"pageSize":1,"pageCount":2,"total":2}}
curl -s -X PUT $H/api/produkty/$DOC -H "Authorization: Bearer $T" -H 'Content-Type: application/json' -d '{"data":{"cena":42.00}}'
curl -s -X DELETE $H/api/produkty/$DOC -H "Authorization: Bearer $T"     # 204; potem GET → 404
```

Ustalenia (sprawdzone):
- **`POST` przez REST od razu publikuje** (`publishedAt` ustawione). Szkic: `POST …?status=draft`.
- **Pole `uid` (`slug`) nie wypełnia się samo przez REST** (`slug: null`) — generuje je tylko
  panel. Integracja musi wysłać `slug` sama albo ustawić go w haku cyklu życia.
- Adres pojedynczego wpisu używa `documentId` (Strapi 5), nie liczbowego `id`.
- `pagination[pageSize]` jest obcinane do **100** (prośba o 1000 dała 100) — duże eksporty
  stronicuj w pętli po `pageCount`.
- W `curl` nawiasy kwadratowe w adresie wymagają `-g` (bez tego `curl` traktuje je jako wzorzec
  i nic nie wysyła).
- Operatory filtrów: `$eq`, `$ne`, `$lt`, `$lte`, `$gt`, `$gte`, `$in`, `$contains`,
  `$containsi`, `$startsWith`, `$null`, `$notNull`, `$and`/`$or`. Relacje i media zwracają się
  dopiero z `populate` (`populate=*` tylko do diagnostyki — w produkcji wskazuj pola).

### 4.5 Szkice: luka i poprawka

Sprawdzone: rola Public z samym `find` czyta **szkice** przez `?status=draft`:

```bash
curl -s -g "$H/api/produkty?status=draft&fields[0]=nazwa"     # bez tokena!
# ["Kubek termiczny","Koszulka logo","Plakat Kraków","Koszulka premium","Nowość (szkic)"]
```

Poprawka w kontrolerze — anonimowi zawsze dostają wersję opublikowaną:

```ts
// src/api/produkt/controllers/produkt.ts
import { factories } from '@strapi/strapi';
export default factories.createCoreController('api::produkt.produkt', () => ({
  async find(ctx)    { if (!ctx.state.auth?.credentials) ctx.query = { ...ctx.query, status: 'published' }; return super.find(ctx); },
  async findOne(ctx) { if (!ctx.state.auth?.credentials) ctx.query = { ...ctx.query, status: 'published' }; return super.findOne(ctx); },
}));
```

Po `strapi build` i restarcie: bez tokena `?status=draft` zwraca tylko 4 opublikowane, z tokenem
— 5 (ze szkicem). Ten test („czy anonim widzi szkic”) dołącz do odbioru każdego typu treści
z `draftAndPublish`.

### 4.6 Walidacja po stronie API

| Żądanie | Odpowiedź (400 ValidationError) |
|---|---|
| `kategoria: "buty"` | `kategoria must be one of the following values: kubki, koszulki, plakaty` |
| `cena: -5` | `cena must be greater than or equal to 0` |
| brak `nazwa` | ``nazwa must be a `string` type, but the final value was: `null`.`` |
| nieznane pole `kolor` | `Invalid key kolor` |

API zwraca pierwszy napotkany błąd z `details.errors[].path` — frontend powinien mapować `path`
na pole formularza.

### 4.7 Kopia zapasowa i odtworzenie

```bash
strapi export --no-encrypt -f kopia          # kopia.tar.gz: schemas, entities, links, configuration (12 KB, 1,4 s)
strapi import -f kopia.tar.gz --force        # 1,6 s; ZASTĘPUJE wszystkie dane
```

Sprawdzone: po usunięciu produktu (4 → 3) import przywrócił 4 wpisy na działającej instancji;
token API działał dalej. Do kopii z mediami i tokenami szyfruj: `--key` (bez `--no-encrypt`)
i przechowuj klucz osobno. `strapi configuration:dump -f konf.json` / `configuration:restore`
— same ustawienia panelu. Kopia, której nie odtworzono próbnie, nie jest kopią.

### 4.8 Produkcja

- Baza: `DATABASE_CLIENT=postgres`, `DATABASE_HOST/PORT/NAME/USERNAME/PASSWORD`, `DATABASE_SSL`
  (skill `postgresql`); SQLite tylko do prób i demonstracji.
- `NODE_ENV=production`, `strapi build` w procesie wdrożenia, start `strapi start` pod
  menedżerem procesów; panel i API za `caddy` z HTTPS; `HOST=127.0.0.1` gdy przed nim stoi proxy.
- Content-Type Builder działa tylko w trybie `develop` — na produkcji zmiany modelu przychodzą
  z kodu (§4.1).
- SMTP: wtyczka e-mail z dostawcą (domyślny `sendmail` nie nadaje się do produkcji).
- Media: domyślnie `public/uploads` — przy wielu instancjach lub kontenerach dostawca S3.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `./node_modules/.bin/strapi: No such file or directory` | względne dowiązanie po `cp -r` | §2 |
| nowy typ treści → `404` na `/api/...` | brak `strapi build` po zmianie kodu albo zła liczba mnoga | `strapi build`, sprawdź `routes:list` |
| `403 Forbidden` na GET | rola Public bez `find`/`findOne` | §4.2 |
| frontend pokazuje nieopublikowane treści | `?status=draft` dostępny anonimowo | §4.5 |
| `slug: null` po imporcie przez API | `uid` generuje tylko panel | wysyłaj `slug` albo hak `beforeCreate` |
| eksport zwraca tylko 100 rekordów | limit `pageSize` = 100 | pętla po `pagination[page]` |
| `curl` nic nie wysyła przy `filters[...]` | globbing w `curl` | `curl -g` |
| `Invalid key …` | pole spoza schematu | popraw nazwę lub schemat |
| `register-admin` → 400 | administrator już istnieje | `strapi admin:create-user` |
| tokeny nieczytelne po przeniesieniu | inny `ENCRYPTION_KEY` | przenieś ten sam klucz albo wygeneruj tokeny na nowo |

## 6. Weryfikacja odbioru

- [ ] `GET /_health` → 204; log: `Strapi started successfully`.
- [ ] Bez tokena: GET publicznych typów 200, każdy zapis 403, `?status=draft` bez szkiców.
- [ ] Token frontendu ma tylko akcje odczytu; token importu nie trafia do frontendu.
- [ ] Walidacja odrzuca złe dane (próba z §4.6 dla każdego typu).
- [ ] `strapi export` + próbny `import` na kopii projektu.
- [ ] `.env` z nowymi sekretami, poza repozytorium; proces zatrzymany po próbach, katalog usunięty.

## 7. Łączenie z innymi programami

- `postgresql` — baza produkcyjna; `caddy` — HTTPS i proxy.
- `jq`, `hurl`/`newman` — testy API treści (filtry, uprawnienia, szkice) w CI.
- `meilisearch` — wyszukiwanie pełnotekstowe po treściach (synchronizacja z REST albo hakami).
- `wdio`/`playwright` — test frontendu korzystającego z API.
- `faker` — dane próbne do zasilenia typów treści przed demonstracją.

## 8. Licencja

Strapi Community Edition — MIT, użycie komercyjne i hostowanie dla klienta bez opłat.
SSO, dziennik audytu i rozbudowane role są w płatnych planach Enterprise/Cloud.

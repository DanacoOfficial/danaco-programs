---
name: payload-wzorzec
description: "Wzorzec wdrożenia Payload 3.90 (CMS wbudowany w Next.js 16, PostgreSQL) z szablonu /danaco-nexus/danaco-programs/aplikacje/payload: kopia z dowiązaniem node_modules, budowa tylko przez webpack (Turbopack odrzuca dowiązanie), kolekcja w kodzie z kontrolą dostępu jako zapytaniem, szkice i wersje, hak tworzący slug, migracje (migrate:create, migrate, status), Local API przez `payload run` (domyślnie pomija kontrolę dostępu!), REST z where/sort/select/stronicowaniem, pułapki portu i nasłuchu next start. Sięgaj, gdy pada: Payload CMS, CMS w Next.js, kolekcja Payload, access control Payload, migracja Payload, panel treści w tym samym repozytorium co frontend."
license: "Payload — MIT; Next.js — MIT."
---

# payload-wzorzec — Payload 3 w Next.js z szablonu

## 1. Do czego służy i kiedy sięgać

Payload to CMS, w którym **konfiguracja jest kodem TypeScript** (`payload.config.ts`,
kolekcje), a panel `/admin` i API (`/api/<kolekcja>`, `/api/graphql`) działają wewnątrz
aplikacji Next.js. Frontend i CMS mogą być jednym repozytorium i jednym wdrożeniem; w kodzie
serwera dane pobiera się Local API bez HTTP.

| Potrzeba | Wybór |
|---|---|
| frontend w Next.js, model treści i uprawnienia w kodzie, jedno repozytorium | **Payload** |
| osobny backend treści dla wielu frontendów, edycja modelu w panelu | `strapi-wzorzec` |
| panel na istniejącą bazę SQL | `directus-wzorzec` |
| sklep z zamówieniami i płatnościami | `shopware`, `medusa-wzorzec` |

## 2. Na serwerze (sprawdzone 02.10.2026)

| Element | Stan |
|---|---|
| Szablon | `/danaco-nexus/danaco-programs/aplikacje/payload/program` — oficjalny `with-postgres`: Payload **3.90.0**, Next.js **16.3.3**, kolekcje `users` (auth) i `media`, migracja `20260918_151037_initial` |
| Zależności | `/danaco-nexus/danaco-programs/aplikacje/payload/srodowisko/node_modules`; w szablonie dowiązanie względne |
| Baza | PostgreSQL 18 — własny klaster na porcie z przydzielonego zakresu (skill `postgresql`) |
| Czasy | migracja 1,5 s; `migrate:create` 1,4 s; `npm run build -- --webpack` **16,5 s**; start 2 s |

```bash
cp -r /danaco-nexus/danaco-programs/aplikacje/payload/program projekt && chmod -R u+w projekt && cd projekt
rm -f node_modules && ln -s /danaco-nexus/danaco-programs/aplikacje/payload/srodowisko/node_modules node_modules
export PATH=/danaco-nexus/danaco-programs/kod/node/bin:$PATH
# baza próbna
initdb -D ../pg -U postgres --auth=trust -E UTF8
pg_ctl -D ../pg -o "-p 17041 -k $PWD/.. -h 127.0.0.1" -l ../pg.log start
createdb -h 127.0.0.1 -p 17041 -U postgres payload_db
cat > .env <<EOF
DATABASE_URL=postgresql://postgres@127.0.0.1:17041/payload_db
PAYLOAD_SECRET=$(node -e "console.log(require('crypto').randomBytes(24).toString('hex'))")
EOF
```

Trzy pułapki uruchomienia (sprawdzone):
- **Turbopack** (domyślny w `next build`) kończy się `FATAL: An unexpected Turbopack error …
  Symlink [project]/node_modules is invalid, it points out of the filesystem root` i zostawia
  `next-panic-*.log` w `$TMPDIR`. Zawsze `npm run build -- --webpack`.
- **`PORT` z `.env` nie działa dla `next start`** — port podaj w środowisku: `PORT=17040 npm start`.
- **`next start` nasłuchuje na wszystkich interfejsach** (`*:17040`; zmienna `HOSTNAME=127.0.0.1`
  tego nie zmieniła). Na serwerze współdzielonym: `npx next start -H 127.0.0.1 -p 17040`
  (sprawdzone: `127.0.0.1:17040`, `/admin` → 200); na produkcji przed nim `caddy`.
- `npm start` uruchamia dziecko `next-server` — zatrzymuj PID z `ss -ltnp | /usr/bin/grep :17040`,
  potem rodzica; samo `kill` PID-u `npm` zostawia serwer.

## 3. Co odróżnia dobre wdrożenie

1. **Kontrola dostępu w każdej kolekcji**, najlepiej jako **zapytanie** (`{ _status: { equals:
   'published' } }`), a nie tylko `true/false` — filtr działa w REST, GraphQL i panelu.
2. **Szkice i wersje** (`versions: { drafts: true }`) dla treści publikowanych; test: anonim nie
   widzi szkicu żadną drogą (§4.5).
3. **Migracje w repozytorium** — każda zmiana kolekcji → `migrate:create` → przegląd SQL →
   `migrate` na produkcji. Nie polegaj na automatycznym `push` z trybu deweloperskiego.
4. **Local API świadomie**: w kodzie serwera wywołania wykonujące się w imieniu użytkownika
   z `overrideAccess: false` i `user` (§4.4).
5. **Walidacja i unikalność w polach** (`required`, `min`, `maxLength`, `unique`, `select`),
   haki do wyliczanych pól (slug), typy z `generate:types` dla frontendu.
6. Sekrety per środowisko, e-mail adapter skonfigurowany (bez niego e-maile lądują w konsoli:
   `WARN: No email adapter provided`), media w trwałym magazynie.

## 4. Przepisy (sprawdzone 02.10.2026)

### 4.1 Kolekcja z dostępem, szkicami i hakiem

```ts
// src/collections/Produkty.ts
import type { CollectionConfig } from 'payload'
const slugify = (s: string) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
  .replace(/ł/g, 'l').replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '')

export const Produkty: CollectionConfig = {
  slug: 'produkty',
  admin: { useAsTitle: 'nazwa', defaultColumns: ['nazwa', 'cena', 'kategoria', '_status'] },
  versions: { drafts: true },
  access: {
    read: ({ req }) => (req.user ? true : { _status: { equals: 'published' } }),
    create: ({ req }) => Boolean(req.user),
    update: ({ req }) => Boolean(req.user),
    delete: ({ req }) => Boolean(req.user),
  },
  fields: [
    { name: 'nazwa', type: 'text', required: true, maxLength: 120 },
    { name: 'slug', type: 'text', unique: true, index: true, admin: { readOnly: true } },
    { name: 'cena', type: 'number', required: true, min: 0 },
    { name: 'kategoria', type: 'select', options: ['kubki', 'koszulki', 'plakaty'], required: true },
  ],
  hooks: {
    beforeChange: [({ data }) => { if (data?.nazwa && !data.slug) data.slug = slugify(data.nazwa); return data }],
  },
}
```

W `payload.config.ts`: `import { Produkty } from './collections/Produkty'` i
`collections: [Users, Media, Produkty]`. Sprawdzone: „Plakat Kraków” → `plakat-krakow`,
„Torba Łódź” → `torba-lodz` (litery `ł` nie rozkłada NFD — stąd osobna zamiana).

### 4.2 Migracje

```bash
npx payload migrate                     # Migrated: 20260918_151037_initial (stan szablonu)
npx payload migrate:create produkty     # src/migrations/20261002_002812_produkty.ts (+ .json, wpis w index.ts)
npx payload migrate                     # Migrated: 20261002_002812_produkty
npx payload migrate:status              # tabela: nazwa, batch, Ran = Yes
```

Wygenerowana migracja zawiera `CREATE TABLE "produkty"` i `CREATE TABLE "_produkty_v"` (tabela
wersji/szkiców), typy enum dla `select`, indeksy i funkcję `down`. Przeczytaj SQL przed
wdrożeniem. Wycofanie: `npx payload migrate:down` (ostatni batch); inne: `migrate:refresh`,
`migrate:reset`, `migrate:fresh` (kasuje dane — tylko na bazie próbnej).

**Zmiana nazwy pola** (sprawdzone: `cena` → `cena_brutto`): `migrate:create` pyta interaktywnie
„created or renamed from another column?” — osobno dla tabeli `produkty` i `_produkty_v`, a potem
jeszcze raz dla funkcji `down` (4 pytania). **Bez terminala kończy się kodem 0 i nie tworzy pliku
migracji.** Uruchamiaj w prawdziwym terminalu i wybieraj `rename column`; wtedy migracja zawiera
`ALTER TABLE "produkty" RENAME COLUMN "cena" TO "cena_brutto"` (i to samo dla `version_cena`).
Wybór domyślny `create column` oznacza nową pustą kolumnę i usunięcie starej — utratę danych.

Tryb deweloperski (`npm run dev`, a także `payload run` poza `NODE_ENV=production`) wykonuje
**push** schematu (`Pulling schema from database...`) — wygodny lokalnie, ale na bazie
współdzielonej lub produkcyjnej zmienia schemat bez migracji. Na produkcji tylko `migrate`.

### 4.3 Local API: skrypt importu przez `payload run`

```ts
// import.ts
import { getPayload } from 'payload'
import config from '@payload-config'
const payload = await getPayload({ config })
for (const [nazwa, cena, kategoria] of [['Kubek Danaco', 39.99, 'kubki'], ['Koszulka logo', 79.5, 'koszulki']] as const)
  await payload.create({ collection: 'produkty', data: { nazwa, cena, kategoria, _status: 'published' } })
await payload.create({ collection: 'produkty', data: { nazwa: 'Nowość (szkic)', cena: 10, kategoria: 'kubki' }, draft: true })
const r = await payload.find({ collection: 'produkty', where: { cena: { less_than: 100 } }, sort: '-cena', limit: 10 })
console.log(r.totalDocs, r.docs.map(d => [d.nazwa, d.slug, d._status]))
process.exit(0)
```

`npx payload run import.ts` — 1,4 s. Błędy walidacji z Local API (sprawdzone):
`ValidationError [{"path":"slug","message":"Value must be unique"}]` dla powtórzonej nazwy,
`-5 is less than the min allowed Value of 0.` i `This field has an invalid selection.` —
wszystkie błędy naraz w `e.data.errors`.

### 4.4 Local API omija kontrolę dostępu — domyślnie

Ten sam `find` bez opcji zwrócił **szkic** razem z opublikowanymi (`["Nowość (szkic)",
"nowosc-szkic","draft"]`). Z `overrideAccess: false` (bez użytkownika) — tylko 5 opublikowanych.
Zasada: skrypty administracyjne mogą zostać przy domyślnym; **kod obsługujący żądanie
użytkownika** (route handler, server component, akcja) przekazuje
`overrideAccess: false, user: req.user`. Inaczej strona publiczna pokaże szkice albo pozwoli
zapisać to, czego REST by zabronił.

### 4.5 REST: dostęp, szkice, zapytania

```bash
H=http://127.0.0.1:17040
curl -s -X POST $H/api/users/first-register -H 'Content-Type: application/json' \
  -d "{\"email\":\"admin@przyklad.invalid\",\"password\":\"$HASLO\"}" | jq -r .token > .jwt
curl -s -g "$H/api/produkty?limit=50&depth=0"            # anonim: 5 opublikowanych
curl -s -g "$H/api/produkty?draft=true"                   # anonim: nadal 5 — filtr dostępu działa
curl -s -g "$H/api/produkty?where[_status][equals]=draft" # anonim: 0
curl -s -g "$H/api/produkty" -H "Authorization: JWT $(cat .jwt)"    # zalogowany: 6
curl -s -g "$H/api/produkty?where[kategoria][equals]=koszulki&where[cena][less_than]=100&sort=-cena&select[nazwa]=true&select[cena]=true"
# [{"nazwa":"Koszulka logo","cena":79.5}]
curl -s -g "$H/api/produkty?where[or][0][nazwa][like]=kubek&where[or][1][cena][greater_than]=140&limit=1&page=2"
# {"totalDocs":3,"totalPages":3,"page":2,"hasNextPage":true}
curl -s -X POST $H/api/produkty -H 'Content-Type: application/json' -d '{"nazwa":"x","cena":1,"kategoria":"kubki"}'
# 403 {"errors":[{"message":"You are not allowed to perform this action."}]}
```

Nagłówek uwierzytelnienia: `Authorization: JWT <token>` (dla kluczy API kolekcji z
`auth.useAPIKey`: `users API-Key <klucz>`). `first-register` działa tylko przy pustej kolekcji
użytkowników. Operatory `where`: `equals`, `not_equals`, `in`, `not_in`, `like` (bez wielkości
liter, wszystkie słowa), `contains`, `greater_than(_equal)`, `less_than(_equal)`, `exists`,
`and`/`or`. `depth` steruje rozwijaniem relacji (domyślnie 2 — przy listach ustaw `depth=0`
lub 1, inaczej odpowiedzi rosną lawinowo). Nawiasy w adresie — `curl -g`.

### 4.6 Budowa i start produkcyjny

```bash
NODE_ENV=production npx payload migrate
nice -n 15 timeout 600 npm run build -- --webpack            # 16,5 s; trasy /admin, /api/[...slug], /api/graphql
nohup npx next start -H 127.0.0.1 -p 17040 > start.log 2>&1 &
```

`/api/graphql-playground` zwraca 404 w trybie produkcyjnym — zapytania kieruj do `/api/graphql`.
Typy dla frontendu: `npm run generate:types` (plik `src/payload-types.ts`).

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `TurbopackInternalError: Symlink … points out of the filesystem root` | Turbopack i dowiązanie `node_modules` | `npm run build -- --webpack` |
| serwer na porcie 3000 mimo `PORT` w `.env` | Next czyta port ze środowiska procesu | `PORT=… npm start` |
| port widoczny z sieci | `next start` słucha na `*` | `npx next start -H 127.0.0.1 -p PORT` |
| po `kill` serwer dalej odpowiada | zabity `npm`, nie `next-server` | PID z `ss -ltnp` |
| strona publiczna pokazuje szkice | Local API bez `overrideAccess: false` | §4.4 |
| `403 You are not allowed` przy zapisie | brak tokena lub funkcja `access` zwraca false | `Authorization: JWT …`; sprawdź `access` |
| `Value must be unique` | powtórzony slug | inna nazwa albo slug z sufiksem w haku |
| zmiany kolekcji nie widać na produkcji | brak `migrate:create`/`migrate` albo przebudowy | §4.2, §4.6 |
| kolumna z danymi zniknęła po migracji | przy zmianie nazwy wybrano `create column` | odpowiedz `rename column` (§4.2) albo popraw SQL na `RENAME` |
| `migrate:create` kończy się bez pliku | pytanie interaktywne bez terminala | uruchom w terminalu (§4.2) |
| odpowiedzi API bardzo duże | domyślne `depth=2` | `depth=0/1`, `select` |
| `No email adapter provided` | brak adaptera e-mail | `@payloadcms/email-nodemailer` z SMTP |

## 6. Weryfikacja odbioru

- [ ] `migrate:status`: wszystkie migracje `Ran = Yes`; migracje w repozytorium.
- [ ] Anonim: GET bez szkiców (`draft=true`, `where[_status]`), każdy zapis 403.
- [ ] Kod serwera z Local API przekazuje `overrideAccess: false` tam, gdzie działa w imieniu użytkownika.
- [ ] `npm run build -- --webpack` bez błędów TypeScript; start na `127.0.0.1`.
- [ ] Po próbach: `next-server` i klaster PostgreSQL zatrzymane, katalogi usunięte.

## 7. Łączenie z innymi programami

- `postgresql` — klaster, kopie (`pg_dump -Fc`), odtwarzanie przed migracją produkcyjną.
- `caddy` — HTTPS i proxy przed Next.js; `meilisearch` — wyszukiwarka po kolekcjach.
- `wdio`/`playwright` — testy panelu i frontendu; `hurl`/`newman` — testy REST i dostępu.
- `faker` — dane próbne do kolekcji przez Local API (§4.3).

## 8. Licencja

Payload i Next.js — MIT; użycie komercyjne bez opłat.

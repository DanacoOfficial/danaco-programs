---
name: pocketbase
description: "PocketBase 0.40 — backend w jednym pliku (SQLite, konta, kolekcje z regułami dostępu, pliki, realtime SSE, panel `/_/`, REST API, hooki JS, migracje JS, kopie). Uczy projektowania bezpiecznego backendu: kolekcje i reguły w migracjach (powtarzalne między środowiskami), semantyka reguł (`null` = tylko superuser, `\"\"` = wszyscy, filtr = widać tylko pasujące), walidacja w polach i indeksach, logika w `pb_hooks` (również ochrona własnych tras), realtime z uwzględnieniem reguł, kopie i odtworzenie. Sięgaj po ten skill przy „szybki backend/MVP z kontami i API”, „backend dla aplikacji mobilnej lub SPA”, „reguły dostępu PocketBase”, „każdy widzi tylko swoje dane”, „realtime bez własnego serwera”. Relacyjna baza z dużym ruchem zapisu → PostgreSQL (`python-web`); CMS dla redaktorów → `directus`/`strapi`/Wagtail."
license: PocketBase — MIT.
---

# pocketbase — backend w jednym pliku

## 1. Do czego służy i kiedy nie

PocketBase łączy w jednym procesie: SQLite (WAL), konta (kolekcje typu `auth`, hasła, OAuth2,
weryfikacja e-mail), kolekcje danych z typowanymi polami, reguły dostępu per operacja, pliki
z miniaturami, subskrypcje realtime (SSE), panel administracyjny i REST API. Logikę dopisuje się
w JavaScript (`pb_hooks`), schemat — w migracjach JS (`pb_migrations`).

Dobre zastosowania: MVP i prototyp z kontami, backend aplikacji mobilnej/SPA, panel wewnętrzny,
małe i średnie systemy z jednego serwera. Złe: intensywne równoległe zapisy (SQLite — jeden
zapisujący naraz), skalowanie poziome, złożone raporty SQL (wtedy PostgreSQL), CMS dla
redaktorów.

## 2. Na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/pocketbase`, `pocketbase version 0.40.4` |
| Podpolecenia | `serve`, `migrate` (`up`, `down N`, `create`, `collections`, `history-sync`), `superuser` (`create`, `upsert`, `update`, `delete`, `otp`) |
| Domyślny `--dir` | katalog instalacji (tylko do odczytu) — **zawsze** podawaj `--dir` projektu |
| `update` | samoaktualizacja pliku programu — nie używać (wersję zmienia administrator katalogu programów) |

Układ projektu: `pb_data/` (baza `data.db`, `auxiliary.db` z logami, `storage/` z plikami,
`backups/`, `types.d.ts` — typy do edytora), `pb_migrations/`, `pb_hooks/`. Do repozytorium:
`pb_migrations` i `pb_hooks`; `pb_data` — nigdy (dane i sekrety).

Uruchomienie:

```bash
pocketbase serve --dir ./pb_data --migrationsDir ./pb_migrations --hooksDir ./pb_hooks \
  --http 127.0.0.1:18090 --origins https://aplikacja.klient.pl
```

Argument pozycyjny `serve DOMENA` włącza automatyczny certyfikat i porty 80/443 — lokalnie zawsze
`--http ADRES:PORT`. `--origins` zawęża CORS (domyślnie `*`). `--encryptionEnv ZMIENNA` szyfruje
ustawienia aplikacji (klucze SMTP, OAuth) kluczem 32 znaków z tej zmiennej — w produkcji włącz.

## 3. Projektowanie: zasady dobrego backendu PocketBase

1. **Schemat w migracjach**, nie tylko w panelu: ta sama struktura i reguły na próbie, testach
   i produkcji. Zmiany wyklikane w panelu PocketBase sam zapisuje jako nowy plik migracji
   (automigracja — sprawdzone, przepis 4); dodaj go do repozytorium.
2. **Reguły na każdej operacji, świadomie** (`listRule`, `viewRule`, `createRule`, `updateRule`,
   `deleteRule`):
   - `null` — tylko superuser (zapytanie bez uprawnień: **403**);
   - `""` — każdy, także niezalogowany;
   - wyrażenie — operacja dozwolona, gdy prawdziwe; przy `list` działa jak **filtr** (niepasujące
     rekordy po prostu nie wracają: niezalogowany dostaje `totalItems: 0`, nie 403); przy `create`
     niespełniona reguła daje **400 `Failed to create record.`** bez szczegółów.
3. **Właściciel rekordu w relacji i w regule**: `klient = @request.auth.id` w `list/view`, a przy
   tworzeniu `@request.body.klient = @request.auth.id` — inaczej użytkownik utworzy rekord
   „za kogoś”. Pola, których klient nie może ustawiać (status, kwota zapłacona), blokuj regułą
   (`@request.body.status = 'nowe'`) albo hookiem.
4. **Walidacja w polach i indeksach**: `required`, `min`, `max`, `pattern`, `select` z listą
   wartości, `UNIQUE INDEX`. Błędy wracają jako 400 z kodem per pole
   (`validation_not_unique`, `validation_min_number_constraint`, `validation_invalid_format`) —
   frontend pokaże je przy właściwym polu.
5. **Logika biznesowa w `pb_hooks`**: limity, wyliczenia, powiadomienia. Własne trasy
   (`routerAdd`) są **publiczne**, dopóki nie dodasz middleware (`$apis.requireAuth(...)`,
   `$apis.requireSuperuserAuth()`).
6. **Kopie przed każdą zmianą schematu i importem**; odtworzenie sprawdzone przynajmniej raz.
7. Konto superusera z silnym hasłem, poza aplikacją kliencką; aplikacja używa kont z kolekcji
   `auth`.

## 4. Przepisy (sprawdzone 02.10.2026, port 18090)

### Przepis 1. Schemat w migracji

```js
// pb_migrations/1727800000_sklep.js
/// <reference path="../pb_data/types.d.ts" />
migrate((app) => {
  const klienci = new Collection({
    type: "auth", name: "klienci",
    fields: [{ name: "firma", type: "text", max: 200 }],
    listRule: "id = @request.auth.id", viewRule: "id = @request.auth.id",
    createRule: "", updateRule: "id = @request.auth.id", deleteRule: null,
  });
  app.save(klienci);
  const zam = new Collection({
    type: "base", name: "zamowienia",
    fields: [
      { name: "numer", type: "text", required: true, pattern: "^ZAM-[0-9]{4}-[0-9]+$" },
      { name: "klient", type: "relation", collectionId: klienci.id, maxSelect: 1, required: true },
      { name: "kwota", type: "number", min: 0, required: true },
      { name: "status", type: "select", values: ["nowe", "oplacone", "wyslane"], maxSelect: 1, required: true },
      { name: "utworzono", type: "autodate", onCreate: true },
    ],
    indexes: ["CREATE UNIQUE INDEX idx_zamowienia_numer ON zamowienia (numer)"],
    listRule: "klient = @request.auth.id", viewRule: "klient = @request.auth.id",
    createRule: "@request.auth.collectionName = 'klienci' && @request.body.klient = @request.auth.id && @request.body.status = 'nowe'",
    updateRule: null, deleteRule: null,
  });
  app.save(zam);
}, (app) => {
  app.delete(app.findCollectionByNameOrId("zamowienia"));
  app.delete(app.findCollectionByNameOrId("klienci"));
});
```

```bash
pocketbase --dir ./pb_data --migrationsDir ./pb_migrations migrate up      # Applied 1727800000_sklep.js (0,05 s)
pocketbase --dir ./pb_data superuser upsert admin@example.com "$(python3 -c 'import secrets; print(secrets.token_urlsafe(18))')"
```

Kolekcja `auth` dostaje pola logowania (`email`, `password`, `verified`…) automatycznie.
Druga funkcja migracji to wycofanie (`migrate down 1`). `serve` stosuje brakujące migracje sam.

### Przepis 2. Logika i własna trasa w `pb_hooks`

```js
// pb_hooks/main.pb.js
/// <reference path="../pb_data/types.d.ts" />
onRecordCreateRequest((e) => {
  if (e.record.getFloat("kwota") > 100000) {
    throw new BadRequestError("Kwota zamówienia powyżej 100 000 zł wymaga kontaktu z działem sprzedaży.");
  }
  e.next();
}, "zamowienia");

routerAdd("GET", "/api/sklep/statystyka", (e) => {
  return e.json(200, { zamowien: e.app.countRecords("zamowienia") });
}, $apis.requireSuperuserAuth());
```

Bez ostatniego argumentu `/api/sklep/statystyka` zwracało `{"zamowien":1}` **każdemu**; z
`$apis.requireSuperuserAuth()` niezalogowany dostaje 401 `The request requires valid record
authorization token.` Zmiana pliku hooka restartuje serwer sam (`--hooksWatch`, domyślnie
włączone). `e.next()` jest obowiązkowe — bez niego zapis się nie wykona.

### Przepis 3. Weryfikacja reguł — test, który warto mieć w każdym projekcie

Dwa konta (`anna`, `bartek`), rejestracja `POST /api/collections/klienci/records`, logowanie
`…/auth-with-password` (tokeny 221 znaków), potem próby zapisu jako Anna:

| Próba | Wynik |
|---|---|
| poprawne zamówienie dla siebie | 200, rekord |
| ten sam `numer` drugi raz | 400 `numer: validation_not_unique` |
| zamówienie z `klient` = Bartek | 400 `Failed to create record.` (reguła) |
| `status: oplacone` | 400 (reguła) |
| `numer: ZLY-1`, `kwota: -5` | 400 `numer: validation_invalid_format`, `kwota: validation_min_number_constraint` |
| `kwota: 200000` | 400 z komunikatem z hooka |
| bez tokenu | 400 (reguła) |
| lista: Anna / Bartek / bez tokenu | 1 / 0 / 0 rekordów |

Zapisz takie próby jako skrypt (curl albo Python) w repozytorium i uruchamiaj po każdej zmianie
reguł — reguła z literówką zwykle „działa”, tylko pokazuje za dużo albo za mało.

### Przepis 4. Zmiany w panelu → migracja

```bash
curl -s -X PATCH $B/collections/zamowienia -H "Authorization: $TOKEN_SUPERUSERA" \
  -H 'Content-Type: application/json' -d '{"updateRule":"@request.auth.collectionName = \"_superusers\""}'
ls pb_migrations      # 1727800000_sklep.js  1790903504_updated_zamowienia.js  ← dopisane automatycznie
```

Ta sama automigracja działa dla zmian wyklikanych w `/_/`. Do istniejącej bazy bez migracji:
`pocketbase migrate collections` zapisuje migrację z bieżącym schematem;
`migrate history-sync` porządkuje historię po usunięciu plików.

### Przepis 5. Realtime z uwzględnieniem reguł

Klient otwiera `GET /api/realtime` (SSE), dostaje zdarzenie `PB_CONNECT` z `clientId`, potem
`POST /api/realtime` z `{"clientId": …, "subscriptions": ["zamowienia"]}` i nagłówkiem
`Authorization` użytkownika. Próba: Anna i Bartek subskrybują `zamowienia`, Anna tworzy
`ZAM-2026-7` → Anna dostaje `('zamowienia', 'create', 'ZAM-2026-7')`, Bartek — nic. Zdarzenia
realtime przechodzą przez `viewRule`, więc reguły chronią też powiadomienia. W aplikacji używaj
SDK (`pocketbase` w npm: `pb.collection('zamowienia').subscribe('*', fn)`).

### Przepis 6. Kopia i odtworzenie

```bash
curl -s -X POST $B/backups -H "Authorization: $TOKEN_SUPERUSERA" -H 'Content-Type: application/json' \
  -d '{"name":"przed-zmiana.zip"}'                       # 204; pb_data/backups/przed-zmiana.zip (230 KB)
mkdir odtw && cd odtw && unzip -q ../pb_data/backups/przed-zmiana.zip && cd ..
pocketbase serve --dir ./odtw --http 127.0.0.1:18091 --automigrate=false
# zamówienia Anny w kopii: 2 (ZAM-2026-1, ZAM-2026-7) — zgodne z oryginałem
```

Archiwum zawiera `data.db`, `auxiliary.db`, pliki z `storage/`. Kopia w działającej instancji
przez API jest spójna; kopiowanie `pb_data` w trakcie zapisu — nie (WAL). W panelu: Settings →
Backups (harmonogram, kopie do S3).

### Przepis 7. Pliki

Pole `file` (`maxSelect`, `maxSize`, `mimeTypes`, `thumbs: ["100x100"]`) przyjmuje
`multipart/form-data` razem z polami rekordu (`-F "zalacznik=@plik.pdf"`); nazwa dostaje losowy
przyrostek. Plik: `GET /api/files/<kolekcja>/<id>/<nazwa>[?thumb=100x100]`; prywatne pliki
(`protected: true`) wymagają tokenu pliku (`POST /api/files/token`, wg dokumentacji; tu niesprawdzane). Obrazy w aplikacji: miniatury
zamiast oryginałów.

## 5. Wydajność i limity

- Migracja startowa 0,05 s; zapytania CRUD — milisekundy na małych danych.
- Zapisy szeregowane przez SQLite (jeden zapisujący naraz) — dobre dla typowego ruchu aplikacji,
  słabe dla wielu równoległych długich transakcji; przy wątpliwościach zmierz `k6` na kopii.
- Domyślne limity żądań i rozmiaru treści ustawia się w panelu (Settings → Rate limits).
- Proces pojedynczy: wysoką dostępność daje szybkie odtworzenie z kopii, nie klaster.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `mkdir …/program/pb_data: permission denied` | brak `--dir` | `--dir ./pb_data` |
| `listen tcp 0.0.0.0:443: bind: permission denied` | `serve 127.0.0.1:PORT` (to „domena”) | `--http 127.0.0.1:PORT` |
| 403 `Only superusers can perform this action.` | reguła `null` | ustaw regułę świadomie |
| lista pusta, a dane są | reguła działa jak filtr | sprawdź token i `listRule` |
| 400 `Failed to create record.` bez szczegółów | niespełniona `createRule` | porównaj ciało żądania z regułą |
| własna trasa dostępna bez logowania | brak middleware | `$apis.requireAuth(...)` |
| zapis z hooka „znika” | brak `e.next()` | dodaj |
| schemat różny na próbie i produkcji | zmiany tylko w panelu | migracje w repozytorium |
| token zwykłego użytkownika nie działa w API kolekcji | operacje schematu wymagają superusera | token `_superusers` |

## 7. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `vite`, `shadcn`, `starlight-nowy` | frontend korzystający z API (SDK `pocketbase`) |
| `caddy` | domena i TLS przed `--http 127.0.0.1:PORT` |
| `playwright-mcp` | test interfejsu na prawdziwym backendzie |
| `jq`, `curl` | skrypty prób reguł |
| `python-web`, PostgreSQL | gdy aplikacja wyrośnie z SQLite |

## 8. Licencja

PocketBase — MIT (Gani Georgiev). SDK JavaScript/Dart — MIT.

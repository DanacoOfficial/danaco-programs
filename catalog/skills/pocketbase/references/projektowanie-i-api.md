---
skill: pocketbase
danaco-id: danaco-id-1097
program: pocketbase
plik: references/projektowanie-i-api.md
temat: "Projekt backendu: reguły dostępu, kolekcje auth, relacje, realtime, pliki, kopie i odtworzenie"
---

# PocketBase — projekt backendu i API

Kiedy czytać ten plik: gdy projektujesz kolekcje z kontami użytkowników i regułami „każdy widzi
tylko swoje”, piszesz test reguł, podłączasz realtime albo pliki, przygotowujesz kopię i odtworzenie
instancji klienta. Prosty start, hooki i kopię przez API pokazuje `SKILL.md`.

## Semantyka reguł

Każda kolekcja ma pięć reguł: `listRule`, `viewRule`, `createRule`, `updateRule`, `deleteRule`.

| Wartość reguły | Skutek |
|---|---|
| `null` | tylko superuser; inni dostają 403 `Only superusers can perform this action.` |
| `""` | każdy, także niezalogowany |
| wyrażenie | operacja dozwolona, gdy prawdziwe; przy `list` działa jak filtr — niepasujące rekordy po prostu nie wracają (niezalogowany dostaje `totalItems: 0`, nie 403) |

Niespełniona `createRule` daje 400 `Failed to create record.` bez szczegółów — porównaj ciało
żądania z regułą, zanim zaczniesz szukać błędu w polach.

## Kolekcja kont i właściciel rekordu

Wzorzec sklepu: kolekcja `auth` klientów i zamówienia widoczne tylko dla właściciela.

```js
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

- `@request.body.klient = @request.auth.id` w `createRule` blokuje tworzenie rekordu „za kogoś”.
- Pola, których klient nie może ustawiać (status, kwota zapłacona), blokuj regułą
  (`@request.body.status = 'nowe'`) albo hookiem.
- Kolekcja `auth` dostaje pola logowania (`email`, `password`, `verified`) sama.
- Rejestracja: `POST /api/collections/klienci/records`, logowanie:
  `POST /api/collections/klienci/auth-with-password` z `{"identity", "password"}` → `token`.

## Test reguł — wyniki próby (dwa konta: anna, bartek)

| Próba jako Anna | Wynik |
|---|---|
| poprawne zamówienie dla siebie | 200, rekord |
| ten sam `numer` drugi raz | 400 `numer: validation_not_unique` |
| `klient` = Bartek | 400 `Failed to create record.` (reguła) |
| `status: oplacone` | 400 (reguła) |
| `numer: ZLY-1`, `kwota: -5` | 400 `validation_invalid_format`, `validation_min_number_constraint` |
| bez tokenu | 400 (reguła) |
| lista: Anna / Bartek / bez tokenu | 1 / 0 / 0 rekordów |

Zapisz taki test (curl albo Python) w repozytorium projektu i uruchamiaj po każdej zmianie reguł:
reguła z literówką zwykle „działa”, tylko pokazuje za dużo albo za mało.

## Zmiany w panelu i migracje

Zmiana kolekcji w panelu `/_/` albo przez API (`PATCH /api/collections/<nazwa>` z tokenem
superusera) dopisuje sama plik `pb_migrations/<czas>_updated_<nazwa>.js` (automigracja, domyślnie
`--automigrate` włączone). Dodaj go do repozytorium. Do bazy bez migracji:
`migrate collections` zapisuje migrację z bieżącym schematem (pyta o potwierdzenie — bez TTY podaj
`y` na stdin), `migrate history-sync` porządkuje historię po usunięciu plików, `migrate down 1`
wycofuje ostatnią.

## Realtime

Klient otwiera `GET /api/realtime` (SSE), dostaje zdarzenie `PB_CONNECT` z `clientId`, potem
`POST /api/realtime` z `{"clientId": …, "subscriptions": ["zamowienia"]}` i nagłówkiem
`Authorization` użytkownika. Zdarzenia przechodzą przez `viewRule`: w próbie Anna dostała
powiadomienie o własnym zamówieniu, Bartek — nic. W aplikacji używaj SDK `pocketbase` (npm):
`pb.collection('zamowienia').subscribe('*', fn)`.

## Pliki

Pole `file` (`maxSelect`, `maxSize`, `mimeTypes`, `thumbs: ["100x100"]`) przyjmuje
`multipart/form-data` razem z polami rekordu (`curl -F "zalacznik=@plik.pdf"`); nazwa dostaje losowy
przyrostek. Odczyt: `GET /api/files/<kolekcja>/<id>/<nazwa>[?thumb=100x100]`. Pliki z
`protected: true` wymagają tokenu pliku (`POST /api/files/token`).

## Kopia i odtworzenie

- `POST /api/backups` z `{"name": "kopia.zip"}` i tokenem superusera → 204; archiwum w
  `pb_data/backups/` zawiera `data.db`, `auxiliary.db`, `types.d.ts` i pliki z `storage/`.
  Kopia przez API jest spójna; kopiowanie `pb_data` w trakcie zapisu — nie (SQLite w trybie WAL).
- Odtworzenie: rozpakuj archiwum do nowego katalogu i uruchom
  `pocketbase serve --dir <katalog> --http 127.0.0.1:<port> --automigrate=false`; w próbie liczba
  rekordów była zgodna z oryginałem.
- Harmonogram kopii i kopie do S3 ustawisz w panelu (Settings → Backups).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `mkdir …/program/pb_data: permission denied` | brak `--dir` | `--dir ./pb_data` |
| `listen tcp 0.0.0.0:443: bind: permission denied` | `serve 127.0.0.1:PORT` (argument to domena) | `--http 127.0.0.1:PORT` |
| 403 `Only superusers can perform this action.` | reguła `null` | ustaw regułę świadomie |
| lista pusta, a dane są | reguła działa jak filtr | sprawdź token i `listRule` |
| własna trasa dostępna bez logowania | brak middleware | `$apis.requireAuth(...)` albo `$apis.requireSuperuserAuth()` |
| zapis z hooka „znika” | brak `e.next()` | dodaj |
| `migrate collections` „nic nie zrobił” | brak potwierdzenia na stdin | `echo y \|` przed poleceniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pocketbase` · danaco-id-1097 · plik `references/projektowanie-i-api.md`

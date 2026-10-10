---
name: pocketbase
description: "Stawia gotowy backend w jednym pliku PocketBase 0.40: baza SQLite, konta i logowanie, kolekcje z regułami dostępu, pliki, realtime, REST API, panel administracyjny /_/, logika w hookach JS i schemat w migracjach JS. Używaj zawsze, gdy zadanie brzmi: szybki backend albo MVP z kontami i API, backend dla aplikacji mobilnej lub SPA, panel danych dla klienta, każdy użytkownik widzi tylko swoje dane, realtime bez własnego serwera, reguły dostępu PocketBase, także gdy użytkownik nie wymienia PocketBase."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1097
  program: pocketbase
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.40.4"
---

# pocketbase — backend w jednym pliku

PocketBase łączy w jednym procesie Go: SQLite (WAL), konta (kolekcje typu `auth`), kolekcje
z typowanymi polami i regułami dostępu, pliki z miniaturami, subskrypcje realtime (SSE), REST API
i panel `/_/`. Logikę dopisujesz w JavaScript (`pb_hooks/*.pb.js`), schemat — w migracjach
(`pb_migrations/*.js`). Start i pierwsze żądanie zajmują ułamek sekundy.

## Kiedy pocketbase, a kiedy inny program

- **pocketbase** — prototyp, MVP, backend aplikacji mobilnej lub SPA, panel wewnętrzny, mały
  i średni system z jednego serwera; konta, reguły i API bez pisania serwera.
- **python-web** (Django, FastAPI) albo PostgreSQL (`psql`) — intensywne równoległe zapisy, złożone
  raporty SQL, skalowanie na wiele procesów; SQLite przyjmuje jednego zapisującego naraz.
- **wagtail** — CMS dla redaktorów z wersjami stron i podglądem.
- **bench** (Frappe) albo **odoo** — gdy klient potrzebuje gotowego CRM lub ERP, a nie surowego API.
- **vikunja** — gotowa lista zadań i kanban zamiast budowania własnego modelu zadań.

## Zasady pracy

1. **Zawsze `--dir ./pb_data` w projekcie.** Domyślny katalog danych wskazuje katalog programu tylko
   do odczytu (`…/serwery/pocketbase/program/pb_data`), więc bez `--dir` każde polecenie — także
   `superuser upsert` — kończy się `permission denied`.
2. **Adres podawaj `--http 127.0.0.1:<port>`.** Argument pozycyjny `serve 127.0.0.1:8090` to
   domena: PocketBase próbuje wtedy certyfikatu i portów 80/443 (`bind: permission denied`).
3. **Schemat w migracjach, nie tylko w panelu.** Migracja daje ten sam schemat i reguły na próbie
   i produkcji; zmiany z panelu PocketBase zapisze sam jako nowy plik w `--migrationsDir`
   (automigracja) — dodaj go do repozytorium. `pb_data/` nigdy nie trafia do repozytorium.
4. **Reguły ustawiaj świadomie na każdej operacji**: `null` = tylko superuser (403), `""` = każdy,
   wyrażenie = warunek, a przy liście filtr. Nowa kolekcja z panelu ma wszystko `null`.
5. **Własne trasy z `routerAdd` są publiczne**, dopóki nie dodasz middleware
   (`$apis.requireAuth(...)`, `$apis.requireSuperuserAuth()`); w hookach zdarzeń zawsze `e.next()`,
   inaczej zapis się nie wykona.
6. **Serwer w tle uruchamiaj skryptem paczki i zawsze zatrzymuj** (`trap` w skrypcie albo przepisie):
   proces trzyma port i blokadę bazy.
7. **Nie używaj `pocketbase update`** — nadpisałby plik programu; wersję zmienia administrator
   katalogu programów.

## Przepisy

Migracja, serwer na wolnym porcie, zapis publiczny, walidacja pola i reguła `null` przy usuwaniu:

```bash przepis
mkdir pb_migrations && cp "$SKILL_DIR/assets/1760000000_notatki.js" pb_migrations/
pocketbase --dir ./pb_data --migrationsDir ./pb_migrations migrate up
trap 'bash "$SKILL_DIR/scripts/pb-serwer.sh" stop .' EXIT
bash "$SKILL_DIR/scripts/pb-serwer.sh" start .
B=http://127.0.0.1:$(cat pb.port)/api/collections/notatki/records
curl -s -X POST "$B" -H 'Content-Type: application/json' -d '{"tytul":"Zadzwonić do klienta"}'; echo
curl -s -X POST "$B" -H 'Content-Type: application/json' -d '{}'; echo
curl -s -o /dev/null -w 'usuwanie: %{http_code}\n' -X DELETE "$B/abc"
# oczekiwane: Applied 1760000000_notatki.js
# oczekiwane: "tytul":"Zadzwonić do klienta"
# oczekiwane: validation_required
# oczekiwane: usuwanie: 403
```

Hook walidujący zapis i trasa chroniona tokenem superusera (bez tokenu 401):

```bash przepis
mkdir pb_migrations pb_hooks
cp "$SKILL_DIR/assets/1760000000_notatki.js" pb_migrations/ && cp "$SKILL_DIR/assets/main.pb.js" pb_hooks/
umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(18))' > haslo
pocketbase --dir ./pb_data superuser upsert admin@example.com "$(cat haslo)"
trap 'bash "$SKILL_DIR/scripts/pb-serwer.sh" stop .' EXIT
bash "$SKILL_DIR/scripts/pb-serwer.sh" start . >/dev/null
A=http://127.0.0.1:$(cat pb.port)
curl -s -X POST "$A/api/collections/notatki/records" -H 'Content-Type: application/json' -d '{"tytul":"ab"}'; echo
curl -s -o /dev/null -w 'bez tokenu: %{http_code}\n' "$A/api/statystyka/chroniona"
T=$(bash "$SKILL_DIR/scripts/pb-token-superusera.sh" "$A" admin@example.com haslo)
curl -s -H "Authorization: $T" "$A/api/statystyka/chroniona"; echo
# oczekiwane: Successfully saved superuser
# oczekiwane: Tytuł musi mieć co najmniej 3 znaki.
# oczekiwane: bez tokenu: 401
# oczekiwane: {"notatek":0}
```

Kopia przez API (spójna przy działającym serwerze) i sprawdzenie zawartości archiwum:

```bash przepis
mkdir pb_migrations && cp "$SKILL_DIR/assets/1760000000_notatki.js" pb_migrations/
umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(18))' > haslo
pocketbase --dir ./pb_data superuser upsert admin@example.com "$(cat haslo)" >/dev/null
trap 'bash "$SKILL_DIR/scripts/pb-serwer.sh" stop .' EXIT
bash "$SKILL_DIR/scripts/pb-serwer.sh" start . >/dev/null
A=http://127.0.0.1:$(cat pb.port)
T=$(bash "$SKILL_DIR/scripts/pb-token-superusera.sh" "$A" admin@example.com haslo)
curl -s -o /dev/null -w 'kopia: %{http_code}\n' -X POST "$A/api/backups" -H "Authorization: $T" \
  -H 'Content-Type: application/json' -d '{"name":"przed-zmiana.zip"}'
python3 -m zipfile -l pb_data/backups/przed-zmiana.zip
# oczekiwane: kopia: 204
# oczekiwane: data.db
```

`migrate collections` pyta o potwierdzenie; bez terminala anuluje i mimo to kończy się kodem 0 —
w skryptach podaj `y` na stdin i sprawdź, czy plik powstał:

```bash przepis
mkdir pb_migrations && cp "$SKILL_DIR/assets/1760000000_notatki.js" pb_migrations/
pocketbase --dir ./pb_data --migrationsDir ./pb_migrations migrate up >/dev/null
pocketbase --dir ./pb_data --migrationsDir ./pb_migrations migrate collections < /dev/null; echo
echo y | pocketbase --dir ./pb_data --migrationsDir ./pb_migrations migrate collections; echo
ls pb_migrations | grep -c collections_snapshot
# oczekiwane: The command has been cancelled
# oczekiwane: Successfully created file
```

Uruchomienie produkcyjne (za Caddy, z zawężonym CORS i szyfrowaniem ustawień):

```bash
PB_KLUCZ=$(cat klucz-32-znaki) pocketbase serve --dir ./pb_data --migrationsDir ./pb_migrations \
  --hooksDir ./pb_hooks --http 127.0.0.1:18090 --origins https://aplikacja.klient.pl --encryptionEnv PB_KLUCZ
```

## Polecenia i opcje

| Polecenie | Działanie |
|---|---|
| `serve --http ADRES:PORT` | serwer HTTP; `--origins` zawęża CORS (domyślnie `*`) |
| `migrate up` / `down N` / `create nazwa` / `collections` / `history-sync` | migracje schematu |
| `superuser upsert EMAIL HASŁO` | konto superusera (także `create`, `update`, `delete`, `otp`) |
| `--dir`, `--migrationsDir`, `--hooksDir`, `--publicDir` | katalogi projektu (opcje globalne, przed lub po podpoleceniu) |
| `--automigrate=false` | bez automatycznych migracji (np. przy odtwarzaniu kopii) |
| `--encryptionEnv ZMIENNA` | szyfruje ustawienia aplikacji (SMTP, OAuth) kluczem 32 znaków ze zmiennej |
| `--dev` | dziennik z zapytaniami SQL na konsoli — do diagnozy |

## Pułapki

- Lista zwraca pustą tablicę zamiast 403, gdy reguła jest wyrażeniem: rekordy niespełniające
  warunku są odfiltrowane. Pusta lista przy istniejących danych = sprawdź token i `listRule`.
- Niespełniona `createRule` daje 400 `Failed to create record.` bez wskazania pola — błąd jest
  w regule, nie w danych.
- `serve` pisze na start adres instalacyjny superusera z tokenem; dziennik serwera traktuj jak
  sekret albo zakładaj superusera wcześniej (`superuser upsert`).
- Zmiana pliku w `pb_hooks` restartuje serwer (`--hooksWatch` domyślnie włączone); żądanie wysłane
  w tej chwili może dostać błąd połączenia.
- Kopiowanie `pb_data` przy działającym serwerze daje niespójną bazę (WAL); kopię rób przez
  `POST /api/backups` albo po zatrzymaniu.

## Weryfikacja wyniku

`migrate up` bez błędu → `GET /api/health` („API is healthy.”) → test reguł dla dwóch kont
i niezalogowanego (`references/projektowanie-i-api.md`) → kopia przez API i próba odtworzenia →
`caddy` z TLS przed `127.0.0.1:<port>`. Frontend: SDK `pocketbase` z npm (`vite`, `shadcn`).

## Pliki paczki

- `scripts/pb-serwer.sh` — `start|stop <katalog>`: serwer w tle na wolnym porcie z plikami
  `pb.port`, `pb.pid`, `pb.log`; używaj w każdej próbie i teście.
- `scripts/pb-token-superusera.sh` — token superusera z hasła w pliku; gdy potrzebujesz API
  administracyjnego (kopie, schemat) w skrypcie.
- `assets/1760000000_notatki.js` — wzorcowa migracja kolekcji z regułami; punkt wyjścia własnej.
- `assets/main.pb.js` — wzorcowy hook walidujący i dwie trasy (publiczna i chroniona).
- `references/projektowanie-i-api.md` — czytaj przy kolekcjach `auth`, regułach właściciela
  rekordu, teście reguł, realtime, plikach, odtwarzaniu kopii i diagnozie błędów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pocketbase` · danaco-id-1097 · plik `SKILL.md`

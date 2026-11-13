---
skill: odoo
danaco-id: danaco-id-1094
program: odoo
plik: references/api.md
temat: "API Odoo 19: klucz API, JSON-2 z kodami błędów, XML-RPC jako rozwiązanie przejściowe i zasady poświadczeń"
---

# API

## Kiedy czytać ten plik

Gdy sklep, formularz, skrypt albo inny system ma czytać lub zapisywać dane w Odoo.

## Klucz API

Klucz tworzy użytkownik w interfejsie (formularz użytkownika, karta „Zabezpieczenia”, „Dodaj klucz API”) albo skrypt `scripts/klucz-api.py` przez `odoo shell`:

```bash
umask 077
odoo shell -c odoo.conf -d BAZA --no-http < scripts/klucz-api.py 2>/dev/null | grep '^KLUCZ=' | cut -d= -f2 > api.key
```

`odoo shell` wykonuje skrypt ze standardowego wejścia z gotowym `env` w 1–3 s; bez `env.cr.commit()` zmiany przepadają. Klucz ma datę ważności (skrypt: 1 dzień). Zapisuj go w pliku 600 lub zmiennej środowiska, nigdy w kodzie ani repozytorium. Integracja produkcyjna używa osobnego użytkownika z uprawnieniami do konkretnych modeli (np. odczyt i zapis `sale.order`), nie konta `danaco-official`.

## JSON-2

`POST /json/2/<model>/<metoda>` z nagłówkami `Authorization: bearer KLUCZ`, `X-Odoo-Database: BAZA` i `Content-Type: application/json`. Treść to argumenty nazwane metody oraz `ids` i `context`:

```bash
j2() { curl -s -w '\nHTTP %{http_code}\n' -X POST "http://127.0.0.1:PORT/json/2/$1/$2" \
  -H "Authorization: bearer $(cat api.key)" -H 'X-Odoo-Database: BAZA' -H 'Content-Type: application/json' -d "$3"; }
j2 res.partner search_read '{"domain": [["is_company", "=", true]], "fields": ["name", "city"], "context": {"lang": "pl_PL"}}'
j2 res.partner create '{"vals_list": [{"name": "Firma Testowa", "city": "Łódź", "is_company": true}]}'   # [id]
j2 danaco.rabat read '{"ids": [7], "fields": ["name", "partner_id", "kwota_po_rabacie"]}'
j2 danaco.rabat write '{"ids": [7], "vals": {"procent": 20}}'                                            # true
j2 danaco.rabat search_read '{"domain": [["partner_id.city", "=", "Łódź"]], "fields": ["name"]}'
```

`create` zwraca listę identyfikatorów, `read` pola relacyjne jako `[id, "nazwa"]`, `write` wartość `true`; wyszukiwanie po polu powiązanym (`partner_id.city`) działa. Pięć wywołań zajmuje łącznie ok. 0,2 s.

### Kody błędów (zmierzone)

| Sytuacja | HTTP | `message` |
|---|---|---|
| zły albo wygasły klucz | 401 | `Invalid apikey` |
| `ValidationError` z `@api.constrains` | 422 | `Rabat musi mieścić się w przedziale 0–100%.` |
| naruszenie `models.Constraint` | 422 | `The operation cannot be completed: Kwota nie może być ujemna.` |
| metoda modelu (`search_count`) z `ids` | 422 | `cannot call danaco.rabat.search_count with ids` |
| nieistniejący model | 404 | `the model 'nie.ma.modelu' does not exist` |

Odpowiedź błędu zawiera pole `debug` z pełnym śladem stosu: nie przekazuj jej klientom końcowym. Inne ścieżki pod `/json/2/` dają 404 z podpowiedzią `Did you mean POST /json/2/<model>/<method>?`. Wersje językowe etykiet (etapy CRM, nazwy) zależą od `context.lang` użytkownika API.

## XML-RPC

Działa nadal (zmierzone: `common.version()` zwraca `19.0`, `authenticate` zwraca identyfikator użytkownika, `execute_kw` wykonuje `create` i `search_read`), ale każde wywołanie zapisuje w dzienniku ostrzeżenie `The /xmlrpc, /xmlrpc/2 and /jsonrpc endpoints are deprecated in Odoo 19 and scheduled for removal in Odoo 22`. Nowe integracje pisz na JSON-2; starszych klientów zostaw i wycisz ostrzeżenie opcją `--log-handler odoo.addons.rpc.controllers.xmlrpc:ERROR`.

```python
import xmlrpc.client
U, DB = "http://127.0.0.1:PORT", "BAZA"
common = xmlrpc.client.ServerProxy(f"{U}/xmlrpc/2/common")
uid = common.authenticate(DB, "admin", HASLO, {})
modele = xmlrpc.client.ServerProxy(f"{U}/xmlrpc/2/object")
modele.execute_kw(DB, uid, HASLO, "res.partner", "search_read", [[["is_company", "=", True]]], {"fields": ["name", "city"]})
```

`execute_kw` obsługuje cały ORM: `create`, `read`, `write`, `unlink`, `search`, `search_read`, `search_count`.

## Zasada poświadczeń

Hasło `admin` z przykładów to wartość próbnej instancji. Na wdrożeniu poświadczenia API (login, hasło albo klucz) są sekretem takim jak hasło bazy: zmienna środowiskowa aplikacji integrującej, plik 600, nigdy kod w repozytorium.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odoo` · danaco-id-1094 · plik `references/api.md`

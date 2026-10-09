---
name: odoo
description: "Odoo 19 Community (odoo-bin, Python 3.12, 638 modułów) na serwerze Danaco — ERP: kontakty, CRM, sprzedaż, zakupy, magazyn, księgowość z polską lokalizacją (l10n_pl, faktury XML FA(3) i klient API KSeF v2 w l10n_pl_edi, weryfikacja rachunków z białą listą), strona i sklep, POS, kadry oraz moduły OCA pms (nieruchomości). Instancja zawsze w katalogu projektu z własną bazą PostgreSQL: db init z językiem i krajem, API JSON-2 z kluczem (XML-RPC przestarzałe od 19), odoo shell do skryptów ORM, db dump/load/duplicate/drop, neutralize, module install/upgrade, własne moduły z testami i tłumaczeniami. Sięgaj po ten skill przy „system ERP albo CRM dla klienta”, „Odoo z polską księgowością”, „faktura FA(3) albo KSeF w Odoo”, „integracja sklepu z Odoo przez API”, „kopia bazy Odoo do testów”, „własny moduł Odoo”."
license: LGPL-3.0 (Odoo Community) — bez ograniczeń użycia komercyjnego, w tym budowania własnych modułów zamkniętych (LGPL, nie GPL/AGPL — mniej restrykcyjne niż np. `listmonk`).
---

# Odoo 19 Community — ERP w katalogu projektu

`odoo` to nakładka na `odoo-bin` z wydania Odoo 19.0 Community ze środowiskiem Pythona 3.12. Na serwerze nie
działa żadna stała instancja: każdy projekt stawia własną — plik konfiguracji, katalog danych (`data_dir`),
baza w PostgreSQL i rola bez uprawnień superużytkownika. Wszystkie liczby poniżej pochodzą z prób
z 29.09.2026 przy obciążeniu serwera (load average) 60–100.

## 1. Do czego służy i kiedy go używać

- **ERP/CRM dla klienta**: kontakty, szanse sprzedaży, oferty i zamówienia, zakupy, magazyn, faktury
  i księgowość, strona WWW i sklep, POS, kadry — interfejs po polsku (`--language pl_PL`).
- **Polska księgowość i e-faktury**: `l10n_pl` (plan kont, podatki, znaczniki pól JPK_V7), a z nim
  automatycznie `l10n_pl_edi` (XML FA(3), wysyłka przez API KSeF v2, pobieranie faktur kosztowych, UPO),
  `l10n_pl_edi_jst` (faktury dla jednostek samorządu) i `l10n_pl_bank_verification` (sprawdzenie pary NIP–rachunek
  w rządowym API przy płatnościach PL→PL powyżej 15 000 zł). Przepisy 15–16.
- **Integracje**: JSON-2 (`POST /json/2/<model>/<metoda>` z kluczem API) — sklep, formularze, synchronizacja
  z innymi systemami. XML-RPC nadal działa, ale w Odoo 19 każde wywołanie zapisuje w dzienniku ostrzeżenie
  o usunięciu tych punktów w Odoo 22.
- **Administracja z wiersza poleceń**: kopie z plikami, duplikaty, neutralizacja kopii produkcyjnej,
  instalacja i aktualizacja modułów, skrypty ORM (`odoo shell`), testy i tłumaczenia modułów.
- **Nieruchomości**: moduły OCA `pms_*` (obiekty, pokoje, udogodnienia, usługi) — przepis 17.

### Czego ta instalacja nie ma

- **Pliku JPK_V7**: żaden moduł nie generuje JPK; `l10n_pl` dostarcza tylko znaczniki podatkowe (K_19, K_17,
  K_15…) odpowiadające polom JPK_V7 — plik trzeba zbudować własnym modułem albo w programie księgowym.
- **Części modułów OCA pms**: `pms_sale` i `pms_website_sale` potrzebują `web_timeline`, `pms_contract` —
  `contract`, `pms_account_asset` — `account_asset_management`; tych modułów OCA na serwerze nie ma.
- **Modułów Enterprise** (np. raportów księgowych Enterprise) — to wydanie Community.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Sam newsletter i listy mailingowe | `listmonk` |
| Blog, strona z treściami, płatne subskrypcje treści | `ghost` (skill `node24-i-ghost`) |
| Sklep jako główny produkt, bez ERP | skill `medusa-wzorzec` |
| Księgowość w plikach tekstowych, raporty z wiersza poleceń | `hledger` |
| Pojedyncza baza danych bez logiki biznesowej | PostgreSQL (skill `administracja-baz-danych`) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `odoo` → `/danaco-nexus/danaco-programs/bin/odoo` (skrypt `sh`: `exec /danaco-nexus/danaco-programs/aplikacje/odoo/srodowisko/bin/python /danaco-nexus/danaco-programs/aplikacje/odoo/program/odoo-bin "$@"`) |
| Wersja | `odoo --version` → `Odoo Server 19.0` |
| Moduły | `/danaco-nexus/danaco-programs/aplikacje/odoo/program/addons` (638 katalogów) |
| Python z lxml i bibliotekami Odoo | `/danaco-nexus/danaco-programs/aplikacje/odoo/srodowisko/bin/python` |
| Konfiguracja ruff dla kodu Odoo | `/danaco-nexus/danaco-programs/aplikacje/odoo/program/ruff.toml` (z runbota Odoo, dla ruff ≥ 0.16.1; na serwerze ruff 0.16.7) |
| Moduły OCA pms 19.0 (AGPL-3) | `/danaco-nexus/danaco-programs/aplikacje/oca-pms/program` (11 modułów `pms_*`) |
| Schemat FA(3) | `…/addons/l10n_pl_edi/data/fa3_schema.xsd`, szablon `fa3_template.xml` |
| Klient KSeF | `…/addons/l10n_pl_edi/tools/ksef_api_service.py`, podpis XAdES `xades_signer.py` |
| PostgreSQL | `initdb`, `pg_ctl`, `createuser`, `psql`, `pg_dump` (PostgreSQL 18.6) z `/danaco-nexus/danaco-programs/bin` |
| Rejestr | wpis `odoo` w `/danaco-nexus/danaco-programs/katalog/rejestr/web.json`; `kiedy_NIE_uzywac`: nie uruchamiać na stałe z katalogu programów, baza i dane w projekcie |
| Materiały skilla | `references/moduly-i-integracja.md`, `references/bezpieczenstwo-i-licencje-modulow.md` |

## 3. Pliki tymczasowe i pamięć podręczna

- **`data_dir`** (filestore: załączniki, pakiety zasobów, sesje) ustawiaj zawsze — w projekcie albo w próbach
  w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`). Bez niego Odoo pisze do `~/.local/share/Odoo`, czyli przez
  dowiązanie do `/danaco-nexus/danaco-cache/konta/$USER/local/share/Odoo` — katalogu wspólnego dla wszystkich projektów konta.
- Filestore rośnie z modułami: baza CRM miała 0,3 MB plików, po instalacji `sale_management` — 3,6 MB.
- Klaster PostgreSQL do prób zakładaj w `$TMPDIR` (port 18xxx, gniazdo w katalogu próby) i usuwaj po pracy
  (przepis 18). Bazy: 26 MB po `db init`, 40 MB z CRM, 52 MB z polską księgowością.
- `odoo.conf`, pliki z hasłem administratora i kluczem API — prawa 600, poza repozytorium.

## 4. Przegląd opcji i podkomend

| Podkomenda (`odoo help`) | Działanie |
|---|---|
| `server` (domyślna), `start` | serwer HTTP; `start` — szybki start z domyślnymi opcjami |
| `db init/load/dump/duplicate/rename/drop` | bazy razem z filestore; opcje połączenia albo `-c` **przed** nazwą operacji |
| `module install/upgrade/uninstall/force-demo` | moduły; `-c` i `-d` **po** nazwie operacji |
| `i18n import/export/loadlang` | tłumaczenia i języki |
| `shell` | Python z gotowym `env` (ORM), interaktywnie albo skrypt ze stdin |
| `neutralize` | wyłącza pocztę, zadania cykliczne i integracje w kopii bazy |
| `scaffold`, `cloc` | szkielet modułu, liczenie linii kodu |
| `populate`, `obfuscate` | dane testowe przez powielanie, zaciemnianie danych |
| `deploy`, `genproxytoken`, `upgrade_code` | moduł na zdalną instancję, token proxy, przepisywanie kodu przy migracji |

| Opcja | Znaczenie |
|---|---|
| `db init --language pl_PL --country PL --username U --password H` | nowa baza z minimalnym zestawem modułów; `--with-demo`, `--force` (usuń istniejącą) |
| `db load [-f] [-n] [--move] [BAZA] PLIK` | odtwarza zip albo zrzut `pg_dump` (także z URL); `-n` neutralizuje, `--move` zachowuje UUID |
| `module upgrade --outdated all` | aktualizuje tylko moduły z nowszą wersją na dysku |
| `-i`, `-u`, `--stop-after-init` | instalacja/aktualizacja przy starcie serwera i zakończenie |
| `--with-demo` / `--without-demo` | w 19 dane demonstracyjne są domyślnie wyłączone |
| `--skip-auto-install` | pomija moduły instalowane automatycznie |
| `--test-enable`, `--test-tags SPEC` | testy (implikują zakończenie po inicjalizacji); SPEC np. `/moduł`, `:Klasa.test_metoda` |
| `--dev=all` | tryb programisty: `access`, `reload`, `qweb`, `xml` |
| `--workers N`, `--max-cron-threads` (2) | procesy HTTP (0 = tryb wątkowy), wątki zadań cyklicznych |
| `--limit-memory-soft/-hard`, `--limit-time-cpu` (60), `--limit-time-real` (120) | limity na proces i żądanie |
| `--proxy-mode` | nagłówki od zaufanego proxy (Caddy) |
| `--log-handler LOGGER:POZIOM`, `--log-level`, `--logfile` | dziennik |

## 5. Przepisy krok po kroku

Wspólne: `W="$TMPDIR/odoo"; cd "$W"`, PostgreSQL na 127.0.0.1:18551, Odoo na 127.0.0.1:18560.

### Przepis 1. Prywatny klaster i rola bez uprawnień superużytkownika

```bash
mkdir -p "$W/pg" "$W/dane"
initdb -D "$W/pg/dane" -U postgres --auth=trust -E UTF8 --locale=C.UTF-8 >/dev/null
pg_ctl -D "$W/pg/dane" -l "$W/pg/log.txt" -o "-p 18551 -k $W/pg -c listen_addresses=127.0.0.1" -w start
createuser -h 127.0.0.1 -p 18551 -U postgres --createdb odoo_projekt
```

Odoo odmawia pracy jako superużytkownik `postgres`; rola z `--createdb` wystarcza do zakładania i usuwania baz.
`trust` tylko w klastrze próbnym — w projekcie rola z hasłem i `db_password` w pliku konfiguracji.

### Przepis 2. Plik konfiguracji instancji

```ini
[options]
addons_path = /danaco-nexus/danaco-programs/aplikacje/odoo/program/addons
data_dir = /sciezka/projektu/odoo-dane
db_host = 127.0.0.1
db_port = 18551
db_user = odoo_projekt
http_interface = 127.0.0.1
http_port = 18560
list_db = False
log_level = warn
```

`chmod 600 odoo.conf`. Plik czytają serwer i wszystkie podkomendy (`db`, `module`, `i18n`, `shell`, `neutralize`).
Wpis `db_password = False` daje ostrzeżenie `option db_password reads 'False' … isn't a boolean option, skip` — bez
hasła pomiń linię. Własne moduły dopisuj do `addons_path` po przecinku (przepis 12).

### Przepis 3. Nowa baza: `db init` z językiem, krajem i hasłem

```bash
umask 077; head -c 18 /dev/urandom | base64 | tr -d '/+=' > admin.haslo
odoo db -c odoo.conf init --language pl_PL --country PL --username admin --password "$(cat admin.haslo)" ksiegowosc
```

Wynik: 15 s, 160 MB RAM, 14 modułów (`base`, `web`, `base_setup`, `api_doc`, `rpc`, `auth_totp`, `auth_passkey`…),
baza 26 MB, język `pl_PL` aktywny i ustawiony administratorowi, firma z krajem PL i walutą PLN. To najczystszy
start: bez domyślnego `admin`/`admin`, a kolejne moduły dokłada się przepisem 11.

### Przepis 4. Baza z modułami w jednym kroku

```bash
A=/danaco-nexus/danaco-programs/aplikacje/odoo/program/addons
nice -n 10 odoo --addons-path=$A --db_host=127.0.0.1 --db_port=18551 --db_user=odoo_projekt -d crm_proba \
  -i base,contacts,crm --load-language=pl_PL --data-dir="$W/dane" --stop-after-init --log-level=warn
```

Wynik: 86 s, 172 MB RAM, trzy wskazane moduły pociągnęły 44 (m.in. `mail`, `calendar`, `portal`, `sms`,
`crm_iap_mine`, `phone_validation`, `google_gmail`, `microsoft_outlook`); baza 40 MB. Wcześniejsza próba z
`-i base,web,contacts` — 28 modułów. Konto administratora: `admin`/`admin` — zmień od razu. W Odoo 19 dane
demonstracyjne są domyślnie wyłączone; stary zapis `--without-demo=all` daje ostrzeżenie `invalid boolean value: 'all'`.

### Przepis 5. Serwer, stan i panel logowania

```bash
nohup odoo -c odoo.conf -d crm_proba --workers=0 > serwer.log 2>&1 & echo $! > serwer.pid
timeout 180 bash -c 'until curl -s -o /dev/null http://127.0.0.1:18560/web/health; do sleep 1; done'
curl -s http://127.0.0.1:18560/web/health                         # {"status": "pass"}  (200)
curl -s 'http://127.0.0.1:18560/web/health?db_server_status=1'    # {"status": "pass", "db_server_status": true}
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18560/web/login     # 200
```

Serwer na gotowej bazie odpowiadał po ok. 2 s. `/web/health` nie wymaga logowania — nadaje się do monitoringu;
z `db_server_status=1` sprawdza też połączenie z PostgreSQL (przy błędzie kod 500). `/doc` (moduł `api_doc`:
dokumentacja modeli, pól i metod z konsolą do wywołań) przekierowuje niezalogowanych na `/web/login` (303).
Zatrzymanie: `kill $(cat serwer.pid)`; potem `curl` zwraca kod 000.

### Przepis 6. Klucz API przez `odoo shell`

```python
# klucz.py
import datetime
klucz = env["res.users.apikeys"].with_user(env.ref("base.user_admin"))._generate(
    "rpc", "agent-proba", datetime.datetime.now() + datetime.timedelta(days=1))
env.cr.commit()
print("KLUCZ=" + klucz)
```

```bash
umask 077
odoo shell -c odoo.conf -d crm_proba --no-http < klucz.py 2>/dev/null | grep '^KLUCZ=' | cut -d= -f2 > api.key
wc -c < api.key        # 41: 40 znaków i koniec linii
```

`odoo shell` wykonuje skrypt ze stdin z gotowym `env` i kończy pracę (1–3 s); bez `env.cr.commit()` zmiany
przepadają. Klucz ma datę ważności. W interfejsie: formularz użytkownika → karta „Zabezpieczenia” →
„Dodaj klucz API”.

### Przepis 7. JSON-2 API: odczyt, zapis i błędy

```bash
j2() { curl -s -w '\nHTTP %{http_code}\n' -X POST "http://127.0.0.1:18560/json/2/$1/$2" \
  -H "Authorization: bearer $(cat api.key)" -H 'X-Odoo-Database: crm_z_kopii' \
  -H 'Content-Type: application/json' -d "$3"; }
j2 res.partner search_read '{"domain": [["is_company", "=", true]], "fields": ["name", "city"], "context": {"lang": "pl_PL"}}'
j2 danaco.rabat create '{"vals_list": [{"name": "Stały klient", "partner_id": 6, "procent": 12.5, "kwota": 4000}]}'  # [7]
j2 danaco.rabat read '{"ids": [7], "fields": ["name", "partner_id", "kwota_po_rabacie"]}'
j2 danaco.rabat write '{"ids": [7], "vals": {"procent": 20}}'                                                     # true
j2 danaco.rabat search_read '{"domain": [["partner_id.city", "=", "Łódź"]], "fields": ["name", "kwota_po_rabacie"]}'
```

Wyniki: `[{"id": 6, "name": "Firma Testowa Sp. z o.o.", "city": "Łódź"}, …]`; `create` zwraca listę id,
`read` — `"partner_id": [6, "Firma Testowa Sp. z o.o."]` i pole wyliczane `3500.0`, a po `write` wyszukiwanie po
polu powiązanym (`partner_id.city`) zwraca `3200.0`. Treść żądania to argumenty nazwane metody oraz `ids`
i `context`. Kody błędów:

| Sytuacja | HTTP | `message` w odpowiedzi |
|---|---|---|
| zły klucz | 401 | — |
| `ValidationError` z `@api.constrains` | 422 | `Rabat musi mieścić się w przedziale 0–100%.` |
| naruszenie `models.Constraint` | 422 | `The operation cannot be completed: Kwota nie może być ujemna.` |
| metoda modelu (`search_count`) z `ids` | 422 | `cannot call danaco.rabat.search_count with ids` |
| nieistniejący model | 404 | `the model 'nie.ma.modelu' does not exist` |

Odpowiedź błędu zawiera też pole `debug` z pełnym śladem stosu — nie przekazuj jej klientom końcowym.
Na innych ścieżkach `/json/2/…` kontroler odpowiada 404 z podpowiedzią `Did you mean POST /json/2/<model>/<method>?`.

### Przepis 8. XML-RPC dla starszych integracji

```python
import xmlrpc.client
U, DB = "http://127.0.0.1:18560", "crm_proba"
common = xmlrpc.client.ServerProxy(f"{U}/xmlrpc/2/common")
print(common.version()["server_version"])                      # 19.0
uid = common.authenticate(DB, "admin", "admin", {})             # 2
m = xmlrpc.client.ServerProxy(f"{U}/xmlrpc/2/object")
pid = m.execute_kw(DB, uid, "admin", "res.partner", "create", [{"name": "Firma Testowa Sp. z o.o.", "city": "Łódź", "is_company": True}])
lid = m.execute_kw(DB, uid, "admin", "crm.lead", "create", [{"name": "Zapytanie o wdrożenie", "partner_id": pid, "expected_revenue": 25000}])
print(m.execute_kw(DB, uid, "admin", "crm.lead", "search_read", [[["id", "=", lid]]],
                   {"fields": ["name", "stage_id", "expected_revenue", "type"]}))
```

Wynik: partner `6`, szansa `'stage_id': [1, 'New'], 'type': 'opportunity'`. Nazwy etapów są w języku użytkownika
API — dla polskich przekaż `{"context": {"lang": "pl_PL"}}`. Każde wywołanie zapisuje w dzienniku serwera:
`The /xmlrpc, /xmlrpc/2 and /jsonrpc endpoints are deprecated in Odoo 19 and scheduled for removal in Odoo 22`.
Nowe integracje pisz na JSON-2; w przejściowym okresie wycisz ostrzeżenia opcją
`--log-handler odoo.addons.rpc.controllers.xmlrpc:ERROR`.

### Przepis 9. Kopia z plikami: `db dump` i `db load`

```bash
odoo db -c odoo.conf dump crm_proba "$W/kopia.zip"
unzip -p "$W/kopia.zip" manifest.json | head -12       # odoo_dump, db_name, version 19.0, pg_version, modules
odoo db -c odoo.conf load -n crm_z_kopii "$W/kopia.zip"
```

Wynik: zrzut 0,9 s, archiwum 1,19 MB (`dump.sql`, `manifest.json`, filestore); `manifest.json` wymienia wersję
każdego modułu — sprawdzisz nim zgodność przed odtworzeniem w innej instalacji. `load -n` trwało 3 s i zostawiło
`database.is_neutralized = true` w `ir_config_parameter`. Sam `pg_dump` pomija załączniki z `data_dir`.

### Przepis 10. Kopia produkcji do testów

```bash
odoo db -c odoo.conf duplicate crm_proba crm_kopia
odoo neutralize -c odoo.conf -d crm_kopia            # … Neutralization finished
```

Duplikat z filestore i neutralizacja zajęły razem 2,4 s. Neutralizacja (`base/data/neutralize.sql`) wyłącza serwery
poczty wychodzącej razem z ich hasłami, zadania cykliczne i webhooki, a każdy moduł może dołożyć własny
`data/neutralize.sql` — moduł `l10n_pl_edi` dokłada swój skrypt: usuwa certyfikat i tokeny KSeF i przełącza
`l10n_pl_edi_ksef.mode` na `test`. Kopia produkcji bez tego kroku może wysłać klientom pocztę albo faktury.

### Przepis 11. Moduły z wiersza poleceń

```bash
odoo module install -c odoo.conf -d crm_kopia sale_management
odoo module upgrade -c odoo.conf -d crm_kopia --outdated all
psql -h 127.0.0.1 -p 18551 -U odoo_projekt -d crm_kopia -Atc "select count(*) from ir_module_module where state='installed'"
```

`sale_management` instalował się 21 s (44 → 65 modułów). `upgrade --outdated all` zaktualizował tylko moduł
z podniesioną wersją w manifeście (3,9 s). Kolejność ma znaczenie: `odoo module -c odoo.conf install …` kończy się
`invalid choice: 'odoo.conf' (choose from install, upgrade, uninstall, force-demo)`, kod 2. Podkomenda `module`
nie przyjmuje `--db_host`/`--db_port` — połączenie tylko z `-c`.

### Przepis 12. Własny moduł: od szkieletu do modelu

```bash
odoo scaffold danaco_rabaty "$W/moduly"
```

Szkielet: `__manifest__.py`, `__init__.py`, `models/models.py`, `controllers/controllers.py`, `views/views.xml`,
`views/templates.xml`, `security/ir.model.access.csv`, `demo/demo.xml`. Model w `models.py` jest zakomentowany,
a plik uprawnień wyłączony w `data` manifestu — bez tych zmian moduł niczego nie robi. Działająca wersja:

```python
# models/models.py
from odoo import api, fields, models
from odoo.exceptions import ValidationError

class DanacoRabat(models.Model):
    _name = "danaco.rabat"
    _description = "Rabat dla klienta"

    name = fields.Char("Nazwa", required=True)
    partner_id = fields.Many2one("res.partner", "Klient")
    procent = fields.Float("Rabat %")
    kwota = fields.Float("Kwota zamówienia")
    kwota_po_rabacie = fields.Float("Po rabacie", compute="_compute_kwota_po_rabacie", store=True)

    _kwota_dodatnia = models.Constraint("CHECK(kwota >= 0)", "Kwota nie może być ujemna.")

    @api.depends("procent", "kwota")
    def _compute_kwota_po_rabacie(self):
        for r in self:
            r.kwota_po_rabacie = r.kwota * (1 - r.procent / 100)

    @api.constrains("procent")
    def _check_procent(self):
        for r in self:
            if not 0 <= r.procent <= 100:
                raise ValidationError(self.env._("Rabat musi mieścić się w przedziale 0–100%."))
```

Manifest: `"version": "19.0.1.0.0"`, `"license": "LGPL-3"`, `"author": "…"`, `"depends": ["base"]`,
`"data": ["security/ir.model.access.csv", "views/views.xml"]`; w CSV wiersz
`access_danaco_rabat_user,danaco.rabat.user,model_danaco_rabat,base.group_user,1,1,1,1`; w `views.xml` widok
`<list editable="bottom">`, akcja `ir.actions.act_window` i `menuitem`. Instalacja przepisem 11 z katalogiem
`moduly` w `addons_path` trwała 3,7 s, a w bazie powstało ograniczenie `danaco_rabat_kwota_dodatnia`.
W Odoo 19 ograniczenia SQL definiuje się przez `models.Constraint` — stare `_sql_constraints` daje ostrzeżenie
`Model attribute '_sql_constraints' is no longer supported, please define models.Constraint on the model.` Brak klucza `author`
w manifeście — ostrzeżenie `Missing author key` przy każdym ładowaniu. `odoo cloc -p moduly/danaco_rabaty`:
49 linii, 43 kodu.

### Przepis 13. Testy modułu

```python
# tests/__init__.py: from . import test_rabat
# tests/test_rabat.py
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged

@tagged("post_install", "-at_install")
class TestRabat(TransactionCase):
    def test_kwota_po_rabacie(self):
        r = self.env["danaco.rabat"].create({"name": "Stały klient", "procent": 10, "kwota": 2500})
        self.assertAlmostEqual(r.kwota_po_rabacie, 2250.0)

    def test_procent_poza_zakresem(self):
        with self.assertRaises(ValidationError):
            self.env["danaco.rabat"].create({"name": "Błąd", "procent": 120, "kwota": 100})
```

```bash
odoo -c odoo-dev.conf -d crm_z_kopii -u danaco_rabaty --test-tags /danaco_rabaty --stop-after-init
echo $?
```

Wynik: `0 failed, 0 error(s) of 3 tests when loading database 'crm_z_kopii'`, całość 3,6 s. Po celowym błędzie
w asercji: `FAIL: TestRabat.test_kwota_po_rabacie`, `AssertionError: 2250.0 != 2200.0`, `1 failed … of 3 tests`
i kod wyjścia 1 — wystarcza do CI. `TransactionCase` wycofuje zmiany, ale sekwencje id rosną (kolejny rekord
dostał id 7). Testy uruchamiaj na kopii bazy, nigdy na produkcji.

### Przepis 14. Tłumaczenia modułu

```bash
odoo i18n export -c odoo-dev.conf -d crm_z_kopii -l pl_PL -o - danaco_rabaty > rabaty-pl.po
grep -c '^msgid' rabaty-pl.po        # 16
```

Plik zawiera etykiety pól, nazwy menu i akcji oraz komunikaty z `self.env._()` (oznaczone `#. odoo-python`).
Bez `-o` Odoo zapisuje pliki do katalogu `i18n` każdego modułu; przy ładowaniu języka `pl_PL` Odoo czyta
`i18n/pl.po`. Teksty w kodzie są językiem źródłowym — w module pisanym po polsku `msgstr` zostają puste.
Kolejne języki bazy: `odoo i18n loadlang -c odoo.conf -d BAZA -l de_DE`.

### Przepis 15. Polska księgowość

```bash
nice -n 10 odoo module install -c odoo.conf -d ksiegowosc l10n_pl
psql … -d ksiegowosc -Atc "select chart_template from res_company"      # pl
psql … -d ksiegowosc -Atc "select count(*) from account_account; select count(*) from account_tax"
```

Na bazie z przepisu 3: 43,5 s, 194 MB RAM, 14 → 56 modułów, plan kont `pl` (242 konta, 29 podatków), baza 52 MB.
Automatycznie doszły `account`, `account_edi_ubl_cii`, `base_vat`, `base_iban`, `certificate`, `l10n_pl_edi`,
`l10n_pl_edi_jst` i `l10n_pl_bank_verification` (mają `auto_install`). Firma miała już kraj PL (przepis 3),
więc plan kont przypisał się sam — sprawdza to pierwsze zapytanie.

### Przepis 16. Faktura i XML FA(3) z walidacją schematem

```python
# faktura.py — odoo shell -c odoo.conf -d ksiegowosc --no-http < faktura.py
firma = env.company
firma.partner_id.write({"vat": "PL5260250274", "street": "ul. Prosta 1", "city": "Warszawa", "zip": "00-001",
                        "country_id": env.ref("base.pl").id, "name": "Danaco Próba Sp. z o.o."})
klient = env["res.partner"].create({"name": "Klient Testowy S.A.", "is_company": True, "vat": "PL1234567883",
                                    "street": "ul. Piotrkowska 100", "city": "Łódź", "zip": "90-001",
                                    "country_id": env.ref("base.pl").id})
vat23 = env["account.tax"].search([("type_tax_use", "=", "sale"), ("amount", "=", 23),
                                   ("company_id", "=", firma.id)], limit=1)
f = env["account.move"].create({"move_type": "out_invoice", "partner_id": klient.id, "invoice_line_ids": [
    (0, 0, {"name": "Wdrożenie systemu", "quantity": 1, "price_unit": 1000.0, "tax_ids": [(6, 0, vat23.ids)]})]})
f.action_post()
print(f.name, f.amount_untaxed, f.amount_tax, f.amount_total, f._l10n_pl_edi_check_mandatory_fields())
open("fa3.xml", "w").write(f._l10n_pl_edi_render_xml())
env.cr.commit()
```

Wynik: `FV/2026/00001 1000.0 230.0 1230.0 {}`, plik 2,3 KB: `<KodFormularza kodSystemowy="FA (3)" wersjaSchemy="1-0E">`,
NIP-y sprzedawcy i nabywcy, `P_13_1` 1000.00, `P_14_1` 230.00, `P_15` 1230.00, `RodzajFaktury` VAT, wiersz
z `P_12` 23. `_l10n_pl_edi_check_mandatory_fields()` sprawdza NIP i adres firmy (kraj, ulica, miasto) — pusty
słownik oznacza komplet. NIP-y w próbie mają poprawną cyfrę kontrolną (wagi 6, 5, 7, 2, 3, 4, 5, 6, 7, suma
modulo 11) — `base_vat` sprawdza numer przy zapisie partnera i przy błędnym zgłasza `ValidationError`.

```python
# waliduj_fa3.py — /danaco-nexus/danaco-programs/aplikacje/odoo/srodowisko/bin/python waliduj_fa3.py fa3.xml
import sys
from lxml import etree
xsd = "/danaco-nexus/danaco-programs/aplikacje/odoo/program/addons/l10n_pl_edi/data/fa3_schema.xsd"
schema = etree.XMLSchema(etree.parse(xsd, etree.XMLParser(no_network=False)))
doc = etree.parse(sys.argv[1])
if schema.validate(doc):
    print("FA(3) zgodna ze schematem")
else:
    for e in schema.error_log:
        print(f"linia {e.line}: {e.message}")
    sys.exit(1)
```

Wynik: `FA(3) zgodna ze schematem` (0,3 s). Po usunięciu `<P_2>`: `linia 34: Element '…P_13_1': This element is
not expected. Expected is ( …P_2 ).`, kod 1. Schemat importuje typy z `crd.gov.pl`, dlatego parser potrzebuje
`no_network=False` i dostępu do sieci; bez sieci pobierz pliki `StrukturyDanych_v10-0E.xsd`,
`ElementarneTypyDanych_v10-0E.xsd` i dalsze zależności i podmień `schemaLocation` na ścieżki lokalne.

### Przepis 17. Moduły OCA pms (nieruchomości)

```bash
sed "s#^addons_path = .*#addons_path = /danaco-nexus/danaco-programs/aplikacje/odoo/program/addons,/danaco-nexus/danaco-programs/aplikacje/oca-pms/program#" \
  odoo.conf > odoo-pms.conf
odoo db -c odoo-pms.conf init --language pl_PL --country PL nieruchomosci
odoo module install -c odoo-pms.conf -d nieruchomosci pms_base pms_crm
```

Wynik: `db init` 13 s, instalacja 23,7 s (169 MB RAM, 49 modułów); nowe modele `pms.property`, `pms.room`,
`pms.room.type`, `pms.amenity`, `pms.amenity.type`, `pms.service`, `pms.stage`, `pms.tag`, `pms.team`.
`pms_sale` kończy się kodem 1: `Próbujesz zainstalować moduł "pms_sale", który jest zależny od "web_timeline". Ale tego
drugiego modułu nie ma w twoim systemie.` Instalowalne z tego zestawu: `pms_base`, `pms_account`, `pms_crm`,
`pms_project`, `pms_stock`, `pms_purchase`, `pms_website`. Licencja AGPL-3 — sekcja 11.

### Przepis 18. Zatrzymanie i sprzątanie

```bash
kill $(cat serwer.pid)
odoo db -c odoo.conf drop ksiegowosc              # baza i jej katalog w filestore
pg_ctl -D "$W/pg/dane" -m fast -w stop
rm -rf "$W/pg" "$W/dane" "$W/api.key" "$W/admin.haslo"
ss -ltn | grep -E ':18551|:18560' || echo porty wolne
```

`db drop` usuwa bazę razem z katalogiem `filestore/<baza>` (0,6 s). Instancje próbne nie mogą zostać w tle:
zajmują porty, a każdy proces Odoo w próbach zajmował 120–200 MB pamięci.

## 6. Integracja z innymi programami serwera

- **KSeF w praktyce** (z kodu `l10n_pl_edi`, bez połączenia z KSeF w próbach): integrację włącza certyfikat KSeF
  wskazany w ustawieniach firmy (`l10n_pl_edi_certificate`); uwierzytelnienie podpisem XAdES albo tokenem;
  wysyłka faktury z kreatora wysyłki (`account.move.send`; faktura dostaje status `sent`, numer referencyjny
i załącznik XML). Adres API zależy od
  parametru systemowego `l10n_pl_edi_ksef.mode`: domyślnie `prod` → `https://api.ksef.mf.gov.pl/v2`, `test` →
  `https://api-test.ksef.mf.gov.pl/v2`. Zadania cykliczne: sprawdzanie statusu faktur co tydzień, pobieranie faktur
  kosztowych co 3 godziny, odnawianie tokenów co 6 dni. Pierwsze wdrożenie zawsze w trybie `test`.
- **`caddy`**: HTTPS przed `127.0.0.1:PORT`; w `odoo.conf` wtedy `proxy_mode = True`, a `list_db = False`.
- **`hurl`**: testy dymne instancji w CI — `/web/health` 200, `/json/2/…` z kluczem (kody z przepisu 7).
- **`listmonk`**: kontakty z Odoo (JSON-2 `search_read`) do list mailingowych; oba systemy na osobnych bazach.
- **PostgreSQL** (`psql`, skill `administracja-baz-danych`): zapytania kontrolne jak w przepisach; kopia samej
  bazy — `pg_dump`, pełna kopia — `odoo db dump`.
- **`ruff` i `bramka`**: kod modułów sprawdza `ruff check --config /danaco-nexus/danaco-programs/aplikacje/odoo/program/ruff.toml moduly/`
  (moduł z przepisu 12: `All checks passed!`). Testy Odoo nie są testami pytest — `bramka` ich nie uruchomi;
  w CI wywołuj przepis 13 na świeżej bazie i sprawdzaj kod wyjścia.
- **`references/`**: szczegóły modułów, bezpieczeństwa i licencji modułów zewnętrznych.

## 7. Wydajność

| Pomiar (29.09.2026, load average 60–100) | Wynik |
|---|---|
| `db init` pl_PL/PL | 13–15 s, 160 MB RAM, 14 modułów, baza 26 MB |
| `-i base,contacts,crm --load-language=pl_PL` | 86 s, 172 MB RAM, 44 moduły, baza 40 MB |
| `module install l10n_pl` | 43,5 s, 194 MB RAM, +42 moduły, baza 52 MB |
| `module install sale_management` | 21 s, +21 modułów |
| `module install pms_base pms_crm` | 23,7 s, 169 MB RAM |
| własny moduł: instalacja / testy / `upgrade --outdated all` | 3,7 s / 3,6 s / 3,9 s |
| `db dump` / `db load -n` / `duplicate` + `neutralize` / `db drop` | 0,9 s / 3,1 s / 2,4 s / 0,6 s |
| start serwera na gotowej bazie | ok. 2 s |
| `odoo shell` ze skryptem | 1–3 s |
| JSON-2: pięć wywołań | 0,2 s razem |

- Instalacja modułów to tysiące zapytań SQL: `nice -n 10`, jedna instalacja naraz na klaster, `timeout` z zapasem.
- Produkcja: `--workers` > 0 (procesy), limity `limit_memory_soft/hard` i `limit_time_*`, PostgreSQL lokalnie.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Odoo odmawia pracy jako `postgres` | superużytkownik bazy | rola `createuser --createdb` (przepis 1) |
| `invalid choice: 'odoo.conf'` | opcje przed `install`/`upgrade` | `odoo module install -c odoo.conf -d BAZA …` |
| `module install` nie łączy się z bazą | brak `-c` z danymi połączenia | plik konfiguracji (przepis 2) |
| `invalid boolean value: 'all', assume True` | `--without-demo=all` ze starszych wersji | w 19 demo jest domyślnie wyłączone |
| `option db_password reads 'False'` | wpis `db_password = False` | usuń linię albo wpisz hasło |
| W dzienniku `endpoints are deprecated in Odoo 19` | klient XML-RPC/JSON-RPC | przejście na JSON-2 (przepis 7) |
| JSON-2: 401 | zły albo wygasły klucz | nowy klucz (przepis 6) |
| JSON-2: 422 `cannot call … with ids` | `ids` przy metodzie modelu | usuń `ids` z treści żądania |
| Etapy CRM po angielsku w API | język użytkownika API | `context: {"lang": "pl_PL"}` |
| Zmiany z `odoo shell` przepadają | brak `env.cr.commit()` | commit na końcu skryptu |
| Ograniczenie SQL nie działa, ostrzeżenie `_sql_constraints` | API sprzed Odoo 19 | `models.Constraint(…)` (przepis 12) |
| Moduł zainstalowany, ale bez modelu i menu | szkielet ma zakomentowany model i CSV | przepis 12 |
| `… zależny od "web_timeline"` | brak modułu OCA na serwerze | tylko moduły pms z listy w przepisie 17 |
| Walidacja FA(3) nie widzi typów `etd:` | schemat importuje pliki z `crd.gov.pl` | `no_network=False` albo lokalne kopie XSD |
| Załączniki zniknęły po przeniesieniu bazy | sam `pg_dump` bez filestore | `odoo db dump` / `db load` (przepis 9) |
| Kopia testowa wysłała pocztę albo fakturę | brak neutralizacji | `db load -n` albo `odoo neutralize` |

## 9. Checklista

- [ ] Instancja w katalogu projektu: `odoo.conf` (600), `data_dir`, własna baza i rola bez superużytkownika.
- [ ] Baza przez `db init --language pl_PL --country PL --password …`, bez `admin`/`admin`.
- [ ] `list_db = False`, nasłuch na 127.0.0.1, Caddy z HTTPS i `proxy_mode`; `/web/health` w monitoringu.
- [ ] Integracje przez JSON-2 z kluczem o ograniczonej ważności; XML-RPC tylko w starych klientach.
- [ ] Księgowość: `l10n_pl` (z nim FA(3)), KSeF najpierw w trybie `test`; JPK poza Odoo Community.
- [ ] Kopie `odoo db dump`; kopie testowe przez `db load -n` albo `neutralize`.
- [ ] Moduły własne: `models.Constraint`, `author` i `license` w manifeście, testy z kodem wyjścia, ruff.
- [ ] Moduły OCA: licencja AGPL-3 i komplet zależności na serwerze.
- [ ] Po próbach serwer i klaster zatrzymane, katalogi usunięte, porty wolne.

## 10. Ścieżka nauki

1. **Instancja próbna** — przepisy 1–5: klaster, konfiguracja, `db init`, serwer, `/web/health`.
2. **API** — przepisy 6–8: klucz przez `odoo shell`, JSON-2 z obsługą kodów błędów, XML-RPC tylko do rozpoznania.
3. **Administracja** — przepisy 9–11: kopie z filestore, kopie testowe z neutralizacją, moduły z wiersza poleceń.
4. **Rozwój** — przepisy 12–14: model z ograniczeniami, uprawnienia i widok, testy w CI, tłumaczenia.
5. **Księgowość PL** — przepisy 15–16: plan kont, faktura, XML FA(3) i walidacja; potem konfiguracja KSeF
   w trybie testowym (sekcja 6).
6. **Branże i produkcja** — przepis 17 (OCA pms), workers i limity, Caddy, kopie cykliczne; porządki z przepisu 18.

## 11. Licencja

Odoo 19 Community — GNU LGPL v3 (`/danaco-nexus/danaco-programs/aplikacje/odoo/program/LICENSE`); moduły `l10n_pl*` mają
w manifestach `LGPL-3`. Moduły OCA pms — AGPL-3 (udostępnianie przez sieć pociąga obowiązek udostępnienia
kodu zmian). Przed wdrożeniem w płatnej usłudze sprawdź licencje wszystkich modułów zewnętrznych
(`references/bezpieczenstwo-i-licencje-modulow.md`).

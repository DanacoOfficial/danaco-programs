---
name: odoo
description: "odoo uruchamia Odoo 19 Community, ERP z modułami CRM, sprzedaż, zakupy, magazyn, księgowość z polską lokalizacją (l10n_pl, faktury XML FA(3), KSeF), strona i sklep, POS, kadry, w instancji w katalogu projektu z własną bazą PostgreSQL. Paczka daje skrypty: klaster próbny bez gniazda Unix, instancja z kluczem API w jednym wywołaniu, wzorcowy moduł z modelem, ograniczeniami i testami, faktura FA(3) z walidacją schematem; opisuje API JSON-2 z kodami błędów, kopie z filestore, neutralizację kopii testowej, moduły OCA pms. Używaj zawsze, gdy klient potrzebuje ERP lub CRM z fakturowaniem, systemu magazynowo-księgowego, integracji z Odoo przez API, kopii bazy Odoo do testów lub własnego modułu, także gdy nikt nie wymienia Odoo. Prosty CRM to vikunja albo bench, wykres Gantta to openproject-run."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1094
  program: odoo
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "19.0"
---

# odoo

`odoo` to nakładka na `odoo-bin` z wydania Odoo 19.0 Community (638 katalogów modułów) i środowiska Pythona 3.12. Wydanie jest wzorcem tylko do odczytu: instancja powstaje w katalogu projektu i składa się z pliku `odoo.conf`, katalogu danych `data_dir` (filestore), bazy w PostgreSQL i roli bazy bez uprawnień superużytkownika. Interfejs po polsku daje język `pl_PL`, a dla Polski księgowość `l10n_pl` z e-fakturami FA(3).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/odoo`, `Odoo Server 19.0` |
| moduły | `/danaco-nexus/danaco-programs/applications/odoo/program/addons` (638), OCA pms w `aplikacje/oca-pms/program` (11) |
| baza | PostgreSQL 18.6 z katalogu programów (`initdb`, `pg_ctl`, `psql`); rola `odoo_projekt` z `--createdb` |
| klaster próbny | tylko `127.0.0.1`, bez gniazda Unix (ścieżka gniazda w głębokim katalogu przekracza 107 bajtów) |
| czasy | `db init` 13 s, `l10n_pl` 39 s, start serwera 2 s, własny moduł 5 s |
| stała instancja | brak; każdy projekt stawia własną |

## Przepływ pracy

1. **Instancja**: `bash $SKILL_DIR/scripts/instancja.sh start KATALOG PORT_PG PORT_WWW [BAZA]` (porty powyżej 20000). Powstaje klaster, `odoo.conf` (600), baza z językiem `pl_PL` i krajem PL, hasło administratora i klucz API w plikach 600, a serwer odpowiada na `/web/health`. Wariant bez serwera dla poleceń `db`, `module`, `shell` i testów: `ODOO_BEZ_SERWERA=1`.
2. **Moduły**: `odoo module install -c odoo.conf -d BAZA moduł` (opcje po nazwie operacji). Dobór i graf zależności: `references/moduly-i-wybor.md`.
3. **Integracja**: JSON-2 z kluczem API (`references/api.md`), nie XML-RPC (przestarzały od Odoo 19).
4. **Własne zmiany**: moduł z `scripts/utworz-modul.py`, testy z kodem wyjścia (`references/modul-wlasny.md`).
5. **Księgowość PL**: `l10n_pl`, faktura, XML FA(3) i walidacja (`references/polska-ksiegowosc.md`).
6. **Kopie i środowisko testowe**: `odoo db dump`, `db load -n`, `neutralize` (`references/administracja.md`).
7. **Zakończenie**: `instancja.sh stop KATALOG`, usunięcie katalogu próby; produkcja i opcje serwera: `references/instancja.md`.

## Przepisy

### Instancja, zdrowie serwera i JSON-2

```bash przepis
# limit: 900
K=$PWD/inst
trap 'bash "$SKILL_DIR/scripts/instancja.sh" stop "$K" > /dev/null 2>&1' EXIT
bash "$SKILL_DIR/scripts/instancja.sh" start "$K" 20981 20982 sklep
curl -s http://127.0.0.1:20982/web/health
curl -s 'http://127.0.0.1:20982/web/health?db_server_status=1'
stat -c 'prawa konfiguracji %a, klucza %a' "$K/odoo.conf" "$K/api.key" | tr '\n' ' '; echo
curl -s -X POST http://127.0.0.1:20982/json/2/res.partner/search_count -H "Authorization: bearer $(cat "$K/api.key")" -H 'X-Odoo-Database: sklep' -H 'Content-Type: application/json' -d '{"domain": []}'
echo
curl -s -o /dev/null -w 'zły klucz: %{http_code}\n' -X POST http://127.0.0.1:20982/json/2/res.partner/search_count -H 'Authorization: bearer zly' -H 'X-Odoo-Database: sklep' -H 'Content-Type: application/json' -d '{}'
curl -s -o /dev/null -w 'panel logowania: %{http_code}\n' http://127.0.0.1:20982/web/login
# oczekiwane: instancja gotowa: http://127.0.0.1:20982
# oczekiwane: {"status": "pass"}
# oczekiwane: "db_server_status": true
# oczekiwane: prawa konfiguracji 600, klucza 600
# oczekiwane: zły klucz: 401
# oczekiwane: panel logowania: 200
```

Nowa baza z `db init` nie ma konta `danaco-official``/`admin`: hasło jest losowe w `admin.haslo`.

### Własny moduł: instalacja, testy z kodem wyjścia i błędy JSON-2

```bash przepis
# limit: 900
K=$PWD/inst
trap 'kill $(cat "$K/serwer.pid") 2>/dev/null; bash "$SKILL_DIR/scripts/instancja.sh" stop "$K" > /dev/null 2>&1' EXIT
ODOO_BEZ_SERWERA=1 bash "$SKILL_DIR/scripts/instancja.sh" start "$K" 20983 20984 sklep > /dev/null
python3 "$SKILL_DIR/scripts/utworz-modul.py" "$K/moduly"
sed -i "s#^addons_path = .*#&,$K/moduly#" "$K/odoo.conf"
odoo module install -c "$K/odoo.conf" -d sklep danaco_rabaty > /dev/null 2>&1
odoo -c "$K/odoo.conf" -d sklep -u danaco_rabaty --test-tags /danaco_rabaty --stop-after-init --log-level=info 2>&1 | grep -o '0 failed, 0 error(s) of 2 tests'
sed -i 's/2250.0/2200.0/' "$K/moduly/danaco_rabaty/tests/test_rabat.py"
odoo -c "$K/odoo.conf" -d sklep -u danaco_rabaty --test-tags /danaco_rabaty --stop-after-init --log-level=info > bledny.log 2>&1 || echo "testy kod=$?"
grep -o 'AssertionError: 2250.0 != 2200.0' bledny.log
umask 077
odoo shell -c "$K/odoo.conf" -d sklep --no-http < "$SKILL_DIR/scripts/klucz-api.py" 2>/dev/null | grep '^KLUCZ=' | cut -d= -f2 > "$K/api.key"
sed -i 's/2200.0/2250.0/' "$K/moduly/danaco_rabaty/tests/test_rabat.py"
nohup odoo -c "$K/odoo.conf" -d sklep --workers=0 > "$K/serwer.log" 2>&1 &
echo $! > "$K/serwer.pid"
timeout 120 bash -c 'until curl -s -o /dev/null http://127.0.0.1:20984/web/health; do sleep 1; done'
j2() { curl -s -X POST "http://127.0.0.1:20984/json/2/$1/$2" -H "Authorization: bearer $(cat "$K/api.key")" -H 'X-Odoo-Database: sklep' -H 'Content-Type: application/json' -d "$3" | jq -r 'if type == "object" then .message else tostring end'; }
j2 danaco.rabat create '{"vals_list": [{"name": "Błąd", "procent": 150, "kwota": 10}]}'
j2 danaco.rabat create '{"vals_list": [{"name": "Błąd", "procent": 1, "kwota": -5}]}'
j2 danaco.rabat search_count '{"ids": [1], "domain": []}'
j2 nie.ma.modelu search '{}'
j2 danaco.rabat create '{"vals_list": [{"name": "Stały klient", "procent": 20, "kwota": 4000}]}' | grep -c '^\['
# oczekiwane: 0 failed, 0 error(s) of 2 tests
# oczekiwane: testy kod=1
# oczekiwane: AssertionError: 2250.0 != 2200.0
# oczekiwane: Rabat musi mieścić się w przedziale 0–100%.
# oczekiwane: The operation cannot be completed: Kwota nie może być ujemna.
# oczekiwane: cannot call danaco.rabat.search_count with ids
# oczekiwane: the model 'nie.ma.modelu' does not exist
# oczekiwane: 1
# opcja-spoza-pomocy: --test-tags — odoo server --help
# opcja-spoza-pomocy: --stop-after-init — odoo server --help
# opcja-spoza-pomocy: --log-level — odoo server --help
```

Testy używają portu HTTP z konfiguracji, więc serwer startuje dopiero po nich. Przy równolegle działającym serwerze kończą się komunikatem `Port … is in use`.

### Polska księgowość: faktura, XML FA(3) i walidacja schematem

```bash przepis
# limit: 900
K=$PWD/inst
trap 'bash "$SKILL_DIR/scripts/instancja.sh" stop "$K" > /dev/null 2>&1' EXIT
ODOO_BEZ_SERWERA=1 bash "$SKILL_DIR/scripts/instancja.sh" start "$K" 20985 20986 ksiegowosc > /dev/null
nice -n 10 odoo module install -c "$K/odoo.conf" -d ksiegowosc l10n_pl > /dev/null 2>&1
FA3_PLIK=$PWD/fa3.xml odoo shell -c "$K/odoo.conf" -d ksiegowosc --no-http < "$SKILL_DIR/scripts/faktura-fa3.py" 2>/dev/null | grep '^FAKTURA'
grep -o 'kodSystemowy="FA (3)" wersjaSchemy="1-0E"' fa3.xml
grep -o '<P_13_1>[0-9.]*\|<P_14_1>[0-9.]*\|<P_15>[0-9.]*' fa3.xml
PY=/danaco-nexus/danaco-programs/applications/odoo/srodowisko/bin/python
$PY "$SKILL_DIR/scripts/waliduj-fa3.py" fa3.xml
sed 's#<P_2>[^<]*</P_2>##' fa3.xml > fa3-zly.xml
$PY "$SKILL_DIR/scripts/waliduj-fa3.py" fa3-zly.xml || echo "walidacja kod=$?"
# oczekiwane: FAKTURA FV/2026/00001 1000.0 230.0 1230.0 braki: {}
# oczekiwane: kodSystemowy="FA (3)" wersjaSchemy="1-0E"
# oczekiwane: <P_15>1230.00
# oczekiwane: FA(3) zgodna ze schematem
# oczekiwane: This element is not expected
# oczekiwane: walidacja kod=1
```

Walidacja potrzebuje dostępu do sieci, bo schemat importuje typy z `crd.gov.pl`.

### Kopia z filestore, kopia testowa i neutralizacja

```bash przepis
# limit: 900
K=$PWD/inst
trap 'bash "$SKILL_DIR/scripts/instancja.sh" stop "$K" > /dev/null 2>&1' EXIT
ODOO_BEZ_SERWERA=1 bash "$SKILL_DIR/scripts/instancja.sh" start "$K" 20987 20988 prod > /dev/null
odoo db -c "$K/odoo.conf" dump prod kopia.zip > /dev/null 2>&1
python3 -c 'import zipfile, json; z = zipfile.ZipFile("kopia.zip"); m = json.loads(z.read("manifest.json")); print("manifest", m["db_name"], m["version"], "dump.sql" in z.namelist())'
odoo db -c "$K/odoo.conf" load -n odtworzona kopia.zip > /dev/null 2>&1
odoo db -c "$K/odoo.conf" duplicate prod testowa > /dev/null 2>&1
odoo neutralize -c "$K/odoo.conf" -d testowa > /dev/null 2>&1
psql -X -h 127.0.0.1 -p 20987 -U odoo_projekt -d odtworzona -Atc "select 'odtworzona: ' || value from ir_config_parameter where key = 'database.is_neutralized'"
psql -X -h 127.0.0.1 -p 20987 -U odoo_projekt -d testowa -Atc "select 'testowa: ' || value from ir_config_parameter where key = 'database.is_neutralized'"
psql -X -h 127.0.0.1 -p 20987 -U odoo_projekt -d prod -Atc "select 'prod: ' || count(*) from ir_config_parameter where key = 'database.is_neutralized'"
odoo db -c "$K/odoo.conf" drop testowa > /dev/null 2>&1
psql -X -h 127.0.0.1 -p 20987 -U odoo_projekt -d prod -Atc "select 'baz: ' || count(*) from pg_database where datname in ('testowa', 'odtworzona', 'prod')"
# oczekiwane: manifest prod 19.0 True
# oczekiwane: odtworzona: true
# oczekiwane: testowa: true
# oczekiwane: prod: 0
# oczekiwane: baz: 2
```

Baza `prod` nie dostaje znacznika neutralizacji: tylko kopie.

### Polecenia bez bazy: wersja, szkielet i miary modułu

```bash przepis
odoo --version
odoo scaffold danaco_wzor moduly > /dev/null 2>&1
ls moduly/danaco_wzor | tr '\n' ' '; echo
odoo cloc -p moduly/danaco_wzor 2>&1 | grep -E 'danaco_wzor'
# oczekiwane: Odoo Server 19.0
# oczekiwane: __init__.py __manifest__.py controllers demo models security views
# oczekiwane: danaco_wzor
```

Szkielet ma model zakomentowany i plik uprawnień wyłączony w manifeście; działający moduł daje `scripts/utworz-modul.py`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `invalid choice: 'odoo.conf'` | opcje przed nazwą operacji w `odoo module` | `odoo module install -c odoo.conf -d BAZA moduł` |
| klaster nie startuje, gniazdo za długie | ścieżka gniazda Unix powyżej 107 bajtów | `scripts/klaster-pg.sh` (TCP na 127.0.0.1) |
| Odoo odmawia pracy jako `postgres` | superużytkownik bazy | rola `createuser --createdb` |
| testy: `Port … is in use` | serwer na tym samym porcie HTTP | zatrzymaj serwer przed testami |
| testy bez wyniku na ekranie | `log_level = warn` | `--log-level=info`, kod wyjścia 0 lub 1 |
| ostrzeżenie o `/xmlrpc` w dzienniku | klient XML-RPC | przejście na JSON-2 |
| `_sql_constraints is no longer supported` | składnia sprzed Odoo 19 | `models.Constraint(…)` |
| `… zależny od "web_timeline"` | brak modułu OCA w katalogu | tylko moduły pms z listy w `references/moduly-i-wybor.md` |
| kopia testowa wysłała pocztę albo fakturę | brak neutralizacji | `db load -n` albo `odoo neutralize` |
| załączniki zniknęły po przeniesieniu bazy | sam `pg_dump` bez filestore | `odoo db dump` i `db load` |
| zmiany z `odoo shell` przepadają | brak `env.cr.commit()` | commit na końcu skryptu |
| wiersze `profiling:… Cannot create directory` na stderr | szum narzędzi środowiska Pythona | nieszkodliwe, przekieruj stderr |

## Pliki paczki

- `references/instancja.md` — klaster, konfiguracja, opcje serwera, podkomendy, wydajność, produkcja; sięgnij przy zakładaniu i strojeniu instancji.
- `references/api.md` — klucz API, JSON-2 z kodami błędów, XML-RPC, poświadczenia; sięgnij przy integracji.
- `references/administracja.md` — kopie, kopia testowa, moduły, skrypty ORM, tłumaczenia; sięgnij przy utrzymaniu.
- `references/modul-wlasny.md` — model, ograniczenia, widok, uprawnienia, testy, tłumaczenia, kontrola kodu; sięgnij przy własnym module.
- `references/polska-ksiegowosc.md` — `l10n_pl`, faktura, FA(3), KSeF, czego brakuje; sięgnij przy fakturowaniu w Polsce.
- `references/moduly-i-wybor.md` — dobór modułów, graf zależności, OCA pms, alternatywy; sięgnij przed ofertą wdrożenia.
- `scripts/klaster-pg.sh` — klaster PostgreSQL na 127.0.0.1 z rolą `odoo_projekt`.
- `scripts/instancja.sh` — instancja z bazą, serwerem i kluczem API w plikach 600.
- `scripts/klucz-api.py` — klucz API przez `odoo shell`.
- `scripts/utworz-modul.py` — wzorcowy moduł `danaco_rabaty` z testami.
- `scripts/faktura-fa3.py` — faktura sprzedaży i XML FA(3) przez `odoo shell`.
- `scripts/waliduj-fa3.py` — walidacja XML FA(3) schematem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odoo` · danaco-id-1094 · plik `SKILL.md`

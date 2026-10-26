---
skill: odoo
danaco-id: danaco-id-1094
program: odoo
plik: references/instancja.md
temat: "Instancja Odoo 19 w katalogu projektu: klaster PostgreSQL, odoo.conf, db init, podkomendy i opcje serwera, produkcja i wydajność"
---

# Instancja

## Kiedy czytać ten plik

Przy zakładaniu instancji Odoo dla projektu lub klienta, doborze opcji serwera, przygotowaniu produkcji i diagnozie startu.

## Zasada: instancja w projekcie

`odoo` to nakładka na `odoo-bin` z wydania wzorcowego (tylko do odczytu) i środowiska Pythona 3.12. Na serwerze nie działa stała instancja: każdy projekt ma własny plik konfiguracji, katalog danych `data_dir`, bazę w PostgreSQL i rolę bez uprawnień superużytkownika. `scripts/instancja.sh start KATALOG PORT_PG PORT_WWW [BAZA]` robi to wszystko w ok. 20 s (klaster, konfiguracja 600, baza, serwer, hasło i klucz API w plikach 600).

## Klaster PostgreSQL

Odoo odmawia pracy jako superużytkownik `postgres`, więc potrzebna jest rola z `--createdb`. `scripts/klaster-pg.sh` zakłada klaster z `initdb`, nasłuchujący tylko na `127.0.0.1` z `unix_socket_directories=''`: ścieżka gniazda Unix w głębokim katalogu projektu przekracza limit 107 bajtów i klaster by nie wystartował. Uwierzytelnianie `trust` jest dopuszczalne wyłącznie w klastrze próbnym; w projekcie rola dostaje hasło (`db_password` w pliku konfiguracji z prawami 600). Wpis `db_password = False` daje ostrzeżenie `option db_password reads 'False'`: bez hasła pomiń linię.

## Plik konfiguracji

```ini
[options]
addons_path = /danaco-nexus/danaco-programs/applications/odoo/program/addons
data_dir = /sciezka/projektu/dane
db_host = 127.0.0.1
db_port = 20971
db_user = odoo_projekt
http_interface = 127.0.0.1
http_port = 20972
list_db = False
log_level = warn
```

Plik czytają serwer i wszystkie podkomendy; `chmod 600`. Własne moduły dopisuj do `addons_path` po przecinku. `data_dir` (filestore: załączniki, pakiety zasobów, sesje) ustawiaj zawsze: bez niego Odoo pisze do katalogu domowego konta, wspólnego dla wszystkich projektów. `list_db = False` ukrywa listę baz.

## Nowa baza

`odoo db -c odoo.conf init --language pl_PL --country PL --username admin --password "$(cat admin.haslo)" NAZWA` tworzy bazę z minimalnym zestawem 14 modułów (`base`, `web`, `base_setup`, `api_doc`, `rpc`, `auth_totp`, `auth_passkey`…), językiem `pl_PL`, krajem PL i walutą PLN. Zmierzone: 13 s, baza 26 MB. To czystszy start niż `-i base`, bo hasło administratora ustawiasz od razu (przy `-i` konto to `admin`/`admin`). Dodatkowe opcje: `--with-demo`, `--force` (usuń istniejącą). Moduły dokładasz przez `odoo module install`.

Instalacja przy starcie serwera: `odoo --addons-path=… --db_host=127.0.0.1 --db_port=PORT --db_user=odoo_projekt -d BAZA -i base,contacts,crm --load-language=pl_PL --data-dir=KATALOG --stop-after-init`. Trzy moduły pociągają 44 (graf zależności), a czas to ok. 90 s przy obciążonym serwerze. Dane demonstracyjne są w Odoo 19 domyślnie wyłączone; stary zapis `--without-demo=all` daje ostrzeżenie `invalid boolean value`.

## Serwer

```bash
nohup odoo -c odoo.conf -d BAZA --workers=0 > serwer.log 2>&1 &
curl -s http://127.0.0.1:PORT/web/health                        # {"status": "pass"}
curl -s 'http://127.0.0.1:PORT/web/health?db_server_status=1'   # dodaje "db_server_status": true
```

`/web/health` nie wymaga logowania i nadaje się do monitoringu; z `db_server_status=1` sprawdza też PostgreSQL (przy błędzie kod 500). Serwer na gotowej bazie odpowiada po ok. 2 s. Zatrzymanie: `kill PID`. `/doc` (moduł `api_doc`) przekierowuje niezalogowanych na `/web/login`.

## Podkomendy

| Podkomenda | Działanie |
|---|---|
| `server` (domyślna), `start` | serwer HTTP |
| `db init/load/dump/duplicate/rename/drop` | bazy razem z filestore; opcje połączenia albo `-c` przed nazwą operacji |
| `module install/upgrade/uninstall/force-demo` | moduły; `-c` i `-d` po nazwie operacji |
| `i18n import/export/loadlang` | tłumaczenia i języki |
| `shell` | Python z `env` (ORM), skrypt ze standardowego wejścia |
| `neutralize` | wyłącza pocztę, zadania cykliczne i integracje w kopii |
| `scaffold`, `cloc` | szkielet modułu, liczenie linii |
| `populate`, `obfuscate`, `deploy`, `genproxytoken`, `upgrade_code` | dane testowe, zaciemnianie, wdrożenie modułu, token proxy, migracja kodu |

Kolejność argumentów ma znaczenie: `odoo module -c odoo.conf install …` kończy się `invalid choice: 'odoo.conf'` (kod 2); poprawnie `odoo module install -c odoo.conf -d BAZA moduł`. Podkomenda `module` nie przyjmuje `--db_host`/`--db_port`, tylko `-c`.

## Opcje serwera

| Opcja | Znaczenie |
|---|---|
| `-i`, `-u`, `--stop-after-init` | instalacja lub aktualizacja przy starcie i zakończenie |
| `--test-enable`, `--test-tags SPEC` | testy (`/moduł`, `:Klasa.test_metoda`); implikują zakończenie po inicjalizacji |
| `--dev=all` | tryb programisty |
| `--workers N` | procesy HTTP; 0 to tryb wątkowy |
| `--max-cron-threads` | wątki zadań cyklicznych (domyślnie 2) |
| `--limit-memory-soft/-hard`, `--limit-time-cpu` (60), `--limit-time-real` (120) | limity na proces i żądanie |
| `--proxy-mode` | nagłówki od zaufanego proxy |
| `--log-level`, `--log-handler LOGGER:POZIOM`, `--logfile` | dziennik; `--log-level=info` pokazuje wynik testów |
| `--no-http` | bez serwera HTTP (dla `odoo shell`) |

## Wydajność (zmierzone 10.10.2026, serwer współdzielony)

| Operacja | Wynik |
|---|---|
| `db init` pl_PL/PL | 13 s, baza 26 MB |
| `module install l10n_pl` | 39 s, 14 do 56 modułów |
| instalacja pms_base i pms_crm | 25 s |
| własny moduł: instalacja / testy | 5 s / 8 s |
| `db dump` / `db load -n` / `duplicate` / `neutralize` | 1,5 s / 6 s / 4 s / 1 s |
| start serwera na gotowej bazie | ok. 2 s |

Instalacja modułów to tysiące zapytań SQL: `nice -n 10`, jedna instalacja naraz na klaster, `timeout` z zapasem. Na stderr pojawiają się wiersze `profiling:… Cannot create directory`; to szum narzędzi pomiarowych środowiska Pythona, nie błąd Odoo.

## Produkcja

`--workers` większe od zera, limity pamięci i czasu, PostgreSQL z hasłem, `proxy_mode = True` za Caddy z HTTPS, `list_db = False`, jednostka usługi projektu z restartem, `db_filter` ograniczony do baz klienta przy kilku instancjach na serwerze, kopie `odoo db dump` według schematu klienta. Proces próbny nie zostaje w tle: zatrzymaj serwer i klaster (`instancja.sh stop`) i usuń katalog.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odoo` · danaco-id-1094 · plik `references/instancja.md`

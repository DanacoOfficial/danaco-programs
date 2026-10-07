# Grafana — pełna tabela zmiennych środowiskowych, provisioning i CLI

Materiał uzupełniający do `SKILL.md`. Zweryfikowane na ns341156 28.09.2026, Grafana OSS 13.2.2.

## Pełna tabela zmiennych środowiskowych `GF_*` użytych lub istotnych w praktyce

Konwencja Grafany: zmienna `GF_<SEKCJA>_<KLUCZ>` odpowiada wpisowi `<klucz>` w sekcji `[<sekcja>]`
pliku ini (np. `GF_SERVER_HTTP_PORT` = `[server] http_port`). Każde ustawienie ini ma odpowiednik
zmiennej środowiskowej.

| Zmienna | Sekcja ini | Domyślna wartość | Działanie |
|---|---|---|---|
| `GF_PATHS_DATA` | `[paths] data` | `data` (względem homepath) | katalog danych (sqlite, sesje, cache) |
| `GF_PATHS_LOGS` | `[paths] logs` | `data/log` | katalog logów |
| `GF_PATHS_PLUGINS` | `[paths] plugins` | `data/plugins` | katalog wtyczek (w tym pobranych przez preinstall) |
| `GF_PATHS_PROVISIONING` | `[paths] provisioning` | `conf/provisioning` | katalog nadrzędny provisioningu |
| `GF_SERVER_HTTP_ADDR` | `[server] http_addr` | wszystkie interfejsy | adres nasłuchu |
| `GF_SERVER_HTTP_PORT` | `[server] http_port` | `3000` | port HTTP |
| `GF_SERVER_ROOT_URL` | `[server] root_url` | `http://localhost:3000/` | publiczny URL (linki w powiadomieniach) |
| `GF_SECURITY_ADMIN_USER` | `[security] admin_user` | `admin` | login administratora tworzonego przy starcie |
| `GF_SECURITY_ADMIN_PASSWORD` | `[security] admin_password` | `admin` | hasło administratora |
| `GF_DATABASE_TYPE` | `[database] type` | `sqlite3` | `sqlite3`/`mysql`/`postgres` |
| `GF_ANALYTICS_REPORTING_ENABLED` | `[analytics] reporting_enabled` | `true` | telemetria do Grafana Labs |
| `GF_ANALYTICS_CHECK_FOR_UPDATES` | `[analytics] check_for_updates` | `true` | sprawdzanie nowej wersji |
| `GF_PLUGINS_PREINSTALL_DISABLED` | `[plugins] preinstall_disabled` | `false` | **wyłączenie tła pobierania wtyczek — patrz SKILL.md sekcja 3** |
| `GF_PLUGINS_PREINSTALL` | `[plugins] preinstall` | (pusta) | lista wtyczek do zainstalowania w tle (alternatywnie do `preinstall_disabled`) |
| `GF_PLUGINS_ALLOW_LOADING_UNSIGNED_PLUGINS` | `[plugins] allow_loading_unsigned_plugins` | (pusta) | lista ID wtyczek niepodpisanych do wczytania mimo braku podpisu |
| `GF_USERS_DEFAULT_LANGUAGE` | `[users] default_language` | `en-US` | domyślny język interfejsu, np. `pl-PL` |
| `GF_LOG_MODE` | `[log] mode` | `console file` | tryb logowania |
| `GF_LOG_LEVEL` | `[log] level` | `info` | poziom logowania |

## Struktura katalogu provisioning

```
provisioning/
├── datasources/*.yaml   — źródła danych do dodania/usunięcia przy starcie
├── dashboards/*.yaml    — wskazanie katalogów z plikami JSON pulpitów
├── alerting/*.yaml      — reguły alertów, kontakty powiadomień
├── plugins/*.yaml       — konfiguracja aplikacji-wtyczek (app plugins)
└── access-control/*.yaml — role i uprawnienia RBAC
```

### Pełna składnia `datasources/*.yaml` (pola najczęściej używane)

```yaml
apiVersion: 1
deleteDatasources:               # opcjonalnie — usunięcie źródeł przy starcie
  - name: Stare-zrodlo
    orgId: 1
datasources:
  - name: TestData                # nazwa widoczna w UI/panelach
    type: grafana-testdata-datasource   # identyfikator wtyczki (aliasIDs: testdata)
    access: proxy                 # proxy (przez backend Grafany) albo direct (przez przeglądarkę)
    orgId: 1
    uid: testdata_nexus           # stały identyfikator — referencja w panelach
    url:                          # adres źródła (dla baz/HTTP API — puste dla TestData)
    isDefault: true               # domyślne źródło dla nowych paneli
    jsonData: {}                  # ustawienia specyficzne dla typu źródła
    secureJsonData: {}            # hasła/tokeny — szyfrowane w bazie aplikacji
    editable: true                # czy edytowalne z UI (false = tylko provisioning)
```

### Pełna składnia `dashboards/*.yaml`

```yaml
apiVersion: 1
providers:
  - name: 'nexus-provisioning'     # nazwa dostawcy (dowolna, do identyfikacji w logu)
    orgId: 1
    folder: ''                     # nazwa folderu docelowego w UI ('' = główny)
    folderUid: ''                  # stały UID folderu (alternatywa dla nazwy)
    type: file                     # źródło plików JSON (jedyny typ bez dodatkowej wtyczki)
    disableDeletion: false         # czy pulpit można usunąć z UI mimo provisioningu
    updateIntervalSeconds: 10      # co ile sekund Grafana sprawdza zmiany plików na dysku
    allowUiUpdates: true           # czy zmiany w UI nadpisują plik przy następnym odczycie
    options:
      path: /pelna/sciezka/do/katalogu/z/plikami/json
```

### Minimalny szkielet pulpitu JSON (pola wymagane do poprawnego provisioningu)

```json
{
  "uid": "moj-pulpit-1",
  "title": "Nazwa pulpitu",
  "schemaVersion": 39,
  "version": 1,
  "panels": [
    {
      "id": 1,
      "type": "timeseries",
      "title": "Tytuł panelu",
      "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0},
      "datasource": {"type": "grafana-testdata-datasource", "uid": "testdata_nexus"},
      "targets": [{"scenarioId": "random_walk", "refId": "A"}]
    }
  ]
}
```

`gridPos` używa siatki 24 kolumn (`w` maksymalnie 24) — dwa panele obok siebie po `w:12` wypełniają
cały wiersz. Typy paneli wbudowane bez dodatkowych wtyczek: `timeseries`, `stat`, `gauge`, `table`,
`barchart`, `piechart`, `text`. Scenariusze `scenarioId` źródła TestData warte poznania:
`random_walk`, `random_walk_table`, `csv_metric_values`, `predictable_pulse`, `logs` (symulacja
strumienia logów — przydatne do demonstracji panelu typu „Logs” bez prawdziwego Loki).

## Podkomendy `grafana cli`

```
grafana cli --help
  plugins   Zarządzanie wtyczkami (install/list/uninstall) — install wymaga sieci do grafana.com
  admin     Polecenia administracyjne — patrz niżej
```

```
grafana cli admin --help
  reset-admin-password <nowe-hasło>   — zmiana hasła admina wprost w bazie (zweryfikowano — działa)
  data-migration                      — skrypt migracji/czyszczenia danych w bazie
  secrets-migration                   — migracja zaszyfrowanych sekretów
  secrets-consolidation                — ponowne szyfrowanie wszystkich sekretów nowym kluczem
  flush-rbac-seed-assignment          — czyszczenie seedowania RBAC (po przejściu OSS↔Enterprise)
  db-migrate                          — migracje schematu bazy skonfigurowanej w --config
  resource-db-migrate                 — migracje schematu unified storage
```

Wszystkie podkomendy `admin` operują **bezpośrednio na pliku bazy danych** wskazanym przez
`--config`/`--homepath`, niezależnie od tego, czy serwer HTTP akurat działa — ale nie uruchamiaj ich
**równolegle** z działającym serwerem na tej samej bazie SQLite (ryzyko blokady/niespójności pliku);
w testach zatrzymywano serwer przed wywołaniem `admin reset-admin-password`.

## Zweryfikowane porównanie: preinstall włączony vs wyłączony

| | Preinstall domyślny (`false`) | `GF_PLUGINS_PREINSTALL_DISABLED=true` |
|---|---|---|
| Linie „Downloaded and extracted…” w logu | tak, kilkanaście | brak |
| Rozmiar katalogu wtyczek po starcie | ok. 51 MB | ok. 4 KB (pusty) |
| Ruch sieciowy do grafana.com | tak | brak |
| Czas do `/api/health` = 200 | ok. 4 s | ok. 2 s |
| Błędy „permission denied” na `plugins-bundled` | tak (nieszkodliwe, bundled read-only) | brak |

Zalecenie dla piaskownicy agenta: zawsze `GF_PLUGINS_PREINSTALL_DISABLED=true`, chyba że zadanie
wprost wymaga konkretnej wtyczki spoza wbudowanych źródeł (Prometheus/Loki/PostgreSQL/MySQL/TestData
są częścią rdzenia i działają bez preinstalla).

---
skill: grafana
danaco-id: danaco-id-0272
program: grafana
plik: references/configuration-and-api.md
temat: "Zmienne GF_*, składnia provisioning (źródła, pulpity), szkielet pulpitu JSON, podkomendy grafana cli, wpływ preinstalacji wtyczek"
---

# Konfiguracja Grafany: zmienne, provisioning i CLI

## Kiedy czytać ten plik

Czytaj go, gdy ustawiasz konfigurację instancji (plik ini albo zmienne `GF_*`), piszesz pliki provisioning dla źródeł
danych i pulpitów, budujesz szkielet pulpitu JSON, resetujesz hasło administratora poleceniem `grafana cli` albo
diagnozujesz pobieranie wtyczek. Zasady projektu pulpitu opisuje `references/dashboard-design.md`, a alerty i
punkty końcowe API `references/alerts-and-api.md`. Materiał zweryfikowano dla Grafana OSS 13.2.2.

## Zmienne środowiskowe GF_*

Konwencja Grafany: zmienna `GF_<SEKCJA>_<KLUCZ>` odpowiada wpisowi `<klucz>` w sekcji `[<sekcja>]` pliku ini
(na przykład `GF_SERVER_HTTP_PORT` to `[server] http_port`). Każde ustawienie ini ma odpowiednik zmiennej.

| Zmienna | Sekcja ini | Domyślna wartość | Działanie |
|---|---|---|---|
| `GF_PATHS_DATA` | `[paths] data` | `data` (względem homepath) | katalog danych (sqlite, sesje, cache) |
| `GF_PATHS_LOGS` | `[paths] logs` | `data/log` | katalog logów |
| `GF_PATHS_PLUGINS` | `[paths] plugins` | `data/plugins` | katalog wtyczek (także pobranych przez preinstall) |
| `GF_PATHS_PROVISIONING` | `[paths] provisioning` | `conf/provisioning` | katalog nadrzędny provisioningu |
| `GF_SERVER_HTTP_ADDR` | `[server] http_addr` | wszystkie interfejsy | adres nasłuchu |
| `GF_SERVER_HTTP_PORT` | `[server] http_port` | `3000` | port HTTP |
| `GF_SERVER_ROOT_URL` | `[server] root_url` | `http://localhost:3000/` | publiczny adres (linki w powiadomieniach) |
| `GF_SECURITY_ADMIN_USER` | `[security] admin_user` | `admin` | login administratora tworzonego przy starcie |
| `GF_SECURITY_ADMIN_PASSWORD` | `[security] admin_password` | `admin` | hasło administratora |
| `GF_DATABASE_TYPE` | `[database] type` | `sqlite3` | `sqlite3`, `mysql` albo `postgres` |
| `GF_ANALYTICS_REPORTING_ENABLED` | `[analytics] reporting_enabled` | `true` | telemetria do Grafana Labs |
| `GF_ANALYTICS_CHECK_FOR_UPDATES` | `[analytics] check_for_updates` | `true` | sprawdzanie nowej wersji |
| `GF_PLUGINS_PREINSTALL_DISABLED` | `[plugins] preinstall_disabled` | `false` | wyłączenie tła pobierania wtyczek (sekcja niżej) |
| `GF_PLUGINS_PREINSTALL` | `[plugins] preinstall` | pusta | lista wtyczek instalowanych w tle |
| `GF_PLUGINS_ALLOW_LOADING_UNSIGNED_PLUGINS` | `[plugins] allow_loading_unsigned_plugins` | pusta | identyfikatory wtyczek niepodpisanych do wczytania |
| `GF_USERS_DEFAULT_LANGUAGE` | `[users] default_language` | `en-US` | domyślny język interfejsu, np. `pl-PL` |
| `GF_LOG_MODE` | `[log] mode` | `console file` | tryb logowania |
| `GF_LOG_LEVEL` | `[log] level` | `info` | poziom logowania |

## Struktura katalogu provisioning

```
provisioning/
├── datasources/*.yaml    — źródła danych dodawane lub usuwane przy starcie
├── dashboards/*.yaml     — wskazanie katalogów z plikami JSON pulpitów
├── alerting/*.yaml       — reguły alertów, punkty kontaktowe
├── plugins/*.yaml        — konfiguracja aplikacji-wtyczek (app plugins)
└── access-control/*.yaml — role i uprawnienia RBAC
```

Brak katalogu `provisioning/plugins` daje w logu `level=error ... Failed to read plugin provisioning files`.
Jest nieszkodliwy, ale utwórz katalog, żeby log był czysty.

### Źródła danych: `datasources/*.yaml`

```yaml
apiVersion: 1
deleteDatasources:                  # opcjonalnie: usunięcie źródeł przy starcie
  - name: Stare-zrodlo
    orgId: 1
datasources:
  - name: TestData                  # nazwa widoczna w UI i panelach
    type: grafana-testdata-datasource   # identyfikator wtyczki (aliasIDs: testdata)
    access: proxy                   # proxy (przez backend) albo direct (przez przeglądarkę)
    orgId: 1
    uid: testdata_nexus             # stały identyfikator, referencja w panelach
    url:                            # adres źródła (dla baz i HTTP API; puste dla TestData)
    isDefault: true                 # domyślne źródło dla nowych paneli
    jsonData: {}                    # ustawienia specyficzne dla typu źródła
    secureJsonData: {}              # hasła i tokeny, szyfrowane w bazie aplikacji
    editable: true                  # false = tylko provisioning
```

Hasła i tokeny źródeł wpisuj w `secureJsonData`, a wartości przekazuj ze zmiennych środowiskowych, nie z plików w
repozytorium.

### Dostawca pulpitów: `dashboards/*.yaml`

```yaml
apiVersion: 1
providers:
  - name: 'nexus-provisioning'      # nazwa dostawcy (do identyfikacji w logu)
    orgId: 1
    folder: ''                      # folder docelowy w UI ('' = główny)
    folderUid: ''                   # stały UID folderu (alternatywa dla nazwy)
    type: file                      # jedyny typ bez dodatkowej wtyczki
    disableDeletion: false          # czy pulpit można usunąć z UI mimo provisioningu
    updateIntervalSeconds: 10       # co ile sekund sprawdzane są zmiany plików
    allowUiUpdates: true            # czy zmiany w UI nadpisują plik przy następnym odczycie
    options:
      path: /pelna/sciezka/do/katalogu/z/plikami/json
```

Zmiany zrobione w UI giną przy następnym wczytaniu pliku, więc źródłem prawdy jest plik w repozytorium.

### Minimalny szkielet pulpitu JSON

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

`gridPos` używa siatki 24 kolumn (`w` najwyżej 24); dwa panele obok siebie po `w:12` wypełniają cały wiersz. Typy
paneli wbudowane bez dodatkowych wtyczek: `timeseries`, `stat`, `gauge`, `table`, `barchart`, `piechart`, `text`.
Scenariusze `scenarioId` źródła TestData: `random_walk`, `random_walk_table`, `csv_metric_values`,
`predictable_pulse`, `logs` (symulacja strumienia logów dla panelu „Logs” bez prawdziwego Loki).

## Podkomendy grafana cli

```
grafana cli --help
  plugins   zarządzanie wtyczkami (install, list, uninstall); install wymaga sieci do grafana.com
  admin     polecenia administracyjne
```

```
grafana cli admin --help
  reset-admin-password <nowe-hasło>   zmiana hasła administratora wprost w bazie
  data-migration                      migracja i czyszczenie danych w bazie
  secrets-migration                   migracja zaszyfrowanych sekretów
  secrets-consolidation               ponowne szyfrowanie sekretów nowym kluczem
  flush-rbac-seed-assignment          czyszczenie seedowania RBAC (po przejściu OSS na Enterprise i z powrotem)
  db-migrate                          migracje schematu bazy ze skonfigurowanej w --config
  resource-db-migrate                 migracje schematu unified storage
```

Wszystkie podkomendy `admin` operują bezpośrednio na pliku bazy wskazanym przez `--config` i `--homepath`. Nie
uruchamiaj ich równolegle z działającym serwerem na tej samej bazie SQLite (ryzyko blokady lub niespójności pliku).
Zatrzymaj serwer przed `admin reset-admin-password`.

## Preinstalacja wtyczek

Domyślnie Grafana przy każdym starcie pobiera z grafana.com kilkanaście wtyczek. Porównanie:

| Cecha | Preinstall domyślny (`false`) | `GF_PLUGINS_PREINSTALL_DISABLED=true` |
|---|---|---|
| wiersze „Downloaded and extracted...” w logu | kilkanaście | brak |
| rozmiar katalogu wtyczek po starcie | około 51 MB | około 4 KB (pusty) |
| ruch sieciowy do grafana.com | tak | brak |
| czas do `/api/health` = 200 | około 4 s | około 2 s |
| błędy „permission denied” na `plugins-bundled` | tak (nieszkodliwe, katalog tylko do odczytu) | brak |

Dla piaskownicy agenta zawsze ustawiaj `GF_PLUGINS_PREINSTALL_DISABLED=true`, chyba że zadanie wprost wymaga
wtyczki spoza wbudowanych (Prometheus, Loki, PostgreSQL, MySQL i TestData są częścią rdzenia i działają bez
preinstalacji).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `grafana` · danaco-id-0272 · plik `references/configuration-and-api.md`

---
name: grafana
description: "Grafana OSS (`grafana`, binarka Go) — pulpity metryk i logów, wykresy szeregów czasowych, alerty progowe dla monitoringu stron/sklepów/usług klientów Nexusa. Sięgaj po ten skill, gdy zadanie brzmi „pulpit monitoringu strony/sklepu”, „wykres z Prometheusa/PostgreSQL/Loki dla klienta”, „alert gdy metryka przekroczy próg”, albo gdy trzeba przygotować konfigurację źródeł danych i pulpitów jako pliki (provisioning YAML/JSON) zamiast klikać w interfejsie. Domyślnie działa z wbudowaną bazą SQLite (bez Postgresa) i ma wbudowane źródło danych TestData do demonstracji bez żadnej usługi zewnętrznej."
license: >
  Grafana Open Source — GNU AGPL-3.0 (od kwietnia 2021; wcześniej Apache-2.0) — silny copyleft
  sieciowy, patrz sekcja 9.
---

# grafana — pulpity, zapytania i alerty, które ktoś naprawdę czyta

## 1. Co to jest i kiedy sięgać

Grafana OSS 13.2.2 (jedna binarka Go): pulpity z paneli zasilanych ze źródeł danych (Prometheus,
Loki, PostgreSQL/MySQL, TestData…) i alerty progowe. Dla agenta najważniejsze jest **provisioning**
— źródła, pulpity i alerty jako pliki YAML/JSON w repozytorium klienta, wczytywane przy starcie.

**Kiedy nie:** pytania biznesowe ad hoc nad bazą, raporty tabelaryczne, CSV dla nietechnicznych →
`metabase`; jednorazowa analiza pliku → `python-analiza`; przejrzenie jednego logu → `lnav`;
statyczny wykres do dokumentu → wykres w Pythonie (`python-analiza`), bo eksport PNG paneli wymaga
osobnej usługi `grafana-image-renderer`, której tu nie ma. Ciągły monitoring produkcji klienta nie
działa z tego serwera — przygotowujesz konfigurację, klient uruchamia ją u siebie.

## 2. Uruchomienie tymczasowej instancji (sprawdzone 01.10.2026, nakładka 02.10.2026)

```bash
W=$TMPDIR/grafana; mkdir -p $W/data/log $W/data/plugins $W/provisioning/{datasources,dashboards,alerting,plugins} $W/dashboards-json; cd $W
cat > grafana.ini <<EOF
[paths]
data = $W/data
logs = $W/data/log
plugins = $W/data/plugins
provisioning = $W/provisioning
[server]
http_addr = 127.0.0.1
http_port = PORT_Z_PULI
[analytics]
reporting_enabled = false
check_for_updates = false
check_for_plugin_updates = false
[log]
mode = console
EOF
GF_PLUGINS_PREINSTALL_DISABLED=true nohup grafana server \
  --homepath /danaco/programy/serwery/grafana/program/grafana-13.2.2 --config $W/grafana.ini > grafana.log 2>&1 &
echo $! > grafana.pid
for i in $(seq 1 30); do sleep 1; curl -sf http://127.0.0.1:PORT_Z_PULI/api/health && break; done
# … praca …
kill $(cat grafana.pid)
```
Skąd czyta, dokąd pisze (nakładka `bin/grafana`, stan 02.10.2026): program, wtyczki wbudowane
(`plugins-bundled`) i `conf/defaults.ini` — z katalogu instalacji (root, tylko odczyt). Dla
`grafana server` nakładka dopisuje `cfg:default.paths.data=$PWD/grafana-dane` i
`cfg:default.paths.logs=$PWD/grafana-dane/log` (`GRAFANA_DANE` zmienia katalog); `[paths]` z `--config`
i `GF_PATHS_*` mają pierwszeństwo, więc przepis wyżej działa bez zmian. **`paths.plugins` nakładka nie
przestawia** — bez `[paths] plugins` i bez wyłączenia preinstalacji log pokazuje
`Failed to install plugin … could not create "…/grafana-13.2.2/data/plugins/…", permission denied`.
Minimalny start bez własnych `[paths]` (sprawdzone 02.10.2026 jako `agent`, próba z `zapis-proby.tsv`:
`grafana.db` 1,6 MB w `./grafana-dane`, zero błędów zapisu):
```bash
printf '[server]\nhttp_addr = 127.0.0.1\nhttp_port = PORT_Z_PULI\n' > g.ini
grafana server --homepath /danaco/programy/serwery/grafana/program/grafana-13.2.2 --config ./g.ini \
  cfg:default.paths.plugins=$PWD/grafana-dane/plugins cfg:default.plugins.preinstall_disabled=true
```

Decyzje i pułapki:
- `--homepath` obowiązkowy (nakładka go nie dodaje); katalog instalacji jest tylko do odczytu, więc
  `[paths]` (albo `cfg:default.paths.*`) muszą wskazywać katalog zadania — także `plugins`.
- `GF_PLUGINS_PREINSTALL_DISABLED=true` — bez tego Grafana przy każdym starcie pobiera z
  grafana.com kilkanaście wtyczek (sprawdzone wcześniej: 51 MB w katalogu `plugins`).
- Zdrowa po **2 s**, baza SQLite w `data/grafana.db` — Postgres niepotrzebny.
- Brak katalogu `provisioning/plugins` daje w logu `level=error … Failed to read plugin provisioning
  files` — nieszkodliwe, ale utwórz katalog, żeby log był czysty i prawdziwe błędy rzucały się w oczy.
- Konto `admin`/`admin` działa w API przez `curl -u` (zmiana hasła wymuszana tylko w UI). Hasło
  klienta: `grafana cli --homepath … --config … admin reset-admin-password` na zatrzymanej
  instancji (działa wprost na pliku SQLite).
- Zatrzymuj **po PID z `$!`**, nigdy `pkill -f`/`pgrep -f grafana` — na wspólnym serwerze trafisz w
  cudzą instancję. Gotowy cykl: `scripts/start_i_test.sh PORT` (start → API → eksport → stop).

## 3. Projekt pulpitu — co odróżnia dobry pulpit od zbioru wykresów

### Pytanie przed pierwszym panelem
Kto patrzy i jaką decyzję podejmuje? Pulpit dyżurny („czy coś się pali?”) to 3–6 liczb z kolorem
na górze i kilka wykresów do diagnozy; pulpit właściciela sklepu to trend tygodniowy. Jeden pulpit
= jedna rola. Powyżej ~25 paneli pulpit przestaje być czytany — dziel albo zwijaj w wiersze (`row`).

### Metody doboru metryk
- **RED** (usługi, strony, API): **R**ate — żądania/s, **E**rrors — % błędów 5xx, **D**uration —
  p95/p99 czasu odpowiedzi. Dla sklepu dodaj metrykę biznesową (zamówienia/h, koszyki porzucone).
- **USE** (zasoby: serwer, baza, dysk): **U**tilization, **S**aturation (kolejki, load), **E**rrors.
- Średnia czasu odpowiedzi ukrywa problem — zawsze percentyl (p95), najlepiej obok mediany.

### Dobór wizualizacji
| Pytanie | Panel | Ustawienia, które decydują |
|---|---|---|
| ile teraz i czy dobrze | `stat` | `reduceOptions.calcs` (`lastNotNull` / `mean`), progi, `colorMode: background` dla stanów |
| jak zmienia się w czasie | `timeseries` | jednostka, `min: 0` dla wielkości nieujemnych, linia progu (`thresholdsStyle: line+area`) |
| wykorzystanie względem limitu | `gauge`/`bargauge` | `min`/`max` ustawione jawnie (inaczej skala z danych) |
| rozkład czasów | `heatmap`/`histogram` | kubełki z histogramu Prometheusa |
| lista zdarzeń, top N | `table` | sortowanie, nadpisania kolumn (`overrides`), linki |
| stany usług | `state-timeline` | mapowanie wartości na tekst i kolor |
Unikaj: `piechart` dla więcej niż 4–5 kategorii, dwóch osi Y na jednym wykresie, wykresów z > 10
seriami (legenda nieczytelna — użyj `topk` albo zmiennej).

### Reguły czytelności
- **Jednostka na każdym panelu liczbowym** (`fieldConfig.defaults.unit`: `ms`, `s`, `reqps`,
  `percentunit` dla 0–1, `percent` dla 0–100, `bytes`, `short`). Bez jednostki 0,012 nie wiadomo,
  czy to 1,2 % czy 12 ms.
- **Progi = umowa z klientem** (cel i alarm), te same liczby w panelu i w regule alertu.
- **Opis panelu** (`description`): co mierzy i jaki stan jest dobry — widoczny po najechaniu (ikona i).
- Kolejność: od ogółu (stat-y na górze) do szczegółu; siatka ma 24 kolumny.
- Waluta: wbudowana jednostka PLN wyświetla się jako „PLN0.161” (wg lokalnej dokumentacji
  instalacji, niesprawdzone renderem) — dla polskiego odbiorcy jednostka `short` + sufiks „ zł”.
- `refresh` ≥ 30 s (`1m` typowo); krótsze obciąża źródło przy każdym otwartym pulpicie.

### Zapytania (Prometheus, przy wdrożeniu u klienta)
- Liczniki zawsze przez `rate()`/`increase()` z `$__rate_interval` (nie stałe `[1m]`) — przy
  zmianie zakresu czasu okno dopasuje się do rozdzielczości.
- Percentyl z histogramu: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[$__rate_interval])))`.
- Zmienne (`templating`) zamiast kopii pulpitu per środowisko/instancja; źródło danych też jako
  zmienna typu `datasource` — ten sam JSON zadziała u klienta z innym `uid` źródła.

### Wzorzec gotowy: `scripts/dashboards-json/sklep-red.json`
Pulpit RED sklepu: 3 `stat` (żądania/s `reqps`, błędy 5xx `percentunit` z progami 0,5 %/2 %, p95
`ms` z progami 500/800 ms) + 2 `timeseries` (p95 z linią progu 800 ms, ruch), zmienne `ds`
(źródło) i `srodowisko`, opisy wszystkich paneli. Sprawdzone 01.10.2026: wczytany przez
provisioning, widoczny w `/api/search` pod `uid` `sklep-red`, zapytanie panelu przez `/api/ds/query`
zwraca `[420, 460, 510, 980]`. Dane z TestData (`csv_metric_values`, `random_walk`) — u klienta
podmieniasz `targets` na PromQL z opisów paneli.

## 4. Kontrola jakości pulpitu: `references/sprawdz_pulpit.py`

```bash
python3 /danaco/programy/katalog/skille/grafana/references/sprawdz_pulpit.py pulpit.json
```
Sprawdza: `uid` i tytuł, `id: null`, źródło danych (uid lub zdefiniowana zmienna), jednostki
paneli liczbowych, progi w `stat`/`gauge`, opisy, nachodzenie paneli na siatce, wyjście poza 24
kolumny, liczbę paneli, `refresh`. Kod wyjścia 1 przy BŁĘDACH. Sprawdzone 01.10.2026:
- `sklep-red.json` → `OK (5 paneli)`;
- stary przykład `nexus-demo.json` → 5 uwag (brak jednostek, progów, opisów);
- celowo zepsuty wariant → `BŁĄD: … zmienna źródła ${zrodlo} nie jest zdefiniowana` i
  `BŁĄD: panel 5 „Ruch”: nachodzi na panel 4` (rc=1).
Działa na pliku provisioning i na eksporcie `GET /api/dashboards/uid/<uid>` (bierze `dashboard`).

## 5. Alerty jako pliki (sprawdzone 01.10.2026)

Plik `scripts/provisioning/alerting/reguly-sklep.yaml` — punkt kontaktowy (webhook), polityka
powiadomień i reguła „Czas odpowiedzi sklepu > 800 ms”:
```yaml
data:
  - refId: A            # zapytanie (u klienta: PromQL p95)
    relativeTimeRange: {from: 300, to: 0}
    datasourceUid: testdata_nexus
    model: {refId: A, scenarioId: csv_metric_values, stringInput: "900,950,1000,980"}
  - refId: B            # redukcja serii do jednej liczby
    datasourceUid: __expr__
    model: {refId: B, type: reduce, expression: A, reducer: last}
  - refId: C            # warunek
    datasourceUid: __expr__
    model: {refId: C, type: threshold, expression: B, conditions: [{evaluator: {type: gt, params: [800]}}]}
condition: C
```
Wynik: po ~10 s `GET /api/prometheus/grafana/api/v1/rules` → stan `firing`, health `ok`;
adnotacja `summary: "p95 czasu odpowiedzi {{ $values.B.Value }} ms"` wyrenderowana jako
„p95 czasu odpowiedzi 980 ms”; webhook na 127.0.0.1 dostał `POST /alert`.

Kryteria dobrej reguły:
- **Alarmuj na objaw odczuwany przez klienta** (błędy, czas odpowiedzi, brak zamówień), nie na
  każdą przyczynę (CPU 80 %) — przyczyny zostaw na pulpicie diagnostycznym.
- `for:` 2–5 min na produkcji (próba miała `0s` dla szybkości) — tłumi pojedyncze skoki.
- `noDataState` świadomie: dla metryki, która zawsze powinna płynąć, brak danych = `Alerting`.
- W adnotacjach wartość (`$values.B.Value`), jednostka i `runbook_url` — dyżurny ma wiedzieć, co
  zrobić, bez otwierania Grafany.
- Etykieta wagi (`waga: krytyczny`) i trasowanie w `policies` po niej; `repeat_interval` ≥ 1 h.
- Test alertu: tymczasowo wartości ponad próg (jak wyżej), sprawdź `firing` i doręczenie, przywróć.
- Endpoint `…/config/api/v1/receivers/test` usunięto w 13.x (odpowiedź „This endpoint has been
  removed”) — testuj regułą jak wyżej.

## 6. API — przydatne końcówki

| Endpoint | Do czego |
|---|---|
| `GET /api/health` | `{"database":"ok","version":"13.2.2"}` — bramka startu |
| `GET /api/datasources` | czy provisioning źródeł zadziałał (`uid`, `type`) |
| `GET /api/search?type=dash-db` | lista pulpitów (z provisioning też) |
| `GET /api/dashboards/uid/<uid>` | eksport; do ponownego użycia weź `dashboard`, `id` → `null`, `uid` zostaw |
| `POST /api/dashboards/db` | zapis pulpitu `{"dashboard": …, "overwrite": true}` (szybka zmiana; trwale — plik) |
| `POST /api/ds/query` | wykonanie zapytania panelu bez UI — test, czy zapytanie zwraca dane |
| `GET /api/prometheus/grafana/api/v1/rules` | stan reguł (`inactive`/`pending`/`firing`) |
| `GET /api/v1/provisioning/contact-points` / `policies` | weryfikacja provisioningu alertów |

Pulpit z pliku z `allowUiUpdates: true` można edytować w UI, ale zmiany giną przy następnym
wczytaniu pliku — źródłem prawdy jest plik w repozytorium.

## 7. Łańcuch zadania „monitoring dla klienta”

1. Ustal role i decyzje (sekcja 3) → wybierz RED/USE i 3–6 metryk kluczowych z progami.
2. Zbuduj pulpit z wzorca `sklep-red.json`, podmień zapytania, uruchom instancję (sekcja 2).
3. `sprawdz_pulpit.py` bez błędów i bez uwag (albo z uzasadnionymi).
4. `POST /api/ds/query` dla każdego zapytania — dane wracają (u klienta: na jego źródle).
5. Reguły alertów z tymi samymi progami (sekcja 5), test `firing` + doręczenie.
6. Oddanie: katalog `provisioning/` + `dashboards-json/` do repozytorium klienta, krótka instrukcja
   wdrożenia (skopiuj, restart Grafany), opis progów. Diagram przepływu — `d2`/`mermaid`.
7. Zatrzymanie instancji po PID, sprzątanie `rm`.

## 8. Materiały

`references/konfiguracja-i-api.md` — pełna tabela `GF_*`, składnia provisioning, `grafana cli`.
`references/sprawdz_pulpit.py` — kontrola jakości pulpitu. `scripts/start_i_test.sh` — pełny cykl
(PID z `$!`). `scripts/provisioning/` — źródło TestData, dostawca pulpitów, reguła alertu;
`scripts/dashboards-json/` — `sklep-red.json` (wzorzec), `nexus-demo.json` (minimalny).

## 9. Licencja

Grafana OSS — **AGPL-3.0** od kwietnia 2021 (wcześniej Apache-2.0; tekst w `LICENSE` instalacji).
Uruchomienie niezmodyfikowanej Grafany dla klienta i konfiguracja przez provisioning/API nie rodzą
dodatkowych obowiązków; zmodyfikowany kod udostępniany przez sieć wymaga publikacji źródeł zmian.
Wtyczki spoza rdzenia mają własne licencje — sprawdzaj `plugin.json` każdej dodawanej.

---
name: jaeger
description: "Jaeger 2.21 (na OpenTelemetry Collector): przyjmuje ślady OpenTelemetry przez OTLP gRPC i HTTP, przechowuje je w pamięci albo trwale w Badger i pokazuje w interfejsie WWW oraz API v3. Instancja na żądanie w katalogu projektu, wszystkie porty na 127.0.0.1. Używaj zawsze, gdy trzeba sprawdzić, gdzie ginie czas w żądaniu HTTP albo w łańcuchu usług, podłączyć aplikację z SDK OpenTelemetry do odbiornika śladów, odczytać ślady z API albo sprawdzić konfigurację Jaegera przed wdrożeniem. Metryki i pulpity robi grafana, zbieranie wyjątków aplikacji GlitchTip (glitchtip-manage)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0287
  program: jaeger
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.21.0"
---

# jaeger

Jaeger 2 to dystrybucja OpenTelemetry Collector z odbiornikiem OTLP, magazynem śladów i
interfejsem zapytań. Na tym serwerze nie działa jako stała usługa: stawiasz instancję dla
projektu, zbierasz ślady, odczytujesz wynik i zatrzymujesz ją. Domyślne porty (4317, 4318, 16686)
mogą być zajęte przez inny projekt, dlatego zawsze startuj z konfiguracji z własnymi portami.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jaeger` → `/danaco-nexus/danaco-programs/serwery/jaeger/program/jaeger` |
| wersja | `jaeger version` → `git-version=v2.21.0` |
| podpolecenia | `validate` (kontrola konfiguracji bez startu), `print-config`, `components`, `version` |
| magazyn | `memory` (ślady giną po zatrzymaniu) albo `badger` (katalog projektu) |
| demo | `serwery/jaeger/program/example-hotrod` — przykładowa aplikacja z instrumentacją |

Kiedy co innego: metryki i pulpity — `grafana`; wyjątki i błędy aplikacji — `glitchtip-manage`;
instrumentacja aplikacji Pythona — `opentelemetry-instrument`.

## Przepisy

### Wersja i kontrola konfiguracji bez uruchamiania

```bash przepis
jaeger version 2>&1 | grep -o 'git-version=v[0-9.]*'
jaeger validate --config "$SKILL_DIR/assets/config-pamiec.yaml" > /dev/null 2>&1 && echo konfiguracja-poprawna
# oczekiwane: git-version=v2.21.0
# oczekiwane: konfiguracja-poprawna
```

### Ślad od aplikacji do API v3

```bash przepis
bash "$SKILL_DIR/scripts/instancja.sh" start pamiec 28696
. ./jaeger.env
python3 "$SKILL_DIR/scripts/wyslij-span.py" "$OTEL_EXPORTER_OTLP_ENDPOINT" sklep-api wystaw-fakture 120 | cut -d' ' -f1
sleep 2
curl -s "$JAEGER_UI/api/v3/services"; echo
OD=$(date -u -d '-10 min' +%Y-%m-%dT%H:%M:%SZ); DO=$(date -u -d '+1 min' +%Y-%m-%dT%H:%M:%SZ)
curl -s "$JAEGER_UI/api/v3/traces?query.service_name=sklep-api&query.start_time_min=$OD&query.start_time_max=$DO" \
  | jq -r '.result.resourceSpans[0].scopeSpans[0].spans[0].name'
bash "$SKILL_DIR/scripts/instancja.sh" stop
# oczekiwane: jaeger gotowy
# oczekiwane: kod=200
# oczekiwane: {"services":["sklep-api"]}
# oczekiwane: wystaw-fakture
```

Aplikacja z SDK OpenTelemetry wysyła ślady po ustawieniu `OTEL_EXPORTER_OTLP_ENDPOINT` z
`jaeger.env` i `OTEL_SERVICE_NAME`. Interfejs WWW jest pod `JAEGER_UI` (przez tunel SSH, bo
nasłuch jest tylko lokalny).

### Parametry czasu w API v3

```bash przepis
bash "$SKILL_DIR/scripts/instancja.sh" start pamiec 28706 > /dev/null
. ./jaeger.env
curl -s "$JAEGER_UI/api/v3/traces?query.service_name=x&query.start_time_min=1&query.start_time_max=2" | jq -r '.error.httpCode'
curl -s -o /dev/null -w '%{http_code}\n' "$JAEGER_UI/api/services"
bash "$SKILL_DIR/scripts/instancja.sh" stop > /dev/null
# oczekiwane: 400
# oczekiwane: 404
```

Parametry `query.start_time_min` i `query.start_time_max` przyjmują tylko RFC3339
(`2026-10-10T12:00:00Z`), choć odpowiedź podaje czasy w nanosekundach. Stare API v1 (`/api/services`,
`/api/traces`) z przykładów dla Jaegera 1.x nie istnieje.

### Ślady trwałe w Badger po restarcie

```bash przepis
S="$SKILL_DIR/scripts"
bash "$S/instancja.sh" start badger 28716 > /dev/null
. ./jaeger.env
python3 "$S/wyslij-span.py" "$OTEL_EXPORTER_OTLP_ENDPOINT" magazyn rezerwacja > /dev/null
sleep 2
bash "$S/instancja.sh" stop > /dev/null
bash "$S/instancja.sh" start badger 28716 > /dev/null
curl -s "$JAEGER_UI/api/v3/services"; echo
bash "$S/instancja.sh" stop > /dev/null
ls badger
# oczekiwane: {"services":["magazyn"]}
# oczekiwane: klucze
```

Katalog `badger/` powstaje w bieżącym katalogu (ścieżki względne w konfiguracji) — uruchamiaj
instancję z katalogu projektu. Magazyn w pamięci wystarcza do jednorazowej diagnozy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `address already in use` | domyślne porty zajęte przez inny projekt | konfiguracja z `assets/` i własny `PORT_UI` |
| nasłuch na wszystkich interfejsach | start bez konfiguracji (`jaeger` bez argumentów) | zawsze `--config` z adresami `127.0.0.1` |
| `malformed parameter query.start_time_min` | liczba zamiast RFC3339 | `date -u +%Y-%m-%dT%H:%M:%SZ` |
| `404 page not found` dla `/api/services` | API v1 z Jaegera 1.x | `/api/v3/services`, `/api/v3/traces` |
| brak śladów po restarcie | magazyn `memory` | `config-badger.yaml` |
| ślad nie dochodzi z aplikacji | eksporter wysyła na 4318 albo gRPC zamiast HTTP | `OTEL_EXPORTER_OTLP_ENDPOINT` z `jaeger.env`, `OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf` |

Instancję zatrzymuj (`instancja.sh stop`) po zakończeniu diagnozy; proces działa dalej po
zamknięciu sesji.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/instancja.sh` | start instancji (`start pamiec\|badger PORT_UI`) z portami na 127.0.0.1 i plikiem `jaeger.env`; `stop` |
| `scripts/wyslij-span.py` | próbny ślad OTLP/JSON bez SDK, do sprawdzenia odbiornika |
| `assets/config-pamiec.yaml` | konfiguracja all-in-one z magazynem w pamięci, wzór dla projektu |
| `assets/config-badger.yaml` | to samo z trwałym magazynem Badger |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jaeger` · danaco-id-0287 · plik `SKILL.md`

---
name: uslugi-python-w-piaskownicy
description: "Sześć narzędzi Pythona, które albo stawiają serwer/usługę (`uvicorn` — serwer ASGI, `gradio` — szybki interfejs WWW z pojedynczej funkcji Pythona), albo dotyczą łączenia z zewnętrznymi usługami/protokołami (`mcp` — biblioteka i CLI Model Context Protocol, `tiny-agents` — lekkie agenty AI korzystające z MCP), albo obserwują takie usługi (`opentelemetry-bootstrap`/`opentelemetry-instrument` — automatyczne śledzenie/telemetria aplikacji Pythona). Sięgaj po ten skill, gdy trzeba: postawić tymczasowy serwer HTTP/ASGI i zmierzyć jego wydajność (k6), uniknąć blokowania pętli zdarzeń, zbudować szybki interaktywny podgląd WWW funkcji dla klienta i przetestować go programowo, napisać i przetestować własny serwer MCP prawdziwym klientem, uruchomić agenta z narzędziami MCP, albo dodać śledzenie wywołań do aplikacji Pythona i zmierzyć jego narzut. Serwery uruchamiaj efemerycznie: na porcie 127.0.0.1, z czekaniem na gotowość i zatrzymaniem po teście."
---

# Usługi Pythona: uvicorn, gradio, mcp, tiny-agents, OpenTelemetry

## 1. Do czego służy i kiedy sięgać

| Polecenie | Rola | Środowisko (w PATH przez `/danaco-nexus/danaco-programs/bin`) |
|---|---|---|
| `uvicorn` 0.53.0 | serwer ASGI dla Starlette/FastAPI/gołego ASGI | `bezpieczenstwo/semgrep/srodowisko` (jest Starlette 1.6, httpx, **bez** FastAPI) |
| `gradio` 6.15.1 | interfejs WWW z funkcji Pythona | `obraz/rembg/srodowisko` (jest FastAPI 0.128, `gradio_client`) |
| `mcp` 1.29.0 | SDK i CLI Model Context Protocol (`FastMCP`, klient stdio) | `semgrep` (z `typer` – CLI działa) |
| `tiny-agents` | agent: model przez API zgodne z OpenAI + narzędzia MCP | `kod/python/srodowiska/wiedza` – **bez pakietu `mcp`** (sekcja 6) |
| `opentelemetry-instrument`/`-bootstrap` 0.58b0 | automatyczne śledzenie (distro, instrumentacja `requests`, `threading`) | `semgrep` |

**Kiedy NIE:** produkcyjny serwer WWW → `caddy`; trwała usługa → systemd poza zakresem zadania; testy
obciążeniowe z rozbudowanym scenariuszem → `k6`/`locust` (osobne skille); frontend z własnym
wyglądem → Vite/React + API, nie Gradio.

**Zasada pracy z serwerami:** nasłuch tylko `127.0.0.1`, port jawnie, czekanie na gotowość pętlą
(nie `sleep N`), zatrzymanie po PID i sprawdzenie, że port zwolniony:
```bash
czekaj(){ for i in $(seq 1 80); do curl -sf "http://127.0.0.1:$1/zdrowie" >/dev/null && return 0; sleep 0.1; done; return 1; }
uvicorn aplikacja:app --host 127.0.0.1 --port 14101 --log-level warning & P=$!
czekaj 14101 || { echo "nie wstał"; kill $P; }
# … testy …
kill $P; wait $P 2>/dev/null; ss -ltn | grep -c :14101    # 0
```
Nie zabijaj procesów przez `pkill -f`/`pgrep -f` wzorcem z wiersza poleceń – trafia też we własną
powłokę (sprawdzone: przerwało bieżące polecenie kodem 144).

## 2. uvicorn – serwer ASGI i pętla zdarzeń

**Wiedza kluczowa.** uvicorn obsługuje wszystkie żądania jednego procesu w jednej pętli zdarzeń.
`async def` z wywołaniem blokującym (`time.sleep`, `requests.get`, ciężkie obliczenia, synchroniczny
sterownik bazy) zatrzymuje **wszystkie** żądania. Zwykła funkcja `def` jako endpoint Starlette/FastAPI
idzie do puli wątków – czekanie na I/O nie blokuje pętli. Obliczenia CPU skaluje tylko wiele procesów
(`--workers N`), bo GIL.

**Pomiar (02.10.2026, `references/aplikacja.py`, k6 20 VU × 5 s, `references/obciazenie.js`):**

| Endpoint (opóźnienie 0,2 s) | 1 proces: żądań/s | mediana | p95 |
|---|---|---|---|
| `async def` + `await asyncio.sleep` | 98,9 | 202 ms | 203 ms |
| `async def` + `time.sleep` (**błąd**) | **5,0** | **3,4 s** | 6,2 s |
| `def` + `time.sleep` (pula wątków) | 98,2 | 202 ms | 203 ms |
| CPU (pętla 2 mln) | 31 | 606 ms | 868 ms |
| CPU, `--workers 4` | 125 | 157 ms | 220 ms |
| `time.sleep` w `async`, `--workers 4` | 16 | 602 ms | 2,44 s |

Wnioski: jedno blokujące wywołanie w `async def` dzieli przepustowość przez 20; dodanie procesów
tylko maskuje błąd (16/s zamiast 99/s). Rozpoznanie w wyniku: mediana ≫ czasu pracy endpointu i rośnie
z liczbą równoczesnych użytkowników. Naprawa: `await` na bibliotece asynchronicznej (`httpx.AsyncClient`,
`asyncpg`), `def` zamiast `async def`, albo `await run_in_threadpool(funkcja)`.

```bash
cd references && PORT=14101 SCIEZKA=/async k6 run -q obciazenie.js      # http_reqs, http_req_duration p(95)
```
**Ile procesów:** CPU – liczba rdzeni przeznaczonych dla usługi (na serwerze współdzielonym 2–4); I/O –
1 proces wystarcza. Każdy proces to osobna pamięć i osobny stan (nie trzymaj sesji w zmiennej globalnej).
Opcje produkcyjne: `--proxy-headers --forwarded-allow-ips 127.0.0.1` za `caddy`, `--timeout-graceful-shutdown 10`,
`--limit-concurrency` (odrzuca nadmiar kodem 503 zamiast kolejkować w nieskończoność).

## 3. gradio – demo funkcji i test programowy

```bash
G=/danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python
env -u DISPLAY GRADIO_ANALYTICS_ENABLED=False $G references/demo_gradio.py &    # port 14120, gotowe po 2,7 s
$G -c "
from gradio_client import Client
k = Client('http://127.0.0.1:14120', verbose=False)
print(list(k.view_api(print_info=False, return_format='dict')['named_endpoints']))   # ['/brutto']
print(k.predict(250, 8, api_name='/brutto'))"                                         # VAT 20.00 zł, brutto 270.00 zł
```
Pułapki sprawdzone 02.10.2026:
- **Nazwa endpointu = nazwa funkcji** (`/brutto`), nie `/predict` jak w starych przykładach –
  `api_name='/predict'` kończy się `Cannot find a function with api_name: /predict`. Zawsze najpierw
  `view_api()`. Stały kontrakt: `gr.Interface(..., api_name="oblicz")`.
- Stare `curl -X POST /api/predict` → `{"detail":"Not Found"}`; protokół 6.x to SSE pod
  `/gradio_api/call/<nazwa>` – używaj `gradio_client`.
- `share=False`, `inbrowser=False`, `GRADIO_ANALYTICS_ENABLED=False` (bez wysyłania telemetrii),
  `server_name="127.0.0.1"`.

**Dobre demo dla klienta:** etykiety z jednostkami (`Netto [zł]`), wartości domyślne pokazujące typowy
przypadek, ograniczone wybory (`Dropdown` zamiast wolnego tekstu), `examples=[…]`, czytelny błąd
(`raise gr.Error("…")`) zamiast śladu stosu, `flagging_mode="never"`.

## 4. mcp – własny serwer MCP i test prawdziwym klientem

`references/serwer_mcp.py` (FastMCP, narzędzie `brutto` + zasób `stawki://vat`) i
`references/test_mcp.py` (klient stdio: `initialize` → `list_tools` → `call_tool` → `read_resource`):
```bash
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
$S/python references/test_mcp.py references/serwer_mcp.py
# narzędzie: brutto | opis: Przelicza kwotę netto na brutto … | schemat: {"netto": {"type": "number"}, "stawka": {"default": 23, "type": "integer"}}
# wynik: {"netto": 100.0, "vat": 23.0, "brutto": 123.0, "stawka": 23} isError: False
# błąd: Error executing tool brutto: nieznana stawka VAT: 7 isError: True
```
**Co decyduje o jakości serwera MCP** (model widzi tylko nazwę, opis i schemat):
- docstring = opis narzędzia: co robi, jednostki, dopuszczalne wartości (tu stawki 23/8/5/0);
- typy argumentów z adnotacji → schemat JSON; wartości domyślne trafiają do schematu;
- błędy przez wyjątek z czytelnym komunikatem → klient dostaje `isError: True` i treść (model może
  poprawić wywołanie), nie zrywa sesji;
- wynik strukturalny (słownik) zamiast zdania – model i program kliencki łatwiej go użyją;
- **stdout należy do protokołu**: logi na stderr (`logging`, nie `print`). Sprawdzone w 1.29: `print` w
  narzędziu został po cichu odrzucony przez klienta (tekst zniknął); inne klienty mogą zerwać sesję.
Test zawsze prawdziwym klientem (jak wyżej) – samo „serwer się uruchamia” nic nie mówi.
`mcp dev` uruchamia Inspector przez `npx` (sieć, przeglądarka) – w pracy bez okna używaj `test_mcp.py`.

## 5. OpenTelemetry – śledzenie i jego koszt

W środowisku `semgrep` jest distro i instrumentacja `requests`/`threading`. Pomiar 500 żądań
`requests` do lokalnego uvicorn (`references/klient.py`):
```bash
OTEL_SERVICE_NAME=klient-test OTEL_TRACES_EXPORTER=console OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none \
  opentelemetry-instrument $S/python references/klient.py 500 14101 > otel.out   # liczba żądań, port
grep -c '"trace_id"' otel.out       # 500 – jeden span na żądanie, atrybuty http.method/url/status_code
```
| Wariant | ms/żądanie |
|---|---|
| bez instrumentacji | 0,256 |
| instrumentacja, eksporter `none` | 0,289 (+13 %) |
| instrumentacja, eksporter `console` | 0,333 (+30 %) |

Narzut jest stały na wywołanie (~0,03–0,08 ms) – pomijalny przy żądaniach trwających milisekundy,
istotny w ciasnych pętlach. Brak pakietu `opentelemetry-instrumentation-<biblioteka>` = brak spanów
bez żadnego ostrzeżenia; listę brakujących pokaże `opentelemetry-bootstrap -a requirements` (tylko
odczyt). `-a install` instaluje do aktywnego środowiska – nigdy w środowisku współdzielonym, tylko we
własnym `uv venv` projektu. Produkcyjnie: `OTEL_TRACES_EXPORTER=otlp` +
`OTEL_EXPORTER_OTLP_ENDPOINT`, próbkowanie `OTEL_TRACES_SAMPLER=parentbased_traceidratio`,
`OTEL_TRACES_SAMPLER_ARG=0.1`.

## 6. tiny-agents – stan na tym serwerze

- **Polecenie z `/danaco-nexus/danaco-programs/bin` nie obsłuży żadnego serwera MCP**: środowisko `wiedza` nie ma
  pakietu `mcp` (`ModuleNotFoundError: No module named 'mcp'` przy pierwszym serwerze w `agent.json`).
  Obejście bez zmian w programach: własne środowisko w katalogu zadania (0,3 s, 52 MB):
  `uv venv ta-venv && uv pip install --python ta-venv/bin/python "huggingface_hub[mcp]==1.31.0"`.
- Model lokalny przez `llama-server` (`"endpointUrl": "http://127.0.0.1:PORT/v1"`) wymaga
  `HF_HUB_OFFLINE=0` – globalny tryb offline blokuje **każde** żądanie klienta HF, także do 127.0.0.1
  (`OfflineModeIsEnabled: Cannot reach http://127.0.0.1:14110/v1/chat/completions`).
- **Polskie modele z katalogu nie wywołują narzędzi**: Bielik-Minitron 7B i Bielik 11B v3 w
  `llama-server --jinja` na zapytanie z `tools` odpowiadają tekstem (`tool_calls: None`), zmyślając
  wywołanie w treści. Agent z narzędziami potrzebuje modelu trenowanego do function calling – na
  serwerze takiego GGUF nie ma (stan 02.10.2026).
- Agent czytający z potoku nie kończy się na `exit` po EOF – zapętla się; zawsze `timeout -k`.
- Hugging Face Inference (zdalnie) wymaga `HF_TOKEN` – bez niego `401 Unauthorized`.

## 7. Weryfikacja i kryteria odbioru

- Serwer: odpowiedź `/zdrowie` 200 w < 3 s od startu; port zwolniony po teście.
- Wydajność: k6 – `http_req_failed` 0 %, p95 w budżecie zlecenia; porównaj mediana vs czas pracy
  endpointu (duża różnica = blokowanie pętli albo kolejka).
- Gradio: `view_api()` pokazuje oczekiwane nazwy, `predict` zwraca poprawny wynik dla przykładów.
- MCP: `test_mcp.py` – lista narzędzi z opisem i schematem, wywołanie poprawne i błędne (`isError`).
- Telemetria: liczba spanów = liczba operacji, atrybuty HTTP obecne.

## 8. Licencja

uvicorn – BSD-3-Clause; gradio, huggingface_hub, OpenTelemetry – Apache 2.0; mcp SDK – MIT; k6 – AGPL-3.0
(narzędzie testowe, nie dystrybuuj zmodyfikowanego). Modele wywoływane przez agentów – własne licencje.

# k6 – opcje, API skryptu i przepisy podstawowe

Przepisy sprawdzone 29.09.2026 (k6 v2.2.0) na lokalnym serwerze testowym; ponownie potwierdzone
02.10.2026: kody wyjścia 0/99/107, `handleSummary`, `--summary-export`, `--out csv`, `abortOnFail`.
Porty w przepisach (18790) pochodzą z pierwotnych prób – używaj portów ze swojego przydziału.

## 1. Opcje `k6 run` i API skryptu

`k6 run [opcje] skrypt.js|archiwum.tar`:

| Opcja | Znaczenie |
|---|---|
| `-u/--vus N`, `-d/--duration 30s`, `-i/--iterations N`, `-s/--stage 30s:50` | proste nadpisanie `options` |
| `-e/--env K=W` | zmienne dla skryptu (`__ENV.K`); `--include-system-env-vars` przekazuje całe środowisko |
| `--summary-export PLIK` | podsumowanie JSON (czasy w ms, progi: `true` = **przekroczony**) |
| `--summary-mode compact\|full\|disabled`, `--summary-trend-stats "avg,p(95),p(99),max"`, `--summary-time-unit ms` | kształt podsumowania |
| `-o/--out json=PLIK`, `csv=PLIK` | surowe punkty pomiarowe |
| `--no-thresholds`, `--quiet`, `--no-color`, `-v` | tryby wyjścia |
| `--http-debug[=full]` | zapis żądań i odpowiedzi (nagłówki; `full` z treścią) |
| `--rps N`, `--batch`, `--batch-per-host`, `--max-redirects`, `--no-connection-reuse`, `--discard-response-bodies`, `--insecure-skip-tls-verify`, `--user-agent` | zachowanie klienta HTTP |
| `--blacklist-ip`, `--block-hostnames` | zabezpieczenie przed przypadkowym trafieniem w cudze adresy |
| `--tag K=W`, `--system-tags` | tagi metryk |
| `--no-setup`, `--no-teardown`, `-p/--paused`, `-l/--linger`, `-a/--address` | przebieg i REST API sterujące |

Skrypt: `export const options = {…}` (`vus`, `duration`, `iterations`, `stages`, `scenarios`,
`thresholds`), `export default function () {…}` (iteracja), opcjonalnie `setup()`, `teardown()`,
`handleSummary(data)`. Moduły: `k6/http` (`get`, `post`, `batch`…), `k6` (`check`, `group`, `sleep`),
`k6/data` (`SharedArray`), `open()` do plików (tylko w kodzie inicjalizacji).

## 2. Przepisy krok po kroku (sprawdzone 29.09.2026)

Cel prób: lokalny serwer testowy (bez obciążania czegokolwiek poza tym procesem). Katalog:
`P="$TMPDIR/k6-proba"; mkdir -p "$P"; cd "$P"; export K6_NO_USAGE_REPORT=true`.

### Przepis 1. Lokalny serwer API do prób

```bash
cat > serwer.py <<'EOF'
import http.server, time, json, random
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def odp(self, kod, tresc):
        b = tresc.encode(); self.send_response(kod); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/api/produkty"): self.odp(200, json.dumps([{"id": i, "nazwa": f"P{i}"} for i in range(20)]))
        elif self.path.startswith("/wolno"): time.sleep(0.2); self.odp(200, "{}")
        elif self.path.startswith("/czasem-blad"): self.odp(500 if random.random() < 0.1 else 200, "{}")
        else: self.odp(404, "{}")
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); dane = json.loads(self.rfile.read(n) or b"{}")
        self.odp(201 if dane.get("sku") else 400, json.dumps({"ok": bool(dane.get("sku"))}))
http.server.ThreadingHTTPServer(("127.0.0.1", 18790), H).serve_forever()
EOF
timeout 1800 /usr/bin/python3 serwer.py &
```

### Przepis 2. Pierwszy test: stała liczba użytkowników i `check`

```js
// test1.js
import http from 'k6/http';
import { check, sleep } from 'k6';
export const options = { vus: 5, duration: '5s' };
export default function () {
  const res = http.get('http://127.0.0.1:18790/api/produkty');
  check(res, { 'status 200': (r) => r.status === 200, 'jest 20 produktów': (r) => r.json().length === 20 });
  sleep(0.1);
}
```

```bash
k6 run --quiet test1.js
# checks_succeeded...: 100.00% 500 out of 500
# http_req_duration..: avg=720.95µs … p(90)=893.36µs p(95)=970.97µs
# http_reqs..........: 250 49.353753/s     iteration_duration: avg=101.28ms
```

`sleep(0.1)` wyznacza tempo: 5 VU × ok. 10 iteracji/s = 49 żądań/s. Bez `sleep` VU odpytuje serwer
tak szybko, jak może (ruch „maszynowy”, nie użytkownika).

### Przepis 3. Rampa obciążenia i progi — test, który ma prawo nie przejść

```js
// test2.js
import http from 'k6/http';
import { check } from 'k6';
export const options = {
  stages: [ { duration: '2s', target: 10 }, { duration: '2s', target: 10 }, { duration: '1s', target: 0 } ],
  thresholds: { http_req_duration: ['p(95)<150'], http_req_failed: ['rate<0.01'], checks: ['rate>0.99'] },
};
export default function () {
  http.get('http://127.0.0.1:18790/wolno');
  const r = http.get('http://127.0.0.1:18790/czasem-blad');
  check(r, { 'bez 500': (x) => x.status !== 500 });
}
```

```bash
k6 run --quiet --summary-export wynik2.json test2.js; echo $?
# █ THRESHOLDS
#   checks            ✗ 'rate>0.99' rate=87.78%
#   http_req_duration ✗ 'p(95)<150' p(95)=241.89ms
# level=error msg="thresholds on metrics 'checks, http_req_duration, http_req_failed' have been crossed"
# 99
```

Kod **99** oznacza przekroczone progi; 0 — wszystko w normie. Przy progach czasowych jednostką są
milisekundy (`p(95)<150` = 150 ms).

### Przepis 4. Jak czytać `--summary-export`

```bash
jq -c '.metrics.http_req_duration | {avg, "p(95)": .["p(95)"], thresholds}' wynik2.json
# {"avg":139.64,"p(95)":241.89,"thresholds":{"p(95)<150":true}}      ← true = próg PRZEKROCZONY
jq -c '.metrics.http_req_failed' wynik2.json
# {"passes":16,"fails":246,"thresholds":{"rate<0.01":true},"value":0.0610687}
```

W tym formacie: czasy w **milisekundach** (jak w konsoli), a wartość progu `true` oznacza „przekroczony”,
`false` — „spełniony” (sprawdzone na teście przechodzącym: `{"p(95)<500":false}` przy kodzie 0).
Dla metryk typu Rate (`http_req_failed`) `passes` to liczba wartości „prawda” — tu 16 nieudanych żądań,
a `value` to odsetek (6,1%). Do decyzji w CI i tak najpewniejszy jest kod wyjścia.

### Przepis 5. Własny raport: `handleSummary()`

```js
// test3.js
import http from 'k6/http';
export const options = { vus: 2, iterations: 20, thresholds: { http_req_duration: ['p(95)<500'] } };
export default function () { http.get('http://127.0.0.1:18790/api/produkty'); }
export function handleSummary(data) {
  const m = data.metrics.http_req_duration;
  return {
    'podsumowanie.json': JSON.stringify(data, null, 2),
    stdout: `p95 = ${m.values['p(95)'].toFixed(2)} ms, próg: ${m.thresholds['p(95)<500'].ok ? 'OK' : 'PRZEKROCZONY'}\n`,
  };
}
```

```bash
k6 run --quiet test3.js          # p95 = 41.87 ms, próg: OK
jq -c '.metrics.http_req_duration.thresholds' podsumowanie.json   # {"p(95)<500":{"ok":true}}
```

W `handleSummary` progi mają pole `ok` (odwrotnie niż w `--summary-export`). Zwracany obiekt mapuje
nazwy plików (albo `stdout`/`stderr`) na treść — tak powstają raporty JSON, Markdown czy JUnit dla CI.

### Przepis 6. Ruch mieszany: scenariusze, stałe tempo, grupy, tagi, dane z CSV

```bash
printf 'sku,ilosc\nA1,2\nB2,1\n,3\nC3,5\n' > zamowienia.csv
```

```js
// test4.js
import http from 'k6/http';
import { check, group } from 'k6';
import { SharedArray } from 'k6/data';
const BAZA = __ENV.BAZA || 'http://127.0.0.1:18790';
const zamowienia = new SharedArray('zamowienia', () =>
  open('./zamowienia.csv').trim().split('\n').slice(1).map((w) => { const [sku, ilosc] = w.split(','); return { sku, ilosc: Number(ilosc) }; }));
export const options = {
  scenarios: {
    przegladanie: { executor: 'constant-arrival-rate', rate: 50, timeUnit: '1s', duration: '4s', preAllocatedVUs: 10, exec: 'przegladaj' },
    zakupy: { executor: 'per-vu-iterations', vus: 2, iterations: 4, exec: 'kup', startTime: '1s' },
  },
  thresholds: { 'http_req_duration{scenario:przegladanie}': ['p(95)<200'], 'checks{grupa:zakup}': ['rate>0.7'] },
};
export function przegladaj() {
  group('katalog', () => { http.batch([['GET', `${BAZA}/api/produkty`], ['GET', `${BAZA}/api/produkty?strona=2`]]); });
}
export function kup() {
  const z = zamowienia[(__VU + __ITER) % zamowienia.length];
  const r = http.post(`${BAZA}/api/zamowienia`, JSON.stringify(z), { headers: { 'Content-Type': 'application/json' }, tags: { grupa: 'zakup' } });
  check(r, { 'przyjęte (201)': (x) => x.status === 201 }, { grupa: 'zakup' });
}
```

```bash
k6 run --quiet -e BAZA=http://127.0.0.1:18790 test4.js; echo $?
# ✓ 'rate>0.7' rate=75.00%          ✓ 'p(95)<200' p(95)=546.65µs
# ✗ przyjęte (201)  ↳ 75% — ✓ 6 / ✗ 2   (wiersz CSV bez SKU → 400)
# http_reqs: 408   iterations: 208   → 0
```

`constant-arrival-rate` utrzymuje 50 iteracji/s niezależnie od czasu odpowiedzi (model „otwarty” — jak
prawdziwy ruch); `per-vu-iterations` wykonuje dokładną liczbę akcji. Progi z filtrem
`metryka{tag:wartość}` oceniają wybraną część ruchu. `http.batch` wysyła żądania równolegle
(domyślnie do 20, 6 na host).

### Przepis 7. Przerwanie testu przy oczywistej porażce

```js
export const options = { vus: 5, duration: '20s',
  thresholds: { http_req_duration: [{ threshold: 'p(95)<100', abortOnFail: true, delayAbortEval: '2s' }] } };
```

```bash
k6 run --quiet test5.js; echo $?     # po 4 s zamiast 20 s: kod 99
# level=error msg="thresholds on metrics 'http_req_duration' were crossed; at least one has abortOnFail enabled, stopping test prematurely"
```

Oszczędza czas i nie obciąża dalej usługi, która już nie spełnia wymagań. `delayAbortEval` daje
czas na rozgrzanie (pierwsze żądania bywają wolniejsze).

### Przepis 8. Surowe metryki do własnej analizy

```bash
k6 run --quiet -u 2 -i 10 --out json=metryki.json --out csv=metryki.csv test1.js
wc -l < metryki.json          # 164 wiersze NDJSON (definicje metryk i punkty)
jq -r 'select(.type=="Point" and .metric=="http_req_duration") | .data.value' metryki.json | sort -n | tail -1   # najwolniejsze żądanie (ms)
head -1 metryki.csv           # metric_name,timestamp,metric_value,check,error,…,status,…,url,…
```

CSV otworzysz w `duckdb`/`qsv`/`mlr` i policzysz własne statystyki (np. p99 na adres); przy długich
testach pliki rosną szybko — ogranicz `--system-tags` albo test.

### Przepis 9. Kontrola skryptu przed uruchomieniem, archiwum, szablon

```bash
k6 inspect test4.js | jq -c '{scen: (.scenarios|keys), th: (.thresholds|keys)}'
# {"scen":["przegladanie","zakupy"],"th":["checks{grupa:zakup}","http_req_duration{scenario:przegladanie}"]}
k6 archive test4.js -O test4.tar && k6 run -e BAZA=http://127.0.0.1:18790 test4.tar   # skrypt + dane w jednym pliku
k6 deps test4.js              # zależności i importy skryptu
k6 new nowy.js                # New script created: nowy.js (minimal template)
```

Uwaga: szablon z `k6 new` celuje w `https://quickpizza.grafana.com` (10 VU, 30 s) — **zmień adres przed
uruchomieniem**, inaczej obciążysz zewnętrzny serwis.

### Przepis 10. Podgląd ruchu dla diagnozy

```bash
k6 run --quiet -u 1 -i 1 --http-debug test1.js
# level=info msg="Request:\nGET /api/produkty HTTP/1.1\nHost: 127.0.0.1:18790\nUser-Agent: Grafana k6/2.2.0 …"
# level=info msg="Response:\nHTTP/1.1 200 OK\nContent-Length: 540 …"
```

Uruchamiaj z 1 VU i 1 iteracją — przy obciążeniu log zaleje terminal. `--http-debug=full` dodaje treść.
Domyślny nagłówek `User-Agent: Grafana k6/2.2.0` (widoczny wyżej) pozwala odfiltrować ruch testowy
w logach i statystykach serwera; `--user-agent` zmienia go, gdy usługa inaczej traktuje boty.

### Przepis 11. Bramka wydajności w CI

```bash
K6_NO_USAGE_REPORT=true k6 run --quiet -e BAZA="$STAGING" --summary-export "$TMPDIR/k6.json" testy/obciazenie/api.js
kod=$?
[ $kod -eq 99 ] && echo "Przekroczone progi wydajności" && exit 1
[ $kod -ne 0 ] && echo "Błąd uruchomienia k6 ($kod)" && exit 1
jq -r '"p95=\(.metrics.http_req_duration["p(95)"]|floor) ms, błędy=\(.metrics.http_req_failed.value*100) %"' "$TMPDIR/k6.json"
```

Adres celu z `-e`, progi w skrypcie, raport JSON jako artefakt. Uruchamiaj na środowisku testowym
(staging) z danymi testowymi, nigdy na produkcji bez uzgodnienia okna.

### Przepis 12. Ochrona przed trafieniem w cudze adresy

```bash
k6 run --quiet -u 1 -i 1 --block-hostnames '*.grafana.com' nowy.js
# level=warning msg="Request Failed" error="Get \"https://quickpizza.grafana.com\": hostname (quickpizza.grafana.com) is in a blocked pattern (*.grafana.com)"
k6 run --quiet -u 1 -i 1 --blacklist-ip 10.0.0.0/8 ip.js
# … error="Get \"http://10.1.2.3/\": IP (10.1.2.3) is in a blacklisted range (10.0.0.0/8)"
```

Zablokowane żądanie kończy się ostrzeżeniem i liczy jako nieudane (`http_req_failed`), ale nie
wychodzi z serwera. W CI dopisz blokady domen z szablonów i bibliotek oraz sieci, których test nie
powinien dotykać (np. adresy produkcyjne, gdy celem jest staging).

## 3. autocannon – szybki test jednego adresu

`autocannon` 8.0.0 (`/danaco-nexus/danaco-programs/kod/node/bin/autocannon`) to szybki test obciążeniowy jednego adresu HTTP/HTTPS bez pisania scenariusza. Do scenariuszy z logowaniem i wieloma krokami służy `k6`; autocannon odpowiada na pytanie „ile żądań na sekundę wytrzyma ten adres”.

```
autocannon -c 50 -d 20 http://127.0.0.1:3000/api/produkty
```

| Opcja | Znaczenie |
|---|---|
| `-c N` | liczba równoległych połączeń (domyślnie 10) |
| `-d S` | czas testu w sekundach (domyślnie 10) |
| `-p N` | pipelining żądań na połączenie |
| `-m METODA`, `-H Nazwa=wartość`, `-b TREŚĆ` | metoda, nagłówek, treść |
| `--json` | wynik maszynowy (żądania na sekundę, opóźnienia p50–p99, przepustowość) |

Test wolno kierować wyłącznie na własną usługę na `127.0.0.1` lub adres wskazany przez właściciela; obciążanie cudzych serwerów jest niedozwolone. Wynik `--version` w próbie: „autocannon v8.0.0”.

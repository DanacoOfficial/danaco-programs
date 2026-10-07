// Uniwersalny scenariusz k6 (model otwarty – tempo przybywania żądań niezależne od czasu odpowiedzi).
// Parametry przez -e:
//   BAZA      adres usługi (wymagany), np. http://127.0.0.1:19020
//   TYP       dym | obciazenie | stres | skok | wytrzymalosc | przelom   (domyślnie dym)
//   RPS       docelowe tempo iteracji/s dla obciążenia (domyślnie 50)
//   CZAS      czas fazy głównej (domyślnie 30s; wytrzymałość: 10m)
//   P95       próg p95 czasu odpowiedzi w ms (domyślnie 300)
//   BLEDY     próg odsetka błędów (domyślnie 0.01)
//   SCIEZKI   ścieżki GET rozdzielone przecinkami (domyślnie /api/produkty)
//   WYNIK     prefiks plików raportu (domyślnie wyniki/k6) → .json, .junit.xml, .txt
// Przykład: k6 run -e BAZA=http://127.0.0.1:19020 -e TYP=obciazenie -e RPS=100 scenariusz.js
import http from 'k6/http';
import { check } from 'k6';

const BAZA = __ENV.BAZA;
if (!BAZA) throw new Error('podaj -e BAZA=http://host:port');
const TYP = __ENV.TYP || 'dym';
const RPS = Number(__ENV.RPS || 50);
const CZAS = __ENV.CZAS || (TYP === 'wytrzymalosc' ? '10m' : '30s');
const P95 = Number(__ENV.P95 || 300);
const BLEDY = Number(__ENV.BLEDY || 0.01);
const SCIEZKI = (__ENV.SCIEZKI || '/api/produkty').split(',');
const WYNIK = __ENV.WYNIK || 'wyniki/k6';

const vu = (rps) => ({ preAllocatedVUs: Math.max(10, Math.ceil(rps / 10)), maxVUs: Math.max(50, rps * 2) });
const SCENARIUSZE = {
  dym: { executor: 'constant-arrival-rate', rate: 5, timeUnit: '1s', duration: '10s', ...vu(5) },
  obciazenie: { executor: 'ramping-arrival-rate', startRate: 1, timeUnit: '1s', ...vu(RPS),
    stages: [{ target: RPS, duration: '10s' }, { target: RPS, duration: CZAS }, { target: 0, duration: '5s' }] },
  stres: { executor: 'ramping-arrival-rate', startRate: 1, timeUnit: '1s', ...vu(RPS * 2),
    stages: [{ target: RPS, duration: '10s' }, { target: RPS, duration: CZAS },
             { target: RPS * 2, duration: '10s' }, { target: RPS * 2, duration: CZAS }, { target: 0, duration: '5s' }] },
  skok: { executor: 'ramping-arrival-rate', startRate: Math.ceil(RPS / 5), timeUnit: '1s', ...vu(RPS * 3),
    stages: [{ target: Math.ceil(RPS / 5), duration: '10s' }, { target: RPS * 3, duration: '2s' },
             { target: RPS * 3, duration: '20s' }, { target: Math.ceil(RPS / 5), duration: '2s' }, { target: Math.ceil(RPS / 5), duration: '20s' }] },
  wytrzymalosc: { executor: 'constant-arrival-rate', rate: RPS, timeUnit: '1s', duration: CZAS, ...vu(RPS) },
  przelom: { executor: 'ramping-arrival-rate', startRate: 1, timeUnit: '1s', ...vu(RPS),
    stages: [{ target: RPS, duration: CZAS }] },   // liniowo do RPS; czytaj, gdzie p95 i błędy „łamią się”
};
if (!SCENARIUSZE[TYP]) throw new Error(`nieznany TYP=${TYP}`);

export const options = {
  scenarios: { [TYP]: SCENARIUSZE[TYP] },
  thresholds: {
    // czas tylko udanych odpowiedzi: przy awarii (connection refused) czasy = 0 ms i próg „przechodzi”
    'http_req_duration{expected_response:true}': [{ threshold: `p(95)<${P95}`, abortOnFail: TYP === 'przelom', delayAbortEval: '5s' }],
    http_req_failed: [`rate<${BLEDY}`],
    checks: ['rate>0.99'],
    dropped_iterations: [`count<${Math.max(1, Math.ceil(RPS * 0.01))}`],  // generator nie nadążał = wynik niewiarygodny
  },
  summaryTrendStats: ['avg', 'med', 'p(90)', 'p(95)', 'p(99)', 'max'],
  userAgent: 'DanacoK6/1.0 (test obciazeniowy)',
};

export default function () {
  const sciezka = SCIEZKI[(__ITER + __VU) % SCIEZKI.length];
  const r = http.get(`${BAZA}${sciezka}`, { tags: { name: sciezka } });
  check(r, {
    'status 2xx': (x) => x.status >= 200 && x.status < 300,
    'treść niepusta': (x) => (x.body || '').length > 0,
  });
}

function xml(s) { return String(s).replace(/[<>&"]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c])); }

export function handleSummary(data) {
  const m = data.metrics;
  const progi = [];
  for (const [nazwa, metryka] of Object.entries(m)) {
    for (const [prog, wynik] of Object.entries(metryka.thresholds || {})) progi.push({ nazwa, prog, ok: wynik.ok });
  }
  const d = m.http_req_duration.values;
  const tekst = [
    `TYP=${TYP} BAZA=${BAZA} RPS=${RPS}`,
    `żądania: ${m.http_reqs.values.count} (${m.http_reqs.values.rate.toFixed(1)}/s), błędy: ${(m.http_req_failed.values.rate * 100).toFixed(2)} %, ` +
      `pominięte iteracje: ${m.dropped_iterations ? m.dropped_iterations.values.count : 0}, maks. VU: ${m.vus_max.values.max}`,
    `czas [ms]: med ${d.med.toFixed(1)}  p90 ${d['p(90)'].toFixed(1)}  p95 ${d['p(95)'].toFixed(1)}  p99 ${d['p(99)'].toFixed(1)}  max ${d.max.toFixed(1)}`,
    ...progi.map((p) => `${p.ok ? 'OK ' : 'ŹLE'} ${p.nazwa} ${p.prog}`),
  ].join('\n') + '\n';
  const junit = `<?xml version="1.0" encoding="UTF-8"?>\n<testsuite name="k6 ${xml(TYP)}" tests="${progi.length}" failures="${progi.filter((p) => !p.ok).length}">\n` +
    progi.map((p) => `  <testcase classname="${xml(p.nazwa)}" name="${xml(p.prog)}">${p.ok ? '' : `<failure message="próg przekroczony"/>`}</testcase>`).join('\n') + '\n</testsuite>\n';
  return { stdout: tekst, [`${WYNIK}.json`]: JSON.stringify(data, null, 1), [`${WYNIK}.junit.xml`]: junit, [`${WYNIK}.txt`]: tekst };
}

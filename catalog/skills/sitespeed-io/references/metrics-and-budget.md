---
skill: sitespeed-io
danaco-id: danaco-id-1054
program: sitespeed.io
plik: references/metrics-and-budget.md
temat: "Progi Core Web Vitals, pełna lista kluczy budżetu, profile łącza, tryb crawlera i tematy pomocy"
---

# Metryki, klucze budżetu i profile

## Kiedy czytać ten plik

Gdy piszesz lub rozszerzasz plik budżetu (jakie klucze są dozwolone), raportujesz wynik klientowi
względem progów albo rozważasz profile łącza i tryb crawlera.

## Progi Core Web Vitals

| Metryka | Dobry | Wymaga poprawy | Słaby | Co ją zwykle psuje |
|---|---|---|---|---|
| TTFB | ≤ 0,8 s | 0,8–1,8 s | > 1,8 s | serwer, brak cache, przekierowania |
| FCP | ≤ 1,8 s | 1,8–3,0 s | > 3,0 s | skrypty i style blokujące w `<head>`, czcionki bez `font-display` |
| LCP | ≤ 2,5 s | 2,5–4,0 s | > 4,0 s | ciężki obraz główny, brak `fetchpriority="high"`, leniwe ładowanie obrazu nad zgięciem |
| CLS | ≤ 0,1 | 0,1–0,25 | > 0,25 | obrazy bez wymiarów, banery wstawiane nad treść, podmiana czcionek |
| TBT | ≤ 200 ms | 200–600 ms | > 600 ms | długie zadania JS po FCP: hydratacja, analityka, ciężkie biblioteki |

INP (reakcja na kliknięcie) w laboratorium bez scenariusza się nie zmierzy; jego przybliżeniem
jest TBT. Pomiar laboratoryjny służy porównaniu wersji, nie zastępuje danych użytkowników (CrUX).

## Klucze budżetu (sitespeed.io 42.7, `lib/support/friendlynames.js`)

Budżet ma postać `{"budget": {"<grupa>": {"<klucz>": limit}}}`. Klucz spoza listy przerywa
wtyczkę wyjątkiem `TypeError … reading 'path'` i kodem 1 bez pliku wyniku — wygląda to jak
przekroczony budżet, a nim nie jest.

| Grupa | Klucze | Limit |
|---|---|---|
| `googleWebVitals` | `timeToFirstByte`, `firstContentfulPaint`, `largestContentfulPaint`, `interactionToNextPaint`, `totalBlockingTime`, `cumulativeLayoutShift` | maksimum |
| `timings` | `firstPaint`, `firstContentfulPaint`, `largestContentfulPaint`, `loadEventEnd`, `fullyLoaded`, `serverResponseTime`, `backEndTime`, `pageLoadTime`, `SpeedIndex`, `FirstVisualChange`, `LastVisualChange`, `VisualComplete95` … | maksimum |
| `cpu` | `totalBlockingTime`, `maxPotentialFid`, `longTasks`, `longTasksTotalDuration` | maksimum |
| `pageinfo` | `cumulativeLayoutShift`, `domElements`, `documentHeight` | maksimum |
| `requests` | `total`, `html`, `javascript`, `css`, `image`, `font`, `httpErrors` | maksimum |
| `transferSize`, `contentSize` | `total`, `html`, `javascript`, `css`, `image`, `font`, `favicon`, `json`, `other`, `plain`, `svg` (bajty) | maksimum |
| `thirdParty` | `transferSize`, `requests` | maksimum |
| `score` | `score`, `bestpractice`, `privacy`, `performance` (Coach) | minimum |

Sprawdzone 10.10.2026: `firstContentfulPaint` (w `googleWebVitals` i w `timings`) jest
**pomijany bez ostrzeżenia** — FCP 704 ms przy limicie 300 nie pojawił się ani w `working`, ani
w `failing`. FCP pilnuj limitem `largestContentfulPaint` albo `jq` na
`browsertime.summary-total.json` (`.googleWebVitals.firstContentfulPaint.median`). Wartości
`timings.SpeedIndex` i `Visual*` istnieją tylko z `--visualMetrics true` (FFmpeg, dłuższy pomiar).

## Profile łącza (`-c`)

Dozwolone: `4g`, `3g`, `3gfast`, `3gslow`, `3gem`, `2g`, `cable`, `native` (domyślny), `custom`.
Domyślny silnik `external` niczego nie dławi — zakłada, że łącze ogranicza ktoś inny; silnik
`throttle` zmienia interfejs przez `tc` i wymaga roota, więc na współdzielonym serwerze go nie
używaj. Wpływ wolnego łącza szacuj z wagi zasobów (`transferSize`). Orientacyjnie według
dokumentacji Browsertime: `3g` ok. 1,6 Mb/s w dół i RTT 300 ms, `4g` ok. 9 Mb/s i 170 ms,
`cable` ok. 5 Mb/s i 28 ms.

## Tryb crawlera i tematy pomocy

`sitespeed.io --help crawler` opisuje odkrywanie podstron od adresu startowego (głębokość,
wzorce wykluczeń); do całego serwisu z oceną Lighthouse zwykle lepszy jest `unlighthouse-ci`.
Pełne opcje obszarów: `sitespeed.io --help budget|compare|chrome|video|metrics`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sitespeed-io` · danaco-id-1054 · plik `references/metrics-and-budget.md`

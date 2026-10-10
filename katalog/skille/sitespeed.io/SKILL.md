---
name: sitespeed.io
description: "Pomiar wydajności strony w Chrome bez okna (sitespeed.io 42.7, Browsertime, Coach): wiele przebiegów z medianą i zmiennością, Core Web Vitals (LCP, CLS, TBT, FCP, TTFB), porady Coach, budżet wydajności jako bramka CI (kod wyjścia 1), dane JSON do automatycznej analizy, statystyczne porównanie z pomiarem bazowym (Mann-Whitney, delta Cliffa), dławienie CPU. Uczy diagnozować przyczynę złego wyniku (skrypt blokujący przed FCP vs długie zadania po FCP, przesunięcia układu, waga obrazów) i raportować wynik klientowi względem progów. Sięgaj, gdy pada: zmierz szybkość strony, Core Web Vitals, porównaj przed i po optymalizacji, budżet wydajności, regresja wydajności, LCP, CLS, TBT."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# sitespeed.io — pomiar wydajności strony z wielu przebiegów

## 1. Do czego służy i kiedy sięgać

`sitespeed.io` otwiera stronę w prawdziwym Chrome (Chrome for Testing, bez okna) kilka razy,
zbiera metryki z każdego przebiegu i podaje medianę ze zmiennością. Dokłada porady Coach
(co poprawić), wagę i liczbę zasobów, zrzuty ekranu chwili LCP i przesunięcia układu, plik HAR.

| Zadanie | Narzędzie |
|---|---|
| stabilny pomiar kilku konkretnych adresów, porównanie przed/po, budżet w CI | **sitespeed.io** |
| jeden szybki audyt strony z oceną wydajności, dostępności i SEO | `lighthouse` |
| wszystkie podstrony serwisu naraz | `unlighthouse-ci` |
| progi Lighthouse w CI z historią | `lhci` (jeśli dostępny), `unlighthouse-ci` |
| obciążenie serwera wieloma użytkownikami | `locust`, `k6` — sitespeed mierzy jedną przeglądarkę |
| dostępność WCAG | `achecker`, `lighthouse` |

Pomiar laboratoryjny ≠ dane użytkowników (CrUX). Laboratorium daje powtarzalne porównanie
wersji; prawdziwe LCP u klientów zależy od ich urządzeń i łącza. INP (responsywność na kliknięcia)
w laboratorium bez scenariusza się nie zmierzy — jego przybliżeniem jest TBT.

## 2. Na serwerze (sprawdzone 01.10.2026)

- `sitespeed.io --version` → `42.7.0`. Nakładka `/danaco-nexus/danaco-programs/bin/sitespeed.io` sama dopisuje
  ścieżkę Chrome for Testing, zgodny chromedriver i `--browsertime.headless true`.
- Uruchamiaj z `env -u DISPLAY` (nie używaj współdzielonego ekranu wirtualnego) i
  `--video false --visualMetrics false`, chyba że potrzebny jest SpeedIndex/film (wymaga FFmpeg,
  wydłuża test).
- Czas: 3 przebiegi prostej strony ≈ 27–32 s, 5 przebiegów ≈ 45–50 s; każdy przebieg to nowy
  start Chrome. Katalog wyniku ≈ 6 MB na adres. Serwer testowy tylko na `127.0.0.1` i porcie
  z przydzielonego zakresu.
- Moduł `compare` woła polecenie `python` ze `scipy`; systemowy go nie ma
  (`ModuleNotFoundError: No module named 'scipy'`) — §5.6.

## 3. Jak czytać metryki i co je psuje

| Metryka | Dobry / słaby (Google) | Co ją zwykle psuje |
|---|---|---|
| TTFB | ≤ 0,8 s / > 1,8 s | serwer, brak cache po stronie serwera, przekierowania |
| FCP | ≤ 1,8 s / > 3,0 s | skrypty i style blokujące w `<head>`, czcionki bez `font-display` |
| LCP | ≤ 2,5 s / > 4,0 s | ciężki obraz główny, brak `fetchpriority="high"`, leniwe ładowanie obrazu powyżej zgięcia, blokowanie jak przy FCP |
| CLS | ≤ 0,1 / > 0,25 | obrazy bez `width`/`height`, banery i reklamy wstawiane nad treścią, czcionki zmieniające metrykę |
| TBT | ≤ 200 ms / > 600 ms | długie zadania JS (> 50 ms) **po** FCP: hydratacja, analityka, ciężkie biblioteki |

**Ważne rozróżnienie (sprawdzone, §5.1):** JavaScript blokujący **przed** pierwszym malowaniem
nie podnosi TBT — przesuwa FCP i LCP. Strona z 400 ms pętli w `<head>` miała TBT 0 ms
i FCP 696 ms; strona z tymi samymi pętlami po zdarzeniu `load` — FCP 36 ms i TBT 599 ms.
Diagnoza po metryce: wysokie FCP przy niskim TTFB → blokowanie renderu; wysokie TBT → długie
zadania po renderze; LCP ≫ FCP → problem z samym elementem LCP (obraz, czcionka).

**Zmienność**: `σ` i procent przy każdej metryce. Przy kilku-milisekundowych wartościach procent
bywa duży (TTFB 5 ms, σ 57,9%) i nic nie znaczy; przy LCP rzędu sekund zmienność > 10% oznacza
niestabilne środowisko lub stronę — zwiększ liczbę przebiegów.

## 4. Proces pracy

1. Ustal z klientem adresy (strona główna, kategoria, produkt, koszyk), profil (desktop/mobile)
   i progi akceptacji — domyślnie progi „dobry” z §3.
2. Pomiar bazowy: `-n 5` (przy porównaniach statystycznych ≥ 20), zapis JSON (`analysisstorer`)
   i pomiar bazowy dla `compare` (§5.6).
3. Diagnoza: metryki → porady Coach (§5.4) → zrzuty `layoutShift.png`/`largestContentfulPaint.png`
   → HAR (waga i kolejność zasobów).
4. Poprawki, ponowny pomiar tymi samymi ustawieniami, porównanie statystyczne.
5. Budżet (§5.3) w CI, żeby wynik się nie cofnął.

## 5. Przepisy (sprawdzone 01.10.2026)

Strony próbne na `http://127.0.0.1:17010/`: **zła** (pętla 400 ms w `<head>`, baner wstawiany
skryptem nad treść po 300 ms, PNG 1,6 MB bez wymiarów, pętla 250 ms na końcu `<body>`) i
**dobra** (rezerwowane miejsce na baner, PNG 8 KB z `width`/`height`, bez skryptów blokujących).

### 5.1 Pomiar podstawowy i porównanie wyników

```bash
env -u DISPLAY sitespeed.io http://127.0.0.1:17010/zla.html -n 3 \
  --video false --visualMetrics false --outputFolder r-zla
```

| Strona | FCP | LCP | CLS | TBT | Żądania | Czas pomiaru |
|---|---|---|---|---|---|---|
| zła | 696 ms (σ 1,9%) | 696 ms | **0,2221** (słaby) | 0 ms | 3 | 32 s |
| dobra | 36 ms (σ 14,1%) | 36 ms | 0 | 0 ms | 2 | 27 s |
| długie zadania po `load` | 36 ms | 36 ms | 0 | **599 ms** | 1 | — |

Podsumowanie jest w jednej linii `INFO: … (3 runs)` na końcu logu — wystarcza do szybkiej
oceny. Raport: `r-zla/index.html`, strona adresu `r-zla/pages/127_0_0_1/zla.html/index.html`,
zrzuty `…/data/screenshots/N/{largestContentfulPaint,layoutShift}.png`, HAR
`…/data/browsertime.har`. **Bez dodatkowej wtyczki nie powstaje żaden plik JSON z metrykami** —
patrz §5.2.

### 5.2 Dane JSON do skryptów i bramek

```bash
sitespeed.io URL -n 3 --video false --visualMetrics false --plugins.add analysisstorer --outputFolder r
jq '.timings.largestContentfulPaint.median, .googleWebVitals.cumulativeLayoutShift.median' \
   r/data/browsertime.summary-total.json
jq '.performance.score.median, .score.median' r/data/coach.summary-total.json     # 91 i 79 dla złej strony
```

Dostępne statystyki dla każdej metryki: `median`, `mean`, `min`, `max`, `p90`, `stddev`, `rsd`.
Dane per przebieg: `r/pages/<host>/<ścieżka>/data/browsertime.run-N.json`, `coach.run-N.json`.

### 5.3 Budżet wydajności jako bramka

```bash
cat > budzet.json <<'EOF'
{"budget": {
  "googleWebVitals": {"largestContentfulPaint": 2500, "cumulativeLayoutShift": 0.1, "totalBlockingTime": 200},
  "requests":     {"total": 60},
  "transferSize": {"total": 1500000, "image": 800000, "javascript": 350000},
  "score":        {"performance": 90}
}}
EOF
sitespeed.io URL -n 3 --video false --visualMetrics false --budget.configPath budzet.json \
  --budget.output json --outputFolder r ; echo $?
```

Sprawdzone na złej stronie: `Failing budget Cumulative Layout Shift … 0.222 max limit 0.1`,
`Failing budget Coach Performance Score … 91 min limit 95`, `Image Transfer Size … 1.5 MB max
limit 293.0 KB`; **kod wyjścia 1**. Bez przekroczeń — kod 0. `--budget.suppressExitCode true`
wyłącza bramkę. `--budget.output junit|tap|json` — format dla CI (`budgetResult.json`
w katalogu wyniku i `data/budget.result.json`).

Pułapki sprawdzone:
- **`--budget.config` przyjmuje treść JSON, nie ścieżkę** (`Unexpected token 'b', "budget.json"
  is not valid JSON`). Plik podaje się przez `--budget.configPath`.
- **Klucz, dla którego nie ma danych, jest pomijany bez ostrzeżenia**: `firstContentfulPaint`
  w `timings` i w `googleWebVitals` nie pojawił się ani w `working`, ani w `failing`, a log
  pokazał „2 working, 2 failing” zamiast 3/2. Po każdej zmianie budżetu sprawdź, że **każda**
  metryka jest w `budget.result.json`:
  `jq -r '(.working,.failing)[]?[]|"\(.status) \(.metric) \(.value) \(.limit)"' r/data/budget.result.json`.
- Nazwy kluczy: grupy `googleWebVitals`, `timings` (np. `largestContentfulPaint`, `fullyLoaded`),
  `cpu` (`totalBlockingTime`, `longTasks`), `requests`, `transferSize`, `contentSize`,
  `thirdParty`, `score` (`performance`, `bestpractice`, `privacy` — limit minimalny).
  Lista: `lib/support/friendlynames.js` w instalacji sitespeed.io.

### 5.4 Porady Coach — co konkretnie poprawić

```bash
jq -r '.advice.performance.adviceList | to_entries[] | select(.value.score<100)
       | "\(.value.score)\t\(.key)\t\(.value.title)"' r/pages/*/*/data/coach.run-1.json
```

Zła strona (sprawdzone): `0 modernImageFormats` (AVIF/WebP), `0 decodingAsync`,
`50 imageSize` (za duże obrazy), `60 longTasks`, `70 lcpImageHints` (priorytet obrazu LCP),
`80 cacheHeaders`, `90 compressAssets` (brak kompresji tekstu — `python -m http.server`
nie kompresuje), `90 responseOk` (404 na `favicon.ico`). Porady sortuj po wpływie na metrykę,
która nie spełnia progu, nie po kolejności w raporcie: CLS → wymiary obrazów i miejsce na
banery; LCP → waga i priorytet obrazu; TBT → dzielenie i odkładanie skryptów.

### 5.5 Dławienie CPU i profil mobilny

```bash
sitespeed.io URL -n 3 --chrome.CPUThrottlingRate 4 --cpu …     # CPUBenchmark 85 ms zamiast 23 ms
sitespeed.io URL -n 3 --mobile …                              # emulacja telefonu (UA, ekran)
```

Dławienie CPU działa (sprawdzone: wskaźnik `CPUBenchmark` wzrósł 4-krotnie); `--cpu` zbiera
długie zadania i oś czasu. Pętle oparte na `Date.now()` trwają tyle samo w czasie
rzeczywistym, więc ich wpływ nie rośnie — prawdziwy kod JS (parsowanie, renderowanie)
spowolni się proporcjonalnie. Mobile + CPU ×4 to rozsądne przybliżenie średniego telefonu.

**Profile łącza (`-c 3g`, `4g`, `cable`) nie dławią sieci na tym serwerze**: domyślny silnik
`external` zakłada, że łącze ogranicza ktoś inny. Sprawdzone: `-c 3g` wypisał
`Changing network interfaces needs sudo rights` i zła strona z obrazem 1,6 MB załadowała się
w 675 ms (na prawdziwym 3G ~1,6 Mbps trwałoby to kilka sekund). Silnik `throttle` wymaga
zmiany interfejsu sieciowego przez `tc` z uprawnieniami root — nie stosuj go na współdzielonym
serwerze. Wpływ wolnego łącza szacuj z wagi zasobów (`transferSize`) albo zleć pomiar CrUX/RUM.

### 5.6 Porównanie statystyczne z pomiarem bazowym

```bash
mkdir -p baza pybin
printf '#!/bin/sh\nexec /danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/python "$@"\n' > pybin/python
chmod +x pybin/python                              # dowiązanie symboliczne NIE wystarczy (traci środowisko)
# 1) pomiar bazowy
PATH=$PWD/pybin:$PATH sitespeed.io URL -n 21 --video false --visualMetrics false \
  --compare.id strona --compare.saveBaseline true --compare.baselinePath baza --outputFolder r-przed
# 2) po zmianie
PATH=$PWD/pybin:$PATH sitespeed.io URL -n 21 --video false --visualMetrics false \
  --compare.id strona --compare.baselinePath baza --compare.testType mannwhitneyu --outputFolder r-po
```

Sprawdzone (5 przebiegów, do dobrej strony dodano skrypt blokujący 150 ms): sekcja „Compare”
na stronie adresu pokazała `largestContentfulPaint p = 0.004 … 60 → 188 ms Δ +128 ms
shift +136 (+96 to +168 ms) slower large effect (1)`, a TTFB `p = 0.838 … no change`.
Czytanie: p < 0,05 → zmiana realna; przesunięcie Hodges-Lehmanna z 95% przedziałem → o ile;
delta Cliffa → jak wyraźnie rozdzielone są przebiegi (według raportu: < 0,147 pomijalny,
< 0,3 mały, < 0,5 średni, wyżej duży). Narzędzie ostrzega `You should use 20+ iterations` — do decyzji
o wdrożeniu używaj ≥ 21 przebiegów. **Porównanie nie zmienia kodu wyjścia** (było 0 mimo
regresji) — bramką jest budżet (§5.3).

### 5.7 Ciepła pamięć podręczna i konfiguracja w pliku

```bash
sitespeed.io URL --preURL URL -n 3 …      # druga wizyta: zasoby z cache, mniej żądań
cat > sitespeed.json <<'EOF'
{"browsertime": {"iterations": 5, "video": false, "visualMetrics": false},
 "budget": {"configPath": "budzet.json"}, "plugins": {"add": ["analysisstorer"]}}
EOF
sitespeed.io URL --config sitespeed.json --outputFolder r
```

Mierz osobno pierwszą wizytę (domyślnie) i powracającego użytkownika (`--preURL`) — klient
reklamowy trafia głównie w pierwszy scenariusz.

## 6. Raport dla klienta

- Każda liczba z progiem i oceną: „LCP 0,70 s (dobry ≤ 2,5 s), CLS 0,22 (słaby, próg 0,1)”.
- Mediana z n przebiegów i zmienność; nigdy pojedynczy pomiar.
- Przyczyna i konkretna poprawka z porad Coach i zrzutu `layoutShift.png`.
- Przed/po: przesunięcie z przedziałem i p z §5.6, nie dwie gołe liczby.
- Zastrzeżenia: pomiar laboratoryjny, łącze bez dławienia (§5.5), lokalizacja serwera.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `"budget.json" is not valid JSON` | `--budget.config` zamiast `--budget.configPath` | §5.3 |
| metryka z budżetu nie sprawdzana | klucz bez danych pomijany po cichu | lista z `budget.result.json` (§5.3) |
| brak plików JSON w wyniku | domyślnie tylko HTML i HAR | `--plugins.add analysisstorer` |
| TBT 0 ms mimo ciężkiego JS | JS wykonuje się przed FCP | patrz FCP/LCP; przenieś skrypt na koniec / `defer` |
| `-c 3g` bez efektu | silnik `external`, brak dławienia | §5.5 |
| `No module named 'scipy'` | `compare` woła systemowy `python` | nakładka `pybin/python` (§5.6) |
| dowiązanie do pythona środowiska nie działa | symlink nie przenosi środowiska wirtualnego | skrypt `exec …/bin/python "$@"` |
| duża σ na LCP | inne procesy na serwerze, za mało przebiegów | `-n` ≥ 5, pomiar w spokojniejszym czasie, `nice` dla innych zadań |
| `errors-in-console` / `responseOk` < 100 | 404 na favicon lub zasób | dodaj zasób lub `<link rel="icon" href="data:,">` |
| bardzo długi pomiar | `--video`/`--visualMetrics` włączone | wyłącz, chyba że potrzebny SpeedIndex |

## 8. Weryfikacja i sprzątanie

- [ ] Linia `INFO: … (N runs)` obecna, `N` zgodne z `-n`; brak `ERROR` w logu.
- [ ] Budżet: każda zadeklarowana metryka w `budget.result.json`; kod wyjścia sprawdzony bez potoku.
- [ ] Porównanie przed/po na tych samych ustawieniach (profil, CPU, `-n`).
- [ ] Serwer testowy zatrzymany (PID z `ss -ltnp | /usr/bin/grep :PORT`), katalogi `r-*` usunięte
      po przekazaniu wyniku.

## 9. Łączenie z innymi programami

- `lighthouse` — drugi głos dla pojedynczej strony (dostępność, SEO); `unlighthouse-ci` — cały serwis.
- `jq` — bramki na `browsertime.summary-total.json` i `budget.result.json`.
- `oxipng`, `mozjpeg-cjpeg`, `magick` — poprawki wagi obrazów wskazanych przez `imageSize`,
  `modernImageFormats`.
- `locust`/`k6` — gdy TTFB rośnie pod obciążeniem, a nie w pojedynczym pomiarze.
- `rscript`/`python-dane` — własna analiza danych z `browsertime.run-N.json` (np. trend z wielu dni).

Progi metryk i profile łącza (z dokumentacji): `references/metryki-i-progi.md`.

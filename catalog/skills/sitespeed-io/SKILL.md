---
name: sitespeed-io
description: "Mierzy wydajność strony w prawdziwym Chrome bez okna (sitespeed.io 42.7, Browsertime, Coach): kilka przebiegów z medianą i zmiennością, Core Web Vitals (TTFB, FCP, LCP, CLS, TBT), porady Coach, waga zasobów, HAR i zrzuty chwili LCP i przesunięć układu, budżet wydajności jako kontrola w CI (kod 1), dane JSON do skryptów, statystyczne porównanie z pomiarem bazowym (Mann-Whitney, delta Cliffa), dławienie CPU i profil telefonu. Używaj zawsze, gdy pada „zmierz szybkość strony”, „Core Web Vitals”, „porównaj przed i po optymalizacji”, „budżet wydajności”, „regresja wydajności”, „LCP”, „CLS”, „TBT”, także gdy użytkownik nie wymienia sitespeed.io. Jeden audyt z oceną SEO i dostępności to lighthouse, cały serwis unlighthouse-ci, obciążenie serwera k6 albo locust."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1054
  program: sitespeed.io
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "42.7.0"
---

# sitespeed.io

sitespeed.io otwiera stronę w Chrome for Testing kilka razy, zbiera metryki z każdego przebiegu
i podaje medianę ze zmiennością. Dokłada porady Coach (co poprawić), wagę i liczbę zasobów, HAR
oraz zrzuty chwili LCP i przesunięcia układu. Wynik to powtarzalne porównanie wersji strony
w laboratorium, nie dane prawdziwych użytkowników.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sitespeed.io` → `/danaco-nexus/danaco-programs/bin/sitespeed.io` → Node, `web/sitespeed/program` |
| wersja | sitespeed.io 42.7.0, Browsertime 28.3.0, Coach 9.2.1 |
| nakładka | dopisuje Chrome for Testing, zgodny chromedriver i `--browsertime.headless true` (własny Chrome: `--browsertime.chrome.binaryPath`) |
| czas | jeden przebieg prostej strony ok. 10–15 s (nowy start Chrome); 3 przebiegi ok. 30–40 s |
| wynik | katalog `--outputFolder` (bez niego `<domena>/<znacznik czasu>`), ok. 6 MB na adres |

Uruchamiaj z `env -u DISPLAY` i `--video false --visualMetrics false` — film i SpeedIndex
wymagają FFmpeg i wydłużają pomiar. Strony próbne serwuj tylko na 127.0.0.1:
`read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh KATALOG)`, potem `kill $PID`. Serwer jest
współdzielony, więc wartości rzędu milisekund (TTFB) skaczą; decyzje opieraj na kilku przebiegach.

Kiedy co innego: jeden audyt strony z oceną wydajności, dostępności i SEO — `lighthouse`; wszystkie
podstrony serwisu naraz — `unlighthouse-ci`; progi Lighthouse w CI — `lhci`; obciążenie serwera
wieloma użytkownikami — `k6`, `locust`; dostępność WCAG — `pa11y`, `axe`.

## Przepisy

Strony wzorcowe w `assets/`: `zla.html` (pętla 400 ms w `<head>`, baner 400 px wstawiany nad
treść po 300 ms) i `dobra.html` (miejsce na baner zarezerwowane, bez skryptu blokującego).

### Pomiar i jak czytać jedną linię podsumowania

```bash przepis
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh $SKILL_DIR/assets); trap "kill $PID" EXIT
env -u DISPLAY sitespeed.io http://127.0.0.1:$PORT/zla.html -n 1 --video false --visualMetrics false --outputFolder r 2>&1 | grep 'requests, TTFB'
ls r/index.html r/pages/127_0_0_1/zla.html/data/browsertime.har
# oczekiwane: CLS: 0.2602
# oczekiwane: TBT: 0ms
# oczekiwane: browsertime.har
```

Podsumowanie to jedna linia `INFO: <adres> … (N runs)` na końcu logu. Zła strona ma FCP ok.
500–700 ms i CLS 0,26 (słaby), a TBT 0 ms: JavaScript blokujący **przed** pierwszym malowaniem
przesuwa FCP i LCP, nie TBT. Diagnoza po metryce: wysokie FCP przy niskim TTFB — blokowanie
renderu; wysokie TBT — długie zadania po renderze; LCP dużo wyższe od FCP — sam element LCP
(obraz, czcionka). Zrzuty: `r/pages/<host>/<ścieżka>/data/screenshots/1/{largestContentfulPaint,layoutShift}.png`.

### Budżet wydajności jako kontrola w CI

```bash przepis
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh $SKILL_DIR/assets); trap "kill $PID" EXIT
O="-n 1 --video false --visualMetrics false --plugins.add analysisstorer --budget.configPath $SKILL_DIR/assets/budzet.json"
env -u DISPLAY sitespeed.io http://127.0.0.1:$PORT/zla.html $O --outputFolder z > z.log 2>&1 || echo "zła: kod=$?"
grep -o 'Failing budget Cumulative Layout Shift' z.log
jq -r '(.working,.failing)[]?[]|"\(.status) \(.metric)"' z/data/budget.result.json | grep -c .
env -u DISPLAY sitespeed.io http://127.0.0.1:$PORT/dobra.html $O --outputFolder d > d.log 2>&1 && echo "dobra: kod=0"
# oczekiwane: zła: kod=1
# oczekiwane: Failing budget Cumulative Layout Shift
# oczekiwane: 7
# oczekiwane: dobra: kod=0
```

Plik `data/budget.result.json` powstaje tylko z `analysisstorer`. Plik budżetu podaje się `--budget.configPath`; `--budget.config` przyjmuje treść JSON, nie ścieżkę.
`assets/budzet.json` deklaruje 8 limitów, a w wyniku jest 7: `firstContentfulPaint` jest
pomijany bez ostrzeżenia. Po każdej zmianie budżetu policz metryki w `data/budget.result.json`.
Klucz spoza listy (np. `ttfb` zamiast `timeToFirstByte`) wywraca wtyczkę wyjątkiem i daje kod 1
bez pliku wyniku — rozpoznasz to po `TypeError` w logu. Lista kluczy:
`references/metrics-and-budget.md`. `--budget.output junit|tap|json` — format dla CI,
`--budget.suppressExitCode true` wyłącza kontrolę.

### Dane JSON i porady Coach

```bash przepis
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh $SKILL_DIR/assets); trap "kill $PID" EXIT
env -u DISPLAY sitespeed.io http://127.0.0.1:$PORT/zla.html -n 1 --video false --visualMetrics false --plugins.add analysisstorer --outputFolder r >/dev/null 2>&1
jq '.googleWebVitals.cumulativeLayoutShift.median' r/data/browsertime.summary-total.json
jq -r '.advice.performance.adviceList | keys[]' r/pages/*/*/data/coach.run-1.json | grep -x -e longTasks -e cacheHeaders
# oczekiwane: 0.2602
# oczekiwane: longTasks
# oczekiwane: cacheHeaders
```

Bez `--plugins.add analysisstorer` nie powstaje żaden plik JSON z podsumowaniem. Statystyki
każdej metryki: `median`, `mean`, `min`, `max`, `p90`, `stddev`, `rsd`; dane przebiegów
w `pages/<host>/<ścieżka>/data/browsertime.run-N.json`. Porady do poprawy wybierasz filtrem
`to_entries[] | select(.value.score < 100) | "\(.value.score) \(.key) \(.value.title)"`. Porady Coach porządkuj według metryki,
która nie spełnia progu: CLS — wymiary obrazów i miejsce na banery; LCP — waga i priorytet obrazu
(`lcpImageHints`, `modernImageFormats`); TBT — dzielenie i odkładanie skryptów (`longTasks`).

### Porównanie statystyczne z pomiarem bazowym

```bash przepis
# limit: 400
read PORT PID < <($SKILL_DIR/scripts/serwuj-katalog.sh .); trap "kill $PID" EXIT
cp $SKILL_DIR/assets/dobra.html strona.html
O="-n 3 --video false --visualMetrics false --compare.id strona --compare.baselinePath baza"
mkdir baza; export PATH=$SKILL_DIR/scripts:$PATH
env -u DISPLAY sitespeed.io http://127.0.0.1:$PORT/strona.html $O --compare.saveBaseline true --outputFolder przed >/dev/null 2>&1
cp $SKILL_DIR/assets/zla.html strona.html
env -u DISPLAY sitespeed.io http://127.0.0.1:$PORT/strona.html $O --compare.testType mannwhitneyu --outputFolder po >/dev/null 2>&1 && echo "kod po regresji: 0"
sed 's/<[^>]*>/ /g' po/pages/127_0_0_1/strona.html/index.html | tr -s ' \n\t' ' ' | grep -o -m1 'Test Mann-Whitney U'
# oczekiwane: kod po regresji: 0
# oczekiwane: Test Mann-Whitney U
```

Sekcja porównania w raporcie strony podsumowuje wynik zdaniem „N of M metrics are significantly
slower compared to the baseline (p < 0.05)” (sprawdzone: 13 z 16 przy regresji z `assets/zla.html`).
Moduł `compare` woła polecenie `python` z SciPy; systemowy go nie ma, dlatego przepis dokłada na
początek `PATH` katalog `scripts/` z nakładką `python`. Raport strony ma sekcję porównania:
p-wartość Manna-Whitneya (< 0,05 — zmiana realna), przesunięcie Hodgesa-Lehmanna z 95%
przedziałem (o ile) i deltę Cliffa (< 0,147 pomijalna, < 0,3 mała, < 0,5 średnia, wyżej
duża). Do decyzji o wdrożeniu używaj co najmniej 21 przebiegów (narzędzie ostrzega przy mniejszej
liczbie). Porównanie nie zmienia kodu wyjścia — kontrolą jest budżet.

## Inne ustawienia pomiaru

- Telefon: `--mobile` (Moto G4: UA i ekran); procesor średniego telefonu: `--chrome.CPUThrottlingRate 4`
  z `--cpu` (długie zadania, oś czasu). Dławienie CPU działa (CPUBenchmark rośnie ok. 4 razy).
- Profile łącza `-c 3g|4g|cable` **nie dławią sieci** na tym serwerze (silnik `external`, a
  `throttle` wymaga roota) — wpływ łącza szacuj z `transferSize`.
- Powracający użytkownik: `--preURL <adres>` (zasoby z cache). Konfiguracja w pliku: `--config sitespeed.json`.
- Tryb headless nakładki nie pozwala w Chrome dodać ciasteczek, nagłówków ani basic auth —
  stronę za logowaniem mierz skryptem Browsertime albo zdejmij nakładkową opcję headless tylko
  na maszynie z ekranem.

## Raport dla klienta

Każda liczba z progiem i oceną („LCP 0,70 s — dobry, próg 2,5 s; CLS 0,26 — słaby, próg 0,1”),
mediana z n przebiegów i zmienność, przyczyna z porad Coach i zrzutu `layoutShift.png`,
przed i po jako przesunięcie z przedziałem i p, zastrzeżenia: pomiar laboratoryjny, łącze bez
dławienia, lokalizacja serwera. Progi: `references/metrics-and-budget.md`.

## Pliki paczki

- `references/metrics-and-budget.md` — czytaj przy pisaniu budżetu (wszystkie dozwolone klucze),
  raporcie względem progów, profilach łącza i trybie crawlera.
- `scripts/serwuj-katalog.sh` — serwer statyczny na 127.0.0.1 i losowym porcie do prób; zwraca port i PID.
- `scripts/python` — nakładka `python` z SciPy dla `--compare`; dołóż katalog `scripts/` na początek `PATH`.
- `assets/zla.html`, `assets/dobra.html` — strony wzorcowe do prób i kalibracji (blokowanie renderu, CLS).
- `assets/budzet.json` — wzorzec budżetu z limitami Core Web Vitals, liczby żądań i wagi.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `"budget.json" is not valid JSON` | `--budget.config` zamiast `--budget.configPath` | `--budget.configPath` |
| kod 1, `TypeError … reading 'path'`, brak `budget.result.json` | nieznany klucz budżetu | klucze z `references/metrics-and-budget.md` |
| metryka z budżetu nie sprawdzana | `firstContentfulPaint` pomijany po cichu | limit LCP albo `jq` na podsumowaniu |
| brak plików JSON | domyślnie tylko HTML i HAR | `--plugins.add analysisstorer` |
| TBT 0 ms mimo ciężkiego JS | JS wykonuje się przed FCP | patrz FCP i LCP; `defer`, skrypt na koniec |
| `-c 3g` bez efektu | silnik `external` | szacuj z `transferSize` |
| `No module named 'scipy'` | `compare` woła systemowy `python` | `PATH=$SKILL_DIR/scripts:$PATH` |
| duża σ na LCP | obciążony serwer, za mało przebiegów | `-n` ≥ 5, pomiar w spokojniejszym czasie |
| `responseOk` < 100 | 404 na `favicon.ico` | `<link rel="icon" href="data:,">` albo plik ikony |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sitespeed-io` · danaco-id-1054 · plik `SKILL.md`

---
skill: shot-scraper
danaco-id: danaco-id-1103
program: shot-scraper
plik: references/pdf-regression-data.md
temat: "Regresja wizualna z progami odiff, PDF ze stron, dane i drzewo dostępności, strony za logowaniem, pełny format pliku multi"
---

# Regresja wizualna, PDF, dane i logowanie

Kiedy czytać ten plik: gdy porównujesz wygląd strony przed i po zmianie, tworzysz PDF ze strony,
wyciągasz wartości albo HTML po renderze, potrzebujesz drzewa dostępności albo zrzutów stron za
logowaniem, a także gdy plik `multi` wymaga opcji spoza przepisów.

## Regresja wizualna

1. Oba zrzuty z tym samym `--width`, `--js-file assets/stabilizuj.js` i `--wait-for`.
2. Porównanie: `odiff przed.png po.png roznica.png` (kod 0 — identyczne, 22 — różne piksele,
  21 — inne wymiary z `--fail-on-layout`).
3. Dobór progu (sprawdzone 02.10.2026 na stronie z subtelną zmianą gradientu i nowym napisem):
   domyślny `--threshold 0.1` zobaczył tylko napis; `0.02` wykrył zmianę gradientu. Do błędów
   układu i treści — `0.1` z `--antialiasing`; do kontroli kolorów marki — `0.01` do `0.02`.
4. Obszary celowo zmienne wyłącz `--ignore x1:y1-x2:y2`; plik `roznica.png` (z `--diff-mask`
   tylko zmienione piksele) dołącz do raportu dla człowieka.

Ukrywaj dane zmienne `visibility:hidden` (zachowuje układ), nie `display:none` (przesuwa resztę).
Banery cookie chowaj tylko na zrzutach do porównań — na zrzutach „jak widzi klient” zostaw je.

## PDF

```bash
shot-scraper pdf URL -o strona.pdf --format a4
shot-scraper pdf URL -o strona.pdf --format a4 --print-background --landscape
```

PDF używa stylów druku (`@media print`); `--media-screen` przełącza na style ekranowe. Bez
`--print-background` tła i kolorowe sekcje znikają. `--scale`, `--width`, `--height` (np. `10cm`)
dla nietypowych formatów. Dokument do druku lepiej złożyć z HTML i CSS przeznaczonego do druku
(`weasyprint`, `vivliostyle`) niż drukować stronę WWW.

## Dane z wyrenderowanej strony

```bash
shot-scraper javascript URL "document.querySelectorAll('h1').length"
shot-scraper javascript URL "new Promise(r => setTimeout(() => r(document.querySelector('#pozno')?.textContent), 2000))"
shot-scraper html URL --wait 2000 > po-renderze.html
shot-scraper accessibility URL > drzewo.json
shot-scraper har URL -o ruch.har
```

`javascript` czeka na Promise; `html` nie ma `--wait-for`, więc użyj `--wait` albo `-j`.
`accessibility` zwraca drzewo ról i nazw dostępnych — szybka kontrola, czy przyciski i pola mają
nazwy; pełny audyt dostępności robią `pa11y` i `achecker`.

## Strony za logowaniem

`shot-scraper auth URL stan.json` otwiera okno przeglądarki do ręcznego logowania — na serwerze bez
ekranu nie zadziała; sesję zapisaną na innym komputerze przenieś jako plik i podawaj `-a stan.json`.
Basic Auth: `--auth-username` i `--auth-password`. Plik sesji ma prawa 600 i jest usuwany po pracy.

## Format pliku multi

Każda pozycja to słownik: `url`, `output`, `width`, `height`, `selector`,
`selector_all`, `padding`, `javascript`, `wait`, `wait_for`, `quality`; osobna pozycja `server:`
uruchamia polecenie przed serią (zawsze z `exec`). Opcje wiersza poleceń `multi`: `--retina`,
`-n/--no-clobber` (pomija istniejące pliki), `-o PLIK` (tylko wskazane pozycje), `--fail`, `--skip`,
`--silent`, `--har` (cały ruch do `trace.har`), `--leave-server` (serwer zostaje po serii).
`selector_all` składa jeden obraz obejmujący wszystkie pasujące elementy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shot-scraper` · danaco-id-1103 · plik `references/pdf-regression-data.md`

---
skill: lighthouse
danaco-id: danaco-id-1034
program: lighthouse
plik: references/integracje.md
temat: "lhci w CI, zazębienie z playwright, backstop, tailwindcss, danaco-quality-check, python-ocena, unlighthouse, sitespeed.io"
---

# Integracje

Kiedy czytać ten plik: gdy audyt ma być częścią potoku (CI, przed oddaniem), albo gdy zadanie wykracza poza
jedną stronę lub wydajność. Ten plik odsyła, nie powtarza: szczegóły w skillach wskazanych programów.

## Podział ról

| Potrzeba | Program | Dlaczego nie lighthouse |
|---|---|---|
| jedna strona, raport dla klienta, diagnoza | `lighthouse` | tu jest najnowsza wersja (13.4.1) |
| kontrola w CI: mediana przebiegów, progi, budżety zasobów, kod 1 | `lhci` | lighthouse zwraca 0 zawsze; lhci ma `assert` |
| cały serwis (sitemap, setki podstron) | `unlighthouse`, `unlighthouse-ci` | lighthouse bada jedną stronę |
| wyniki wodospadu, wideo ładowania, wiele przeglądarek, historia | `sitespeed.io` | inna metodyka, pełniejsza analiza ładowania |
| pełny audyt WCAG | `pa11y`, `axe` | Lighthouse sprawdza podzbiór reguł axe |
| obciążenie serwera | `k6`, `locust` | Lighthouse mierzy jednego użytkownika |

## lhci: progi z tego skilla w CI

Progi z `assets/budzet.json` w `lighthouserc.json` (zbieranie 5 przebiegów, mediana):

```json
{"ci": {"collect": {"numberOfRuns": 5, "staticDistDir": "./dist",
        "settings": {"chromeFlags": "--headless=new --no-sandbox --disable-dev-shm-usage"}},
  "assert": {"assertions": {
    "categories:performance": ["error", {"minScore": 0.9, "aggregationMethod": "median-run"}],
    "largest-contentful-paint": ["error", {"maxNumericValue": 2500, "aggregationMethod": "median-run"}],
    "cumulative-layout-shift": ["error", {"maxNumericValue": 0.1, "aggregationMethod": "median-run"}],
    "total-blocking-time": ["error", {"maxNumericValue": 200, "aggregationMethod": "median-run"}]}},
  "upload": {"target": "filesystem", "outputDir": "raporty"}}}
```

Uruchomienie: `env -u DISPLAY lhci autorun` w czystym katalogu. Szczegóły, budżet zasobów i pułapki:
skill `lhci` (`references/konfiguracja-i-asercje.md`, `scripts/kontrola-lhci.sh`). Zawsze
`--upload.target=filesystem`: `temporary-public-storage` wysyła raport na publiczny serwer.

## playwright

Audyt Lighthouse widzi stronę po załadowaniu, nie po interakcji. Do tego, czego on nie obejmie:
INP (czas reakcji na klik), strony za logowaniem, stany po akcji — skrypt Playwright
(`scripts/petla-wzroku.sh`, `scripts/ocena-wizualna.mjs` w skillu `playwright`). Zrzut po poprawce
wydajności obowiązkowo (krok 8 przepływu). Lighthouse można podłączyć do Chrome sterowanego przez
Playwright przez `--port` (`pomiar-i-zaawansowane.md`, rozdz. 5), np. po zalogowaniu w skrypcie.

## backstop

Poprawka wydajności (inne obrazy, inne ładowanie czcionek, pasek zamiast skryptu) potrafi zmienić
wygląd. `backstop` porównuje zrzuty przed i po z progiem różnicy: uruchom po każdej serii poprawek
z `przeplyw-pracy.md`, zanim oddasz wynik.

## tailwindcss

Poprawki wizualne wynikające z audytu (kontrast, rozmiary celów dotyku, odstępy) wykonuje się w
klasach narzędziowych z tokenami projektu. Skill `tailwindcss` ma wzorce i pomiar kontrastu; budowa
produkcyjna (`tailwindcss --minify`) zmniejsza CSS bez zmiany wyglądu.

## kontrola

Ocena gotowości kodu przed oddaniem (testy, typy, mutanty) to `danaco-quality-check`. Audyt Lighthouse jest
dodatkowym krokiem tej kontroli dla projektów stron: `danaco-quality-check` odpowiada na „czy kod działa”, `lighthouse`
na „czy strona jest szybka, dostępna i widoczna”. Wynik audytu (`roznica.py`, kod 0) wpisz do
listy przed oddaniem obok wyniku kontroli.

## python-ocena

Jakość tekstów i danych na stronie (`python-ocena`) to ocena treści, nie wydajności. Lighthouse
sprawdza SEO strukturalne (tytuł, opis, kanoniczny); treść ocenia się osobno.

## unlighthouse i sitespeed.io

Gdy zlecenie dotyczy całego serwisu, zaczyna się od `unlighthouse` (ranking najgorszych stron),
potem pojedyncze strony tu, z pętlą z `przeplyw-pracy.md`. `sitespeed.io` sięgaj po wideo i wodospad
ładowania oraz porównania wersji w czasie; jego liczby nie zgadzają się z Lighthouse i nie wolno ich
mieszać w jednej tabeli przed i po.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `references/integracje.md`

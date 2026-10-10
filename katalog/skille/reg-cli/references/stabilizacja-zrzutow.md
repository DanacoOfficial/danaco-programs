---
skill: reg-cli
danaco-id: danaco-id-1052
program: reg-cli
plik: references/stabilizacja-zrzutow.md
temat: "Stabilne zrzuty do porównania: czas, animacje, fonty, treści losowe, silnik i rozdzielczość"
---

# Stabilizacja zrzutów

## Kiedy czytać ten plik

Gdy reg-cli zgłasza różnice, a kod się nie zmienił, albo zanim ustawisz pierwszy wzorzec.

## Zasada

Test bez zmian w kodzie ma być zielony trzy razy pod rząd. Niestabilny test uczy zatwierdzać raport bez patrzenia i przestaje łapać regresje. Próg tolerancji nie leczy niestabilności, tylko ją ukrywa.

## Źródła szumu i środki zaradcze

| Źródło | Środek |
|---|---|
| animacje i przejścia CSS | wyłącz: w Playwright `animations: 'disabled'`; w skrypcie wstrzyknij `*{animation:none!important;transition:none!important}` |
| kursor tekstowy | Playwright `caret: 'hide'` |
| czas i daty na stronie | stały czas (`page.clock.setFixedTime`) albo ukrycie elementu |
| treści losowe, reklamy, liczniki | ukryj lub zamaskuj element przed zrzutem |
| fonty doładowywane | poczekaj na `document.fonts.ready`; ten sam serwer i zestaw fontów co przy wzorcu |
| obrazy ładowane leniwie | przewiń stronę albo wymuś `loading=eager`; poczekaj na zdarzenie `load` |
| inny silnik, system albo DPR | wzorce i zrzuty z tego samego silnika, systemu i `deviceScaleFactor` |
| zmienna wysokość strony | zrzut stałej wysokości okna albo elementu zamiast całej strony |

## Granulacja

Zrzut elementu (przycisk, karta, nagłówek) wykrywa zmianę kształtu, której zrzut całej strony nie pokaże, bo różnica jest ułamkiem procenta pikseli. Dla komponentów marki rób zrzuty elementów i nie dawaj tolerancji; dla stron z treścią zrzut całej strony i mała tolerancja.

## Zrzuty na serwerze

Do zrzutów używaj `playwright` albo `shot-scraper`, a nie `chrome --screenshot` bez kontroli czasu. Chrome uruchamiaj z `--headless=new --no-sandbox`. Wzorce tworzone na innym komputerze niż test dają różnice w całym tekście, bo różnią się fonty systemowe i wygładzanie.

## Weryfikacja stabilności

Uruchom proces zrzutów dwa razy do dwóch katalogów i porównaj je ze sobą:

```bash
scripts/porownaj-zrzuty.sh przebieg2 przebieg1 wyniki-stabilnosc
```

Kod 0 oznacza, że zrzuty są powtarzalne. Dopiero wtedy ustaw wzorzec.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reg-cli` · danaco-id-1052 · plik `references/stabilizacja-zrzutow.md`

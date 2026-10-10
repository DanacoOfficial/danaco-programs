---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/konfiguracja-scenariuszy.md
temat: "Pola backstop.json: scenariusze, selektory, stany, referenceUrl, expect, haki"
---

# Konfiguracja scenariuszy

## Kiedy czytać ten plik

Gdy generator nie wystarcza i edytujesz `backstop.json` ręcznie: dodajesz stan, porównanie dwóch adresów, kontrolę liczby elementów albo własny hak.

## Generator

```bash
python3 "$SKILL_DIR/scripts/generuj-konfiguracje.py" --katalog . --id oferta --szerokosci 375,1280 \
  --adres "oferta|file://$PWD/strona/index.html|.karty" \
  --adres "przycisk|file://$PWD/strona/index.html|.karta:first-child||hover:.karta:first-child .przycisk"
```

Format adresu: `etykieta|url|selektory|url_referencyjny|akcja`. Puste pola są dozwolone. Akcja to `hover:SELEKTOR` albo `click:SELEKTOR` i dotyczy sekcji z pola trzeciego. Generator zapisuje `backstop.json` oraz `engine_scripts/onBefore.js` i `onReady.js`.

## Pola scenariusza

| Pole | Działanie | Uwaga |
|---|---|---|
| `url` | adres testowanego widoku | bezwzględny |
| `referenceUrl` | adres, z którego powstaje wzorzec | porównanie staging z produkcją lub gałęzi z gałęzią bez zapisanych wzorców; `reference` i `test` używają innych adresów |
| `selectors` | lista selektorów zrzutu; domyślnie `document` | selektor trafiający w kilka elementów daje kilka zrzutów (`selectorExpansion`) |
| `expect` | oczekiwana liczba zrzutów scenariusza | znika element listy, test jest czerwony; ustaw przy listach i kartach |
| `hideSelectors` | element zostaje w układzie, ale niewidoczny | dla treści zmiennej, która nie wpływa na wymiary |
| `removeSelectors` | element znika z układu | dla bannerów i reklam; zmienia wymiary strony |
| `delay`, `readySelector`, `readyEvent`, `readyTimeout` | oczekiwanie przed zrzutem | `readySelector` pewniejszy niż `delay` |
| `hoverSelector`, `clickSelector`, `keyPressSelectors`, `scrollToSelector`, `postInteractionWait` | stany | obsługuje domyślny hak; własny `onReadyScript` musi to powtórzyć (hak z paczki to robi) |
| `misMatchThreshold`, `requireSameDimensions` | próg i kontrola wymiarów | `references/kryteria-jakosci.md` |
| `viewports` w scenariuszu | szerokości tylko dla tego scenariusza | komponent bez znaczenia na telefonie nie potrzebuje 375 |
| `onBeforeScript`, `onReadyScript` | haki scenariusza | ścieżka względna wobec `paths.engine_scripts` |

## Pułapka haka onReady

Domyślny `onReady.js` BackstopJS wywołuje `clickAndHoverHelper`. Własny `onReadyScript` zastępuje go w całości, więc `hoverSelector` i `clickSelector` przestają działać bez błędu: zrzut jest zrobiony bez najechania i zielony. Hak z `assets/onReady-stabilizacja.js` obsługuje hover i klik sam. Sprawdzenie: obejrzyj wzorzec scenariusza ze stanem (Read) i potwierdź, że stan widać.

## Zamrożenie zegara i losowości

`assets/onBefore-stabilizacja.js` nadpisuje `Date` i `Math.random` przed skryptami strony oraz odrzuca żądania poza `file:`, `data:`, `localhost` i `127.0.0.1`. Skutek: data, licznik losowy i widżety zewnętrzne nie zmieniają zrzutu bez ukrywania elementów (zmierzone: 3 przebiegi zielone dla strony z datą i losowym licznikiem, `--ukryj ''`). Ukrywanie nadal ma sens dla treści z serwera (losowe zdjęcie, godzina z API).

## Treść z serwera

Mock API przed zrzutem: w `onBeforeScript` przechwyć żądania (`page.on('request')`) i odpowiedz stałą treścią (`zadanie.respond({ status: 200, contentType: 'application/json', body: '…' })`). Stała treść zamiast ukrywania daje zrzut, który zawiera układ z realnymi danymi.

## Tryb ciemny i ustawienia

Osobny scenariusz z `onBeforeScript`, który ustawia `page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: 'dark' }])` albo zapisuje wartość w `localStorage` przed nawigacją (`evaluateOnNewDocument`). Etykieta zawiera `ciemny`, wzorce nie mieszają się z jasnymi.

## Wydajność

`asyncCaptureLimit: 2` na wspólnym serwerze, `asyncCompareLimit: 4`. 60 zrzutów to kilka minut; dziel zestaw `--filter` na grupy, gdy iterujesz nad jedną sekcją.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/konfiguracja-scenariuszy.md`

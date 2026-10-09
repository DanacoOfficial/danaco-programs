# Przykład 03: przegląd responsywności w 3 silnikach × 3 szerokościach

**Zadanie.** Przed oddaniem strony oferty klienta sprawdzić, czy na telefonie, tablecie i desktopie
w Chromium, Firefoksie i WebKicie nie ma poziomego przewijania, błędów konsoli, brakujących zasobów,
obrazów bez wymiarów i zbyt małych celów dotyku. Naprawić i potwierdzić.

**Polecenia (sprawdzone 01.10.2026).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/playwright
cd $TMPDIR && mkdir -p pw03 && cp $S/examples/03-zrzuty-responsywne/*.html pw03/ && cd pw03
python3 -m http.server 19002 --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
node $S/scripts/przeglad-responsywny.mjs http://127.0.0.1:19002/strona.html \
     --katalog przed --przegladarki chromium,firefox,webkit
node $S/scripts/przeglad-responsywny.mjs http://127.0.0.1:19002/strona-poprawiona.html \
     --katalog po --przegladarki chromium,firefox,webkit
kill $SRV
```

**Wynik przed (kod wyjścia 1, 36 usterek w 9 przebiegach, 8,3 s łącznie):**
```
chromium   360 px    571 ms  usterki: 5
    - HTTP 404: http://127.0.0.1:19002/logo.svg
    - konsola: Failed to load resource: the server responded with a status of 404 (File not found)
    - poziomy overflow: 917px > 360px (table.tabela-cen, tbody, tr)
    - obrazy bez width/height: 1 (ryzyko CLS)
    - cele dotyku < 24 px: 3 (WCAG 2.5.8)
...
firefox    360 px    810 ms  usterki: 4      # Firefox nie loguje 404 obrazka w konsoli – stąd 4, nie 5
```
**Naprawy** (`strona-poprawiona.html`): tabela w kontenerze `overflow-x:auto` i `width:100%`,
linki nawigacji `min-height/min-width: 44px`, logo jako inline SVG z `width`/`height`.

**Wynik po:** 9 × `usterki: 0`, kod wyjścia 0, 525–621 ms na przebieg.

Miniatury: `miniatura-przed-chromium-360.png` (tabela ucięta, strona przewija się w bok),
`miniatura-po-chromium-360.png`.

**Ocena.** Wszystkie 5 klas usterek wykryte automatycznie; różnica Firefox/Chromium w logowaniu
404 pokazuje, że kontrola musi patrzeć na odpowiedzi HTTP (`response.status()`), nie tylko na konsolę.

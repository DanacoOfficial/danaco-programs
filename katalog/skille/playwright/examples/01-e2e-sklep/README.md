# Przykład 01: E2E sklepu – trzy profile, mock sieci, bramka CI

**Zadanie.** Mini sklep (`app/`: statyczny `index.html` + API `/api/produkty` z opóźnieniem 300 ms
i `/api/zamowienie` z walidacją e-maila). Napisać testy E2E, które sprawdzają ścieżkę szczęśliwą,
walidację, awarię API i czystość konsoli w Chromium, WebKit i na telefonie (Pixel 7), i wpiąć je
jako bramkę.

**Pliki.** `playwright.config.mjs` (webServer, 3 projekty, trace `retain-on-failure`, locale pl-PL),
`tests/sklep.spec.mjs` (5 testów, wyłącznie lokatory po roli/etykiecie i asercje web-first).

**Polecenia (sprawdzone 01.10.2026 na danaco-nexus).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/playwright
W=$TMPDIR/pw01 && mkdir -p $W && cp -a $S/examples/01-e2e-sklep/. $W/
$S/scripts/przygotuj-projekt.sh $W --bez-szablonu      # lokalny @playwright/test 1.63.0 (0,9 s z pamięci npm)
PORT=19001 $S/scripts/bramka-e2e.sh $W                 # webServer startuje app/serwer.mjs sam
```

**Wynik.**
```
Running 15 tests using 2 workers
  15 passed (5.7s)
BRAMKA: zaliczone=15 nieudane=0 niestabilne=0 pominiete=0 czas=5.7s
```
Czasy pojedynczych testów: Chromium 74–969 ms, WebKit 398–824 ms, telefon 204–651 ms; test z mockiem
503 jest najszybszy (74 ms w Chromium), bo nie czeka na API.

**Czy testy mają zęby (kontrola mutacją ręczną).** W `app/serwer.mjs` wyłączono walidację e-maila
(`if (false && …)`) i uruchomiono `bramka-e2e.sh . --project=chromium`:
```
BRAMKA: zaliczone=4 nieudane=1 niestabilne=0 pominiete=0 czas=12.5s
  [unexpected] [chromium] zamówienie w sklepie › walidacja po stronie serwera pokazuje błąd
      Error: expect(locator).toHaveText(expected) failed
```
Kod wyjścia 1 – bramka zatrzymuje regresję. Czas 12,5 s, bo `CI=1` włącza 1 ponowienie.

**Ocena jakości.** 15/15 zielonych w trzech profilach, 0 `waitForTimeout`, 0 selektorów CSS
w testach, każdy test niezależny (własna strona, brak współdzielonego stanu), wprowadzony błąd
wykryty. Pierwsze uruchomienie (przed naprawą WebKita na serwerze) dało 5/15 czerwonych z błędem
`libgstcodecparsers-1.0.so.0: cannot open shared object file` – patrz
`references/diagnoza-i-stabilnosc.md`, sekcja „Silnik nie startuje”.

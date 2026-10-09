# Przykład 02: test niestabilny (flaky) – wykrycie, pomiar, naprawa

**Zadanie.** Na stronie `strona.html` licznik koszyka zmienia się po losowym czasie 50–450 ms
(jak odpowiedź API). Test „przechodzi u mnie”, ale w CI pada co jakiś czas. Zmierzyć niestabilność
i naprawić test (nie stronę).

**Pliki.** `tests/zly.spec.mjs` – antywzorzec: `waitForTimeout(300)` + `textContent()` + zwykłe
`expect(...).toBe`. `tests/dobry.spec.mjs` – `getByRole(...).click()` + `await expect(lokator).toHaveText('1')`.

**Polecenia (sprawdzone 01.10.2026).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/playwright
W=$TMPDIR/pw02 && mkdir -p $W && cp -a $S/examples/02-flaky-diagnoza/. $W/
$S/scripts/przygotuj-projekt.sh $W --bez-szablonu
cd $W
node_modules/.bin/playwright test tests/zly.spec.mjs   --repeat-each=40   # pomiar niestabilności
node_modules/.bin/playwright test tests/dobry.spec.mjs --repeat-each=40
$S/scripts/bramka-e2e.sh . --flaky-blokuje tests/zly.spec.mjs --repeat-each=10 --retries=2
```

**Wynik.**
| Test | Powtórzeń | Nieudane | Odsetek | Czas |
|---|---|---|---|---|
| zly.spec.mjs | 40 | 12 | 30 % | 6,5 s |
| dobry.spec.mjs | 40 | 0 | 0 % | 8,4 s |

Bramka z ponowieniami: `BRAMKA: zaliczone=6 nieudane=0 niestabilne=4 …`, kod wyjścia **2** –
ponowienia „zazieleniłyby” wynik, ale `--flaky-blokuje` nie przepuszcza testu niestabilnego.

**Wniosek.** Sen 300 ms przy zdarzeniu trwającym do 450 ms daje ~30 % porażek; asercja web-first
ponawia sprawdzenie aż do `expect.timeout` (5 s) i kończy się, gdy tylko warunek jest spełniony –
stabilnie i zwykle szybciej niż sen. Ponowienia (`retries`) nie są naprawą: tylko maskują problem;
raport `flaky` traktuj jak błąd do naprawy.

**Analiza śladu bez GUI** (`--trace=retain-on-failure`, potem `playwright trace open …/trace.zip`):
```
$ node_modules/.bin/playwright trace actions
    9. 0:00.129  Click                 39ms   locator('#dodaj')
   10. 0:00.168  Wait for timeout     303ms
   11. 0:00.472  Get text content       3ms   locator('#licznik')
   12. 0:00.477  Expect "toBe"          2ms  ✗
$ node_modules/.bin/playwright trace errors
    Expected: "1"
    Received: "0"
```
Oś czasu wprost pokazuje przyczynę: odczyt 303 ms po kliknięciu, zanim licznik się zmienił.

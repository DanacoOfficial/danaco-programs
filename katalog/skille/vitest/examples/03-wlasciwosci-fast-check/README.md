# Przykład 03: testy własności (fast-check) – błąd groszowy w podziale na raty

**Zadanie.** Funkcja dzieli kwotę na n rat. Wymaganie: suma rat = kwota co do grosza, raty różnią
się najwyżej o 1 gr. Pokazać, że wersja naiwna (`Math.round(kwota/n*100)/100` × n) łamie wymaganie,
i zabezpieczyć wersję poprawną testem własności.

**Polecenia (sprawdzone 01.10.2026; fast-check 4.10.2).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/vitest
W=$TMPDIR/vt03 && mkdir -p $W && cp -a $S/examples/03-wlasciwosci-fast-check/. $W/
$S/scripts/przygotuj-projekt.sh $W >/dev/null && (cd $W && pnpm add -D fast-check)
cd $W && pnpm exec vitest run -t naiwnie --reporter=verbose
$S/scripts/bramka-vitest.sh $W
```
**Wynik.**
```
kontrprzykład (kwota, raty): [0.01,2] po 1 próbach
BRAMKA: testy=5 zaliczone=5 nieudane=0 …   pokrycie 100/100/100/100
  najwolniejsze: 12 ms … suma rat = kwota co do grosza; 11 ms … raty różnią się najwyżej o 1 grosz
```
fast-check znalazł błąd w 1. losowaniu i zmniejszył kontrprzykład do najprostszego: 0,01 zł na
2 raty → [0,01; 0,01] = 0,02 zł. Wersja poprawna liczy w groszach i rozdaje resztę w pierwszych
ratach (100 zł / 3 = [33,34; 33,33; 33,33]); 2 × 2000 losowych przypadków w 23 ms.

**Wniosek.** Typowe przykłady „okrągłe” (100 zł na 2 raty, 1200 zł na 12) dają w obu wersjach ten sam wynik; dopiero własność „suma się
zgadza dla każdej kwoty” wykryła błąd, który na fakturach klientów dałby rozjazd o grosz.

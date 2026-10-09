# Przykład 03: regresja wizualna dokumentu PDF (faktura) – render stron i porównanie katalogów

**Zadanie.** Szablon faktury zmieniono „tylko kosmetycznie”. Sprawdzić, czy wydruk PDF zmienił się
gdziekolwiek poza zamierzonym miejscem, i wskazać obszar zmiany.

**Polecenia (sprawdzone 02.10.2026).**
```bash
R=/danaco-nexus/danaco-programs/katalog/skille/regresja-wizualna/examples/03-pdf-faktura; S=$(dirname $R)/../scripts
P=/danaco-nexus/danaco-programs/katalog/skille/playwright/scripts/pdf-z-strony.mjs
mkdir -p $TMPDIR/pdf/{wz,akt} && cd $TMPDIR/pdf
node $P file://$R/faktura-v1.html f1.pdf && node $P file://$R/faktura-v2.html f2.pdf    # 0,5 s każdy
pdftoppm -png -r 100 f1.pdf wz/strona && pdftoppm -png -r 100 f2.pdf akt/strona       # 827×1170 px
$S/porownaj-katalogi.sh wz akt
```
**Wynik (kod 1, 0,27 s):**
```
PORÓWNANIE: bez zmian=0 zmienione=1 nowe=0 usunięte=0
  [zmiana] strona-1.png: 1242 px (0.130 %), wiersze 312–324; realna zmiana treści/układu
```
Jedyna różnica: wiersz „Do zapłaty” (`zł` → `PLN` przesunął resztę zdania) – `miniatura-roznica.png`
(wycinek obrazu różnicy). Reszta strony identyczna co do piksela.

**Uwagi.** Rozdzielczość renderu stała (`-r 100`) i ten sam Poppler po obu stronach; liczba stron
w obu PDF musi się zgadzać (plik bez pary → „nowy/usunięty”). Treść tekstową porównuj dodatkowo
`pdftotext` + `diff` – zrzut powie „gdzie”, tekst powie „co”.

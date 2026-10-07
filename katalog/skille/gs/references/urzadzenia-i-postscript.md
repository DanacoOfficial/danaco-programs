# gs — urządzenia wyjściowe i przydatne fragmenty PostScript (materiał uzupełniający)

## Najużyteczniejsze urządzenia (`-sDEVICE=`) poza opisanymi w SKILL.md

| Urządzenie | Zastosowanie |
|---|---|
| `pdfwrite` | zapis PDF — podstawa większości operacji (łączenie, konwersja barw, kompresja, PDF/X) |
| `ps2write` | zapis z powrotem do PostScript (rzadko potrzebne — głównie zgodność ze starym RIP-em) |
| `eps2write` | zapis do EPS (jedna strona, do osadzenia w starszych programach DTP) |
| `png16m` | PNG 24-bit kolor — domyślny wybór do podglądów |
| `pnggray` | PNG skala szarości — mniejszy plik dla materiału czarno-białego |
| `pngmono` | PNG 1-bit (czarno-biały bez odcieni) — do skanów tekstu OCR |
| `jpeg` / `jpeggray` | JPEG kolor/szarość — `-dJPEGQ=<0-100>` steruje jakością |
| `tiff24nc` | TIFF wielostronicowy, bez kompresji — do archiwizacji/przekazania do DTP |
| `tiffg4` | TIFF Group4 (faks) — bardzo mały rozmiar dla czarno-białych skanów tekstu |
| `bmp16m` | BMP bez kompresji — rzadko potrzebne, głównie zgodność ze starym oprogramowaniem |
| `pdfimage24` / `pdfimage8` | zapisz PDF jako czyste obrazy stron (spłaszczenie — usuwa tekst przeszukiwalny!) |
| `inkcov` | **nie generuje obrazu** — wypisuje na stdout pokrycie farbą CMYK dla każdej strony (przydatne do oszacowania kosztu druku offsetowego przed wysyłką) |
| `nullpage` | „donikąd" — do samej walidacji/parsowania pliku bez generowania wyjścia (szybka kontrola czy plik się w ogóle otwiera) |

### Przykład: kontrola pokrycia farbą przed wysyłką do drukarni

```bash
gs -q -dNOPAUSE -dBATCH -sDEVICE=inkcov -o - dokument.pdf
```
Wypisuje dla każdej strony wartości CMYK w zakresie 0–1 (np. `0.12000 0.08000 0.05000 0.30000 CMYK`) —
suma bliska 3.0–4.0 sygnalizuje bardzo ciemną/nasyconą stronę, co u niektórych drukarni offsetowych wiąże
się z ograniczeniem TAC (Total Area Coverage, zwykle max. 300–330%) i wymaga dodatkowej separacji.

### Przykład: szybka walidacja, czy plik PDF w ogóle się otwiera (bez generowania niczego)

```bash
gs -q -dNOPAUSE -dBATCH -sDEVICE=nullpage dokument.pdf && echo "plik OK" || echo "plik uszkodzony"
```
Szybszy test integralności niż pełna konwersja — dobry pierwszy krok w skrypcie agenta przed właściwym
przetwarzaniem wsadu wielu plików (odsiej uszkodzone pliki zanim poświęcisz czas na ich konwersję).

## Fragmenty PostScript przydatne z `-c`

Ghostscript to pełny interpreter PostScript — flaga `-c "<kod>"` pozwala wykonać dowolny fragment przed/po
przetworzeniu pliku głównego. Najużyteczniejsze w praktyce:

### Wymuszenie konkretnego rozmiaru strony (np. gdy PDF ma niestandardowy MediaBox)

```bash
gs -q -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -g5950x8420 -dPDFFitPage \
   -o dopasowany_a4.pdf dokument.pdf
```
`-g<szer>x<wys>` w punktach (5950×8420 ≈ A4 przy 720 dpi wewnętrznej jednostki gs — dla prostszego zapisu
w milimetrach/calach można też użyć `-dDEVICEWIDTHPOINTS=595 -dDEVICEHEIGHTPOINTS=842` dla A4 w punktach
PostScript 1/72 cala) razem z `-dPDFFitPage` dopasowuje każdą stronę wejścia do zadanego rozmiaru wyjścia
(przydatne przy PDF-ach z niestandardowymi/mieszanymi rozmiarami stron, które trzeba ujednolicić do druku).

### Dodanie znaku wodnego / stempla przez nakładkę PostScript (prosty przypadek)

Dla prostych przypadków (jeden napis na każdej stronie) można użyć `-c`/`-f` z definicją `EndPage`, ale w
praktyce dla znaków wodnych wygodniejsze jest przygotowanie nakładki jako osobnego jednostronicowego PDF
(np. przez `weasyprint`) i złożenie jej z dokumentem przez `pdfcpu stamp` albo `pikepdf` (`python-druk`) —
te narzędzia mają czytelniejsze, bezpieczniejsze API niż ręczne pisanie PostScriptu do tego celu. Ghostscript
zostaw do operacji na poziomie całego dokumentu (konwersja, rasteryzacja, łączenie), a znaki wodne/stemple
do wyspecjalizowanych narzędzi wyżej.

## Zmienne środowiskowe Ghostscript (poza `GS_LIB`)

| Zmienna | Znaczenie |
|---|---|
| `GS_LIB` | katalog(i) z plikami inicjalizacyjnymi — **obowiązkowa na tym serwerze**, patrz SKILL.md rozdz. 2 |
| `GS_FONTPATH` | dodatkowe katalogi z czcionkami Type1/TrueType do podstawiania przy braku embeddingu |
| `GS_OPTIONS` | domyślne opcje dołączane do każdego wywołania `gs` (przydatne do stałego wymuszenia `-dSAFER` w środowisku wieloużytkownikowym) |

Dla pracy w piaskownicy zadania zwykle wystarczy sam `GS_LIB`; `GS_FONTPATH` warto rozważyć, jeśli
przetwarzany PDF referencuje czcionkę systemową spoza wbudowanego zestawu 14 standardowych fontów
PostScript (Helvetica, Times, Courier i warianty) — wtedy gs podstawi najbliższy dostępny font zamiast
oryginalnego, co może zmienić układ tekstu na stronie.

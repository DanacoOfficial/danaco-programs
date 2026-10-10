---
skill: rsvg-convert
danaco-id: danaco-id-0606
program: rsvg-convert
plik: references/druk-pdf-i-seria.md
temat: "Produkcja dokumentów: wersje językowe, serie z szablonu, zdjęcia w PDF, CMYK, wykres z CSV, porównanie rendererów, wydajność"
---

# rsvg-convert — druk, PDF i serie

Kiedy czytać ten plik: gdy SVG ma się stać dokumentem do druku albo serią plików — wiele wersji
językowych, identyfikatory i certyfikaty z szablonu, PDF ze zdjęciami, plik dla drukarni w CMYK,
prosty wykres do raportu — albo gdy trzeba wybrać renderer i ocenić czas pracy. Wyniki sprawdzone
na serwerze 29.09.2026 (librsvg 2.61.3, cairo 1.18.4, pango 1.57.0).

## Wersje językowe w jednym pliku

`<switch>` z elementami `systemLanguage="pl"`, `systemLanguage="de"` i wariantem bez atrybutu
(domyślnym). `-l` wybiera gałąź; bez `-l` decyduje `LANG` środowiska.

```bash
rsvg-convert -f pdf -l de jezyki.svg -o jezyki-de.pdf
```

Wynik `pdftotext`: `-l pl` — „Dzień dobry”, `-l de` — „Guten Tag”, `-l en` — wariant domyślny
(brak gałęzi `en`), bez `-l` przy `LANG=pl_PL.UTF-8` — „Dzień dobry”.

## Seria z szablonu: identyfikatory, certyfikaty, etykiety

Szablon 90×55 mm z polami `{{IMIE}}` i `{{FIRMA}}`, dane w `osoby.txt` („Imię Nazwisko;Firma”).

```bash
i=0
while IFS=';' read -r imie firma; do
  i=$((i + 1))
  sed -e "s/{{IMIE}}/$imie/" -e "s/{{FIRMA}}/$firma/" szablon.svg > "$(printf 'k%03d.svg' "$i")"
done < osoby.txt
rsvg-convert -f pdf -o identyfikatory.pdf k*.svg
```

50 kart złożyło się w 0,08 s w PDF z 50 stronami po 255,118 × 155,906 pt (90 × 55 mm);
`pdftotext` odczytał „Anna Łęcka”, „Paweł Źródło”, „Żaneta Ćwik”. Znaki `/`, `&`, `\` w danych
psują `sed` — podstawiaj w Pythonie albo escapuj; `<` i `&` zamieniaj na encje XML.

## Zdjęcia w PDF: rozmiar pliku

SVG z `<image href="zdjecie.jpg">` (JPEG 1200×800, 153 558 B) dał PDF 2 467 953 B: cairo zapisał
obraz bez kompresji stratnej (`pdfimages -list` pokazuje `image`, nie `jpeg`). `--keep-image-data`
nie pomogło, także dla `data:` URI. Ghostscript zmniejszył plik w 0,05 s do 191 431 B:

```bash
gs -q -sDEVICE=pdfwrite -dPDFSETTINGS=/printer -o foto-mniejszy.pdf foto.pdf
```

Profile `gs`: `/screen` (podgląd), `/ebook`, `/printer`, `/prepress` (drukarnia).

## PDF dla drukarni w CMYK

rsvg zapisuje kolory w RGB (`/ColorSpace /DeviceRGB`). Prosta konwersja bez profilu:

```bash
gs -q -sDEVICE=pdfwrite -sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK -o druk-cmyk.pdf plik.pdf
```

Tekst i kroje zostają. Do wiernego koloru marki użyj profilu ICC drukarni (`transicc`, `gs`
z `-sOutputICCProfile`) i poproś o proof.

## Wykres z CSV bez bibliotek

`awk` buduje SVG ze słupkami i podpisami, `rsvg-convert` robi z niego PNG (`-z 2` dla ekranów
HiDPI) i PDF z tekstem:

```bash
printf 'miesiac,sprzedaz\nsty,120\nlut,95\nmar,160\nkwi,140\n' > sprzedaz.csv
awk -F, 'NR==1{print "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"400\" height=\"220\" font-family=\"DejaVu Sans\"><rect width=\"400\" height=\"220\" fill=\"#fff\"/>"; next}
  {x=40+(NR-2)*90; printf "<rect x=\"%d\" y=\"%d\" width=\"60\" height=\"%d\" fill=\"#6c5ce7\"/><text x=\"%d\" y=\"210\" font-size=\"14\" text-anchor=\"middle\">%s</text>\n", x, 190-$2, $2, x+30, $1}
  END{print "</svg>"}' sprzedaz.csv > wykres.svg
rsvg-convert -z 2 wykres.svg -o wykres.png
rsvg-convert -f pdf wykres.svg -o wykres.pdf
```

PNG 800×440 z czterema podpisanymi słupkami; `pdftotext` odczytuje podpisy. Złożone wykresy
z osiami i legendą — biblioteki wykresów, nie ręczne SVG.

## Porównanie rendererów

| Narzędzie | Czas (plik 400×200 z filtrem i tekstem) | Uwagi |
|---|---|---|
| `rsvg-convert` | 29 ms | PDF/PS/EPS, CSS, `--export-id`, wymiary fizyczne |
| `resvg` 0.48.1 | 38 ms | PSNR wobec rsvg 46,2 dB (różnice na krawędziach), `--query-all` |
| `vips copy x.svg x.png` | 50 ms | ten sam loader librsvg, obraz identyczny |
| `inkscape` | 0,20 s, 92 MB | edycja, tekst na krzywe |
| `magick` | 0,25 s | SVG przekazuje do Inkscape'a |

Przy podejrzanym renderze porównaj `rsvg-convert` z `resvg` (`magick compare -metric PSNR`);
około 46–50 dB oznacza zgodność, duża różnica — nieobsługiwany element albo brak kroju.

## Re-eksport SVG do SVG

`rsvg-convert -f svg` daje „spłaszczony” SVG z rendera cairo: plik 193 B urósł do 559 B, kolory
zapisane w procentach (`rgb(10.196078%, …)`). Przydaje się tylko do pozbycia się odwołań
zewnętrznych; do zmniejszania pliku służy `svgo`.

## Wydajność i limity

- Mały plik około 10 ms (512×512: 9,6 ms), złożony z filtrem i tekstem 29 ms; czas rośnie
  z liczbą pikseli wyniku i promieniem `feGaussianBlur`.
- Limit 32 767 px w każdym wymiarze (`-w 33000` → kod 1, „The resulting image would be larger
  than 32767 pixels”); większe formaty — PDF.
- Plik z rozdmuchanymi encjami XML („billion laughs”) jest odrzucany natychmiast komunikatem
  „Maximum entity amplification factor exceeded”, także z `-u`.
- Program nie tworzy plików tymczasowych; pamięć krojów fontconfig leży w
  `$XDG_CACHE_HOME/fontconfig`.
- Tysiące plików: `parallel -j 8 rsvg-convert -w 256 {} -o {.}.png ::: *.svg`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rsvg-convert` · danaco-id-0606 · plik `references/druk-pdf-i-seria.md`
